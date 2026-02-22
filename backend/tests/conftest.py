"""
Comprehensive Pytest fixtures for the NCERT Doubt Solver test suite.
Provides mocks for all external dependencies: ChromaDB, LLM, embeddings, etc.
"""
import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from unittest.mock import Mock, MagicMock, patch, AsyncMock
import pytest

# Ensure backend root is on path
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))
os.environ["TEST_MODE"] = "1"


# ============================================================================
# Mock Data - Realistic test data for NCERT content
# ============================================================================

@pytest.fixture
def sample_chunks_english():
    """Sample English NCERT chunks for testing"""
    return [
        {
            "chunk_id": "test_001",
            "text": "Photosynthesis is the process by which green plants make their own food using sunlight, carbon dioxide, and water. This process takes place in the leaves of plants.",
            "embedding": [0.1] * 1024,
            "metadata": {
                "chapter": "Chapter 1: Nutrition in Plants",
                "page_num": 10,
                "grade": 6,
                "subject": "science",
                "language": "english"
            }
        },
        {
            "chunk_id": "test_002",
            "text": "The chlorophyll present in green leaves helps in capturing the energy from sunlight which is essential for photosynthesis.",
            "embedding": [0.2] * 1024,
            "metadata": {
                "chapter": "Chapter 1: Nutrition in Plants",
                "page_num": 11,
                "grade": 6,
                "subject": "science",
                "language": "english"
            }
        },
        {
            "chunk_id": "test_003",
            "text": "During photosynthesis, plants take in carbon dioxide and release oxygen. The food prepared by plants is in the form of glucose.",
            "embedding": [0.3] * 1024,
            "metadata": {
                "chapter": "Chapter 1: Nutrition in Plants",
                "page_num": 12,
                "grade": 6,
                "subject": "science",
                "language": "english"
            }
        }
    ]


@pytest.fixture
def sample_chunks_hindi():
    """Sample Hindi NCERT chunks for testing"""
    return [
        {
            "chunk_id": "test_hindi_001",
            "text": "प्रकाश संश्लेषण एक प्रक्रिया है जिसमें हरे पौधे सूर्य के प्रकाश, कार्बन डाइऑक्साइड और पानी का उपयोग करके अपना भोजन बनाते हैं।",
            "embedding": [0.4] * 1024,
            "metadata": {
                "chapter": "अध्याय 1: पौधों में पोषण",
                "page_num": 15,
                "grade": 6,
                "subject": "science",
                "language": "Hindi"
            }
        }
    ]


@pytest.fixture
def sample_math_chunks():
    """Sample mathematics chunks"""
    return [
        {
            "chunk_id": "math_001",
            "text": "Natural numbers are the numbers used for counting: 1, 2, 3, 4, 5, and so on.",
            "embedding": [0.5] * 1024,
            "metadata": {
                "chapter": "Chapter 1: Knowing Our Numbers",
                "page_num": 5,
                "grade": 6,
                "subject": "mathematics",
                "language": "english"
            }
        }
    ]


# ============================================================================
# Mock LLM Response
# ============================================================================

@pytest.fixture
def mock_llm_response():
    """Mock LLM response structure"""
    return {
        "choices": [
            {
                "text": "Photosynthesis is the process by which plants make food using sunlight. [Source 1, Page: 10]"
            }
        ],
        "usage": {
            "completion_tokens": 50,
            "prompt_tokens": 100,
            "total_tokens": 150
        }
    }


@pytest.fixture
def mock_llm_response_hindi():
    """Mock LLM response in Hindi"""
    return {
        "choices": [
            {
                "text": "प्रकाश संश्लेषण एक महत्वपूर्ण प्रक्रिया है जिसमें पौधे सूर्य के प्रकाश का उपयोग करके भोजन बनाते हैं। [स्रोत 1, पृष्ठ: 10]"
            }
        ],
        "usage": {
            "completion_tokens": 60,
            "prompt_tokens": 120,
            "total_tokens": 180
        }
    }


# ============================================================================
# Mock Quiz Questions
# ============================================================================

