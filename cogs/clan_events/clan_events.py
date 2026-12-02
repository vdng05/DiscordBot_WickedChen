"""
Cog Xử Lý Sự Kiện Nền & Tác Vụ Định Kỳ
Bao gồm: Chat EXP, Voice Co-op 5 phút, Nhắc kèo Party, Reset Tuần,
Xử lý người rời server (kế vị / giải tán) và Cảnh báo xóa Role/Kênh thủ công
"""

import asyncio
import discord
from discord.ext import commands, tasks
from datetime import datetime
import time
from typing import Dict, Tuple

from utils.constants import (
    Ranks,
    EXP_REWARDS,
    LEVELS,
    DailyQuestTypes,
)
from utils.embeds import get_level_info
from utils.time_helper import (
    get_vietnam_now,
    get_current_week_key,
    get_today_vn_string,
)
from utils.logger import setup_logging
from utils.text_helper import get_clan_notify_channel, ensure_clan_notify_channel

logger = setup_logging("ClanEvents")

def is_bonfire_active() -> bool:
    """Kiểm tra thời điểm hiện tại có đang trong Đêm Lửa Trại (T7 & CN, 20:00 - 23:00) không"""
    vn_now = get_vietnam_now()
    return vn_now.weekday() in (5, 6) and (20 <= vn_now.hour < 23)

