"""
Hệ thống phân cấp quyền hạn & chế độ truy cập cho Kênh Voice Băng Đảng:
- Chế độ truy cập (voice_mode):
  + PUBLIC (Mặc định): @everyone nhìn thấy & vào giao lưu tự do.
  + PRIVATE: Chỉ thành viên có Role Băng mới nhìn thấy & vào Voice.
- Phân cấp quyền hạn trong Voice theo chức vụ:
  + LEADER (Chủ Băng): Toàn quyền phòng Voice (manage_channels, manage_permissions, move/mute/deafen, priority_speaker).
  + CO_LEADER (Phó Băng): Điều phối cấp cao (move_members, mute_members, deafen_members, priority_speaker).
  + OFFICER (Cán Bộ): Giữ trật tự cơ bản (mute_members, priority_speaker).
  + MEMBER (Thành Viên): Quyền thoại chuẩn qua Role Băng.
"""

from typing import Any, Dict, List, Optional
import discord

from utils.constants import Ranks
from utils.logger import setup_logging

logger = setup_logging("VoicePerms")

VOICE_MODE_PUBLIC = "PUBLIC"
VOICE_MODE_PRIVATE = "PRIVATE"


def get_voice_rank_overwrite(rank: str) -> Optional[discord.PermissionOverwrite]:
    """Trả về PermissionOverwrite riêng trên kênh Voice theo cấp bậc; MEMBER dùng quyền chung của Role Băng."""
    if rank == Ranks.LEADER:
        return discord.PermissionOverwrite(
            view_channel=True,
            connect=True,
            speak=True,
            stream=True,
            use_voice_activation=True,
            priority_speaker=True,
            mute_members=True,
            deafen_members=True,
            move_members=True,
            manage_channels=True,
            manage_permissions=True,
        )
    if rank == Ranks.CO_LEADER:
        return discord.PermissionOverwrite(
            view_channel=True,
            connect=True,
            speak=True,
            stream=True,
            use_voice_activation=True,
            priority_speaker=True,
            mute_members=True,
            deafen_members=True,
            move_members=True,
        )
    if rank == Ranks.OFFICER:
        return discord.PermissionOverwrite(
            view_channel=True,
            connect=True,
            speak=True,
            stream=True,
            use_voice_activation=True,
            priority_speaker=True,
            mute_members=True,
        )
    return None


def get_everyone_voice_overwrite(voice_mode: str) -> discord.PermissionOverwrite:
    if (voice_mode or VOICE_MODE_PUBLIC).upper() == VOICE_MODE_PRIVATE:
        return discord.PermissionOverwrite(view_channel=False, connect=False)
    return discord.PermissionOverwrite(view_channel=True, connect=True, speak=True, use_voice_activation=True)


def get_clan_role_voice_overwrite() -> discord.PermissionOverwrite:
    return discord.PermissionOverwrite(
        view_channel=True,
        connect=True,
        speak=True,
        stream=True,
        use_voice_activation=True,
    )


def build_clan_voice_overwrites(
    guild: discord.Guild,
    clan_role: Optional[discord.Role],
    voice_mode: str = VOICE_MODE_PUBLIC,
    members: Optional[List[Dict[str, Any]]] = None,
    leader_member: Optional[discord.Member] = None,
) -> Dict[Any, discord.PermissionOverwrite]:
    """Tạo dict overwrites đầy đủ khi khởi tạo kênh Voice mới (Voice 1 hoặc Voice 2)."""
    overwrites: Dict[Any, discord.PermissionOverwrite] = {
        guild.default_role: get_everyone_voice_overwrite(voice_mode),
        guild.me: discord.PermissionOverwrite(
            view_channel=True,
            connect=True,
            manage_channels=True,
            manage_permissions=True,
            move_members=True,
            mute_members=True,
            deafen_members=True,
        ),
    }
    if clan_role:
        overwrites[clan_role] = get_clan_role_voice_overwrite()
    if leader_member:
        ow = get_voice_rank_overwrite(Ranks.LEADER)
        if ow:
            overwrites[leader_member] = ow
    if members:
        for m in members:
            ow = get_voice_rank_overwrite(m.get("rank", Ranks.MEMBER))
            if not ow:
                continue
            gm = guild.get_member(int(m["user_id"]))
            if gm:
                overwrites[gm] = ow
    return overwrites


