"""2026 -> 2027 Cross-Year & CNY Wishes Streamlit Application."""

from __future__ import annotations

import html
import uuid

import streamlit as st
import streamlit.components.v1 as components

from animation import (
    LanguageCode,
    ShowMode,
    build_cross_year_html,
    load_boston_angel_font_face_css,
)
from config_store import (
    _read_secret,
    load_live_config,
    reset_live_config,
    save_live_config,
)
from device import (
    DeviceVersion,
    detect_client_device_info,
    format_device_type_for_log,
)
from photo_booth import BackgroundMode, build_photo_booth_html, encode_image_data_uri
from portal import (
    current_portal_time,
    get_gate_content,
    get_portal_status,
    get_schedule_settings,
    is_admin_edit_user,
)
from sheets_logger import log_visitor

GOOGLE_FONTS_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com" />'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />'
    '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@500;600;700;900'
    '&family=Noto+Serif+SC:wght@500;700&family=Outfit:wght@400;600;800;900'
    '&family=Playfair+Display:wght@500;600;700&family=Poppins:wght@400;500;600&display=swap" rel="stylesheet" />'
)

BRIDGE_JS = """
export default function(component) {
  const { setTriggerValue } = component;
  const onMessage = (ev) => {
    if (ev && ev.data && ev.data.type === "OPEN_PHOTO_BOOTH_2027") {
      setTriggerValue("open_photo_booth", Date.now());
    }
  };
  window.addEventListener("message", onMessage);
  return () => {
    window.removeEventListener("message", onMessage);
  };
}
"""


DEVICE_PROBE_JS = """
export default function(component) {
  const { data, setStateValue } = component;
  if (data && data.done) return;
  const sid = (data && data.sid) || "default";
  if (window.__portalDeviceProbeSid === sid) return;
  window.__portalDeviceProbeSid = sid;

  const collect = async () => {
    const info = {
      ua: navigator.userAgent || "",
      navPlatform: navigator.platform || "",
      maxTouchPoints: navigator.maxTouchPoints || 0,
      screenWidth: window.screen ? window.screen.width : 0,
      screenHeight: window.screen ? window.screen.height : 0,
      dpr: window.devicePixelRatio || 1,
      platform: "",
      platformVersion: "",
      model: "",
      architecture: "",
      mobile: null,
      gpuRenderer: "",
    };

    try {
      if (navigator.userAgentData) {
        info.mobile = Boolean(navigator.userAgentData.mobile);
        info.platform = navigator.userAgentData.platform || "";
        if (typeof navigator.userAgentData.getHighEntropyValues === "function") {
          const hi = await navigator.userAgentData.getHighEntropyValues([
            "platform",
            "platformVersion",
            "model",
            "architecture",
          ]);
          if (hi) {
            if (hi.platform) info.platform = hi.platform;
            if (hi.platformVersion) info.platformVersion = hi.platformVersion;
            if (hi.model) info.model = hi.model;
            if (hi.architecture) info.architecture = hi.architecture;
            if (typeof hi.mobile === "boolean") info.mobile = hi.mobile;
          }
        }
      }
    } catch (_) {}

    try {
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl") || canvas.getContext("experimental-webgl");
      if (gl) {
        const ext = gl.getExtension("WEBGL_debug_renderer_info");
        if (ext) {
          info.gpuRenderer = String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) || "");
        } else {
          info.gpuRenderer = String(gl.getParameter(gl.RENDERER) || "");
        }
      }
    } catch (_) {}

    setStateValue("telemetry", info);
  };

  collect();
}
"""


GATE_COUNTDOWN_JS = """
export default function(component) {
  const { data, setTriggerValue } = component;
  const targetIso = data && data.targetIso;
  if (!targetIso) return;
  const targetMs = Date.parse(targetIso);
  if (Number.isNaN(targetMs)) return;

  const lang = (data && data.lang) || "en";
  const prefix = (data && data.prefix) || (lang === "zh" ? "距离开启还有 " : "Opens in ");
  let triggered = false;

  const formatRemaining = (sec) => {
    const days = Math.floor(sec / 86400);
    let rem = sec % 86400;
    const hours = Math.floor(rem / 3600);
    rem = rem % 3600;
    const mins = Math.floor(rem / 60);
    const secs = rem % 60;
    if (lang === "zh") {
      const p = [];
      if (days) p.push(`${days}天`);
      if (hours || days) p.push(`${hours}小时`);
      if (mins || hours || days) p.push(`${mins}分钟`);
      if (days === 0 && hours === 0) p.push(`${secs}秒`);
      return prefix + p.join(" ");
    }
    const p = [];
    if (days) p.push(`${days}d`);
    if (hours || days) p.push(`${hours}h`);
    if (mins || hours || days) p.push(`${mins}m`);
    if (days === 0 && hours === 0) p.push(`${secs}s`);
    return prefix + p.join(" ");
  };

  const tick = () => {
    const remainingSec = Math.floor((targetMs - Date.now()) / 1000);
    const el = document.querySelector(".gate-meta");
    if (remainingSec <= 0) {
      if (el) {
        el.textContent = lang === "zh" ? "传送门正在开启……" : "Opening portal now...";
      }
      if (!triggered) {
        triggered = true;
        setTriggerValue("reached", Date.now());
      }
      return;
    }
    if (el) {
      el.textContent = formatRemaining(remainingSec);
    }
  };

  tick();
  const id = setInterval(tick, 1000);
  return () => clearInterval(id);
}
"""


@st.cache_resource
def get_portal_bridge():
    """Register the bidirectional postMessage listener once per server process."""
    return st.components.v2.component(
        "portal_photo_booth_bridge",
        js=BRIDGE_JS,
    )


@st.cache_resource
def get_device_probe():
    """Register the silent browser telemetry probe once per server process."""
    return st.components.v2.component(
        "portal_device_telemetry_probe",
        js=DEVICE_PROBE_JS,
    )


@st.cache_resource
def get_gate_countdown_ticker():
    """Register the live second-by-second countdown ticker for locked gate screens."""
    return st.components.v2.component(
        "portal_gate_countdown_ticker",
        js=GATE_COUNTDOWN_JS,
    )


