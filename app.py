"""2026 -> 2027 Cross-Year Wishes Streamlit Application."""

from __future__ import annotations

import html

import streamlit as st
import streamlit.components.v1 as components

from animation import LanguageCode, ShowMode, build_cross_year_html
from portal import get_gate_content, get_portal_status

GOOGLE_FONTS_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com" />'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />'
    '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@500;700;900'
    '&family=Noto+Serif+SC:wght@500;700&family=Outfit:wght@400;600;800;900&display=swap" rel="stylesheet" />'
)

LANDING_CSS = """<style>
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer,
#MainMenu {
  display: none !important;
}

.stApp,
.stApp * {
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
}

.stApp {
  background:
    radial-gradient(circle at 50% 42%, rgba(255, 58, 152, 0.22) 0%, rgba(138, 43, 226, 0.12) 32%, rgba(0, 0, 0, 1) 70%),
    #000000 !important;
  color: #ffffff !important;
  min-height: 100vh !important;
  overflow: hidden !important;
}

[data-testid="stAppViewContainer"] > .main,
section.main {
  background: transparent !important;
}

.block-container {
  max-width: 720px !important;
  min-height: 100vh !important;
  padding: 2rem 1.5rem !important;
  display: flex !important;
  flex-direction: column !important;
  justify-content: center !important;
  align-items: center !important;
}

.hero-wrap {
  width: 100%;
  text-align: center;
  margin-bottom: 2.1rem;
  position: relative;
  z-index: 2;
}

.year-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 7px 22px;
  border-radius: 999px;
  border: 1px solid rgba(255, 110, 185, 0.45);
  background: rgba(255, 64, 154, 0.12);
  color: #ffb8df;
  font-size: 0.9rem;
  font-weight: 700;
  letter-spacing: 0.22em;
  margin-bottom: 1.3rem;
  box-shadow: 0 0 28px rgba(255, 77, 166, 0.25);
}

.heart-emblem {
  font-size: 3.1rem;
  line-height: 1;
  margin-bottom: 0.7rem;
  display: inline-block;
  color: #ff4da6;
  text-shadow:
    0 0 18px rgba(255, 77, 166, 0.95),
    0 0 42px rgba(255, 77, 166, 0.55);
  animation: heartBeat 1.8s ease-in-out infinite;
}

@keyframes heartBeat {
  0%, 100% { transform: scale(1); }
  14% { transform: scale(1.16); }
  28% { transform: scale(1.02); }
  42% { transform: scale(1.11); }
  62% { transform: scale(1); }
}

.hero-title {
  font-size: clamp(2.8rem, 7vw, 4.6rem);
  font-weight: 900;
  line-height: 1.1;
  letter-spacing: 0.06em;
  text-indent: 0.06em;
  text-align: center;
  margin: 0 auto 0.75rem auto;
  background: linear-gradient(180deg, #ffffff 15%, #ffd6ec 65%, #ff6eb8 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 0 26px rgba(255, 77, 166, 0.42));
}

.hero-subtitle {
  font-size: clamp(0.98rem, 2.4vw, 1.18rem);
  font-weight: 500;
  color: rgba(255, 224, 240, 0.84);
  letter-spacing: 0.14em;
  text-align: center;
  margin: 0;
}

/* Language buttons */
div[data-testid="stHorizontalBlock"] {
  width: 100% !important;
  max-width: 540px !important;
  margin: 0 auto !important;
  gap: 1.25rem !important;
}

div[data-testid="stButton"] > button {
  width: 100% !important;
  min-height: 82px !important;
  border-radius: 20px !important;
  border: 1.5px solid rgba(255, 118, 190, 0.46) !important;
  background: linear-gradient(145deg, rgba(42, 8, 36, 0.88), rgba(18, 4, 22, 0.94)) !important;
  color: #ffffff !important;
  font-size: 1.55rem !important;
  font-weight: 800 !important;
  letter-spacing: 0.08em !important;
  box-shadow:
    0 10px 34px rgba(0, 0, 0, 0.55),
    0 0 24px rgba(255, 77, 166, 0.16),
    inset 0 1px 0 rgba(255, 210, 236, 0.18) !important;
  transition: all 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
}

div[data-testid="stButton"] > button p {
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: 1.55rem !important;
  font-weight: 800 !important;
  margin: 0 !important;
}

div[data-testid="stButton"] > button:hover {
  border-color: #ff5cae !important;
  background: linear-gradient(145deg, rgba(255, 58, 152, 0.34), rgba(132, 22, 110, 0.52)) !important;
  box-shadow:
    0 14px 40px rgba(255, 64, 154, 0.38),
    0 0 36px rgba(255, 77, 166, 0.42),
    inset 0 1px 0 rgba(255, 230, 245, 0.35) !important;
  transform: translateY(-3px) scale(1.02) !important;
}

div[data-testid="stButton"] > button:active {
  transform: translateY(0) scale(0.99) !important;
}

/* Name input form styling */
div[data-testid="stForm"] {
  width: 100% !important;
  max-width: 460px !important;
  margin: 0 auto !important;
  border: 1.5px solid rgba(255, 118, 190, 0.34) !important;
  border-radius: 24px !important;
  padding: 1.8rem 1.7rem 1.5rem 1.7rem !important;
  background: linear-gradient(155deg, rgba(28, 6, 32, 0.84), rgba(12, 3, 18, 0.92)) !important;
  box-shadow:
    0 16px 48px rgba(0, 0, 0, 0.65),
    0 0 34px rgba(255, 77, 166, 0.16) !important;
}

div[data-testid="stTextInput"] label {
  color: rgba(255, 220, 240, 0.92) !important;
  font-size: 1rem !important;
  font-weight: 600 !important;
  margin-bottom: 0.4rem !important;
}

div[data-testid="stTextInput"] input {
  background: rgba(12, 3, 18, 0.92) !important;
  color: #ffffff !important;
  border: 1.5px solid rgba(255, 128, 198, 0.44) !important;
  border-radius: 14px !important;
  padding: 0.8rem 1rem !important;
  font-size: 1.15rem !important;
  font-weight: 600 !important;
}

div[data-testid="stTextInput"] input:focus {
  border-color: #ff5cae !important;
  box-shadow: 0 0 0 3px rgba(255, 77, 166, 0.24) !important;
}

div[data-testid="stFormSubmitButton"] > button {
  width: 100% !important;
  min-height: 54px !important;
  margin-top: 0.6rem !important;
  border-radius: 15px !important;
  border: 1.5px solid rgba(255, 118, 190, 0.65) !important;
  background: linear-gradient(135deg, rgba(255, 58, 152, 0.44), rgba(155, 77, 255, 0.44)) !important;
  color: #ffffff !important;
  font-size: 1.12rem !important;
  font-weight: 800 !important;
  letter-spacing: 0.06em !important;
  box-shadow: 0 8px 28px rgba(255, 64, 154, 0.28) !important;
  transition: all 0.22s ease !important;
}

div[data-testid="stFormSubmitButton"] > button p {
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: 1.12rem !important;
  font-weight: 800 !important;
  margin: 0 !important;
}

div[data-testid="stFormSubmitButton"] > button:hover {
  border-color: #ff77c4 !important;
  background: linear-gradient(135deg, rgba(255, 58, 152, 0.65), rgba(168, 85, 247, 0.62)) !important;
  box-shadow: 0 12px 34px rgba(255, 64, 154, 0.44) !important;
  transform: translateY(-2px) !important;
}

.name-error {
  margin-top: 0.7rem;
  text-align: center;
  font-size: 0.9rem;
  color: #ff99cc;
}

.prompt-caption {
  margin-top: 1.9rem;
  text-align: center;
  font-size: 0.9rem;
  letter-spacing: 0.12em;
  color: rgba(255, 198, 228, 0.58);
}

/* Clean, glow-free gated notice card (Before Opening & CNY Closed) */
.gate-card {
  width: min(620px, 92vw);
  margin: 0 auto 1.4rem auto;
  padding: clamp(28px, 4.5vw, 44px) clamp(26px, 5vw, 46px);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(12, 8, 16, 0.94);
  box-shadow: none;
  color: #ffffff;
  text-align: left;
}

.gate-card.cny-closed {
  background: rgba(24, 8, 10, 0.95);
  border: 1px solid rgba(245, 195, 105, 0.24);
}

.gate-salutation {
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", serif !important;
  font-size: clamp(1.45rem, 3.2vw, 1.95rem);
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 16px;
  word-break: break-word;
}

.gate-primary {
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", sans-serif !important;
  font-size: clamp(1.12rem, 2.3vw, 1.35rem);
  font-weight: 600;
  line-height: 1.75;
  color: rgba(255, 255, 255, 0.95);
  margin-bottom: 14px;
}

.gate-secondary {
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", sans-serif !important;
  font-size: clamp(1.02rem, 2.1vw, 1.2rem);
  line-height: 1.8;
  color: rgba(255, 232, 196, 0.92);
  margin-bottom: 18px;
}

.gate-meta {
  font-size: 0.9rem;
  letter-spacing: 0.06em;
  color: rgba(255, 255, 255, 0.56);
  margin-bottom: 20px;
}

.gate-card.cny-closed .gate-meta {
  color: rgba(245, 200, 120, 0.78);
}

.gate-footer {
  padding-top: 14px;
  border-top: 1px solid rgba(255, 255, 255, 0.12);
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", serif !important;
  font-size: clamp(1.12rem, 2.3vw, 1.35rem);
  font-weight: 700;
  color: rgba(255, 255, 255, 0.92);
}

.gate-card.cny-closed .gate-footer {
  border-top-color: rgba(245, 195, 105, 0.18);
  color: #f8d486;
}
</style>"""

