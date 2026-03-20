"""
app/engines/skill_extractor.py
Stage 2, 3 & 4 — Skill Extraction + Normalization + Level Detection

Hybrid approach:
  A) Dictionary lookup using canonical names + aliases (fast, deterministic)
  B) spaCy NER fallback for out-of-vocabulary terms
  C) Context-window level inference (Beginner / Intermediate / Advanced)
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Optional

from skill_kb import SKILLS, ALIAS_INDEX

# ── Level inference keywords ──────────────────────────────────────────────────
_BEGINNER_KW = re.compile(
    r"\b(beginner|basic|familiar|entry|exposure|some|elementary|learning|learning|"
    r"foundational|introduct|novice|studying|coursework)\b",
    re.I,
)
_ADVANCED_KW = re.compile(
    r"\b(advanced|senior|expert|deep|extensive|proficient|strong|lead|architect|"
    r"principal|staff|hands.on|production|industry|professional|extensive|mastery)\b",
    re.I,
)


@dataclass
class ExtractedSkill:
    canonical: str          # normalised name (key in SKILLS)
    display: str            # how to show it (title-cased)
    level: str              # Beginner | Intermediate | Advanced
    confidence: float       # 0.0 – 1.0
    source: str             # "alias" | "keyword" | "nlp"
    raw_match: str          # the surface form found in text


class SkillExtractor:
    """
    Extracts skills from plain text using a two-pass strategy.

    Pass 1 — sorted longest-first alias matching to avoid false subsets
             e.g. "machine learning" should not be split into "machine" + "learning"
    Pass 2 — (optional) spaCy NER for unknown noun chunks
    """

    def __init__(self, use_spacy: bool = True):
        self._nlp = None
        if use_spacy:
            try:
                import spacy  # noqa: F401
                # Try to load spaCy model — fall back gracefully if not installed
                self._nlp = spacy.load("en_core_web_sm")
            except Exception:
                pass  # spaCy not available — dictionary-only mode

        # Sort aliases longest-first to prevent shorter aliases masking longer ones
        self._sorted_aliases = sorted(ALIAS_INDEX.keys(), key=len, reverse=True)

    # ── PUBLIC ────────────────────────────────────────────────────────────────

    def extract(self, text: str) -> list[ExtractedSkill]:
        """Main entry point — extract all skills from `text`."""
        results: dict[str, ExtractedSkill] = {}

        # Pass 1 — dictionary + alias matching
        self._dict_match(text, results)

        # Pass 2 — spaCy NER (if available) for any remaining noun chunks
        if self._nlp:
            self._spacy_match(text, results)

        # Return sorted by confidence desc
        return sorted(results.values(), key=lambda s: s.confidence, reverse=True)

    # ── PRIVATE: Dictionary matching ─────────────────────────────────────────

    def _dict_match(self, text: str, results: dict[str, ExtractedSkill]) -> None:
        lower = text.lower()

        for alias in self._sorted_aliases:
            canonical = ALIAS_INDEX[alias]
            if canonical in results:
                continue  # already found this skill

            # Build word-boundary regex for the alias
            escaped = re.escape(alias)
            # Handle dot (.) in aliases like "react.js" as literal dot
            pattern = re.compile(
                r"(?<![a-z0-9])(" + escaped + r")(?![a-z0-9])", re.I
            )
            m = pattern.search(lower)
            if not m:
                continue

            # Extract context window (±80 chars) for level inference
            start = max(0, m.start() - 80)
            end = min(len(lower), m.end() + 80)
            ctx = lower[start:end]

            level = self._infer_level(ctx)
            confidence = 0.95 if alias == canonical else 0.88

            results[canonical] = ExtractedSkill(
                canonical=canonical,
                display=canonical.title(),
                level=level,
                confidence=confidence,
                source="alias",
                raw_match=m.group(0),
            )

    # ── PRIVATE: spaCy NER fallback ───────────────────────────────────────────

    def _spacy_match(self, text: str, results: dict[str, ExtractedSkill]) -> None:
        """
        Use spaCy to extract noun chunks that might be skills not in our dictionary.
        We then try an exact + fuzzy lookup against canonical skill names.
        """
        doc = self._nlp(text[:8000])  # cap to avoid slow processing
        for chunk in doc.noun_chunks:
            token = chunk.text.strip().lower()
            if len(token) < 3 or len(token) > 40:
                continue
            # Direct lookup
            if token in ALIAS_INDEX:
                canonical = ALIAS_INDEX[token]
                if canonical not in results:
                    ctx = text[max(0, chunk.start_char - 80):chunk.end_char + 80].lower()
                    level = self._infer_level(ctx)
                    results[canonical] = ExtractedSkill(
                        canonical=canonical,
                        display=canonical.title(),
                        level=level,
                        confidence=0.72,
                        source="nlp",
                        raw_match=chunk.text,
                    )

    # ── PRIVATE: Level inference ───────────────────────────────────────────────

    def _infer_level(self, context: str) -> str:
        if _BEGINNER_KW.search(context):
            return "Beginner"
        if _ADVANCED_KW.search(context):
            return "Advanced"
        return "Intermediate"

    # ── Experience / Education extraction ─────────────────────────────────────

    def extract_experience(self, text: str) -> str:
        """
        Heuristic: find the earliest 4-digit year to approximate total experience.
        """
        years = [int(y) for y in re.findall(r"\b(19[89]\d|20[0-2]\d)\b", text)]
        if not years:
            return "Unknown"
        span = 2025 - min(years)
        if span <= 0:
            return "< 1 year"
        if span == 1:
            return "~1 year"
        return f"~{span} years"

    def extract_education(self, text: str) -> str:
        """
        Keyword-based education level detection.
        """
        text_l = text.lower()
        if re.search(r"\b(phd|ph\.d|doctorate|doctor of)\b", text_l):
            return "PhD"
        if re.search(r"\b(master|m\.sc|msc|m\.eng|meng|mba|m\.s\.)\b", text_l):
            return "Master's degree"
        if re.search(r"\b(bachelor|b\.sc|bsc|b\.eng|beng|b\.s\.|b\.a\.|ba)\b", text_l):
            return "Bachelor's degree"
        if re.search(r"\b(diploma|associate|college)\b", text_l):
            return "Diploma / Associate"
        if re.search(r"\b(high school|secondary|gcse|a.level)\b", text_l):
            return "High School"
        return "Not detected"
