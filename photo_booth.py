"""Interactive HTML5 Canvas Photo Booth with person-behind fireworks background filter."""

from __future__ import annotations

import base64
import json
from typing import Literal

from animation import LanguageCode, ShowMode
from config_store import load_live_config
from device import DeviceVersion

BackgroundMode = Literal["portal", "none"]

FINAL_WISH_TEXT: dict[ShowMode, dict[LanguageCode, dict[str, str]]] = {
    "newyear": {
        "en": {
            "wish_line1": "Happy New Year",
            "wish_line2": "2027",
            "sub_badge": "2026 → 2027",
            "placeholder_title": "Your Photo With Friends and Family",
            "placeholder_sub": "Snap a photo or upload one on the left",
            "placeholder_sub_phone": "Snap a photo or upload one above",
            "download_btn": "Download Framed Photo (PNG)",
            "download_filename": "happy-new-year-2027-photo.png",
            "status_loading": "Applying fireworks background filter behind people...",
            "status_segmented": "✦ Fireworks background filter applied behind people",
            "status_fallback": "✦ Festive fireworks background filter applied",
            "status_none": "Clean frame (no background filter)",
        },
        "zh": {
            "wish_line1": "2027 新年快乐",
            "wish_line2": "",
            "sub_badge": "2026 → 2027 · 跨年纪念",
            "placeholder_title": "与挚爱亲友的跨年合照",
            "placeholder_sub": "请在左侧拍照或上传照片",
            "placeholder_sub_phone": "请在上方拍照或上传照片",
            "download_btn": "下载纪念照片 (PNG)",
            "download_filename": "2027-new-year-photo.png",
            "status_loading": "正在将烟花背景滤镜置于人物后方……",
            "status_segmented": "✦ 已将烟花背景滤镜置于人物后方",
            "status_fallback": "✦ 已应用跨年烟花背景滤镜",
            "status_none": "简洁相框（无背景滤镜）",
        },
    },
    "cny": {
        "en": {
            "wish_line1": "Happy CNY",
            "wish_line2": "2027",
            "sub_badge": "Year of the Goat · 2027",
            "placeholder_title": "Your Festive Photo With Friends and Family",
            "placeholder_sub": "Snap a photo or upload one on the left",
            "placeholder_sub_phone": "Snap a photo or upload one above",
            "download_btn": "Download Framed Photo (PNG)",
            "download_filename": "happy-cny-2027-photo.png",
            "status_loading": "Applying CNY fireworks background filter behind people...",
            "status_segmented": "✦ CNY fireworks background filter applied behind people",
            "status_fallback": "✦ Festive CNY fireworks background filter applied",
            "status_none": "Clean frame (no background filter)",
        },
        "zh": {
            "wish_line1": "2027 新春快乐",
            "wish_line2": "",
            "sub_badge": "丁未羊年 · 新春纪念",
            "placeholder_title": "与挚爱亲友的新春合照",
            "placeholder_sub": "请在左侧拍照或上传照片",
            "placeholder_sub_phone": "请在上方拍照或上传照片",
            "download_btn": "下载纪念照片 (PNG)",
            "download_filename": "2027-cny-photo.png",
            "status_loading": "正在将新春烟花背景置于人物后方……",
            "status_segmented": "✦ 已将新春烟花背景置于人物后方",
            "status_fallback": "✦ 已应用新春烟花背景滤镜",
            "status_none": "简洁相框（无背景滤镜）",
        },
    },
}


def _safe_json_for_script(value: object) -> str:
    """Serialize JSON safely for embedding inside an inline HTML <script> tag."""
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def encode_image_data_uri(image_bytes: bytes | None, mime_type: str = "image/jpeg") -> str:
    """Convert raw image bytes into a data URI for browser Canvas compositing."""
    if not image_bytes:
        return ""
    b64 = base64.b64encode(image_bytes).decode("ascii")
    safe_mime = mime_type if mime_type.startswith("image/") else "image/jpeg"
    return f"data:{safe_mime};base64,{b64}"


