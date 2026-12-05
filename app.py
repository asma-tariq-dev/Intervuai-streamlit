"""IntervuAI - AI voice interview simulator (Streamlit + Groq gpt-oss-120b)."""
from __future__ import annotations
import hashlib, time
from datetime import datetime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from intervuai import agent, llm, report, resume, ui
from intervuai.schemas import ResumeProfile

st.set_page_config(page_title="IntervuAI", page_icon="🤖", layout="wide")
ui.inject_css()
S = st.session_state
S.setdefault("stage", "landing")
ROLES = ["Software Engineer", "AI Engineer", "Frontend", "Backend", "ML Engineer", "Data Scientist", "Product Manager", "Custom"]
QUESTION_LIMIT = {15: 6, 30: 10, 60: 18}
now = lambda: datetime.now().strftime("%H:%M")


def landing():
    a, b = st.columns([1.3, 1], vertical_alignment="center")
    with a:
        st.markdown("<h1 class='hero'>Practice real interviews with AI</h1><div class='tag'>Practice. Analyze. Improve. Get Hired.</div>", unsafe_allow_html=True)
        st.write("A robot interviewer that speaks, listens to your voice, remembers your answers and pushes back on the weak ones.")
        if st.button("Start interview", type="primary"):
            S.stage = "setup"; st.rerun()
    with b:
        components.html(ui.robot_html("", 0, speak=False), height=300)
    cols = st.columns(4)
    for c, (t, d) in zip(cols, [("Voice interview", "Speak your answers. Whisper transcribes them live."), ("Resume analysis", "Upload a PDF. Questions are built from your projects."),
                                ("Technical coaching", "After every answer, see weak topics and how to fix them."), ("PDF report", "Scores, roadmap and better answers to download.")]):
        c.markdown(f"<div class='card'><b>{t}</b><br><span style='color:#8e97b4'>{d}</span></div>", unsafe_allow_html=True)


def setup():
    st.markdown("## Set up your interview")
    if not llm.get_key():
        st.warning("No Groq API key found. Add GROQ_API_KEY in Streamlit secrets, or paste one for this session.")
        st.text_input("Groq API key", type="password", key="api_key")
    with st.form("setup"):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name")
        c2.text_input("Email (optional)", key="email")
        role = c1.selectbox("Target role", ROLES)
        custom = c2.text_input("Custom role (only if you chose Custom)")
        pdf = st.file_uploader("Resume (PDF)", type=["pdf"])
        pasted = st.text_area("...or paste your resume text", height=100)
        dur = st.radio("Interview duration", [15, 30, 60], horizontal=True, format_func=lambda m: f"{m} minutes")
        diff = st.select_slider("Difficulty", ["Easy", "Medium", "Hard"], value="Medium")
        ok = st.form_submit_button("Start interview", type="primary")
    if not ok:
        return
    if not name.strip() or not llm.get_key():
        st.error("Please enter your name and a Groq API key."); return
    cfg = {"name": name.strip(), "email": S.get("email", ""), "role": custom.strip() or role if role == "Custom" else role, "duration": dur, "difficulty": diff}
    try:
        text = resume.extract_text(pdf.getvalue()) if pdf else pasted
        with st.spinner("Analysing your resume..."):
            profile = agent.analyze_resume(text, cfg["role"]) if text.strip() else ResumeProfile()
        with st.spinner("Your interviewer is joining..."):
            first = agent.opening(cfg, profile)
    except Exception as exc:
        st.error(f"Could not start the interview: {exc}"); return
    S.update(cfg=cfg, profile=profile, history=[], cur=first.model_dump(), cur_ts=now(), n=0, report=None, pdf=None,
             end_at=time.time() + dur * 60, stage="interview")
    st.rerun()


def finish():
    S.stage = "report"; S.report = None; st.rerun()


def submit(answer: str, remaining: int):
    cfg, q = S.cfg, S.cur
    last = remaining < 75 or S.n + 1 >= QUESTION_LIMIT[cfg["duration"]]
    try:
        with st.spinner("Your interviewer is thinking..."):
            t = agent.turn(cfg, S.profile, S.history, q, answer, wrap_up=last)
    except Exception as exc:
        st.error(f"The AI could not evaluate that answer ({exc}). Please submit again."); return
    S.history.append({"q": q["question"], "category": q["category"], "answer": answer, "eval": t.evaluation.model_dump(),
                      "fillers": agent.count_fillers(answer), "words": len(answer.split()), "t_q": S.cur_ts, "t_a": now()})
    if t.next is None or last:
        finish()
    S.cur, S.cur_ts, S.n = t.next.model_dump(), now(), S.n + 1
    st.rerun()


