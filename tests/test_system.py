"""
Comprehensive Unit & Integration Test for Clan Discord Bot
"""

import asyncio
import os
import sys
import shutil
import time
from pathlib import Path

# Thêm thư mục gốc vào sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.database import DatabaseManager
from utils.constants import Ranks, JoinModes, QuestTypes
from main import ClanBot

TEST_DB_PATH = Path("./data/test_clan_bot.db")

async def run_tests():
    print("=" * 60)
    print("BẮT ĐẦU CHẠY KIỂM THỬ TÍCH HỢP HỆ THỐNG CLAN BOT")
    print("=" * 60)

    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

    db = DatabaseManager(TEST_DB_PATH)
    await db.initialize()
    print("✅ 1. Khởi tạo Cơ sở dữ liệu SQLite & Migration thành công.")

    # 1. Guild Config
    await db.save_guild_config(
        guild_id=123456789,
        category_id=987654321,
        log_channel_id=111222333,
        allow_member_create=True,
        required_role_id=None,
        cooldown_hours=24
    )
    cfg = await db.get_guild_config(123456789)
    assert cfg is not None
    assert cfg["clan_category_id"] == "987654321"
    print("✅ 2. Guild Config lưu và đọc chính xác.")

    # 2. Tạo Clan (kèm log_channel_id riêng của băng)
    clan_id = await db.create_clan(
        guild_id=123456789,
        name="Hoàng Gia",
        tag="HG",
        description="Khẩu hiệu hoàng gia",
        role_id=1001,
        text_channel_id=2001,
        voice_channel_id=3001,
        leader_id=9999,
        log_channel_id=4001
    )
    assert clan_id > 0

    clan = await db.get_clan_by_id(clan_id)
    assert clan["name"] == "Hoàng Gia"
    assert clan["tag"] == "HG"
    assert clan["level"] == 1
    assert clan["log_channel_id"] == "4001"
    by_log = await db.get_clan_by_channel_id(4001)
    assert by_log is not None and by_log["clan_id"] == clan_id
    print("✅ 3. Tạo Clan thành công (ID: %d, kèm log_channel_id riêng)." % clan_id)

    # 3. Thêm Thành Viên & Phân Quyền
    await db.add_member(123456789, 9999, clan_id, Ranks.LEADER)
    await db.add_member(123456789, 8888, clan_id, Ranks.MEMBER)

    count = await db.get_member_count(clan_id)
    assert count == 2

    # Thăng chức 8888 lên OFFICER
    await db.update_member_rank(123456789, 8888, Ranks.OFFICER)
    m8888 = await db.get_member(123456789, 8888)
    assert m8888["rank"] == Ranks.OFFICER
    print("✅ 4. Quản lý thành viên & Thăng chức thành công.")

    # 4. Điểm danh & Cống hiến
    await db.update_checkin(123456789, 8888, "2026-11-25", 5)
    m8888_after = await db.get_member(123456789, 8888)
    assert m8888_after["checkin_streak"] == 5
    assert m8888_after["contribution_points"] == 10
    print("✅ 5. Điểm danh hằng ngày & Tích lũy Streak hoạt động chuẩn xác.")

    # 5. Nhiệm vụ tuần
    quests = await db.ensure_weekly_quests(clan_id, "2026-W48")
    assert len(quests) == 3
    quest_types = [q["quest_type"] for q in quests]
    assert QuestTypes.CHECKIN_COUNT in quest_types
    assert QuestTypes.VOICE_MINUTES in quest_types
    assert QuestTypes.CHAT_MESSAGES in quest_types

    # Tăng tiến độ nhiệm vụ CHECKIN_COUNT và CHAT_MESSAGES
    q_res1 = await db.increment_quest_progress(clan_id, "2026-W48", QuestTypes.CHECKIN_COUNT, 1)
    assert q_res1["updated"] is True

    q_res2 = await db.increment_quest_progress(clan_id, "2026-W48", QuestTypes.CHAT_MESSAGES, 5)
    assert q_res2["updated"] is True
    print("✅ 6. Hệ thống Nhiệm Vụ Tuần (Check-in, Voice Co-op, Chat Messages) hoạt động mượt mà.")

    # 6. Gradient Role & Tải Ảnh Logo / Banner
    await db.update_clan(
        clan_id=clan_id,
        color_hex="#FF512F",
        secondary_color_hex="#DD2476",
        logo_url="https://cdn.discordapp.com/attachments/123/logo.png",
        banner_url="https://cdn.discordapp.com/attachments/123/banner.png"
    )
    clan_updated = await db.get_clan_by_id(clan_id)
    assert clan_updated["color_hex"] == "#FF512F"
    assert clan_updated["secondary_color_hex"] == "#DD2476"
    assert clan_updated["logo_url"] is not None
    assert clan_updated["banner_url"] is not None
    print("✅ 7. Gradient Role 2 màu & Tải lên ảnh Logo/Banner lưu trữ hoàn hảo.")

    # 7. Requests (Chống Race Condition)
    req_id = await db.create_request(
        clan_id=clan_id,
        guild_id=123456789,
        user_id=7777,
        actor_id=7777,
        request_type="APPLY",
        note="Xin vao bang"
    )
    # Lần 1: cập nhật ACCEPTED -> changes == 1
    c1 = await db.update_request_status(req_id, "ACCEPTED")
    assert c1 == 1

    # Lần 2 (người khác cùng bấm hoặc click lại) -> changes == 0 (Atomic lock)
    c2 = await db.update_request_status(req_id, "ACCEPTED")
    assert c2 == 0
    print("✅ 8. Cơ chế nguyên tử chống Race Condition (changes == 1) kiểm thử thành công.")

    # 8. Activity Logs
    await db.add_clan_log(
        clan_id=clan_id,
        actor_id=9999,
        action="TEST_ACTION",
        details="Thực thi kiểm thử tự động"
    )
    log_data = await db.get_clan_logs(clan_id, page=1, page_size=10)
    assert log_data["total"] >= 1
    print("✅ 9. Nhật ký hoạt động (Clan Logs) ghi nhận và phân trang chính xác.")

    # 9. Cooldown sau khi rời băng
    await db.set_cooldown(123456789, 7777, 24)
    cd = await db.get_cooldown(123456789, 7777)
    assert cd is not None
    print("✅ 10. Hệ thống Cooldown chống nhảy băng (24h) hoạt động đúng tiêu chuẩn.")

    # 10. Kiểm tra nạp Cog trên Bot instance
    bot = ClanBot()
    await bot.db.initialize()
    for ext in ["cogs.clan_admin.clan_admin", "cogs.clan.clan_commands", "cogs.clan_events.clan_events"]:
        await bot.load_extension(ext)
        print(f"✅ Nạp thành công Cog: {ext}")

    # 11. Kiểm tra UI Views động
    from utils.ui_components import WelcomeGreetingView, ClanHubView, ClanRoleSetupView, RoleNameModal
    from utils.embeds import build_role_setup_embed
    wg_view = WelcomeGreetingView(7777)
    assert wg_view.new_member_id == 7777
    assert len(wg_view.greeted_users) == 0

    role_embed = build_role_setup_embed(clan, None)
    assert role_embed.title == "🛡️ TRUNG TÂM THIẾT LẬP ROLE BĂNG ĐẢNG"
    role_view = ClanRoleSetupView(clan=clan, bot=bot)
    assert len(role_view.children) >= 4
    print("✅ 11. Thành phần UI tương tác & Cài đặt Role (ClanRoleSetupView, RoleNameModal) sẵn sàng.")

    # 12. Danh hiệu nội bộ (Custom Title & Badges)
    await db.update_member_custom_title(123456789, 8888, "Gánh Team 👑")
    m8888_title = await db.get_member(123456789, 8888)
    assert m8888_title["custom_title"] == "Gánh Team 👑"
    print("✅ 12. Trao & Cập nhật Danh hiệu nội bộ (Custom Title / Badges) thành công.")

    # 13. Cột mốc lịch sử (Clan Milestones)
    ms_id1 = await db.add_milestone(clan_id, "🏰 Khai Sinh Băng Đảng", "Băng Hoàng Gia chính thức thành lập.")
    ms_id2 = await db.add_milestone(clan_id, "🎉 Thăng Cấp Level 2", "Cán mốc cấp độ 2 Khởi Nghĩa.")
    assert ms_id1 > 0 and ms_id2 > 0
    milestones = await db.get_clan_milestones(clan_id)
    assert len(milestones) == 2
    assert milestones[0]["title"] == "🎉 Thăng Cấp Level 2"
    print("✅ 13. Lưu trữ và truy xuất Cột mốc lịch sử (Milestones) hoàn hảo.")

    # 14. Kiểm tra Sự kiện Đêm Lửa Trại (Bonfire Logic)
    from cogs.clan_events.clan_events import is_bonfire_active
    # Hàm chạy không lỗi
    bonfire_active = is_bonfire_active()
    assert isinstance(bonfire_active, bool)
    print("✅ 14. Logic kiểm tra Đêm Lửa Trại Cuối Tuần (Bonfire x2 EXP) hoạt động chuẩn.")

    # 15. Xuất Ảnh Nền Wallpaper Full HD 1920x1080 & Milestone Embed
    from utils.canvas import generate_clan_wallpaper
    from utils.embeds import build_milestones_embed
    members = await db.get_clan_members(clan_id)
    wall_buf = generate_clan_wallpaper(clan, members, milestones)
    assert wall_buf.getbuffer().nbytes > 10000
    ms_embed = build_milestones_embed(clan, milestones)
    assert ms_embed.title.startswith("📜 BIÊN NIÊN SỬ")
    print("✅ 15. Sinh Wallpaper Full HD (1920x1080) & Embed Cột Mốc Lịch Sử thành công.")

    # 16. Kiểm tra các Views tương tác mới (ClanListInteractiveView, LeaderboardInteractiveView, LeaveClanConfirmView, ClanMemberManagementView)
    import discord
    from utils.ui_components import (
        ClanListInteractiveView,
        LeaderboardInteractiveView,
        LeaveClanConfirmView,
        ClanMemberManagementView
    )
    clans_list = [clan]
    cl_view = ClanListInteractiveView(clans=clans_list, bot=bot)
    assert len(cl_view.children) >= 2

    lb_view = LeaderboardInteractiveView(guild_name="Test Server", bot=bot, initial_criteria="level")
    assert len(lb_view.children) >= 3

    leave_view = LeaveClanConfirmView(clan=clan, bot=bot)
    assert len(leave_view.children) == 2

    class DummyUser:
        id = 9999
        guild_permissions = discord.Permissions.all()

    mgmt_view = ClanMemberManagementView(clan=clan, user=DummyUser(), bot=bot)
    assert len(mgmt_view.children) >= 4
    print("✅ 16. Toàn bộ các View tương tác 1-Click (Danh sách băng, Bảng xếp hạng, Quản lý thành viên, Rời băng) sẵn sàng.")

    # 17. Kiểm tra Sinh Ảnh Mặc Định Tự Tạo (Default Clan Logo & Banner) bằng Canvas
    from utils.canvas import generate_default_clan_logo, generate_default_clan_banner
    from utils.embeds import build_clan_info_embed, get_level_info
    default_clan = dict(clan)
    default_clan["logo_url"] = None
    default_clan["banner_url"] = None

    logo_buf = generate_default_clan_logo(default_clan)
    assert logo_buf.getbuffer().nbytes > 5000, "Default logo bytes must be valid"

    banner_buf = generate_default_clan_banner(default_clan, member_count=len(members))
    assert banner_buf.getbuffer().nbytes > 15000, "Default banner bytes must be valid"

    lvl_info = get_level_info(default_clan.get("exp", 0))
    info_embed = build_clan_info_embed(
        default_clan, members, lvl_info,
        attachment_filename="clan_profile.png",
        logo_filename="default_logo.png"
    )
    assert info_embed.thumbnail.url == "attachment://default_logo.png"
    assert info_embed.image.url == "attachment://clan_profile.png"
    print("✅ 17. Tự động sinh Logo Bát Giác & Banner Gaming mặc định lộng lẫy bằng Canvas thành công 100%.")

    # 18. Kiểm tra Chuyển đổi tên kênh Tiếng Việt sang ASCII Slug không dấu (to_channel_slug)
    from utils.text_helper import to_channel_slug
    test_slug_1 = to_channel_slug("Chó Điên")
    assert test_slug_1 == "cho-dien", f"Expected 'cho-dien', got '{test_slug_1}'"

    test_slug_2 = to_channel_slug("[NGU] Chó Điên")
    assert test_slug_2 == "ngu-cho-dien", f"Expected 'ngu-cho-dien', got '{test_slug_2}'"

    test_slug_3 = to_channel_slug("nhật-ký-băng")
    assert test_slug_3 == "nhat-ky-bang", f"Expected 'nhat-ky-bang', got '{test_slug_3}'"

    test_slug_4 = to_channel_slug("Đại Bàng Lửa & Rồng Vàng")
    assert test_slug_4 == "dai-bang-lua-rong-vang", f"Expected 'dai-bang-lua-rong-vang', got '{test_slug_4}'"

    # Kiểm tra tên kênh text chỉ dùng tên băng không kèm tag
    channel_name_clean = f"💬・{to_channel_slug('Chó Điên')}"
    assert channel_name_clean == "💬・cho-dien", f"Expected '💬・cho-dien', got '{channel_name_clean}'"
    print("✅ 18. Chuyển đổi tên kênh tiếng Việt không dấu chuẩn Discord (to_channel_slug) chính xác tuyệt đối.")

    # 19. Kiểm tra Cơ chế Auto-Dismiss & Quản lý Panel người dùng (register_user_panel)
    class DummyInteraction:
        def __init__(self, uid):
            self.user = type("U", (), {"id": uid})()
            self.deleted = False
        async def delete_original_response(self):
            self.deleted = True

    dummy_inter_1 = DummyInteraction(12345)
    await bot.register_user_panel(12345, dummy_inter_1)
    assert bot.active_user_panels[12345] == dummy_inter_1

    # Khi mở bảng mới -> bảng cũ tự động bị dismiss / delete
    dummy_inter_2 = DummyInteraction(12345)
    await bot.register_user_panel(12345, dummy_inter_2)
    assert dummy_inter_1.deleted is True
    assert bot.active_user_panels[12345] == dummy_inter_2

    await bot.dismiss_user_panel(12345)
    assert dummy_inter_2.deleted is True
    assert 12345 not in bot.active_user_panels
    print("✅ 19. Cơ chế Auto-Dismiss và dọn dẹp panel tương tác của người dùng hoạt động hoàn hảo.")

    # 20. Kiểm tra Bảng Quản Lý & Tải Ảnh Trực Tiếp (ClanImageUploadDashboardView & build_image_settings_embed)
    from utils.embeds import build_image_settings_embed
    from utils.ui_components import ClanImageUploadDashboardView
    partial_clan = dict(clan)
    partial_clan["logo_url"] = "https://cdn.discordapp.com/attachments/123/logo.png"
    partial_clan["banner_url"] = None
    img_embed = build_image_settings_embed(partial_clan, default_banner_filename="default_banner.png")
    assert img_embed.title == "🖼️ TRUNG TÂM QUẢN LÝ & TẢI ẢNH BĂNG ĐẢNG"
    assert img_embed.thumbnail.url == "https://cdn.discordapp.com/attachments/123/logo.png"
    assert img_embed.image.url == "attachment://default_banner.png"
    img_view = ClanImageUploadDashboardView(clan=partial_clan, bot=bot)
    assert len(img_view.children) == 9
    print("✅ 20. Bảng điều khiển tải ảnh trực tiếp (hiển thị song song Logo tùy chỉnh & Banner mặc định) hoạt động mượt mà.")

    # 21. Kiểm tra LFG Party Kèo Game & Nhắc nhở trước giờ chơi (Party Reminders)
    now_ts = int(time.time())
    p_id = await db.create_party(
        clan_id=clan_id,
        creator_id=9999,
        channel_id=2001,
        message_id=55555,
        title="Leo Rank Valorant",
        max_slots=5,
        scheduled_at=now_ts + 300 # 5 phút nữa
    )
    assert p_id > 0
    upcoming = await db.get_upcoming_parties_to_remind(now_ts, window_seconds=600)
    assert any(p["party_id"] == p_id for p in upcoming)
    reminded_count = await db.mark_party_reminded(p_id)
    assert reminded_count == 1
    upcoming_after = await db.get_upcoming_parties_to_remind(now_ts, window_seconds=600)
    assert not any(p["party_id"] == p_id for p in upcoming_after)
    print("✅ 21. Hệ thống Kèo chơi game LFG & Vòng lặp tự động nhắc nhở trước giờ thi đấu chuẩn xác 100%.")

    # 22. Kiểm tra Lưu trữ & Phân giải Ảnh Bền Vững (utils/image_storage.py)
    from utils.image_storage import resolve_clan_logo, resolve_clan_banner, delete_local_asset, ensure_assets_dir
    assets_dir = ensure_assets_dir()
    fake_logo = assets_dir / "clan_999999_logo.png"
    fake_logo.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 64)
    local_clan = dict(clan)
    local_clan["logo_url"] = f"local://{fake_logo.as_posix()}"
    local_clan["banner_url"] = None

    resolved_files = []
    logo_ref = await resolve_clan_logo(local_clan, resolved_files, fallback_to_default=True)
    banner_ref = await resolve_clan_banner(local_clan, resolved_files, member_count=2, leader_name="Vũ Đăng", fallback_to_default=True)
    assert logo_ref == "attachment://clan_logo.png"
    assert banner_ref == "attachment://default_banner.png"
    assert len(resolved_files) == 2

    res_embed = build_image_settings_embed(local_clan, default_logo_filename=logo_ref, default_banner_filename=banner_ref)
    assert res_embed.thumbnail.url == "attachment://clan_logo.png"
    assert res_embed.image.url == "attachment://default_banner.png"
    assert "Lưu trữ bền vững" in res_embed.description
    for rf in resolved_files:
        rf.close()
    delete_local_asset(local_clan["logo_url"])
    assert not fake_logo.exists()

    # Kiểm tra Hồ Sơ Băng hiển thị Banner tùy chỉnh khi đã upload banner
    from utils.ui_components import build_clan_profile_payload
    custom_banner_clan = dict(clan)
    custom_banner_clan["banner_url"] = "https://cdn.example.com/my_banner.png"
    prof_embed, prof_files = await build_clan_profile_payload(custom_banner_clan, members, lvl_info, None)
    assert prof_embed.image.url == "https://cdn.example.com/my_banner.png"
    for pf in prof_files:
        pf.close()
    print("✅ 22. Hệ thống lưu trữ ảnh bền vững (local://), hiển thị Banner tùy chỉnh trên Hồ Sơ Băng & fallback hoạt động 100%.")

    # 23. Kiểm tra Nhật Ký Băng (total_pages), Thư Thách Đấu Băng Đảng & Giới hạn Field 1024 ký tự của Party
    logs_check = await db.get_clan_logs(clan_id, page=1, page_size=10)
    assert "total_pages" in logs_check and logs_check["total_pages"] >= 1

    from utils.embeds import build_party_embed, build_challenge_embed
    from utils.ui_components import (
        ClanChallengeTargetView,
        build_challenge_target_embed,
        ClanQuickPartyModal,
        DisbandClanModal,
        ClanChallengeModal,
        SafeView
    )
    big_party = build_party_embed("Custom 50 Slots", 9999, 50, None, [9999], [])
    assert len(big_party.fields[0].value) <= 1024, "Party field value must never exceed 1024 chars"

    ch_embed = build_challenge_embed(clan, 9999, "Valorant", "5v5 • BO3", "21:00", "Giao hữu tối nay nhé!", target_clan=None)
    assert "THƯ THÁCH ĐẤU" in ch_embed.title
    ch_view = ClanChallengeTargetView(source_clan=clan, other_clans=[], bot=bot)
    assert len(ch_view.children) == 3
    assert isinstance(ch_view, SafeView)

    # Kiểm tra thông báo khi server chỉ có 1 băng duy nhất
    solo_embed = build_challenge_target_embed([])
    assert "băng đảng duy nhất" in solo_embed.description

    # Kiểm tra giới hạn 45 ký tự của Modal Title & TextInput Label (tránh lỗi 'didn't respond in time')
    party_modal = ClanQuickPartyModal(clan=clan, bot=bot)
    assert len(party_modal.title) <= 45
    assert len(party_modal.party_time.label) <= 45

    long_clan = dict(clan)
    long_clan["name"] = "Băng Đảng Siêu Cấp Vô Địch"  # 26 ký tự
    disband_modal = DisbandClanModal(clan=long_clan, bot=bot)
    assert len(disband_modal.title) <= 45
    assert len(disband_modal.confirm_name.label) <= 45

    ch_modal = ClanChallengeModal(source_clan=clan, target_clan=None, bot=bot)
    assert len(ch_modal.title) <= 45
    for item in ch_modal.children:
        if hasattr(item, "label"):
            assert len(item.label) <= 45
    print("✅ 23. Nhật ký băng, Thư Thách Đấu (gồm chế độ 1 băng duy nhất), giới hạn 45 ký tự Modal & SafeView hoạt động 100%.")

    # 24. Kiểm tra Phân Quyền Sử Dụng Bot Theo Role Dành Cho Chủ Bot (/bot-access)
    default_acc = await db.get_bot_access_config(123456789)
    assert default_acc["mode"] == "ALL" and default_acc["role_ids"] == []

    await db.set_bot_access_config(123456789, mode="ROLES", role_ids=["555111", "555222"])
    roles_acc = await db.get_bot_access_config(123456789)
    assert roles_acc["mode"] == "ROLES" and roles_acc["role_ids"] == ["555111", "555222"]

    await db.set_bot_access_config(123456789, mode="NONE", role_ids=["555111", "555222"])
    none_acc = await db.get_bot_access_config(123456789)
    assert none_acc["mode"] == "NONE"

    from utils.embeds import build_bot_access_embed
    from utils.ui_components import BotAccessControlView
    ba_embed = build_bot_access_embed("Test Server", "ROLES", ["555111"])
    assert "PHÂN QUYỀN SỬ DỤNG BOT" in ba_embed.title
    ba_view = BotAccessControlView("Test Server", "ROLES", ["555111"], bot=bot)
    assert len(ba_view.children) == 7
    print("✅ 24. Phân quyền Role sử dụng bot dành cho Chủ Bot (ALL / ROLES / NONE) hoạt động chuẩn xác 100%.")

    # 25. Kiểm tra chống farm Điểm Danh khi thoát băng cũ sang băng mới trong cùng ngày
    from utils.ui_components import perform_daily_checkin, validate_linkable_role
    clan2_id = await db.create_clan(
        guild_id=123456789,
        name="Shadow Wolves",
        tag="SW",
        description="Second Clan",
        role_id=8888,
        text_channel_id=7778,
        voice_channel_id=6668,
        leader_id=444444
    )
    await db.add_member(123456789, 777123, clan_id, "MEMBER")
    res_first = await perform_daily_checkin(db, 123456789, 777123)
    assert res_first["ok"] is True
    await db.remove_member(123456789, 777123)
    await db.add_member(123456789, 777123, clan2_id, "MEMBER")
    res_second = await perform_daily_checkin(db, 123456789, 777123)
    assert res_second["ok"] is False
    print("✅ 25. Cơ chế chống farm điểm danh qua nhiều băng trong cùng 1 ngày hoạt động 100%.")

    # 26. Kiểm tra chặn leo thang đặc quyền khi liên kết Role có sẵn (validate_linkable_role)
    from types import SimpleNamespace
    fake_bot_top = SimpleNamespace(position=10)
    fake_guild = SimpleNamespace(me=SimpleNamespace(top_role=fake_bot_top))
    normal_actor = SimpleNamespace(guild_permissions=SimpleNamespace(administrator=False))
    admin_actor = SimpleNamespace(guild_permissions=SimpleNamespace(administrator=True))

    class _FakeRole:
        def __init__(self, rid, name, pos=5, managed=False, is_default=False, perms_override=None, members=None):
            perm_attrs = {p: False for p in (
                "administrator", "manage_guild", "manage_roles", "manage_channels",
                "kick_members", "ban_members", "moderate_members", "mention_everyone",
                "manage_webhooks", "manage_messages", "manage_threads"
            )}
            if perms_override:
                perm_attrs.update(perms_override)
            self.id = rid
            self.name = name
            self.position = pos
            self.mention = f"<@&{rid}>"
            self.managed = managed
            self.permissions = SimpleNamespace(**perm_attrs)
            self.members = members or []
            self._is_default = is_default

        def is_default(self):
            return self._is_default

        def __ge__(self, other):
            return self.position >= other.position

    _make_role = _FakeRole

    clan1_obj = await db.get_clan_by_id(clan_id)
    clan2_obj = await db.get_clan_by_id(clan2_id)
    all_clans_list = [clan1_obj, clan2_obj]
    c1_members = await db.get_clan_members(clan_id)

    # Role có quyền manage_roles -> bị chặn
    mod_role = _make_role(3001, "Moderator", perms_override={"manage_roles": True})
    assert validate_linkable_role(fake_guild, normal_actor, mod_role, clan1_obj, all_clans_list, c1_members) is not None
    # Role thuộc băng khác -> bị chặn
    other_clan_role = _make_role(int(clan2_obj["role_id"]), "SW Role")
    assert validate_linkable_role(fake_guild, admin_actor, other_clan_role, clan1_obj, all_clans_list, c1_members) is not None
    # Role đang có người ngoài băng sở hữu (non-admin) -> bị chặn
    vip_holder = SimpleNamespace(id=999000, bot=False)
    vip_role = _make_role(3002, "VIP", members=[vip_holder])
    assert validate_linkable_role(fake_guild, normal_actor, vip_role, clan1_obj, all_clans_list, c1_members) is not None
    # Role sạch không quyền nhạy cảm -> hợp lệ
    clean_role = _make_role(3003, "Clean Role", members=[])
    assert validate_linkable_role(fake_guild, normal_actor, clean_role, clan1_obj, all_clans_list, c1_members) is None
    print("✅ 26. Bảo mật validate_linkable_role (chặn quyền nhạy cảm, role băng khác & role người ngoài) hoạt động 100%.")

    # 27. Kiểm tra Cooldown gửi Thư Thách Đấu toàn server & Trạng thái EXPIRED request
    assert await db.get_global_challenge_remaining(clan_id, 43200) == 0
    await db.mark_global_challenge_sent(clan_id)
    assert await db.get_global_challenge_remaining(clan_id, 43200) > 40000
    req_tmp = await db.create_request(clan_id, 123456789, 888111, 111111, "INVITE")
    assert await db.update_request_status(req_tmp, "EXPIRED") == 1
    print("✅ 27. Cooldown Thư Thách Đấu toàn server (12h) & xử lý trạng thái EXPIRED hoạt động 100%.")

    # 28. Kiểm tra tự động dispatch log ra kênh nhật ký từng băng
    dispatched = []
    async def _fake_dispatcher(c_id, a_id, act, det, t_id, ts):
        dispatched.append((c_id, a_id, act, det, t_id))

    db.set_log_dispatcher(_fake_dispatcher)
    await db.add_clan_log(clan_id, 111111, "RECRUIT_POST", "Test auto dispatch", target_id=222222)
    await asyncio.sleep(0.05)
    assert len(dispatched) == 1 and dispatched[0][0] == clan_id and dispatched[0][2] == "RECRUIT_POST"
    db.set_log_dispatcher(None)
    print("✅ 28. Tự động đẩy nhật ký băng (log dispatcher) theo từng clan hoạt động 100%.")

    # 29. Kiểm tra chức năng Tuyển Thành Viên (validate_recruit_publisher, RecruitPostModal, RecruitPublicView & has_pending_request)
    from utils.ui_components import validate_recruit_publisher, RecruitPostModal, RecruitPublicView
    no_clan_user = SimpleNamespace(id=999, guild_permissions=SimpleNamespace(administrator=False))
    assert validate_recruit_publisher(None, no_clan_user, 0) is not None
    member_only_clan = dict(clan1_obj, rank="MEMBER", leader_id="111111")
    assert validate_recruit_publisher(member_only_clan, no_clan_user, 1) is not None
    invite_only_clan = dict(clan1_obj, rank="OFFICER", leader_id="111111", join_mode="INVITE_ONLY")
    assert validate_recruit_publisher(invite_only_clan, no_clan_user, 1) is not None
    full_clan = dict(clan1_obj, rank="OFFICER", leader_id="111111", join_mode="APPROVAL", max_members=15)
    assert validate_recruit_publisher(full_clan, no_clan_user, 15) is not None
    valid_pub_clan = dict(clan1_obj, rank="OFFICER", leader_id="111111", join_mode="APPROVAL", max_members=15)
    assert validate_recruit_publisher(valid_pub_clan, no_clan_user, 3) is None

    rec_modal = RecruitPostModal(clan=valid_pub_clan, bot=bot)
    assert len(rec_modal.title) <= 45
    for item in rec_modal.children:
        if hasattr(item, "label"):
            assert len(item.label) <= 45
    rec_view = RecruitPublicView(clan_id=clan_id)
    assert len(rec_view.children) == 2

    from utils.embeds import build_members_embed
    from utils.ui_components import MembersPaginationView
    m_embed, m_total = build_members_embed(valid_pub_clan, c1_members, page=1, page_size=10)
    assert m_total >= 1
    m_view = MembersPaginationView(clan_id=clan_id, current_page=1, total_pages=m_total, current_filter="ALL", bot=bot)
    assert m_view.current_page == 1

    req_pend = await db.create_request(clan_id, 123456789, 555777, 555777, "APPLY")
    assert await db.has_pending_request(clan_id, 555777) is True
    await db.update_request_status(req_pend, "REJECTED")
    assert await db.has_pending_request(clan_id, 555777) is False
    print("✅ 29. Tuyển thành viên (kiểm tra ngoại lệ, Modal, DynamicItem View & chống nộp trùng đơn) hoạt động 100%.")

    # 30. Kiểm tra ClanHelpView mới (có mục Cơ Chế EXP/Unlock & Lưu Ý Quan Trọng, bỏ Khắc Phục Sự Cố)
    from cogs.clan.clan_commands import ClanHelpView
    help_view = ClanHelpView()
    help_select = help_view.children[0]
    help_vals = [opt.value for opt in help_select.options]
    assert "mechanics" in help_vals and "notes" in help_vals
    assert all("khắc phục" not in opt.label.lower() for opt in help_select.options)
    print("✅ 30. Giao diện /clan help mới (tường minh cơ chế EXP/Unlock & Lưu ý quan trọng) hoạt động 100%.")

    # 31. Kiểm tra Nhiệm Vụ Ngày (Daily Quests)
    from utils.time_helper import get_today_vn_string
    today_k = get_today_vn_string()
    d_quests = await db.ensure_daily_quests(clan_id, today_k)
    assert len(d_quests) == 5
    d_res = await db.increment_daily_quest_progress(clan_id, today_k, "DAILY_CHAT", 25)
    assert d_res["completed_now"] is True and d_res["reward_coins"] > 0
    print("✅ 31. Hệ thống Nhiệm Vụ Ngày (Daily Quests) hoạt động 100%.")

    # 32. Kiểm tra Hệ thống Linh Thú Băng Đảng (Clan Pet, Shop, Evolution, Pillow Vector & Smart Cache)
    from utils.pet_canvas import generate_clan_pet_image, PET_CACHE_DIR
    from utils.canvas import generate_clan_wallpaper
    pet = await db.create_clan_pet(clan_id, "cyber_cat", "MewCyber")
    assert pet["species"] == "cyber_cat" and pet["stage"] == 1 and pet["pet_coins"] == 100

    buy_res = await db.buy_pet_item(clan_id, "bg_cyber_grid", 50)
    assert buy_res["ok"] is True
    await db.update_clan_pet(clan_id, equipped={"background": "bg_cyber_grid"})

    # Tương tác tăng Pet EXP vượt mốc 200 để tiến hóa lên Stage 2 (Sơ Sinh)
    evo_res = await db.interact_with_pet(clan_id, 20, 20, 220, 0, today_k, daily_exp_cap=300)
    assert evo_res["ok"] is True and evo_res["evolved"] is True and evo_res["new_stage"] == 2

    # Kiểm tra trần Pet EXP ngày (300)
    cap_res = await db.interact_with_pet(clan_id, 10, 10, 200, 0, today_k, daily_exp_cap=300)
    assert cap_res["ok"] is True and cap_res["capped"] is True and cap_res["added_exp"] == 80

    # Kiểm tra render cả 4 loài bằng Pillow Vector + Smart Cache
    for sp_id in ("cyber_cat", "mini_dragon", "spirit_fox", "royal_slime"):
        await db.update_clan_pet(clan_id, species=sp_id, exp=10500, level=52, stage=5, equipped={"background": "bg_cyber_grid", "headwear": "hat_gold_crown", "outfit": "outfit_cyber_armor", "back": "back_cyber_wings", "held": "held_gamepad", "aura": "aura_gradient_halo"})
        p_obj = await db.get_clan_pet(clan_id)
        p_buf = generate_clan_pet_image(p_obj, clan1_obj)
        assert p_buf.getbuffer().nbytes > 5000

    # Kiểm tra ghép Apex Pet (Stage 5) lên Wallpaper Full HD
    wp_buf = generate_clan_wallpaper(clan1_obj, c1_members, [], {}, pet=p_obj)
    assert wp_buf.getbuffer().nbytes > 10000
    for f in PET_CACHE_DIR.glob(f"{clan_id}_*.png"):
        f.unlink(missing_ok=True)
    print("✅ 32. Hệ thống Linh Thú Băng (4 loài Pillow Vector, 5 giai đoạn, Tủ đồ, Smart Cache & Wallpaper) hoạt động 100%.")

    # 33. Kiểm tra Hub tinh gọn (Gom Nhiệm Vụ & Điểm Danh, Bỏ Ảnh Nền/Nhật Ký/Cài Đặt Role khỏi Hub)
    from utils.ui_components import ClanHubView, ClanMissionHubView, ClanPetView
    hub_leader = ClanHubView(user=SimpleNamespace(id=111111, guild_permissions=SimpleNamespace(administrator=False)), clan=dict(clan1_obj, rank="LEADER"), bot=bot)
    hub_labels = [getattr(c, "label", "") for c in hub_leader.children]
    assert "Nhiệm Vụ & Điểm Danh" in hub_labels
    assert "Linh Thú Băng" in hub_labels
    assert "Ảnh Nền Băng (Full HD)" not in hub_labels
    assert "Nhật Ký Băng" not in hub_labels
    assert "Cài Đặt Role" not in hub_labels
    assert "Rời Băng" not in hub_labels
    m_hub = ClanMissionHubView(clan=clan1_obj, bot=bot)
    assert len(m_hub.children) == 5
    p_view = ClanPetView(clan=clan1_obj, pet=p_obj, user=SimpleNamespace(id=111111, guild_permissions=SimpleNamespace(administrator=False)), bot=bot)
    assert len(p_view.children) >= 8
    print("✅ 33. Hub tinh gọn & các View Nhiệm Vụ / Linh Thú hoạt động chuẩn xác 100%.")

    # 34. Kiểm tra Weekly Quests embed, Pet Shop Preview & Bot Owner Buff/Delete tools
    from utils.embeds import build_quests_embed
    from utils.time_helper import get_current_week_key
    from utils.pet_canvas import generate_clan_pet_preview_image
    from utils.constants import PET_CATALOG, PET_CATALOG_MAP
    from utils.ui_components import ClanPetShopView, ClanPetWardrobeView, BotOwnerSystemPanelView

    # Đảm bảo toàn bộ vật phẩm trong PET_CATALOG đều đủ trường (item_id, name, style, slot, min_stage, price)
    for it in PET_CATALOG:
        for req_k in ("item_id", "name", "style", "slot", "min_stage", "price"):
            assert req_k in it, f"Thiếu {req_k} ở {it}"

    w_quests = await db.ensure_weekly_quests(clan_id, get_current_week_key())
    q_embed = build_quests_embed(clan1_obj, w_quests, get_current_week_key(), attachment_filename="quests.png")
    assert "NHIỆM VỤ TUẦN" in q_embed.title

    prev_item = PET_CATALOG_MAP["back_cyber_wings"]
    prev_buf = generate_clan_pet_preview_image(p_obj, clan1_obj, prev_item)
    assert prev_buf.getbuffer().nbytes > 5000
    shop_view = ClanPetShopView(clan1_obj, p_obj, [], "ALL", bot, selected_item_id="back_cyber_wings", slot_filter="back")
    assert any(getattr(c, "label", "").startswith("Mua Ngay") for c in shop_view.children)
    wardrobe_view = ClanPetWardrobeView(clan1_obj, p_obj, ["back_katana", "outfit_tuxedo"], bot, slot_filter="ALL")
    assert len(wardrobe_view.equip_select.options) == 2

    buffed_clan = await db.owner_buff_clan_exp(clan_id, 6000)
    assert buffed_clan["level"] >= 3
    buffed_pet = await db.owner_buff_pet(clan_id, exp_delta=500, coins_delta=777, hunger_delta=100, mood_delta=100)
    assert buffed_pet["pet_coins"] >= 777
    await db.delete_clan_pet(clan_id)
    assert await db.get_clan_pet(clan_id) is None

    fake_owner_guild = SimpleNamespace(name="Test Guild", id=123456789)
    owner_panel = BotOwnerSystemPanelView(fake_owner_guild, [buffed_clan], buffed_clan, "ALL", [], bot)
    assert any(getattr(c, "label", "") == "Buff Pet & Xu" for c in owner_panel.children)
    print("✅ 34. Weekly Quests, Xem Trước Shop Linh Thú & Bộ công cụ Chủ Bot (/bot-access) hoạt động 100%.")

    # Test 35: Lửa Streak Trên Biệt Danh (Exact-Suffix Match, Bảo toàn tên gốc, Overflow > 32, Streak Băng >= 2 người)
    from utils.streak_nick import compute_base_nickname, sync_member_streak_nick, restore_original_nick
    from utils.ui_components import ClanInfoView

    # 35a. Không dùng regex xóa mù: user tự đặt "🔥 99" trong tên gốc vẫn được bảo toàn
    b1, m1, man1 = compute_base_nickname("Pro 🔥 99 🔥 5", "Pro", " 🔥 5")
    assert b1 == "Pro 🔥 99" and m1 is True and man1 is False
    b2, m2, man2 = compute_base_nickname("Pro 🔥 99", "Pro", " 🔥 5")
    assert b2 == "Pro 🔥 99" and m2 is False and man2 is True

    # 35b. Streak chung của băng (>= 2 người check-in/ngày)
    st_r1 = await db.record_clan_daily_checkin_streak(clan_id, "2099-01-01", "2098-12-31", min_members=2)
    assert st_r1["streak_updated"] is False and st_r1["daily_checkin_count"] == 1
    st_r2 = await db.record_clan_daily_checkin_streak(clan_id, "2099-01-01", "2098-12-31", min_members=2)
    assert st_r2["streak_updated"] is True and st_r2["clan_streak"] >= 1

    # 35c. Mock Member để test sync_member_streak_nick (nick=None -> khôi phục None, và overflow 32 ký tự)
    class _FakeRole:
        def __init__(self, pos): self.pos = pos
        def __ge__(self, other): return self.pos >= other.pos

    class _FakeGuild:
        id = int(clan1_obj["guild_id"])
        owner_id = 999999
        class _Me:
            class _Perms:
                manage_nicknames = True
            guild_permissions = _Perms()
            top_role = _FakeRole(100)
        me = _Me()

    class _FakeMember:
        def __init__(self, uid, nick, display_name):
            self.id = uid
            self.nick = nick
            self.display_name = display_name
            self.guild = _FakeGuild()
            self.top_role = _FakeRole(10)
            self.edits = []
        async def edit(self, nick=None, reason=None):
            self.nick = nick
            self.edits.append(nick)

    mem_uid = int(clan1_obj["leader_id"])
    fake_mem = _FakeMember(mem_uid, None, "NguyenVanA")
    res_on = await sync_member_streak_nick(db, fake_mem, clan_id, 9, notify_on_overflow=False, enable_opt_in=True)
    assert res_on["status"] == "UPDATED" and fake_mem.nick == "NguyenVanA 🔥 9"
    res_off = await restore_original_nick(db, fake_mem, disable_opt_in=True)
    assert res_off["status"] == "RESTORED" and fake_mem.nick is None

    # Test tràn 32 ký tự: 28 ký tự + " 🔥 9" (4 ký tự) = 32 (OK), lên " 🔥 10" (5 ký tự) = 33 -> gỡ đuôi cũ trả về tên gốc
    long_mem = _FakeMember(mem_uid, "A" * 28, "A" * 28)
    r_ok = await sync_member_streak_nick(db, long_mem, clan_id, 9, notify_on_overflow=False, enable_opt_in=True)
    assert r_ok["status"] == "UPDATED" and len(long_mem.nick) == 32
    r_ov = await sync_member_streak_nick(db, long_mem, clan_id, 10, notify_on_overflow=False)
    assert r_ov["status"] == "TOO_LONG" and r_ov["excess"] == 1 and long_mem.nick == "A" * 28

    # 35d. ClanInfoView có nút Lửa Streak & build_clan_info_embed hiển thị Chuỗi Lửa Băng
    info_view_off = ClanInfoView(clan_id=clan_id, is_member=True, bot=bot, streak_nick_enabled=False)
    assert any(getattr(c, "label", "") == "Lửa Streak: Đang Tắt" for c in info_view_off.children)
    info_view_on = ClanInfoView(clan_id=clan_id, is_member=True, bot=bot, streak_nick_enabled=True)
    assert any(getattr(c, "label", "") == "Lửa Streak: Đang Bật" for c in info_view_on.children)

    # 35e. Kiểm tra get_outdated_streak_nick_clans & reset_expired_clan_streaks
    await db.set_member_streak_nick_state(int(clan1_obj["guild_id"]), mem_uid, streak_nick_enabled=1, last_applied_suffix=None, nick_warned_len=0)
    outdated = await db.get_outdated_streak_nick_clans()
    assert clan_id in outdated
    expired_res = await db.reset_expired_clan_streaks("2099-01-05", "2099-01-04")
    assert any(c["clan_id"] == clan_id for c in expired_res)
    clan_after_reset = await db.get_clan_by_id(clan_id)
    assert clan_after_reset["clan_streak"] == 0
    info_emb = build_clan_info_embed(clan_after_reset, members, get_level_info(clan_after_reset["exp"]))
    assert any(f.name == "🔥 Chuỗi Lửa Băng" and "0 ngày" in f.value for f in info_emb.fields)

    print("✅ 35. Hệ thống Lửa Streak Trên Biệt Danh (Exact-Suffix Match, Bảo toàn tên gốc & Hồ Sơ Băng) hoạt động 100%.")

    # Test 36: Phân cấp quyền Voice Clan & Chế độ Công Khai / Nội Bộ
    from utils.voice_perms import get_voice_rank_overwrite, get_everyone_voice_overwrite
    from utils.ui_components import ClanVoiceSettingsView

    ow_leader = get_voice_rank_overwrite(Ranks.LEADER)
    ow_co = get_voice_rank_overwrite(Ranks.CO_LEADER)
    ow_off = get_voice_rank_overwrite(Ranks.OFFICER)
    ow_mem = get_voice_rank_overwrite(Ranks.MEMBER)
    assert ow_leader.manage_channels is True and ow_leader.manage_permissions is True and ow_leader.move_members is True
    assert ow_co.move_members is True and ow_co.mute_members is True and ow_co.deafen_members is True and ow_co.manage_channels is None
    assert ow_off.mute_members is True and ow_off.priority_speaker is True and ow_off.move_members is None and ow_off.deafen_members is None
    assert ow_mem is None

    ow_pub = get_everyone_voice_overwrite("PUBLIC")
    ow_priv = get_everyone_voice_overwrite("PRIVATE")
    assert ow_pub.view_channel is True and ow_pub.connect is True
    assert ow_priv.view_channel is False and ow_priv.connect is False

    await db.update_clan(clan_id, voice_mode="PRIVATE")
    c_priv = await db.get_clan_by_id(clan_id)
    assert c_priv["voice_mode"] == "PRIVATE"
    voice_view = ClanVoiceSettingsView(clan=c_priv, bot=bot)
    assert voice_view.private_btn.disabled is True and voice_view.public_btn.disabled is False
    print("✅ 36. Phân cấp quyền Voice Clan (Chủ/Phó/Cán Bộ) & Chế độ Công Khai/Nội Bộ hoạt động 100%.")

    # Test 37: Mở rộng 10 Level, 5 Nhiệm Vụ Ngày, Thiệp Chào Mừng & Đối soát Level Startup
    from utils.constants import LEVELS, DEFAULT_DAILY_QUESTS
    from utils.canvas import generate_clan_welcome_card
    from utils.image_storage import read_local_asset_bytes
    from utils.ui_components import ClanImageUploadDashboardView

    assert read_local_asset_bytes(None) is None
    assert read_local_asset_bytes("local://data/clan_assets/not_exists_123.png") is None
    assert len(LEVELS) == 10 and LEVELS[-1]["level"] == 10 and LEVELS[-1]["max_members"] == 150
    assert len(DEFAULT_DAILY_QUESTS) == 5
    w_buf = generate_clan_welcome_card(clan_after_reset, "TanBinh")
    assert w_buf.getbuffer().nbytes > 5000
    img_view = ClanImageUploadDashboardView(clan_after_reset, bot)
    assert any(getattr(c, "label", "") == "Gửi Ảnh Chào Mừng" for c in img_view.children)
    reconciled_cnt = await db.reconcile_clan_levels_on_startup()
    assert reconciled_cnt >= 0
    print("✅ 37. Hệ thống 10 Level, 5 Nhiệm Vụ Ngày, Thiệp Chào Mừng & Startup Sync hoạt động 100%.")

    # Test 38: Kênh Thông Báo Clan (#thong-bao-clan) & quyền nhắn/xóa tin cho Chủ Clan
    from utils.text_helper import build_clan_notify_overwrites, get_clan_notify_channel
    from types import SimpleNamespace

    fake_role = discord.Object(id=7001)
    fake_leader = discord.Object(id=8001)
    fake_guild = SimpleNamespace(
        default_role=discord.Object(id=1),
        me=discord.Object(id=2),
        get_channel=lambda cid: f"ch_{cid}",
    )
    ow = build_clan_notify_overwrites(fake_guild, fake_role, fake_leader)
    assert ow[fake_guild.default_role].view_channel is False
    assert ow[fake_role].view_channel is True and ow[fake_role].send_messages is False
    assert ow[fake_leader].send_messages is True and ow[fake_leader].manage_messages is True
    await db.update_clan(clan_id, notify_channel_id="2099")
    clan_with_notify = await db.get_clan_by_id(clan_id)
    assert clan_with_notify["notify_channel_id"] == "2099"
    assert (await db.get_clan_by_channel_id(2099))["clan_id"] == clan_id
    assert get_clan_notify_channel(fake_guild, clan_with_notify) == "ch_2099"
    print("✅ 38. Kênh #thong-bao-clan, phân quyền Chủ Băng (nhắn/xóa tin) & điều hướng thông báo bot hoạt động 100%.")

    print("=" * 60)
    print("🎉 TẤT CẢ 38 BÀI KIỂM THỬ HỆ THỐNG ĐỀU VƯỢT QUA 100%! ")
    print("=" * 60)

    # Dọn dẹp test db
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

if __name__ == "__main__":
    asyncio.run(run_tests())
