"""
app/engines/explainability.py
Stage 10 — Explainability Engine + Assessment Plan Generator

Generates:
  - Human-readable reasoning trace
  - Assessment plan per skill
  - Adaptive feedback logic description
  - Overall confidence score
"""

from __future__ import annotations
from gap_analyzer import GapResult


_FEEDBACK_LOGIC = (
    "If you score below 70% on any checkpoint: the skill is broken into 3 focused "
    "sub-modules with an easier entry point and additional guided resources.\n"
    "If you score 70–89%: continue to the next step normally at standard pace.\n"
    "If you score 90%+: the next 1–2 steps are compressed — you advance faster."
)


class ExplainabilityEngine:
    """
    Produces transparent reasoning traces so candidates understand WHY the
    roadmap is structured the way it is.
    """

    def generate_trace(
        self,
        resume_skill_count: int,
        jd_skill_count: int,
        gap_result: GapResult,
        learning_steps: int,
        total_weeks: int,
    ) -> list[str]:
        matched_jd = len([m for m in gap_result.matched if not m.get("bonus")])
        bonus      = len([m for m in gap_result.matched if m.get("bonus")])
        partial    = len(gap_result.partial)
        missing    = len(gap_result.missing)

        return [
            f"Extracted {resume_skill_count} skill(s) from your resume",
            f"Extracted {jd_skill_count} required skill(s) from the job description",
            f"Matched: {matched_jd} · Upgrades needed: {partial} · Missing: {missing}"
            + (f" · Bonus skills you have: {bonus}" if bonus else ""),
            f"Generated {learning_steps} prioritised learning step(s) · "
            f"Total time: ~{total_weeks} week(s) (~{total_weeks // 4 or 1} month(s))",
            "Priority scores assigned by JD position + frequency · "
            "Dependency graph applied for correct learning order",
        ]

    def generate_assessment_plan(
        self,
        learning_path: list[dict],
    ) -> list[dict]:
        plan = []
        for step in learning_path:
            skill = step["skill"]
            plan.append({
                "skill": skill,
                "method": "Quiz + Project Review",
                "description": (
                    f"Complete a 20-question assessment on {skill} concepts. "
                    f"Capstone project reviewed against provided rubric. "
                    f"Score <70%: sub-module remediation. "
                    f"Score 90%+: next step is compressed."
                ),
            })
        return plan

    def compute_confidence(
        self,
        resume_skill_count: int,
        jd_skill_count: int,
        gap_result: GapResult,
    ) -> float:
        """
        Confidence is higher when:
          - We found many skills in the JD (more data = more reliable)
          - The candidate has a reasonable overlap (extreme cases are less predictable)
        """
        if jd_skill_count == 0:
            return 0.50

        # Base: scales with how many JD skills we successfully analysed
        base = min(0.60, 0.35 + 0.05 * min(5, jd_skill_count))

        # Bonus for having some matches (sanity signal)
        matched = len([m for m in gap_result.matched if not m.get("bonus")])
        overlap_ratio = matched / max(1, jd_skill_count)
        overlap_bonus = 0.20 * min(1.0, overlap_ratio * 2)

        # Cap
        score = min(0.97, base + overlap_bonus)
        return round(score, 2)

    def feedback_logic(self) -> str:
        return _FEEDBACK_LOGIC
