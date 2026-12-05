"""Interviewer agent: resume analysis, question generation, answer evaluation, final summary."""
from __future__ import annotations
import json, re
from . import llm
from .schemas import FinalSummary, NextQ, ResumeProfile, RoadmapWeek, Turn

FILLERS = re.compile(r"\b(um+|uh+|er|like|you know|basically|actually|kind of|sort of|i guess)\b", re.I)


def count_fillers(text: str) -> int:
    return len(FILLERS.findall(text))


def _persona(cfg: dict) -> str:
    return (
        f"You are Alex, a senior {cfg['role']} interviewer at a top tech company running a live "
        f"{cfg['difficulty']} voice interview with {cfg['name']}. Sound human: 1-3 short spoken sentences "
        "per question, no markdown or lists. Mix HR, behavioral (STAR), technical, project, scenario, "
        "problem-solving and leadership questions. Ground questions in the resume. Challenge vague or weak "
        "answers with a sharp follow-up. Never repeat a question already asked."
    )


def analyze_resume(text: str, role: str) -> ResumeProfile:
    return llm.ask(
        ResumeProfile,
        "Extract structured data from a resume. JSON keys: projects, technologies, languages, education, "
        "experience, achievements, certificates, soft_skills, weak_areas (gaps versus the target role), "
        "summary. Lists hold short strings.",
        f"Target role: {role}\n\nResume:\n{text[:9000]}",
    )


def opening(cfg: dict, profile: ResumeProfile) -> NextQ:
    return llm.ask(
        NextQ,
        _persona(cfg),
        f"Resume profile: {profile.model_dump_json()}\nGreet the candidate in one short sentence, then ask the "
        'first question (introduction or motivation, tailored to the resume). JSON: {"category":"HR","question":"..."}',
    )


EVAL_SPEC = """Evaluate the candidate's answer harshly but fairly. Return JSON:
{"evaluation":{
 "scores":{"communication":0-100,"technical":0-100 (use 0 if the question is not technical),"behavior":0-100},
 "sub":{"communication":{"grammar":n,"vocabulary":n,"fluency":n,"confidence":n,"professional_tone":n,"structure":n},
        "technical":{"accuracy":n,"depth":n,"concepts":n,"problem_solving":n,"real_world":n},
        "behavioral":{"leadership":n,"ownership":n,"collaboration":n,"growth":n,"star":n}},
 "weak_topics":["specific technical topics the candidate missed or was vague about, tied to THIS question"],
 "strengths":["..."],
 "how_to_improve":"2-3 concrete sentences on fixing the technical gaps",
 "study":["specific concepts or resources"],
 "grammar_fixes":[{"said":"...","better":"..."}],
 "vocabulary_upgrades":[{"said":"...","better":"..."}],
 "star_gaps":["missing Situation/Task/Action/Result parts"],
 "better_answer":"model answer under 90 words"},
 "next":{"category":"HR|Behavioral|Technical|Project|Scenario|Problem Solving|Leadership","question":"..."} or null}"""


def turn(cfg: dict, profile: ResumeProfile, history: list[dict], q: dict, answer: str, wrap_up: bool) -> Turn:
    past = [
        {"q": h["q"], "category": h["category"], "answer": h["answer"][:300], "weak": h["eval"]["weak_topics"]}
        for h in history[-8:]
    ]
    mode = (
        'This is the end of the interview: set "next" to null.'
        if wrap_up
        else 'Set "next" to the next question: a sharp follow-up if the answer was weak or vague, otherwise a new '
        "area not yet covered. Vary the category."
    )
    return llm.ask(
        Turn,
        _persona(cfg) + "\n" + EVAL_SPEC,
        f"Resume profile: {profile.model_dump_json()}\nPrevious turns: {json.dumps(past)}\n"
        f"Question ({q['category']}): {q['question']}\nCandidate answer: {answer}\n{mode}",
    )


def fallback_roadmap(topics: list[str]) -> list[RoadmapWeek]:
    focus = topics + ["Core fundamentals", "Data structures and algorithms", "Projects", "Mock interviews", "System design", "Behavioral stories"]
    return [RoadmapWeek(week=f"Week {i + 1}", focus=f, tasks=[f"Study {f} and write 3 short explanations out loud."]) for i, f in enumerate(focus[:6])]


def final_summary(cfg: dict, profile: ResumeProfile, history: list[dict], agg: dict) -> FinalSummary:
    digest = [{"q": h["q"], "weak": h["eval"]["weak_topics"], "scores": h["eval"]["scores"]} for h in history]
    try:
        return llm.ask(
            FinalSummary,
            "You are a recruiter writing the final report for a mock interview. JSON keys: summary, "
            "recruiter_recommendation, resume_strengths, resume_weaknesses, learning_priority (ordered list), "
            "confidence_insights, roadmap (6 items {week, focus, tasks[]} tailored to the weak topics).",
            f"Role: {cfg['role']}\nResume: {profile.model_dump_json()}\nScores: {json.dumps(agg['scores'])}\n"
            f"Weak topics: {list(agg['topics'])}\nTurns: {json.dumps(digest)[:6000]}",
        )
    except Exception:
        return FinalSummary(summary="Summary unavailable.", roadmap=fallback_roadmap(list(agg["topics"])[:4]))