@pytest.fixture
def sample_quiz_questions():
    """Sample MCQ quiz questions"""
    return [
        {
            "number": 1,
            "question": "What is photosynthesis?",
            "options": {
                "A": "Process of making food by plants",
                "B": "Process of breathing",
                "C": "Process of water absorption",
                "D": "Process of seed dispersal"
            },
            "correct_answer": "A"
        },
        {
            "number": 2,
            "question": "What do plants release during photosynthesis?",
            "options": {
                "A": "Carbon dioxide",
                "B": "Oxygen",
                "C": "Nitrogen",
                "D": "Hydrogen"
            },
            "correct_answer": "B"
        }
    ]


# ============================================================================
# Mock Vector Store - ChromaDB
# ============================================================================

@pytest.fixture
def mock_chroma_collection():
    """Mock ChromaDB collection"""
    collection = MagicMock()
    collection.count.return_value = 100
    collection.query.return_value = {
        'ids': [['test_001', 'test_002']],
        'documents': [
            'Photosynthesis is the process by which green plants make their own food.',
            'The chlorophyll present in green leaves helps in capturing the energy from sunlight.'
        ],
        'metadatas': [[
            {'chapter': 'Chapter 1', 'page_num': 10, 'grade': 6, 'subject': 'science', 'language': 'english'},
            {'chapter': 'Chapter 1', 'page_num': 11, 'grade': 6, 'subject': 'science', 'language': 'english'}
        ]],
        'distances': [[0.1, 0.2]]
    }
    return collection


@pytest.fixture
def mock_chroma_client(mock_chroma_collection):
    """Mock ChromaDB persistent client"""
    client = MagicMock()
    client.get_or_create_collection.return_value = mock_chroma_collection
    return client


# ============================================================================
# Mock Embedding Model
# ============================================================================

@pytest.fixture
def mock_embedding_model():
    """Mock sentence transformer embedding model"""
    model = MagicMock()
    model.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
    return model


# ============================================================================
# Mock LLM Service (Mistral)
# ============================================================================

@pytest.fixture
def mock_mistral_service(mock_llm_response):
    """Mock Mistral LLM service"""
    service = MagicMock()
    service.config = MagicMock(
        max_tokens=512,
        model_path="mock/path.gguf"
    )
    service.gpu_enabled = True
    
    mock_model = MagicMock()
    mock_model.return_value = mock_llm_response
    service.model = mock_model
    
    service.get_model_info.return_value = {
        'model': 'Mistral-7B-Instruct-v0.2',
        'quantization': 'Q4_K_M',
        'size_gb': 4.1,
        'context_window': 4096,
        'gpu_enabled': True,
        'gpu_type': 'Metal (M2 Mac)',
        'n_gpu_layers': 35
    }
    
    service.generate_answer.return_value = {
        'answer': 'Photosynthesis is the process by which plants make food. [Source 1, Page: 10]',
        'tokens_used': 50,
        'model': 'Mistral-7B-Instruct-v0.2',
        'success': True
    }
    
    service.generate_quiz_questions.return_value = {
        'success': True,
        'questions': [
            {
                'number': 1,
                'question': 'What is photosynthesis?',
                'options': {'A': 'Option A', 'B': 'Option B', 'C': 'Option C', 'D': 'Option D'},
                'correct_answer': 'A'
            }
        ]
    }
    
    return service


# ============================================================================
# Mock RAG Orchestrator
# ============================================================================

@pytest.fixture
def mock_rag_orchestrator(mock_embedding_model, mock_mistral_service):
    """Mock RAG orchestrator"""
    orchestrator = MagicMock()
    orchestrator.embedding_model = mock_embedding_model
    orchestrator.llm_service = mock_mistral_service
    orchestrator.llm_type = "mistral"
    
    orchestrator.process_query.return_value = MagicMock(
        answer="Photosynthesis is the process by which plants make food.",
        language="english",
        confidence=0.9,
        citations=[{'chapter': 'Chapter 1', 'page': 10}],
        retrieved_chunks=[
            {
                'chunk_id': 'test_001',
                'text': 'Sample text',
                'metadata': {'chapter': 'Chapter 1', 'page_num': 10},
                'distance': 0.1
            }
        ],
        suggested_clarification=None,
        follow_up_question=None
    )
    
    return orchestrator


# ============================================================================
# Mock VectorStore
# ============================================================================

