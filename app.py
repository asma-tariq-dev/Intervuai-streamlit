"""IntervuAI - Streamlit host for the IntervuAI web app (same UI, voice, scoring and PDF report)."""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="IntervuAI", page_icon="🤖", layout="wide", initial_sidebar_state="collapsed")

# Remove Streamlit chrome so the page looks exactly like the standalone app and fills the window.
st.markdown(
    """
    <style>
      #MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"]{display:none!important}
      .stApp{background:#070912}
      .block-container{padding:0!important;max-width:100%!important}
      iframe[title="streamlit.components.v1.html"]{height:100vh!important;width:100%!important;border:0}
    </style>
    """,
    unsafe_allow_html=True,
)

html = (Path(__file__).parent / "intervuai.html").read_text(encoding="utf-8")
components.html(html, height=900, scrolling=True)
