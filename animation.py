"""HTML5 Canvas cross-year 2026 -> 2027 & CNY 2027 particle wishes animation generator."""

from __future__ import annotations

import base64
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from config_store import (
    format_slide_lines_for_display,
    get_default_config,
    load_live_config,
    parse_name_list,
)
from device import DeviceVersion

FONTS_DIR = Path(__file__).resolve().parent / "fonts"


@lru_cache(maxsize=1)
def load_boston_angel_font_face_css() -> str:
    """Return an embedded @font-face rule if a licensed Boston Angel font is in fonts/."""
    if not FONTS_DIR.is_dir():
        return ""
    mime_and_fmt = {
        ".woff2": ("font/woff2", "woff2"),
        ".woff": ("font/woff", "woff"),
        ".ttf": ("font/ttf", "truetype"),
        ".otf": ("font/otf", "opentype"),
    }
    for path in sorted(FONTS_DIR.iterdir()):
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        name_l = path.stem.lower().replace("_", "").replace("-", "").replace(" ", "")
        if ext in mime_and_fmt and ("bostonangel" in name_l or "bostonangle" in name_l):
            mime, fmt = mime_and_fmt[ext]
            b64 = base64.b64encode(path.read_bytes()).decode("ascii")
            return (
                '@font-face { font-family: "Boston Angel"; '
                f'src: url("data:{mime};base64,{b64}") format("{fmt}"); '
                "font-weight: 400 700; font-style: normal; font-display: swap; }"
            )
    return ""

LanguageCode = Literal["en", "zh"]
ShowMode = Literal["newyear", "cny"]

# Each wish slide includes an extra +1000ms reading buffer once dots line up.
WISH_SEQUENCES_BY_MODE: dict[ShowMode, dict[LanguageCode, list[dict[str, object]]]] = {
    "newyear": {
        "zh": [
            {"text": "3", "duration": 1500, "kind": "countdown"},
            {"text": "2", "duration": 1500, "kind": "countdown"},
            {"text": "1", "duration": 1500, "kind": "countdown"},
            {"text": "2026\n就此落幕", "duration": 3300, "kind": "wish"},
            {"text": "2027\n即将登场", "duration": 3200, "kind": "wish"},
            {"text": "愿我们", "duration": 3000, "kind": "wish"},
            {"text": "新的一年", "duration": 3200, "kind": "wish"},
            {"text": "烦恼清零", "duration": 3200, "kind": "wish"},
            {"text": "追逐梦想", "duration": 3200, "kind": "wish"},
            {"text": "纯粹快乐", "duration": 3200, "kind": "wish"},
            {"text": "不留遗憾", "duration": 3200, "kind": "wish"},
            {"text": "收获满满\n美好回忆", "duration": 3500, "kind": "wish"},
            {"text": "万事胜意", "duration": 3200, "kind": "wish"},
            {"text": "新年快乐", "duration": 3400, "kind": "happy"},
            {"text": "寄语", "duration": 9000, "kind": "note"},
            {"text": "2027\n新年快乐", "duration": 0, "kind": "finale"},
        ],
        "en": [
            {"text": "3", "duration": 1500, "kind": "countdown"},
            {"text": "2", "duration": 1500, "kind": "countdown"},
            {"text": "1", "duration": 1500, "kind": "countdown"},
            {"text": "With that\nthe 2026\nseason ended", "duration": 3600, "kind": "wish"},
            {"text": "Welcome to\n2027", "duration": 3300, "kind": "wish"},
            {"text": "May We", "duration": 3000, "kind": "wish"},
            {"text": "In the\nNew Year", "duration": 3300, "kind": "wish"},
            {"text": "Have Zero\nWorries", "duration": 3300, "kind": "wish"},
            {"text": "Chase Our\nDreams", "duration": 3300, "kind": "wish"},
            {"text": "Pure Joy", "duration": 3200, "kind": "wish"},
            {"text": "Zero\nRegrets", "duration": 3300, "kind": "wish"},
            {"text": "Gain Lots\nof Pleasant\nMemories", "duration": 3600, "kind": "wish"},
            {"text": "And May\nEvery Wish\nCome True", "duration": 3500, "kind": "wish"},
            {"text": "Happy\nNew Year", "duration": 3400, "kind": "happy"},
            {"text": "Personal Note", "duration": 9000, "kind": "note"},
            {"text": "Happy New Year\n2027", "duration": 0, "kind": "finale"},
        ],
    },
    "cny": {
        "zh": [
            {"text": "3", "duration": 1500, "kind": "countdown"},
            {"text": "2", "duration": 1500, "kind": "countdown"},
            {"text": "1", "duration": 1500, "kind": "countdown"},
            {"text": "辞旧迎新", "duration": 3200, "kind": "wish"},
            {"text": "2027\n羊年大吉", "duration": 3400, "kind": "wish"},
            {"text": "愿你", "duration": 3000, "kind": "wish"},
            {"text": "喜气洋洋", "duration": 3200, "kind": "wish"},
            {"text": "身体健康", "duration": 3200, "kind": "wish"},
            {"text": "追逐梦想", "duration": 3200, "kind": "wish"},
            {"text": "不留遗憾", "duration": 3200, "kind": "wish"},
            {"text": "阖家团圆", "duration": 3200, "kind": "wish"},
            {"text": "万事胜意", "duration": 3200, "kind": "wish"},
            {"text": "恭喜发财", "duration": 3200, "kind": "wish"},
            {"text": "新春快乐", "duration": 3400, "kind": "happy"},
            {"text": "新春寄语", "duration": 9000, "kind": "note"},
            {"text": "2027\n新春快乐", "duration": 0, "kind": "finale"},
        ],
        "en": [
            {"text": "3", "duration": 1500, "kind": "countdown"},
            {"text": "2", "duration": 1500, "kind": "countdown"},
            {"text": "1", "duration": 1500, "kind": "countdown"},
            {"text": "Farewell Old\nWelcome New", "duration": 3500, "kind": "wish"},
            {"text": "Year of\nthe Goat\n2027", "duration": 3500, "kind": "wish"},
            {"text": "May You Have", "duration": 3100, "kind": "wish"},
            {"text": "Abundant\nJoy", "duration": 3300, "kind": "wish"},
            {"text": "Good\nHealth", "duration": 3200, "kind": "wish"},
            {"text": "Chase Your\nDreams", "duration": 3300, "kind": "wish"},
            {"text": "Zero\nRegrets", "duration": 3300, "kind": "wish"},
            {"text": "Warm Family\nReunions", "duration": 3500, "kind": "wish"},
            {"text": "Prosperity &\nGood Fortune", "duration": 3500, "kind": "wish"},
            {"text": "Happy Chinese\nNew Year", "duration": 3500, "kind": "happy"},
            {"text": "CNY Note", "duration": 9000, "kind": "note"},
            {"text": "Happy CNY\n2027", "duration": 0, "kind": "finale"},
        ],
    },
}

# Portrait-wrapped sequences tailored for narrow Phone screens so every word stays large & crisp.
PHONE_WISH_SEQUENCES_BY_MODE: dict[ShowMode, dict[LanguageCode, list[dict[str, object]]]] = {
    "newyear": {
        "zh": WISH_SEQUENCES_BY_MODE["newyear"]["zh"],
        "en": [
            {"text": "3", "duration": 1500, "kind": "countdown"},
            {"text": "2", "duration": 1500, "kind": "countdown"},
            {"text": "1", "duration": 1500, "kind": "countdown"},
            {"text": "With that\nthe 2026\nseason ended", "duration": 3600, "kind": "wish"},
            {"text": "Welcome to\n2027", "duration": 3300, "kind": "wish"},
            {"text": "May We", "duration": 3000, "kind": "wish"},
            {"text": "In the\nNew Year", "duration": 3300, "kind": "wish"},
            {"text": "Have Zero\nWorries", "duration": 3300, "kind": "wish"},
            {"text": "Chase\nOur Dreams", "duration": 3300, "kind": "wish"},
            {"text": "Pure\nJoy", "duration": 3200, "kind": "wish"},
            {"text": "Zero\nRegrets", "duration": 3300, "kind": "wish"},
            {"text": "Gain Lots\nof Pleasant\nMemories", "duration": 3600, "kind": "wish"},
            {"text": "And May\nEvery Wish\nCome True", "duration": 3500, "kind": "wish"},
            {"text": "Happy\nNew Year", "duration": 3400, "kind": "happy"},
            {"text": "Personal Note", "duration": 9000, "kind": "note"},
            {"text": "Happy\nNew Year\n2027", "duration": 0, "kind": "finale"},
        ],
    },
    "cny": {
        "zh": WISH_SEQUENCES_BY_MODE["cny"]["zh"],
        "en": [
            {"text": "3", "duration": 1500, "kind": "countdown"},
            {"text": "2", "duration": 1500, "kind": "countdown"},
            {"text": "1", "duration": 1500, "kind": "countdown"},
            {"text": "Farewell Old\nWelcome New", "duration": 3500, "kind": "wish"},
            {"text": "Year of\nthe Goat\n2027", "duration": 3500, "kind": "wish"},
            {"text": "May You\nHave", "duration": 3100, "kind": "wish"},
            {"text": "Abundant\nJoy", "duration": 3300, "kind": "wish"},
            {"text": "Good\nHealth", "duration": 3200, "kind": "wish"},
            {"text": "Chase Your\nDreams", "duration": 3300, "kind": "wish"},
            {"text": "Zero\nRegrets", "duration": 3300, "kind": "wish"},
            {"text": "Warm Family\nReunions", "duration": 3500, "kind": "wish"},
            {"text": "Prosperity &\nGood Fortune", "duration": 3500, "kind": "wish"},
            {"text": "Happy\nChinese\nNew Year", "duration": 3500, "kind": "happy"},
            {"text": "CNY Note", "duration": 9000, "kind": "note"},
            {"text": "Happy\nCNY\n2027", "duration": 0, "kind": "finale"},
        ],
    },
}

UI_LABELS_BY_MODE: dict[ShowMode, dict[LanguageCode, dict[str, str]]] = {
    "newyear": {
        "zh": {
            "replay": "重播",
            "pause": "暂停",
            "play": "继续",
            "soundOn": "音乐开",
            "soundOff": "音乐关",
            "hint": "点击屏幕绽放多彩烟花 · 点击右上角开启跨年电音",
            "hintMobile": "轻触屏幕绽放多彩烟花 · 点击右上角图标控制音乐",
            "title": "2027 跨年祝福",
            "noteContinue": "开启 2027 烟花盛典 →",
            "noteSalutationPrefix": "亲爱的",
            "noteSalutationSuffix": "：",
            "noteBody": (
                "希望你这一年过得愉快，所有的梦想都已成真。"
                "愿你在新的一年里一切顺遂、精彩纷呈。"
            ),
            "noteSignature": "- 亮宇",
            "takePhoto": "与亲友合照留念",
        },
        "en": {
            "replay": "Replay",
            "pause": "Pause",
            "play": "Play",
            "soundOn": "Music On",
            "soundOff": "Music Off",
            "hint": "Click anywhere for colorful fireworks · Toggle Music for New Year hype",
            "hintMobile": "Tap anywhere for fireworks · Tap top-right icons for controls",
            "title": "2027 New Year Wishes",
            "noteContinue": "Celebrate 2027 →",
            "noteSalutationPrefix": "Dear ",
            "noteSalutationSuffix": ":",
            "noteBody": (
                "I hope you had a pleasant year so far, and had all your dreams come true. "
                "I hope you will have a great year ahead."
            ),
            "noteSignature": "- Liangyu",
            "takePhoto": "Take a Photo With Friends and Family",
        },
    },
    "cny": {
        "zh": {
            "replay": "重播",
            "pause": "暂停",
            "play": "继续",
            "soundOn": "音乐开",
            "soundOff": "音乐关",
            "hint": "点击屏幕绽放新春烟花 · 点击右上角开启新春喜庆电音",
            "hintMobile": "轻触屏幕绽放新春烟花 · 点击右上角图标控制音乐",
            "title": "2027 新春祝福",
            "noteContinue": "开启 2027 新春烟花 →",
            "noteSalutationPrefix": "亲爱的",
            "noteSalutationSuffix": "：",
            "noteBody": (
                "祝你新春快乐、喜气洋洋！愿你在新的一年里身体健康、阖家团圆、"
                "所有梦想都成真，收获满满的福运与美好回忆。"
            ),
            "noteSignature": "- 亮宇",
            "takePhoto": "与亲友合照留念",
        },
        "en": {
            "replay": "Replay",
            "pause": "Pause",
            "play": "Play",
            "soundOn": "Music On",
            "soundOff": "Music Off",
            "hint": "Click anywhere for festive fireworks · Toggle Music for CNY hype",
            "hintMobile": "Tap anywhere for fireworks · Tap top-right icons for controls",
            "title": "2027 Chinese New Year Wishes",
            "noteContinue": "Celebrate CNY 2027 →",
            "noteSalutationPrefix": "Dear ",
            "noteSalutationSuffix": ":",
            "noteBody": (
                "Wishing you a joyful and prosperous Chinese New Year! "
                "May the Year of the Goat bring you good health, heartwarming reunions, "
                "pleasant memories, and all your dreams coming true."
            ),
            "noteSignature": "- Liangyu",
            "takePhoto": "Take a Photo With Friends and Family",
        },
    },
}

# Preserve convenient alias for New Year sequences
WISH_SEQUENCES = WISH_SEQUENCES_BY_MODE["newyear"]
UI_LABELS = UI_LABELS_BY_MODE["newyear"]

SPECIAL_FRIEND_NAMES: frozenset[str] = frozenset(
    {
        "hilda",
        "presly",
        "presley",
        "miron",
        "alice",
        "renjun",
        "ren jun",
        "ching hsin",
        "chinghsin",
        "jing xin",
        "jingxin",
    }
)
JARETH_NAME = "jareth"


