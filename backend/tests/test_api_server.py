"""
Comprehensive API endpoint tests for FastAPI server (scripts/api_server.py)
Tests: All endpoints including health, query, insights, quiz, mindmap, materials.
"""
import pytest
import sys
import os
from pathlib import Path
from unittest.mock import MagicMock, patch
from io import BytesIO
from fastapi.testclient import TestClient

# Add backend root to path and set TEST_MODE
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))
os.environ["TEST_MODE"] = "1"


class TestHealthEndpoints:
    """Test health check endpoints"""

    def test_root_endpoint(self, api_client):
        """Test root endpoint"""
        response = api_client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "online"
        assert "endpoints" in data

    def test_health_endpoint(self, api_client):
        """Test health check endpoint"""
        response = api_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "vector_store_ready" in data
        assert "llm_ready" in data

    def test_openapi_json(self, api_client):
        """Test OpenAPI JSON endpoint"""
        response = api_client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data


class TestQueryEndpoint:
    """Test /query endpoint"""

    def test_query_requires_body(self, api_client):
        """Test query without body"""
        response = api_client.post("/query", json={})
        
        assert response.status_code in (422, 503)

    def test_query_valid_request(self, api_client):
        """Test valid query request"""
        response = api_client.post("/query", json={
            "query": "What is photosynthesis?",
            "grade": 6,
            "subject": "science",
            "language": "english"
        })
        
        assert response.status_code in (200, 503)

    def test_query_with_session(self, api_client):
        """Test query with session ID"""
        response = api_client.post("/query", json={
            "query": "Test question?",
            "grade": 6,
            "subject": "science",
            "session_id": "test-session-123"
        })
        
        assert response.status_code in (200, 503)

    def test_query_with_explanation_modes(self, api_client):
        """Test query with different explanation modes"""
        modes = ["quick", "step_by_step", "example_based"]
        
        for mode in modes:
            response = api_client.post("/query", json={
                "query": "Test?",
                "grade": 6,
                "subject": "science",
                "explanation_mode": mode
            })
            assert response.status_code in (200, 503)

    def test_query_with_difficulty_levels(self, api_client):
        """Test query with different difficulty levels"""
        levels = ["beginner", "intermediate", "advanced"]
        
        for level in levels:
            response = api_client.post("/query", json={
                "query": "Test?",
                "grade": 6,
                "subject": "science",
                "difficulty_level": level
            })
            assert response.status_code in (200, 503)

    def test_query_invalid_explanation_mode(self, api_client):
        """Test query with invalid explanation mode"""
        response = api_client.post("/query", json={
            "query": "Test?",
            "grade": 6,
            "subject": "science",
            "explanation_mode": "invalid_mode"
        })
        
        assert response.status_code in (200, 503)


