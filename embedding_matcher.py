"""
app/engines/embedding_matcher.py
Stage 5 — Embedding-Based Skill Matcher

Uses sentence-transformers (all-MiniLM-L6-v2) to catch semantically similar
skills that the dictionary might miss:
  "Frontend Development" ≈ "React"
  "Database Engineering" ≈ "PostgreSQL"

Falls back to a simple TF-IDF style character n-gram similarity if
sentence-transformers is not installed (keeps the system fully offline).
"""

from __future__ import annotations
import re
import math
from typing import Optional

from skill_kb import SKILLS, SKILL_DESCRIPTIONS


# ── Similarity threshold for embedding matcher ────────────────────────────────
_EMBED_THRESHOLD  = 0.70   # cosine similarity
_NGRAM_THRESHOLD  = 0.45   # lower bar for the fallback n-gram matcher


class EmbeddingMatcher:
    """
    Singleton-style — call `build_index()` once, then `find_similar()` repeatedly.
    """

    def __init__(self):
        self._model   = None
        self._embeddings: Optional[dict] = None   # canonical → np.ndarray
        self._ready   = False
        self._use_embed = False

    def build_index(self) -> None:
        """Load model + pre-compute skill embeddings. Called once at startup."""
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore
            import numpy as np  # type: ignore

            self._model = SentenceTransformer("all-MiniLM-L6-v2")
            descriptions = list(SKILL_DESCRIPTIONS.values())
            keys = list(SKILL_DESCRIPTIONS.keys())

            vecs = self._model.encode(descriptions, normalize_embeddings=True)
            self._embeddings = {k: vecs[i] for i, k in enumerate(keys)}
            self._use_embed = True

        except Exception:
            # sentence-transformers not available — n-gram fallback
            self._use_embed = False

        self._ready = True

    # ─────────────────────────────────────────────────────────────────────────

    def find_similar(
        self,
        phrase: str,
        already_found: set[str],
        top_k: int = 3,
    ) -> list[tuple[str, float]]:
        """
        Given a free-text phrase, return up to `top_k` canonical skill names
        with similarity scores, excluding skills already found.
        """
        if not self._ready:
            self.build_index()

        if self._use_embed:
            return self._embed_search(phrase, already_found, top_k)
        return self._ngram_search(phrase, already_found, top_k)

    # ── Embedding search (sentence-transformers) ──────────────────────────────

    def _embed_search(
        self, phrase: str, already_found: set[str], top_k: int
    ) -> list[tuple[str, float]]:
        import numpy as np  # type: ignore

        q_vec = self._model.encode([phrase], normalize_embeddings=True)[0]
        scores: list[tuple[str, float]] = []
        for canonical, vec in self._embeddings.items():
            if canonical in already_found:
                continue
            sim = float(np.dot(q_vec, vec))
            if sim >= _EMBED_THRESHOLD:
                scores.append((canonical, round(sim, 3)))
        return sorted(scores, key=lambda x: x[1], reverse=True)[:top_k]

    # ── N-gram fallback (no external model needed) ────────────────────────────

    def _ngram_search(
        self, phrase: str, already_found: set[str], top_k: int
    ) -> list[tuple[str, float]]:
        p_ngrams = _char_ngrams(phrase.lower(), n=3)
        scores: list[tuple[str, float]] = []
        for canonical, desc in SKILL_DESCRIPTIONS.items():
            if canonical in already_found:
                continue
            d_ngrams = _char_ngrams(desc.lower(), n=3)
            sim = _jaccard(p_ngrams, d_ngrams)
            if sim >= _NGRAM_THRESHOLD:
                scores.append((canonical, round(sim, 3)))
        return sorted(scores, key=lambda x: x[1], reverse=True)[:top_k]


# ── Utility: character n-grams & Jaccard similarity ──────────────────────────

def _char_ngrams(text: str, n: int = 3) -> set[str]:
    text = re.sub(r"\s+", " ", text)
    return {text[i : i + n] for i in range(len(text) - n + 1)}


def _jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)