def resolve_personal_note(
    show_mode: ShowMode,
    lang: LanguageCode,
    cleaned_name: str,
    config: dict[str, Any] | None = None,
) -> tuple[str, str, str, int]:
    """Return (display_name, note_body, note_signature, note_duration_ms) for a visitor."""
    cfg = config if isinstance(config, dict) else load_live_config()
    notes_cfg = cfg.get("notes") if isinstance(cfg.get("notes"), dict) else {}

    defaults = UI_LABELS_BY_MODE[show_mode][lang]
    body_key = f"{show_mode}_{lang}_body"
    sig_key = f"{show_mode}_{lang}_sig"
    default_body = str(notes_cfg.get(body_key) or defaults["noteBody"])
    default_sig = str(notes_cfg.get(sig_key) or defaults["noteSignature"])

    if show_mode != "newyear":
        return (cleaned_name, default_body, default_sig, 9000)

    normalized = " ".join(cleaned_name.lower().split())
    jareth_set = parse_name_list(str(notes_cfg.get("jareth_names") or JARETH_NAME))
    friends_set = parse_name_list(
        str(notes_cfg.get("friends_names") or ", ".join(sorted(SPECIAL_FRIEND_NAMES)))
    )

    if normalized in jareth_set:
        display_name = "Jareth" if normalized == "jareth" and cleaned_name.islower() else cleaned_name
        if lang == "zh":
            return (
                display_name,
                str(
                    notes_cfg.get("jareth_zh_body")
                    or (
                        "很开心能和你成为朋友，在这个起起伏伏的一年里彼此陪伴。"
                        "你真是一位很棒的朋友，和你在一起总是让我感到非常开心。"
                        "希望你这一年过得愉快，祝你 2027 新年快乐！"
                    )
                ),
                str(notes_cfg.get("jareth_zh_sig") or "- 满怀爱意，亮宇"),
                13000,
            )
        return (
            display_name,
            str(
                notes_cfg.get("jareth_en_body")
                or (
                    "It has been a great time being friends together, and being with you in a year "
                    "full of ups and downs. You are such a wonderful friend and being with you makes "
                    "me feel happy. I hope you have a pleasant year so far, and wish you a Happy New Year 2027."
                )
            ),
            str(notes_cfg.get("jareth_en_sig") or "- Lots of love, Liangyu"),
            13000,
        )

    if normalized in friends_set:
        if lang == "zh":
            return (
                cleaned_name,
                str(
                    notes_cfg.get("friends_zh_body")
                    or (
                        "很开心能和你成为朋友，在这个起起伏伏的一年里彼此陪伴。"
                        "希望你这一年过得愉快，祝你 2027 新年快乐！"
                    )
                ),
                str(notes_cfg.get("friends_zh_sig") or "- 亮宇"),
                11000,
            )
        return (
            cleaned_name,
            str(
                notes_cfg.get("friends_en_body")
                or (
                    "It has been a great time being friends together, and being with you in a year "
                    "full of ups and downs. I hope you have a pleasant year so far, and wish you "
                    "a Happy New Year 2027."
                )
            ),
            str(notes_cfg.get("friends_en_sig") or "- Liangyu"),
            11000,
        )

    return (cleaned_name, default_body, default_sig, 9000)


def _auto_wrap_phone_line(text: str, lang: LanguageCode) -> str:
    """For custom un-broken English wish lines on Phone, wrap cleanly onto 2 lines if wide."""
    if lang == "zh" or "\n" in text or len(text) <= 13:
        return text
    words = text.split()
    if len(words) < 2:
        return text
    mid = len(text) / 2
    best_idx = 1
    best_diff = 1e9
    acc = 0
    for idx in range(1, len(words)):
        acc += len(words[idx - 1]) + (1 if idx > 1 else 0)
        diff = abs(acc - mid)
        if diff < best_diff:
            best_diff = diff
            best_idx = idx
    return " ".join(words[:best_idx]) + "\n" + " ".join(words[best_idx:])


def build_live_sequence(
    show_mode: ShowMode,
    lang: LanguageCode,
    device_version: DeviceVersion,
    note_duration: int,
    config: dict[str, Any],
) -> list[dict[str, object]]:
    """Build the slide sequence, using built-in layouts unless customized via adminedit."""
    defaults = get_default_config()["wishes"]
    wishes_cfg = config.get("wishes") if isinstance(config.get("wishes"), dict) else {}
    list_key = f"{show_mode}_{lang}"
    finale_key = f"{show_mode}_{lang}_finale"

    raw_wishes = wishes_cfg.get(list_key)
    raw_finale = wishes_cfg.get(finale_key)
    is_custom_wishes = (
        isinstance(raw_wishes, list)
        and len(raw_wishes) > 0
        and raw_wishes != defaults.get(list_key)
    )
    is_custom_finale = (
        isinstance(raw_finale, str)
        and raw_finale.strip() != ""
        and raw_finale.strip() != str(defaults.get(finale_key) or "").strip()
    )

    if not is_custom_wishes and not is_custom_finale:
        source = PHONE_WISH_SEQUENCES_BY_MODE if device_version == "phone" else WISH_SEQUENCES_BY_MODE
        return [
            {**item, "duration": note_duration} if item.get("kind") == "note" else dict(item)
            for item in source[show_mode][lang]
        ]

    # Rebuild sequence preserving countdown (3, 2, 1), edited wishes, personal note, and finale
    effective_wishes = (
        [str(x).strip() for x in raw_wishes if str(x).strip()]
        if isinstance(raw_wishes, list) and raw_wishes
        else list(defaults[list_key])
    )
    effective_finale = (
        str(raw_finale).strip()
        if isinstance(raw_finale, str) and raw_finale.strip()
        else str(defaults[finale_key])
    )

    items: list[dict[str, object]] = [
        {"text": "3", "duration": 1500, "kind": "countdown"},
        {"text": "2", "duration": 1500, "kind": "countdown"},
        {"text": "1", "duration": 1500, "kind": "countdown"},
    ]
    for idx, raw_line in enumerate(effective_wishes):
        formatted = format_slide_lines_for_display(raw_line)
        if device_version == "phone":
            formatted = _auto_wrap_phone_line(formatted, lang)
        is_last_wish = idx == len(effective_wishes) - 1
        duration = 3500 if len(formatted.replace("\n", "")) > 14 else 3300
        items.append(
            {
                "text": formatted,
                "duration": 3400 if is_last_wish else duration,
                "kind": "happy" if is_last_wish else "wish",
            }
        )

    note_title = (
        ("新春寄语" if lang == "zh" else "CNY Note")
        if show_mode == "cny"
        else ("寄语" if lang == "zh" else "Personal Note")
    )
    items.append({"text": note_title, "duration": note_duration, "kind": "note"})

    finale_text = format_slide_lines_for_display(effective_finale)
    if device_version == "phone" and not is_custom_finale:
        finale_text = str(PHONE_WISH_SEQUENCES_BY_MODE[show_mode][lang][-1]["text"])
    elif device_version == "phone":
        finale_text = _auto_wrap_phone_line(finale_text, lang)
    items.append({"text": finale_text, "duration": 0, "kind": "finale"})
    return items


