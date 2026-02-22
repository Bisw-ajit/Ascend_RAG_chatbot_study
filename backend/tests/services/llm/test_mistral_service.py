"""
Unit tests for MistralService (services/llm/mistral_service.py)
Tests: initialization, prompt building, answer generation, quiz generation, model info.
"""
import pytest
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open
import os

# Add backend root to path
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))


class TestMistralServiceInitialization:
    """Test MistralService initialization"""

    @patch('services.llm.mistral_service.Llama')
    def test_init_with_defaults(self, mock_llama):
        """Test initialization with default config"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        assert service.config is not None
        assert service.gpu_enabled in [True, False]

    @patch('services.llm.mistral_service.Llama')
    def test_init_gpu_fallback_to_cpu(self, mock_llama):
        """Test GPU initialization falls back to CPU on failure"""
        mock_llama.side_effect = Exception("GPU error")
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        assert service.gpu_enabled == False


class TestMistralServicePromptBuilding:
    """Test prompt building"""

    @patch('services.llm.mistral_service.Llama')
    def test_get_system_prompt_english(self, mock_llama):
        """Test English system prompt generation"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        prompt = service.get_system_prompt(grade=6, language="english")
        
        assert "Grade 6" in prompt
        assert "NCERT" in prompt or "expert" in prompt.lower()

    @patch('services.llm.mistral_service.Llama')
    def test_get_system_prompt_hindi(self, mock_llama):
        """Test Hindi system prompt generation"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        prompt = service.get_system_prompt(grade=6, language="hindi")
        
        assert "Grade 6" in prompt or "grade" in prompt.lower()

    @patch('services.llm.mistral_service.Llama')
    def test_get_system_prompt_different_modes(self, mock_llama):
        """Test system prompt with different explanation modes"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        modes = ["quick", "step_by_step", "example_based"]
        for mode in modes:
            prompt = service.get_system_prompt(grade=6, language="english", explanation_mode=mode)
            assert prompt is not None

    @patch('services.llm.mistral_service.Llama')
    def test_get_system_prompt_different_difficulty(self, mock_llama):
        """Test system prompt with different difficulty levels"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        levels = ["beginner", "intermediate", "advanced"]
        for level in levels:
            prompt = service.get_system_prompt(grade=6, language="english", difficulty_level=level)
            assert prompt is not None

    @patch('services.llm.mistral_service.Llama')
    def test_build_mistral_prompt_basic(self, mock_llama):
        """Test basic prompt building"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        context_chunks = [
            {
                'text': 'This is sample context about photosynthesis.',
                'metadata': {'page_num': 10, 'chapter': 'Chapter 1'}
            }
        ]
        
        prompt = service.build_mistral_prompt(
            query="What is photosynthesis?",
            context_chunks=context_chunks,
            grade=6,
            language="english"
        )
        
        assert "[INST]" in prompt
        assert "What is photosynthesis?" in prompt
        assert "photosynthesis" in prompt

    @patch('services.llm.mistral_service.Llama')
    def test_build_mistral_prompt_with_previous_turns(self, mock_llama):
        """Test prompt building with conversation history"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        context_chunks = [{'text': 'Context', 'metadata': {}}]
        previous_turns = [
            {"query": "Q1", "answer": "A1"},
            {"query": "Q2", "answer": "A2"}
        ]
        
        prompt = service.build_mistral_prompt(
            query="Follow-up?",
            context_chunks=context_chunks,
            grade=6,
            language="english",
            previous_turns=previous_turns
        )
        
        assert "Previous" in prompt or "previous" in prompt

    @patch('services.llm.mistral_service.Llama')
    def test_build_mistral_prompt_hindi(self, mock_llama):
        """Test Hindi prompt building"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        context_chunks = [{'text': 'संदर्भ', 'metadata': {'language': 'Hindi'}}]
        
        prompt = service.build_mistral_prompt(
            query="प्रकाश संश्लेषण क्या है?",
            context_chunks=context_chunks,
            grade=6,
            language="hindi"
        )
        
        assert prompt is not None


class TestMistralServiceAnswerGeneration:
    """Test answer generation"""

    @patch('services.llm.mistral_service.Llama')
    def test_generate_answer_success(self, mock_llama):
        """Test successful answer generation"""
        mock_model = MagicMock()
        mock_model.return_value = {
            'choices': [{'text': 'Generated answer text'}],
            'usage': {'completion_tokens': 50, 'prompt_tokens': 100, 'total_tokens': 150}
        }
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        result = service.generate_answer(
            query="What is X?",
            context_chunks=[{'text': 'Context', 'metadata': {}}],
            grade=6,
            language="english"
        )
        
        assert result['success'] == True
        assert 'answer' in result
        assert result['tokens_used'] > 0

    @patch('services.llm.mistral_service.Llama')
    def test_generate_answer_failure(self, mock_llama):
        """Test answer generation failure"""
        mock_model = MagicMock()
        mock_model.side_effect = Exception("Model error")
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        result = service.generate_answer(
            query="What is X?",
            context_chunks=[{'text': 'Context', 'metadata': {}}],
            grade=6,
            language="english"
        )
        
        assert result['success'] == False
        assert 'error' in result

    @patch('services.llm.mistral_service.Llama')
    def test_stream_answer(self, mock_llama):
        """Test streaming answer"""
        mock_model = MagicMock()
        mock_model.return_value = iter([
            {'choices': [{'text': 'Word1'}]},
            {'choices': [{'text': 'Word2'}]},
        ])
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        chunks = list(service.stream_answer(
            query="What is X?",
            context_chunks=[{'text': 'Context', 'metadata': {}}],
            grade=6,
            language="english"
        ))
        
        assert len(chunks) > 0


