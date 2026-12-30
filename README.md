# 2027 Cross-Year & CNY Wishes Portal · 2027 跨年与新春祝福

A bilingual (**English** / **中文**) Streamlit app that runs two seasonal, time-gated, full-screen particle wishes shows:

- **Portal Schedule (UTC+8)**:
  - **Before Dec 31, 2026 11:00 PM**: Visitors see a personalized notice (`Dear <name>: This Portal only opens at Dec 31 2026 11PM.`).
  - **Dec 31, 2026 11:00 PM – Jan 20, 2027 11:58 PM**: **New Year 2026 → 2027 Cross-Year Wishes Portal** (pink/purple spaced Matrix rain, beating pink particle heart, morphing dot-matrix wishes, personal note, and multicolor fireworks finale).
  - **Jan 20, 2027 11:59 PM – Feb 5, 2027 7:59 PM**: After the New Year portal ends, visitors see that the CNY portal is temporarily unavailable until **5 Feb 2027 8PM** along with early Chinese New Year well wishes.
  - **From Feb 5, 2027 8:00 PM onward**: **Chinese New Year 2027 Festive Portal** (imperial crimson & gold spaced Matrix rain, swaying glowing particle Chinese lantern, Year of the Goat festive wishes, personal CNY note, and multicolor fireworks finale).
- **Admin Preview Access**:
  - Enter **`admintest`** for immediate access to the **New Year 2027** portal anytime.
  - Enter **`admintestcny`** for immediate access to the **CNY 2027** festive portal anytime.

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open [share.streamlit.io](https://share.streamlit.io) and select this repository.
3. Set the main file path to `app.py` and deploy.
