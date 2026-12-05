"""Strongly typed models for every LLM response."""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


class ResumeProfile(BaseModel):
    projects: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    certificates: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    weak_areas: list[str] = Field(default_factory=list)
    summary: str = ""


class Scores(BaseModel):
    communication: float = 0
    technical: float = 0  # 0 means "not a technical question"
    behavior: float = 0


class Fix(BaseModel):
    said: str = ""
    better: str = ""


class AnswerEval(BaseModel):
    scores: Scores = Field(default_factory=Scores)
    sub: dict[str, dict[str, Optional[float]]] = Field(default_factory=dict)
    weak_topics: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    how_to_improve: str = ""
    study: list[str] = Field(default_factory=list)
    grammar_fixes: list[Fix] = Field(default_factory=list)
    vocabulary_upgrades: list[Fix] = Field(default_factory=list)
    star_gaps: list[str] = Field(default_factory=list)
    better_answer: str = ""


class NextQ(BaseModel):
    category: str = "General"
    question: str


class Turn(BaseModel):
    evaluation: AnswerEval
    next: Optional[NextQ] = None


class RoadmapWeek(BaseModel):
    week: str
    focus: str
    tasks: list[str] = Field(default_factory=list)


class FinalSummary(BaseModel):
    summary: str = ""
    recruiter_recommendation: str = ""
    resume_strengths: list[str] = Field(default_factory=list)
    resume_weaknesses: list[str] = Field(default_factory=list)
    learning_priority: list[str] = Field(default_factory=list)
    confidence_insights: str = ""
    roadmap: list[RoadmapWeek] = Field(default_factory=list)