@pytest.fixture
def mock_vector_store(mock_chroma_client):
    """Mock VectorStore"""
    store = MagicMock()
    store.client = mock_chroma_client
    store.collection = mock_chroma_client.get_or_create_collection()
    store.search.return_value = [
        {
            'chunk_id': 'test_001',
            'text': 'Photosynthesis is the process by which green plants make their own food.',
            'metadata': {'chapter': 'Chapter 1', 'page_num': 10, 'grade': 6, 'subject': 'science'},
            'distance': 0.1
        }
    ]
    store.add_chunks = MagicMock()
    store.persist = MagicMock()
    return store


# ============================================================================
# Request/Response Models for API Testing
# ============================================================================

@pytest.fixture
def sample_query_request():
    """Sample query request body"""
    return {
        "query": "What is photosynthesis?",
        "grade": 6,
        "subject": "science",
        "language": "english",
        "top_k": 5,
        "session_id": "test-session-123",
        "explanation_mode": "quick",
        "difficulty_level": "intermediate"
    }


@pytest.fixture
def sample_query_request_hindi():
    """Sample Hindi query request"""
    return {
        "query": "प्रकाश संश्लेषण क्या है?",
        "grade": 6,
        "subject": "science",
        "language": "hindi",
        "top_k": 5
    }


@pytest.fixture
def sample_mark_confusion_request():
    """Sample mark confusion request"""
    return {
        "topic": "Photosynthesis",
        "confusion_level": "high",
        "reason": "I don't understand the role of chlorophyll",
        "session_id": "test-session-123"
    }


@pytest.fixture
def sample_quiz_generate_request():
    """Sample quiz generation request"""
    return {
        "question": "What is photosynthesis?",
        "answer": "Process by which plants make food using sunlight.",
        "grade": 6,
        "language": "english",
        "num_questions": 5
    }


@pytest.fixture
def sample_quiz_answer_request():
    """Sample quiz answer submission"""
    return {
        "quiz_id": "quiz_abc123",
        "question_number": 1,
        "selected_option": "A"
    }


@pytest.fixture
def sample_mindmap_request():
    """Sample mindmap generation request"""
    return {
        "topic": "Photosynthesis",
        "grade": 6,
        "language": "english",
        "max_branches": 6,
        "max_subbranches": 4
    }


@pytest.fixture
def sample_file_upload_params():
    """Sample file upload parameters"""
    return {
        "grade": 6,
        "subject": "science",
        "language": "english",
        "session_id": "test-session",
        "material_type": "class_notes"
    }


# ============================================================================
# Context Managers for Patching
# ============================================================================

@pytest.fixture
def patch_chroma():
    """Patch ChromaDB"""
    with patch('services.retrieval.vector_store.chromadb') as mock:
        mock.PersistentClient.return_value = MagicMock()
        yield mock


@pytest.fixture
def patch_sentence_transformers():
    """Patch Sentence Transformers"""
    with patch('services.orchestration.rag_orchestrator.SentenceTransformer') as mock:
        mock_instance = MagicMock()
        mock_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock.return_value = mock_instance
        yield mock


@pytest.fixture
def patch_llama_cpp():
    """Patch llama_cpp"""
    with patch('services.llm.mistral_service.Llama') as mock:
        mock_instance = MagicMock()
        mock_instance.return_value = {
            "choices": [{"text": "Mock response"}],
            "usage": {"completion_tokens": 50, "prompt_tokens": 100, "total_tokens": 150}
        }
        mock.return_value = mock_instance
        yield mock


# ============================================================================
# Clean State Fixtures (for memory tests)
# ============================================================================

@pytest.fixture(autouse=True)
def reset_conversation_memory():
    """Reset conversation memory before each test"""
    import services.memory.conversation_memory as mem
    mem._conversations.clear()
    mem._faq_counts.clear()
    mem._confusion_areas.clear()
    mem._quiz_sessions.clear()
    mem._quiz_question_history.clear()
    yield


# ============================================================================
# FastAPI Test Client
# ============================================================================

@pytest.fixture
def api_client():
    """FastAPI test client with TEST_MODE"""
    os.environ["TEST_MODE"] = "1"
    from fastapi.testclient import TestClient
    from scripts.api_server import app
    return TestClient(app)


# ============================================================================
# Async Test Fixtures
# ============================================================================

@pytest.fixture
def event_loop():
    """Create event loop for async tests"""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
