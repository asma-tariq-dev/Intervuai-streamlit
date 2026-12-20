"""Groq client: openai/gpt-oss-120b for reasoning, Whisper for speech-to-text."""
from __future__ import annotations
import os, re
from typing import TypeVar
from dotenv import load_dotenv
import streamlit as st
from groq import Groq
from pydantic import BaseModel  

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


MODEL = "openai/gpt-oss-120b"
STT_MODEL = "whisper-large-v3-turbo"
T = TypeVar("T", bound=BaseModel)


def get_key() -> str | None:
    key = st.session_state.get("api_key")
    if key:
        return key
    try:
        key = st.secrets["GROQ_API_KEY"]
    except Exception:
        key = None
    return key or os.getenv("GROQ_API_KEY")


def _client() -> Groq:
    key = get_key()
    if not key:
        raise RuntimeError("Missing GROQ_API_KEY")
    return Groq(api_key=key)


def ask(model: type[T], system: str, user: str, retries: int = 1) -> T:
    """Call gpt-oss-120b and return a validated Pydantic object."""
    last: Exception | None = None
    for _ in range(retries + 1):
        try:
            r = _client().chat.completions.create(
                model=MODEL,
                temperature=0.4,
                max_tokens=4000,
                response_format={"type": "json_object"},
                extra_body={"reasoning_effort": "low"},
                messages=[
                    {"role": "system", "content": system + "\nReturn ONLY one valid JSON object."},
                    {"role": "user", "content": user},
                ],
            )
            txt = (r.choices[0].message.content or "").strip()
            txt = re.sub(r"^```(?:json)?|```$", "", txt, flags=re.M).strip()
            return model.model_validate_json(txt)
        except Exception as exc:  # retry once on bad JSON or transient error
            last = exc
    raise last  # type: ignore[misc]


def transcribe(audio_bytes: bytes) -> str:
    r = _client().audio.transcriptions.create(
        file=("answer.wav", audio_bytes), model=STT_MODEL, response_format="text", language="en"
    )
    return (getattr(r, "text", r) or "").strip()
