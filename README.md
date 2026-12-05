# IntervuAI

Practice. Analyze. Improve. Get Hired. An AI voice interview simulator: robot interviewer, voice answers,
live transcript, per-answer technical coaching, final report and downloadable PDF.

## Files
- `app.py` – Streamlit host (renders the UI full-screen)
- `intervuai.html` – the complete app (UI, voice, scoring, Groq `openai/gpt-oss-120b` feedback, PDF export)
- `requirements.txt`, `.streamlit/config.toml`

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (public URL)
1. Upload everything in this folder to a GitHub repo (`app.py` at the repo root).
2. Open https://share.streamlit.io, sign in with GitHub, click **Create app**.
3. Choose your repo, branch `main`, main file `app.py`, then **Deploy**.
4. Your URL: `https://<your-app-name>.streamlit.app`

## Using it
- Use Chrome or Edge and allow the microphone when asked (voice answers need it).
- Paste a free Groq key (console.groq.com/keys) on the setup page for AI feedback from `openai/gpt-oss-120b`.
  Without a key, the built-in scoring is used. The key stays in the visitor's own browser.
- Download PDF needs an internet connection (loads jsPDF).