def _safe_json_for_script(value: object) -> str:
    """Serialize JSON safely for embedding inside an inline HTML <script> tag."""
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def build_cross_year_html(
    language: LanguageCode,
    user_name: str = "",
    mode: ShowMode = "newyear",
    start_at_finale: bool = False,
    device_version: DeviceVersion = "laptop",
    config: dict[str, Any] | None = None,
) -> str:
    """Return a self-contained fullscreen HTML document for the New Year or CNY show.

    Supports both ``laptop`` (widescreen desktop) and ``phone`` (portrait mobile)
    experiences inside the same app, reading live schedule/text edits seamlessly.
    """
    lang: LanguageCode = "zh" if language == "zh" else "en"
    show_mode: ShowMode = "cny" if mode == "cny" else "newyear"
    ver: DeviceVersion = "phone" if device_version == "phone" else "laptop"
    cleaned_name = user_name.strip() or ("朋友" if lang == "zh" else "Friend")
    live_cfg = config if isinstance(config, dict) else load_live_config()

    display_name, note_body, note_signature, note_duration = resolve_personal_note(
        show_mode, lang, cleaned_name, config=live_cfg
    )
    sequence_items = build_live_sequence(
        show_mode, lang, ver, note_duration, config=live_cfg
    )
    labels = dict(UI_LABELS_BY_MODE[show_mode][lang])
    labels["noteBody"] = note_body
    labels["noteSignature"] = note_signature

    sequence_json = _safe_json_for_script(sequence_items)
    labels_json = _safe_json_for_script(labels)
    lang_json = _safe_json_for_script(lang)
    mode_json = _safe_json_for_script(show_mode)
    version_json = _safe_json_for_script(ver)
    name_json = _safe_json_for_script(display_name)
    start_finale_json = _safe_json_for_script(bool(start_at_finale))
    body_cls = "device-phone" if ver == "phone" else "device-laptop"

    if show_mode == "cny":
        stage_bg = "radial-gradient(circle at 50% 50%, #2a0408 0%, #100103 58%, #020000 100%)"
        note_bg = "rgba(24, 6, 8, 0.92)"
        hud_border = "rgba(255, 209, 102, 0.36)"
        hud_hover_border = "rgba(255, 209, 102, 0.85)"
        hud_hover_bg = "rgba(220, 38, 38, 0.32)"
        hud_hover_shadow = "0 0 18px rgba(255, 190, 80, 0.38)"
        dot_grad = "linear-gradient(90deg, #ff3b5c, #ffd166)"
        dot_shadow = "0 0 10px rgba(255, 190, 80, 0.85)"
        sig_color = "#f8d486"
        cta_bg = "linear-gradient(135deg, #e11d48 0%, #f59e0b 100%)"
        cta_border = "#ffe58f"
        cta_glow = "rgba(255, 196, 61, 0.65)"
        cta_glow_soft = "rgba(225, 29, 72, 0.45)"
    else:
        stage_bg = "radial-gradient(circle at 50% 50%, #150318 0%, #060009 58%, #000000 100%)"
        note_bg = "rgba(10, 6, 14, 0.9)"
        hud_border = "rgba(255, 133, 192, 0.34)"
        hud_hover_border = "rgba(255, 105, 180, 0.82)"
        hud_hover_bg = "rgba(255, 64, 154, 0.26)"
        hud_hover_shadow = "0 0 18px rgba(255, 77, 166, 0.38)"
        dot_grad = "linear-gradient(90deg, #ff4da6, #c084fc)"
        dot_shadow = "0 0 10px rgba(255, 77, 166, 0.85)"
        sig_color = "rgba(255, 255, 255, 0.95)"
        cta_bg = "linear-gradient(135deg, #ff3a98 0%, #9333ea 100%)"
        cta_border = "#ffb8df"
        cta_glow = "rgba(255, 77, 166, 0.68)"
        cta_glow_soft = "rgba(168, 85, 247, 0.48)"

    custom_font_face = load_boston_angel_font_face_css()
    if lang == "en":
        note_heading_font = '"Boston Angel", "Playfair Display", Georgia, serif'
        note_heading_weight = "600"
        note_salutation_size = "clamp(1.7rem, 3.6vw, 2.3rem)"
        note_sig_size = "clamp(1.38rem, 2.7vw, 1.72rem)"
        note_body_font = '"Poppins", "Outfit", sans-serif'
        note_body_weight = "400"
    else:
        note_heading_font = '"Outfit", "Noto Serif SC", "Noto Sans SC", serif'
        note_heading_weight = "800"
        note_salutation_size = "clamp(1.45rem, 3.2vw, 1.95rem)"
        note_sig_size = "clamp(1.18rem, 2.4vw, 1.45rem)"
        note_body_font = '"Outfit", "Noto Serif SC", "Noto Sans SC", sans-serif'
        note_body_weight = "400"

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>{UI_LABELS_BY_MODE[show_mode][lang]["title"]}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@500;600;700;900&family=Noto+Serif+SC:wght@500;700&family=Outfit:wght@400;600;700;800;900&family=Playfair+Display:wght@500;600;700&family=Poppins:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    {custom_font_face}
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      -webkit-tap-highlight-color: transparent;
    }}

    html, body {{
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #000000;
      font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
      user-select: none;
    }}

    .stage {{
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      height: 100dvh;
      background: {stage_bg};
      overflow: hidden;
      cursor: pointer;
    }}

    /* When Phone version is opened on a desktop/laptop screen, frame it cleanly as a portrait phone viewport */
    @media (min-width: 540px) {{
      body.device-phone .stage {{
        inset: auto;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: min(430px, 100vw);
        height: min(92dvh, 860px);
        border-radius: 28px;
        border: 1.5px solid {hud_border};
        box-shadow: 0 24px 80px rgba(0, 0, 0, 0.85);
      }}
    }}

    canvas {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      display: block;
    }}

    #matrix-canvas {{
      z-index: 1;
      opacity: 0.86;
    }}

    #heart-canvas {{
      z-index: 2;
      pointer-events: none;
    }}

    #text-canvas {{
      z-index: 3;
      pointer-events: none;
      transition: opacity 0.45s ease;
    }}

    /* Clean, glow-free Personalized Note Overlay (background + message only) */
    .note-overlay {{
      position: absolute;
      inset: 0;
      z-index: 12;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
      pointer-events: none;
      opacity: 0;
      transform: translateY(10px);
      transition: opacity 0.75s ease, transform 0.75s cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .note-overlay.visible {{
      opacity: 1;
      transform: translateY(0);
      pointer-events: auto;
    }}

    .note-card {{
      width: min(640px, 92vw);
      padding: clamp(28px, 4.5vw, 44px) clamp(26px, 5vw, 48px);
      border-radius: 20px;
      border: none;
      background: {note_bg};
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      box-shadow: none;
      color: #ffffff;
      text-align: left;
      position: relative;
      cursor: default;
    }}

    .note-salutation {{
      font-family: {note_heading_font};
      font-size: {note_salutation_size};
      font-weight: {note_heading_weight};
      letter-spacing: {"0.03em" if lang == "en" else "0.01em"};
      color: #ffffff;
      margin-bottom: 18px;
      text-shadow: none;
      word-break: break-word;
    }}

    .note-body {{
      font-family: {note_body_font};
      font-size: clamp(1.04rem, 2.1vw, 1.24rem);
      font-weight: {note_body_weight};
      line-height: 1.88;
      color: rgba(255, 255, 255, 0.92);
      margin-bottom: 26px;
      letter-spacing: 0.015em;
      text-shadow: none;
    }}

    .note-footer {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      padding-top: 14px;
      border-top: 1px solid rgba(255, 255, 255, 0.12);
    }}

    .note-signature {{
      font-family: {note_heading_font};
      font-size: {note_sig_size};
      font-weight: {note_heading_weight};
      color: {sig_color};
      letter-spacing: 0.04em;
      text-shadow: none;
    }}

    .note-next-btn {{
      appearance: none;
      border: 1px solid rgba(255, 255, 255, 0.22);
      background: rgba(255, 255, 255, 0.1);
      color: #ffffff;
      border-radius: 999px;
      padding: 9px 20px;
      font-size: 14px;
      font-weight: 500;
      font-family: {note_body_font};
      letter-spacing: 0.03em;
      cursor: pointer;
      transition: background 0.2s ease, border-color 0.2s ease;
      box-shadow: none;
    }}

    .note-next-btn:hover {{
      border-color: rgba(255, 255, 255, 0.45);
      background: rgba(255, 255, 255, 0.18);
    }}

    /* Subtle HUD controls */
    .hud-top-right {{
      position: absolute;
      top: 16px;
      right: 16px;
      z-index: 20;
      display: flex;
      gap: 8px;
      align-items: center;
    }}

    .hud-btn {{
      appearance: none;
      border: 1px solid {hud_border};
      background: rgba(16, 4, 18, 0.58);
      color: rgba(255, 240, 248, 0.94);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-radius: 999px;
      padding: 7px 14px;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.02em;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s ease;
      font-family: inherit;
      line-height: 1.2;
    }}

    .hud-btn svg {{
      width: 14px;
      height: 14px;
      flex-shrink: 0;
      display: block;
    }}

    .hud-btn:hover {{
      border-color: {hud_hover_border};
      background: {hud_hover_bg};
      box-shadow: {hud_hover_shadow};
      transform: translateY(-1px);
    }}

    .hud-btn:active {{
      transform: translateY(0);
    }}

    .hud-btn.active {{
      border-color: {hud_hover_border};
      background: {hud_hover_bg};
      color: #ffffff;
    }}

    /* Eye-catching Take Photo CTA directly below 2027 (appears ~1s after final slide) */
    .photo-cta-wrap {{
      position: absolute;
      left: 50%;
      bottom: 72px;
      transform: translateX(-50%) translateY(18px) scale(0.92);
      z-index: 25;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.55s ease, transform 0.6s cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .photo-cta-wrap.visible {{
      opacity: 1;
      pointer-events: auto;
      transform: translateX(-50%) translateY(0) scale(1);
    }}

    .photo-cta-btn {{
      position: relative;
      overflow: hidden;
      appearance: none;
      border: 2px solid {cta_border};
      background: {cta_bg};
      color: #ffffff;
      border-radius: 999px;
      padding: 14px 30px;
      font-family: inherit;
      font-size: clamp(15px, 2.2vw, 18px);
      font-weight: 800;
      letter-spacing: 0.05em;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 10px;
      white-space: nowrap;
      box-shadow:
        0 10px 34px rgba(0, 0, 0, 0.55),
        0 0 28px {cta_glow},
        0 0 56px {cta_glow_soft};
      animation: ctaPulse 2.2s ease-in-out infinite;
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}

    .photo-cta-btn::after {{
      content: "";
      position: absolute;
      top: -50%;
      left: -75%;
      width: 50%;
      height: 200%;
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.42), transparent);
      transform: rotate(22deg);
      animation: ctaSheen 2.8s ease-in-out infinite;
      pointer-events: none;
    }}

    @keyframes ctaPulse {{
      0%, 100% {{
        box-shadow:
          0 10px 34px rgba(0, 0, 0, 0.55),
          0 0 24px {cta_glow},
          0 0 48px {cta_glow_soft};
      }}
      50% {{
        box-shadow:
          0 12px 42px rgba(0, 0, 0, 0.6),
          0 0 38px {cta_glow},
          0 0 74px {cta_glow_soft};
      }}
    }}

    @keyframes ctaSheen {{
      0% {{ left: -75%; }}
      45%, 100% {{ left: 135%; }}
    }}

    .photo-cta-btn:hover {{
      transform: translateY(-2px) scale(1.04);
    }}

    .photo-cta-btn:active {{
      transform: translateY(0) scale(0.99);
    }}

    .photo-cta-btn svg {{
      width: 20px;
      height: 20px;
      flex-shrink: 0;
    }}

    .hud-bottom {{
      position: absolute;
      left: 50%;
      bottom: 18px;
      transform: translateX(-50%);
      z-index: 20;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
      pointer-events: none;
    }}

    .progress-dots {{
      display: flex;
      align-items: center;
      gap: 7px;
      padding: 6px 12px;
      border-radius: 999px;
      background: rgba(10, 2, 12, 0.48);
      border: 1px solid rgba(255, 255, 255, 0.16);
      backdrop-filter: blur(8px);
      pointer-events: auto;
      opacity: 0.62;
      transition: opacity 0.25s ease;
    }}

    .progress-dots:hover {{
      opacity: 1;
    }}

    .progress-dot {{
      width: 6px;
      height: 6px;
      border-radius: 50%;
      border: none;
      background: rgba(255, 224, 232, 0.34);
      cursor: pointer;
      padding: 0;
      transition: all 0.25s ease;
    }}

    .progress-dot:hover {{
      background: rgba(255, 215, 160, 0.9);
      transform: scale(1.3);
    }}

    .progress-dot.current {{
      width: 18px;
      border-radius: 999px;
      background: {dot_grad};
      box-shadow: {dot_shadow};
    }}

    .hint-text {{
      font-size: 11px;
      letter-spacing: 0.08em;
      color: rgba(255, 220, 232, 0.58);
      text-shadow: 0 0 10px rgba(0, 0, 0, 0.5);
      transition: opacity 0.6s ease;
      text-align: center;
    }}

    /* Dedicated Phone Version styling: compact icon HUD, safe wrapping CTA, stacked Note footer */
    body.device-phone .hud-top-right {{
      top: 12px;
      right: 12px;
      gap: 7px;
    }}
    body.device-phone .hud-btn {{
      width: 38px;
      height: 38px;
      padding: 0;
      justify-content: center;
      border-radius: 50%;
    }}
    body.device-phone .hud-btn svg {{
      width: 16px;
      height: 16px;
    }}
    body.device-phone .hud-btn .hud-text {{
      display: none;
    }}
    body.device-phone .note-overlay {{
      padding: 16px;
    }}
    body.device-phone .note-card {{
      width: 100%;
      padding: 24px 20px;
      border-radius: 18px;
    }}
    body.device-phone .note-salutation {{
      font-size: {"1.55rem" if lang == "en" else "1.35rem"};
      margin-bottom: 12px;
    }}
    body.device-phone .note-body {{
      font-size: 0.98rem;
      line-height: 1.78;
      margin-bottom: 20px;
    }}
    body.device-phone .note-footer {{
      flex-direction: column;
      align-items: stretch;
      gap: 12px;
    }}
    body.device-phone .note-signature {{
      font-size: {"1.34rem" if lang == "en" else "1.2rem"};
    }}
    body.device-phone .note-next-btn {{
      width: 100%;
      padding: 11px 18px;
      font-size: 14.5px;
      text-align: center;
    }}
    body.device-phone .photo-cta-wrap {{
      width: calc(100% - 28px);
      bottom: calc(68px + env(safe-area-inset-bottom, 0px));
      display: flex;
      justify-content: center;
    }}
    body.device-phone .photo-cta-btn {{
      white-space: normal;
      text-align: center;
      justify-content: center;
      padding: 12px 20px;
      font-size: 14.5px;
      line-height: 1.32;
      gap: 8px;
      max-width: 100%;
    }}
    body.device-phone .hud-bottom {{
      bottom: calc(14px + env(safe-area-inset-bottom, 0px));
      width: calc(100% - 20px);
      gap: 6px;
    }}
    body.device-phone .progress-dots {{
      gap: 4px;
      padding: 5px 9px;
    }}
    body.device-phone .progress-dot {{
      width: 5px;
      height: 5px;
    }}
    body.device-phone .progress-dot.current {{
      width: 14px;
    }}
    body.device-phone .hint-text {{
      font-size: 10.5px;
      letter-spacing: 0.04em;
    }}

    @media (max-width: 640px) {{
      .hud-top-right {{
        top: 12px;
        right: 12px;
        gap: 6px;
      }}
      .hud-btn {{
        padding: 6px 11px;
        font-size: 12px;
      }}
      .progress-dots {{
        gap: 5px;
        padding: 5px 10px;
      }}
    }}
  </style>
</head>
<body class="{body_cls}">
  <div class="stage" id="stage">
    <canvas id="matrix-canvas"></canvas>
    <canvas id="heart-canvas"></canvas>
    <canvas id="text-canvas"></canvas>

    <div class="note-overlay" id="note-overlay" aria-hidden="true">
      <div class="note-card" id="note-card">
        <div class="note-salutation" id="note-salutation"></div>
        <p class="note-body" id="note-body"></p>
        <div class="note-footer">
          <div class="note-signature" id="note-signature"></div>
          <button class="note-next-btn" id="btn-note-continue" type="button"></button>
        </div>
      </div>
    </div>

    <div class="hud-top-right" id="hud-controls">
      <button class="hud-btn" id="btn-sound" type="button" aria-label="Toggle music">
        <span id="sound-icon" aria-hidden="true"></span>
        <span class="hud-text" id="sound-label"></span>
      </button>
      <button class="hud-btn" id="btn-pause" type="button" aria-label="Pause or play">
        <span id="pause-icon" aria-hidden="true"></span>
        <span class="hud-text" id="pause-label"></span>
      </button>
      <button class="hud-btn" id="btn-replay" type="button" aria-label="Replay sequence">
        <span aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M3 12a9 9 0 1 0 3-6.7L3 8" />
            <path d="M3 3v5h5" />
          </svg>
        </span>
        <span class="hud-text" id="replay-label"></span>
      </button>
    </div>

    <div class="photo-cta-wrap" id="photo-cta-wrap" aria-hidden="true">
      <button class="photo-cta-btn" id="btn-take-photo" type="button">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/>
          <circle cx="12" cy="13" r="4"/>
        </svg>
        <span id="take-photo-label"></span>
        <span aria-hidden="true">✦</span>
      </button>
    </div>

    <div class="hud-bottom">
      <div class="progress-dots" id="progress-dots"></div>
      <div class="hint-text" id="hint-text"></div>
    </div>
  </div>

  <script>
    (() => {{
      const LANGUAGE = {lang_json};
      const MODE = {mode_json};
      const IS_CNY = MODE === "cny";
      const DEVICE_VERSION = {version_json};
      const IS_PHONE = DEVICE_VERSION === "phone";
      const USER_NAME = {name_json};
      const START_AT_FINALE = {start_finale_json};
      const SEQUENCE = {sequence_json};
      const LABELS = {labels_json};

      const ICONS = {{
        soundOff: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/></svg>`,
        soundOn: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>`,
        pause: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg>`,
        play: `<svg viewBox="0 0 24 24" fill="currentColor" stroke="none"><polygon points="6 4 20 12 6 20 6 4"/></svg>`,
      }};

      const stage = document.getElementById("stage");
      const matrixCanvas = document.getElementById("matrix-canvas");
      const heartCanvas = document.getElementById("heart-canvas");
      const textCanvas = document.getElementById("text-canvas");

      const matrixCtx = matrixCanvas.getContext("2d");
      const heartCtx = heartCanvas.getContext("2d");
      const textCtx = textCanvas.getContext("2d");

      const noteOverlay = document.getElementById("note-overlay");
      const noteCard = document.getElementById("note-card");
      const noteSalutation = document.getElementById("note-salutation");
      const noteBody = document.getElementById("note-body");
      const noteSignature = document.getElementById("note-signature");
      const btnNoteContinue = document.getElementById("btn-note-continue");

      const btnSound = document.getElementById("btn-sound");
      const soundIcon = document.getElementById("sound-icon");
      const soundLabel = document.getElementById("sound-label");
      const btnPause = document.getElementById("btn-pause");
      const pauseIcon = document.getElementById("pause-icon");
      const pauseLabel = document.getElementById("pause-label");
      const btnReplay = document.getElementById("btn-replay");
      const replayLabel = document.getElementById("replay-label");
      const progressDotsEl = document.getElementById("progress-dots");
      const hintTextEl = document.getElementById("hint-text");
      const photoCtaWrap = document.getElementById("photo-cta-wrap");
      const btnTakePhoto = document.getElementById("btn-take-photo");
      const takePhotoLabel = document.getElementById("take-photo-label");

      // Populate personalized note safely via textContent
      noteSalutation.textContent = `${{LABELS.noteSalutationPrefix}}${{USER_NAME}}${{LABELS.noteSalutationSuffix}}`;
      noteBody.textContent = LABELS.noteBody;
      noteSignature.textContent = LABELS.noteSignature;
      btnNoteContinue.textContent = LABELS.noteContinue;
      takePhotoLabel.textContent = LABELS.takePhoto;

      soundIcon.innerHTML = ICONS.soundOn;
      soundLabel.textContent = LABELS.soundOn;
      btnSound.title = LABELS.soundOn;
      btnSound.classList.add("active");
      pauseIcon.innerHTML = ICONS.pause;
      pauseLabel.textContent = LABELS.pause;
      btnPause.title = LABELS.pause;
      replayLabel.textContent = LABELS.replay;
      btnReplay.title = LABELS.replay;
      hintTextEl.textContent = IS_PHONE ? (LABELS.hintMobile || LABELS.hint) : LABELS.hint;

      // Build clickable progress indicator
      const progressDotButtons = SEQUENCE.map((item, idx) => {{
        const dotBtn = document.createElement("button");
        dotBtn.type = "button";
        dotBtn.className = "progress-dot";
        dotBtn.title = item.text.replace(/\\n/g, " ");
        dotBtn.addEventListener("click", (ev) => {{
          ev.stopPropagation();
          jumpToSlide(idx);
        }});
        progressDotsEl.appendChild(dotBtn);
        return dotBtn;
      }});

      let width = window.innerWidth;
      let height = window.innerHeight;
      let dpr = Math.min(window.devicePixelRatio || 1, 2);

      function measureStage() {{
        const rect = stage.getBoundingClientRect();
        width = Math.max(240, Math.round(rect.width || window.innerWidth));
        height = Math.max(320, Math.round(rect.height || window.innerHeight));
        dpr = Math.min(window.devicePixelRatio || 1, 2);
      }}
      measureStage();

      // ============================================================
      // 1. MATRIX RAIN STRINGS
      //    New Year: Pink ("I LOVE YOU") + Purple ("Happy new year")
      //    CNY 2027: Imperial Gold + Festive Crimson spaced strings
      // ============================================================
      const PRIMARY_PHRASE = IS_CNY
        ? (LANGUAGE === "zh" ? "恭喜  发财    " : "Gong  Xi  Fa  Cai    ").split("")
        : "I  LOVE  YOU    ".split("");
      const SECONDARY_PHRASE = IS_CNY
        ? (LANGUAGE === "zh" ? "新春  快乐  2027    " : "Happy  CNY  2027    ").split("")
        : "Happy  new  year    ".split("");

      const PRIMARY_COLORS = IS_CNY
        ? ["#ff3b5c", "#ef4444", "#fb7185", "#f43f5e"]
        : ["#f584b7", "#ea80b0", "#ff6ec7", "#f48fb1"];
      const SECONDARY_COLORS = IS_CNY
        ? ["#ffd166", "#fbbf24", "#fde047", "#f59e0b"]
        : ["#b975ff", "#a855f7", "#c084fc", "#d896ff"];

      let rainFontSize = 14;
      let rainColStep = 14;
      let rainRowStep = 16;
      let rainColumns = 0;
      let rainRow = [];
      let rainAccum = [];
      let rainCharIndex = [];
      let rainSpeeds = [];
      let rainIsSecondary = [];
      let rainLastTick = 0;

      function getMatrixFont() {{
        if (IS_CNY && LANGUAGE === "zh") {{
          return `700 ${{rainFontSize}}px "Noto Sans SC", "PingFang SC", "Microsoft YaHei", monospace`;
        }}
        return `700 ${{rainFontSize}}px "Courier New", monospace`;
      }}

      function drawRainColumnStep(i) {{
        const isSec = rainIsSecondary[i];
        const phrase = isSec ? SECONDARY_PHRASE : PRIMARY_PHRASE;
        const palette = isSec ? SECONDARY_COLORS : PRIMARY_COLORS;
        const ch = phrase[rainCharIndex[i] % phrase.length];
        const x = i * rainColStep + rainColStep * 0.5;
        const y = rainRow[i] * rainRowStep;

        if (ch !== " " && y >= 0 && y <= height + rainRowStep) {{
          matrixCtx.fillStyle = palette[(i + rainCharIndex[i]) % palette.length];
          matrixCtx.fillText(ch, x, y);
        }}

        rainCharIndex[i] = (rainCharIndex[i] + 1) % phrase.length;
        rainRow[i] += 1;

        if (rainRow[i] * rainRowStep > height + rainRowStep * 2 && Math.random() > 0.86) {{
          rainRow[i] = -Math.floor(Math.random() * 5);
          rainCharIndex[i] = 0;
        }}
      }}

      function initMatrix() {{
        matrixCanvas.width = Math.floor(width * dpr);
        matrixCanvas.height = Math.floor(height * dpr);
        matrixCtx.setTransform(dpr, 0, 0, dpr, 0, 0);

        rainFontSize = IS_PHONE ? 11 : (width < 640 ? 12 : 14);
        rainColStep = IS_CNY && LANGUAGE === "zh" ? Math.round(rainFontSize * 1.45) : rainFontSize;
        rainRowStep = Math.round(rainFontSize * (IS_CNY && LANGUAGE === "zh" ? 1.32 : 1.16));
        rainColumns = Math.ceil(width / rainColStep);

        rainRow = new Array(rainColumns);
        rainAccum = new Array(rainColumns);
        rainCharIndex = new Array(rainColumns);
        rainSpeeds = new Array(rainColumns);
        rainIsSecondary = new Array(rainColumns);

        const maxRows = Math.ceil(height / rainRowStep);
        for (let i = 0; i < rainColumns; i++) {{
          rainIsSecondary[i] = i % 2 === 0;
          rainRow[i] = Math.floor(Math.random() * maxRows);
          rainAccum[i] = Math.random();
          rainCharIndex[i] = 0;
          rainSpeeds[i] = 0.55 + Math.random() * 0.45;
        }}

        matrixCtx.fillStyle = IS_CNY ? "#060001" : "#000000";
        matrixCtx.fillRect(0, 0, width, height);
        matrixCtx.font = getMatrixFont();
        matrixCtx.textAlign = "center";

        for (let warm = 0; warm < 28; warm++) {{
          matrixCtx.fillStyle = IS_CNY ? "rgba(8, 0, 2, 0.05)" : "rgba(0, 0, 0, 0.05)";
          matrixCtx.fillRect(0, 0, width, height);
          for (let i = 0; i < rainColumns; i++) {{
            rainAccum[i] += rainSpeeds[i];
            if (rainAccum[i] >= 1) {{
              rainAccum[i] -= 1;
              drawRainColumnStep(i);
            }}
          }}
        }}
      }}

      function renderMatrix(now) {{
        if (now - rainLastTick < 48) return;
        rainLastTick = now;

        matrixCtx.fillStyle = IS_CNY ? "rgba(8, 0, 2, 0.05)" : "rgba(0, 0, 0, 0.048)";
        matrixCtx.fillRect(0, 0, width, height);

        matrixCtx.font = getMatrixFont();
        matrixCtx.textAlign = "center";

        for (let i = 0; i < rainColumns; i++) {{
          rainAccum[i] += rainSpeeds[i];
          if (rainAccum[i] >= 1) {{
            rainAccum[i] -= 1;
            drawRainColumnStep(i);
          }}
        }}
      }}

      // ============================================================
      // 2. CENTERPIECE PARTICLE EMBLEM + MULTICOLOR FIREWORKS ENGINE
      //    New Year: Beating Pink Particle Heart
      //    CNY 2027: Swaying Glowing Red & Gold Chinese Lantern (灯笼)
      // ============================================================
      const HEART_CONFIG = {{
        length: IS_PHONE ? 460 : 660,
        duration: 1.95,
        velocity: IS_PHONE ? 68 : 82,
        effect: -0.74,
        spriteSize: IS_PHONE ? 18 : 22,
      }};

      function pointOnHeart(t) {{
        return {{
          x: 160 * Math.pow(Math.sin(t), 3),
          y:
            130 * Math.cos(t) -
            50 * Math.cos(2 * t) -
            20 * Math.cos(3 * t) -
            10 * Math.cos(4 * t) +
            25,
        }};
      }}

      const HEART_ARC_TABLE = (() => {{
        const samples = 720;
        const ts = new Float32Array(samples + 1);
        const cdf = new Float32Array(samples + 1);
        let total = 0;
        let prev = pointOnHeart(-Math.PI);
        ts[0] = -Math.PI;
        cdf[0] = 0;
        for (let i = 1; i <= samples; i++) {{
          const t = -Math.PI + (2 * Math.PI * i) / samples;
          const pt = pointOnHeart(t);
          total += Math.hypot(pt.x - prev.x, pt.y - prev.y);
          ts[i] = t;
          cdf[i] = total;
          prev = pt;
        }}
        for (let i = 0; i <= samples; i++) {{
          cdf[i] /= total;
        }}
        return {{ ts, cdf, samples }};
      }})();

      function randomUniformHeartAngle() {{
        const u = Math.random();
        let lo = 0;
        let hi = HEART_ARC_TABLE.samples;
        while (lo < hi) {{
          const mid = (lo + hi) >> 1;
          if (HEART_ARC_TABLE.cdf[mid] < u) {{
            lo = mid + 1;
          }} else {{
            hi = mid;
          }}
        }}
        return HEART_ARC_TABLE.ts[lo];
      }}

      // CNY Lantern contour sampler (plump crimson lantern body + gold caps + tassel)
      function sampleLanternPoint() {{
        const r = Math.random();
        if (r < 0.56) {{
          // Main glowing crimson oval silhouette
          const a = Math.random() * Math.PI * 2;
          return {{ x: 158 * Math.sin(a), y: 122 * Math.cos(a) + 12, isGold: false }};
        }}
        if (r < 0.72) {{
          // Inner curved lantern rib
          const a = Math.random() * Math.PI * 2;
          return {{ x: 76 * Math.sin(a), y: 118 * Math.cos(a) + 12, isGold: Math.random() > 0.65 }};
        }}
        if (r < 0.82) {{
          // Top gold cap & hanging ring
          const x = (Math.random() - 0.5) * 106;
          const y = 134 + Math.random() * 14;
          return {{ x, y, isGold: true }};
        }}
        if (r < 0.91) {{
          // Bottom gold rim
          const x = (Math.random() - 0.5) * 102;
          const y = -112 - Math.random() * 12;
          return {{ x, y, isGold: true }};
        }}
        // Hanging gold tassel strands below lantern
        const strand = (Math.floor(Math.random() * 3) - 1) * 14;
        const y = -126 - Math.random() * 68;
        return {{ x: strand + (Math.random() - 0.5) * 6, y, isGold: true }};
      }}

      function makeGlowingOrbSprite(innerColor, midColor, outerColor, size = 22) {{
        const c = document.createElement("canvas");
        c.width = size;
        c.height = size;
        const ctx = c.getContext("2d");
        const grad = ctx.createRadialGradient(size * 0.5, size * 0.5, 0.5, size * 0.5, size * 0.5, size * 0.5);
        grad.addColorStop(0, innerColor);
        grad.addColorStop(0.45, midColor);
        grad.addColorStop(1, outerColor);
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(size * 0.5, size * 0.5, size * 0.48, 0, Math.PI * 2);
        ctx.fill();
        return c;
      }}

      const heartSprite = (() => {{
        const c = document.createElement("canvas");
        const size = HEART_CONFIG.spriteSize;
        c.width = size;
        c.height = size;
        const ctx = c.getContext("2d");

        function toSprite(t) {{
          const p = pointOnHeart(t);
          return {{
            x: size / 2 + (p.x * size) / 370,
            y: size / 2 - (p.y * size) / 370,
          }};
        }}

        ctx.save();
        ctx.shadowColor = "rgba(255, 42, 150, 0.78)";
        ctx.shadowBlur = 4;
        ctx.beginPath();
        let t = -Math.PI;
        let p = toSprite(t);
        ctx.moveTo(p.x, p.y);
        while (t < Math.PI) {{
          t += 0.04;
          p = toSprite(t);
          ctx.lineTo(p.x, p.y);
        }}
        ctx.closePath();

        const grad = ctx.createRadialGradient(
          size * 0.5,
          size * 0.45,
          0.5,
          size * 0.5,
          size * 0.5,
          size * 0.5
        );
        grad.addColorStop(0, "#ff99d6");
        grad.addColorStop(0.5, "#ff3399");
        grad.addColorStop(1, "#cc1177");
        ctx.fillStyle = grad;
        ctx.fill();
        ctx.restore();
        return c;
      }})();

      const crimsonLanternSprite = makeGlowingOrbSprite("#ffb4a2", "#ff2a4b", "rgba(180, 0, 28, 0)", 24);
      const goldLanternSprite = makeGlowingOrbSprite("#fff8cc", "#ffd166", "rgba(245, 158, 11, 0)", 22);

      class EmblemParticle {{
        constructor() {{
          this.x = 0;
          this.y = 0;
          this.vx = 0;
          this.vy = 0;
          this.ax = 0;
          this.ay = 0;
          this.age = 0;
          this.isGold = false;
        }}
        init(x, y, dx, dy, isGold = false) {{
          this.x = x;
          this.y = y;
          this.vx = dx;
          this.vy = dy;
          this.ax = dx * HEART_CONFIG.effect;
          this.ay = dy * HEART_CONFIG.effect;
          this.age = 0;
          this.isGold = isGold;
        }}
        update(dt) {{
          this.x += this.vx * dt;
          this.y += this.vy * dt;
          this.vx += this.ax * dt;
          this.vy += this.ay * dt;
          this.age += dt;
        }}
        draw(ctx, cx, cy, pulseScale, opacityMul) {{
          const ratio = this.age / HEART_CONFIG.duration;
          if (ratio >= 1) return;
          const ease = (t) => --t * t * t + 1;
          const size = HEART_CONFIG.spriteSize * ease(ratio);
          const alpha = Math.max(0, (1 - ratio) * 0.72 * opacityMul);
          const drawX = cx + this.x * pulseScale - size * 0.5;
          const drawY = cy + this.y * pulseScale - size * 0.5;
          const sprite = IS_CNY
            ? (this.isGold ? goldLanternSprite : crimsonLanternSprite)
            : heartSprite;
          ctx.globalAlpha = alpha;
          ctx.drawImage(sprite, drawX, drawY, size, size);
        }}
      }}

      const heartPool = Array.from({{ length: HEART_CONFIG.length }}, () => new EmblemParticle());
      let heartFirstActive = 0;
      let heartFirstFree = 0;
      const heartRate = HEART_CONFIG.length / HEART_CONFIG.duration;

      function addHeartParticle(x, y, dx, dy, isGold = false) {{
        heartPool[heartFirstFree].init(x, y, dx, dy, isGold);
        heartFirstFree = (heartFirstFree + 1) % heartPool.length;
        if (heartFirstActive === heartFirstFree) {{
          heartFirstActive = (heartFirstActive + 1) % heartPool.length;
        }}
      }}

      // Multicolor celebratory fireworks
      const FIREWORK_PALETTES = [
        ["#ffd166", "#ffe89e", "#ff9f1c", "#ffffff"], // Gold & Champagne
        ["#00f5d4", "#38bdf8", "#7dd3fc", "#ffffff"], // Electric Cyan & Sky
        ["#ff3b5c", "#ff6b6b", "#ffb3c1", "#ffd166"], // Crimson Ruby
        ["#c084fc", "#a855f7", "#e9d5ff", "#ff85c0"], // Royal Purple
        ["#ff4da6", "#ff85c0", "#ffd6ec", "#ffffff"], // Hot Pink
        ["#34d399", "#4ade80", "#a7f3d0", "#fef08a"], // Emerald Mint
        ["#fb923c", "#f97316", "#fde047", "#ffffff"], // Sunset Orange
        ["#60a5fa", "#818cf8", "#38bdf8", "#e0e7ff"], // Cobalt Sapphire
        ["#ff3b5c", "#ffd166", "#34d399", "#38bdf8", "#c084fc", "#ff4da6"], // Full Rainbow
      ];

      const rockets = [];
      const sparks = [];
      const burstFlashes = [];
      let paletteCycle = 0;

      function nextFireworkPalette() {{
        const p = FIREWORK_PALETTES[paletteCycle % FIREWORK_PALETTES.length];
        paletteCycle += 1;
        return p;
      }}

      function spawnFireworkBurst(x, y, count = 76, palette = null) {{
        const colors = palette || nextFireworkPalette();
        const isDoubleRing = Math.random() > 0.35;
        const secondaryColors = FIREWORK_PALETTES[(paletteCycle + 2) % FIREWORK_PALETTES.length];

        burstFlashes.push({{
          x,
          y,
          color: colors[0],
          radius: 16,
          maxRadius: 110 + Math.random() * 55,
          life: 0,
          maxLife: 0.32,
        }});

        playFireworkPop();

        for (let i = 0; i < count; i++) {{
          const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.2;
          const speed = IS_PHONE ? (80 + Math.random() * 165) : (115 + Math.random() * 255);
          const col = colors[Math.floor(Math.random() * colors.length)];
          sparks.push({{
            x,
            y,
            px: x,
            py: y,
            p2x: x,
            p2y: y,
            vx: Math.cos(angle) * speed,
            vy: Math.sin(angle) * speed,
            radius: 2.1 + Math.random() * 2.7,
            color: col,
            life: 0,
            maxLife: 1.15 + Math.random() * 0.95,
            twinkle: Math.random() > 0.4,
          }});
        }}

        if (isDoubleRing) {{
          const innerCount = Math.floor(count * 0.5);
          for (let i = 0; i < innerCount; i++) {{
            const angle = (Math.PI * 2 * i) / innerCount;
            const speed = IS_PHONE ? (45 + Math.random() * 60) : (65 + Math.random() * 85);
            const col = secondaryColors[Math.floor(Math.random() * secondaryColors.length)];
            sparks.push({{
              x,
              y,
              px: x,
              py: y,
              p2x: x,
              p2y: y,
              vx: Math.cos(angle) * speed,
              vy: Math.sin(angle) * speed,
              radius: 1.8 + Math.random() * 2.1,
              color: col,
              life: 0,
              maxLife: 1.0 + Math.random() * 0.65,
              twinkle: true,
            }});
          }}
        }}
      }}

      function launchRocket(targetX, targetY) {{
        const palette = nextFireworkPalette();
        const startX = targetX + (Math.random() - 0.5) * Math.min(width * 0.16, 130);
        const startY = height + 12;
        const flightTime = 0.55 + Math.random() * 0.32;
        rockets.push({{
          x: startX,
          y: startY,
          px: startX,
          py: startY,
          vx: (targetX - startX) / flightTime,
          vy: (targetY - startY) / flightTime,
          color: palette[0],
          palette,
          age: 0,
          flightTime,
        }});
      }}

      function launchFinaleVolley(count = 6) {{
        for (let i = 0; i < count; i++) {{
          const tx = width * (0.1 + (0.8 * i) / Math.max(1, count - 1) + (Math.random() - 0.5) * 0.08);
          const ty = height * (0.14 + Math.random() * 0.32);
          setTimeout(() => launchRocket(tx, ty), i * 150);
        }}
      }}

      function initHeartCanvas() {{
        heartCanvas.width = Math.floor(width * dpr);
        heartCanvas.height = Math.floor(height * dpr);
        heartCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }}

      let finaleFireworkTimer = 0;

      function renderHeartAndFireworks(dt, elapsedSec) {{
        heartCtx.clearRect(0, 0, width, height);

        const minDim = Math.min(width, height);
        const emblemSpan = IS_PHONE
          ? Math.min(width * 0.80, height * 0.46)
          : minDim * 0.52;
        const emblemScale = emblemSpan / 350;
        const velScale = Math.max(0.55, emblemScale);
        const isNoteSlide = SEQUENCE[currentSlide]?.kind === "note";
        const isFinaleSlide = SEQUENCE[currentSlide]?.kind === "finale";
        const emblemOpacityMul = isNoteSlide ? 0.42 : 1.0;

        const amount = heartRate * dt;
        for (let i = 0; i < amount; i++) {{
          if (IS_CNY) {{
            const pt = sampleLanternPoint();
            const px = pt.x * emblemScale;
            const py = -pt.y * emblemScale;
            const mag = Math.hypot(pt.x, pt.y) || 1;
            const spread = 0.45 + Math.random() * 0.42;
            const vx = (pt.x / mag) * 48 * velScale * spread;
            const vy = (-pt.y / mag) * 48 * velScale * spread + (pt.y < -120 ? 18 : 0);
            addHeartParticle(px, py, vx, vy, pt.isGold);
          }} else {{
            const t = randomUniformHeartAngle();
            const pos = pointOnHeart(t);
            const jitter = 0.96 + Math.random() * 0.08;
            const px = pos.x * emblemScale * jitter;
            const py = -pos.y * emblemScale * jitter;
            const mag = Math.hypot(pos.x, pos.y) || 1;
            const spread = 0.68 + Math.random() * 0.52;
            const vx = (pos.x / mag) * HEART_CONFIG.velocity * velScale * spread;
            const vy = (-pos.y / mag) * HEART_CONFIG.velocity * velScale * spread;
            addHeartParticle(px, py, vx, vy, false);
          }}
        }}

        if (heartFirstActive < heartFirstFree) {{
          for (let i = heartFirstActive; i < heartFirstFree; i++) {{
            heartPool[i].update(dt);
          }}
        }} else if (heartFirstFree < heartFirstActive) {{
          for (let i = heartFirstActive; i < heartPool.length; i++) {{
            heartPool[i].update(dt);
          }}
          for (let i = 0; i < heartFirstFree; i++) {{
            heartPool[i].update(dt);
          }}
        }}

        while (
          heartPool[heartFirstActive].age >= HEART_CONFIG.duration &&
          heartFirstActive !== heartFirstFree
        ) {{
          heartFirstActive = (heartFirstActive + 1) % heartPool.length;
        }}

        let pulseScale;
        if (IS_CNY) {{
          pulseScale = 0.98 + 0.045 * Math.sin(elapsedSec * 2.2);
        }} else {{
          const beatPhase = (elapsedSec * 1.12) % 1;
          const beat1 = Math.exp(-Math.pow((beatPhase - 0.16) / 0.09, 2));
          const beat2 = 0.55 * Math.exp(-Math.pow((beatPhase - 0.34) / 0.08, 2));
          pulseScale = 0.96 + 0.095 * (beat1 + beat2);
        }}

        const cx = width * 0.5;
        const cy = height * 0.5;

        heartCtx.save();
        if (IS_CNY) {{
          // Gentle lantern sway breeze
          heartCtx.translate(cx, cy - minDim * 0.28);
          heartCtx.rotate(Math.sin(elapsedSec * 1.35) * 0.038);
          heartCtx.translate(-cx, -(cy - minDim * 0.28));
        }}

        const auraRadius = minDim * 0.32 * pulseScale;
        const aura = heartCtx.createRadialGradient(cx, cy, auraRadius * 0.1, cx, cy, auraRadius);
        if (IS_CNY) {{
          aura.addColorStop(0, "rgba(255, 180, 48, 0.18)");
          aura.addColorStop(0.55, "rgba(220, 30, 50, 0.10)");
          aura.addColorStop(1, "rgba(0, 0, 0, 0)");
        }} else {{
          aura.addColorStop(0, "rgba(255, 48, 152, 0.14)");
          aura.addColorStop(0.55, "rgba(192, 84, 240, 0.07)");
          aura.addColorStop(1, "rgba(0, 0, 0, 0)");
        }}
        heartCtx.fillStyle = aura;
        heartCtx.beginPath();
        heartCtx.arc(cx, cy, auraRadius, 0, Math.PI * 2);
        heartCtx.fill();

        heartCtx.globalCompositeOperation = "screen";
        if (heartFirstActive < heartFirstFree) {{
          for (let i = heartFirstActive; i < heartFirstFree; i++) {{
            heartPool[i].draw(heartCtx, cx, cy, pulseScale, emblemOpacityMul);
          }}
        }} else if (heartFirstFree < heartFirstActive) {{
          for (let i = heartFirstActive; i < heartPool.length; i++) {{
            heartPool[i].draw(heartCtx, cx, cy, pulseScale, emblemOpacityMul);
          }}
          for (let i = 0; i < heartFirstFree; i++) {{
            heartPool[i].draw(heartCtx, cx, cy, pulseScale, emblemOpacityMul);
          }}
        }}
        heartCtx.restore();

        // Continuous rich multicolor fireworks during the Grand Finale
        if (isFinaleSlide) {{
          finaleFireworkTimer += dt;
          const volleyInterval = IS_PHONE ? 0.34 : 0.24;
          if (finaleFireworkTimer > volleyInterval) {{
            finaleFireworkTimer = 0;
            const launchOne = () => {{
              const zone = Math.random();
              let tx, ty;
              if (IS_PHONE) {{
                tx = width * (0.12 + Math.random() * 0.76);
                ty = height * (0.11 + Math.random() * 0.28);
              }} else if (zone < 0.36) {{
                tx = width * (0.07 + Math.random() * 0.25);
                ty = height * (0.12 + Math.random() * 0.46);
              }} else if (zone < 0.72) {{
                tx = width * (0.68 + Math.random() * 0.25);
                ty = height * (0.12 + Math.random() * 0.46);
              }} else {{
                tx = width * (0.18 + Math.random() * 0.64);
                ty = height * (0.09 + Math.random() * 0.24);
              }}
              launchRocket(tx, ty);
            }};
            launchOne();
            if (!IS_PHONE && Math.random() > 0.55) launchOne();
          }}
        }}

        // Render brief glowing radial flashes where fireworks burst
        if (burstFlashes.length > 0) {{
          heartCtx.save();
          heartCtx.globalCompositeOperation = "lighter";
          for (let i = burstFlashes.length - 1; i >= 0; i--) {{
            const f = burstFlashes[i];
            f.life += dt;
            if (f.life >= f.maxLife) {{
              burstFlashes.splice(i, 1);
              continue;
            }}
            const ratio = f.life / f.maxLife;
            const curR = f.radius + (f.maxRadius - f.radius) * ratio;
            const grad = heartCtx.createRadialGradient(f.x, f.y, 1, f.x, f.y, curR);
            grad.addColorStop(0, f.color);
            grad.addColorStop(1, "rgba(0,0,0,0)");
            heartCtx.globalAlpha = (1 - ratio) * 0.34;
            heartCtx.fillStyle = grad;
            heartCtx.beginPath();
            heartCtx.arc(f.x, f.y, curR, 0, Math.PI * 2);
            heartCtx.fill();
          }}
          heartCtx.restore();
        }}

        // Update and render rising firework rockets
        if (rockets.length > 0) {{
          heartCtx.save();
          heartCtx.globalCompositeOperation = "lighter";
          for (let i = rockets.length - 1; i >= 0; i--) {{
            const r = rockets[i];
            r.px = r.x;
            r.py = r.y;
            r.age += dt;
            r.x += r.vx * dt;
            r.y += r.vy * dt;

            heartCtx.strokeStyle = r.color;
            heartCtx.lineWidth = 2.8;
            heartCtx.globalAlpha = 0.95;
            heartCtx.beginPath();
            heartCtx.moveTo(r.px, r.py);
            heartCtx.lineTo(r.x, r.y);
            heartCtx.stroke();

            heartCtx.fillStyle = "#ffffff";
            heartCtx.beginPath();
            heartCtx.arc(r.x, r.y, 2.6, 0, Math.PI * 2);
            heartCtx.fill();

            if (r.age >= r.flightTime) {{
              const burstCount = IS_PHONE
                ? 44 + Math.floor(Math.random() * 18)
                : 68 + Math.floor(Math.random() * 26);
              spawnFireworkBurst(r.x, r.y, burstCount, r.palette);
              rockets.splice(i, 1);
            }}
          }}
          heartCtx.restore();
        }}

        // Update and render colorful firework bursts with lush glowing comet trails
        if (sparks.length > 0) {{
          const maxSparks = IS_PHONE ? 1050 : 1800;
          if (sparks.length > maxSparks) {{
            sparks.splice(0, sparks.length - maxSparks);
          }}
          heartCtx.save();
          heartCtx.globalCompositeOperation = "lighter";
          for (let i = sparks.length - 1; i >= 0; i--) {{
            const s = sparks[i];
            s.life += dt;
            if (s.life >= s.maxLife) {{
              sparks.splice(i, 1);
              continue;
            }}
            s.p2x = s.px;
            s.p2y = s.py;
            s.px = s.x;
            s.py = s.y;
            const drag = Math.pow(0.24, dt);
            s.vx *= drag;
            s.vy = s.vy * drag + 106 * dt;
            s.x += s.vx * dt;
            s.y += s.vy * dt;

            const ratio = s.life / s.maxLife;
            let alpha = Math.max(0, 1 - ratio);
            if (s.twinkle && ratio > 0.42) {{
              alpha *= 0.55 + 0.45 * Math.sin(elapsedSec * 28 + i);
            }}

            heartCtx.globalAlpha = alpha * 0.88;
            heartCtx.strokeStyle = s.color;
            heartCtx.lineWidth = Math.max(1.2, s.radius * (0.55 + 0.65 * alpha));
            heartCtx.lineCap = "round";
            heartCtx.beginPath();
            heartCtx.moveTo(s.p2x, s.p2y);
            heartCtx.lineTo(s.px, s.py);
            heartCtx.lineTo(s.x, s.y);
            heartCtx.stroke();

            heartCtx.globalAlpha = alpha;
            heartCtx.fillStyle = ratio < 0.22 ? "#ffffff" : s.color;
            heartCtx.beginPath();
            heartCtx.arc(s.x, s.y, s.radius * (0.45 + 0.65 * alpha), 0, Math.PI * 2);
            heartCtx.fill();
          }}
          heartCtx.restore();
        }}
      }}

      // ============================================================
      // 3. MORPHING DOT-MATRIX PARTICLE TEXT (SHAPE SHIFTER)
      //    2x supersampled area-averaged sampling + crisp stroke separation
      // ============================================================
      const offscreenCanvas = document.createElement("canvas");
      const offscreenCtx = offscreenCanvas.getContext("2d", {{ willReadFrequently: true }});

      function initTextCanvas() {{
        textCanvas.width = Math.floor(width * dpr);
        textCanvas.height = Math.floor(height * dpr);
        textCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }}

      function getTextFontFamily() {{
        if (LANGUAGE === "zh") {{
          return '"Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Source Han Sans SC", "Heiti SC", sans-serif';
        }}
        return '"Outfit", "Montserrat", "Inter", "Segoe UI", "Helvetica Neue", Arial, sans-serif';
      }}

      function measureTrackedWidth(ctx, text, tracking) {{
        const chars = Array.from(text);
        if (chars.length <= 1 || tracking <= 0) {{
          return ctx.measureText(text).width;
        }}
        let total = 0;
        for (let i = 0; i < chars.length; i++) {{
          total += ctx.measureText(chars[i]).width;
          if (i < chars.length - 1) total += tracking;
        }}
        return total;
      }}

      function drawTrackedText(ctx, text, cx, cy, tracking) {{
        const chars = Array.from(text);
        if (chars.length <= 1 || tracking <= 0) {{
          ctx.textAlign = "center";
          ctx.fillText(text, cx, cy);
          return;
        }}
        const total = measureTrackedWidth(ctx, text, tracking);
        let cursor = cx - total * 0.5;
        ctx.textAlign = "left";
        for (let i = 0; i < chars.length; i++) {{
          const ch = chars[i];
          const cw = ctx.measureText(ch).width;
          ctx.fillText(ch, cursor, cy);
          cursor += cw + tracking;
        }}
      }}

      function sampleTextShape(rawText, kind) {{
        const lines = rawText.split("\\n");
        const isSingleChar = lines.length === 1 && Array.from(lines[0]).length === 1;
        const isChinese = LANGUAGE === "zh";

        // Use Bold (700) for English & countdown so inner holes (e, a, s, 6) stay open,
        // and SemiBold (600) for multi-stroke Chinese so dense radicals never fuse into blobs.
        const fontWeight = (isSingleChar || kind === "countdown")
          ? 700
          : (isChinese ? 600 : 700);
        const trackingRatio = isSingleChar ? 0 : (isChinese ? 0.075 : 0.045);

        const maxWidth = width * (IS_PHONE ? 0.90 : (isChinese ? 0.88 : 0.84));
        const maxHeight = height * (IS_PHONE ? (isChinese ? 0.56 : 0.52) : (isChinese ? 0.68 : 0.60));
        const fontFamily = getTextFontFamily();

        let fontSize;
        if (isSingleChar || kind === "countdown") {{
          fontSize = IS_PHONE
            ? Math.min(height * 0.28, width * 0.56, 220)
            : Math.min(height * 0.37, width * 0.38, 300);
        }} else if (isChinese) {{
          if (lines.length === 1) {{
            fontSize = IS_PHONE ? Math.min(height * 0.20, width * 0.26, 132) : Math.min(height * 0.36, 260);
          }} else {{
            fontSize = IS_PHONE ? Math.min(height * 0.16, width * 0.23, 112) : Math.min(height * 0.27, 210);
          }}
        }} else {{
          if (lines.length === 1) {{
            fontSize = IS_PHONE ? Math.min(height * 0.16, width * 0.26, 128) : Math.min(height * 0.26, 200);
          }} else if (lines.length >= 3) {{
            fontSize = IS_PHONE ? Math.min(height * 0.125, width * 0.21, 96) : Math.min(height * 0.175, 136);
          }} else {{
            fontSize = IS_PHONE ? Math.min(height * 0.145, width * 0.22, 108) : Math.min(height * 0.20, 158);
          }}
        }}

        offscreenCtx.font = `${{fontWeight}} ${{Math.round(fontSize)}}px ${{fontFamily}}`;
        let widest = 0;
        const probeTracking = fontSize * trackingRatio;
        for (const line of lines) {{
          widest = Math.max(widest, measureTrackedWidth(offscreenCtx, line, probeTracking));
        }}
        if (widest > maxWidth && widest > 0) {{
          fontSize = fontSize * (maxWidth / widest);
        }}
        const lineHeightRatio = lines.length > 1 ? (isChinese ? 1.20 : 1.22) : 1.05;
        if (lines.length * fontSize * lineHeightRatio > maxHeight) {{
          fontSize = maxHeight / (lines.length * lineHeightRatio);
        }}
        fontSize = Math.max(IS_PHONE ? 30 : 40, Math.round(fontSize));

        let gap;
        if (IS_PHONE) {{
          if (isChinese) {{
            gap = Math.max(3, Math.min(5, Math.round(fontSize / 26)));
          }} else {{
            gap = isSingleChar
              ? Math.max(4, Math.min(7, Math.round(fontSize / 26)))
              : Math.max(3, Math.min(5, Math.round(fontSize / 17)));
          }}
        }} else if (isChinese) {{
          gap = isSingleChar
            ? Math.max(5, Math.min(8, Math.round(fontSize / 34)))
            : Math.max(4, Math.min(7, Math.round(fontSize / 32)));
        }} else {{
          gap = isSingleChar
            ? Math.max(5, Math.min(10, Math.round(fontSize / 26)))
            : Math.max(4, Math.min(7, Math.round(fontSize / 21)));
        }}

        // Render text once at 2x supersampled resolution so every stroke is anti-aliased evenly
        const SS = 2;
        const w = Math.max(1, Math.floor(width));
        const h = Math.max(1, Math.floor(height));
        const sw = w * SS;
        const sh = h * SS;
        offscreenCanvas.width = sw;
        offscreenCanvas.height = sh;

        offscreenCtx.clearRect(0, 0, sw, sh);
        offscreenCtx.fillStyle = "#ffffff";
        offscreenCtx.textBaseline = "middle";
        offscreenCtx.font = `${{fontWeight}} ${{fontSize * SS}}px ${{fontFamily}}`;

        const trackingSS = fontSize * trackingRatio * SS;
        const lineHeightSS = fontSize * lineHeightRatio * SS;
        const totalHSS = (lines.length - 1) * lineHeightSS;
        const startYSS = sh * 0.5 - totalHSS * 0.5;

        for (let i = 0; i < lines.length; i++) {{
          drawTrackedText(offscreenCtx, lines[i], sw * 0.5, startYSS + i * lineHeightSS, trackingSS);
        }}

        const imgData = offscreenCtx.getImageData(0, 0, sw, sh).data;

        // Area-averaged 3x3 sub-cell kernel prevents single-pixel stroke dropouts & lopsided letters
        function extractWithGap(step) {{
          const pts = [];
          let minX = w, maxX = 0, minY = h, maxY = 0;
          const cellSS = step * SS;
          const o1 = Math.floor(cellSS * 0.25);
          const o2 = Math.floor(cellSS * 0.50);
          const o3 = Math.max(o2, Math.floor(cellSS * 0.75));
          const offsets = [o1, o2, o3];
          const alphaThreshold = isChinese ? 92 : 104;

          for (let y = 0; y <= h - step; y += step) {{
            const syBase = y * SS;
            for (let x = 0; x <= w - step; x += step) {{
              const sxBase = x * SS;
              let sumAlpha = 0;
              for (let ky = 0; ky < 3; ky++) {{
                const rowOff = (syBase + offsets[ky]) * sw;
                for (let kx = 0; kx < 3; kx++) {{
                  sumAlpha += imgData[(rowOff + sxBase + offsets[kx]) * 4 + 3];
                }}
              }}
              // Slight center boost preserves crisp corners & thin crossbars consistently
              const centerAlpha = imgData[((syBase + o2) * sw + sxBase + o2) * 4 + 3];
              const avgAlpha = (sumAlpha + centerAlpha) / 10;

              if (avgAlpha >= alphaThreshold) {{
                const px = x + step * 0.5;
                const py = y + step * 0.5;
                pts.push({{ x: px, y: py }});
                if (px < minX) minX = px;
                if (px > maxX) maxX = px;
                if (py < minY) minY = py;
                if (py > maxY) maxY = py;
              }}
            }}
          }}

          if (pts.length > 0) {{
            const offsetX = w * 0.5 - (minX + maxX) * 0.5;
            // Lift the final slide slightly so the Take Photo button sits cleanly below 2027
            const verticalShift = kind === "finale" ? (IS_PHONE ? -h * 0.085 : -h * 0.055) : 0;
            const offsetY = h * 0.5 + verticalShift - (minY + maxY) * 0.5;
            for (let i = 0; i < pts.length; i++) {{
              pts[i].x += offsetX;
              pts[i].y += offsetY;
            }}
          }}
          return pts;
        }}

        const maxPoints = IS_PHONE
          ? (isChinese ? 3800 : 3400)
          : (isChinese ? 5000 : 4400);
        let points = extractWithGap(gap);
        while (points.length > maxPoints && gap < 16) {{
          gap += 1;
          points = extractWithGap(gap);
        }}

        const dotRadius = isChinese
          ? (IS_PHONE ? Math.max(0.88, Math.min(1.45, gap * 0.30)) : Math.max(1.15, Math.min(1.75, gap * 0.28)))
          : (IS_PHONE ? Math.max(1.05, Math.min(1.95, gap * 0.34)) : Math.max(1.35, Math.min(2.55, gap * 0.34)));
        return {{ points, dotRadius, gap }};
      }}

      class Dot {{
        constructor(x, y, radius) {{
          this.x = x;
          this.y = y;
          this.z = radius;
          this.targetZ = radius;
          this.a = 0.08;
          this.targetA = 0.98;
          this.tx = x;
          this.ty = y;
          this.e = 0.175 + Math.random() * 0.045;
          this.isFree = false;
          this.queue = [];
          this.seed = Math.random() * Math.PI * 2;
          this.renderX = x;
          this.renderY = y;
        }}

        moveTo(x, y, radius, alpha, scatterFirst) {{
          this.queue.length = 0;
          if (scatterFirst) {{
            const angle = Math.random() * Math.PI * 2;
            const dist = 16 + Math.random() * 54;
            this.queue.push({{
              x: this.x + Math.cos(angle) * dist,
              y: this.y + Math.sin(angle) * dist,
              z: radius * (1.35 + Math.random() * 0.35),
              a: 0.65,
              hold: 0.015 + Math.random() * 0.025,
            }});
          }}
          this.queue.push({{
            x,
            y,
            z: radius,
            a: alpha,
            hold: 0,
          }});
          this.isFree = false;
          this.advanceQueue();
        }}

        releaseToAmbient() {{
          this.queue.length = 0;
          this.isFree = true;
          this.tx = Math.random() * width;
          this.ty = Math.random() * height;
          this.targetZ = 1.0 + Math.random() * 1.2;
          this.targetA = 0.08 + Math.random() * 0.14;
        }}

        advanceQueue() {{
          if (this.queue.length === 0) return;
          const next = this.queue.shift();
          this.tx = next.x;
          this.ty = next.y;
          this.targetZ = next.z;
          this.targetA = next.a;
          this.holdTime = next.hold || 0;
        }}

        update(dt, elapsedSec) {{
          const stepFactor = Math.min(2.2, dt * 60);
          const ease = 1 - Math.pow(1 - this.e, stepFactor);

          if (this.isFree) {{
            const dx = this.tx - this.x;
            const dy = this.ty - this.y;
            this.x += dx * ease * 0.16;
            this.y += dy * ease * 0.16;
            this.z += (this.targetZ - this.z) * ease * 0.4;
            this.a += (this.targetA - this.a) * ease * 0.4;
            if (Math.hypot(dx, dy) < 28) {{
              this.tx = Math.random() * width;
              this.ty = Math.random() * height;
            }}
            this.renderX = this.x;
            this.renderY = this.y;
            return;
          }}

          const dx = this.tx - this.x;
          const dy = this.ty - this.y;
          const dist = Math.hypot(dx, dy);

          if (this.queue.length > 0) {{
            this.x += dx * Math.min(1, ease * 1.7);
            this.y += dy * Math.min(1, ease * 1.7);
            this.z += (this.targetZ - this.z) * Math.min(1, ease * 1.7);
            this.a += (this.targetA - this.a) * Math.min(1, ease * 1.4);
            this.holdTime -= dt;
            if (dist < 18 || this.holdTime <= 0) {{
              this.advanceQueue();
            }}
          }} else if (dist < 0.35) {{
            this.x = this.tx;
            this.y = this.ty;
            this.z += (this.targetZ - this.z) * Math.min(1, ease * 2.4);
            this.a += (this.targetA - this.a) * Math.min(1, ease * 2.0);
          }} else {{
            this.x += dx * Math.min(1, ease * 1.9);
            this.y += dy * Math.min(1, ease * 1.9);
            const bloomScale = this.targetZ < 1.8 ? 0.008 : 0.018;
            const maxBloom = this.targetZ < 1.8 ? this.targetZ * 0.65 : this.targetZ * 1.1;
            const flightBloom = Math.min(dist * bloomScale, maxBloom);
            const desiredZ = this.targetZ + flightBloom;
            this.z += (desiredZ - this.z) * Math.min(1, ease * 2.1);
            this.a += (this.targetA - this.a) * Math.min(1, ease * 1.8);
          }}

          const shimmerAmp = this.targetZ < 1.8 ? 0.07 : 0.12;
          this.renderX = this.x + (dist < 1.0 ? Math.sin(elapsedSec * 2.6 + this.seed) * shimmerAmp : 0);
          this.renderY = this.y + (dist < 1.0 ? Math.cos(elapsedSec * 2.2 + this.seed) * shimmerAmp : 0);
        }}
      }}

      const dots = [];
      let hasRenderedFirstSlide = false;

      function shuffleArray(arr) {{
        for (let i = arr.length - 1; i > 0; i--) {{
          const j = Math.floor(Math.random() * (i + 1));
          const tmp = arr[i];
          arr[i] = arr[j];
          arr[j] = tmp;
        }}
      }}

      function disperseAllDots() {{
        if (dots.length > 90) {{
          dots.length = 90;
        }}
        for (let i = 0; i < dots.length; i++) {{
          dots[i].releaseToAmbient();
        }}
      }}

      function morphToText(text, kind, allowScatter = true) {{
        const {{ points, dotRadius }} = sampleTextShape(text, kind);
        shuffleArray(points);

        const scatterFirst = allowScatter && hasRenderedFirstSlide;
        hasRenderedFirstSlide = true;

        const needed = points.length;
        const existing = dots.length;

        let dotIdx = 0;
        for (let i = 0; i < needed; i++) {{
          const pt = points[i];
          if (dotIdx < existing) {{
            dots[dotIdx].moveTo(pt.x, pt.y, dotRadius, 0.98, scatterFirst);
            dotIdx++;
          }} else {{
            const angle = Math.random() * Math.PI * 2;
            const radius = Math.random() * Math.min(width, height) * 0.18;
            const sx = width * 0.5 + Math.cos(angle) * radius;
            const sy = height * 0.5 + Math.sin(angle) * radius;
            const d = new Dot(sx, sy, dotRadius * 1.15);
            d.moveTo(pt.x, pt.y, dotRadius, 0.98, false);
            dots.push(d);
            dotIdx++;
          }}
        }}

        const maxPool = Math.max(needed + 60, 200);
        if (dots.length > maxPool) {{
          dots.length = maxPool;
        }}
        for (let i = needed; i < dots.length; i++) {{
          dots[i].releaseToAmbient();
        }}
      }}

      // Ultra-fast bucketed batch rendering (only 4 fill() calls total!)
      function renderTextDots(dt, elapsedSec) {{
        textCtx.clearRect(0, 0, width, height);

        for (let i = 0; i < dots.length; i++) {{
          dots[i].update(dt, elapsedSec);
        }}

        // Pass 1: Subtle dark rim behind settled active dots for crisp contrast
        textCtx.fillStyle = "rgba(10, 0, 10, 0.46)";
        textCtx.beginPath();
        for (let i = 0; i < dots.length; i++) {{
          const d = dots[i];
          if (!d.isFree && d.a > 0.7 && d.z > 0.4) {{
            const hr = d.z * 1.4;
            textCtx.moveTo(d.renderX + hr, d.renderY);
            textCtx.arc(d.renderX, d.renderY, hr, 0, Math.PI * 2);
          }}
        }}
        textCtx.fill();

        // Pass 2: Bright settled dots (warm champagne-gold-white for CNY, pure white for New Year)
        textCtx.fillStyle = IS_CNY ? "rgba(255, 248, 224, 0.98)" : "rgba(255, 255, 255, 0.98)";
        textCtx.beginPath();
        for (let i = 0; i < dots.length; i++) {{
          const d = dots[i];
          if (!d.isFree && d.a >= 0.82 && d.z > 0.2) {{
            textCtx.moveTo(d.renderX + d.z, d.renderY);
            textCtx.arc(d.renderX, d.renderY, d.z, 0, Math.PI * 2);
          }}
        }}
        textCtx.fill();

        // Pass 3: Mid-flight transitioning dots
        textCtx.fillStyle = IS_CNY ? "rgba(255, 224, 150, 0.65)" : "rgba(255, 255, 255, 0.62)";
        textCtx.beginPath();
        for (let i = 0; i < dots.length; i++) {{
          const d = dots[i];
          if (!d.isFree && d.a < 0.82 && d.a > 0.12 && d.z > 0.2) {{
            textCtx.moveTo(d.renderX + d.z, d.renderY);
            textCtx.arc(d.renderX, d.renderY, d.z, 0, Math.PI * 2);
          }}
        }}
        textCtx.fill();

        // Pass 4: Faint ambient stardust dots
        textCtx.fillStyle = IS_CNY ? "rgba(255, 210, 120, 0.18)" : "rgba(255, 255, 255, 0.16)";
        textCtx.beginPath();
        for (let i = 0; i < dots.length; i++) {{
          const d = dots[i];
          if (d.isFree && d.a > 0.02 && d.z > 0.2) {{
            textCtx.moveTo(d.renderX + d.z, d.renderY);
            textCtx.arc(d.renderX, d.renderY, d.z, 0, Math.PI * 2);
          }}
        }}
        textCtx.fill();
      }}

      // ============================================================
      // 4. HIGH-ENERGY 128 BPM FESTIVAL HYPE SYNTH ANTHEM (WEB AUDIO)
      //    New Year: Uplifting F -> G -> Am -> C festival anthem
      //    CNY 2027: Joyous festive Chinese pentatonic celebration!
      // ============================================================
      let audioCtx = null;
      let masterGain = null;
      let noiseBuffer = null;
      let isMusicOn = false;
      let musicScheduler = null;
      let nextStepTime = 0;
      let currentStep = 0;

      const BPM = 128;
      const STEP_SEC = 60 / BPM / 4; // 16th-note step (~0.117s)

      const CHORD_ROOTS = IS_CNY
        ? [261.63, 293.66, 329.63, 261.63] // C4, D4, E4, C4 festive pentatonic root
        : [174.61, 196.00, 220.00, 261.63]; // F3, G3, A3, C4

      const CHORD_TRIADS = IS_CNY
        ? [
            [523.25, 659.25, 783.99], // C5 major
            [587.33, 783.99, 880.00], // D/G pentatonic
            [659.25, 783.99, 1046.5], // Em/C6 sparkle
            [523.25, 659.25, 783.99], // C5 triumph
          ]
        : [
            [349.23, 440.00, 523.25], // F4 major
            [392.00, 493.88, 587.33], // G4 major
            [440.00, 523.25, 659.25], // A4 minor
            [523.25, 659.25, 783.99], // C5 major
          ];

      const LEAD_MELODY = IS_CNY
        ? [
            // Joyous Chinese Pentatonic CNY Celebration (C D E G A C6 D6 E6)
            783.99, 0, 880.00, 0, 1046.50, 0, 880.00, 783.99,
            659.25, 0, 783.99, 0, 880.00, 0, 783.99, 0,
            1046.50, 0, 1174.66, 0, 1318.51, 0, 1174.66, 1046.50,
            880.00, 0, 1046.50, 0, 783.99, 0, 659.25, 0,
            783.99, 880.00, 1046.50, 0, 1318.51, 0, 1174.66, 0,
            1046.50, 0, 880.00, 783.99, 659.25, 0, 587.33, 0,
            523.25, 0, 659.25, 0, 783.99, 0, 1046.50, 1174.66,
            1318.51, 0, 1046.50, 0, 1046.50, 0, 0, 0,
          ]
        : [
            // Bar 1 (F major)
            523.25, 0, 659.25, 0, 783.99, 0, 659.25, 783.99,
            880.00, 0, 783.99, 0, 659.25, 0, 523.25, 0,
            // Bar 2 (G major)
            587.33, 0, 783.99, 0, 987.77, 0, 783.99, 987.77,
            1046.50, 0, 987.77, 0, 783.99, 0, 587.33, 0,
            // Bar 3 (A minor)
            659.25, 0, 880.00, 0, 1046.50, 0, 880.00, 1046.50,
            1174.66, 0, 1046.50, 0, 880.00, 0, 783.99, 0,
            // Bar 4 (C major peak!)
            1046.50, 0, 1046.50, 0, 1318.51, 0, 1174.66, 1046.50,
            1567.98, 0, 1318.51, 0, 1046.50, 1174.66, 1318.51, 0,
          ];

      function ensureAudioReady() {{
        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (!AudioContextClass) return false;
        if (!audioCtx) {{
          audioCtx = new AudioContextClass();
          const comp = audioCtx.createDynamicsCompressor();
          comp.threshold.setValueAtTime(-14, audioCtx.currentTime);
          comp.ratio.setValueAtTime(5, audioCtx.currentTime);
          masterGain = audioCtx.createGain();
          masterGain.gain.setValueAtTime(0.42, audioCtx.currentTime);
          masterGain.connect(comp);
          comp.connect(audioCtx.destination);

          const bufLen = audioCtx.sampleRate * 1.0;
          noiseBuffer = audioCtx.createBuffer(1, bufLen, audioCtx.sampleRate);
          const data = noiseBuffer.getChannelData(0);
          for (let i = 0; i < bufLen; i++) {{
            data[i] = Math.random() * 2 - 1;
          }}
        }}
        return true;
      }}

      function triggerKick(t) {{
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(155, t);
        osc.frequency.exponentialRampToValueAtTime(42, t + 0.11);
        gain.gain.setValueAtTime(0.85, t);
        gain.gain.exponentialRampToValueAtTime(0.001, t + 0.22);
        osc.connect(gain);
        gain.connect(masterGain);
        osc.start(t);
        osc.stop(t + 0.24);
      }}

      function triggerClap(t) {{
        const src = audioCtx.createBufferSource();
        src.buffer = noiseBuffer;
        const filter = audioCtx.createBiquadFilter();
        filter.type = "bandpass";
        filter.frequency.setValueAtTime(1450, t);
        filter.Q.setValueAtTime(1.1, t);
        const gain = audioCtx.createGain();
        gain.gain.setValueAtTime(0.38, t);
        gain.gain.exponentialRampToValueAtTime(0.001, t + 0.15);
        src.connect(filter);
        filter.connect(gain);
        gain.connect(masterGain);
        src.start(t);
        src.stop(t + 0.16);
      }}

      function triggerHiHat(t, open = false) {{
        const src = audioCtx.createBufferSource();
        src.buffer = noiseBuffer;
        const filter = audioCtx.createBiquadFilter();
        filter.type = "highpass";
        filter.frequency.setValueAtTime(7500, t);
        const gain = audioCtx.createGain();
        const dur = open ? 0.14 : 0.045;
        gain.gain.setValueAtTime(open ? 0.16 : 0.11, t);
        gain.gain.exponentialRampToValueAtTime(0.001, t + dur);
        src.connect(filter);
        filter.connect(gain);
        gain.connect(masterGain);
        src.start(t);
        src.stop(t + dur + 0.01);
      }}

      function triggerBass(t, freq) {{
        const osc = audioCtx.createOscillator();
        const filter = audioCtx.createBiquadFilter();
        const gain = audioCtx.createGain();
        osc.type = "sawtooth";
        osc.frequency.setValueAtTime(freq, t);
        filter.type = "lowpass";
        filter.frequency.setValueAtTime(920, t);
        filter.frequency.exponentialRampToValueAtTime(220, t + 0.18);
        gain.gain.setValueAtTime(0.28, t);
        gain.gain.exponentialRampToValueAtTime(0.001, t + 0.2);
        osc.connect(filter);
        filter.connect(gain);
        gain.connect(masterGain);
        osc.start(t);
        osc.stop(t + 0.21);
      }}

      function triggerLead(t, freq, dur = 0.22) {{
        [-6, 6].forEach((detune) => {{
          const osc = audioCtx.createOscillator();
          const filter = audioCtx.createBiquadFilter();
          const gain = audioCtx.createGain();
          osc.type = "sawtooth";
          osc.frequency.setValueAtTime(freq, t);
          osc.detune.setValueAtTime(detune, t);
          filter.type = "lowpass";
          filter.frequency.setValueAtTime(4200, t);
          filter.frequency.exponentialRampToValueAtTime(1600, t + dur);
          gain.gain.setValueAtTime(0.001, t);
          gain.gain.linearRampToValueAtTime(0.11, t + 0.015);
          gain.gain.exponentialRampToValueAtTime(0.001, t + dur);
          osc.connect(filter);
          filter.connect(gain);
          gain.connect(masterGain);
          osc.start(t);
          osc.stop(t + dur + 0.02);
        }});
      }}

      function triggerChordStab(t, triad, isHypePeak = false) {{
        const vol = isHypePeak ? 0.095 : 0.07;
        const dur = isHypePeak ? 0.34 : 0.24;
        triad.forEach((f) => {{
          const osc = audioCtx.createOscillator();
          const filter = audioCtx.createBiquadFilter();
          const gain = audioCtx.createGain();
          osc.type = "sawtooth";
          osc.frequency.setValueAtTime(f, t);
          filter.type = "lowpass";
          filter.frequency.setValueAtTime(2800, t);
          filter.frequency.exponentialRampToValueAtTime(900, t + dur);
          gain.gain.setValueAtTime(vol, t);
          gain.gain.exponentialRampToValueAtTime(0.001, t + dur);
          osc.connect(filter);
          filter.connect(gain);
          gain.connect(masterGain);
          osc.start(t);
          osc.stop(t + dur + 0.02);
        }});
      }}

      function playFireworkPop() {{
        if (!isMusicOn || !audioCtx || audioCtx.state !== "running" || !noiseBuffer) return;
        const t = audioCtx.currentTime;
        const src = audioCtx.createBufferSource();
        src.buffer = noiseBuffer;
        const filter = audioCtx.createBiquadFilter();
        filter.type = "bandpass";
        filter.frequency.setValueAtTime(750 + Math.random() * 900, t);
        const gain = audioCtx.createGain();
        gain.gain.setValueAtTime(0.14, t);
        gain.gain.exponentialRampToValueAtTime(0.001, t + 0.22);
        src.connect(filter);
        filter.connect(gain);
        gain.connect(masterGain);
        src.start(t);
        src.stop(t + 0.24);
      }}

      function scheduleStep(stepIndex, t) {{
        const stepInBar = stepIndex % 16;
        const barIdx = Math.floor((stepIndex % 64) / 16);
        const root = CHORD_ROOTS[barIdx];
        const triad = CHORD_TRIADS[barIdx];
        const kind = SEQUENCE[currentSlide]?.kind;
        const isPeak = kind === "finale" || kind === "happy";

        if (stepInBar % 4 === 0) {{
          triggerKick(t);
        }}

        if (stepInBar === 4 || stepInBar === 12) {{
          triggerClap(t);
        }} else if ((kind === "countdown" || isPeak) && stepInBar >= 13) {{
          triggerClap(t);
        }}

        if (stepInBar % 4 === 2) {{
          triggerHiHat(t, true);
        }} else if (stepInBar % 2 === 1) {{
          triggerHiHat(t, false);
        }}

        if (stepInBar % 2 === 0) {{
          const bassFreq = stepInBar % 4 === 0 ? root * 0.5 : root;
          triggerBass(t, bassFreq);
        }} else if (stepInBar === 11 || stepInBar === 15) {{
          triggerBass(t, root * 1.5);
        }}

        if (stepInBar === 0 || stepInBar === 3 || stepInBar === 6 || stepInBar === 10 || stepInBar === 14) {{
          triggerChordStab(t, triad, isPeak);
        }}

        const leadNote = LEAD_MELODY[stepIndex % LEAD_MELODY.length];
        if (leadNote > 0) {{
          triggerLead(t, leadNote, 0.24);
          if (isPeak && stepInBar % 4 === 0) {{
            triggerLead(t, leadNote * 2, 0.18);
          }}
        }}
      }}

      function startMusic() {{
        try {{
          if (!ensureAudioReady()) return;
          isMusicOn = true;
          updateSoundUI();
          if (audioCtx.state === "suspended") {{
            audioCtx.resume().then(() => {{
              if (audioCtx && isMusicOn) {{
                nextStepTime = audioCtx.currentTime + 0.04;
              }}
            }}).catch(() => {{}});
          }}
          if (musicScheduler) clearInterval(musicScheduler);

          nextStepTime = audioCtx.currentTime + 0.04;
          musicScheduler = setInterval(() => {{
            if (!isMusicOn || !audioCtx || audioCtx.state !== "running") return;
            if (nextStepTime < audioCtx.currentTime - 0.35) {{
              nextStepTime = audioCtx.currentTime + 0.04;
            }}
            while (nextStepTime < audioCtx.currentTime + 0.14) {{
              scheduleStep(currentStep, nextStepTime);
              nextStepTime += STEP_SEC;
              currentStep = (currentStep + 1) % 64;
            }}
          }}, 35);
        }} catch (_) {{}}
      }}

      function unlockAudioOnGesture() {{
        if (!isMusicOn) return;
        if (!audioCtx) {{
          startMusic();
          return;
        }}
        if (audioCtx.state === "suspended") {{
          audioCtx.resume().then(() => {{
            if (audioCtx && isMusicOn) {{
              nextStepTime = audioCtx.currentTime + 0.04;
            }}
          }}).catch(() => {{}});
        }}
      }}

      ["pointerdown", "touchstart", "keydown"].forEach((evt) => {{
        window.addEventListener(evt, unlockAudioOnGesture, {{ passive: true }});
      }});

      function stopMusic() {{
        isMusicOn = false;
        if (musicScheduler) {{
          clearInterval(musicScheduler);
          musicScheduler = null;
        }}
        updateSoundUI();
      }}

      function updateSoundUI() {{
        soundIcon.innerHTML = isMusicOn ? ICONS.soundOn : ICONS.soundOff;
        const txt = isMusicOn ? LABELS.soundOn : LABELS.soundOff;
        soundLabel.textContent = txt;
        btnSound.title = txt;
        btnSound.classList.toggle("active", isMusicOn);
      }}

      // ============================================================
      // 5. SEQUENCER (PAUSES AT GRAND FINALE) & INTERACTIONS
      // ============================================================
      let currentSlide = 0;
      let slideTimer = 0;
      let isPaused = false;
      let reachedEnd = false;
      let photoCtaTimer = null;

      function updateProgressUI() {{
        progressDotButtons.forEach((btn, idx) => {{
          btn.classList.toggle("current", idx === currentSlide);
        }});
      }}

      function setPhotoCtaVisible(visible) {{
        photoCtaWrap.classList.toggle("visible", visible);
        photoCtaWrap.setAttribute("aria-hidden", visible ? "false" : "true");
      }}

      function setNoteVisible(visible) {{
        noteOverlay.classList.toggle("visible", visible);
        noteOverlay.setAttribute("aria-hidden", visible ? "false" : "true");
        textCanvas.style.opacity = visible ? "0" : "1";
      }}

      function showSlide(idx, immediateCta = false) {{
        currentSlide = Math.max(0, Math.min(idx, SEQUENCE.length - 1));
        slideTimer = 0;
        const item = SEQUENCE[currentSlide];
        reachedEnd = item.kind === "finale";

        if (photoCtaTimer) {{
          clearTimeout(photoCtaTimer);
          photoCtaTimer = null;
        }}
        setPhotoCtaVisible(false);

        if (item.kind === "note") {{
          disperseAllDots();
          setNoteVisible(true);
        }} else {{
          setNoteVisible(false);
          morphToText(item.text, item.kind);
        }}

        updateProgressUI();

        if (item.kind === "happy") {{
          const burst = IS_PHONE ? 38 : 56;
          spawnFireworkBurst(width * 0.22, height * 0.26, burst);
          spawnFireworkBurst(width * 0.78, height * 0.24, burst);
        }} else if (item.kind === "finale") {{
          finaleFireworkTimer = 0;
          launchFinaleVolley(IS_PHONE ? 4 : 6);
          // Show the eye-catching Take Photo button ~1 second after the final slide appears
          photoCtaTimer = setTimeout(() => {{
            if (SEQUENCE[currentSlide]?.kind === "finale") {{
              setPhotoCtaVisible(true);
            }}
          }}, immediateCta ? 260 : 1000);
        }}
      }}

      function jumpToSlide(idx) {{
        showSlide(idx, false);
      }}

      btnTakePhoto.addEventListener("click", (ev) => {{
        ev.stopPropagation();
        window.parent.postMessage({{ type: "OPEN_PHOTO_BOOTH_2027" }}, "*");
      }});

      noteCard.addEventListener("click", (ev) => {{
        ev.stopPropagation();
      }});

      btnNoteContinue.addEventListener("click", (ev) => {{
        ev.stopPropagation();
        if (currentSlide + 1 < SEQUENCE.length) {{
          showSlide(currentSlide + 1);
        }}
      }});

      btnSound.addEventListener("click", (ev) => {{
        ev.stopPropagation();
        if (isMusicOn) {{
          stopMusic();
        }} else {{
          startMusic();
        }}
      }});

      btnPause.addEventListener("click", (ev) => {{
        ev.stopPropagation();
        isPaused = !isPaused;
        pauseIcon.innerHTML = isPaused ? ICONS.play : ICONS.pause;
        const txt = isPaused ? LABELS.play : LABELS.pause;
        pauseLabel.textContent = txt;
        btnPause.title = txt;
        btnPause.classList.toggle("active", isPaused);
      }});

      btnReplay.addEventListener("click", (ev) => {{
        ev.stopPropagation();
        isPaused = false;
        reachedEnd = false;
        pauseIcon.innerHTML = ICONS.pause;
        pauseLabel.textContent = LABELS.pause;
        btnPause.title = LABELS.pause;
        btnPause.classList.remove("active");
        hasRenderedFirstSlide = false;
        showSlide(0);
      }});

      stage.addEventListener("click", (ev) => {{
        const rect = stage.getBoundingClientRect();
        spawnFireworkBurst(
          ev.clientX - rect.left,
          ev.clientY - rect.top,
          IS_PHONE ? 46 : 64
        );
      }});

      setTimeout(() => {{
        hintTextEl.style.opacity = "0";
      }}, 9000);

      let resizeTimeout = null;
      window.addEventListener("resize", () => {{
        measureStage();
        initMatrix();
        initHeartCanvas();
        initTextCanvas();
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(() => {{
          const item = SEQUENCE[currentSlide];
          if (item && item.kind !== "note") {{
            morphToText(item.text, item.kind);
          }}
        }}, 120);
      }});

      // ============================================================
      // 6. BOOTSTRAP & MAIN LOOP
      // ============================================================
      async function waitForFonts() {{
        if (!document.fonts || !document.fonts.load) return;
        try {{
          const allChars = Array.from(
            new Set(SEQUENCE.map((s) => s.text).join("").replace(/\\s+/g, ""))
          ).join("");
          const loads = [
            document.fonts.load('700 120px "Outfit"', allChars || "20262027HappyNewYear"),
            document.fonts.load('600 120px "Outfit"', allChars || "20262027HappyNewYear"),
          ];
          if (LANGUAGE === "zh") {{
            loads.push(
              document.fonts.load('600 120px "Noto Sans SC"', allChars),
              document.fonts.load('700 120px "Noto Sans SC"', allChars)
            );
          }}
          await Promise.race([
            Promise.all(loads),
            new Promise((resolve) => setTimeout(resolve, 2200)),
          ]);
        }} catch (_) {{}}
      }}

      let lateFontRefined = false;
      if (document.fonts && typeof document.fonts.addEventListener === "function") {{
        document.fonts.addEventListener("loadingdone", () => {{
          if (lateFontRefined) return;
          lateFontRefined = true;
          const item = SEQUENCE[currentSlide];
          if (item && item.kind !== "note" && hasRenderedFirstSlide) {{
            morphToText(item.text, item.kind, false);
          }}
        }});
      }}

      let lastTime = performance.now();
      let startTime = lastTime;

      function animate(now) {{
        const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
        lastTime = now;
        const elapsedSec = (now - startTime) / 1000;

        renderMatrix(now);
        renderHeartAndFireworks(dt, elapsedSec);
        renderTextDots(dt, elapsedSec);

        // Advance sequence automatically until reaching the Grand Finale, then pause there!
        if (!isPaused && !reachedEnd) {{
          slideTimer += dt * 1000;
          const currentDuration = SEQUENCE[currentSlide]?.duration || 3200;
          if (currentDuration > 0 && slideTimer >= currentDuration) {{
            if (currentSlide + 1 < SEQUENCE.length) {{
              showSlide(currentSlide + 1);
            }} else {{
              reachedEnd = true;
            }}
          }}
        }}

        requestAnimationFrame(animate);
      }}

      async function init() {{
        measureStage();
        initMatrix();
        initHeartCanvas();
        initTextCanvas();
        await waitForFonts();
        // Enable music on by default (with automatic gesture unlock fallback for strict browsers)
        startMusic();
        if (START_AT_FINALE) {{
          showSlide(SEQUENCE.length - 1, true);
        }} else {{
          showSlide(0, false);
        }}
        lastTime = performance.now();
        startTime = lastTime;
        requestAnimationFrame(animate);
      }}

      init();
    }})();
  </script>
</body>
</html>
"""
