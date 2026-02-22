"""
In-memory conversation memory and lightweight student insights.
No database: data is per-process and lost on restart. Use PostgreSQL for persistence when needed.
"""

from typing import Dict, List, Optional, Any
from collections import defaultdict
import time
import logging

logger = logging.getLogger(__name__)

# Max turns per session to keep context window bounded
MAX_TURNS_PER_SESSION = 20
# Max sessions to retain (LRU-style eviction could be added)
MAX_SESSIONS = 1000

# --- Conversation store: session_id -> list of {query, answer, subject, grade, created_at}
_conversations: Dict[str, List[Dict[str, Any]]] = {}

# --- Frequently asked: (subject, grade) -> count (derived from queries)
_faq_counts: Dict[tuple, int] = defaultdict(int)

# --- Self-reported confusion: list of {topic, level, reason, session_id, created_at}
_confusion_areas: List[Dict[str, Any]] = []

# Expose store for direct access if needed
conversation_store = _conversations


def append_turn(
    session_id: str,
    query: str,
    answer: str,
    subject: str,
    grade: int,
) -> None:
    """Append a Q&A turn to the session. Evict old sessions if over limit."""
    if session_id not in _conversations:
        if len(_conversations) >= MAX_SESSIONS:
            # Remove oldest session (first key)
            oldest = next(iter(_conversations))
            del _conversations[oldest]
            logger.info(f"Evicted session {oldest} (max sessions={MAX_SESSIONS})")
        _conversations[session_id] = []
    turns = _conversations[session_id]
    turns.append({
        "query": query,
        "answer": answer,
        "subject": subject,
        "grade": grade,
        "created_at": time.time(),
    })
    if len(turns) > MAX_TURNS_PER_SESSION:
        _conversations[session_id] = turns[-MAX_TURNS_PER_SESSION:]
    # Track for frequently asked (by subject + grade as proxy for "topic")
    _faq_counts[(subject, grade)] += 1


def get_session_history(
    session_id: str,
    last_n: int = 10,
) -> List[Dict[str, Any]]:
    """Return last N turns for the session for context. Empty if no session."""
    if not session_id or session_id not in _conversations:
        return []
    turns = _conversations[session_id]
    return turns[-last_n:] if last_n else turns


def get_learning_history(session_id: str) -> List[Dict[str, Any]]:
    """Learning history for a session (same as session history, for insights panel)."""
    if not session_id or session_id not in _conversations:
        return []
    return list(_conversations[session_id])


def get_frequently_asked_topics(top_n: int = 10) -> List[Dict[str, Any]]:
    """Frequently asked topics (by subject + grade count). In-memory only."""
    items = [
        {"subject": s, "grade": g, "question_count": c}
        for (s, g), c in _faq_counts.items()
    ]
    items.sort(key=lambda x: -x["question_count"])
    return items[:top_n]


def get_confusion_areas() -> List[Dict[str, Any]]:
    """Self-reported confusion areas. In-memory only."""
    return list(_confusion_areas)


def mark_confusion(
    topic: str,
    confusion_level: str = "medium",
    reason: Optional[str] = None,
    session_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Record a self-reported confusion area."""
    entry = {
        "topic": topic,
        "confusion_level": confusion_level,
        "reason": reason or "",
        "session_id": session_id or "",
        "created_at": time.time(),
    }
    _confusion_areas.append(entry)
    return {"message": "Confusion area recorded", "topic": topic}


# ========================
# Quiz Session Storage
# ========================

# Quiz sessions: quiz_id -> {session_id, questions, user_answers, score, created_at}
_quiz_sessions: Dict[str, Dict[str, Any]] = {}

# Quiz question history per session: session_id -> list of question texts (to avoid repetition)
_quiz_question_history: Dict[str, List[str]] = {}


def create_quiz_session(
    quiz_id: str,
    session_id: str,
    questions: List[Dict[str, Any]],
    source_question: str,
    source_answer: str,
    grade: int = 6,
    language: str = "english",
) -> Dict[str, Any]:
    """Create a new quiz session with questions."""
    _quiz_sessions[quiz_id] = {
        "session_id": session_id,
        "questions": questions,
        "user_answers": {},  # question_number -> selected_option
        "source_question": source_question,
        "source_answer": source_answer,
        "grade": grade,
        "language": language,
        "score": None,
        "created_at": time.time(),
        "completed": False,
    }
    # Track question texts for this session to avoid repetition
    if session_id not in _quiz_question_history:
        _quiz_question_history[session_id] = []
    for q in questions:
        _quiz_question_history[session_id].append(q.get("question", ""))
    return _quiz_sessions[quiz_id]


def get_quiz_session(quiz_id: str) -> Optional[Dict[str, Any]]:
    """Get quiz session by ID."""
    return _quiz_sessions.get(quiz_id)


def submit_quiz_answer(
    quiz_id: str,
    question_number: int,
    selected_option: str,
) -> Dict[str, Any]:
    """Submit an answer for a question in a quiz session."""
    quiz = _quiz_sessions.get(quiz_id)
    if not quiz:
        return {"success": False, "error": "Quiz session not found"}
    if quiz.get("completed"):
        return {"success": False, "error": "Quiz already completed"}
    
    quiz["user_answers"][question_number] = selected_option.upper()
    
    # Find the question to check if correct
    question = None
    for q in quiz["questions"]:
        if q["number"] == question_number:
            question = q
            break
    
    if not question:
        return {"success": False, "error": "Question not found"}
    
    is_correct = selected_option.upper() == question["correct_answer"]
    
    return {
        "success": True,
        "is_correct": is_correct,
        "correct_answer": question["correct_answer"] if not is_correct else None,
        "question_number": question_number,
    }


def complete_quiz(quiz_id: str) -> Dict[str, Any]:
    """Mark quiz as complete and calculate score."""
    quiz = _quiz_sessions.get(quiz_id)
    if not quiz:
        return {"success": False, "error": "Quiz session not found"}
    
    total = len(quiz["questions"])
    correct = 0
    results = []
    
    for q in quiz["questions"]:
        q_num = q["number"]
        user_ans = quiz["user_answers"].get(q_num)
        correct_ans = q["correct_answer"]
        is_correct = user_ans == correct_ans
        if is_correct:
            correct += 1
        
        results.append({
            "question_number": q_num,
            "question": q["question"],
            "options": q["options"],
            "user_answer": user_ans,
            "correct_answer": correct_ans,
            "is_correct": is_correct,
        })
    
    score = (correct / total) * 100 if total > 0 else 0
    quiz["score"] = score
    quiz["completed"] = True
    quiz["completed_at"] = time.time()
    
    return {
        "success": True,
        "quiz_id": quiz_id,
        "score": score,
        "total_questions": total,
        "correct_answers": correct,
        "results": results,
    }


def get_previous_quiz_questions(session_id: str) -> List[str]:
    """Get list of previously asked quiz questions for a session (to avoid repetition)."""
    return _quiz_question_history.get(session_id, [])