class TestMistralServiceQuizGeneration:
    """Test quiz question generation"""

    @patch('services.llm.mistral_service.Llama')
    def test_generate_quiz_questions_success(self, mock_llama):
        """Test successful quiz generation"""
        mock_model = MagicMock()
        mock_model.return_value = {
            'choices': ['''Q1. What is photosynthesis?
A) Process 1
B) Process 2
C) Process 3
D) Process 4
Answer: A
'''],
            'usage': {'completion_tokens': 100}
        }
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        result = service.generate_quiz_questions(
            question="What is photosynthesis?",
            answer="It is a process.",
            grade=6,
            language="english",
            num_questions=5
        )
        
        assert result['success'] == True

    @patch('services.llm.mistral_service.Llama')
    def test_generate_quiz_questions_hindi(self, mock_llama):
        """Test Hindi quiz generation"""
        mock_model = MagicMock()
        mock_model.return_value = {
            'choices': ['''Q1. प्रकाश संश्लेषण क्या है?
A) विकल्प 1
B) विकल्प 2
C) विकल्प 3
D) विकल्प 4
Answer: A
'''],
            'usage': {'completion_tokens': 100}
        }
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        result = service.generate_quiz_questions(
            question="प्रकाश संश्लेषण क्या है?",
            answer="प्रक्रिया।",
            grade=6,
            language="hindi",
            num_questions=3
        )
        
        assert result['success'] == True

    @patch('services.llm.mistral_service.Llama')
    def test_generate_quiz_questions_failure(self, mock_llama):
        """Test quiz generation failure"""
        mock_model = MagicMock()
        mock_model.side_effect = Exception("Model error")
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        result = service.generate_quiz_questions(
            question="What is X?",
            answer="It is Y.",
            grade=6
        )
        
        assert result['success'] == False
        assert 'error' in result


class TestMistralServiceMCQParsing:
    """Test MCQ parsing"""

    @patch('services.llm.mistral_service.Llama')
    def test_parse_mcq_questions(self, mock_llama):
        """Test MCQ parsing"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        raw_text = '''Q1. What is photosynthesis?
A) Process 1
B) Process 2
C) Process 3
D) Process 4
Answer: A

Q2. What is respiration?
A) Breathing
B) Eating
C) Sleeping
D) Running
Answer: B'''
        
        questions = service._parse_mcq_questions(raw_text, 5)
        
        assert len(questions) == 2
        assert questions[0]['number'] == 1
        assert 'A' in questions[0]['options']
        assert questions[0]['correct_answer'] == 'A'

    @patch('services.llm.mistral_service.Llama')
    def test_parse_mcq_invalid_format(self, mock_llama):
        """Test MCQ parsing with invalid format"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        invalid_text = "This is not valid MCQ format"
        
        questions = service._parse_mcq_questions(invalid_text, 5)
        
        assert len(questions) == 0


class TestMistralServiceModelInfo:
    """Test model info"""

    @patch('services.llm.mistral_service.Llama')
    def test_get_model_info(self, mock_llama):
        """Test getting model info"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        info = service.get_model_info()
        
        assert 'model' in info
        assert 'gpu_enabled' in info
        assert 'context_window' in info


class TestMistralServiceEdgeCases:
    """Edge case tests"""

    @patch('services.llm.mistral_service.Llama')
    def test_generate_answer_empty_context(self, mock_llama):
        """Test answer generation with empty context"""
        mock_model = MagicMock()
        mock_model.return_value = {
            'choices': [{'text': 'Answer'}],
            'usage': {'completion_tokens': 10}
        }
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        result = service.generate_answer(
            query="What is X?",
            context_chunks=[],
            grade=6,
            language="english"
        )
        
        assert result['success'] == True

    @patch('services.llm.mistral_service.Llama')
    def test_build_prompt_truncates_long_context(self, mock_llama):
        """Test prompt building truncates long context"""
        mock_model = MagicMock()
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        long_context = [{'text': 'A' * 5000, 'metadata': {}}]
        
        prompt = service.build_mistral_prompt(
            query="Q?",
            context_chunks=long_context,
            grade=6,
            language="english"
        )
        
        assert len(prompt) < 10000

    @patch('services.llm.mistral_service.Llama')
    def test_quiz_with_previous_questions(self, mock_llama):
        """Test quiz generation avoids previous questions"""
        mock_model = MagicMock()
        mock_model.return_value = {'choices': [{'text': ''}], 'usage': {}}
        mock_llama.return_value = mock_model
        
        from services.llm.mistral_service import MistralService, MistralConfig
        
        config = MistralConfig(model_path="/fake/path.gguf")
        service = MistralService(config=config)
        
        result = service.generate_quiz_questions(
            question="Q?",
            answer="A",
            grade=6,
            previous_questions=["Similar question"]
        )
        
        assert 'success' in result
