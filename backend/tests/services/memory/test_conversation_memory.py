"""
Unit tests for Conversation Memory (services/memory/conversation_memory.py)
Tests: session management, conversation history, quiz sessions, insights.
"""
import pytest
import sys
from pathlib import Path

# Add backend root to path
backend_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(backend_root))


class TestConversationMemory:
    """Test conversation memory functions"""

    def test_append_turn(self):
        """Test appending a turn to session"""
        from services.memory.conversation_memory import append_turn, get_session_history
        
        append_turn(
            session_id="session-1",
            query="What is photosynthesis?",
            answer="It's a process.",
            subject="science",
            grade=6
        )
        
        history = get_session_history("session-1")
        
        assert len(history) == 1
        assert history[0]['query'] == "What is photosynthesis?"
        assert history[0]['answer'] == "It's a process."

    def test_get_session_history_empty(self):
        """Test getting history for non-existent session"""
        from services.memory.conversation_memory import get_session_history
        
        history = get_session_history("non-existent-session")
        
        assert history == []

    def test_get_session_history_last_n(self):
        """Test getting last N turns"""
        from services.memory.conversation_memory import append_turn, get_session_history
        
        for i in range(15):
            append_turn(
                session_id="session-2",
                query=f"Query {i}",
                answer=f"Answer {i}",
                subject="science",
                grade=6
            )
        
        history = get_session_history("session-2", last_n=5)
        
        assert len(history) == 5
        assert "Query 14" in history[-1]['query']

    def test_append_turn_updates_faq(self):
        """Test that appending turns updates FAQ counts"""
        from services.memory.conversation_memory import append_turn, get_frequently_asked_topics
        
        append_turn("session-1", "Q1", "A1", "science", 6)
        append_turn("session-2", "Q2", "A2", "science", 6)
        append_turn("session-3", "Q3", "A3", "science", 6)
        
        topics = get_frequently_asked_topics(top_n=10)
        
        science_topic = [t for t in topics if t['subject'] == 'science' and t['grade'] == 6]
        assert len(science_topic) > 0
        assert science_topic[0]['question_count'] >= 3


class TestLearningHistory:
    """Test learning history functions"""

    def test_get_learning_history(self):
        """Test getting full learning history"""
        from services.memory.conversation_memory import append_turn, get_learning_history
        
        append_turn("session-1", "Q1", "A1", "science", 6)
        append_turn("session-1", "Q2", "A2", "science", 6)
        
        history = get_learning_history("session-1")
        
        assert len(history) == 2

    def test_get_learning_history_empty(self):
        """Test getting history for empty session"""
        from services.memory.conversation_memory import get_learning_history
        
        history = get_learning_history("empty-session")
        
        assert history == []


class TestConfusionTracking:
    """Test confusion tracking functions"""

    def test_mark_confusion(self):
        """Test marking confusion"""
        from services.memory.conversation_memory import mark_confusion, get_confusion_areas
        
        result = mark_confusion(
            topic="Photosynthesis",
            confusion_level="high",
            reason="Hard to understand",
            session_id="session-1"
        )
        
        assert result['message'] == "Confusion area recorded"
        
        areas = get_confusion_areas()
        assert len(areas) == 1
        assert areas[0]['topic'] == "Photosynthesis"
        assert areas[0]['confusion_level'] == "high"

    def test_mark_confusion_defaults(self):
        """Test marking confusion with defaults"""
        from services.memory.conversation_memory import mark_confusion, get_confusion_areas
        
        mark_confusion(topic="Topic only")
        
        areas = get_confusion_areas()
        assert areas[0]['confusion_level'] == "medium"
        assert areas[0]['reason'] == ""


