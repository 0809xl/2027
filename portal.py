"""Time-gated portal schedule and bilingual notice messages (UTC+8)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Literal

from config_store import load_live_config, parse_portal_datetime

LanguageCode = Literal["en", "zh"]
PortalStatus = Literal["before_open", "newyear_open", "cny_unavailable", "cny_open"]

# All schedule timestamps use UTC+8 (Singapore / Malaysia / China Standard Time)
# so deployments on UTC cloud servers (e.g., Streamlit Community Cloud) stay exact.
PORTAL_TZ = timezone(timedelta(hours=8))

PORTAL_OPEN_AT = datetime(2026, 12, 31, 23, 0, 0, tzinfo=PORTAL_TZ)
PORTAL_CLOSE_AT = datetime(2027, 1, 20, 23, 59, 0, tzinfo=PORTAL_TZ)
CNY_OPEN_AT = datetime(2027, 2, 5, 20, 0, 0, tzinfo=PORTAL_TZ)

ADMIN_NEWYEAR_USERNAME = "admintest"
ADMIN_CNY_USERNAME = "admintestcny"
ADMIN_EDIT_USERNAME = "adminedit"


def current_portal_time() -> datetime:
    """Return the current timezone-aware datetime in UTC+8."""
    return datetime.now(PORTAL_TZ)


def is_admin_newyear_user(user_name: str) -> bool:
    """Return True if the username grants immediate access to the New Year portal."""
    return user_name.strip().lower() == ADMIN_NEWYEAR_USERNAME


def is_admin_cny_user(user_name: str) -> bool:
    """Return True if the username grants immediate access to the CNY 2027 portal."""
    return user_name.strip().lower() == ADMIN_CNY_USERNAME


def is_admin_edit_user(user_name: str) -> bool:
    """Return True if the username opens the secret admin configuration editor."""
    return user_name.strip().lower() == ADMIN_EDIT_USERNAME


def get_schedule_settings(
    config: dict[str, Any] | None = None,
) -> tuple[bool, bool, bool, datetime, datetime, datetime]:
    """Return (use_auto_schedule, newyear_locked, cny_locked, ny_open, ny_close, cny_open)."""
    cfg = config if isinstance(config, dict) else load_live_config()
    sched = cfg.get("schedule") if isinstance(cfg.get("schedule"), dict) else {}

    if "use_auto_schedule" in sched:
        use_auto = bool(sched.get("use_auto_schedule"))
        ny_locked = bool(sched.get("newyear_locked", True))
        cny_locked = bool(sched.get("cny_locked", True))
    else:
        # Backward compatibility with earlier override_mode values
        override_mode = str(sched.get("override_mode") or "schedule").strip()
        if override_mode == "force_newyear_open":
            use_auto, ny_locked, cny_locked = False, False, True
        elif override_mode == "force_cny_open":
            use_auto, ny_locked, cny_locked = False, True, False
        elif override_mode in ("force_before_open", "force_cny_unavailable"):
            use_auto, ny_locked, cny_locked = False, True, True
        else:
            use_auto, ny_locked, cny_locked = True, True, True

    ny_open = parse_portal_datetime(str(sched.get("newyear_open_at") or ""), PORTAL_OPEN_AT)
    ny_close = parse_portal_datetime(str(sched.get("newyear_close_at") or ""), PORTAL_CLOSE_AT)
    cny_open = parse_portal_datetime(str(sched.get("cny_open_at") or ""), CNY_OPEN_AT)
    return (use_auto, ny_locked, cny_locked, ny_open, ny_close, cny_open)


def get_portal_status(
    user_name: str,
    now: datetime | None = None,
    config: dict[str, Any] | None = None,
) -> PortalStatus:
    """Determine portal state for the given user and time using live schedule & lock switches.

    - ``admintest`` -> immediate access to the New Year 2027 portal (``newyear_open``)
    - ``admintestcny`` -> immediate access to the CNY 2027 portal (``cny_open``)
    - When ``use_auto_schedule`` is True -> follows UTC+8 open/close times.
    - When ``use_auto_schedule`` is False -> follows manual ``newyear_locked`` & ``cny_locked`` switches.
    """
    if is_admin_newyear_user(user_name):
        return "newyear_open"
    if is_admin_cny_user(user_name):
        return "cny_open"

    use_auto, ny_locked, cny_locked, ny_open, ny_close, cny_open = get_schedule_settings(config)
    check_time = now.astimezone(PORTAL_TZ) if now is not None else current_portal_time()

    if not use_auto:
        if not ny_locked and cny_locked:
            return "newyear_open"
        if ny_locked and not cny_locked:
            return "cny_open"
        if not ny_locked and not cny_locked:
            return "cny_open" if check_time >= ny_close else "newyear_open"
        # Both locked
        return "cny_unavailable" if check_time >= ny_close else "before_open"

    if check_time < ny_open:
        return "before_open"
    if check_time < ny_close:
        return "newyear_open"
    if check_time < cny_open:
        return "cny_unavailable"
    return "cny_open"


def format_countdown(
    target: datetime,
    now: datetime,
    lang: LanguageCode,
    prefix_en: str = "Opens in ",
    prefix_zh: str = "距离开启还有 ",
) -> str:
    """Format remaining time until target datetime in a concise bilingual label."""
    remaining_seconds = int((target - now).total_seconds())
    if remaining_seconds <= 0:
        return ""

    days, rem = divmod(remaining_seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, _ = divmod(rem, 60)

    if lang == "zh":
        parts = []
        if days:
            parts.append(f"{days}天")
        if hours or days:
            parts.append(f"{hours}小时")
        parts.append(f"{minutes}分钟")
        return prefix_zh + " ".join(parts)

    parts = []
    if days:
        parts.append(f"{days}d")
    if hours or days:
        parts.append(f"{hours}h")
    parts.append(f"{minutes}m")
    return prefix_en + " ".join(parts)


def get_gate_content(
    status: Literal["before_open", "cny_unavailable"],
    lang: LanguageCode,
    user_name: str,
    now: datetime | None = None,
    config: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Build localized notice copy for before-open and CNY-temporarily-unavailable states."""
    cfg = config if isinstance(config, dict) else load_live_config()
    gates = cfg.get("gates") if isinstance(cfg.get("gates"), dict) else {}
    notes = cfg.get("notes") if isinstance(cfg.get("notes"), dict) else {}
    _, _, _, ny_open, _, cny_open = get_schedule_settings(cfg)

    check_time = now.astimezone(PORTAL_TZ) if now is not None else current_portal_time()
    cleaned_name = user_name.strip() or ("朋友" if lang == "zh" else "Friend")

    if status == "before_open":
        countdown = format_countdown(ny_open, check_time, lang)
        if lang == "zh":
            return {
                "salutation": f"亲爱的{cleaned_name}：",
                "primary": str(
                    gates.get("before_open_zh")
                    or "此传送门仅于 2026年12月31日 晚上11点 开放。"
                ),
                "secondary": "",
                "meta": countdown or f"开放时间：{ny_open.strftime('%Y-%m-%d %H:%M')} (UTC+8)",
                "signature": str(notes.get("newyear_zh_sig") or "- 亮宇"),
                "refresh_label": "刷新状态",
                "back_label": "← 返回修改名字 / 切换语言",
                "theme": "waiting",
            }
        return {
            "salutation": f"Dear {cleaned_name}:",
            "primary": str(
                gates.get("before_open_en")
                or "This Portal only opens at Dec 31 2026 11PM."
            ),
            "secondary": "",
            "meta": countdown or f"Opens {ny_open.strftime('%b %d, %Y at %I:%M %p')} (UTC+8)",
            "signature": str(notes.get("newyear_en_sig") or "- Liangyu"),
            "refresh_label": "Check Again",
            "back_label": "← Back / Change Language",
            "theme": "waiting",
        }

    # status == "cny_unavailable"
    countdown = format_countdown(
        cny_open,
        check_time,
        lang,
        prefix_en="CNY Portal opens in ",
        prefix_zh="距离新春传送门开启还有 ",
    )
    if lang == "zh":
        return {
            "salutation": f"亲爱的{cleaned_name}：",
            "primary": str(
                gates.get("cny_wait_zh_primary")
                or "跨年传送门现已关闭，新春传送门暂未开放。请于 2027年2月5日 晚上8点 再次回来。"
            ),
            "secondary": str(
                gates.get("cny_wait_zh_secondary")
                or (
                    "提前祝你新春快乐、喜气洋洋！"
                    "愿新的一年身体健康、万事如意、阖家团圆、福运满堂。"
                )
            ),
            "meta": countdown or f"新春传送门：{cny_open.strftime('%Y-%m-%d %H:%M')} (UTC+8)",
            "signature": str(notes.get("cny_zh_sig") or "- 亮宇"),
            "refresh_label": "刷新状态",
            "back_label": "← 返回修改名字 / 切换语言",
            "theme": "cny_closed",
        }

    return {
        "salutation": f"Dear {cleaned_name}:",
        "primary": str(
            gates.get("cny_wait_en_primary")
            or (
                "The New Year Portal has ended, and the Chinese New Year Portal "
                "is temporarily unavailable. Come back on 5 Feb 2027 8PM."
            )
        ),
        "secondary": str(
            gates.get("cny_wait_en_secondary")
            or (
                "Wishing you an early Happy Chinese New Year! "
                "May the Year of the Goat bring you abundant joy, good health, "
                "prosperity, and heartwarming reunions with loved ones."
            )
        ),
        "meta": countdown or f"CNY Portal opens {cny_open.strftime('%b %d, %Y at %I:%M %p')} (UTC+8)",
        "signature": str(notes.get("cny_en_sig") or "- Liangyu"),
        "refresh_label": "Check Again",
        "back_label": "← Back / Change Language",
        "theme": "cny_closed",
    }
