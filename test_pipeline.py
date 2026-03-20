"""
tests/test_pipeline.py
Integration tests for the full SynaptiPath pipeline.
Run: pytest tests/ -v
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.engines.pipeline import SynaptiPathPipeline

SAMPLE_RESUME = """
Jane Doe
Senior Software Engineer | jane.doe@email.com | github.com/janedoe

EXPERIENCE
Senior Software Engineer — TechCorp (2020 – 2024)
  - Built Python microservices with FastAPI deployed on AWS Lambda
  - Designed PostgreSQL schemas with advanced indexing strategies
  - Led migration of monolith to Docker + Kubernetes architecture
  - Strong proficiency in React for internal tooling dashboards
  - Wrote extensive SQL for data reporting pipelines

Software Engineer — StartupX (2017 – 2020)
  - Developed Node.js REST APIs with MongoDB
  - Basic experience with machine learning (sklearn classifiers)
  - Used Git for all version control workflows
  - Collaborated in agile sprints using Jira

EDUCATION
B.Sc. Computer Science — MIT, 2017

SKILLS
Python, JavaScript, TypeScript, React, FastAPI, PostgreSQL, Docker, Kubernetes,
AWS, MongoDB, Redis, Git, SQL, Node.js, HTML, CSS, Agile, System Design
"""

SAMPLE_JD = """
Senior Full-Stack Engineer — NeuroScale AI

We are looking for a Senior Full-Stack Engineer to join our growing AI team.

REQUIREMENTS
- Advanced Python skills with production FastAPI or Django experience
- Strong TypeScript and React proficiency for our web platform
- Machine Learning knowledge — ideally with PyTorch or TensorFlow
- Experience with LLMs, RAG pipelines, and prompt engineering
- PostgreSQL advanced — window functions, query optimisation
- Kubernetes and Docker for production deployments
- AWS or GCP cloud infrastructure experience
- Microservices architecture and system design skills
- GraphQL API experience is a plus
- Deep Learning / NLP knowledge preferred
- Strong communication and leadership skills
- Agile / Scrum methodology experience
"""


@pytest.fixture(scope="module")
def pipeline():
    return SynaptiPathPipeline()


def test_pipeline_runs(pipeline):
    result = pipeline.run(SAMPLE_RESUME, SAMPLE_JD)
    assert isinstance(result, dict), "Result should be a dict"


def test_resume_analysis(pipeline):
    result = pipeline.run(SAMPLE_RESUME, SAMPLE_JD)
    ra = result["resume_analysis"]
    assert "skills" in ra
    assert "experience" in ra
    assert "education" in ra
    assert isinstance(ra["score"], int)
    assert 0 <= ra["score"] <= 100
    assert len(ra["skills"]) > 0, "Should extract at least one skill from the sample resume"


def test_skill_gap(pipeline):
    result = pipeline.run(SAMPLE_RESUME, SAMPLE_JD)
    sg = result["skill_gap"]
    assert "matched" in sg
    assert "partial" in sg
    assert "missing" in sg
    # Should find some matched skills (Python, Docker etc.) 
    assert len(sg["matched"]) > 0


def test_learning_path(pipeline):
    result = pipeline.run(SAMPLE_RESUME, SAMPLE_JD)
    lp = result["learning_path"]
    assert isinstance(lp, list)
    assert len(lp) > 0, "Should generate at least one learning step"

    step = lp[0]
    for key in ["step", "skill", "level", "reason", "estimated_time", "weeks", "task",
                "mini_tasks", "checkpoint", "priority", "type", "dependencies"]:
        assert key in step, f"Missing key: {key}"


def test_confidence_range(pipeline):
    result = pipeline.run(SAMPLE_RESUME, SAMPLE_JD)
    c = result["confidence_score"]
    assert 0.0 <= c <= 1.0


def test_reasoning_trace(pipeline):
    result = pipeline.run(SAMPLE_RESUME, SAMPLE_JD)
    assert len(result["reasoning_trace"]) >= 3


def test_total_weeks(pipeline):
    result = pipeline.run(SAMPLE_RESUME, SAMPLE_JD)
    computed = sum(s["weeks"] for s in result["learning_path"])
    assert result["total_weeks"] == computed


if __name__ == "__main__":
    p = SynaptiPathPipeline()
    import json
    result = p.run(SAMPLE_RESUME, SAMPLE_JD)
    print(json.dumps(result, indent=2, default=str))
