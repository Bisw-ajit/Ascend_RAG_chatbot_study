"""
API contract tests (TestSprite-style). Run with: pytest tests/ -v
Uses TEST_MODE so no LLM/vector store required.
"""
import os
import sys
from pathlib import Path

import pytest

# Backend root on path and TEST_MODE before importing app
backend_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_root))
os.environ["TEST_MODE"] = "1"

from fastapi.testclient import TestClient

from scripts.api_server import app

client = TestClient(app)


# ---------- Health & docs ----------
def test_root():
    r = client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert "status" in data
    assert data.get("status") == "online"
    assert "endpoints" in data


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "healthy"
    assert "vector_store_ready" in data
    assert "llm_ready" in data


def test_openapi_json():
    r = client.get("/openapi.json")
    assert r.status_code == 200
    data = r.json()
    assert "openapi" in data
    assert "paths" in data


# ---------- POST /query (expect 503 in TEST_MODE when RAG not loaded) ----------
def test_query_requires_body():
    r = client.post("/query", json={})
    # Validation error 422 or 503 depending on app
    assert r.status_code in (422, 503)


def test_query_valid_body():
    r = client.post(
        "/query",
        json={
            "query": "What is photosynthesis?",
            "grade": 6,
            "subject": "science",
            "language": "english",
        },
    )
    # In TEST_MODE RAG is None -> 503
    assert r.status_code in (200, 503)


# ---------- Insights (in-memory, no RAG) ----------
def test_insights_frequently_asked():
    r = client.get("/insights/frequently-asked")
    assert r.status_code == 200
    data = r.json()
    assert "frequently_asked_topics" in data


def test_insights_confusion_areas():
    r = client.get("/insights/confusion-areas")
    assert r.status_code == 200
    data = r.json()
    assert "confusion_areas" in data


def test_insights_mark_confusion():
    r = client.post(
        "/insights/mark-confusion",
        json={"topic": "Photosynthesis", "confusion_level": "medium"},
    )
    assert r.status_code == 200
    data = r.json()
    assert "message" in data or "topic" in data


def test_insights_history_requires_session_id():
    r = client.get("/insights/history")
    assert r.status_code == 422  # missing query param


def test_insights_history_with_session():
    r = client.get("/insights/history?session_id=test-session-123")
    assert r.status_code == 200
    data = r.json()
    assert "session_id" in data
    assert "turns" in data


# ---------- Quiz ----------
def test_quiz_generate_missing_body():
    r = client.post("/quiz/generate", json={})
    # 422 validation, 400 bad request, or 503 when LLM not loaded
    assert r.status_code in (422, 400, 503)


def test_quiz_generate_with_question_answer():
    r = client.post(
        "/quiz/generate",
        json={
            "question": "What is photosynthesis?",
            "answer": "Process by which plants make food using sunlight.",
            "grade": 6,
            "language": "english",
            "num_questions": 5,
        },
    )
    # 503 if LLM not loaded, 200 if loaded
    assert r.status_code in (200, 503)


# ---------- Materials ----------
def test_materials_list():
    r = client.get("/materials")
    assert r.status_code == 200
    data = r.json()
    assert "materials" in data
    assert "total_count" in data


# ---------- 404 ----------
def test_404():
    r = client.get("/nonexistent")
    assert r.status_code == 404
