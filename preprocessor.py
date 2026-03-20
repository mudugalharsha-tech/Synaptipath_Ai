"""
app/engines/preprocessor.py
Stage 1 & 2 — Text Preprocessing Engine

Responsibilities:
  - Normalise encoding and whitespace
  - Strip noise lines (headers, footers, page numbers, garbage)
  - Preserve meaningful text for downstream NLP
"""

from __future__ import annotations
import re
import unicodedata
from dataclasses import dataclass, field


# ── Noise patterns ────────────────────────────────────────────────────────────
_NOISE_PATTERNS = [
    re.compile(r"^\s*\d{1,3}\s*$"),               # bare page numbers
    re.compile(r"^-?\s*\d+\s*-?$"),               # "- 3 -"
    re.compile(r"^page\s+\d+(\s+of\s+\d+)?$", re.I),
    re.compile(r"^(confidential|private|draft|internal use only)$", re.I),
    re.compile(r"^(resume|curriculum vitae|cv)$", re.I),
    re.compile(r"^www\.[^\s]+$", re.I),
    re.compile(r"^https?://[^\s]+$", re.I),
    re.compile(r"^[©®™]\s*\d{4}"),
    re.compile(r"^\s*[\|•·▪▸◆◇○●]\s*$"),
    re.compile(r"^(.)\1{4,}$"),                    # "----------" or "========"
    re.compile(r"^\s*[_\-=]{3,}\s*$"),
    re.compile(r"^(all rights reserved|printed|produced by|powered by)", re.I),
    re.compile(r"^\s*[\d]{1,2}[/\-][\d]{1,2}[/\-]?[\d]{0,4}\s*$"),
]

_MIN_LETTER_RATIO = 0.28   # lines with <28% letters are noise
_MIN_LINE_LEN     = 2


def _is_noise(line: str) -> bool:
    t = line.strip()
    if len(t) < _MIN_LINE_LEN:
        return True
    if len(t) < 4 and re.match(r"^[\d\W]+$", t):
        return True
    for pat in _NOISE_PATTERNS:
        if pat.match(t):
            return True
    letters = len(re.findall(r"[a-zA-Z]", t))
    if len(t) > 6 and letters / len(t) < _MIN_LETTER_RATIO:
        return True
    return False


@dataclass
class PreprocessResult:
    clean: str
    raw_line_count: int
    clean_line_count: int
    noise_removed: int
    tokens: list[str] = field(default_factory=list)


class TextPreprocessor:
    """
    Cleans raw resume / JD text in two passes:
      Pass 1 – flag repeated lines (headers/footers appear on multiple pages)
      Pass 2 – apply noise rules and yield clean lines
    """

    def preprocess(self, raw: str) -> PreprocessResult:
        lines = raw.split("\n")
        raw_count = len([l for l in lines if l.strip()])

        # Build frequency map — lines appearing ≥3 times are likely headers/footers
        freq: dict[str, int] = {}
        for l in lines:
            t = l.strip()
            if t:
                freq[t] = freq.get(t, 0) + 1
        repeated = {t for t, c in freq.items() if c >= 3 and len(t) < 120}

        kept: list[str] = []
        removed_count = 0
        blank_streak = 0

        for line in lines:
            t = line.strip()
            if not t:
                blank_streak += 1
                if blank_streak <= 2:
                    kept.append("")
                continue
            blank_streak = 0

            if t in repeated:
                removed_count += 1
                continue
            if _is_noise(t):
                removed_count += 1
                continue
            kept.append(line)

        clean_text = "\n".join(kept)
        # collapse excessive blank lines
        clean_text = re.sub(r"\n{3,}", "\n\n", clean_text).strip()
        # normalise unicode
        clean_text = unicodedata.normalize("NFKD", clean_text)
        # collapse internal spaces
        clean_text = re.sub(r"[ \t]{2,}", " ", clean_text)

        tokens = self._tokenise(clean_text)
        clean_count = len([l for l in kept if l.strip()])

        return PreprocessResult(
            clean=clean_text,
            raw_line_count=raw_count,
            clean_line_count=clean_count,
            noise_removed=removed_count,
            tokens=tokens,
        )

    # ── helpers ───────────────────────────────────────────────────────────────

    def _tokenise(self, text: str) -> list[str]:
        """
        Simple whitespace + punctuation tokeniser.
        Keeps hyphenated terms (e.g. 'full-stack') and dots (e.g. 'React.js').
        """
        # lower for matching
        lower = text.lower()
        # extract alphanum tokens, dots, hyphens
        tokens = re.findall(r"[a-z0-9][a-z0-9.\-/+#]*[a-z0-9]|[a-z0-9]", lower)
        return tokens

    def extract_sections(self, text: str) -> dict[str, str]:
        """
        Heuristic section parser — splits text into resume sections.
        Returns a dict: {"skills": ..., "experience": ..., "education": ...}
        """
        section_headers = {
            "skills": re.compile(
                r"^(skills?|technical skills?|core competencies|technologies|tools|expertise)\s*:?\s*$",
                re.I | re.M,
            ),
            "experience": re.compile(
                r"^(experience|work experience|employment|professional experience|career history)\s*:?\s*$",
                re.I | re.M,
            ),
            "education": re.compile(
                r"^(education|academic|qualifications?|degrees?)\s*:?\s*$",
                re.I | re.M,
            ),
            "projects": re.compile(
                r"^(projects?|personal projects?|portfolio|open.?source)\s*:?\s*$",
                re.I | re.M,
            ),
            "certifications": re.compile(
                r"^(certifications?|certificates?|licen[cs]es?|credentials?)\s*:?\s*$",
                re.I | re.M,
            ),
        }
        lines = text.split("\n")
        sections: dict[str, list[str]] = {k: [] for k in section_headers}
        sections["other"] = []
        current = "other"

        for line in lines:
            matched = False
            for sec, pat in section_headers.items():
                if pat.match(line.strip()):
                    current = sec
                    matched = True
                    break
            if not matched:
                sections[current].append(line)

        return {k: "\n".join(v).strip() for k, v in sections.items()}
