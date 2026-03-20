"""
app/engines/gap_analyzer.py
Stage 6 & 7 — Skill Gap Analysis + Dependency Graph

Compares resume skills vs JD skills, classifies each as matched / partial / missing,
assigns priority scores, and resolves dependency ordering using a simple topological sort.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
import re

from skill_kb import SKILLS
from skill_extractor import ExtractedSkill


# ── Level ordering ────────────────────────────────────────────────────────────
_LEVEL_RANK = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}


def level_rank(level: str) -> int:
    return _LEVEL_RANK.get(level, 2)


# ── Priority scoring ──────────────────────────────────────────────────────────

def compute_priority(skill: str, jd_text: str, position_index: int, total: int) -> int:
    """
    Priority 5 (highest) → 1 (lowest)

    Factors:
      - Position in JD: earlier = more prominent = higher priority
      - Frequency: mentioned multiple times = higher priority
    """
    lower = jd_text.lower()
    # Count occurrences (cap at 5 for scoring)
    esc = re.escape(skill)
    freq = min(5, len(re.findall(r"(?<![a-z])" + esc + r"(?![a-z])", lower)))

    # Position score: skills mentioned in first 25% of JD get +2
    position_score = 2 if (position_index / max(1, total)) < 0.25 else (
        1 if (position_index / max(1, total)) < 0.55 else 0
    )

    raw = freq + position_score
    return max(1, min(5, raw))


# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class GapResult:
    matched: list[dict]  = field(default_factory=list)
    partial: list[dict]  = field(default_factory=list)
    missing: list[dict]  = field(default_factory=list)


class GapAnalyzer:
    """
    Compares two skill lists and produces a structured gap report.
    """

    def analyze(
        self,
        resume_skills: dict[str, ExtractedSkill],
        jd_skills: dict[str, ExtractedSkill],
        jd_text: str,
    ) -> GapResult:
        jd_keys = list(jd_skills.keys())
        result = GapResult()

        for idx, skill_name in enumerate(jd_keys):
            jd_skill  = jd_skills[skill_name]
            jd_level  = jd_skill.level
            priority  = compute_priority(skill_name, jd_text, idx, len(jd_keys))

            if skill_name in resume_skills:
                resume_level = resume_skills[skill_name].level
                if level_rank(resume_level) >= level_rank(jd_level):
                    # Candidate meets or exceeds the requirement
                    result.matched.append({
                        "skill": skill_name,
                        "level": resume_level,
                        "bonus": False,
                    })
                else:
                    # Has the skill but at a lower level → upgrade needed
                    result.partial.append({
                        "skill": skill_name,
                        "from": resume_level,
                        "to": jd_level,
                        "gap": f"{resume_level} → {jd_level}",
                        "priority": min(5, priority + 1),  # slight bump for upgrades
                    })
            else:
                result.missing.append({
                    "skill": skill_name,
                    "level": jd_level,
                    "priority": priority,
                })

        # Skills in resume but not in JD → bonus skills
        for skill_name, s in resume_skills.items():
            if skill_name not in jd_skills:
                result.matched.append({
                    "skill": skill_name,
                    "level": s.level,
                    "bonus": True,
                })

        return result


# ─────────────────────────────────────────────────────────────────────────────

class DependencyGraph:
    """
    Builds a lightweight skill dependency graph from the knowledge base.

    Uses Kahn's algorithm (BFS topological sort) to produce a valid
    learning order — prerequisites come before the skills that need them.
    """

    def __init__(self):
        # adjacency list: skill → list of skills that depend on it
        self._deps: dict[str, list[str]] = {s: SKILLS[s]["deps"] for s in SKILLS}

    def resolve_order(self, skills_to_learn: list[str]) -> list[str]:
        """
        Given a list of skills to learn, return them in an order that
        respects prerequisites (prerequisites first).

        Skills whose prerequisites are NOT in `skills_to_learn` are assumed
        to already be known and are not re-inserted.
        """
        to_learn_set = set(skills_to_learn)

        # Build in-degree map restricted to our learning set
        in_degree: dict[str, int] = {s: 0 for s in skills_to_learn}
        graph: dict[str, list[str]] = {s: [] for s in skills_to_learn}

        for skill in skills_to_learn:
            for dep in self._deps.get(skill, []):
                if dep in to_learn_set:
                    # `dep` must come before `skill`
                    graph[dep].append(skill)
                    in_degree[skill] += 1

        # BFS (Kahn's)
        from collections import deque
        queue = deque([s for s in skills_to_learn if in_degree[s] == 0])
        ordered: list[str] = []

        while queue:
            node = queue.popleft()
            ordered.append(node)
            for neighbour in graph.get(node, []):
                in_degree[neighbour] -= 1
                if in_degree[neighbour] == 0:
                    queue.append(neighbour)

        # If cycle detected (shouldn't happen with our KB), append remainder
        for s in skills_to_learn:
            if s not in ordered:
                ordered.append(s)

        return ordered

    def get_missing_prereqs(
        self, skill: str, known_skills: set[str]
    ) -> list[str]:
        """Returns prerequisites of `skill` that are NOT in `known_skills`."""
        return [
            d for d in self._deps.get(skill, [])
            if d not in known_skills
        ]
