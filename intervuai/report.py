"""Score aggregation and the PDF report (ReportLab)."""
from __future__ import annotations
import io
from datetime import date
from xml.sax.saxutils import escape
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from . import agent


def _mean(xs: list[float]) -> int:
    xs = [x for x in xs if x]
    return round(sum(xs) / len(xs)) if xs else 0


def build(cfg: dict, profile, history: list[dict]) -> dict:
    ev = [h["eval"] for h in history]
    comm = _mean([e["scores"]["communication"] for e in ev])
    tech = _mean([e["scores"]["technical"] for e in ev])
    beh = _mean([e["scores"]["behavior"] for e in ev])
    parts = [(comm, .3), (tech, .4), (beh, .3)]
    parts = [(v, w) for v, w in parts if v]
    overall = round(sum(v * w for v, w in parts) / sum(w for _, w in parts)) if parts else 0
    verdict = "Highly Recommended" if overall >= 75 else "Ready" if overall >= 55 else "Needs Improvement"
    topics: dict[str, dict] = {}
    for e in ev:
        for t in e["weak_topics"]:
            d = topics.setdefault(t, {"count": 0, "improve": e["how_to_improve"], "study": e["study"]})
            d["count"] += 1
    topics = dict(sorted(topics.items(), key=lambda kv: -kv[1]["count"]))
    fillers = sum(h["fillers"] for h in history)
    words = sum(h["words"] for h in history)
    avg_words = round(words / len(history)) if history else 0
    tips = []
    if fillers > len(history) * 2:
        tips.append(f"You used {fillers} filler words. Pause silently instead of saying um or like.")
    if avg_words < 45:
        tips.append(f"Answers averaged {avg_words} words. Aim for 60-120 with a concrete example.")
    if avg_words > 170:
        tips.append("Answers ran long. Lead with the answer, then one example, then the result.")
    tips.append("Structure each answer as: answer first, one example, then the measurable result.")
    agg = {"scores": {"overall": overall, "communication": comm, "technical": tech, "behavior": beh}, "topics": topics}
    final = agent.final_summary(cfg, profile, history, agg)
    return {
        "name": cfg["name"], "role": cfg["role"], "difficulty": cfg["difficulty"], "date": date.today().strftime("%d %B %Y"),
        **agg["scores"], "verdict": verdict, "topics": topics, "fillers": fillers, "avg_words": avg_words, "tips": tips,
        "grammar": [f for e in ev for f in e["grammar_fixes"]][:8], "vocab": [f for e in ev for f in e["vocabulary_upgrades"]][:8],
        "final": final.model_dump(), "questions": history,
    }


def _clean(t) -> str:
    return escape(str(t).replace("\u2019", "'").encode("latin-1", "replace").decode("latin-1"))


def pdf_bytes(R: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm)
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=26, textColor=colors.white, alignment=0)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=colors.HexColor("#3b47c9"), spaceBefore=12)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=10, leading=14)
    small = ParagraphStyle("s", parent=body, fontSize=9, textColor=colors.HexColor("#555a70"))
    white = ParagraphStyle("w", parent=body, textColor=colors.white, fontSize=11)
    P = lambda t, s=body: Paragraph(_clean(t), s)
    cover = Table([[P("IntervuAI Interview Report", h1)], [P(f"{R['name']} | {R['role']} | {R['difficulty']} | {R['date']}", white)],
                   [P(f"Overall {R['overall']}/100 - {R['verdict']}", white)]], colWidths=[17 * cm])
    cover.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#0c1020")), ("LEFTPADDING", (0, 0), (-1, -1), 16), ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    d = Drawing(400, 150)
    bc = VerticalBarChart(); bc.x, bc.y, bc.width, bc.height = 40, 25, 330, 110
    bc.data = [[R["overall"], R["communication"], R["technical"], R["behavior"]]]
    bc.categoryAxis.categoryNames = ["Overall", "Communication", "Technical", "Behavior"]
    bc.valueAxis.valueMin, bc.valueAxis.valueMax, bc.valueAxis.valueStep = 0, 100, 25
    bc.bars[0].fillColor = colors.HexColor("#6572ff"); d.add(bc)
    F = R["final"]
    s = [cover, Spacer(1, 10), d, P("Summary", h2), P(F["summary"] or "-"), P("Recruiter recommendation", h2), P(F["recruiter_recommendation"] or "-"),
         P("Resume strengths", h2)] + [P("- " + x) for x in F["resume_strengths"]] + [P("Resume weaknesses", h2)] + [P("- " + x) for x in F["resume_weaknesses"]]
    s += [P("Technical weak areas and how to improve", h2)]
    s += [x for t, v in R["topics"].items() for x in (P(f"{t} ({v['count']}x)", ParagraphStyle("t", parent=body, fontName="Helvetica-Bold")), P(v["improve"], small))] or [P("None detected.")]
    s += [P("Communication improvements", h2)] + [P("- " + t) for t in R["tips"]]
    s += [P(f"Instead of '{g['said']}' say '{g['better']}'", small) for g in R["grammar"] + R["vocab"]]
    s += [P("Question-by-question", h2)]
    for i, h in enumerate(R["questions"], 1):
        e = h["eval"]
        s += [P(f"Q{i}. {h['q']}", ParagraphStyle("q", parent=body, fontName="Helvetica-Bold")), P("Your answer: " + h["answer"], small),
              P(f"Technical {round(e['scores']['technical'])} | Communication {round(e['scores']['communication'])} | Behavior {round(e['scores']['behavior'])} | {h['fillers']} filler words", small),
              P("Weak areas: " + (", ".join(e["weak_topics"]) or "none"), body), P("How to improve: " + e["how_to_improve"]), P("Better answer: " + e["better_answer"]), Spacer(1, 6)]
    s += [P("6-week roadmap", h2)] + [x for w in F["roadmap"] for x in (P(f"{w['week']}: {w['focus']}", ParagraphStyle("r", parent=body, fontName="Helvetica-Bold")), P("; ".join(w["tasks"]), small))]
    doc.build(s)
    return buf.getvalue()
