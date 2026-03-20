"""
app/models/schemas.py
Pydantic v2 models for API request + response validation.
"""

from __future__ import annotations
from typing import Any
from pydantic import BaseModel, Field


# ── REQUEST ───────────────────────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., description="Plain-text content of the candidate's resume")
    job_description_text: str = Field(..., description="Plain-text content of the job description")


# ── RESPONSE SUB-TYPES ────────────────────────────────────────────────────────

class SkillEntry(BaseModel):
    name: str
    level: str          # Beginner | Intermediate | Advanced
    confidence: float   # 0.0 – 1.0

class MatchedSkill(BaseModel):
    skill: str
    level: str
    bonus: bool = False  # True if skill exists in resume but NOT in JD

class PartialSkill(BaseModel):
    skill: str
    gap: str            # "Beginner → Advanced"
    from_: str = Field(alias="from")
    to: str
    priority: int

    class Config:
        populate_by_name = True

class MissingSkill(BaseModel):
    skill: str
    level: str
    priority: int

class SkillGap(BaseModel):
    matched: list[MatchedSkill]
    partial: list[PartialSkill]
    missing: list[MissingSkill]

class LearningStep(BaseModel):
    step: int
    skill: str
    level: str
    reason: str
    estimated_time: str
    weeks: int
    task: str
    mini_tasks: list[str]
    checkpoint: str
    priority: int
    type: str           # "upgrade" | "missing"
    dependencies: list[str]

class AssessmentPlan(BaseModel):
    skill: str
    method: str
    description: str

class ResumeAnalysis(BaseModel):
    skills: list[SkillEntry]
    experience: str
    education: str
    score: int          # 0 – 100


# ── FULL RESPONSE ─────────────────────────────────────────────────────────────

class AnalyzeResponse(BaseModel):
    resume_analysis: ResumeAnalysis
    skill_gap: SkillGap
    learning_path: list[LearningStep]
    assessment_plan: list[AssessmentPlan]
    feedback_logic: str
    reasoning_trace: list[str]
    confidence_score: float
    total_weeks: int
    meta: dict[str, Any] = {}