def _build_landing_css(device_version: DeviceVersion) -> str:
    """Return dark cosmic landing/form/gate CSS tailored for Phone or Laptop."""
    is_phone = device_version == "phone"
    container_max_w = "430px" if is_phone else "720px"
    container_pad = "1.25rem 1rem 1.8rem 1rem" if is_phone else "2rem 1.5rem"
    hero_mb = "1.35rem" if is_phone else "2.1rem"
    pill_fs = "0.78rem" if is_phone else "0.9rem"
    pill_pad = "5px 16px" if is_phone else "7px 22px"
    pill_mb = "0.9rem" if is_phone else "1.3rem"
    heart_fs = "2.4rem" if is_phone else "3.1rem"
    title_fs = "clamp(2.5rem, 12vw, 3.25rem)" if is_phone else "clamp(2.8rem, 7vw, 4.6rem)"
    sub_fs = "0.88rem" if is_phone else "clamp(0.98rem, 2.4vw, 1.18rem)"
    sub_ls = "0.1em" if is_phone else "0.14em"
    lang_min_h = "68px" if is_phone else "82px"
    lang_fs = "1.38rem" if is_phone else "1.55rem"
    form_pad = "1.35rem 1.15rem 1.2rem 1.15rem" if is_phone else "1.8rem 1.7rem 1.5rem 1.7rem"
    input_fs = "16px" if is_phone else "1.15rem"
    gate_w = "100%" if is_phone else "min(620px, 92vw)"
    gate_pad = "24px 20px" if is_phone else "clamp(28px, 4.5vw, 44px) clamp(26px, 5vw, 46px)"
    custom_font_face = load_boston_angel_font_face_css()
    font_face_prefix = f"{custom_font_face}\n" if custom_font_face else ""

    return f"""<style>
{font_face_prefix}header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer,
#MainMenu {{
  display: none !important;
}}

.stApp,
.stApp *:not([data-testid="stIconMaterial"]):not([class*="material-symbols"]):not([translate="no"]) {{
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
}}

.stApp {{
  background:
    radial-gradient(circle at 50% 42%, rgba(255, 58, 152, 0.22) 0%, rgba(138, 43, 226, 0.12) 32%, rgba(0, 0, 0, 1) 70%),
    #000000 !important;
  color: #ffffff !important;
  min-height: 100vh !important;
  min-height: 100dvh !important;
  overflow-x: hidden !important;
  overflow-y: auto !important;
}}

[data-testid="stAppViewContainer"] > .main,
section.main {{
  background: transparent !important;
}}

[class*="st-key-device_probe"],
[class*="st-key-gate_ticker"] {{
  position: fixed !important;
  width: 0 !important;
  height: 0 !important;
  overflow: hidden !important;
  margin: 0 !important;
  padding: 0 !important;
  pointer-events: none !important;
}}

.block-container {{
  max-width: {container_max_w} !important;
  min-height: 100vh !important;
  min-height: 100dvh !important;
  padding: {container_pad} !important;
  display: flex !important;
  flex-direction: column !important;
  justify-content: center !important;
  align-items: center !important;
}}

.hero-wrap {{
  width: 100%;
  text-align: center;
  margin-bottom: {hero_mb};
  position: relative;
  z-index: 2;
}}

.year-pill {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: {pill_pad};
  border-radius: 999px;
  border: 1px solid rgba(255, 110, 185, 0.45);
  background: rgba(255, 64, 154, 0.12);
  color: #ffb8df;
  font-size: {pill_fs};
  font-weight: 700;
  letter-spacing: 0.2em;
  margin-bottom: {pill_mb};
  box-shadow: 0 0 28px rgba(255, 77, 166, 0.25);
}}

.heart-emblem {{
  font-size: {heart_fs};
  line-height: 1;
  margin-bottom: 0.55rem;
  display: inline-block;
  color: #ff4da6;
  text-shadow:
    0 0 18px rgba(255, 77, 166, 0.95),
    0 0 42px rgba(255, 77, 166, 0.55);
  animation: heartBeat 1.8s ease-in-out infinite;
}}

@keyframes heartBeat {{
  0%, 100% {{ transform: scale(1); }}
  14% {{ transform: scale(1.16); }}
  28% {{ transform: scale(1.02); }}
  42% {{ transform: scale(1.11); }}
  62% {{ transform: scale(1); }}
}}

.hero-title {{
  font-size: {title_fs};
  font-weight: 900;
  line-height: 1.1;
  letter-spacing: 0.06em;
  text-indent: 0.06em;
  text-align: center;
  margin: 0 auto 0.65rem auto;
  background: linear-gradient(180deg, #ffffff 15%, #ffd6ec 65%, #ff6eb8 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 0 26px rgba(255, 77, 166, 0.42));
}}

.hero-subtitle {{
  font-size: {sub_fs};
  font-weight: 500;
  color: rgba(255, 224, 240, 0.84);
  letter-spacing: {sub_ls};
  text-align: center;
  margin: 0;
}}

/* Prominent Language Choice Buttons */
.st-key-lang_buttons {{
  width: 100% !important;
  max-width: 540px !important;
  margin: 0 auto !important;
}}

.st-key-lang_buttons div[data-testid="stHorizontalBlock"] {{
  width: 100% !important;
  gap: 1.25rem !important;
}}

.st-key-lang_buttons div[data-testid="stButton"] > button {{
  width: 100% !important;
  min-height: {lang_min_h} !important;
  border-radius: 20px !important;
  border: 1.5px solid rgba(255, 118, 190, 0.46) !important;
  background: linear-gradient(145deg, rgba(42, 8, 36, 0.88), rgba(18, 4, 22, 0.94)) !important;
  color: #ffffff !important;
  font-size: {lang_fs} !important;
  font-weight: 800 !important;
  letter-spacing: 0.08em !important;
  box-shadow:
    0 10px 34px rgba(0, 0, 0, 0.55),
    0 0 24px rgba(255, 77, 166, 0.16),
    inset 0 1px 0 rgba(255, 210, 236, 0.18) !important;
  transition: all 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
}}

.st-key-lang_buttons div[data-testid="stButton"] > button p {{
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: {lang_fs} !important;
  font-weight: 800 !important;
  margin: 0 !important;
}}

.st-key-lang_buttons div[data-testid="stButton"] > button:hover {{
  border-color: #ff5cae !important;
  background: linear-gradient(145deg, rgba(255, 58, 152, 0.34), rgba(132, 22, 110, 0.52)) !important;
  box-shadow:
    0 14px 40px rgba(255, 64, 154, 0.38),
    0 0 36px rgba(255, 77, 166, 0.42),
    inset 0 1px 0 rgba(255, 230, 245, 0.35) !important;
  transform: translateY(-3px) scale(1.02) !important;
}}

.st-key-lang_buttons div[data-testid="stButton"] > button:active {{
  transform: translateY(0) scale(0.99) !important;
}}

/* Sleek Phone / Laptop Version Switcher Pills */
.version-switcher-caption {{
  margin-top: 1.35rem;
  margin-bottom: 0.45rem;
  text-align: center;
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: rgba(255, 206, 232, 0.6);
}}

[class*="st-key-version_switcher_"] {{
  width: 100% !important;
  display: flex !important;
  justify-content: center !important;
}}

[class*="st-key-version_switcher_"] div[data-testid="stButton"] > button {{
  width: auto !important;
  min-height: 36px !important;
  padding: {"5px 14px" if is_phone else "6px 18px"} !important;
  border-radius: 999px !important;
  font-size: {"0.82rem" if is_phone else "0.86rem"} !important;
  font-weight: 600 !important;
  letter-spacing: 0.03em !important;
  white-space: nowrap !important;
  transition: all 0.2s ease !important;
}}

[class*="st-key-version_switcher_"] div[data-testid="stButton"] > button p {{
  font-size: {"0.82rem" if is_phone else "0.86rem"} !important;
  font-weight: 600 !important;
  margin: 0 !important;
}}

[class*="st-key-version_switcher_"] div[data-testid="stButton"] > button[kind="secondary"] {{
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  background: rgba(18, 8, 22, 0.72) !important;
  color: rgba(255, 224, 240, 0.74) !important;
  box-shadow: none !important;
}}

[class*="st-key-version_switcher_"] div[data-testid="stButton"] > button[kind="secondary"]:hover {{
  border-color: rgba(255, 133, 192, 0.55) !important;
  color: #ffffff !important;
  background: rgba(255, 64, 154, 0.18) !important;
}}

[class*="st-key-version_switcher_"] div[data-testid="stButton"] > button[kind="primary"] {{
  border: 1.5px solid #ff7bc2 !important;
  background: linear-gradient(135deg, rgba(255, 58, 152, 0.42), rgba(147, 51, 234, 0.42)) !important;
  color: #ffffff !important;
  box-shadow: 0 0 18px rgba(255, 77, 166, 0.34) !important;
}}

/* Compact back / refresh actions */
[class*="st-key-compact_action_"] {{
  width: 100% !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
}}

[class*="st-key-compact_action_"] div[data-testid="stButton"] {{
  display: flex !important;
  justify-content: center !important;
  width: {"100%" if is_phone else "auto"} !important;
}}

[class*="st-key-compact_action_"] div[data-testid="stButton"] > button {{
  width: {"100%" if is_phone else "auto"} !important;
  min-height: 40px !important;
  padding: 6px 22px !important;
  border-radius: 999px !important;
  font-size: 0.92rem !important;
  font-weight: 600 !important;
  margin-top: 0.45rem !important;
  border: 1px solid rgba(255, 255, 255, 0.2) !important;
  background: rgba(18, 12, 22, 0.8) !important;
  color: #ffffff !important;
  box-shadow: none !important;
}}

[class*="st-key-compact_action_"] div[data-testid="stButton"] > button p {{
  font-size: 0.92rem !important;
  font-weight: 600 !important;
  margin: 0 !important;
}}

[class*="st-key-compact_action_"] div[data-testid="stButton"] > button:hover {{
  border-color: rgba(255, 255, 255, 0.45) !important;
  background: rgba(255, 255, 255, 0.14) !important;
}}

/* Name input form styling */
div[data-testid="stForm"] {{
  width: 100% !important;
  max-width: 460px !important;
  margin: 0 auto !important;
  border: 1.5px solid rgba(255, 118, 190, 0.34) !important;
  border-radius: 22px !important;
  padding: {form_pad} !important;
  background: linear-gradient(155deg, rgba(28, 6, 32, 0.84), rgba(12, 3, 18, 0.92)) !important;
  box-shadow:
    0 16px 48px rgba(0, 0, 0, 0.65),
    0 0 34px rgba(255, 77, 166, 0.16) !important;
}}

div[data-testid="stTextInput"] label {{
  color: rgba(255, 220, 240, 0.92) !important;
  font-size: 1rem !important;
  font-weight: 600 !important;
  margin-bottom: 0.4rem !important;
}}

div[data-testid="stTextInput"] input {{
  background: rgba(12, 3, 18, 0.92) !important;
  color: #ffffff !important;
  border: 1.5px solid rgba(255, 128, 198, 0.44) !important;
  border-radius: 14px !important;
  padding: 0.8rem 1rem !important;
  font-size: {input_fs} !important;
  font-weight: 600 !important;
}}

div[data-testid="stTextInput"] input:focus {{
  border-color: #ff5cae !important;
  box-shadow: 0 0 0 3px rgba(255, 77, 166, 0.24) !important;
}}

div[data-testid="stFormSubmitButton"] > button {{
  width: 100% !important;
  min-height: 52px !important;
  margin-top: 0.6rem !important;
  border-radius: 15px !important;
  border: 1.5px solid rgba(255, 118, 190, 0.65) !important;
  background: linear-gradient(135deg, rgba(255, 58, 152, 0.44), rgba(155, 77, 255, 0.44)) !important;
  color: #ffffff !important;
  font-size: 1.08rem !important;
  font-weight: 800 !important;
  letter-spacing: 0.05em !important;
  box-shadow: 0 8px 28px rgba(255, 64, 154, 0.28) !important;
  transition: all 0.22s ease !important;
}}

div[data-testid="stFormSubmitButton"] > button p {{
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: 1.08rem !important;
  font-weight: 800 !important;
  margin: 0 !important;
}}

div[data-testid="stFormSubmitButton"] > button:hover {{
  border-color: #ff77c4 !important;
  background: linear-gradient(135deg, rgba(255, 58, 152, 0.65), rgba(168, 85, 247, 0.62)) !important;
  box-shadow: 0 12px 34px rgba(255, 64, 154, 0.44) !important;
  transform: translateY(-2px) !important;
}}

.name-error {{
  margin-top: 0.7rem;
  text-align: center;
  font-size: 0.9rem;
  color: #ff99cc;
}}

.prompt-caption {{
  margin-top: 1.15rem;
  text-align: center;
  font-size: {"0.82rem" if is_phone else "0.9rem"};
  letter-spacing: {"0.06em" if is_phone else "0.12em"};
  color: rgba(255, 198, 228, 0.56);
}}

/* Clean, glow-free gated notice card (Before Opening & CNY Closed) */
.gate-card {{
  width: {gate_w};
  margin: 0 auto 1.2rem auto;
  padding: {gate_pad};
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(12, 8, 16, 0.94);
  box-shadow: none;
  color: #ffffff;
  text-align: left;
}}

.gate-card.cny-closed {{
  background: rgba(24, 8, 10, 0.95);
  border: 1px solid rgba(245, 195, 105, 0.24);
}}

.gate-salutation {{
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", serif !important;
  font-size: {"1.35rem" if is_phone else "clamp(1.45rem, 3.2vw, 1.95rem)"};
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 14px;
  word-break: break-word;
}}

.gate-primary {{
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", sans-serif !important;
  font-size: {"1.05rem" if is_phone else "clamp(1.12rem, 2.3vw, 1.35rem)"};
  font-weight: 600;
  line-height: 1.72;
  color: rgba(255, 255, 255, 0.95);
  margin-bottom: 12px;
}}

.gate-secondary {{
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", sans-serif !important;
  font-size: {"0.98rem" if is_phone else "clamp(1.02rem, 2.1vw, 1.2rem)"};
  line-height: 1.78;
  color: rgba(255, 232, 196, 0.92);
  margin-bottom: 16px;
}}

.gate-meta {{
  font-size: 0.88rem;
  letter-spacing: 0.05em;
  color: rgba(255, 255, 255, 0.56);
  margin-bottom: 18px;
}}

.gate-card.cny-closed .gate-meta {{
  color: rgba(245, 200, 120, 0.78);
}}

.gate-footer {{
  padding-top: 14px;
  border-top: 1px solid rgba(255, 255, 255, 0.12);
  font-family: "Outfit", "Noto Serif SC", "Noto Sans SC", serif !important;
  font-size: {"1.12rem" if is_phone else "clamp(1.12rem, 2.3vw, 1.35rem)"};
  font-weight: 700;
  color: rgba(255, 255, 255, 0.92);
}}

.gate-card.cny-closed .gate-footer {{
  border-top-color: rgba(245, 195, 105, 0.18);
  color: #f8d486;
}}

/* English messages: Boston Angel / Playfair Display for larger headings & Poppins for body text */
.stApp [data-testid="stMarkdownContainer"] .gate-card.lang-en .gate-salutation {{
  font-family: "Boston Angel", "Playfair Display", Georgia, serif !important;
  font-size: {"1.55rem" if is_phone else "clamp(1.7rem, 3.6vw, 2.25rem)"};
  font-weight: 600;
  letter-spacing: 0.03em;
}}

.stApp [data-testid="stMarkdownContainer"] .gate-card.lang-en .gate-primary {{
  font-family: "Poppins", "Outfit", sans-serif !important;
  font-weight: 500;
}}

.stApp [data-testid="stMarkdownContainer"] .gate-card.lang-en .gate-secondary,
.stApp [data-testid="stMarkdownContainer"] .gate-card.lang-en .gate-meta {{
  font-family: "Poppins", "Outfit", sans-serif !important;
  font-weight: 400;
}}

.stApp [data-testid="stMarkdownContainer"] .gate-card.lang-en .gate-footer {{
  font-family: "Boston Angel", "Playfair Display", Georgia, serif !important;
  font-size: {"1.34rem" if is_phone else "clamp(1.38rem, 2.7vw, 1.7rem)"};
  font-weight: 600;
  letter-spacing: 0.04em;
}}
</style>"""


