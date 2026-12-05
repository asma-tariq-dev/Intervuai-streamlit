# IntervuAI

AI voice interview simulator. Robot interviewer, voice answers (Whisper), per-answer technical coaching,
final dashboard and downloadable PDF report. LLM: `openai/gpt-oss-120b` on Groq.

## Run locally
```bash
pip install -r requirements.txt
export GROQ_API_KEY=gsk_...        # free key: https://console.groq.com/keys
streamlit run app.py
```

## Deploy (public URL)
1. Create a GitHub repo and upload everything in this folder (`app.py` must be at the repo root).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. **Create app** -> pick the repo, branch `main`, main file `app.py`.
4. **Advanced settings** -> **Secrets**, paste: `GROQ_API_KEY = "gsk_your_key"`.
5. Deploy. Your URL looks like `https://<your-app-name>.streamlit.app`.

## Notes
- The interviewer speaks through your browser's SpeechSynthesis. If you hear nothing, press **Replay question**.
- Use Chrome or Edge and allow the microphone when asked.
- Never commit your API key; `.streamlit/secrets.toml` is git-ignored.
