"""Client device detection (Phone vs Laptop) from HTTP request headers."""

from __future__ import annotations

from typing import Literal

DeviceVersion = Literal["phone", "laptop"]


def parse_user_agent(
    user_agent: str,
    sec_ch_mobile: str = "",
    sec_ch_platform: str = "",
) -> tuple[DeviceVersion, str]:
    """Classify a browser User-Agent / Client Hints pair into (version, device_label).

    Returns ``("phone", ...)`` for smartphones and ``("laptop", ...)`` for laptops,
    desktops, and tablets, alongside a clean human-readable device type for Google Sheets.
    """
    ua = (user_agent or "").strip()
    ua_l = ua.lower()
    ch_mobile = (sec_ch_mobile or "").strip()
    ch_platform = (sec_ch_platform or "").strip().strip('"').lower()

    # 1. Explicit smartphone indicators
    if "iphone" in ua_l or "ipod" in ua_l:
        return ("phone", "Phone (iPhone)")

    if "ipad" in ua_l:
        return ("laptop", "Tablet (iPad)")

    if "android" in ua_l:
        if "mobile" in ua_l or ch_mobile == "?1":
            return ("phone", "Phone (Android)")
        return ("laptop", "Tablet (Android)")

    is_other_mobile = (
        ch_mobile == "?1"
        or "windows phone" in ua_l
        or "iemobile" in ua_l
        or "opera mini" in ua_l
        or "blackberry" in ua_l
        or "bb10" in ua_l
        or "mobile" in ua_l
    )
    if is_other_mobile:
        if "ios" in ch_platform or "iphone" in ch_platform:
            return ("phone", "Phone (iPhone)")
        if "android" in ch_platform:
            return ("phone", "Phone (Android)")
        return ("phone", "Phone (Mobile)")

    # 2. Laptop / Desktop operating systems
    if "cros" in ua_l or "chrome os" in ch_platform:
        return ("laptop", "Laptop (Chromebook)")
    if "windows" in ua_l or "windows" in ch_platform:
        return ("laptop", "Laptop (Windows)")
    if "macintosh" in ua_l or "mac os" in ua_l or "macos" in ch_platform:
        return ("laptop", "Laptop (Mac)")
    if "linux" in ua_l or "x11" in ua_l or "linux" in ch_platform:
        return ("laptop", "Laptop (Linux)")

    return ("laptop", "Unknown Device")


def detect_client_device() -> tuple[DeviceVersion, str]:
    """Detect the visitor's device type via Streamlit's request headers safely."""
    try:
        import streamlit as st

        headers = getattr(st.context, "headers", None)
        if headers is not None:
            ua = str(headers.get("User-Agent") or headers.get("user-agent") or "")
            sec_mobile = str(
                headers.get("Sec-Ch-Ua-Mobile") or headers.get("sec-ch-ua-mobile") or ""
            )
            sec_platform = str(
                headers.get("Sec-Ch-Ua-Platform")
                or headers.get("sec-ch-ua-platform")
                or ""
            )
            return parse_user_agent(
                ua,
                sec_ch_mobile=sec_mobile,
                sec_ch_platform=sec_platform,
            )
    except Exception:
        pass
    return ("laptop", "Unknown Device")


def format_device_for_log(
    detected_label: str,
    detected_version: DeviceVersion,
    selected_version: DeviceVersion,
) -> str:
    """Build the Device column value stored in Google Sheets.

    Logs the detected device directly when viewing its matching version (e.g.,
    ``Phone (iPhone)`` or ``Laptop (Windows)``), and appends the active view tag
    if the user manually switched versions.
    """
    cleaned = (detected_label or "").strip()
    if not cleaned or cleaned == "Unknown Device":
        return "Phone" if selected_version == "phone" else "Laptop"
    if selected_version == detected_version:
        return cleaned
    view_tag = "Phone View" if selected_version == "phone" else "Laptop View"
    return f"{cleaned} [{view_tag}]"