def build_photo_booth_html(
    language: LanguageCode,
    mode: ShowMode,
    background: BackgroundMode,
    user_name: str = "",
    photo_data_uri: str = "",
    device_version: DeviceVersion = "laptop",
) -> str:
    """Return a self-contained HTML5 Canvas framed-photo composer & PNG downloader.

    When ``background == "portal"`` ("With Background"), runs MediaPipe
    ``ImageSegmenter`` (``selfie_segmenter.tflite``) in the browser to replace
    the background behind the people with the festive fireworks & final portal
    slide decoration, with a graceful artistic fallback if no human subject is
    detected or offline.
    """
    lang: LanguageCode = "zh" if language == "zh" else "en"
    show_mode: ShowMode = "cny" if mode == "cny" else "newyear"
    bg_mode: BackgroundMode = "none" if background == "none" else "portal"
    ver: DeviceVersion = "phone" if device_version == "phone" else "laptop"
    is_phone = ver == "phone"
    cleaned_name = user_name.strip()

    meta = dict(FINAL_WISH_TEXT[show_mode][lang])
    live_cfg = load_live_config()
    wishes_cfg = live_cfg.get("wishes") if isinstance(live_cfg.get("wishes"), dict) else {}
    custom_finale = str(wishes_cfg.get(f"{show_mode}_{lang}_finale") or "").strip()
    if custom_finale:
        parts = [p.strip() for p in custom_finale.split("/") if p.strip()]
        if lang == "zh":
            meta["wish_line1"] = " ".join(parts)
            meta["wish_line2"] = ""
        elif len(parts) >= 2:
            meta["wish_line1"] = " ".join(parts[:-1])
            meta["wish_line2"] = parts[-1]
        elif len(parts) == 1:
            meta["wish_line1"] = parts[0]
            meta["wish_line2"] = ""
    if is_phone:
        meta["placeholder_sub"] = meta["placeholder_sub_phone"]
    config_json = _safe_json_for_script(
        {
            "lang": lang,
            "mode": show_mode,
            "background": bg_mode,
            "deviceVersion": ver,
            "userName": cleaned_name,
            "photoDataUri": photo_data_uri,
            **meta,
        }
    )

    is_cny = show_mode == "cny"
    btn_bg = (
        "linear-gradient(135deg, rgba(220, 38, 38, 0.78), rgba(217, 119, 6, 0.78))"
        if is_cny
        else "linear-gradient(135deg, rgba(255, 58, 152, 0.68), rgba(147, 51, 234, 0.68))"
    )
    btn_border = "rgba(255, 209, 102, 0.78)" if is_cny else "rgba(255, 118, 190, 0.78)"
    status_color = "#f8d486" if is_cny else "#f5b8e0"
    shell_max_w = "344px" if is_phone else "432px"
    dl_width_css = "width: min(344px, 100%); justify-content: center; padding: 13px 20px; font-size: 15px;" if is_phone else "padding: 11px 26px; font-size: 14px;"

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@500;700;900&family=Outfit:wght@500;700;900&display=swap" rel="stylesheet" />
  <style>
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    html, body {{
      width: 100%;
      background: transparent;
      color: #ffffff;
      font-family: "Outfit", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
      display: flex;
      flex-direction: column;
      align-items: center;
      overflow: hidden;
    }}
    .composer-wrap {{
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      padding: 2px 0 8px 0;
    }}
    .canvas-shell {{
      width: min({shell_max_w}, 100%);
      aspect-ratio: 4 / 5;
      border-radius: 18px;
      overflow: hidden;
      border: 1px solid rgba(255, 255, 255, 0.14);
      background: #08060a;
    }}
    #booth-canvas {{
      width: 100%;
      height: 100%;
      display: block;
    }}
    .filter-status {{
      min-height: 18px;
      font-size: 12px;
      font-weight: 600;
      letter-spacing: 0.03em;
      color: {status_color};
      opacity: 0.88;
      text-align: center;
    }}
    .download-btn {{
      appearance: none;
      border: 1.5px solid {btn_border};
      background: {btn_bg};
      color: #ffffff;
      border-radius: 999px;
      {dl_width_css}
      font-family: inherit;
      font-weight: 700;
      letter-spacing: 0.04em;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: transform 0.18s ease, opacity 0.18s ease;
    }}
    .download-btn:hover:not(:disabled) {{
      transform: translateY(-1px);
      opacity: 0.96;
    }}
    .download-btn:disabled {{
      opacity: 0.42;
      cursor: not-allowed;
    }}
    .download-btn svg {{
      width: 16px;
      height: 16px;
      flex-shrink: 0;
    }}
  </style>
