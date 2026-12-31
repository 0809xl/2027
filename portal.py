"""Time-gated portal schedule and bilingual notice messages (UTC+8)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Literal

LanguageCode = Literal["en", "zh"]
PortalStatus = Literal["before_open", "newyear_open", "cny_unavailable", "cny_open"]

# All schedule timestamps use UTC+8 (Singapore / Malaysia / China Standard Time)
# so deployments on UTC cloud servers (e.g., Streamlit Community Cloud) stay exact.
PORTAL_TZ = timezone(timedelta(hours=8))

# New Year 2027 portal is open immediately; closes Jan 20, 2027 23:59 UTC+8.
PORTAL_OPEN_AT = datetime(2025, 1, 1, 0, 0, 0, tzinfo=PORTAL_TZ)
PORTAL_CLOSE_AT = datetime(2027, 1, 20, 23, 59, 0, tzinfo=PORTAL_TZ)
CNY_OPEN_AT = datetime(2027, 2, 5, 20, 0, 0, tzinfo=PORTAL_TZ)

ADMIN_NEWYEAR_USERNAME = "admintest"
ADMIN_CNY_USERNAME = "admintestcny"


def current_portal_time() -> datetime:
    """Return the current timezone-aware datetime in UTC+8."""
    return datetime.now(PORTAL_TZ)


def is_admin_newyear_user(user_name: str) -> bool:
    """Return True if the username grants immediate access to the New Year portal."""
    return user_name.strip().lower() == ADMIN_NEWYEAR_USERNAME


def is_admin_cny_user(user_name: str) -> bool:
    """Return True if the username grants immediate access to the CNY 2027 portal."""
    return user_name.strip().lower() == ADMIN_CNY_USERNAME


def get_portal_status(user_name: str, now: datetime | None = None) -> PortalStatus:
    """Determine portal state for the given user and time.

    - ``admintest`` -> immediate access to the New Year 2027 portal (``newyear_open``)
    - ``admintestcny`` -> immediate access to the CNY 2027 portal (``cny_open``)
    - Now .. Jan 20, 2027 23:58:59 UTC+8 -> ``newyear_open``
    - Jan 20, 2027 23:59 .. Feb 5, 2027 19:59:59 UTC+8 -> ``cny_unavailable``
    - From Feb 5, 2027 20:00 UTC+8 onward -> ``cny_open``
    """
    if is_admin_newyear_user(user_name):
        return "newyear_open"
    if is_admin_cny_user(user_name):
        return "cny_open"

    check_time = now.astimezone(PORTAL_TZ) if now is not None else current_portal_time()
    if check_time < PORTAL_OPEN_AT:
        return "before_open"
    if check_time < PORTAL_CLOSE_AT:
        return "newyear_open"
    if check_time < CNY_OPEN_AT:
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
) -> dict[str, str]:
    """Build localized notice copy for before-open and CNY-temporarily-unavailable states."""
    check_time = now.astimezone(PORTAL_TZ) if now is not None else current_portal_time()
    cleaned_name = user_name.strip() or ("朋友" if lang == "zh" else "Friend")

    if status == "before_open":
        countdown = format_countdown(PORTAL_OPEN_AT, check_time, lang)
        if lang == "zh":
            return {
                "salutation": f"亲爱的{cleaned_name}：",
                "primary": "此传送门仅于 2026年12月31日 晚上11点 开放。",
                "secondary": "",
                "meta": countdown or "开放时间：2026年12月31日 23:00 (UTC+8)",
                "signature": "- 亮宇",
                "refresh_label": "刷新状态",
                "back_label": "← 返回修改名字 / 切换语言",
                "theme": "waiting",
            }
        return {
            "salutation": f"Dear {cleaned_name}:",
            "primary": "This Portal only opens at Dec 31 2026 11PM.",
            "secondary": "",
            "meta": countdown or "Opens Dec 31, 2026 at 11:00 PM (UTC+8)",
            "signature": "- Liangyu",
            "refresh_label": "Check Again",
            "back_label": "← Back / Change Language",
            "theme": "waiting",
        }

    # status == "cny_unavailable" (Jan 20, 2027 23:59 -> Feb 5, 2027 20:00 UTC+8)
    countdown = format_countdown(
        CNY_OPEN_AT,
        check_time,
        lang,
        prefix_en="CNY Portal opens in ",
        prefix_zh="距离新春传送门开启还有 ",
    )
    if lang == "zh":
        return {
            "salutation": f"亲爱的{cleaned_name}：",
            "primary": "跨年传送门现已关闭，新春传送门暂未开放。请于 2027年2月5日 晚上8点 再次回来。",
            "secondary": (
                "提前祝你新春快乐、喜气洋洋！"
                "愿新的一年身体健康、万事如意、阖家团圆、福运满堂。"
            ),
            "meta": countdown or "新春传送门：2027年2月5日 20:00 (UTC+8)",
            "signature": "- 亮宇",
            "refresh_label": "刷新状态",
            "back_label": "← 返回修改名字 / 切换语言",
            "theme": "cny_closed",
        }

    return {
        "salutation": f"Dear {cleaned_name}:",
        "primary": (
            "The New Year Portal has ended, and the Chinese New Year Portal "
            "is temporarily unavailable. Come back on 5 Feb 2027 8PM."
        ),
        "secondary": (
            "Wishing you an early Happy Chinese New Year! "
            "May the Year of the Goat bring you abundant joy, good health, "
            "prosperity, and heartwarming reunions with loved ones."
        ),
        "meta": countdown or "CNY Portal opens Feb 5, 2027 at 8:00 PM (UTC+8)",
        "signature": "- Liangyu",
        "refresh_label": "Check Again",
        "back_label": "← Back / Change Language",
        "theme": "cny_closed",
    }
