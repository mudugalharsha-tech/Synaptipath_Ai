"""
app/engines/pipeline.py
SynaptiPath AI — Main Pipeline Orchestrator

Wires all 10 processing stages in sequence:
  1  Text Preprocessing
  2  Skill Extraction (resume)
  3  Skill Extraction (JD)
  4  Skill Level Detection        [done inside extractor]
  5  Embedding-Based Matching     [enhancement pass]
  6  Skill Gap Analysis
  7  Dependency Graph Resolution
  8  Adaptive Learning Path
  9  Resume Scoring
  10 Explainability + Assessment

Returns a plain dict that matches the AnalyzeResponse Pydantic model.
"""

from __future__ import annotations
import logging

from preprocessor    import TextPreprocessor
from skill_extractor import SkillExtractor
from embedding_matcher import EmbeddingMatcher
from gap_analyzer    import GapAnalyzer
from learning_path   import LearningPathGenerator, ResumeScoringEngine
from explainability  import ExplainabilityEngine

log = logging.getLogger("synaptipath.pipeline")


class SynaptiPathPipeline:
    """
    Instantiate once (loads models at __init__) then call run() per request.
    """

    def __init__(self):
        log.info("🔧 Initialising SynaptiPath pipeline...")
        self.preprocessor  = TextPreprocessor()
        self.extractor     = SkillExtractor(use_spacy=True)
        self.embed_matcher = EmbeddingMatcher()
        self.gap_analyzer  = GapAnalyzer()
        self.lp_generator  = LearningPathGenerator()
        self.scorer        = ResumeScoringEngine()
        self.explainer     = ExplainabilityEngine()

        # Pre-build embedding index in background (non-blocking for HTTP startup)
        try:
            self.embed_matcher.build_index()
            log.info("✅ Embedding index ready")
        except Exception as e:
            log.warning("⚠️  Embedding index build failed (%s) — n-gram fallback active", e)

        log.info("✅ Pipeline ready")

    # ─────────────────────────────────────────────────────────────────────────

    def run(self, resume_text: str, jd_text: str) -> dict:
        # ── Stage 1: Preprocess ───────────────────────────────────────────────
        log.debug("Stage 1 — preprocessing")
        resume_pre = self.preprocessor.preprocess(resume_text)
        jd_pre     = self.preprocessor.preprocess(jd_text)

        # ── Stage 2 & 3: Extract skills ───────────────────────────────────────
        log.debug("Stage 2-3 — skill extraction")
        resume_skills_list = self.extractor.extract(resume_pre.clean)
        jd_skills_list     = self.extractor.extract(jd_pre.clean)

        # Convert to dicts: canonical_name → ExtractedSkill
        resume_skills = {s.canonical: s for s in resume_skills_list}
        jd_skills     = {s.canonical: s for s in jd_skills_list}

        log.debug("Resume skills: %s", list(resume_skills.keys()))
        log.debug("JD skills: %s", list(jd_skills.keys()))

        # ── Stage 5: Embedding enhancement (optional) ─────────────────────────
        # For skills mentioned in JD but not caught by dictionary, try embedding
        self._embedding_enhance(jd_pre.clean, jd_skills)

        # ── Stage 6: Gap analysis ─────────────────────────────────────────────
        log.debug("Stage 6 — gap analysis")
        gap_result = self.gap_analyzer.analyze(resume_skills, jd_skills, jd_pre.clean)

        # ── Stage 7 + 8: Dependency graph + Learning path ─────────────────────
        log.debug("Stage 7-8 — learning path generation")
        learning_path = self.lp_generator.generate(gap_result, resume_skills)

        total_weeks = sum(s["weeks"] for s in learning_path)

        # ── Stage 9: Resume scoring ────────────────────────────────────────────
        experience   = self.extractor.extract_experience(resume_pre.clean)
        education    = self.extractor.extract_education(resume_pre.clean)
        resume_score = self.scorer.score(gap_result, experience)

        # ── Stage 10: Explainability ───────────────────────────────────────────
        log.debug("Stage 10 — explainability")
        trace = self.explainer.generate_trace(
            resume_skill_count=len(resume_skills),
            jd_skill_count=len(jd_skills),
            gap_result=gap_result,
            learning_steps=len(learning_path),
            total_weeks=total_weeks,
        )
        assessment_plan = self.explainer.generate_assessment_plan(learning_path)
        confidence      = self.explainer.compute_confidence(
            len(resume_skills), len(jd_skills), gap_result
        )
        feedback_logic  = self.explainer.feedback_logic()

        # ── Assemble final response ────────────────────────────────────────────
        return {
            "resume_analysis": {
                "skills": [
                    {
                        "name":       s.canonical.title(),
                        "level":      s.level,
                        "confidence": s.confidence,
                    }
                    for s in resume_skills_list
                ],
                "experience": experience,
                "education":  education,
                "score":      resume_score,
            },
            "skill_gap": {
                "matched": gap_result.matched,
                "partial": gap_result.partial,
                "missing": gap_result.missing,
            },
            "learning_path":  learning_path,
            "assessment_plan": assessment_plan,
            "feedback_logic": feedback_logic,
            "reasoning_trace": trace,
            "confidence_score": confidence,
            "total_weeks": total_weeks,
        }

    # ── private helper ────────────────────────────────────────────────────────

    def _embedding_enhance(self, jd_text: str, jd_skills: dict) -> None:
        """
        Try to discover JD skills not caught by the dictionary matcher using
        embedding similarity on noun phrases from the JD.
        """
        try:
            # Extract candidate phrases from JD (simple noun phrase heuristic)
            import re
            phrases = re.findall(
                r"\b([A-Z][a-z]+ (?:Development|Engineering|Architecture|Design|"
                r"Analytics|Management|Integration|Operations|Security))\b",
                jd_text,
            )
            already = set(jd_skills.keys())
            for phrase in set(phrases):
                hits = self.embed_matcher.find_similar(phrase, already, top_k=1)
                for canonical, score in hits:
                    if canonical not in jd_skills and score > 0.72:
                        # Synthesise a skill entry at Intermediate level
                        from .skill_extractor import ExtractedSkill
                        jd_skills[canonical] = ExtractedSkill(
                            canonical=canonical,
                            display=canonical.title(),
                            level="Intermediate",
                            confidence=round(score, 2),
                            source="embedding",
                            raw_match=phrase,
                        )
                        already.add(canonical)
        except Exception as e:
            log.debug("Embedding enhancement skipped: %s", e)
