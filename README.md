# SynaptiPath AI — Full-Stack Resume Intelligence Engine

A production-grade skill gap analyzer with a **FastAPI Python backend** (NLP + embeddings) connected to a **beautiful Three.js frontend**.

---

## Architecture Overview

```
synaptipath/
├── app/
│   ├── main.py                  ← FastAPI app + CORS + static serving
│   ├── models/
│   │   └── schemas.py           ← Pydantic request/response models
│   └── engines/
│       ├── skill_kb.py          ← 60+ skill knowledge base + alias index
│       ├── preprocessor.py      ← Stage 1-2: Text cleaning + noise removal
│       ├── skill_extractor.py   ← Stage 2-4: Hybrid skill extraction + level detection
│       ├── embedding_matcher.py ← Stage 5: Sentence-transformer semantic matching
│       ├── gap_analyzer.py      ← Stage 6-7: Gap analysis + dependency graph (Kahn's)
│       ├── learning_path.py     ← Stage 8-9: Adaptive path + resume scoring
│       ├── explainability.py    ← Stage 10: Reasoning trace + assessment plan
│       └── pipeline.py          ← Orchestrator: wires all 10 stages
├── static/
│   └── index.html               ← Frontend (Three.js brain + GSAP + backend API)
├── tests/
│   └── test_pipeline.py         ← pytest integration tests
├── requirements.txt
├── setup.sh                     ← One-command setup
└── README.md
```

---

## Quick Start

### Option A — Automated setup (Linux/macOS)

```bash
cd synaptipath
bash setup.sh
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000** — the frontend is served directly by FastAPI.

---

### Option B — Manual setup

```bash
cd synaptipath

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn[standard] pydantic python-multipart

# NLP engine (recommended)
pip install spacy
python -m spacy download en_core_web_sm

# Semantic embeddings (optional — falls back to n-gram similarity)
pip install sentence-transformers

# Start server
uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000**

---

### Option C — Open frontend directly (dev mode)

If you want to open `static/index.html` directly in a browser (file:// protocol):

1. Start the backend: `uvicorn app.main:app --reload --port 8000`
2. Open `static/index.html` in your browser

The frontend auto-detects `localhost` and points to `http://localhost:8000`.

---

## API Reference

### `GET /health`

Liveness probe.

**Response:**
```json
{ "status": "ok", "engine": "SynaptiPath AI v1.0" }
```

---

### `POST /analyze`

Main analysis endpoint.

**Request body:**
```json
{
  "resume_text": "Jane Doe\nSenior Engineer...",
  "job_description_text": "We are looking for a Senior Engineer..."
}
```

**Response:**
```json
{
  "resume_analysis": {
    "skills": [{ "name": "Python", "level": "Advanced", "confidence": 0.95 }],
    "experience": "~7 years",
    "education": "Bachelor's degree",
    "score": 72
  },
  "skill_gap": {
    "matched": [{ "skill": "python", "level": "Advanced", "bonus": false }],
    "partial": [{ "skill": "typescript", "from": "Beginner", "to": "Intermediate", "gap": "Beginner → Intermediate", "priority": 4 }],
    "missing": [{ "skill": "kubernetes", "level": "Intermediate", "priority": 5 }]
  },
  "learning_path": [{
    "step": 1,
    "skill": "Kubernetes",
    "level": "Intermediate",
    "reason": "...",
    "estimated_time": "3 weeks",
    "weeks": 3,
    "task": "Deploy a containerised app...",
    "mini_tasks": ["Read docs...", "Complete tutorials..."],
    "checkpoint": "20-question quiz...",
    "priority": 5,
    "type": "missing",
    "dependencies": ["Docker"]
  }],
  "assessment_plan": [{ "skill": "Kubernetes", "method": "Quiz + Project Review", "description": "..." }],
  "feedback_logic": "Score below 70%...\nScore 70-89%...\nScore 90%+...",
  "reasoning_trace": ["Extracted 12 skills...", "Extracted 8 JD skills..."],
  "confidence_score": 0.78,
  "total_weeks": 14,
  "meta": { "elapsed_seconds": 0.23 }
}
```

---

### `GET /docs`

Auto-generated Swagger UI (FastAPI built-in).

### `GET /redoc`

ReDoc API documentation.

---

## Pipeline: 10 Processing Stages

| Stage | Module | Description |
|-------|--------|-------------|
| 1 | `preprocessor.py` | Unicode normalisation, noise line removal, repeated header/footer detection |
| 2 | `skill_extractor.py` | Dictionary alias matching (60+ skills, sorted longest-first) |
| 3 | `skill_extractor.py` | spaCy NER fallback for OOV terms |
| 4 | `skill_extractor.py` | Context-window level inference (±80 chars, keyword regex) |
| 5 | `embedding_matcher.py` | sentence-transformers all-MiniLM-L6-v2 semantic matching (n-gram fallback) |
| 6 | `gap_analyzer.py` | Resume vs JD comparison → matched / partial / missing |
| 7 | `gap_analyzer.py` | Kahn's topological sort on dependency graph |
| 8 | `learning_path.py` | Adaptive path generation (skip matched, upgrade partials, fill missing) |
| 9 | `learning_path.py` | Resume scoring (coverage + level alignment + depth + experience) |
| 10 | `explainability.py` | Reasoning trace, assessment plan, confidence score |

---

## Skill Knowledge Base

60+ canonical skills across 10 domains:

- **Languages**: Python, JavaScript, TypeScript, Java, C++, Rust, Go, Ruby, SQL
- **Frontend**: HTML, CSS, React, Next.js, Vue, Angular
- **Backend**: Node.js, FastAPI, Django, Spring Boot, GraphQL
- **Databases**: PostgreSQL, MongoDB, Redis
- **Cloud**: AWS, GCP, Azure
- **DevOps**: Docker, Kubernetes, CI/CD, Git
- **AI/ML**: Machine Learning, Deep Learning, NLP, Data Science, LLMs
- **Architecture**: System Design, Microservices
- **Business**: Agile, Project Management, Product Management, Marketing
- **Design**: UX Design, Tableau, Power BI, Excel
- **Security**: Cybersecurity, Blockchain

Each skill has: aliases, dependency prerequisites, time estimates per level, and capstone projects.

---

## Running Tests

```bash
source .venv/bin/activate
pip install pytest
pytest tests/ -v
```

Or run the example directly:

```bash
python tests/test_pipeline.py
```

---

## Dependency Fallbacks

| Component | Primary | Fallback |
|-----------|---------|----------|
| NLP extraction | spaCy en_core_web_sm | Dictionary-only mode |
| Semantic matching | sentence-transformers | Character n-gram Jaccard similarity |

The system is fully functional without any optional dependencies — spaCy and sentence-transformers improve accuracy but are not required.

---

## Frontend ↔ Backend Integration

The frontend (`static/index.html`) connects to the backend via a single `POST /analyze` request:

1. **PDF reading** is done client-side using PDF.js (no file upload to server)
2. Extracted clean text is sent as JSON to `POST /analyze`
3. The Python backend runs all 10 NLP stages
4. The structured JSON response renders the full visual roadmap

The backend status banner at the top of the Analyse section shows whether the connection is live.