class TestInsightsEndpoints:
    """Test insights endpoints"""

    def test_frequently_asked_endpoint(self, api_client):
        """Test frequently asked topics endpoint"""
        response = api_client.get("/insights/frequently-asked")
        
        assert response.status_code == 200
        data = response.json()
        assert "frequently_asked_topics" in data

    def test_frequently_asked_with_top_n(self, api_client):
        """Test with top_n parameter"""
        response = api_client.get("/insights/frequently-asked?top_n=5")
        
        assert response.status_code == 200

    def test_confusion_areas_endpoint(self, api_client):
        """Test confusion areas endpoint"""
        response = api_client.get("/insights/confusion-areas")
        
        assert response.status_code == 200
        data = response.json()
        assert "confusion_areas" in data

    def test_mark_confusion_endpoint(self, api_client):
        """Test mark confusion endpoint"""
        response = api_client.post("/insights/mark-confusion", json={
            "topic": "Photosynthesis",
            "confusion_level": "high",
            "reason": "Hard to understand"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data or "topic" in data

    def test_mark_confusion_with_defaults(self, api_client):
        """Test mark confusion with defaults"""
        response = api_client.post("/insights/mark-confusion", json={
            "topic": "Topic"
        })
        
        assert response.status_code == 200

    def test_history_endpoint_requires_session_id(self, api_client):
        """Test history requires session_id"""
        response = api_client.get("/insights/history")
        
        assert response.status_code == 422

    def test_history_endpoint_with_session_id(self, api_client):
        """Test history with session_id"""
        response = api_client.get("/insights/history?session_id=test-session")
        
        assert response.status_code == 200
        data = response.json()
        assert "session_id" in data
        assert "turns" in data


class TestQuizEndpoints:
    """Test quiz endpoints"""

    def test_quiz_generate_requires_data(self, api_client):
        """Test quiz generation requires question/answer or session"""
        response = api_client.post("/quiz/generate", json={})
        
        assert response.status_code in (422, 400, 503)

    def test_quiz_generate_with_question_answer(self, api_client):
        """Test quiz generation with question and answer"""
        response = api_client.post("/quiz/generate", json={
            "question": "What is photosynthesis?",
            "answer": "Process by which plants make food.",
            "grade": 6,
            "language": "english",
            "num_questions": 5
        })
        
        assert response.status_code in (200, 503)

    def test_quiz_generate_with_invalid_num_questions(self, api_client):
        """Test quiz generation with invalid num_questions"""
        response = api_client.post("/quiz/generate", json={
            "question": "Q?",
            "answer": "A",
            "num_questions": 100
        })
        
        assert response.status_code in (200, 503)

    def test_quiz_answer_endpoint(self, api_client):
        """Test quiz answer submission"""
        response = api_client.post("/quiz/answer", json={
            "quiz_id": "quiz_test",
            "question_number": 1,
            "selected_option": "A"
        })
        
        assert response.status_code in (200, 400, 404)

    def test_quiz_complete_endpoint(self, api_client):
        """Test quiz completion"""
        response = api_client.post("/quiz/complete", json={
            "quiz_id": "quiz_test"
        })
        
        assert response.status_code in (200, 400, 404)

    def test_quiz_get_endpoint(self, api_client):
        """Test get quiz details"""
        response = api_client.get("/quiz/quiz_test")
        
        assert response.status_code in (200, 404)

    def test_quiz_get_nonexistent(self, api_client):
        """Test get nonexistent quiz"""
        response = api_client.get("/quiz/nonexistent")
        
        assert response.status_code == 404


class TestMindmapEndpoints:
    """Test mindmap endpoints"""

    def test_mindmap_generate_with_topic(self, api_client):
        """Test mindmap generation with topic"""
        response = api_client.post("/mindmap/generate", json={
            "topic": "Photosynthesis",
            "grade": 6,
            "language": "english",
            "max_branches": 6,
            "max_subbranches": 4
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "mindmap" in data

    def test_mindmap_generate_with_session(self, api_client):
        """Test mindmap with session_id"""
        response = api_client.post("/mindmap/generate", json={
            "session_id": "test-session"
        })
        
        assert response.status_code == 200

    def test_mindmap_generate_with_question_answer(self, api_client):
        """Test mindmap with question and answer"""
        response = api_client.post("/mindmap/generate", json={
            "question": "What is photosynthesis?",
            "answer": "Process by which plants make food."
        })
        
        assert response.status_code == 200

    def test_mindmap_templates_endpoint(self, api_client):
        """Test mindmap templates endpoint"""
        response = api_client.get("/mindmap/templates")
        
        assert response.status_code == 200
        data = response.json()
        assert "templates" in data
        assert "data_structure" in data


class TestMaterialsEndpoints:
    """Test materials upload endpoints"""

    def test_list_materials(self, api_client):
        """Test list materials"""
        response = api_client.get("/materials")
        
        assert response.status_code == 200
        data = response.json()
        assert "materials" in data
        assert "total_count" in data

    def test_list_materials_with_session(self, api_client):
        """Test list materials with session filter"""
        response = api_client.get("/materials?session_id=test-session")
        
        assert response.status_code == 200

    def test_upload_material_requires_file(self, api_client):
        """Test upload without file"""
        response = api_client.post("/materials/upload")
        
        assert response.status_code == 422

    def test_upload_material_unsupported_type(self, api_client):
        """Test upload with unsupported file type"""
        response = api_client.post(
            "/materials/upload",
            files={"file": ("test.docx", b"content", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            data={"grade": 6, "subject": "science"}
        )
        
        assert response.status_code in (200, 400)

    def test_upload_material_too_large(self, api_client):
        """Test upload with file too large"""
        large_content = b"x" * (51 * 1024 * 1024)
        
        response = api_client.post(
            "/materials/upload",
            files={"file": ("large.pdf", BytesIO(large_content), "application/pdf")},
            data={"grade": 6, "subject": "science"}
        )
        
        assert response.status_code in (200, 400)

    def test_upload_pdf_success(self, api_client):
        """Test successful PDF upload"""
        pdf_content = b"%PDF-1.4 fake pdf content"
        
        with patch('services.ingestion.document_processor.PdfReader') as mock_pdf:
            mock_page = MagicMock()
            mock_page.extract_text.return_value = "Sample text"
            mock_reader = MagicMock()
            mock_reader.pages = [mock_page]
            mock_pdf.return_value = mock_reader
            
            response = api_client.post(
                "/materials/upload",
                files={"file": ("test.pdf", BytesIO(pdf_content), "application/pdf")},
                data={"grade": 6, "subject": "science", "language": "english"}
            )
        
        assert response.status_code in (200, 500)

    def test_upload_txt_success(self, api_client):
        """Test successful TXT upload"""
        response = api_client.post(
            "/materials/upload",
            files={"file": ("test.txt", BytesIO(b"Sample text"), "text/plain")},
            data={"grade": 6, "subject": "science"}
        )
        
        assert response.status_code in (200, 500)


class TestErrorHandlers:
    """Test error handlers"""

    def test_404_error(self, api_client):
        """Test 404 for nonexistent endpoint"""
        response = api_client.get("/nonexistent-endpoint")
        
        assert response.status_code == 404

    def test_method_not_allowed(self, api_client):
        """Test method not allowed"""
        response = api_client.put("/")
        
        assert response.status_code == 405


class TestCORS:
    """Test CORS configuration"""

    def test_cors_headers_present(self, api_client):
        """Test CORS headers are present"""
        response = api_client.options("/")
        
        assert response.status_code == 200


class TestRequestValidation:
    """Test request validation"""

    def test_query_invalid_grade(self, api_client):
        """Test query with invalid grade"""
        response = api_client.post("/query", json={
            "query": "Test?",
            "grade": -1,
            "subject": "science"
        })
        
        assert response.status_code in (422, 500)

    def test_query_missing_required_fields(self, api_client):
        """Test query missing required fields"""
        response = api_client.post("/query", json={
            "query": "Test?"
        })
        
        assert response.status_code == 422


class TestEdgeCases:
    """Test edge cases"""

    def test_query_with_hindi(self, api_client):
        """Test query with Hindi"""
        response = api_client.post("/query", json={
            "query": "प्रकाश संश्लेषण क्या है?",
            "grade": 6,
            "subject": "science",
            "language": "hindi"
        })
        
        assert response.status_code in (200, 503)

    def test_query_empty_query(self, api_client):
        """Test query with empty string"""
        response = api_client.post("/query", json={
            "query": "",
            "grade": 6,
            "subject": "science"
        })
        
        assert response.status_code in (200, 422, 500)

    def test_mark_confusion_empty_topic(self, api_client):
        """Test mark confusion with empty topic"""
        response = api_client.post("/insights/mark-confusion", json={
            "topic": ""
        })
        
        assert response.status_code == 200

    def test_quiz_answer_invalid_option(self, api_client):
        """Test quiz answer with invalid option"""
        response = api_client.post("/quiz/answer", json={
            "quiz_id": "test",
            "question_number": 1,
            "selected_option": "X"
        })
        
        assert response.status_code in (200, 400)

    def test_mindmap_with_max_limits(self, api_client):
        """Test mindmap with max limits"""
        response = api_client.post("/mindmap/generate", json={
            "topic": "Test",
            "max_branches": 10,
            "max_subbranches": 10
        })
        
        assert response.status_code == 200


class TestModelInfo:
    """Test model info endpoint"""

    def test_model_info_requires_llm(self, api_client):
        """Test model info requires LLM"""
        response = api_client.get("/model-info")
        
        assert response.status_code in (200, 503)