def interview():
    cfg = S.cfg
    remaining = int(S.end_at - time.time())
    top = st.columns([4, 1])
    top[0].markdown(f"**{cfg['name']}** · {cfg['role']} · {cfg['difficulty']} · question {S.n + 1}")
    if top[1].button("End interview"):
        finish()
    if remaining <= 0:
        if S.history:
            finish()
        S.stage = "setup"; st.rerun()
    left, right = st.columns([1, 1.15], gap="large")
    with left:
        components.html(ui.robot_html(S.cur["question"], S.end_at), height=400)
        n = S.n
        audio = st.audio_input("🎙 Tap to record your answer, tap again to stop", key=f"aud{n}")
        if audio is not None:
            data = audio.getvalue(); h = hashlib.md5(data).hexdigest()
            if S.get(f"h{n}") != h:
                try:
                    with st.spinner("Transcribing your voice..."):
                        S[f"ans{n}"] = llm.transcribe(data)
                except Exception as exc:
                    st.error(f"Transcription failed: {exc}")
                S[f"h{n}"] = h
        answer = st.text_area("Your answer (the voice transcript appears here, edit if needed)", key=f"ans{n}", height=130)
        if st.button("Submit answer", type="primary", disabled=not answer.strip()):
            submit(answer.strip(), remaining)
    with right:
        st.markdown("#### Live transcript")
        with st.container(height=330, border=True):
            for h in S.history:
                with st.chat_message("assistant", avatar="🤖"):
                    st.caption(h["t_q"]); st.write(h["q"])
                with st.chat_message("user"):
                    st.caption(h["t_a"]); st.write(h["answer"])
            with st.chat_message("assistant", avatar="🤖"):
                st.caption(S.cur_ts); st.write(S.cur["question"])
        if S.history:
            e = S.history[-1]["eval"]
            st.markdown("#### Coach feedback on your last answer")
            st.markdown("**Technical weak areas:** " + (ui.pills(e["weak_topics"]) or "none spotted"), unsafe_allow_html=True)
            st.write(e["how_to_improve"])
            if e["study"]:
                st.caption("Study: " + "; ".join(e["study"]))


def report_view():
    if not S.get("history"):
        st.info("No answers were recorded."); 
        if st.button("Back to setup"):
            S.stage = "setup"; st.rerun()
        return
    if S.get("report") is None:
        with st.spinner("Building your report..."):
            S.report = report.build(S.cfg, S.profile, S.history); S.pdf = report.pdf_bytes(S.report)
    R, F = S.report, S.report["final"]
    st.markdown(f"## {R['name']} · {R['role']}  <span class='verdict'>{R['verdict']}</span>", unsafe_allow_html=True)
    for c, (l, k) in zip(st.columns(4), [("Overall", "overall"), ("Communication", "communication"), ("Technical", "technical"), ("Behavior", "behavior")]):
        c.metric(l, f"{R[k]}/100")
    st.bar_chart(pd.DataFrame({"score": [R["overall"], R["communication"], R["technical"], R["behavior"]]}, index=["Overall", "Communication", "Technical", "Behavior"]))
    d1, d2 = st.columns(2)
    d1.download_button("⬇ Download PDF report", S.pdf, file_name=f"IntervuAI-{R['name'].replace(' ', '-')}.pdf", mime="application/pdf", type="primary")
    if d2.button("Practice again"):
        S.stage = "setup"; st.rerun()
    t1, t2, t3, t4, t5 = st.tabs(["Summary", "Technical gaps", "Communication", "Questions", "Roadmap"])
    with t1:
        st.write(F["summary"]); st.markdown("**Recruiter recommendation**"); st.write(F["recruiter_recommendation"])
        a, b = st.columns(2)
        a.markdown("**Resume strengths**"); [a.write("• " + x) for x in F["resume_strengths"]]
        b.markdown("**Resume weaknesses**"); [b.write("• " + x) for x in F["resume_weaknesses"]]
        st.markdown("**Confidence insights**"); st.write(F["confidence_insights"])
    with t2:
        if not R["topics"]:
            st.success("No clear technical gaps were detected.")
        for t, v in R["topics"].items():
            with st.expander(f"{t}  ·  {v['count']} question(s)", expanded=True):
                st.write(v["improve"])
                if v["study"]: st.caption("Study: " + "; ".join(v["study"]))
        if F["learning_priority"]:
            st.markdown("**Learning priority:** " + " → ".join(F["learning_priority"]))
    with t3:
        for tip in R["tips"]: st.write("• " + tip)
        for g in R["grammar"] + R["vocab"]: st.write(f"Instead of “{g['said']}” say “{g['better']}”")
    with t4:
        for i, h in enumerate(S.history, 1):
            e = h["eval"]
            with st.expander(f"Q{i}. {h['q']}"):
                st.caption(f"{h['category']} · {h['words']} words · {h['fillers']} filler words")
                st.write("**Your answer:** " + h["answer"])
                st.markdown("**Weak areas:** " + (ui.pills(e["weak_topics"]) or "none"), unsafe_allow_html=True)
                st.write("**How to improve:** " + e["how_to_improve"])
                if e["star_gaps"]: st.write("**STAR gaps:** " + ", ".join(e["star_gaps"]))
                st.write("**Better answer:** " + e["better_answer"])
    with t5:
        for w in F["roadmap"]:
            st.markdown(f"**{w['week']} - {w['focus']}**"); [st.write("• " + x) for x in w["tasks"]]


{"landing": landing, "setup": setup, "interview": interview, "report": report_view}[S.stage]()