def _build_show_css(mode: ShowMode, device_version: DeviceVersion) -> str:
    """Return full-screen show CSS with a clean top-left language switch button."""
    is_phone = device_version == "phone"
    if mode == "cny":
        btn_border = "rgba(255, 209, 102, 0.36)"
        hover_border = "rgba(255, 209, 102, 0.85)"
        hover_bg = "rgba(220, 38, 38, 0.34)"
        hover_shadow = "0 0 18px rgba(255, 190, 80, 0.4)"
    else:
        btn_border = "rgba(255, 133, 192, 0.34)"
        hover_border = "rgba(255, 105, 180, 0.85)"
        hover_bg = "rgba(255, 64, 154, 0.28)"
        hover_shadow = "0 0 18px rgba(255, 77, 166, 0.4)"

    btn_top = "12px" if is_phone else "16px"
    btn_left = "12px" if is_phone else "16px"
    btn_pad = "5px 12px" if is_phone else "6px 14px"
    btn_min_h = "34px" if is_phone else "36px"
    btn_fs = "12px" if is_phone else "13px"

    return f"""<style>
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer,
#MainMenu {{
  display: none !important;
}}

html, body, .stApp,
[data-testid="stAppViewContainer"],
section.main,
.block-container {{
  background: #000000 !important;
  margin: 0 !important;
  padding: 0 !important;
  max-width: 100vw !important;
  overflow: hidden !important;
}}

iframe[data-testid="stIFrame"],
iframe[title="streamlit_app"],
[data-testid="stCustomComponentV1"] iframe,
[data-testid="stElementContainer"] iframe {{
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
}}

div[data-testid="stButton"] {{
  position: fixed !important;
  top: {btn_top} !important;
  left: {btn_left} !important;
  z-index: 100 !important;
  width: auto !important;
}}

div[data-testid="stButton"] > button {{
  border-radius: 999px !important;
  border: 1px solid {btn_border} !important;
  background: rgba(16, 4, 18, 0.58) !important;
  color: rgba(255, 240, 248, 0.94) !important;
  backdrop-filter: blur(10px) !important;
  -webkit-backdrop-filter: blur(10px) !important;
  padding: {btn_pad} !important;
  min-height: {btn_min_h} !important;
  white-space: nowrap !important;
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: {btn_fs} !important;
  font-weight: 600 !important;
  transition: all 0.2s ease !important;
}}

div[data-testid="stButton"] > button p {{
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: {btn_fs} !important;
  font-weight: 600 !important;
  margin: 0 !important;
}}

div[data-testid="stButton"] > button:hover {{
  border-color: {hover_border} !important;
  background: {hover_bg} !important;
  box-shadow: {hover_shadow} !important;
  color: #ffffff !important;
}}
</style>"""