class ClanEvents(commands.Cog):
    """Lắng nghe sự kiện Gateway và chạy tác vụ nền định kỳ"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # Cache chống spam EXP chat trong RAM: (guild_id, user_id) -> timestamp
        self._chat_cooldowns: Dict[Tuple[int, int], float] = {}
        # Cờ đánh dấu đã chạy reset tuần cho chu kỳ hiện tại
        self._last_weekly_reset_key: str = ""
        # Cờ đánh dấu thông báo sự kiện Đêm Lửa Trại cuối tuần
        self._last_bonfire_alert_key: str = ""

    def cog_unload(self):
        if self.voice_coop_ticker.is_running():
            self.voice_coop_ticker.cancel()
        if self.one_minute_ticker.is_running():
            self.one_minute_ticker.cancel()

    @commands.Cog.listener()
    async def on_ready(self):
        """Khởi động các vòng lặp định kỳ khi bot đã sẵn sàng"""
        if not self.voice_coop_ticker.is_running():
            self.voice_coop_ticker.start()
            logger.info("Đã khởi chạy vòng lặp Voice Co-op Ticker (5 phút).")
        if not self.one_minute_ticker.is_running():
            self.one_minute_ticker.start()
            logger.info("Đã khởi chạy vòng lặp One Minute Ticker (1 phút).")

    # =========================================================================
    # SỰ KIỆN: TIN NHẮN TĂNG EXP CHAT
    # =========================================================================
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild or not isinstance(message.author, discord.Member):
            return

        content = message.content.strip()
        if len(content) < EXP_REWARDS.CHAT_MIN_LENGTH:
            return

        now = time.time()
        key = (message.guild.id, message.author.id)
        last_chat = self._chat_cooldowns.get(key, 0)

        if now - last_chat < EXP_REWARDS.CHAT_COOLDOWN_SECONDS:
            return

        # Kiểm tra người dùng có thuộc băng nào không
        clan = await self.bot.db.get_clan_by_member(message.guild.id, message.author.id)
        if not clan:
            return

        self._chat_cooldowns[key] = now
        # Tự động dọn dẹp bộ nhớ đệm nếu danh sách vượt quá 1000 người
        if len(self._chat_cooldowns) > 1000:
            threshold = now - (EXP_REWARDS.CHAT_COOLDOWN_SECONDS * 5)
            self._chat_cooldowns = {k: v for k, v in self._chat_cooldowns.items() if v > threshold}

        # Tự động x2 EXP nếu đang trong Đêm Lửa Trại Cuối Tuần
        multiplier = 2 if is_bonfire_active() else 1
        exp_to_add = EXP_REWARDS.CHAT_EXP * multiplier
        await self.bot.db.add_clan_exp(clan["clan_id"], exp_to_add, exp_to_add)
        await self.bot.db.add_contribution_points(message.guild.id, message.author.id, EXP_REWARDS.CHAT_CONTRIBUTION)

        # Cập nhật tiến độ nhiệm vụ tuần CHAT_MESSAGES & nhiệm vụ ngày DAILY_CHAT
        week_key = get_current_week_key()
        quest_res = await self.bot.db.increment_quest_progress(clan["clan_id"], week_key, "CHAT_MESSAGES", 1)
        if quest_res["completed_now"]:
            await self.bot.db.add_clan_exp(clan["clan_id"], quest_res["reward_exp"], quest_res["reward_exp"])
            await self.bot.db.add_pet_coins(clan["clan_id"], 100)
            text_ch = get_clan_notify_channel(message.guild, clan)
            if text_ch:
                embed = discord.Embed(
                    title="🎯 HOÀN THÀNH NHIỆM VỤ TUẦN!",
                    description=f"Chúc mừng anh em băng **{clan['name']}** đã hoàn thành nhiệm vụ **💬 Sôi Nổi Kênh Chat** (+{quest_res['reward_exp']} EXP & +100 Xu Linh Thú)!",
                    color=discord.Color.gold(),
                    timestamp=datetime.now()
                )
                await text_ch.send(embed=embed)

        today_key = get_today_vn_string()
        daily_res = await self.bot.db.increment_daily_quest_progress(clan["clan_id"], today_key, DailyQuestTypes.DAILY_CHAT, 1)
        if daily_res["completed_now"]:
            await self.bot.db.add_clan_exp(clan["clan_id"], daily_res["reward_exp"], daily_res["reward_exp"])
            await self.bot.db.add_pet_coins(clan["clan_id"], daily_res["reward_coins"])

        # Kiểm tra thăng cấp
        await self._check_level_up(message.guild, clan["clan_id"], clan["level"])

    # =========================================================================
    # VÒNG LẶP: CỘNG EXP VOICE CO-OP (MỖI 5 PHÚT)
    # =========================================================================
    @tasks.loop(minutes=5.0)
    async def voice_coop_ticker(self):
        """Quét các phòng voice: từ 2 thành viên cùng băng trở lên cùng treo voice/co-op đều được cộng EXP (chấp nhận treo máy/AFK/nghe nhạc đặc trưng Discord)"""
        logger.debug("Đang quét các phòng voice để cộng EXP co-op...")
        try:
            for guild in self.bot.guilds:
                cfg = await self.bot.db.get_guild_config(guild.id)
                if not cfg:
                    continue

                afk_channel_id = guild.afk_channel.id if guild.afk_channel else None

                for vc in guild.voice_channels:
                    # Bỏ qua kênh AFK chính thức của server hoặc phòng không đủ 2 người
                    if vc.id == afk_channel_id or len(vc.members) < EXP_REWARDS.VOICE_MIN_MEMBERS:
                        continue

                    # Gom nhóm thành viên theo clan
                    clan_users_map: Dict[int, list] = {}

                    for m in vc.members:
                        # Chỉ bỏ qua Bot Discord; thành viên người thật treo máy, mute hoặc deafen nghe nhạc vẫn được tính điểm
                        if m.bot:
                            continue

                        mem_rec = await self.bot.db.get_clan_by_member(guild.id, m.id)
                        if not mem_rec:
                            continue

                        clan_id = mem_rec["clan_id"]
                        if clan_id not in clan_users_map:
                            clan_users_map[clan_id] = []
                        clan_users_map[clan_id].append(m.id)

                    # Thưởng EXP cho các băng đủ từ 2 người trở lên
                    for clan_id, user_ids in clan_users_map.items():
                        if len(user_ids) >= EXP_REWARDS.VOICE_MIN_MEMBERS:
                            clan = await self.bot.db.get_clan_by_id(clan_id)
                            if not clan:
                                continue

                            multiplier = 2 if is_bonfire_active() else 1
                            exp_to_add = EXP_REWARDS.VOICE_EXP * multiplier
                            await self.bot.db.add_clan_exp(clan_id, exp_to_add, exp_to_add)

                            for uid in user_ids:
                                await self.bot.db.add_contribution_points(guild.id, uid, EXP_REWARDS.VOICE_CONTRIBUTION)

                            # Tiến độ nhiệm vụ tuần VOICE_MINUTES & nhiệm vụ ngày DAILY_VOICE + Xu Linh Thú
                            await self.bot.db.add_pet_coins(clan_id, 10)
                            week_key = get_current_week_key()
                            quest_res = await self.bot.db.increment_quest_progress(
                                clan_id, week_key, "VOICE_MINUTES", EXP_REWARDS.VOICE_INTERVAL_MINUTES
                            )
                            if quest_res["completed_now"]:
                                await self.bot.db.add_clan_exp(clan_id, quest_res["reward_exp"], quest_res["reward_exp"])
                                await self.bot.db.add_pet_coins(clan_id, 100)

                            today_key = get_today_vn_string()
                            daily_v = await self.bot.db.increment_daily_quest_progress(
                                clan_id, today_key, DailyQuestTypes.DAILY_VOICE, EXP_REWARDS.VOICE_INTERVAL_MINUTES
                            )
                            if daily_v["completed_now"]:
                                await self.bot.db.add_clan_exp(clan_id, daily_v["reward_exp"], daily_v["reward_exp"])
                                await self.bot.db.add_pet_coins(clan_id, daily_v["reward_coins"])

                            await self._check_level_up(guild, clan_id, clan["level"])
                            logger.info(f"Cộng +{exp_to_add} EXP voice co-op cho băng {clan['name']} ({len(user_ids)} người)")

        except Exception as e:
            logger.error(f"Lỗi trong voice_coop_ticker: {e}", exc_info=True)

    @voice_coop_ticker.before_loop
    async def before_voice_ticker(self):
        await self.bot.wait_until_ready()

    # =========================================================================
    # VÒNG LẶP: HẾT HẠN YÊU CẦU & RESET TUẦN (MỖI 1 PHÚT)
    # =========================================================================
    @tasks.loop(minutes=1.0)
    async def one_minute_ticker(self):
        now = int(time.time())

        # 1. Xử lý yêu cầu xin vào / lời mời quá hạn & vô hiệu nút
        try:
            expired = await self.bot.db.get_expired_pending_requests()
            if expired:
                for req in expired:
                    if req.get("message_id"):
                        guild = self.bot.get_guild(int(req["guild_id"]))
                        if guild:
                            # Tối ưu: Nếu là đơn APPLY thì kiểm tra trực tiếp kênh riêng của clan trước
                            target_ch = None
                            if req.get("clan_id"):
                                c = await self.bot.db.get_clan_by_id(req["clan_id"])
                                if c:
                                    target_ch = get_clan_notify_channel(guild, c)

                            channels_to_check = [target_ch] if target_ch else guild.text_channels[:5]
                            for ch in channels_to_check:
                                if not ch:
                                    continue
                                try:
                                    msg = await ch.fetch_message(int(req["message_id"]))
                                    if msg:
                                        for row in msg.components:
                                            for comp in row.children:
                                                comp.disabled = True
                                        await msg.edit(view=None)
                                        break
                                except Exception:
                                    continue
                await self.bot.db.mark_expired_requests()
        except Exception as e:
            logger.error(f"Lỗi dọn dẹp yêu cầu quá hạn: {e}")

        # 2. Nhắc nhở kèo Party sắp diễn ra (trong vòng 10 phút)
        try:
            upcoming_parties = await self.bot.db.get_upcoming_parties_to_remind(now, window_seconds=600)
            for p in upcoming_parties:
                channel = self.bot.get_channel(int(p["channel_id"]))
                if channel:
                    participants = await self.bot.db.get_party_participants(p["party_id"])
                    main_users = [int(u["user_id"]) for u in participants if u["slot_type"] == "MAIN"]
                    pings = " ".join(f"<@{uid}>" for uid in main_users) if main_users else f"<@{p['creator_id']}>"
                    remind_embed = discord.Embed(
                        title="⏰ NHẮC NHỞ: KÈO SẮP BẮT ĐẦU!",
                        description=f"Kèo **{p['title']}** sẽ diễn ra trong vòng 10 phút tới!\nCác đồng đội chuẩn bị: {pings}",
                        color=discord.Color.gold(),
                        timestamp=datetime.now()
                    )
                    await channel.send(content=pings, embed=remind_embed)
                await self.bot.db.mark_party_reminded(p["party_id"])
        except Exception as e:
            logger.error(f"Lỗi kiểm tra nhắc kèo party: {e}")

        # 3. Kiểm tra & reset các băng bị đứt chuỗi điểm danh qua ngày mới (giờ Việt Nam)
        try:
            today = get_today_vn_string()
            if getattr(self, "_last_streak_reset_date", None) != today:
                from utils.time_helper import get_yesterday_vn_string
                yesterday = get_yesterday_vn_string()
                expired_clans = await self.bot.db.reset_expired_clan_streaks(today, yesterday)
                self._last_streak_reset_date = today
                if expired_clans:
                    from utils.streak_nick import sync_clan_streak_queue
                    for ec in expired_clans:
                        asyncio.create_task(sync_clan_streak_queue(self.bot, ec["clan_id"]))
        except Exception as e:
            logger.error(f"Lỗi kiểm tra reset streak băng: {e}")

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        """Phát hiện thành viên tự đổi/rút ngắn biệt danh để tôn trọng tên mới hoặc tự gắn lại lửa streak."""
        if after.bot or before.nick == after.nick:
            return
        from utils.streak_nick import is_bot_editing_nick, sync_member_streak_nick
        if is_bot_editing_nick(after.guild.id, after.id):
            return
        try:
            state = await self.bot.db.get_member_streak_nick_state(after.guild.id, after.id)
            if not state:
                return
            last_suffix = state.get("last_applied_suffix")
            if last_suffix and (after.nick is None or not after.nick.endswith(last_suffix)):
                await self.bot.db.set_member_streak_nick_state(
                    after.guild.id,
                    after.id,
                    last_applied_suffix=None,
                    had_original_nick=1 if after.nick is not None else 0,
                )
            if int(state.get("streak_nick_enabled") or 0) == 1:
                if int(state.get("nick_warned_len") or 0) > 0 or last_suffix:
                    clan = await self.bot.db.get_clan_by_id(state["clan_id"])
                    clan_streak = int((clan or {}).get("clan_streak") or 0)
                    if clan_streak > 0:
                        await sync_member_streak_nick(
                            self.bot.db,
                            after,
                            state["clan_id"],
                            clan_streak,
                            notify_on_overflow=True,
                        )
        except Exception as e:
            logger.error(f"Lỗi xử lý on_member_update streak nick: {e}")

        # 3. Dọn dẹp cooldown rời băng đã hết hạn
        try:
            await self.bot.db.clean_expired_cooldowns()
        except Exception as e:
            logger.error(f"Lỗi dọn dẹp cooldown: {e}")

        # 4. Kiểm tra Reset Tuần (Thứ Hai 00:00 giờ VN)
        try:
            vn_now = get_vietnam_now()
            # Thứ Hai là weekday() == 0, kiểm tra lúc 00:00 (hoặc 00:01)
            if vn_now.weekday() == 0 and vn_now.hour == 0 and vn_now.minute <= 2:
                current_week = get_current_week_key()
                if self._last_weekly_reset_key != current_week:
                    self._last_weekly_reset_key = current_week
                    await self._execute_weekly_reset(current_week)
        except Exception as e:
            logger.error(f"Lỗi kiểm tra reset tuần: {e}")

        # 5. Kiểm tra Sự Kiện Đêm Lửa Trại Cuối Tuần (Weekend Clan Bonfire - x2 EXP)
        try:
            vn_now = get_vietnam_now()
            # Thứ Bảy (5) & Chủ Nhật (6)
            if vn_now.weekday() in (5, 6):
                if vn_now.hour == 20 and vn_now.minute <= 2:
                    alert_key = f"{vn_now.strftime('%Y-%m-%d')}-START"
                    if self._last_bonfire_alert_key != alert_key:
                        self._last_bonfire_alert_key = alert_key
                        await self._broadcast_bonfire_event(is_start=True)
                elif vn_now.hour == 23 and vn_now.minute <= 2:
                    alert_key = f"{vn_now.strftime('%Y-%m-%d')}-END"
                    if self._last_bonfire_alert_key != alert_key:
                        self._last_bonfire_alert_key = alert_key
                        await self._broadcast_bonfire_event(is_start=False)
        except Exception as e:
            logger.error(f"Lỗi kiểm tra sự kiện lửa trại: {e}")

    @one_minute_ticker.before_loop
    async def before_one_minute_ticker(self):
        await self.bot.wait_until_ready()
        # Đối soát các chức năng động khi khởi động lại bot:
        # 1. Level & sĩ số tối đa theo bảng LEVELS mới
        # 2. clan_streak & biệt danh Lửa Streak
        # 3. Chèn Logo Clan vào Role (nếu server đạt Boost Lv.2 / ROLE_ICONS và Role chưa có icon)
        # 4. Đồng bộ phân cấp quyền phòng Voice
        try:
            await self.bot.db.reconcile_clan_levels_on_startup()
            today = get_today_vn_string()
            from utils.time_helper import get_yesterday_vn_string
            yesterday = get_yesterday_vn_string()
            reconciled_clans = await self.bot.db.reconcile_clan_streaks_on_startup(today, yesterday)
            self._last_streak_reset_date = today
            active_nick_clans = await self.bot.db.get_outdated_streak_nick_clans()
            to_sync = set(reconciled_clans + active_nick_clans)
            if to_sync:
                from utils.streak_nick import sync_clan_streak_queue
                for cid in to_sync:
                    asyncio.create_task(sync_clan_streak_queue(self.bot, cid))

            from utils.voice_perms import sync_clan_voice_permissions
            from utils.image_storage import read_local_asset_bytes
            from utils.canvas import generate_default_clan_logo
            for guild in self.bot.guilds:
                clans = await self.bot.db.get_all_clans_in_guild(guild.id)
                supports_role_icon = "ROLE_ICONS" in getattr(guild, "features", [])
                for c in clans:
                    try:
                        await ensure_clan_notify_channel(guild, c, self.bot.db)
                        await sync_clan_voice_permissions(guild, c, db=self.bot.db)
                        if supports_role_icon and c.get("role_id"):
                            role = guild.get_role(int(c["role_id"]))
                            if role and role.display_icon is None:
                                icon_bytes = None
                                logo_url = c.get("logo_url")
                                if logo_url and str(logo_url).startswith("local://"):
                                    icon_bytes = await asyncio.to_thread(read_local_asset_bytes, logo_url)
                                if not icon_bytes:
                                    buf = await asyncio.to_thread(generate_default_clan_logo, c)
                                    icon_bytes = buf.getvalue()
                                if icon_bytes:
                                    await role.edit(display_icon=icon_bytes, reason="Tự động đồng bộ Logo Clan vào Role khi khởi động")
                    except Exception as inner_e:
                        logger.warning(f"Lỗi đồng bộ startup cho clan {c.get('clan_id')}: {inner_e}")
                    await asyncio.sleep(1.0)
        except Exception as e:
            logger.error(f"Lỗi đối soát hệ thống khi khởi động bot: {e}")

    async def _execute_weekly_reset(self, current_week: str):
        """Thực thi Reset Tuần: vinh danh top 3, reset weekly_exp và sinh nhiệm vụ tuần mới"""
        logger.info(f"Bắt đầu quy trình tự động Reset Tuần cho chu kỳ: {current_week}")

        for guild in self.bot.guilds:
            cfg = await self.bot.db.get_guild_config(guild.id)
            if not cfg:
                continue

            # 1. Vinh danh Top 3 Băng Năng Động Nhất Tuần
            top_clans = await self.bot.db.get_leaderboard(guild.id, criteria="weekly", limit=3)
            if cfg.get("log_channel_id") and top_clans:
                log_ch = guild.get_channel(int(cfg["log_channel_id"]))
                if log_ch:
                    medals = ["🥇", "🥈", "🥉"]
                    lines = [
                        f"{medals[i]} **[{c['tag']}] {c['name']}** — **+{c.get('weekly_exp', 0):,}** EXP Tuần (Chủ Băng: <@{c['leader_id']}>)"
                        for i, c in enumerate(top_clans)
                    ]
                    embed = discord.Embed(
                        title="🏆 VINH DANH TOP 3 BĂNG NĂNG ĐỘNG NHẤT TUẦN QUA! 🏆",
                        description=f"Tuần mới đã khởi tranh! Xin chúc mừng các hội nhóm tích cực nhất tuần vừa rồi:\n\n" + "\n\n".join(lines),
                        color=discord.Color.gold(),
                        timestamp=datetime.now()
                    )
                    embed.set_footer(text="Điểm năng động tuần đã được làm mới về 0!")
                    await log_ch.send(embed=embed)

            # 2. Reset weekly_exp = 0
            await self.bot.db.reset_weekly_exp(guild.id)

            # 3. Tạo bộ nhiệm vụ tuần mới cho tất cả các băng
            all_clans = await self.bot.db.get_all_clans_in_guild(guild.id)
            for c in all_clans:
                await self.bot.db.ensure_weekly_quests(c["clan_id"], current_week)

        logger.info(f"Hoàn tất Reset Tuần cho chu kỳ {current_week}!")

    async def _broadcast_bonfire_event(self, is_start: bool):
        """Phát sóng thông báo Bắt đầu / Kết thúc Đêm Lửa Trại Cuối Tuần tới toàn bộ các băng"""
        logger.info(f"Phát sóng thông báo Đêm Lửa Trại Cuối Tuần (is_start={is_start})")
        for guild in self.bot.guilds:
            try:
                clans = await self.bot.db.get_all_clans_in_guild(guild.id)
                for clan in clans:
                    role_id = clan.get("role_id")
                    channel = get_clan_notify_channel(guild, clan)
                    if not channel:
                        continue

                    ping_content = f"<@&{role_id}>" if role_id else ""
                    if is_start:
                        embed = discord.Embed(
                            title="🔥 ĐÊM LỬA TRẠI CUỐI TUẦN CHÍNH THỨC BẮT ĐẦU! (x2 EXP) 🔥",
                            description=(
                                f"Hỡi các anh em của **[{clan['tag']}] {clan['name']}**!\n\n"
                                f"⏰ **Thời gian:** 20:00 - 23:00 (Tối nay)\n"
                                f"✨ **Hiệu ứng đặc biệt đang kích hoạt:**\n"
                                f"• **x2 EXP Chat:** Tăng tốc cày cấp băng qua mỗi tin nhắn hợp lệ!\n"
                                f"• **x2 EXP Voice Co-op:** Quây quần đàm đạo cùng anh em trong kênh Voice để nhận gấp đôi EXP!\n\n"
                                f"👉 *Hãy mau chóng tụ họp cùng đồng đội để bứt phá bảng xếp hạng tuần này!*"
                            ),
                            color=discord.Color.from_str("#FF4500"),
                            timestamp=datetime.now()
                        )
                        embed.set_footer(text="Sự kiện Đêm Lửa Trại Cuối Tuần • Tự động kích hoạt x2 EXP")
                    else:
                        embed = discord.Embed(
                            title="🌙 ĐÊM LỬA TRẠI CUỐI TUẦN ĐÃ KẾT THÚC 🌙",
                            description=(
                                f"Ngọn lửa trại tối nay của **[{clan['tag']}] {clan['name']}** đã tạm lắng xuống!\n\n"
                                f"🎉 Cảm ơn toàn thể anh em đã cháy hết mình trong 3 giờ vừa qua.\n"
                                f"⚡ Hệ số EXP đã trở về mức tiêu chuẩn (x1).\n"
                                f"Chúc các bạn nghỉ ngơi vui vẻ và sẵn sàng cho các mục tiêu tiếp theo!"
                            ),
                            color=discord.Color.from_str("#4A69BD"),
                            timestamp=datetime.now()
                        )
                        embed.set_footer(text="Đêm Lửa Trại Cuối Tuần • Hẹn gặp lại vào 20:00 ngày tiếp theo!")

                    await channel.send(content=ping_content, embed=embed)
            except Exception as e:
                logger.error(f"Lỗi khi gửi thông báo Đêm Lửa Trại cho guild {guild.id}: {e}")

    # =========================================================================
    # SỰ KIỆN: NGƯỜI RỜI SERVER (KẾ VỊ HOẶC GIẢI TÁN BĂNG)
    # =========================================================================
    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        guild = member.guild
        user_id = member.id

        try:
            membership = await self.bot.db.get_member(guild.id, user_id)
            if not membership:
                return

            clan = await self.bot.db.get_clan_by_id(membership["clan_id"])
            if not clan:
                await self.bot.db.remove_member(guild.id, user_id)
                return

            # Nếu người rời là CHỦ BĂNG
            if int(clan["leader_id"]) == user_id:
                logger.warn(f"Chủ Băng {clan['name']} ({user_id}) đã rời server Discord! Đang tìm người kế vị...")
                remaining = [m for m in await self.bot.db.get_clan_members(clan["clan_id"]) if int(m["user_id"]) != user_id]

                if not remaining:
                    # Không tự ý xóa kênh/role trên Discord; chỉ ghi nhận trong DB để Admin tự quyết định
                    logger.warn(f"Băng {clan['name']} hiện không còn thành viên nào sau khi Chủ Băng rời server.")
                    await self.bot.db.remove_member(guild.id, user_id)
                    await self.bot.db.add_clan_log(
                        clan_id=clan["clan_id"],
                        actor_id=user_id,
                        action="LEADER_LEFT_EMPTY",
                        details="Chủ Băng cuối cùng đã rời server. Kênh và Role được giữ nguyên để Admin xử lý."
                    )
                    return

                # Kế vị: Chọn người thâm niên & chức vụ cao nhất đứng đầu danh sách
                successor = remaining[0]
                await self.bot.db.transfer_leadership(clan["clan_id"], guild.id, user_id, int(successor["user_id"]))
                await self.bot.db.remove_member(guild.id, user_id)

                await self.bot.db.add_clan_log(
                    clan_id=clan["clan_id"],
                    actor_id=user_id,
                    target_id=int(successor["user_id"]),
                    action="AUTO_TRANSFER_LEADER",
                    details=f"Chủ Băng cũ đã rời khỏi server. Quyền Chủ Băng tự động trao cho <@{successor['user_id']}>."
                )

                if clan.get("notify_channel_id"):
                    n_ch = guild.get_channel(int(clan["notify_channel_id"]))
                    if n_ch:
                        try:
                            succ_obj = guild.get_member(int(successor["user_id"])) or discord.Object(id=int(successor["user_id"]))
                            await n_ch.set_permissions(
                                succ_obj,
                                view_channel=True,
                                send_messages=True,
                                embed_links=True,
                                attach_files=True,
                                manage_messages=True,
                                read_message_history=True,
                                reason="Tự động chuyển giao quyền Chủ Băng mới",
                            )
                        except Exception:
                            pass

                text_ch = get_clan_notify_channel(guild, clan)
                if text_ch:
                    embed = discord.Embed(
                        title="👑 TỰ ĐỘNG CHUYỂN GIAO QUYỀN CHỦ BĂNG",
                        description=f"Chủ Băng cũ (<@{user_id}>) đã rời khỏi server Discord.\nDo đó, chức vụ **Chủ Băng (LEADER)** của **[{clan['tag']}] {clan['name']}** đã được tự động trao lại cho thành viên thâm niên nhất: <@{successor['user_id']}>!",
                        color=discord.Color.gold(),
                        timestamp=datetime.now()
                    )
                    await text_ch.send(embed=embed)

            else:
                # Thành viên thường / Cán bộ / Phó băng rời server
                await self.bot.db.remove_member(guild.id, user_id)
                # Bỏ timeout/cooldown khi rời băng theo yêu cầu

                await self.bot.db.add_clan_log(
                    clan_id=clan["clan_id"],
                    actor_id=user_id,
                    action="LEAVE_SERVER",
                    details=f"<@{user_id}> rời khỏi server Discord và tự động rời khỏi băng."
                )

        except Exception as e:
            logger.error(f"Lỗi khi xử lý thành viên rời server: {e}", exc_info=True)

    # =========================================================================
    # SỰ KIỆN: CẢNH BÁO ROLE / CHANNEL BỊ XÓA THỦ CÔNG
    # =========================================================================
    @commands.Cog.listener()
    async def on_guild_role_delete(self, role: discord.Role):
        clan = await self.bot.db.get_clan_by_role_id(role.id)
        if not clan:
            return

        logger.warn(f"Role của băng {clan['name']} ({role.id}) vừa bị xóa thủ công!")
        cfg = await self.bot.db.get_guild_config(role.guild.id)
        if cfg and cfg.get("log_channel_id"):
            log_ch = role.guild.get_channel(int(cfg["log_channel_id"]))
            if log_ch:
                embed = discord.Embed(
                    title="⚠️ CẢNH BÁO: ROLE BĂNG ĐẢNG BỊ XÓA THỦ CÔNG",
                    description=f"Role của băng **[{clan['tag']}] {clan['name']}** vừa bị xóa khỏi Server.\n\n👉 **Khắc phục:** Quản trị viên vui lòng chạy lệnh `/clan-admin sync` để bot tự động tạo lại Role và cấp lại cho thành viên!",
                    color=discord.Color.red(),
                    timestamp=datetime.now()
                )
                await log_ch.send(embed=embed)

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel):
        clan = await self.bot.db.get_clan_by_channel_id(channel.id)
        if not clan:
            return

        logger.warn(f"Kênh của băng {clan['name']} ({channel.id}) vừa bị xóa thủ công!")
        cfg = await self.bot.db.get_guild_config(channel.guild.id)
        if cfg and cfg.get("log_channel_id"):
            log_ch = channel.guild.get_channel(int(cfg["log_channel_id"]))
            if log_ch:
                embed = discord.Embed(
                    title="⚠️ CẢNH BÁO: KÊNH BĂNG ĐẢNG BỊ XÓA THỦ CÔNG",
                    description=f"Một kênh của băng **[{clan['tag']}] {clan['name']}** vừa bị xóa khỏi Server.\n\n👉 **Khắc phục:** Quản trị viên vui lòng dùng `/clan-admin sync` để bot tự động khôi phục kênh sinh hoạt!",
                    color=discord.Color.red(),
                    timestamp=datetime.now()
                )
                await log_ch.send(embed=embed)

    # =========================================================================
    # HÀM PHỤ TRỢ: KIỂM TRA LÊN CẤP BĂNG
    # =========================================================================
    async def _check_level_up(self, guild: discord.Guild, clan_id: int, old_level: int):
        clan = await self.bot.db.get_clan_by_id(clan_id)
        if not clan:
            return

        lvl_info = get_level_info(clan["exp"])
        if lvl_info["level"] > old_level:
            extra_voice_id = clan.get("extra_voice_channel_id")

            # Mở khóa Level 3: Tạo Voice Channel thứ 2 (Public, tự mở rộng Category nếu gần trần 50 kênh)
            if lvl_info["level"] >= 3 and not extra_voice_id:
                try:
                    from utils.text_helper import get_available_clan_category
                    cfg = await self.bot.db.get_guild_config(guild.id)
                    category = await get_available_clan_category(guild, self.bot.db, cfg, needed_slots=1)
                    clan_role = guild.get_role(int(clan["role_id"])) if clan.get("role_id") else None

                    from utils.voice_perms import build_clan_voice_overwrites
                    members_list = await self.bot.db.get_clan_members(clan_id)
                    overwrites = build_clan_voice_overwrites(
                        guild,
                        clan_role,
                        voice_mode=clan.get("voice_mode", "PUBLIC"),
                        members=members_list,
                    )

                    vc2 = await guild.create_voice_channel(
                        name=f"🔊・[{clan['tag']}] Voice 2",
                        category=category,
                        overwrites=overwrites
                    )
                    extra_voice_id = vc2.id
                    logger.info(f"Đã tạo kênh Voice thứ 2 cho băng {clan['name']}: {vc2.id}")
                except Exception as e:
                    logger.error(f"Không thể tạo kênh voice thứ 2 cho {clan['name']}: {e}")

            await self.bot.db.update_clan_level(
                clan_id,
                level=lvl_info["level"],
                max_members=lvl_info["max_members"],
                extra_voice_channel_id=extra_voice_id
            )

            await self.bot.db.add_clan_log(
                clan_id=clan_id,
                actor_id=self.bot.user.id,
                action="LEVEL_UP",
                details=f"Băng thăng cấp từ Level {old_level} lên Level {lvl_info['level']}!"
            )

            # Ghi nhận Cột mốc lịch sử (Milestone)
            await self.bot.db.add_milestone(
                clan_id=clan_id,
                title=f"🎉 Thăng Cấp Level {lvl_info['level']}",
                description=f"Cán mốc cấp độ {lvl_info['level']} ({lvl_info['title']}) - {lvl_info['perks']}"
            )

            # Thông báo vào kênh thông báo băng
            text_ch = get_clan_notify_channel(guild, clan)
            if text_ch:
                embed = discord.Embed(
                    title=f"🎉 CHÚC MỪNG BĂNG ĐÃ THĂNG CẤP LÊN LEVEL {lvl_info['level']}! 🎉",
                    description=f"Toàn thể băng **{clan['name']}** đã chính thức cán mốc cấp độ mới!",
                    color=discord.Color.gold(),
                    timestamp=datetime.now()
                )
                embed.add_field(name="✨ Cấp Độ Mới", value=f"**Cấp {lvl_info['level']} — {lvl_info['title']}**", inline=True)
                embed.add_field(name="👥 Giới Hạn Thành Viên", value=f"Tăng lên **{lvl_info['max_members']}** người", inline=True)
                embed.add_field(name="🎁 Đặc Quyền Mở Khóa", value=lvl_info["perks"], inline=False)
                embed.set_footer(text="Hãy tiếp tục hoạt động để mở khóa thêm nhiều đặc quyền độc quyền!")
                await text_ch.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(ClanEvents(bot))
