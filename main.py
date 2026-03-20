"""
SynaptiPath AI — Backend Entry Point
FastAPI application with CORS configured for local frontend serving.
"""

import os
import time
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from schemas import AnalyzeRequest, AnalyzeResponse
from pipeline import SynaptiPathPipeline

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("synaptipath")

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="SynaptiPath AI",
    description="Universal Resume Intelligence Engine — skill gap analysis & adaptive learning roadmap",
    version="1.0.0",
)

# ── CORS: allow the frontend (file:// or localhost) ───────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten to your domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Pipeline (singleton — loads models once at startup) ───────────────────────
pipeline = SynaptiPathPipeline()


# ─────────────────────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    """Liveness probe — returns 200 when server is ready."""
    return {"status": "ok", "engine": "SynaptiPath AI v1.0"}


# ─────────────────────────────────────────────────────────────────────────────
@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    """
    Main analysis endpoint.

    Accepts resume text + job description text, runs the full 10-stage pipeline,
    and returns a structured JSON roadmap.
    """
    if len(req.resume_text.strip()) < 30:
        raise HTTPException(400, "Resume text is too short — please provide more content.")
    if len(req.job_description_text.strip()) < 30:
        raise HTTPException(400, "Job description text is too short.")

    t0 = time.perf_counter()
    log.info("⚙️  Starting analysis — resume=%d chars, jd=%d chars",
             len(req.resume_text), len(req.job_description_text))

    result = pipeline.run(req.resume_text, req.job_description_text)

    elapsed = round(time.perf_counter() - t0, 2)
    log.info("✅ Analysis complete in %ss", elapsed)
    result["meta"] = {"elapsed_seconds": elapsed}
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Serve the static frontend — mount LAST so API routes take priority
# ─────────────────────────────────────────────────────────────────────────────
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    log.info("🌐  Frontend served from %s", STATIC_DIR)