def _build_photo_booth_css(mode: ShowMode, device_version: DeviceVersion) -> str:
    """Return dark festive styling for the Photo Booth page (Phone or Laptop layout)."""
    is_phone = device_version == "phone"
    if mode == "cny":
        bg = "radial-gradient(circle at 50% 15%, rgba(185, 28, 28, 0.22) 0%, rgba(18, 3, 5, 1) 58%, #040001 100%)"
        accent = "#ffd166"
        border = "rgba(255, 209, 102, 0.34)"
        active_bg = "linear-gradient(135deg, rgba(220, 38, 38, 0.45), rgba(217, 119, 6, 0.45))"
    else:
        bg = "radial-gradient(circle at 50% 15%, rgba(255, 58, 152, 0.18) 0%, rgba(10, 3, 14, 1) 58%, #000000 100%)"
        accent = "#ff85c0"
        border = "rgba(255, 133, 192, 0.34)"
        active_bg = "linear-gradient(135deg, rgba(255, 58, 152, 0.42), rgba(147, 51, 234, 0.42))"

    container_max_w = "440px" if is_phone else "1080px"
    container_pad = "0.9rem 0.95rem 2.2rem 0.95rem" if is_phone else "1.4rem 1.8rem 2.2rem 1.8rem"
    title_fs = "1.48rem" if is_phone else "clamp(1.7rem, 3.2vw, 2.3rem)"
    sub_fs = "0.88rem" if is_phone else "0.98rem"

    return f"""<style>
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer,
#MainMenu {{
  display: none !important;
}}

.stApp,
.stApp *:not([data-testid="stIconMaterial"]):not([class*="material-symbols"]):not([translate="no"]) {{
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
}}

.stApp {{
  background: {bg}, #000000 !important;
  color: #ffffff !important;
  min-height: 100vh !important;
}}

[data-testid="stAppViewContainer"] > .main,
section.main {{
  background: transparent !important;
}}

.block-container {{
  max-width: {container_max_w} !important;
  padding: {container_pad} !important;
}}

.booth-header {{
  margin-bottom: {"0.85rem" if is_phone else "1.1rem"};
}}

.booth-title {{
  font-size: {title_fs};
  font-weight: 900;
  color: #ffffff;
  letter-spacing: 0.03em;
  margin: 0 0 0.25rem 0;
}}

.booth-subtitle {{
  font-size: {sub_fs};
  color: rgba(255, 236, 244, 0.72);
  margin: 0;
}}

.booth-section-label {{
  font-size: 0.92rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: {accent};
  margin: 0.4rem 0 0.25rem 0;
}}

div[data-testid="stRadio"] > div {{
  background: rgba(18, 10, 22, 0.78);
  border: 1px solid {border};
  border-radius: 14px;
  padding: 0.65rem 1rem;
}}

.st-key-booth_topbar [class*="st-key-version_switcher_"] {{
  width: auto !important;
}}

div[data-testid="stButton"] > button {{
  border-radius: 999px !important;
  border: 1px solid {border} !important;
  background: rgba(18, 10, 22, 0.8) !important;
  color: #ffffff !important;
  padding: {"5px 13px" if is_phone else "6px 18px"} !important;
  min-height: {"36px" if is_phone else "38px"} !important;
  font-size: {"0.84rem" if is_phone else "0.9rem"} !important;
  font-weight: 600 !important;
  white-space: nowrap !important;
  box-shadow: none !important;
}}

div[data-testid="stButton"] > button p {{
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif !important;
  font-size: {"0.84rem" if is_phone else "0.9rem"} !important;
  font-weight: 600 !important;
  margin: 0 !important;
}}

div[data-testid="stButton"] > button[kind="primary"] {{
  border-color: {accent} !important;
  background: {active_bg} !important;
}}

div[data-testid="stButton"] > button:hover {{
  border-color: {accent} !important;
  background: rgba(255, 255, 255, 0.12) !important;
}}

[data-testid="stCameraInput"] > div,
[data-testid="stFileUploader"] section {{
  border-radius: 16px !important;
  border: 1px solid {border} !important;
  background: rgba(14, 8, 18, 0.82) !important;
}}
</style>"""


def _build_admin_css(device_version: DeviceVersion) -> str:
    """Return clean dark admin editor styling tailored for Phone (Handphone) or Laptop."""
    is_phone = device_version == "phone"
    max_w = "430px" if is_phone else "980px"
    pad = "0.85rem 0.85rem 2.4rem 0.85rem" if is_phone else "1.5rem 2rem 3rem 2rem"
    input_fs = "16px" if is_phone else "0.95rem"
    return f"""<style>
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer,
#MainMenu {{
  display: none !important;
}}

.stApp,
.stApp *:not([data-testid="stIconMaterial"]):not([class*="material-symbols"]):not([translate="no"]) {{
  font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif !important;
}}

.stApp {{
  background:
    radial-gradient(circle at 50% 8%, rgba(255, 58, 152, 0.16) 0%, rgba(12, 4, 18, 1) 48%, #040207 100%),
    #040207 !important;
  color: #ffffff !important;
  min-height: 100vh !important;
  overflow-x: hidden !important;
}}

[data-testid="stAppViewContainer"] > .main,
section.main {{
  background: transparent !important;
}}

.block-container {{
  max-width: {max_w} !important;
  padding: {pad} !important;
}}

.admin-hero {{
  margin: {"0.55rem 0 0.75rem 0" if is_phone else "0.75rem 0 1rem 0"};
  padding: {"0.9rem 1rem" if is_phone else "1.1rem 1.3rem"};
  border-radius: 16px;
  border: 1px solid rgba(255, 133, 192, 0.34);
  background: rgba(20, 8, 28, 0.85);
}}

.admin-title {{
  font-size: {"1.3rem" if is_phone else "1.85rem"};
  font-weight: 900;
  color: #ffffff;
  margin: 0 0 0.25rem 0;
}}

.admin-sub {{
  font-size: {"0.8rem" if is_phone else "0.9rem"};
  color: rgba(255, 224, 240, 0.74);
  margin: 0 0 0.55rem 0;
  line-height: 1.45;
}}

.admin-status-pill {{
  display: inline-block;
  padding: 5px 12px;
  border-radius: 999px;
  font-size: {"0.76rem" if is_phone else "0.82rem"};
  font-weight: 700;
  letter-spacing: 0.02em;
  border: 1px solid rgba(255, 184, 223, 0.45);
  background: rgba(255, 58, 152, 0.2);
  color: #ffd6ec;
}}

.admin-section-title {{
  font-size: {"0.96rem" if is_phone else "1.02rem"};
  font-weight: 800;
  color: #ff99d6;
  margin: {"0.75rem 0 0.3rem 0" if is_phone else "0.85rem 0 0.35rem 0"};
  letter-spacing: 0.02em;
}}

.admin-slot-label {{
  font-size: 0.86rem;
  font-weight: 700;
  color: #ffd6ec;
  margin: 0.75rem 0 0.25rem 0;
  padding-top: 0.55rem;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}}

.admin-hint {{
  font-size: {"0.8rem" if is_phone else "0.84rem"};
  color: rgba(255, 224, 240, 0.68);
  margin: 0 0 0.65rem 0;
  line-height: 1.45;
}}

/* Clean touch-friendly tabs on Phone */
button[data-baseweb="tab"] {{
  padding: {"8px 10px" if is_phone else "10px 16px"} !important;
  font-size: {"0.84rem" if is_phone else "0.94rem"} !important;
  font-weight: 700 !important;
}}

div[data-testid="stToggle"] {{
  padding: {"6px 10px" if is_phone else "4px 6px"};
  border-radius: 12px;
  background: {"rgba(255, 255, 255, 0.04)" if is_phone else "transparent"};
  border: {"1px solid rgba(255, 133, 192, 0.18)" if is_phone else "none"};
  margin-bottom: {"0.35rem" if is_phone else "0.15rem"};
}}

div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stDateInput"] input,
div[data-testid="stTimeInput"] input {{
  background: rgba(10, 4, 16, 0.92) !important;
  color: #ffffff !important;
  border: 1px solid rgba(255, 133, 192, 0.36) !important;
  border-radius: 12px !important;
  font-size: {input_fs} !important;
}}

.st-key-admin_topbar [class*="st-key-version_switcher_"] {{
  width: auto !important;
}}

div[data-testid="stButton"] > button,
div[data-testid="stFormSubmitButton"] > button {{
  border-radius: 999px !important;
  border: 1px solid rgba(255, 133, 192, 0.45) !important;
  background: rgba(24, 10, 32, 0.86) !important;
  color: #ffffff !important;
  font-weight: 700 !important;
  font-size: {"0.84rem" if is_phone else "0.9rem"} !important;
  min-height: {"38px" if is_phone else "40px"} !important;
  padding: {"5px 13px" if is_phone else "6px 18px"} !important;
  white-space: nowrap !important;
}}

div[data-testid="stFormSubmitButton"] > button {{
  min-height: {"48px" if is_phone else "44px"} !important;
  font-size: {"1rem" if is_phone else "0.98rem"} !important;
}}

div[data-testid="stFormSubmitButton"] > button,
div[data-testid="stButton"] > button[kind="primary"] {{
  background: linear-gradient(135deg, rgba(255, 58, 152, 0.68), rgba(147, 51, 234, 0.68)) !important;
  border-color: #ffb8df !important;
}}

div[data-testid="stButton"] > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {{
  border-color: #ff7bc2 !important;
  background: rgba(255, 58, 152, 0.35) !important;
}}

div[data-testid="stForm"] {{
  border: 1px solid rgba(255, 133, 192, 0.24) !important;
  border-radius: 16px !important;
  padding: {"0.85rem 0.75rem" if is_phone else "1.35rem 1.4rem"} !important;
  background: rgba(14, 6, 20, 0.78) !important;
}}
</style>"""