class TestQuizSession:
    """Test quiz session functions"""

    def test_create_quiz_session(self):
        """Test creating a quiz session"""
        from services.memory.conversation_memory import create_quiz_session, get_quiz_session
        
        questions = [
            {
                "number": 1,
                "question": "What is X?",
                "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                "correct_answer": "A"
            }
        ]
        
        result = create_quiz_session(
            quiz_id="quiz-1",
            session_id="session-1",
            questions=questions,
            source_question="What is X?",
            source_answer="It is Y.",
            grade=6,
            language="english"
        )
        
        assert result['quiz_id'] == "quiz-1"
        
        quiz = get_quiz_session("quiz-1")
        assert quiz is not None
        assert len(quiz['questions']) == 1

    def test_submit_quiz_answer_correct(self):
        """Test submitting correct answer"""
        from services.memory.conversation_memory import (
            create_quiz_session, submit_quiz_answer
        )
        
        questions = [
            {
                "number": 1,
                "question": "What is X?",
                "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                "correct_answer": "A"
            }
        ]
        
        create_quiz_session("quiz-1", "session-1", questions, "Q", "A", 6)
        
        result = submit_quiz_answer("quiz-1", 1, "A")
        
        assert result['success'] == True
        assert result['is_correct'] == True

    def test_submit_quiz_answer_incorrect(self):
        """Test submitting incorrect answer"""
        from services.memory.conversation_memory import (
            create_quiz_session, submit_quiz_answer
        )
        
        questions = [
            {
                "number": 1,
                "question": "What is X?",
                "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                "correct_answer": "A"
            }
        ]
        
        create_quiz_session("quiz-1", "session-1", questions, "Q", "A", 6)
        
        result = submit_quiz_answer("quiz-1", 1, "B")
        
        assert result['success'] == True
        assert result['is_correct'] == False

    def test_submit_quiz_answer_invalid_quiz(self):
        """Test submitting answer to non-existent quiz"""
        from services.memory.conversation_memory import submit_quiz_answer
        
        result = submit_quiz_answer("non-existent-quiz", 1, "A")
        
        assert result['success'] == False
        assert 'not found' in result['error']

    def test_submit_quiz_answer_case_insensitive(self):
        """Test answer submission is case insensitive"""
        from services.memory.conversation_memory import (
            create_quiz_session, submit_quiz_answer
        )
        
        questions = [
            {
                "number": 1,
                "question": "What is X?",
                "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                "correct_answer": "A"
            }
        ]
        
        create_quiz_session("quiz-1", "session-1", questions, "Q", "A", 6)
        
        result = submit_quiz_answer("quiz-1", 1, "a")
        
        assert result['success'] == True
        assert result['is_correct'] == True

    def test_complete_quiz(self):
        """Test completing quiz and getting results"""
        from services.memory.conversation_memory import (
            create_quiz_session, submit_quiz_answer, complete_quiz
        )
        
        questions = [
            {"number": 1, "question": "Q1?", "options": {"A": "1", "B": "2", "C": "3", "D": "4"}, "correct_answer": "A"},
            {"number": 2, "question": "Q2?", "options": {"A": "1", "B": "2", "C": "3", "D": "4"}, "correct_answer": "B"},
        ]
        
        create_quiz_session("quiz-1", "session-1", questions, "Q", "A", 6)
        
        submit_quiz_answer("quiz-1", 1, "A")
        submit_quiz_answer("quiz-1", 2, "B")
        
        result = complete_quiz("quiz-1")
        
        assert result['success'] == True
        assert result['score'] == 100.0
        assert result['correct_answers'] == 2
        assert result['total_questions'] == 2

    def test_complete_quiz_partial(self):
        """Test completing quiz with partial score"""
        from services.memory.conversation_memory import (
            create_quiz_session, submit_quiz_answer, complete_quiz
        )
        
        questions = [
            {"number": 1, "question": "Q1?", "options": {"A": "1", "B": "2"}, "correct_answer": "A"},
            {"number": 2, "question": "Q2?", "options": {"A": "1", "B": "2"}, "correct_answer": "B"},
        ]
        
        create_quiz_session("quiz-1", "session-1", questions, "Q", "A", 6)
        
        submit_quiz_answer("quiz-1", 1, "A")
        
        result = complete_quiz("quiz-1")
        
        assert result['success'] == True
        assert result['score'] == 50.0
        assert result['correct_answers'] == 1

    def test_get_previous_quiz_questions(self):
        """Test getting previous quiz questions"""
        from services.memory.conversation_memory import (
            create_quiz_session, get_previous_quiz_questions
        )
        
        questions = [
            {"number": 1, "question": "Q1?", "options": {"A": "1", "B": "2"}, "correct_answer": "A"},
        ]
        
        create_quiz_session("quiz-1", "session-1", questions, "Source Q", "Source A", 6)
        
        previous = get_previous_quiz_questions("session-1")
        
        assert "Source Q" in previous or len(previous) >= 1


class TestSessionEviction:
    """Test session limits and eviction"""

    def test_max_turns_per_session(self):
        """Test that session turns are limited"""
        from services.memory.conversation_memory import append_turn, get_session_history, MAX_TURNS_PER_SESSION
        
        for i in range(MAX_TURNS_PER_SESSION + 10):
            append_turn(
                session_id="session-evict",
                query=f"Q{i}",
                answer=f"A{i}",
                subject="science",
                grade=6
            )
        
        history = get_session_history("session-evict")
        
        assert len(history) <= MAX_TURNS_PER_SESSION
