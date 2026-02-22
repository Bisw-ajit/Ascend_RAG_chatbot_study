"""
Unit tests for RAG Orchestrator (services/orchestration/rag_orchestrator.py)
Tests: initialization, query processing, language detection, Hindi translation, answer generation.
"""
import pytest
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch, call
import os

# Add backend root to path
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))


class TestRAGOrchestratorInitialization:
    """Test RAGOrchestrator initialization"""

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    @patch('services.orchestration.rag_orchestrator.MistralService')
    def test_init_with_defaults(self, mock_mistral, mock_st):
        """Test initialization with default parameters"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_mistral_instance = MagicMock()
        mock_mistral.return_value = mock_mistral_instance
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.retrieval.vector_store.VectorStore'):
            orchestrator = RAGOrchestrator(
                embedding_model_name="test-model",
                use_mistral=False
            )
        
        assert orchestrator.embedding_model is not None

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    @patch('services.orchestration.rag_orchestrator.MistralService')
    def test_init_with_mistral(self, mock_mistral, mock_st):
        """Test initialization with Mistral LLM"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_mistral_instance = MagicMock()
        mock_mistral.return_value = mock_mistral_instance
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.retrieval.vector_store.VectorStore'):
            orchestrator = RAGOrchestrator(
                embedding_model_name="test-model",
                use_mistral=True
            )
        
        assert orchestrator.llm_type == "mistral"


class TestRAGOrchestratorLanguageDetection:
    """Test language detection and translation"""

    def test_detect_language_english(self):
        """Test English language detection"""
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.SentenceTransformer'), \
             patch('services.orchestration.rag_orchestrator.MistralService'):
            orchestrator = RAGOrchestrator(use_mistral=False)
        
        lang = orchestrator._detect_language("What is photosynthesis?")
        assert lang == "en"

    def test_translate_hindi_query(self):
        """Test Hindi to English translation"""
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.SentenceTransformer'), \
             patch('services.orchestration.rag_orchestrator.MistralService'):
            orchestrator = RAGOrchestrator(use_mistral=False)
        
        translated = orchestrator._translate_hindi_query("प्रकाश संश्लेषण क्या है?")
        assert "photosynthesis" in translated.lower()

    def test_translate_hindi_query_with_terms(self):
        """Test translation with multiple Hindi terms"""
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.SentenceTransformer'), \
             patch('services.orchestration.rag_orchestrator.MistralService'):
            orchestrator = RAGOrchestrator(use_mistral=False)
        
        query = "पौधे कैसे प्रकाश संश्लेषण करते हैं?"
        translated = orchestrator._translate_hindi_query(query)
        
        assert "plants" in translated.lower()
        assert "photosynthesis" in translated.lower()

    def test_get_hindi_terms(self):
        """Test Hindi terms dictionary"""
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.SentenceTransformer'), \
             patch('services.orchestration.rag_orchestrator.MistralService'):
            orchestrator = RAGOrchestrator(use_mistral=False)
        
        terms = orchestrator._get_hindi_terms()
        
        assert "photosynthesis" in terms
        assert "water" in terms
        assert terms["photosynthesis"] == "प्रकाश संश्लेषण"


