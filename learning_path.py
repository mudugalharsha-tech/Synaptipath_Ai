"""
app/engines/learning_path.py
Stage 8 & 9 — Adaptive Learning Path Generator + Resume Scoring Engine

Rules:
  - Skip matched skills
  - Upgrade partial skills starting from the candidate's current level
  - Teach missing skills from scratch (respecting dependency order)
  - Cap at 9 steps (most impactful first)
  - Each step has: task, mini-tasks, checkpoint, estimated time
"""

from __future__ import annotations
from typing import Any

from skill_kb import SKILLS
from gap_analyzer import GapResult, DependencyGraph, level_rank


# ── Mini-task templates ────────────────────────────────────────────────────────
_MINI_TASKS_TEMPLATE = [
    "Read the official documentation and core concepts",
    "Complete 2–3 guided tutorials or interactive exercises",
    "Build the capstone project below with clean, commented code",
    "Peer-review your code or share on GitHub for feedback",
]


def _checkpoint(skill: str) -> str:
    return (
        f"20-question quiz on {skill} concepts — "
        f"Score ≥70% to continue · Score ≥90% to fast-track the next step"
    )


# ─────────────────────────────────────────────────────────────────────────────

class LearningPathGenerator:
    """
    Produces an ordered list of learning steps from the gap analysis results.
    """

    def __init__(self):
        self._dep_graph = DependencyGraph()

    def generate(
        self,
        gap_result: GapResult,
        resume_skills: dict,
        max_steps: int = 9,
    ) -> list[dict[str, Any]]:

        known = {s["skill"] for s in gap_result.matched}

        # Combine partials + missing, sort by priority (desc)
        candidates: list[dict] = []

        for p in gap_result.partial:
            candidates.append({**p, "type": "upgrade"})

        for m in gap_result.missing:
            candidates.append({**m, "type": "missing"})

        candidates.sort(key=lambda x: x["priority"], reverse=True)
        candidates = candidates[:max_steps]

        # Resolve dependency order within the candidate set
        candidate_names = [c["skill"] for c in candidates]
        ordered_names   = self._dep_graph.resolve_order(candidate_names)

        # Re-map candidates by name for quick lookup
        cand_map = {c["skill"]: c for c in candidates}

        steps: list[dict[str, Any]] = []
        for i, name in enumerate(ordered_names):
            cand = cand_map.get(name)
            if not cand:
                continue

            db = SKILLS.get(name, {})
            target_level = cand.get("level") or cand.get("to") or "Intermediate"

            # How many weeks?
            times = db.get("times", {"Intermediate": 3})
            weeks = times.get(target_level) or list(times.values())[-1]

            # If upgrade: only count the delta weeks (not full beginner course)
            if cand["type"] == "upgrade":
                from_level = cand.get("from", "Beginner")
                delta = level_rank(target_level) - level_rank(from_level)
                weeks = max(1, weeks - max(0, (3 - delta)))

            # Capstone task
            tasks_db = db.get("tasks", {})
            task = tasks_db.get(target_level) or list(tasks_db.values())[-1] if tasks_db else f"Build a portfolio project demonstrating {name}"

            # Prerequisites not already known
            prereqs = self._dep_graph.get_missing_prereqs(name, known)

            # Build reason string
            if cand["type"] == "upgrade":
                reason = (
                    f"You have <strong>{name}</strong> at <strong>{cand['from']}</strong> level. "
                    f"This role requires <strong>{cand['to']}</strong>. "
                    f"A targeted upgrade — you already have the foundation."
                )
            else:
                p = cand["priority"]
                urgency = "critical for this role" if p >= 4 else "good to have"
                reason = (
                    f"<strong>{name.title()}</strong> is not on your resume but the JD "
                    f"requires it at <strong>{target_level}</strong> level. "
                    f"Priority {p}/5 — {urgency}."
                )

            steps.append({
                "step": i + 1,
                "skill": name.title(),
                "level": target_level,
                "priority": cand["priority"],
                "type": cand["type"],
                "reason": reason,
                "estimated_time": f"{weeks} week{'s' if weeks != 1 else ''}",
                "weeks": weeks,
                "task": task,
                "mini_tasks": _MINI_TASKS_TEMPLATE.copy(),
                "checkpoint": _checkpoint(name),
                "dependencies": [d.title() for d in prereqs],
            })

            # Mark as known so downstream steps don't re-add as prereq
            known.add(name)

        # Re-number after dependency reorder
        for i, step in enumerate(steps):
            step["step"] = i + 1

        return steps


# ─────────────────────────────────────────────────────────────────────────────

class ResumeScoringEngine:
    """
    Calculates an overall resume-vs-JD fit score (0 – 100).

    Breakdown:
      - Skill coverage    40 pts (% of required JD skills present at any level)
      - Level alignment   30 pts (% of present skills meeting required level)
      - Skill depth       20 pts (bonus for Advanced skills in the candidate)
      - Experience bonus  10 pts (years-of-experience heuristic)
    """

    def score(
        self,
        gap_result: GapResult,
        experience_str: str,
    ) -> int:
        total_jd = len(gap_result.matched) + len(gap_result.partial) + len(gap_result.missing)
        if total_jd == 0:
            return 50  # can't evaluate — return neutral

        # Skill coverage
        present = len([m for m in gap_result.matched if not m.get("bonus")]) + len(gap_result.partial)
        coverage = present / total_jd * 40

        # Level alignment (how many present skills fully meet requirement)
        matched_count = len([m for m in gap_result.matched if not m.get("bonus")])
        level_align = matched_count / total_jd * 30

        # Depth bonus
        advanced_count = sum(
            1 for m in gap_result.matched
            if m.get("level") == "Advanced" and not m.get("bonus")
        )
        depth = min(20, advanced_count * 4)

        # Experience
        exp_bonus = self._exp_score(experience_str)

        raw = coverage + level_align + depth + exp_bonus
        return max(10, min(100, int(raw)))

    def _exp_score(self, exp: str) -> int:
        import re
        m = re.search(r"(\d+)", exp)
        if not m:
            return 5
        years = int(m.group(1))
        if years >= 8:
            return 10
        if years >= 5:
            return 8
        if years >= 3:
            return 6
        if years >= 1:
            return 4
        return 2