COMPACT_ACTION_BUTTON_CSS = """<style>
div[data-testid="stButton"] {
  display: flex !important;
  justify-content: center !important;
}
div[data-testid="stButton"] > button {
  width: auto !important;
  min-height: 40px !important;
  padding: 6px 22px !important;
  border-radius: 999px !important;
  font-size: 0.92rem !important;
  font-weight: 600 !important;
  margin-top: 0.45rem !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
  background: rgba(18, 12, 22, 0.8) !important;
  box-shadow: none !important;
}
div[data-testid="stButton"] > button p {
  font-size: 0.92rem !important;
  font-weight: 600 !important;
}
div[data-testid="stButton"] > button:hover {
  border-color: rgba(255, 255, 255, 0.45) !important;
  background: rgba(255, 255, 255, 0.14) !important;
  box-shadow: none !important;
  transform: none !important;
}
</style>"""

SHOW_CSS = """<style>
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer,
#MainMenu {
  display: none !important;
}

html, body, .stApp,
[data-testid="stAppViewContainer"],
section.main,
.block-container {
  background: #000000 !important;
  margin: 0 !important;
  padding: 0 !important;
  max-width: 100vw !important;
  overflow: hidden !important;
}

iframe[data-testid="stIFrame"],
iframe[title="streamlit_app"],
[data-testid="stCustomComponentV1"] iframe,
[data-testid="stElementContainer"] iframe {
  position: fixed !important;
  top: 0 !important;
  left: 0 !important;
  width: 100vw !important;
  height: 100vh !important;
  height: 100dvh !important;
  border: none !important;
  margin: 0 !important;
  padding: 0 !important;
  z-index: 1 !important;
}

div[data-testid="stButton"] {
  position: fixed !important;
  top: 16px !important;
  left: 16px !important;
  z-index: 100 !important;
  width: auto !important;
}

div[data-testid="stButton"] > button {
  border-radius: 999px !important;
  border: 1px solid rgba(255, 133, 192, 0.34) !important;
  background: rgba(16, 4, 18, 0.58) !important;
  color: rgba(255, 240, 248, 0.94) !important;
  backdrop-filter: blur(10px) !important;
  -webkit-backdrop-filter: blur(10px) !important;
  padding: 6px 14px !important;
  min-height: 36px !important;
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  transition: all 0.2s ease !important;
}

div[data-testid="stButton"] > button p {
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  margin: 0 !important;
}

div[data-testid="stButton"] > button:hover {
  border-color: rgba(255, 105, 180, 0.85) !important;
  background: rgba(255, 64, 154, 0.28) !important;
  box-shadow: 0 0 18px rgba(255, 77, 166, 0.4) !important;
  color: #ffffff !important;
}
</style>"""