</head>
<body>
  <div class="composer-wrap">
    <div class="canvas-shell">
      <canvas id="booth-canvas" width="1080" height="1350"></canvas>
    </div>
    <div class="filter-status" id="filter-status"></div>
    <button class="download-btn" id="btn-download" type="button" disabled>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
        <polyline points="7 10 12 15 17 10"/>
        <line x1="12" y1="15" x2="12" y2="3"/>
      </svg>
      <span id="download-label"></span>
    </button>
  </div>

  <script type="module">
    const CFG = {config_json};
    const IS_CNY = CFG.mode === "cny";
    const USE_BG_FILTER = CFG.background === "portal";
    const W = 1080;
    const H = 1350;

    const canvas = document.getElementById("booth-canvas");
    const ctx = canvas.getContext("2d");
    const btnDownload = document.getElementById("btn-download");
    const downloadLabel = document.getElementById("download-label");
    const filterStatusEl = document.getElementById("filter-status");
    downloadLabel.textContent = CFG.download_btn;

    function mulberry32(seed) {{
      let a = seed >>> 0;
      return () => {{
        a |= 0;
        a = (a + 0x6D2B79F5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      }};
    }}

    function smoothstep(edge0, edge1, x) {{
      const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
      return t * t * (3 - 2 * t);
    }}

    function roundedRectPath(c, x, y, w, h, r) {{
      c.beginPath();
      c.moveTo(x + r, y);
      c.lineTo(x + w - r, y);
      c.quadraticCurveTo(x + w, y, x + w, y + r);
      c.lineTo(x + w, y + h - r);
      c.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      c.lineTo(x + r, y + h);
      c.quadraticCurveTo(x, y + h, x, y + h - r);
      c.lineTo(x, y + r);
      c.quadraticCurveTo(x, y, x + r, y);
      c.closePath();
    }}

    function drawFireworkBurst(c, fw, rand) {{
      const glow = c.createRadialGradient(fw.x, fw.y, 2, fw.x, fw.y, fw.r * 1.12);
      glow.addColorStop(0, fw.colors[0]);
      glow.addColorStop(1, "rgba(0,0,0,0)");
      c.globalAlpha = 0.28;
      c.fillStyle = glow;
      c.beginPath();
      c.arc(fw.x, fw.y, fw.r * 1.12, 0, Math.PI * 2);
      c.fill();

      const rays = fw.rays || 36;
      for (let i = 0; i < rays; i++) {{
        const ang = (Math.PI * 2 * i) / rays + (rand() - 0.5) * 0.14;
        const len = fw.r * (0.45 + rand() * 0.65);
        const inner = len * 0.2;
        const col = fw.colors[i % fw.colors.length];
        c.globalAlpha = 0.68 + rand() * 0.3;
        c.strokeStyle = col;
        c.lineWidth = 2.4 + rand() * 1.7;
        c.lineCap = "round";
        c.beginPath();
        c.moveTo(fw.x + Math.cos(ang) * inner, fw.y + Math.sin(ang) * inner);
        c.lineTo(fw.x + Math.cos(ang) * len, fw.y + Math.sin(ang) * len);
        c.stroke();

        c.fillStyle = "#ffffff";
        c.beginPath();
        c.arc(fw.x + Math.cos(ang) * len, fw.y + Math.sin(ang) * len, 2.8, 0, Math.PI * 2);
        c.fill();
      }}
    }}

    // Draws the festive final-portal-slide + fireworks deco into any target rectangle
    function drawFestiveFireworksScene(c, rx, ry, rw, rh, seed, withEmblem = true) {{
      const rand = mulberry32(seed);
      c.save();

      // 1. Deep cosmic or crimson sky gradient
      const bgGrad = c.createRadialGradient(
        rx + rw * 0.5,
        ry + rh * 0.42,
        rw * 0.06,
        rx + rw * 0.5,
        ry + rh * 0.46,
        rw * 0.85
      );
      if (IS_CNY) {{
        bgGrad.addColorStop(0, "#41070d");
        bgGrad.addColorStop(0.55, "#190205");
        bgGrad.addColorStop(1, "#050001");
      }} else {{
        bgGrad.addColorStop(0, "#270530");
        bgGrad.addColorStop(0.55, "#0b0111");
        bgGrad.addColorStop(1, "#010002");
      }}
      c.fillStyle = bgGrad;
      c.fillRect(rx, ry, rw, rh);

      // 2. Spaced Matrix rain columns
      const primaryPhrase = IS_CNY
        ? (CFG.lang === "zh" ? "恭喜  发财    " : "Gong  Xi  Fa  Cai    ").split("")
        : "I  LOVE  YOU    ".split("");
      const secondaryPhrase = IS_CNY
        ? (CFG.lang === "zh" ? "新春  快乐  2027    " : "Happy  CNY  2027    ").split("")
        : "Happy  new  year    ".split("");
      const primaryColors = IS_CNY
        ? ["#ff3b5c", "#ef4444", "#fb7185"]
        : ["#f584b7", "#ea80b0", "#ff6ec7"];
      const secondaryColors = IS_CNY
        ? ["#ffd166", "#fbbf24", "#fde047"]
        : ["#b975ff", "#a855f7", "#c084fc"];

      const fontSize = Math.max(14, Math.round(rw * 0.02));
      const colStep = IS_CNY && CFG.lang === "zh" ? Math.round(fontSize * 1.55) : Math.round(fontSize * 1.25);
      const rowStep = Math.round(fontSize * 1.32);
      const cols = Math.ceil(rw / colStep);
      const rows = Math.ceil(rh / rowStep);

      c.font = IS_CNY && CFG.lang === "zh"
        ? `700 ${{fontSize}}px "Noto Sans SC", "PingFang SC", monospace`
        : `700 ${{fontSize}}px "Courier New", monospace`;
      c.textAlign = "center";

      for (let col = 0; col < cols; col++) {{
        const isSec = col % 2 === 0;
        const phrase = isSec ? secondaryPhrase : primaryPhrase;
        const palette = isSec ? secondaryColors : primaryColors;
        const startOffset = Math.floor(rand() * phrase.length);
        const brightRow = Math.floor(rand() * rows);
        for (let row = 0; row < rows; row++) {{
          const ch = phrase[(row + startOffset) % phrase.length];
          if (ch === " ") continue;
          const distFromHead = (brightRow - row + rows) % rows;
          const alpha = Math.max(0.07, Math.min(0.62, 0.66 - distFromHead * 0.045));
          c.globalAlpha = alpha;
          c.fillStyle = palette[(col + row) % palette.length];
          c.fillText(ch, rx + col * colStep + colStep * 0.5, ry + row * rowStep + fontSize);
        }}
      }}

      // 3. Glowing particle heart (New Year) or red/gold lantern halo (CNY) behind people!
      if (withEmblem) {{
        c.save();
        c.globalCompositeOperation = "lighter";
        if (IS_CNY) {{
          for (let i = 0; i < 200; i++) {{
            const a = rand() * Math.PI * 2;
            const px = rx + rw * 0.5 + Math.sin(a) * rw * 0.34 + (rand() - 0.5) * 26;
            const py = ry + rh * 0.44 + Math.cos(a) * rh * 0.32 + (rand() - 0.5) * 26;
            c.globalAlpha = 0.2 + rand() * 0.36;
            c.fillStyle = rand() > 0.48 ? "#ffd166" : "#ff2e4c";
            c.beginPath();
            c.arc(px, py, 2.8 + rand() * 5.2, 0, Math.PI * 2);
            c.fill();
          }}
        }} else {{
          const hScale = Math.min(rw, rh) * 0.024;
          for (let i = 0; i < 220; i++) {{
            const t = -Math.PI + rand() * Math.PI * 2;
            const hx = 16 * Math.pow(Math.sin(t), 3);
            const hy = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);
            const px = rx + rw * 0.5 + hx * hScale + (rand() - 0.5) * 24;
            const py = ry + rh * 0.45 - hy * hScale + (rand() - 0.5) * 24;
            c.globalAlpha = 0.22 + rand() * 0.38;
            c.fillStyle = rand() > 0.35 ? "#ff4da6" : "#c084fc";
            c.beginPath();
            c.arc(px, py, 2.8 + rand() * 5.2, 0, Math.PI * 2);
            c.fill();
          }}
        }}
        c.restore();
      }}

      // 4. Rich multicolor fireworks deco bursting behind people!
      const bursts = [
        {{ x: rx + rw * 0.16, y: ry + rh * 0.18, r: rw * 0.16, colors: ["#00f5d4", "#38bdf8", "#ffffff"] }},
        {{ x: rx + rw * 0.84, y: ry + rh * 0.19, r: rw * 0.17, colors: ["#ffd166", "#fb923c", "#ffffff"] }},
        {{ x: rx + rw * 0.50, y: ry + rh * 0.12, r: rw * 0.13, colors: ["#ff4da6", "#c084fc", "#ffd166"] }},
        {{ x: rx + rw * 0.13, y: ry + rh * 0.52, r: rw * 0.12, colors: ["#34d399", "#fde047", "#ffffff"] }},
        {{ x: rx + rw * 0.87, y: ry + rh * 0.48, r: rw * 0.13, colors: ["#ff3b5c", "#ff85c0", "#ffd166"] }},
        {{ x: rx + rw * 0.31, y: ry + rh * 0.30, r: rw * 0.10, colors: ["#c084fc", "#60a5fa", "#ffffff"] }},
        {{ x: rx + rw * 0.70, y: ry + rh * 0.31, r: rw * 0.10, colors: ["#ffd166", "#ff4da6", "#38bdf8"] }},
      ];

      c.save();
      c.globalCompositeOperation = "lighter";
      bursts.forEach((fw) => drawFireworkBurst(c, fw, rand));

      // Floating festive golden/pink bokeh stars in the night sky
      for (let i = 0; i < 45; i++) {{
        const sx = rx + rand() * rw;
        const sy = ry + rand() * rh;
        const sr = 1.2 + rand() * 3.0;
        c.globalAlpha = 0.28 + rand() * 0.5;
        c.fillStyle = rand() > 0.5 ? "#ffd166" : (IS_CNY ? "#ff6b6b" : "#ff99d6");
        c.beginPath();
        c.arc(sx, sy, sr, 0, Math.PI * 2);
        c.fill();
      }}
      c.restore();

      c.restore();
    }}

    function drawCornerOrnament(x, y, dx, dy, color) {{
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = 4;
      ctx.lineCap = "square";
      const L = 34;
      const inner = 13;
      ctx.beginPath();
      ctx.moveTo(x, y + dy * L);
      ctx.lineTo(x, y);
      ctx.lineTo(x + dx * L, y);
      ctx.stroke();

      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(x + dx * inner, y + dy * (L - 8));
      ctx.lineTo(x + dx * inner, y + dy * inner);
      ctx.lineTo(x + dx * (L - 8), y + dy * inner);
      ctx.stroke();
      ctx.restore();
    }}

    function drawPlaceholderPhoto(px, py, pw, ph) {{
      ctx.save();
      roundedRectPath(ctx, px, py, pw, ph, 18);
      ctx.clip();

      if (USE_BG_FILTER) {{
        // Preview the fireworks background filter right inside the photo window too!
        drawFestiveFireworksScene(ctx, px, py, pw, ph, IS_CNY ? 202788 : 202777, true);
        ctx.fillStyle = "rgba(6, 2, 10, 0.34)";
        ctx.fillRect(px, py, pw, ph);
      }} else {{
        const pGrad = ctx.createLinearGradient(px, py, px, py + ph);
        if (IS_CNY) {{
          pGrad.addColorStop(0, "#240a0d");
          pGrad.addColorStop(1, "#120406");
        }} else {{
          pGrad.addColorStop(0, "#190c20");
          pGrad.addColorStop(1, "#0c0612");
        }}
        ctx.fillStyle = pGrad;
        ctx.fillRect(px, py, pw, ph);
      }}

      const cx = px + pw * 0.5;
      const cy = py + ph * 0.45;
      ctx.strokeStyle = IS_CNY ? "rgba(255, 224, 140, 0.78)" : "rgba(255, 195, 232, 0.78)";
      ctx.lineWidth = 4;
      roundedRectPath(ctx, cx - 54, cy - 36, 108, 74, 14);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(cx, cy + 3, 21, 0, Math.PI * 2);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(cx - 24, cy - 36);
      ctx.lineTo(cx - 14, cy - 50);
      ctx.lineTo(cx + 14, cy - 50);
      ctx.lineTo(cx + 24, cy - 36);
      ctx.stroke();

      ctx.textAlign = "center";
      ctx.fillStyle = "rgba(255, 255, 255, 0.94)";
      ctx.font = `700 30px "Outfit", "Noto Sans SC", sans-serif`;
      ctx.fillText(CFG.placeholder_title, cx, cy + 94);

      ctx.fillStyle = "rgba(255, 255, 255, 0.68)";
      ctx.font = `500 22px "Outfit", "Noto Sans SC", sans-serif`;
      ctx.fillText(CFG.placeholder_sub, cx, cy + 134);
      ctx.restore();
    }}

    function createCoverCroppedCanvas(img, pw, ph) {{
      const c = document.createElement("canvas");
      c.width = pw;
      c.height = ph;
      const cctx = c.getContext("2d");
      const imgAspect = img.width / img.height;
      const boxAspect = pw / ph;
      let sx = 0, sy = 0, sw = img.width, sh = img.height;
      if (imgAspect > boxAspect) {{
        sw = img.height * boxAspect;
        sx = (img.width - sw) * 0.5;
      }} else {{
        sh = img.width / boxAspect;
        sy = (img.height - sh) * 0.5;
      }}
      cctx.drawImage(img, sx, sy, sw, sh, 0, 0, pw, ph);
      return c;
    }}

    // Runs MediaPipe Selfie Segmenter in the browser to separate people from their room background
    let cachedSegmenter = null;
    async function segmentPeopleForeground(croppedCanvas) {{
      const visionMod = await import(
        "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/vision_bundle.mjs"
      );
      const {{ FilesetResolver, ImageSegmenter }} = visionMod;

      if (!cachedSegmenter) {{
        const vision = await FilesetResolver.forVisionTasks(
          "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm"
        );
        const modelUrl =
          "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite";
        try {{
          cachedSegmenter = await ImageSegmenter.createFromOptions(vision, {{
            baseOptions: {{ modelAssetPath: modelUrl, delegate: "GPU" }},
            runningMode: "IMAGE",
            outputCategoryMask: false,
            outputConfidenceMasks: true,
          }});
        }} catch (_) {{
          cachedSegmenter = await ImageSegmenter.createFromOptions(vision, {{
            baseOptions: {{ modelAssetPath: modelUrl, delegate: "CPU" }},
            runningMode: "IMAGE",
            outputCategoryMask: false,
            outputConfidenceMasks: true,
          }});
        }}
      }}

      const segResult = cachedSegmenter.segment(croppedCanvas);
      const masks = segResult.confidenceMasks;
      if (!masks || masks.length === 0) return null;

      // Binary selfie_segmenter exposes foreground mask at index 0 (or index 1 if 2-class)
      const fgMask = masks.length >= 2 ? masks[1] : masks[0];
      const mw = fgMask.width;
      const mh = fgMask.height;
      const floats = fgMask.getAsFloat32Array();

      let fgCount = 0;
      const maskSmall = document.createElement("canvas");
      maskSmall.width = mw;
      maskSmall.height = mh;
      const msCtx = maskSmall.getContext("2d");
      const maskImg = msCtx.createImageData(mw, mh);
      const mData = maskImg.data;

      for (let i = 0; i < floats.length; i++) {{
        const conf = floats[i];
        if (conf > 0.45) fgCount++;
        const alpha = Math.round(smoothstep(0.28, 0.72, conf) * 255);
        const p = i * 4;
        mData[p] = 255;
        mData[p + 1] = 255;
        mData[p + 2] = 255;
        mData[p + 3] = alpha;
      }}
      msCtx.putImageData(maskImg, 0, 0);

      const personRatio = fgCount / floats.length;
      // Only use cutout if a real human foreground was detected
      if (personRatio < 0.03 || personRatio > 0.97) {{
        return null;
      }}

      // Upscale mask softly for smooth anti-aliased hair & shoulder edges
      const pw = croppedCanvas.width;
      const ph = croppedCanvas.height;
      const softMask = document.createElement("canvas");
      softMask.width = pw;
      softMask.height = ph;
      const smCtx = softMask.getContext("2d");
      smCtx.filter = "blur(2.2px)";
      smCtx.drawImage(maskSmall, 0, 0, pw, ph);

      const personCanvas = document.createElement("canvas");
      personCanvas.width = pw;
      personCanvas.height = ph;
      const pCtx = personCanvas.getContext("2d");
      pCtx.drawImage(croppedCanvas, 0, 0);
      pCtx.globalCompositeOperation = "destination-in";
      pCtx.drawImage(softMask, 0, 0);
      return personCanvas;
    }}

    function drawFestiveEdgeFireworksOverlay(px, py, pw, ph) {{
      // Subtle festive fireworks deco tucked into the top sky corners when fallback mode is active
      const rand = mulberry32(IS_CNY ? 992027 : 882027);
      ctx.save();
      roundedRectPath(ctx, px, py, pw, ph, 18);
      ctx.clip();
      ctx.globalCompositeOperation = "screen";

      const cornerBursts = [
        {{ x: px + pw * 0.14, y: py + ph * 0.15, r: pw * 0.16, colors: ["#00f5d4", "#38bdf8", "#ffffff"], rays: 30 }},
        {{ x: px + pw * 0.86, y: py + ph * 0.16, r: pw * 0.17, colors: ["#ffd166", "#fb923c", "#ffffff"], rays: 32 }},
        {{ x: px + pw * 0.50, y: py + ph * 0.09, r: pw * 0.12, colors: IS_CNY ? ["#ff3b5c", "#ffd166", "#ffffff"] : ["#ff4da6", "#c084fc", "#ffd166"], rays: 26 }},
      ];
      cornerBursts.forEach((fw) => drawFireworkBurst(ctx, fw, rand));
      ctx.restore();
    }}

    function renderComposite(croppedCanvas, personCanvas = null) {{
      ctx.clearRect(0, 0, W, H);

      // 1. Outer Background Layer
      if (USE_BG_FILTER) {{
        drawFestiveFireworksScene(ctx, 0, 0, W, H, IS_CNY ? 20270205 : 20261231, false);
      }} else {{
        ctx.fillStyle = IS_CNY ? "#130809" : "#0c0a10";
        ctx.fillRect(0, 0, W, H);
      }}

      // 2. Decorative Photo Frame Mat around the photo
      const fx = 86;
      const fy = 104;
      const fw = W - fx * 2; // 908
      const fh = H - 208;    // 1142

      ctx.save();
      roundedRectPath(ctx, fx, fy, fw, fh, 28);
      ctx.fillStyle = IS_CNY
        ? (USE_BG_FILTER ? "rgba(32, 6, 9, 0.88)" : "#1c090b")
        : (USE_BG_FILTER ? "rgba(16, 6, 22, 0.86)" : "#14101a");
      ctx.fill();

      const primaryBorder = IS_CNY ? "#ffd166" : "#ff7bc2";
      const secondaryBorder = IS_CNY ? "rgba(255, 209, 102, 0.34)" : "rgba(192, 132, 252, 0.36)";
      ctx.strokeStyle = primaryBorder;
      ctx.lineWidth = 3.5;
      ctx.stroke();

      roundedRectPath(ctx, fx + 14, fy + 14, fw - 28, fh - 28, 20);
      ctx.strokeStyle = secondaryBorder;
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.restore();

      const cornerColor = IS_CNY ? "#ffd166" : "#ff99d6";
      drawCornerOrnament(fx + 26, fy + 26, 1, 1, cornerColor);
      drawCornerOrnament(fx + fw - 26, fy + 26, -1, 1, cornerColor);
      drawCornerOrnament(fx + 26, fy + fh - 26, 1, -1, cornerColor);
      drawCornerOrnament(fx + fw - 26, fy + fh - 26, -1, -1, cornerColor);

      ctx.save();
      ctx.textAlign = "center";
      ctx.fillStyle = IS_CNY ? "#f8d486" : "#f5c2e7";
      ctx.font = `700 22px "Outfit", "Noto Sans SC", sans-serif`;
      ctx.fillText(`✦  ${{CFG.sub_badge}}  ✦`, W * 0.5, fy + 58);
      ctx.restore();

      // 3. Photo Window inside the frame
      const px = fx + 44;
      const py = fy + 82;
      const pw = fw - 88; // 820
      const ph = 770;

      if (croppedCanvas) {{
        ctx.save();
        roundedRectPath(ctx, px, py, pw, ph, 18);
        ctx.clip();

        if (USE_BG_FILTER && personCanvas) {{
          // TRUE VIRTUAL BACKGROUND FILTER: fireworks & final portal slide BEHIND the people!
          drawFestiveFireworksScene(ctx, px, py, pw, ph, IS_CNY ? 202799 : 202766, true);
          ctx.drawImage(personCanvas, px, py, pw, ph);
        }} else {{
          ctx.drawImage(croppedCanvas, px, py, pw, ph);
          if (USE_BG_FILTER) {{
            drawFestiveEdgeFireworksOverlay(px, py, pw, ph);
          }}
        }}
        ctx.restore();
      }} else {{
        drawPlaceholderPhoto(px, py, pw, ph);
      }}

      // Crisp inner border around the photo opening
      ctx.save();
      roundedRectPath(ctx, px, py, pw, ph, 18);
      ctx.strokeStyle = IS_CNY ? "rgba(255, 209, 102, 0.72)" : "rgba(255, 165, 215, 0.65)";
      ctx.lineWidth = 2.6;
      ctx.stroke();
      ctx.restore();

      // 4. Final Slide New Year Wish displayed prominently on the Photo Frame
      const bannerCenterY = py + ph + (fy + fh - (py + ph)) * 0.5;
      ctx.save();
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";

      const ruleY = py + ph + 34;
      const ruleGrad = ctx.createLinearGradient(px + 90, ruleY, px + pw - 90, ruleY);
      ruleGrad.addColorStop(0, "rgba(255,255,255,0)");
      ruleGrad.addColorStop(0.5, IS_CNY ? "rgba(255, 209, 102, 0.75)" : "rgba(255, 145, 208, 0.75)");
      ruleGrad.addColorStop(1, "rgba(255,255,255,0)");
      ctx.strokeStyle = ruleGrad;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(px + 90, ruleY);
      ctx.lineTo(px + pw - 90, ruleY);
      ctx.stroke();

      const wishFill = IS_CNY ? "#fff4d2" : "#ffffff";
      const accentFill = IS_CNY ? "#ffd166" : "#ff85c0";

      if (CFG.wish_line2) {{
        ctx.fillStyle = wishFill;
        ctx.font = `900 66px "Outfit", "Noto Sans SC", sans-serif`;
        ctx.fillText(CFG.wish_line1, W * 0.5, bannerCenterY - 26);

        ctx.fillStyle = accentFill;
        ctx.font = `900 72px "Outfit", "Noto Sans SC", sans-serif`;
        ctx.fillText(CFG.wish_line2, W * 0.5, bannerCenterY + 46);
      }} else {{
        ctx.fillStyle = wishFill;
        ctx.font = `900 74px "Noto Sans SC", "Outfit", sans-serif`;
        ctx.fillText(CFG.wish_line1, W * 0.5, bannerCenterY + 2);
      }}

      if (CFG.userName) {{
        const byline = CFG.lang === "zh"
          ? `${{CFG.userName}} · 2027 珍藏`
          : `${{CFG.userName}}  ·  2027 Memories`;
        ctx.fillStyle = IS_CNY ? "rgba(248, 212, 134, 0.78)" : "rgba(255, 214, 236, 0.72)";
        ctx.font = `600 22px "Outfit", "Noto Sans SC", sans-serif`;
        ctx.fillText(byline, W * 0.5, fy + fh - 38);
      }}
      ctx.restore();

      btnDownload.disabled = !croppedCanvas;
    }}

    btnDownload.addEventListener("click", () => {{
      canvas.toBlob((blob) => {{
        if (!blob) return;
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = CFG.download_filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(() => URL.revokeObjectURL(url), 1500);
      }}, "image/png");
    }});

    async function boot() {{
      if (document.fonts && document.fonts.load) {{
        try {{
          await Promise.race([
            Promise.all([
              document.fonts.load('900 74px "Outfit"', "Happy New Year CNY 2027"),
              document.fonts.load('900 74px "Noto Sans SC"', "2027新年快乐新春快乐恭喜发财丁未羊年跨年纪念珍藏"),
              document.fonts.load('700 30px "Noto Sans SC"', "与挚爱亲友的跨年新春合照"),
              document.fonts.load('500 22px "Noto Sans SC"', "请在左侧上方拍照或上传照片"),
            ]),
            new Promise((resolve) => setTimeout(resolve, 1400)),
          ]);
        }} catch (_) {{}}
      }}

      if (!CFG.photoDataUri) {{
        renderComposite(null, null);
        filterStatusEl.textContent = USE_BG_FILTER ? "" : CFG.status_none;
        return;
      }}

      const img = new Image();
      img.onload = async () => {{
        const cropped = createCoverCroppedCanvas(img, 820, 770);
        if (!USE_BG_FILTER) {{
          renderComposite(cropped, null);
          filterStatusEl.textContent = CFG.status_none;
          return;
        }}

        // Render immediate preview first, then apply person-segmentation fireworks background
        renderComposite(cropped, null);
        filterStatusEl.textContent = CFG.status_loading;

        try {{
          const personCanvas = await Promise.race([
            segmentPeopleForeground(cropped),
            new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), 8000)),
          ]);
          if (personCanvas) {{
            renderComposite(cropped, personCanvas);
            filterStatusEl.textContent = CFG.status_segmented;
          }} else {{
            renderComposite(cropped, null);
            filterStatusEl.textContent = CFG.status_fallback;
          }}
        }} catch (_) {{
          renderComposite(cropped, null);
          filterStatusEl.textContent = CFG.status_fallback;
        }}
      }};
      img.onerror = () => renderComposite(null, null);
      img.src = CFG.photoDataUri;
    }}

    boot();
  </script>
</body>
</html>
"""
