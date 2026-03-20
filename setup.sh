#!/usr/bin/env bash
# setup.sh — One-command setup for SynaptiPath AI backend
# Usage: bash setup.sh

set -e
echo ""
echo "╔══════════════════════════════════════════╗"
echo "║      SynaptiPath AI — Backend Setup      ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# 1. Virtual env
python3 -m venv .venv
source .venv/bin/activate

# 2. Core deps (always)
pip install --upgrade pip -q
pip install fastapi uvicorn[standard] pydantic python-multipart -q
echo "✅ FastAPI + Uvicorn installed"

# 3. spaCy (NLP)
pip install spacy -q
python -m spacy download en_core_web_sm -q
echo "✅ spaCy + en_core_web_sm model installed"

# 4. Sentence-transformers (optional — falls back if unavailable)
pip install sentence-transformers -q && echo "✅ Sentence-transformers installed" || echo "⚠️  Sentence-transformers skipped — n-gram fallback will be used"

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║           Setup Complete! 🚀             ║"
echo "╚══════════════════════════════════════════╝"
echo ""
echo "Start the server:"
echo "  source .venv/bin/activate"
echo "  uvicorn app.main:app --reload --port 8000"
echo ""
echo "Then open: http://localhost:8000"
echo ""