async def sync_clan_voice_permissions(
    guild: discord.Guild,
    clan: Dict[str, Any],
    members: Optional[List[Dict[str, Any]]] = None,
    db: Any = None,
) -> int:
    """Đồng bộ chế độ Công Khai/Nội Bộ và phân cấp quyền Chủ Băng/Cán Bộ lên toàn bộ kênh Voice của băng."""
    if members is None and db is not None:
        members = await db.get_clan_members(clan["clan_id"])
    members = members or []

    voice_mode = (clan.get("voice_mode") or VOICE_MODE_PUBLIC).upper()
    clan_role = guild.get_role(int(clan["role_id"])) if clan.get("role_id") else None
    rank_by_uid = {int(m["user_id"]): m.get("rank", Ranks.MEMBER) for m in members}
    rank_by_uid[int(clan["leader_id"])] = Ranks.LEADER

    updated_channels = 0
    for ch_key in ("voice_channel_id", "extra_voice_channel_id"):
        ch_id = clan.get(ch_key)
        if not ch_id:
            continue
        ch = guild.get_channel(int(ch_id))
        if not ch:
            continue
        try:
            await ch.set_permissions(
                guild.default_role,
                overwrite=get_everyone_voice_overwrite(voice_mode),
                reason=f"Đồng bộ chế độ Voice băng ({voice_mode})",
            )
            await ch.set_permissions(
                guild.me,
                view_channel=True,
                connect=True,
                manage_channels=True,
                manage_permissions=True,
                move_members=True,
                mute_members=True,
                deafen_members=True,
                reason="Đảm bảo quyền quản lý Voice cho Bot",
            )
            if clan_role:
                await ch.set_permissions(
                    clan_role,
                    overwrite=get_clan_role_voice_overwrite(),
                    reason="Đồng bộ quyền Role Băng cho Voice",
                )

            # Gỡ overwrite cá nhân cũ nếu thành viên đã bị giáng chức về MEMBER hoặc rời băng
            for target in list(ch.overwrites.keys()):
                if isinstance(target, discord.Member) and target.id != guild.me.id:
                    rk = rank_by_uid.get(target.id)
                    if rk not in (Ranks.LEADER, Ranks.CO_LEADER, Ranks.OFFICER):
                        await ch.set_permissions(target, overwrite=None, reason="Gỡ quyền Voice cán bộ cũ")

            # Cấp đúng overwrite theo cấp bậc cho LEADER / CO_LEADER / OFFICER
            for uid, rk in rank_by_uid.items():
                ow = get_voice_rank_overwrite(rk)
                if not ow:
                    continue
                gm = guild.get_member(uid)
                if gm:
                    await ch.set_permissions(gm, overwrite=ow, reason=f"Phân cấp quyền Voice ({rk})")

            updated_channels += 1
        except Exception as e:
            logger.warning(f"Không thể đồng bộ quyền Voice kênh {ch_id}: {e}")
    return updated_channels


async def sync_member_voice_permission(
    guild: discord.Guild,
    clan: Dict[str, Any],
    member: discord.Member,
    new_rank: Optional[str],
):
    """Cập nhật nhanh quyền Voice cho 1 thành viên khi thăng/giáng chức, chuyển quyền hoặc rời băng."""
    ow = get_voice_rank_overwrite(new_rank) if new_rank else None
    for ch_key in ("voice_channel_id", "extra_voice_channel_id"):
        ch_id = clan.get(ch_key)
        if not ch_id:
            continue
        ch = guild.get_channel(int(ch_id))
        if not ch:
            continue
        try:
            await ch.set_permissions(member, overwrite=ow, reason=f"Cập nhật quyền Voice ({new_rank or 'REMOVED'})")
        except Exception as e:
            logger.warning(f"Không thể cập nhật quyền Voice cho {member.id} trên kênh {ch_id}: {e}")
