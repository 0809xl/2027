# 2027 Cross-Year & CNY Wishes Portal · 2027 跨年与新春祝福

A bilingual (**English** / **中文**) Streamlit app that runs two seasonal, time-gated, full-screen particle wishes shows, complete with a **Photo Booth** (virtual fireworks background filter + festive photo frame) and **live Google Sheets visitor logging**:

- **Portal Schedule (UTC+8)**:
  - **Before Dec 31, 2026 11:00 PM**: Visitors see a personalized notice (`Dear <name>: This Portal only opens at Dec 31 2026 11PM.`).
  - **Dec 31, 2026 11:00 PM – Jan 20, 2027 11:58 PM**: **New Year 2026 → 2027 Cross-Year Wishes Portal** (pink/purple spaced Matrix rain, beating pink particle heart, morphing dot-matrix wishes, personal note, and multicolor fireworks finale).
  - **Jan 20, 2027 11:59 PM – Feb 5, 2027 7:59 PM**: After the New Year portal ends, visitors see that the CNY portal is temporarily unavailable until **5 Feb 2027 8PM** along with early Chinese New Year well wishes.
  - **From Feb 5, 2027 8:00 PM onward**: **Chinese New Year 2027 Festive Portal** (imperial crimson & gold spaced Matrix rain, swaying glowing particle Chinese lantern, Year of the Goat festive wishes, personal CNY note, and multicolor fireworks finale).
- **Festive Photo Booth (Both Portals)**:
  - An eye-catching **`Take a Photo With Friends and Family`** / **`与亲友合照留念`** button fades in directly below `2027` ~1 second after the final slide appears.
  - Returning back to the portal resumes right on the **final slide** instead of restarting from `3 → 2 → 1`.
  - Choose **`With Background`** / **`带背景`** (client-side MediaPipe person segmentation places the fireworks & final portal slide directly **behind the people**) or **`None`** / **`无背景`**.
  - Wraps the photo in a decorative keepsake frame displaying the final slide's wish (`Happy New Year 2027` / `2027 新年快乐` or `Happy CNY 2027` / `2027 新春快乐`) with one-click HD PNG download.
- **Phone & Laptop Versions (Same App)**:
  - Automatically detects whether the visitor is on a **Phone** or **Laptop** and switches to the matching layout — and visitors can also toggle manually between **`Laptop · 电脑版`** and **`Phone · 手机版`** anytime (or link directly with `?v=phone` / `?v=laptop`).
  - **Phone Version**: Portrait-wrapped wishes for bigger readable text, proportional mobile particle heart/lantern, compact icon-only top-right HUD (zero overlap on narrow screens), safe-wrapping glowing Take Photo button, and a single-column vertical Photo Booth.
  - **Laptop Version**: Widescreen side-by-side startup buttons, full labeled HUD controls, rich full-viewport fireworks, and a 2-column side-by-side Photo Booth.
- **Live Google Sheets Visitor Log (`Index`, `Name`, `Language`, `Portal`, `Timestamp (UTC+8)`, `Device Type`, `Brand`, `Model`, `OS`)**:
  - Automatically assigns sequential numerical indices (`1, 2, 3, ...`) and silently logs each visitor's name plus browser-detected **Device Type**, **Brand**, **Model** (via High-Entropy Client Hints on Android, screen-resolution model family on iPhone, and Apple Silicon/Intel on Mac), and **OS** live to your Google Sheet (falls back to a local gitignored `visitors_log.csv` until configured).
- **Admin Preview & Secret Editor Access**:
  - Enter **`admintest`** for immediate access to the **New Year 2027** portal anytime.
  - Enter **`admintestcny`** for immediate access to the **CNY 2027** festive portal anytime.
  - Enter **`adminedit`** to open the secret **Admin Editor** (not logged to the visitor sheet) where you can live-edit open/lock times, force open/lock either portal instantly, and update wishes, personal notes, and lock notices — synced permanently to the **`Config`** tab of your Google Sheet (optional `admin_pin` supported in Streamlit Secrets).

## Connect Live Google Sheets (2 Options)

Copy [.streamlit/secrets.toml.example](.streamlit/secrets.toml.example) to `.streamlit/secrets.toml` (locally) or paste into **Streamlit Community Cloud → App Settings → Secrets**:

### Option 1 — Google Apps Script Webhook (Easiest, 2 minutes)
1. Open the [2027 Portal Visitors Google Sheet](https://docs.google.com/spreadsheets/d/1VFci47AgPWSmTgzEMDISgFg8VLpE0TahZ6RUs5BRc98/edit) → **Extensions → Apps Script**.
2. Paste the contents of [`google_apps_script.gs`](google_apps_script.gs), save, and click **Deploy → New deployment → Web app** (*Execute as: Me*, *Who has access: Anyone*).
3. Add the deployed URL to your Streamlit Secrets:
   ```toml
   gsheet_webhook_url = "https://script.google.com/macros/s/YOUR_DEPLOYMENT_ID/exec"
   ```

### Option 2 — Google Service Account (`gspread`)
1. Create a Google Cloud Service Account with the Google Sheets API enabled, and share your Google Sheet with its `client_email` as **Editor**.
2. Add `gsheet_url` and `[gcp_service_account]` to your Streamlit Secrets (see `.streamlit/secrets.toml.example`).

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open [share.streamlit.io](https://share.streamlit.io) and select this repository.
3. Set the main file path to `app.py`, configure your Google Sheets secret, and deploy.