st.set_page_config(
    page_title="2027 Cross-Year Wishes | 2027 跨年祝福",
    page_icon="🎆",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "probe_sid" not in st.session_state:
    st.session_state.probe_sid = uuid.uuid4().hex
if "client_telemetry" not in st.session_state:
    st.session_state.client_telemetry = None
if "device_info" not in st.session_state:
    st.session_state.device_info = detect_client_device_info()
if "manual_version_override" not in st.session_state:
    qp_ver = str(st.query_params.get("v", "")).strip().lower()
    st.session_state.manual_version_override = qp_ver in ("phone", "laptop")
if "device_version" not in st.session_state:
    qp_ver = str(st.query_params.get("v", "")).strip().lower()
    if qp_ver in ("phone", "laptop"):
        st.session_state.device_version = qp_ver
    else:
        st.session_state.device_version = st.session_state.device_info.version
if "language" not in st.session_state:
    st.session_state.language = None
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "started" not in st.session_state:
    st.session_state.started = False
if "name_missing" not in st.session_state:
    st.session_state.name_missing = False
if "photo_booth" not in st.session_state:
    st.session_state.photo_booth = False
if "start_at_finale" not in st.session_state:
    st.session_state.start_at_finale = False
if "admin_edit_mode" not in st.session_state:
    st.session_state.admin_edit_mode = False
if "admin_pin_ok" not in st.session_state:
    st.session_state.admin_pin_ok = False
if "admin_form_rev" not in st.session_state:
    st.session_state.admin_form_rev = 0
if "admin_feedback" not in st.session_state:
    st.session_state.admin_feedback = None


def run_device_probe() -> None:
    """Silently gather High-Entropy Client Hints, screen size, and GPU info once per session."""
    already_done = st.session_state.client_telemetry is not None
    probe = get_device_probe()
    res = probe(
        key="device_probe",
        data={"done": already_done, "sid": st.session_state.probe_sid},
        on_telemetry_change=lambda: None,
    )
    if already_done:
        return
    telemetry = None
    if res is not None:
        telemetry = (
            res.get("telemetry")
            if isinstance(res, dict)
            else getattr(res, "telemetry", None)
        )
    if isinstance(telemetry, dict) and telemetry:
        st.session_state.client_telemetry = telemetry
        updated_info = detect_client_device_info(telemetry=telemetry)
        st.session_state.device_info = updated_info
        if not st.session_state.manual_version_override:
            st.session_state.device_version = updated_info.version


def set_device_version(version: DeviceVersion) -> None:
    """Switch active UI experience between Phone and Laptop versions."""
    st.session_state.device_version = version
    st.session_state.manual_version_override = True


def render_version_switcher(
    key_prefix: str,
    lang: LanguageCode | None = None,
    show_caption: bool = False,
) -> None:
    """Render a compact Phone / Laptop version toggle bar."""
    current: DeviceVersion = st.session_state.device_version
    if show_caption:
        caption = (
            "DISPLAY VERSION · 切换设备版本"
            if lang is None
            else ("切换设备版本" if lang == "zh" else "DISPLAY VERSION")
        )
        st.markdown(f'<div class="version-switcher-caption">{caption}</div>', unsafe_allow_html=True)

    if lang is None:
        laptop_label = "Laptop · 电脑版"
        phone_label = "Phone · 手机版"
    elif lang == "zh":
        laptop_label = "电脑版"
        phone_label = "手机版"
    else:
        laptop_label = "Laptop"
        phone_label = "Phone"

    with st.container(
        key=f"version_switcher_{key_prefix}",
        horizontal=True,
        horizontal_alignment="center",
        wrap=False,
        gap="small",
    ):
        st.button(
            laptop_label,
            key=f"ver_laptop_{key_prefix}",
            type="primary" if current == "laptop" else "secondary",
            on_click=set_device_version,
            args=("laptop",),
        )
        st.button(
            phone_label,
            key=f"ver_phone_{key_prefix}",
            type="primary" if current == "phone" else "secondary",
            on_click=set_device_version,
            args=("phone",),
        )


def select_language(lang: LanguageCode) -> None:
    """Choose display language and advance to the name prompt."""
    st.session_state.language = lang
    st.session_state.started = False
    st.session_state.name_missing = False
    st.session_state.photo_booth = False
    st.session_state.start_at_finale = False


def reset_to_startup() -> None:
    """Return to the startup language selection screen."""
    st.session_state.language = None
    st.session_state.started = False
    st.session_state.name_missing = False
    st.session_state.photo_booth = False
    st.session_state.start_at_finale = False
    st.session_state.admin_edit_mode = False
    st.session_state.admin_pin_ok = False
    st.session_state.admin_feedback = None


def back_to_name_prompt() -> None:
    """Return to the name prompt screen while keeping the chosen language."""
    st.session_state.started = False
    st.session_state.name_missing = False
    st.session_state.photo_booth = False
    st.session_state.start_at_finale = False


def open_photo_booth() -> None:
    """Switch from the active portal show into the Photo Booth."""
    st.session_state.photo_booth = True


def close_photo_booth() -> None:
    """Return from the Photo Booth straight to the portal's final slide (not restarting)."""
    st.session_state.photo_booth = False
    st.session_state.start_at_finale = True


def render_startup_page(device_version: DeviceVersion) -> None:
    """Render the dark cosmic startup screen with English/中文 and Phone/Laptop versions."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(_build_landing_css(device_version), unsafe_allow_html=True)

    st.markdown(
        """<div class="hero-wrap">
  <div class="year-pill">✦ 2026 → 2027 ✦</div>
  <div><span class="heart-emblem">♥</span></div>
  <div class="hero-title">2027</div>
  <p class="hero-subtitle">NEW YEAR WISHES &nbsp;·&nbsp; 跨年祝福</p>
</div>""",
        unsafe_allow_html=True,
    )

    with st.container(key="lang_buttons"):
        if device_version == "phone":
            st.button(
                "English",
                key="choose_en",
                use_container_width=True,
                on_click=select_language,
                args=("en",),
            )
            st.button(
                "中文",
                key="choose_zh",
                use_container_width=True,
                on_click=select_language,
                args=("zh",),
            )
        else:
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

    render_version_switcher("startup", lang=None, show_caption=True)

    st.markdown(
        '<p class="prompt-caption">Choose a language to begin &nbsp;·&nbsp; 请选择语言开启跨年祝福</p>',
        unsafe_allow_html=True,
    )


def render_name_prompt_page(lang: LanguageCode, device_version: DeviceVersion) -> None:
    """Ask the user for their name, log name + device silently to Google Sheets, and launch portal."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(_build_landing_css(device_version), unsafe_allow_html=True)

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
            # Secret adminedit passage: never log to visitor sheet!
            if is_admin_edit_user(cleaned):
                st.session_state.admin_edit_mode = True
                st.session_state.started = False
                st.session_state.name_missing = False
                st.session_state.photo_booth = False
                st.session_state.start_at_finale = False
                st.session_state.admin_feedback = None
                st.rerun()

            spinner_msg = "正在开启传送门……" if lang == "zh" else "Opening portal..."
            with st.spinner(spinner_msg):
                fresh_cfg = load_live_config(force_refresh=True)
                portal_status = get_portal_status(cleaned, config=fresh_cfg)
                info = st.session_state.device_info
                device_type_log = format_device_type_for_log(info, device_version)
                log_visitor(
                    name=cleaned,
                    language=lang,
                    portal_status=portal_status,
                    device_type=device_type_log,
                    brand=info.brand,
                    model=info.model,
                    os_name=info.os_name,
                )

            st.session_state.user_name = cleaned
            st.session_state.started = True
            st.session_state.name_missing = False
            st.session_state.photo_booth = False
            st.session_state.start_at_finale = False
            st.rerun()
        else:
            st.session_state.name_missing = True

    if st.session_state.name_missing:
        st.markdown(f'<p class="name-error">{missing_msg}</p>', unsafe_allow_html=True)

    render_version_switcher("name", lang=lang, show_caption=False)

    with st.container(key="compact_action_name"):
        st.button(
            back_text,
            key="back_from_name",
            use_container_width=(device_version == "phone"),
            on_click=reset_to_startup,
        )


def render_portal_gate_page(
    status: str,
    lang: LanguageCode,
    user_name: str,
    device_version: DeviceVersion,
) -> None:
    """Render the before-opening or CNY-temporarily-unavailable notice screen."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(_build_landing_css(device_version), unsafe_allow_html=True)

    gate_status = "cny_unavailable" if status == "cny_unavailable" else "before_open"
    content = get_gate_content(gate_status, lang, user_name)

    card_cls = "gate-card cny-closed" if content["theme"] == "cny_closed" else "gate-card"
    if lang == "en":
        card_cls += " lang-en"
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

    # Live second-by-second countdown ticker that auto-opens the portal at 0s!
    if content.get("target_iso"):
        ticker = get_gate_countdown_ticker()
        ticker(
            key=f"gate_ticker_{gate_status}_{lang}",
            data={
                "targetIso": content["target_iso"],
                "lang": lang,
                "prefix": content.get("prefix", ""),
            },
            on_reached_change=lambda: load_live_config(force_refresh=True),
        )

    with st.container(key="compact_action_gate"):
        if content["refresh_label"]:
            if device_version == "phone":
                if st.button(
                    content["refresh_label"],
                    key="gate_refresh",
                    use_container_width=True,
                ):
                    load_live_config(force_refresh=True)
                    st.rerun()
                st.button(
                    content["back_label"],
                    key="gate_back",
                    use_container_width=True,
                    on_click=back_to_name_prompt,
                )
            else:
                col_left, col_right = st.columns(2, gap="medium")
                with col_left:
                    st.button(content["back_label"], key="gate_back", on_click=back_to_name_prompt)
                with col_right:
                    if st.button(content["refresh_label"], key="gate_refresh"):
                        load_live_config(force_refresh=True)
                        st.rerun()
        else:
            st.button(
                content["back_label"],
                key="gate_back_closed",
                use_container_width=(device_version == "phone"),
                on_click=back_to_name_prompt,
            )


def render_photo_booth_page(
    lang: LanguageCode,
    user_name: str,
    mode: ShowMode,
    device_version: DeviceVersion,
) -> None:
    """Render the festive Photo Booth for Phone (vertical) or Laptop (side-by-side)."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(_build_photo_booth_css(mode, device_version), unsafe_allow_html=True)

    if lang == "zh":
        title = "2027 新春合照馆" if mode == "cny" else "2027 跨年合照馆"
        subtitle = (
            "与挚爱亲友拍下新春纪念照，烟花背景滤镜将呈现在人物后方"
            if mode == "cny"
            else "与挚爱亲友拍下跨年纪念照，烟花背景滤镜将呈现在人物后方"
        )
        back_portal_label = "← 返回终场" if device_version == "phone" else "← 返回终场画面"
        bg_heading = "1. 选择人物后方背景滤镜"
        bg_options = ["带背景", "无背景"]
        capture_heading = "2. 拍摄或上传合照"
        tab_camera = "现场拍照"
        tab_upload = "上传照片"
        camera_label = "点击下方拍照按钮与亲友合影"
        upload_label = "选择一张与亲友的合照 (JPG / PNG / WebP)"
        preview_heading = "纪念相框实时预览"
    else:
        title = "CNY 2027 Photo Booth" if mode == "cny" else "2027 New Year Photo Booth"
        subtitle = (
            "Snap a festive photo with friends and family — fireworks & portal deco appear right behind you"
            if mode == "cny"
            else "Snap a New Year photo with friends and family — fireworks & portal deco appear right behind you"
        )
        back_portal_label = "← Portal" if device_version == "phone" else "← Back to Portal"
        bg_heading = "1. Choose Background Filter"
        bg_options = ["With Background", "None"]
        capture_heading = "2. Take or Upload Your Photo"
        tab_camera = "Take Photo"
        tab_upload = "Upload Photo"
        camera_label = "Snap a photo with friends and family"
        upload_label = "Choose a photo with friends and family (JPG / PNG / WebP)"
        preview_heading = "Live Framed Photo Preview"

    with st.container(
        key="booth_topbar",
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        gap="small",
    ):
        st.button(back_portal_label, key="booth_back_to_portal", on_click=close_photo_booth)
        render_version_switcher("booth", lang=lang, show_caption=False)

    st.markdown(
        f"""<div class="booth-header">
  <div class="booth-title">{html.escape(title)}</div>
  <p class="booth-subtitle">{html.escape(subtitle)}</p>
</div>""",
        unsafe_allow_html=True,
    )

    def _render_controls() -> tuple[BackgroundMode, str]:
        st.markdown(
            f'<div class="booth-section-label">{html.escape(bg_heading)}</div>',
            unsafe_allow_html=True,
        )
        selected_bg = st.radio(
            bg_heading,
            options=bg_options,
            index=0,
            horizontal=True,
            label_visibility="collapsed",
            key=f"booth_bg_{mode}_{lang}",
        )
        chosen_bg: BackgroundMode = "portal" if selected_bg == bg_options[0] else "none"

        st.markdown(
            f'<div class="booth-section-label" style="margin-top: 1rem;">{html.escape(capture_heading)}</div>',
            unsafe_allow_html=True,
        )
        cam_tab, upload_tab = st.tabs([tab_camera, tab_upload])
        with cam_tab:
            cam_photo = st.camera_input(
                camera_label,
                key=f"booth_camera_{mode}_{lang}",
            )
        with upload_tab:
            uploaded_photo = st.file_uploader(
                upload_label,
                type=["png", "jpg", "jpeg", "webp"],
                key=f"booth_upload_{mode}_{lang}",
            )

        chosen_file = cam_photo if cam_photo is not None else uploaded_photo
        uri = ""
        if chosen_file is not None:
            photo_bytes = chosen_file.getvalue()
            photo_mime = getattr(chosen_file, "type", None) or "image/jpeg"
            uri = encode_image_data_uri(photo_bytes, photo_mime)
        return chosen_bg, uri

    def _render_preview(chosen_bg: BackgroundMode, uri: str) -> None:
        st.markdown(
            f'<div class="booth-section-label" style="text-align: center; margin-top: {"0.8rem" if device_version == "phone" else "0.4rem"};">{html.escape(preview_heading)}</div>',
            unsafe_allow_html=True,
        )
        booth_html = build_photo_booth_html(
            language=lang,
            mode=mode,
            background=chosen_bg,
            user_name=user_name,
            photo_data_uri=uri,
            device_version=device_version,
        )
        components.html(
            booth_html,
            height=540 if device_version == "phone" else 640,
            scrolling=False,
        )

    if device_version == "phone":
        bg_mode, photo_data_uri = _render_controls()
        _render_preview(bg_mode, photo_data_uri)
    else:
        left_col, right_col = st.columns([1.05, 1.0], gap="large")
        with left_col:
            bg_mode, photo_data_uri = _render_controls()
        with right_col:
            _render_preview(bg_mode, photo_data_uri)


def render_wishes_show(
    lang: LanguageCode,
    user_name: str,
    mode: ShowMode = "newyear",
    start_at_finale: bool = False,
    device_version: DeviceVersion = "laptop",
) -> None:
    """Render the full-viewport New Year or CNY show + v2 Take Photo bridge."""
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(_build_show_css(mode, device_version), unsafe_allow_html=True)

    if device_version == "phone":
        back_label = "← 返回" if lang == "zh" else "← Back"
    else:
        back_label = "← 语言 / Language" if lang == "zh" else "← Language / 语言"
    st.button(back_label, key="back_to_start", on_click=reset_to_startup)

    # Mount the v2 bidirectional listener so the eye-catching Take Photo button
    # below 2027 (appearing ~1s after the final slide) opens the Photo Booth seamlessly.
    bridge = get_portal_bridge()
    bridge(
        key=f"portal_bridge_{mode}_{lang}_{device_version}",
        on_open_photo_booth_change=open_photo_booth,
    )

    html_content = build_cross_year_html(
        lang,
        user_name,
        mode=mode,
        start_at_finale=start_at_finale,
        device_version=device_version,
    )
    components.html(html_content, height=900, scrolling=False)


def render_admin_edit_page(device_version: DeviceVersion) -> None:
    """Render the secret `adminedit` panel for live schedule and text editing (Phone & Laptop)."""
    is_phone = device_version == "phone"
    st.markdown(GOOGLE_FONTS_LINK, unsafe_allow_html=True)
    st.markdown(_build_admin_css(device_version), unsafe_allow_html=True)

    # Optional PIN check if `admin_pin` is configured in Streamlit Secrets
    required_pin = str(_read_secret("admin_pin") or "").strip()
    if required_pin and not st.session_state.admin_pin_ok:
        st.button("← Exit" if is_phone else "← Exit Admin Editor", key="adm_pin_exit", on_click=reset_to_startup)
        st.markdown(
            """<div class="admin-hero">
  <div class="admin-title">Admin Editor Passcode</div>
  <p class="admin-sub">Enter your admin PIN configured in Streamlit Secrets to unlock editing.</p>
</div>""",
            unsafe_allow_html=True,
        )
        with st.form("admin_pin_form"):
            pin_val = st.text_input("Admin PIN", type="password", placeholder="Enter PIN...")
            pin_submit = st.form_submit_button("Unlock Editor", use_container_width=True)
        if pin_submit:
            if pin_val.strip() == required_pin:
                st.session_state.admin_pin_ok = True
                st.rerun()
            else:
                st.error("Incorrect PIN.")
        return

    with st.container(
        key="admin_topbar",
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        gap="small",
    ):
        st.button(
            "← Exit" if is_phone else "← Exit Admin Editor",
            key="adm_exit_btn",
            on_click=reset_to_startup,
        )
        if not is_phone:
            render_version_switcher("admin", lang="en", show_caption=False)
        if st.button("Reload" if is_phone else "Reload Live Config", key="adm_reload_btn"):
            load_live_config(force_refresh=True)
            st.session_state.admin_form_rev += 1
            st.session_state.admin_feedback = ("info", "Reloaded latest live config.")
            st.rerun()

    if is_phone:
        render_version_switcher("admin", lang="en", show_caption=False)

    cfg = load_live_config()
    use_auto_sched, ny_locked_val, cny_locked_val, ny_open_dt, ny_close_dt, cny_open_dt = (
        get_schedule_settings(cfg)
    )
    now_dt = current_portal_time()
    visitor_status = get_portal_status("VisitorPreview", now=now_dt, config=cfg)

    status_labels = {
        "before_open": "LOCKED — Before Opening",
        "newyear_open": "OPEN — New Year 2027",
        "cny_unavailable": "LOCKED — CNY Waiting",
        "cny_open": "OPEN — CNY 2027",
    }
    updated_at = str(cfg.get("updated_at") or "Built-in defaults")
    sub_line = (
        f"UTC+8: {now_dt.strftime('%m-%d %H:%M')}<br/>Saved: {html.escape(updated_at)}"
        if is_phone
        else f"Current time (UTC+8): {now_dt.strftime('%Y-%m-%d %H:%M')} &nbsp;·&nbsp; Last saved: {html.escape(updated_at)}"
    )
    st.markdown(
        f"""<div class="admin-hero">
  <div class="admin-title">2027 Portal Admin Editor</div>
  <p class="admin-sub">{sub_line}</p>
  <span class="admin-status-pill">Live Status: {html.escape(status_labels.get(visitor_status, visitor_status))}</span>
</div>""",
        unsafe_allow_html=True,
    )

    if st.session_state.admin_feedback:
        kind, msg = st.session_state.admin_feedback
        if kind == "success":
            st.success(msg)
        elif kind == "error":
            st.error(msg)
        else:
            st.info(msg)

    rev = st.session_state.admin_form_rev
    wishes = cfg["wishes"]
    notes = cfg["notes"]
    gates = cfg["gates"]
    wish_area_h = 160 if is_phone else 210

    tab_labels = (
        ["Schedule", "New Year", "CNY", "Notices"]
        if is_phone
        else ["Schedule & Lock", "New Year Texts", "CNY Texts", "Lock Notices"]
    )

    with st.form(f"admin_editor_form_{rev}", clear_on_submit=False):
        tab_sched, tab_ny, tab_cny, tab_gates = st.tabs(tab_labels)

        with tab_sched:
            st.markdown('<div class="admin-section-title">Portal Access Switches</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="admin-hint">Automatic Schedule ON = follow dates below. OFF = control New Year Lock & CNY Lock manually (ON = Locked, OFF = Open Now).</p>',
                unsafe_allow_html=True,
            )
            use_auto_switch = st.toggle(
                "Automatic Schedule (UTC+8)",
                value=use_auto_sched,
                help="ON = Follow the automatic open/close dates below. OFF = Use the manual New Year Lock and CNY Lock switches.",
                key=f"adm_auto_sched_{rev}",
            )
            if is_phone:
                ny_lock_switch = st.toggle(
                    "New Year Lock",
                    value=ny_locked_val,
                    help="When Automatic Schedule is OFF: ON = Locked, OFF = Open New Year 2027 Portal immediately.",
                    key=f"adm_ny_lock_{rev}",
                )
                cny_lock_switch = st.toggle(
                    "CNY Lock",
                    value=cny_locked_val,
                    help="When Automatic Schedule is OFF: ON = Locked, OFF = Open CNY 2027 Portal immediately.",
                    key=f"adm_cny_lock_{rev}",
                )
            else:
                lock_col1, lock_col2 = st.columns(2)
                with lock_col1:
                    ny_lock_switch = st.toggle(
                        "New Year Lock",
                        value=ny_locked_val,
                        help="When Automatic Schedule is OFF: ON = Locked, OFF = Open New Year 2027 Portal immediately.",
                        key=f"adm_ny_lock_{rev}",
                    )
                with lock_col2:
                    cny_lock_switch = st.toggle(
                        "CNY Lock",
                        value=cny_locked_val,
                        help="When Automatic Schedule is OFF: ON = Locked, OFF = Open CNY 2027 Portal immediately.",
                        key=f"adm_cny_lock_{rev}",
                    )

            st.markdown('<div class="admin-section-title">Automatic Schedule Times (UTC+8)</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="admin-hint">Active whenever Automatic Schedule (UTC+8) is switched ON.</p>',
                unsafe_allow_html=True,
            )

            if is_phone:
                st.markdown('<div class="admin-slot-label">New Year 2027 — Open</div>', unsafe_allow_html=True)
                ny_open_d = st.date_input("Open Date", value=ny_open_dt.date(), key=f"adm_ny_od_{rev}")
                ny_open_t = st.time_input("Open Time (UTC+8)", value=ny_open_dt.time().replace(second=0, microsecond=0), step=60, key=f"adm_ny_ot_{rev}")

                st.markdown('<div class="admin-slot-label">New Year 2027 — Close</div>', unsafe_allow_html=True)
                ny_close_d = st.date_input("Close Date", value=ny_close_dt.date(), key=f"adm_ny_cd_{rev}")
                ny_close_t = st.time_input("Close Time (UTC+8)", value=ny_close_dt.time().replace(second=0, microsecond=0), step=60, key=f"adm_ny_ct_{rev}")

                st.markdown('<div class="admin-slot-label">CNY 2027 — Open</div>', unsafe_allow_html=True)
                cny_open_d = st.date_input("CNY Open Date", value=cny_open_dt.date(), key=f"adm_cny_od_{rev}")
                cny_open_t = st.time_input("CNY Open Time (UTC+8)", value=cny_open_dt.time().replace(second=0, microsecond=0), step=60, key=f"adm_cny_ot_{rev}")
            else:
                c1, c2 = st.columns(2)
                with c1:
                    ny_open_d = st.date_input("New Year Open Date", value=ny_open_dt.date(), key=f"adm_ny_od_{rev}")
                with c2:
                    ny_open_t = st.time_input("New Year Open Time (UTC+8)", value=ny_open_dt.time().replace(second=0, microsecond=0), step=60, key=f"adm_ny_ot_{rev}")

                c3, c4 = st.columns(2)
                with c3:
                    ny_close_d = st.date_input("New Year Close Date", value=ny_close_dt.date(), key=f"adm_ny_cd_{rev}")
                with c4:
                    ny_close_t = st.time_input("New Year Close Time (UTC+8)", value=ny_close_dt.time().replace(second=0, microsecond=0), step=60, key=f"adm_ny_ct_{rev}")

                c5, c6 = st.columns(2)
                with c5:
                    cny_open_d = st.date_input("CNY Portal Open Date", value=cny_open_dt.date(), key=f"adm_cny_od_{rev}")
                with c6:
                    cny_open_t = st.time_input("CNY Portal Open Time (UTC+8)", value=cny_open_dt.time().replace(second=0, microsecond=0), step=60, key=f"adm_cny_ot_{rev}")

        with tab_ny:
            st.markdown('<div class="admin-section-title">New Year 2027 Wishes Slides</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="admin-hint">One slide per line. Use <code>/</code> inside a line to add a line break (e.g. <code>Welcome to / 2027</code>). Countdown (3, 2, 1) and Personal Note are inserted automatically.</p>',
                unsafe_allow_html=True,
            )
            ny_en_wishes_txt = st.text_area(
                "English Wishes (1 slide per line)",
                value="\n".join(wishes["newyear_en"]),
                height=wish_area_h,
                key=f"adm_ny_en_w_{rev}",
            )
            ny_en_finale = st.text_input(
                "English Final Slide Wish (also shown on Photo Frame)",
                value=str(wishes["newyear_en_finale"]),
                key=f"adm_ny_en_f_{rev}",
            )
            ny_zh_wishes_txt = st.text_area(
                "Chinese Wishes · 中文跨年祝福词 (每行一页，用 / 换行)",
                value="\n".join(wishes["newyear_zh"]),
                height=wish_area_h,
                key=f"adm_ny_zh_w_{rev}",
            )
            ny_zh_finale = st.text_input(
                "Chinese Final Slide Wish · 终场祝福",
                value=str(wishes["newyear_zh_finale"]),
                key=f"adm_ny_zh_f_{rev}",
            )

            st.markdown('<div class="admin-section-title">Default Personal Note (All Visitors)</div>', unsafe_allow_html=True)
            ny_en_body = st.text_area("Default Note (English)", value=str(notes["newyear_en_body"]), height=95, key=f"adm_ny_enb_{rev}")
            ny_en_sig = st.text_input("Default Signature (English)", value=str(notes["newyear_en_sig"]), key=f"adm_ny_ens_{rev}")
            ny_zh_body = st.text_area("Default Note (Chinese)", value=str(notes["newyear_zh_body"]), height=95, key=f"adm_ny_zhb_{rev}")
            ny_zh_sig = st.text_input("Default Signature (Chinese)", value=str(notes["newyear_zh_sig"]), key=f"adm_ny_zhs_{rev}")

            st.markdown('<div class="admin-section-title">Close Friends Custom Note</div>', unsafe_allow_html=True)
            friends_names = st.text_input(
                "Friend Names (comma-separated, case-insensitive)",
                value=str(notes["friends_names"]),
                key=f"adm_fr_names_{rev}",
            )
            friends_en_body = st.text_area("Close Friends Note (English)", value=str(notes["friends_en_body"]), height=95, key=f"adm_fr_enb_{rev}")
            friends_en_sig = st.text_input("Close Friends Signature (English)", value=str(notes["friends_en_sig"]), key=f"adm_fr_ens_{rev}")
            friends_zh_body = st.text_area("Close Friends Note (Chinese)", value=str(notes["friends_zh_body"]), height=95, key=f"adm_fr_zhb_{rev}")
            friends_zh_sig = st.text_input("Close Friends Signature (Chinese)", value=str(notes["friends_zh_sig"]), key=f"adm_fr_zhs_{rev}")

            st.markdown('<div class="admin-section-title">Special Note — Jareth</div>', unsafe_allow_html=True)
            jareth_names = st.text_input(
                "Name(s) for Special Note",
                value=str(notes["jareth_names"]),
                key=f"adm_jr_names_{rev}",
            )
            jareth_en_body = st.text_area("Jareth Note (English)", value=str(notes["jareth_en_body"]), height=110, key=f"adm_jr_enb_{rev}")
            jareth_en_sig = st.text_input("Jareth Signature (English)", value=str(notes["jareth_en_sig"]), key=f"adm_jr_ens_{rev}")
            jareth_zh_body = st.text_area("Jareth Note (Chinese)", value=str(notes["jareth_zh_body"]), height=100, key=f"adm_jr_zhb_{rev}")
            jareth_zh_sig = st.text_input("Jareth Signature (Chinese)", value=str(notes["jareth_zh_sig"]), key=f"adm_jr_zhs_{rev}")

        with tab_cny:
            st.markdown('<div class="admin-section-title">CNY 2027 Wishes Slides</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="admin-hint">One slide per line; use <code>/</code> for line breaks inside a slide.</p>',
                unsafe_allow_html=True,
            )
            cny_en_wishes_txt = st.text_area(
                "CNY English Wishes (1 slide per line)",
                value="\n".join(wishes["cny_en"]),
                height=200,
                key=f"adm_cny_en_w_{rev}",
            )
            cny_en_finale = st.text_input(
                "CNY English Final Slide Wish",
                value=str(wishes["cny_en_finale"]),
                key=f"adm_cny_en_f_{rev}",
            )
            cny_zh_wishes_txt = st.text_area(
                "CNY Chinese Wishes · 新春祝福词 (每行一页，用 / 换行)",
                value="\n".join(wishes["cny_zh"]),
                height=200,
                key=f"adm_cny_zh_w_{rev}",
            )
            cny_zh_finale = st.text_input(
                "CNY Chinese Final Slide Wish · 新春终场祝福",
                value=str(wishes["cny_zh_finale"]),
                key=f"adm_cny_zh_f_{rev}",
            )

            st.markdown('<div class="admin-section-title">CNY Personal Note</div>', unsafe_allow_html=True)
            cny_en_body = st.text_area("CNY Note (English)", value=str(notes["cny_en_body"]), height=105, key=f"adm_cny_enb_{rev}")
            cny_en_sig = st.text_input("CNY Signature (English)", value=str(notes["cny_en_sig"]), key=f"adm_cny_ens_{rev}")
            cny_zh_body = st.text_area("CNY Note (Chinese)", value=str(notes["cny_zh_body"]), height=100, key=f"adm_cny_zhb_{rev}")
            cny_zh_sig = st.text_input("CNY Signature (Chinese)", value=str(notes["cny_zh_sig"]), key=f"adm_cny_zhs_{rev}")

        with tab_gates:
            st.markdown('<div class="admin-section-title">Before-Opening Lock Message</div>', unsafe_allow_html=True)
            gate_before_en = st.text_area("Before Opening (English)", value=str(gates["before_open_en"]), height=80, key=f"adm_gb_en_{rev}")
            gate_before_zh = st.text_area("Before Opening (Chinese)", value=str(gates["before_open_zh"]), height=80, key=f"adm_gb_zh_{rev}")

            st.markdown('<div class="admin-section-title">CNY Temporarily Unavailable Message</div>', unsafe_allow_html=True)
            gate_cny_en_p = st.text_area("CNY Waiting Main Notice (English)", value=str(gates["cny_wait_en_primary"]), height=85, key=f"adm_gc_enp_{rev}")
            gate_cny_en_s = st.text_area("CNY Waiting Festive Wishes (English)", value=str(gates["cny_wait_en_secondary"]), height=95, key=f"adm_gc_ens_{rev}")
            gate_cny_zh_p = st.text_area("CNY Waiting Main Notice (Chinese)", value=str(gates["cny_wait_zh_primary"]), height=85, key=f"adm_gc_zhp_{rev}")
            gate_cny_zh_s = st.text_area("CNY Waiting Festive Wishes (Chinese)", value=str(gates["cny_wait_zh_secondary"]), height=95, key=f"adm_gc_zhs_{rev}")

        st.markdown("---")
        save_clicked = st.form_submit_button("Save & Publish Changes", use_container_width=True)

    if save_clicked:
        def _split_lines(blob: str) -> list[str]:
            return [ln.strip() for ln in blob.splitlines() if ln.strip()]

        new_cfg = {
            "schedule": {
                "use_auto_schedule": bool(use_auto_switch),
                "newyear_locked": bool(ny_lock_switch),
                "cny_locked": bool(cny_lock_switch),
                "newyear_open_at": f"{ny_open_d.strftime('%Y-%m-%d')} {ny_open_t.strftime('%H:%M')}",
                "newyear_close_at": f"{ny_close_d.strftime('%Y-%m-%d')} {ny_close_t.strftime('%H:%M')}",
                "cny_open_at": f"{cny_open_d.strftime('%Y-%m-%d')} {cny_open_t.strftime('%H:%M')}",
            },
            "wishes": {
                "newyear_en": _split_lines(ny_en_wishes_txt) or wishes["newyear_en"],
                "newyear_en_finale": ny_en_finale.strip() or wishes["newyear_en_finale"],
                "newyear_zh": _split_lines(ny_zh_wishes_txt) or wishes["newyear_zh"],
                "newyear_zh_finale": ny_zh_finale.strip() or wishes["newyear_zh_finale"],
                "cny_en": _split_lines(cny_en_wishes_txt) or wishes["cny_en"],
                "cny_en_finale": cny_en_finale.strip() or wishes["cny_en_finale"],
                "cny_zh": _split_lines(cny_zh_wishes_txt) or wishes["cny_zh"],
                "cny_zh_finale": cny_zh_finale.strip() or wishes["cny_zh_finale"],
            },
            "notes": {
                "newyear_en_body": ny_en_body.strip(),
                "newyear_en_sig": ny_en_sig.strip(),
                "newyear_zh_body": ny_zh_body.strip(),
                "newyear_zh_sig": ny_zh_sig.strip(),
                "cny_en_body": cny_en_body.strip(),
                "cny_en_sig": cny_en_sig.strip(),
                "cny_zh_body": cny_zh_body.strip(),
                "cny_zh_sig": cny_zh_sig.strip(),
                "friends_names": friends_names.strip(),
                "friends_en_body": friends_en_body.strip(),
                "friends_en_sig": friends_en_sig.strip(),
                "friends_zh_body": friends_zh_body.strip(),
                "friends_zh_sig": friends_zh_sig.strip(),
                "jareth_names": jareth_names.strip(),
                "jareth_en_body": jareth_en_body.strip(),
                "jareth_en_sig": jareth_en_sig.strip(),
                "jareth_zh_body": jareth_zh_body.strip(),
                "jareth_zh_sig": jareth_zh_sig.strip(),
            },
            "gates": {
                "before_open_en": gate_before_en.strip(),
                "before_open_zh": gate_before_zh.strip(),
                "cny_wait_en_primary": gate_cny_en_p.strip(),
                "cny_wait_en_secondary": gate_cny_en_s.strip(),
                "cny_wait_zh_primary": gate_cny_zh_p.strip(),
                "cny_wait_zh_secondary": gate_cny_zh_s.strip(),
            },
        }
        with st.spinner("Saving and syncing live configuration..."):
            ok, detail = save_live_config(new_cfg)
        st.session_state.admin_feedback = ("success" if ok else "error", detail)
        st.session_state.admin_form_rev += 1
        st.rerun()

    st.markdown("")
    with st.expander("Reset / Security Options"):
        st.caption(
            "Optional security tip: you can add `admin_pin = \"your-passcode\"` in Streamlit Cloud → App Settings → Secrets to require a PIN after entering `adminedit`."
        )
        if st.button(
            "Reset All Schedule & Texts to Built-In Defaults",
            key="adm_reset_defaults",
            use_container_width=is_phone,
        ):
            with st.spinner("Resetting to defaults..."):
                ok, detail = reset_live_config()
            st.session_state.admin_feedback = (
                "success" if ok else "error",
                f"Reset complete. {detail}",
            )
            st.session_state.admin_form_rev += 1
            st.rerun()


if (
    not st.session_state.admin_edit_mode
    and (st.session_state.language is None or not st.session_state.started)
):
    run_device_probe()

active_device_version: DeviceVersion = st.session_state.device_version

if st.session_state.admin_edit_mode:
    render_admin_edit_page(active_device_version)
elif st.session_state.language is None:
    render_startup_page(active_device_version)
elif not st.session_state.started:
    render_name_prompt_page(st.session_state.language, active_device_version)
else:
    portal_status = get_portal_status(st.session_state.user_name)
    if portal_status in ("newyear_open", "cny_open"):
        active_mode: ShowMode = "cny" if portal_status == "cny_open" else "newyear"
        if st.session_state.photo_booth:
            render_photo_booth_page(
                st.session_state.language,
                st.session_state.user_name,
                mode=active_mode,
                device_version=active_device_version,
            )
        else:
            render_wishes_show(
                st.session_state.language,
                st.session_state.user_name,
                mode=active_mode,
                start_at_finale=st.session_state.start_at_finale,
                device_version=active_device_version,
            )
    else:
        render_portal_gate_page(
            portal_status,
            st.session_state.language,
            st.session_state.user_name,
            device_version=active_device_version,
        )
