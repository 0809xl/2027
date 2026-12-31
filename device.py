"""Auto-detection for Device Type, Brand, Model, and Operating System.

Combines server-side HTTP request headers (``st.context.headers``) with optional
client-side browser telemetry (High-Entropy Client Hints
``navigator.userAgentData.getHighEntropyValues``, screen geometry, touch points,
and WebGL GPU renderer) to resolve the richest accurate device profile browsers
expose.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Literal

DeviceVersion = Literal["phone", "laptop"]


@dataclass(frozen=True)
class DeviceInfo:
    """Structured visitor device metadata."""

    version: DeviceVersion  # "phone" | "laptop" (controls UI layout)
    device_type: str        # "Phone" | "Tablet" | "Laptop"
    brand: str              # e.g. "Apple", "Samsung", "Google", "Xiaomi", "Unknown"
    model: str              # e.g. "Galaxy S24 Ultra (SM-S928B)", "iPhone 16 Pro Max", "Mac (Apple M2)"
    os_name: str            # e.g. "iOS 18.2", "Android 15", "Windows 11", "macOS 15.2"

    def summary_label(self) -> str:
        """Compact single-string representation (backward-compatible fallback)."""
        parts = [p for p in (self.brand, self.model) if p and p != "Unknown"]
        detail = " ".join(parts) if parts else self.os_name
        return f"{self.device_type} ({detail})" if detail and detail != "Unknown" else self.device_type


# Common hardware model prefixes -> friendly marketing names (global + SEA/CN flagships & popular models)
ANDROID_MODEL_PREFIX_MAP: list[tuple[str, str, str]] = [
    # Samsung Galaxy S series
    ("SM-S938", "Samsung", "Galaxy S25 Ultra"),
    ("SM-S936", "Samsung", "Galaxy S25+"),
    ("SM-S931", "Samsung", "Galaxy S25"),
    ("SM-S928", "Samsung", "Galaxy S24 Ultra"),
    ("SM-S926", "Samsung", "Galaxy S24+"),
    ("SM-S921", "Samsung", "Galaxy S24"),
    ("SM-S721", "Samsung", "Galaxy S24 FE"),
    ("SM-S918", "Samsung", "Galaxy S23 Ultra"),
    ("SM-S916", "Samsung", "Galaxy S23+"),
    ("SM-S911", "Samsung", "Galaxy S23"),
    ("SM-S711", "Samsung", "Galaxy S23 FE"),
    ("SM-S908", "Samsung", "Galaxy S22 Ultra"),
    ("SM-S906", "Samsung", "Galaxy S22+"),
    ("SM-S901", "Samsung", "Galaxy S22"),
    ("SM-G998", "Samsung", "Galaxy S21 Ultra"),
    ("SM-G996", "Samsung", "Galaxy S21+"),
    ("SM-G991", "Samsung", "Galaxy S21"),
    # Samsung Fold / Flip
    ("SM-F956", "Samsung", "Galaxy Z Fold6"),
    ("SM-F741", "Samsung", "Galaxy Z Flip6"),
    ("SM-F946", "Samsung", "Galaxy Z Fold5"),
    ("SM-F731", "Samsung", "Galaxy Z Flip5"),
    ("SM-F936", "Samsung", "Galaxy Z Fold4"),
    ("SM-F721", "Samsung", "Galaxy Z Flip4"),
    # Samsung Galaxy A series
    ("SM-A566", "Samsung", "Galaxy A56"),
    ("SM-A556", "Samsung", "Galaxy A55"),
    ("SM-A546", "Samsung", "Galaxy A54"),
    ("SM-A536", "Samsung", "Galaxy A53"),
    ("SM-A356", "Samsung", "Galaxy A35"),
    ("SM-A346", "Samsung", "Galaxy A34"),
    ("SM-A256", "Samsung", "Galaxy A25"),
    ("SM-A156", "Samsung", "Galaxy A15 5G"),
    ("SM-A155", "Samsung", "Galaxy A15"),
    # Samsung Galaxy Tab
    ("SM-X92", "Samsung", "Galaxy Tab S10 Ultra"),
    ("SM-X82", "Samsung", "Galaxy Tab S10+"),
    ("SM-X91", "Samsung", "Galaxy Tab S9 Ultra"),
    ("SM-X81", "Samsung", "Galaxy Tab S9+"),
    ("SM-X71", "Samsung", "Galaxy Tab S9"),
    # OnePlus
    ("CPH2653", "OnePlus", "OnePlus 13"),
    ("PJZ110", "OnePlus", "OnePlus 13"),
    ("CPH2581", "OnePlus", "OnePlus 12"),
    ("PJD110", "OnePlus", "OnePlus 12"),
    ("CPH2585", "OnePlus", "OnePlus 12R"),
    ("CPH2449", "OnePlus", "OnePlus 11"),
    ("PHB110", "OnePlus", "OnePlus 11"),
    ("NE221", "OnePlus", "OnePlus 10 Pro"),
    ("LE212", "OnePlus", "OnePlus 9 Pro"),
    ("LE211", "OnePlus", "OnePlus 9"),
    # OPPO
    ("CPH2651", "OPPO", "Find X8 Pro"),
    ("CPH2659", "OPPO", "Find X8"),
    ("PKB110", "OPPO", "Find X8"),
    ("PKC110", "OPPO", "Find X8 Pro"),
    ("PHZ110", "OPPO", "Find X7"),
    ("PHY110", "OPPO", "Find X7 Ultra"),
    ("CPH2551", "OPPO", "Find N3"),
    # Xiaomi / Redmi / POCO
    ("24129PN74", "Xiaomi", "Xiaomi 15"),
    ("24101PNB7", "Xiaomi", "Xiaomi 15 Pro"),
    ("24030PN60", "Xiaomi", "Xiaomi 14 Ultra"),
    ("23127PN0C", "Xiaomi", "Xiaomi 14"),
    ("23116PN5B", "Xiaomi", "Xiaomi 14 Pro"),
    ("2211133", "Xiaomi", "Xiaomi 13"),
    ("2304FPN6D", "Xiaomi", "Xiaomi 13 Ultra"),
    ("2312DRA50", "Xiaomi", "Redmi Note 13 Pro"),
    ("23090RA98", "Xiaomi", "Redmi Note 13 Pro+"),
    ("2311DRK48", "Xiaomi", "POCO X6 Pro"),
    ("24069PC21", "Xiaomi", "POCO F6"),
    # Nothing
    ("A063", "Nothing", "Phone (1)"),
    ("A065", "Nothing", "Phone (2)"),
    ("A142", "Nothing", "Phone (2a)"),
    ("A059", "Nothing", "Phone (3a)"),
    # Huawei
    ("ALN-", "Huawei", "Mate 60 Pro"),
    ("BRA-", "Huawei", "Mate 60"),
    ("HBN-", "Huawei", "Pura 70 Ultra"),
    ("ADY-", "Huawei", "Pura 70"),
    ("BNE-", "Huawei", "Pura 70 Pro"),
    # Honor
    ("BVL-", "Honor", "Magic6 Pro"),
    ("PTP-", "Honor", "Magic7 Pro"),
    ("PGT-", "Honor", "Magic5 Pro"),
]

# iPhone logical screen dimensions (min_side, max_side, rounded_dpr) -> model family
IPHONE_SCREEN_FAMILIES: dict[tuple[int, int, int], str] = {
    (440, 956, 3): "iPhone 16 Pro Max",
    (402, 874, 3): "iPhone 16 Pro",
    (430, 932, 3): "iPhone 14 Pro Max / 15 Plus / 15 Pro Max / 16 Plus",
    (393, 852, 3): "iPhone 14 Pro / 15 / 15 Pro / 16",
    (428, 926, 3): "iPhone 12 Pro Max / 13 Pro Max / 14 Plus",
    (390, 844, 3): "iPhone 12 / 12 Pro / 13 / 13 Pro / 14 / 16e",
    (375, 812, 3): "iPhone X / XS / 11 Pro / 12 mini / 13 mini",
    (414, 896, 3): "iPhone XS Max / 11 Pro Max",
    (414, 896, 2): "iPhone XR / 11",
    (414, 736, 3): "iPhone 6+ / 7+ / 8 Plus",
    (375, 667, 2): "iPhone SE (2nd/3rd) / 6 / 7 / 8",
    (320, 568, 2): "iPhone SE (1st gen)",
}


def _clean_version(raw: str) -> str:
    """Normalize OS version strings like '15.2.0' -> '15.2' or '14.0.0' -> '14'."""
    cleaned = raw.strip().replace("_", ".")
    if not cleaned:
        return ""
    parts = [p for p in cleaned.split(".") if p.isdigit()]
    while len(parts) > 1 and parts[-1] == "0":
        parts.pop()
    return ".".join(parts[:3])


def _extract_android_model_from_ua(ua: str) -> str:
    """Extract hardware model token from classic Android User-Agent strings."""
    if not ua or "android" not in ua.lower():
        return ""
    # Typical form: (Linux; Android 14; SM-S928B Build/...) or (Linux; Android 14; Pixel 8)
    m = re.search(r"Android\s+[\d._]+;\s*(?:[a-z]{2}(?:-[A-Z]{2})?;\s*)?([^;)]+)", ua, re.I)
    if not m:
        return ""
    candidate = m.group(1).strip()
    candidate = re.sub(r"\s+Build/.*$", "", candidate, flags=re.I).strip()
    # Ignore Chrome's privacy-frozen placeholder "K" or generic tokens
    if not candidate or candidate.upper() in ("K", "MOBILE", "ANDROID", "WV", "U"):
        return ""
    return candidate


def _identify_android_brand_and_model(raw_model: str, ua: str) -> tuple[str, str, bool]:
    """Resolve (brand, model_display, is_tablet_hint) for an Android device."""
    code = (raw_model or "").strip()
    if not code or code.upper() == "K":
        code = _extract_android_model_from_ua(ua)

    if not code:
        return ("Android", "Unknown", False)

    code_u = code.upper()
    is_tablet_hint = any(
        tok in code_u for tok in ("TAB", "PAD", "SM-X", "SM-T", "SM-P", "TB3", "TB1")
    )

    # 1. Exact/prefix lookup for popular flagship & midrange devices
    for prefix, brand, marketing in ANDROID_MODEL_PREFIX_MAP:
        if code_u.startswith(prefix.upper()):
            display = f"{marketing} ({code})" if marketing.lower() not in code.lower() else code
            return (brand, display, is_tablet_hint)

    # 2. Brand keyword or hardware code prefix matching
    if "PIXEL" in code_u:
        return ("Google", code, "TABLET" in code_u)
    if code_u.startswith(("SM-", "GT-", "SCH-", "SCG", "SC-")) or "SAMSUNG" in code_u or "GALAXY" in code_u:
        return ("Samsung", code, is_tablet_hint)
    if "ONEPLUS" in code_u or code_u.startswith(("LE21", "NE22", "PHB1", "PJD1", "PJZ1", "IN20", "KB20", "HD19", "GM19")):
        return ("OnePlus", code, is_tablet_hint)
    if "OPPO" in code_u or code_u.startswith(("CPH", "PGP", "PGF", "PGM", "PHN", "PHY", "PHZ", "PKB", "PKC", "PEEM", "PEUM", "PJV")):
        return ("OPPO", code, is_tablet_hint)
    if any(k in code_u for k in ("XIAOMI", "REDMI", "POCO", "MI ")):
        return ("Xiaomi", code, is_tablet_hint)
    if re.match(r"^(?:M2[01]\d{2}|2[1-9]\d{2}[0-9A-Z]{2}\d{2}[A-Z0-9]{1,2})", code_u):
        return ("Xiaomi", code, is_tablet_hint)
    if "VIVO" in code_u or "IQOO" in code_u or re.match(r"^(?:V2\d{3}|PD\d{4})", code_u):
        return ("vivo", code, is_tablet_hint)
    if "REALME" in code_u or re.match(r"^RMX\d{4}", code_u):
        return ("realme", code, is_tablet_hint)
    if "HUAWEI" in code_u or re.match(r"^(?:ELS|NOH|JAD|LNA|ALN|BRA|ALT|PCE|MNA|VOG|ELE|LYA|HBN|ADY|BNE)-", code_u):
        return ("Huawei", code, is_tablet_hint)
    if "HONOR" in code_u or re.match(r"^(?:PGT|BVL|PTP|VER|FCP|ALI|REA|ELP|MAG|LGE)-", code_u):
        return ("Honor", code, is_tablet_hint)
    if "SONY" in code_u or re.match(r"^(?:XQ-[A-Z]{2}\d{2}|SO-)", code_u):
        return ("Sony", code, is_tablet_hint)
    if "NOTHING" in code_u:
        return ("Nothing", code, False)
    if "MOTO" in code_u or re.match(r"^XT\d{4}", code_u):
        return ("Motorola", code, is_tablet_hint)
    if "ASUS" in code_u or "ROG" in code_u or "ZENFONE" in code_u or re.match(r"^AI2\d{3}", code_u):
        return ("ASUS", code, is_tablet_hint)
    if "LENOVO" in code_u or re.match(r"^TB\d{3}", code_u):
        return ("Lenovo", code, is_tablet_hint)
    if "NOKIA" in code_u or "HMD" in code_u:
        return ("Nokia", code, False)
    if "NUBIA" in code_u or "ZTE" in code_u or re.match(r"^NX7\d{2}", code_u):
        return ("Nubia", code, False)
    if "MEIZU" in code_u:
        return ("Meizu", code, False)

    return ("Android", code, is_tablet_hint)


def _estimate_iphone_model(screen_w: int, screen_h: int, dpr: float) -> str:
    """Narrow down iPhone model family from logical CSS screen dimensions & DPR."""
    if screen_w > 0 and screen_h > 0:
        lo, hi = min(screen_w, screen_h), max(screen_w, screen_h)
        dpr_i = max(1, int(round(dpr or 2)))
        family = IPHONE_SCREEN_FAMILIES.get((lo, hi, dpr_i))
        if family:
            return family
        return f"iPhone ({lo}x{hi} @{dpr_i}x)"
    return "iPhone"


def _detect_mac_model(arch: str, gpu_renderer: str) -> str:
    """Identify Apple Silicon chip (when exposed by WebGL) or architecture on macOS."""
    gpu = (gpu_renderer or "").strip()
    m = re.search(r"Apple\s+M\d+(?:\s+(?:Pro|Max|Ultra))?", gpu, re.I)
    if m:
        return f"Mac ({m.group(0)})"
    if "apple gpu" in gpu.lower() or "arm" in (arch or "").lower():
        return "Mac (Apple Silicon)"
    if "intel" in gpu.lower() or "x86" in (arch or "").lower():
        return "Mac (Intel)"
    return "Mac"


def _resolve_os_windows(ua: str, platform_version: str) -> str:
    """Distinguish Windows 11 vs Windows 10 via High-Entropy platformVersion."""
    pv = (platform_version or "").strip()
    if pv:
        major_str = pv.split(".")[0]
        if major_str.isdigit():
            major = int(major_str)
            if major >= 13:
                return "Windows 11"
            if major >= 1:
                return "Windows 10"
            if pv.startswith("0.3"):
                return "Windows 8.1"
            if pv.startswith("0.2"):
                return "Windows 8"
            if pv.startswith("0.1"):
                return "Windows 7"
    if "windows nt 10.0" in ua.lower():
        return "Windows 10/11"
    if "windows nt 6.3" in ua.lower():
        return "Windows 8.1"
    if "windows nt 6.2" in ua.lower():
        return "Windows 8"
    if "windows nt 6.1" in ua.lower():
        return "Windows 7"
    return "Windows"


def _resolve_os_macos(ua: str, platform_version: str) -> str:
    """Extract macOS version from High-Entropy Client Hints or User-Agent."""
    pv = _clean_version(platform_version or "")
    if pv:
        return f"macOS {pv}"
    m = re.search(r"Mac OS X\s+([\d_]+)", ua, re.I)
    if m:
        ver = _clean_version(m.group(1))
        # Frozen Chrome/Safari UA often reports 10.15.7 on modern macOS
        if ver and not ver.startswith("10.15.7"):
            return f"macOS {ver}"
    return "macOS"


def _resolve_os_ios(ua: str, is_ipad: bool) -> str:
    """Extract iOS / iPadOS version from Apple User-Agent."""
    prefix = "iPadOS" if is_ipad else "iOS"
    m = re.search(r"(?:iPhone OS|CPU OS|OS)\s+([\d_]+)", ua, re.I)
    if m:
        ver = _clean_version(m.group(1))
        if ver:
            return f"{prefix} {ver}"
    return prefix


def _resolve_os_android(ua: str, platform_version: str) -> str:
    """Extract real Android version (preferring High-Entropy platformVersion over frozen UA)."""
    pv = _clean_version(platform_version or "")
    if pv:
        return f"Android {pv}"
    m = re.search(r"Android\s+([\d._]+)", ua, re.I)
    if m:
        ver = _clean_version(m.group(1))
        if ver:
            return f"Android {ver}"
    return "Android"


def parse_device_info(
    user_agent: str,
    sec_ch_mobile: str = "",
    sec_ch_platform: str = "",
    telemetry: dict[str, Any] | None = None,
) -> DeviceInfo:
    """Resolve full DeviceInfo from HTTP headers plus optional JS client telemetry."""
    t = telemetry if isinstance(telemetry, dict) else {}

    ua = str(t.get("ua") or user_agent or "").strip()
    ua_l = ua.lower()

    ch_platform_raw = str(t.get("platform") or sec_ch_platform or "").strip().strip('"')
    ch_platform_l = ch_platform_raw.lower()
    ch_platform_ver = str(t.get("platformVersion") or "").strip()
    ch_model = str(t.get("model") or "").strip()
    ch_arch = str(t.get("architecture") or "").strip()
    nav_platform = str(t.get("navPlatform") or "").strip().lower()
    gpu_renderer = str(t.get("gpuRenderer") or "").strip()

    ch_mobile_val = t.get("mobile")
    if isinstance(ch_mobile_val, bool):
        is_ch_mobile: bool | None = ch_mobile_val
    elif str(sec_ch_mobile or "").strip() == "?1":
        is_ch_mobile = True
    elif str(sec_ch_mobile or "").strip() == "?0":
        is_ch_mobile = False
    else:
        is_ch_mobile = None

    try:
        screen_w = int(t.get("screenWidth") or 0)
        screen_h = int(t.get("screenHeight") or 0)
        dpr = float(t.get("dpr") or 0)
        max_touch = int(t.get("maxTouchPoints") or 0)
    except (TypeError, ValueError):
        screen_w, screen_h, dpr, max_touch = 0, 0, 0.0, 0

    # 1. Apple iPhone / iPod
    if "iphone" in ua_l or "ipod" in ua_l or "iphone" in nav_platform:
        return DeviceInfo(
            version="phone",
            device_type="Phone",
            brand="Apple",
            model=_estimate_iphone_model(screen_w, screen_h, dpr),
            os_name=_resolve_os_ios(ua, is_ipad=False),
        )

    # 2. Apple iPad (including modern iPadOS Safari reporting 'MacIntel' + multi-touch!)
    is_ipad_desktop_mode = (
        ("macintosh" in ua_l or "macintel" in nav_platform) and max_touch > 1
    )
    if "ipad" in ua_l or "ipad" in nav_platform or is_ipad_desktop_mode:
        ipad_model = "iPad"
        if screen_w > 0 and screen_h > 0:
            lo, hi = min(screen_w, screen_h), max(screen_w, screen_h)
            ipad_model = f"iPad ({lo}x{hi})"
        return DeviceInfo(
            version="laptop",
            device_type="Tablet",
            brand="Apple",
            model=ipad_model,
            os_name=_resolve_os_ios(ua, is_ipad=True),
        )

    # 3. Android (Phone or Tablet)
    if "android" in ua_l or "android" in ch_platform_l:
        brand, model, model_is_tablet = _identify_android_brand_and_model(ch_model, ua)
        os_name = _resolve_os_android(ua, ch_platform_ver)

        if is_ch_mobile is True:
            is_phone = not model_is_tablet
        elif is_ch_mobile is False:
            is_phone = False
        else:
            is_phone = ("mobile" in ua_l) and not model_is_tablet

        if is_phone:
            return DeviceInfo(
                version="phone",
                device_type="Phone",
                brand=brand,
                model=model,
                os_name=os_name,
            )
        return DeviceInfo(
            version="laptop",
            device_type="Tablet",
            brand=brand,
            model=model,
            os_name=os_name,
        )

    # 4. Other Mobile Smartphones
    is_other_mobile = (
        is_ch_mobile is True
        or "windows phone" in ua_l
        or "iemobile" in ua_l
        or "opera mini" in ua_l
        or "blackberry" in ua_l
        or "bb10" in ua_l
        or "mobile" in ua_l
    )
    if is_other_mobile:
        if "ios" in ch_platform_l:
            return DeviceInfo(
                version="phone",
                device_type="Phone",
                brand="Apple",
                model=_estimate_iphone_model(screen_w, screen_h, dpr),
                os_name=_resolve_os_ios(ua, is_ipad=False),
            )
        return DeviceInfo(
            version="phone",
            device_type="Phone",
            brand="Unknown",
            model=ch_model or "Unknown",
            os_name=ch_platform_raw or "Mobile OS",
        )

    # 5. ChromeOS / Chromebook
    if "cros" in ua_l or "chrome os" in ch_platform_l or "chromeos" in ch_platform_l:
        ver = _clean_version(ch_platform_ver)
        return DeviceInfo(
            version="laptop",
            device_type="Laptop",
            brand="Chromebook",
            model=ch_model or "Chromebook",
            os_name=f"ChromeOS {ver}".strip() if ver else "ChromeOS",
        )

    # 6. Windows Laptop / Desktop
    if "windows" in ua_l or "windows" in ch_platform_l or "win" in nav_platform:
        return DeviceInfo(
            version="laptop",
            device_type="Laptop",
            brand="Unknown",
            model=ch_model or "Unknown",
            os_name=_resolve_os_windows(ua, ch_platform_ver),
        )

    # 7. Apple Mac
    if "macintosh" in ua_l or "mac os" in ua_l or "macos" in ch_platform_l or "mac" in nav_platform:
        return DeviceInfo(
            version="laptop",
            device_type="Laptop",
            brand="Apple",
            model=_detect_mac_model(ch_arch, gpu_renderer),
            os_name=_resolve_os_macos(ua, ch_platform_ver),
        )

    # 8. Linux Laptop / Desktop
    if "linux" in ua_l or "x11" in ua_l or "linux" in ch_platform_l:
        os_label = "Linux"
        if "ubuntu" in ua_l:
            os_label = "Linux (Ubuntu)"
        elif "fedora" in ua_l:
            os_label = "Linux (Fedora)"
        elif "debian" in ua_l:
            os_label = "Linux (Debian)"
        return DeviceInfo(
            version="laptop",
            device_type="Laptop",
            brand="Unknown",
            model=ch_model or "Unknown",
            os_name=os_label,
        )

    # 9. Touch + small screen fallback when headers are stripped
    if max_touch > 0 and screen_w > 0 and screen_h > 0 and min(screen_w, screen_h) <= 500:
        return DeviceInfo(
            version="phone",
            device_type="Phone",
            brand="Unknown",
            model=ch_model or "Unknown",
            os_name=ch_platform_raw or "Unknown",
        )

    return DeviceInfo(
        version="laptop",
        device_type="Unknown",
        brand="Unknown",
        model="Unknown",
        os_name="Unknown",
    )


def parse_user_agent(
    user_agent: str,
    sec_ch_mobile: str = "",
    sec_ch_platform: str = "",
) -> tuple[DeviceVersion, str]:
    """Backward-compatible wrapper returning (version, summary_label)."""
    info = parse_device_info(
        user_agent,
        sec_ch_mobile=sec_ch_mobile,
        sec_ch_platform=sec_ch_platform,
    )
    return (info.version, info.summary_label())


def detect_client_device_info(telemetry: dict[str, Any] | None = None) -> DeviceInfo:
    """Detect structured DeviceInfo from Streamlit headers + optional JS telemetry."""
    ua = ""
    sec_mobile = ""
    sec_platform = ""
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
    except Exception:
        pass
    return parse_device_info(
        ua,
        sec_ch_mobile=sec_mobile,
        sec_ch_platform=sec_platform,
        telemetry=telemetry,
    )


def detect_client_device() -> tuple[DeviceVersion, str]:
    """Detect (version, summary_label) from Streamlit headers safely."""
    info = detect_client_device_info()
    return (info.version, info.summary_label())


def format_device_type_for_log(
    info: DeviceInfo,
    selected_version: DeviceVersion,
) -> str:
    """Format Column F ('Device Type'), noting manual view switch if applicable."""
    base = info.device_type if info.device_type != "Unknown" else (
        "Phone" if selected_version == "phone" else "Laptop"
    )
    if selected_version == info.version:
        return base
    view_tag = "Phone View" if selected_version == "phone" else "Laptop View"
    return f"{base} ({view_tag})"