class TestRAGOrchestratorQueryProcessing:
    """Test query processing"""

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_process_query_basic(self, mock_st, sample_chunks_english):
        """Test basic query processing"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_vector_store = MagicMock()
        mock_vector_store.search.return_value = [
            {
                'chunk_id': 'test_001',
                'text': 'Sample text about photosynthesis',
                'metadata': {'chapter': 'Chapter 1', 'page_num': 10, 'grade': 6, 'subject': 'science'}
            }
        ]
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {
            'answer': 'Photosynthesis is the process by which plants make food.',
            'success': True,
            'tokens_used': 50
        }
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            orchestrator = RAGOrchestrator(
                embedding_model_name="test-model",
                vector_store=mock_vector_store,
                use_mistral=True
            )
            
            response = orchestrator.process_query(
                query="What is photosynthesis?",
                grade=6,
                subject="science",
                top_k=5
            )
        
        assert response.answer is not None
        assert response.confidence >= 0

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_process_query_with_language_hindi(self, mock_st):
        """Test query processing with Hindi language"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_vector_store = MagicMock()
        mock_vector_store.search.return_value = []
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {
            'answer': 'प्रकाश संश्लेषण एक प्रक्रिया है।',
            'success': True,
            'tokens_used': 50
        }
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            orchestrator = RAGOrchestrator(
                embedding_model_name="test-model",
                vector_store=mock_vector_store,
                use_mistral=True
            )
            
            response = orchestrator.process_query(
                query="प्रकाश संश्लेषण क्या है?",
                grade=6,
                subject="science",
                top_k=5,
                language="hindi"
            )
        
        assert response.language == "hindi"

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_process_query_falls_back_to_english(self, mock_st):
        """Test Hindi query falls back to English when no Hindi content"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_vector_store = MagicMock()
        mock_vector_store.search.side_effect = [
            [],  # First call (Hindi) returns empty
            [    # Second call (English fallback) returns results
                {
                    'chunk_id': 'test_001',
                    'text': 'Sample text',
                    'metadata': {'chapter': 'Ch1', 'page_num': 10}
                }
            ]
        ]
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {
            'answer': 'Answer in Hindi based on English context.',
            'success': True,
            'tokens_used': 50
        }
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            orchestrator = RAGOrchestrator(
                embedding_model_name="test-model",
                vector_store=mock_vector_store,
                use_mistral=True
            )
            
            response = orchestrator.process_query(
                query="प्रकाश संश्लेषण क्या है?",
                grade=6,
                subject="science",
                top_k=5,
                language="hindi"
            )
        
        assert mock_vector_store.search.call_count == 2

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_process_query_with_different_modes(self, mock_st):
        """Test query processing with different explanation modes"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_vector_store = MagicMock()
        mock_vector_store.search.return_value = [
            {'chunk_id': 'test_001', 'text': 'Sample', 'metadata': {}}
        ]
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {'answer': 'Test', 'success': True}
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        modes = ["quick", "step_by_step", "example_based"]
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            for mode in modes:
                orchestrator = RAGOrchestrator(
                    embedding_model_name="test-model",
                    vector_store=mock_vector_store,
                    use_mistral=True
                )
                response = orchestrator.process_query(
                    query="Test?",
                    grade=6,
                    subject="science",
                    top_k=5,
                    explanation_mode=mode
                )
                assert response is not None

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_process_query_with_difficulty_levels(self, mock_st):
        """Test query processing with different difficulty levels"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_vector_store = MagicMock()
        mock_vector_store.search.return_value = [
            {'chunk_id': 'test_001', 'text': 'Sample', 'metadata': {}}
        ]
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {'answer': 'Test', 'success': True}
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        levels = ["beginner", "intermediate", "advanced"]
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            for level in levels:
                orchestrator = RAGOrchestrator(
                    embedding_model_name="test-model",
                    vector_store=mock_vector_store,
                    use_mistral=True
                )
                response = orchestrator.process_query(
                    query="Test?",
                    grade=6,
                    subject="science",
                    top_k=5,
                    difficulty_level=level
                )
                assert response is not None


class TestRAGOrchestratorAnswerGeneration:
    """Test answer generation"""

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_generate_answer_success(self, mock_st):
        """Test successful answer generation"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {
            'answer': 'This is the answer.',
            'success': True,
            'tokens_used': 50
        }
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            orchestrator = RAGOrchestrator(use_mistral=True)
            
            answer = orchestrator.generate_answer(
                query="What is X?",
                context_chunks=[{'text': 'Context', 'metadata': {}}],
                grade=6,
                language="english"
            )
        
        assert answer == 'This is the answer.'

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_generate_answer_failure(self, mock_st):
        """Test answer generation failure"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {
            'answer': '',
            'success': False,
            'error': 'Model error'
        }
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            orchestrator = RAGOrchestrator(use_mistral=True)
            
            answer = orchestrator.generate_answer(
                query="What is X?",
                context_chunks=[{'text': 'Context', 'metadata': {}}],
                grade=6,
                language="english"
            )
        
        assert "Error" in answer

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_generate_answer_no_llm(self, mock_st):
        """Test answer generation without LLM"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService'):
            orchestrator = RAGOrchestrator(use_mistral=False)
            
            answer = orchestrator.generate_answer(
                query="What is X?",
                context_chunks=[{'text': 'Context', 'metadata': {}}],
                grade=6,
                language="english"
            )
        
        assert "not available" in answer.lower()


class TestRAGOrchestratorEdgeCases:
    """Edge case tests"""

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_process_query_empty_results(self, mock_st):
        """Test processing query with no retrieval results"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_vector_store = MagicMock()
        mock_vector_store.search.return_value = []
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {
            'answer': 'I could not find relevant information.',
            'success': True,
            'tokens_used': 10
        }
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            orchestrator = RAGOrchestrator(
                embedding_model_name="test-model",
                vector_store=mock_vector_store,
                use_mistral=True
            )
            
            response = orchestrator.process_query(
                query="Unknown topic?",
                grade=6,
                subject="science",
                top_k=5
            )
        
        assert response is not None
        assert len(response.citations) == 0

    @patch('services.orchestration.rag_orchestrator.SentenceTransformer')
    def test_process_query_with_previous_turns(self, mock_st):
        """Test query processing with conversation history"""
        mock_st_instance = MagicMock()
        mock_st_instance.encode.return_value = MagicMock(tolist=lambda: [0.1] * 1024)
        mock_st.return_value = mock_st_instance
        
        mock_vector_store = MagicMock()
        mock_vector_store.search.return_value = [
            {'chunk_id': 'test_001', 'text': 'Context', 'metadata': {}}
        ]
        
        mock_llm = MagicMock()
        mock_llm.generate_answer.return_value = {'answer': 'Follow-up answer', 'success': True}
        
        from services.orchestration.rag_orchestrator import RAGOrchestrator
        
        with patch('services.orchestration.rag_orchestrator.MistralService', return_value=mock_llm):
            orchestrator = RAGOrchestrator(
                embedding_model_name="test-model",
                vector_store=mock_vector_store,
                use_mistral=True
            )
            
            previous_turns = [
                {"query": "What is photosynthesis?", "answer": "It's a process."},
                {"query": "What does it need?", "answer": "Sunlight."}
            ]
            
            response = orchestrator.process_query(
                query="Why is it important?",
                grade=6,
                subject="science",
                top_k=5,
                previous_turns=previous_turns
            )
        
        mock_llm.generate_answer.assert_called_once()
        call_kwargs = mock_llm.generate_answer.call_args.kwargs
        assert call_kwargs['previous_turns'] == previous_turns