st.set_page_config(
    page_title="2027 Cross-Year Wishes | 2027 跨年祝福",
    page_icon="🎆",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "language" not in st.session_state:
    st.session_state.language = None
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "started" not in st.session_state:
    st.session_state.started = False
if "name_missing" not in st.session_state:
    st.session_state.name_missing = False


def select_language(lang: LanguageCode) -> None:
    """Choose display language and advance to the name prompt."""
    st.session_state.language = lang
    st.session_state.started = False
    st.session_state.name_missing = False


def reset_to_startup() -> None:
    """Return to the startup language selection screen."""
    st.session_state.language = None
    st.session_state.started = False
    st.session_state.name_missing = False


def back_to_name_prompt() -> None:
    """Return to the name prompt screen while keeping the chosen language."""
    st.session_state.started = False
    st.session_state.name_missing = False


def render_startup_page() -> None:
    """Render the dark cosmic startup screen with English and 中文 options."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(LANDING_CSS, unsafe_allow_html=True)

    st.markdown(
        """<div class="hero-wrap">
  <div class="year-pill">✦ 2026 → 2027 ✦</div>
  <div><span class="heart-emblem">♥</span></div>
  <div class="hero-title">2027</div>
  <p class="hero-subtitle">NEW YEAR WISHES &nbsp;·&nbsp; 跨年祝福</p>
</div>""",
        unsafe_allow_html=True,
    )

    col_en, col_zh = st.columns(2, gap="large")
    with col_en:
        st.button(
            "English",
            key="choose_en",
            use_container_width=True,
            on_click=select_language,
            args=("en",),
        )
    with col_zh:
        st.button(
            "中文",
            key="choose_zh",
            use_container_width=True,
            on_click=select_language,
            args=("zh",),
        )

    st.markdown(
        '<p class="prompt-caption">Choose a language to begin &nbsp;·&nbsp; 请选择语言开启跨年祝福</p>',
        unsafe_allow_html=True,
    )


def render_name_prompt_page(lang: LanguageCode) -> None:
    """Ask the user for their name before checking portal schedule / starting."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(LANDING_CSS, unsafe_allow_html=True)

    if lang == "zh":
        heading = "2027"
        subtitle = "在开启跨年祝福之前"
        input_label = "请问怎么称呼你？"
        placeholder = "请输入你的名字……"
        submit_text = "开启跨年祝福 ✦"
        back_text = "← 切换语言"
        missing_msg = "请先输入你的名字，解锁专属跨年寄语。"
    else:
        heading = "2027"
        subtitle = "BEFORE WE BEGIN"
        input_label = "What is your name?"
        placeholder = "Enter your name..."
        submit_text = "Start Cross-Year Wishes ✦"
        back_text = "← Change Language"
        missing_msg = "Please enter your name to personalize your New Year note."

    st.markdown(
        f"""<div class="hero-wrap">
  <div class="year-pill">✦ 2026 → 2027 ✦</div>
  <div><span class="heart-emblem">♥</span></div>
  <div class="hero-title">{heading}</div>
  <p class="hero-subtitle">{subtitle}</p>
</div>""",
        unsafe_allow_html=True,
    )

    with st.form("name_form", clear_on_submit=False):
        entered_name = st.text_input(
            input_label,
            value=st.session_state.user_name,
            placeholder=placeholder,
            max_chars=40,
        )
        submitted = st.form_submit_button(submit_text, use_container_width=True)

    if submitted:
        cleaned = entered_name.strip()
        if cleaned:
            st.session_state.user_name = cleaned
            st.session_state.started = True
            st.session_state.name_missing = False
            st.rerun()
        else:
            st.session_state.name_missing = True

    if st.session_state.name_missing:
        st.markdown(f'<p class="name-error">{missing_msg}</p>', unsafe_allow_html=True)

    st.markdown(COMPACT_ACTION_BUTTON_CSS, unsafe_allow_html=True)
    _, mid_col, _ = st.columns([1, 1, 1])
    with mid_col:
        st.button(back_text, key="back_from_name", on_click=reset_to_startup)


def render_portal_gate_page(
    status: str,
    lang: LanguageCode,
    user_name: str,
) -> None:
    """Render the before-opening or CNY-temporarily-unavailable notice screen."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(LANDING_CSS, unsafe_allow_html=True)
    st.markdown(COMPACT_ACTION_BUTTON_CSS, unsafe_allow_html=True)

    gate_status = "cny_unavailable" if status == "cny_unavailable" else "before_open"
    content = get_gate_content(gate_status, lang, user_name)

    card_cls = "gate-card cny-closed" if content["theme"] == "cny_closed" else "gate-card"
    salutation_html = html.escape(content["salutation"])
    primary_html = html.escape(content["primary"])
    secondary_html = (
        f'<p class="gate-secondary">{html.escape(content["secondary"])}</p>'
        if content["secondary"]
        else ""
    )
    meta_html = (
        f'<div class="gate-meta">{html.escape(content["meta"])}</div>'
        if content["meta"]
        else ""
    )
    signature_html = html.escape(content["signature"])

    card_parts = [
        f'<div class="{card_cls}">',
        f'  <div class="gate-salutation">{salutation_html}</div>',
        f'  <p class="gate-primary">{primary_html}</p>',
    ]
    if secondary_html:
        card_parts.append(f"  {secondary_html}")
    if meta_html:
        card_parts.append(f"  {meta_html}")
    card_parts.append(f'  <div class="gate-footer">{signature_html}</div>')
    card_parts.append("</div>")

    st.markdown("\n".join(card_parts), unsafe_allow_html=True)

    if content["refresh_label"]:
        col_left, col_right = st.columns(2, gap="medium")
        with col_left:
            st.button(content["back_label"], key="gate_back", on_click=back_to_name_prompt)
        with col_right:
            if st.button(content["refresh_label"], key="gate_refresh"):
                st.rerun()
    else:
        _, mid_col, _ = st.columns([1, 2, 1])
        with mid_col:
            st.button(content["back_label"], key="gate_back_closed", on_click=back_to_name_prompt)


def render_wishes_show(
    lang: LanguageCode,
    user_name: str,
    mode: ShowMode = "newyear",
) -> None:
    """Render the full-viewport New Year or CNY canvas show with a floating back button."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(SHOW_CSS, unsafe_allow_html=True)

    back_label = "← 语言 / Language" if lang == "zh" else "← Language / 语言"
    st.button(back_label, key="back_to_start", on_click=reset_to_startup)

    html_content = build_cross_year_html(lang, user_name, mode=mode)
    components.html(html_content, height=900, scrolling=False)


if st.session_state.language is None:
    render_startup_page()
elif not st.session_state.started:
    render_name_prompt_page(st.session_state.language)
else:
    portal_status = get_portal_status(st.session_state.user_name)
    if portal_status == "newyear_open":
        render_wishes_show(st.session_state.language, st.session_state.user_name, mode="newyear")
    elif portal_status == "cny_open":
        render_wishes_show(st.session_state.language, st.session_state.user_name, mode="cny")
    else:
        render_portal_gate_page(
            portal_status,
            st.session_state.language,
            st.session_state.user_name,
        )
