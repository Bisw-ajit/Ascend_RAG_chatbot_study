# In-memory conversation and insights (no DB). Replace with PostgreSQL when persisting.

from .conversation_memory import (
    conversation_store,
    get_session_history,
    append_turn,
    get_frequently_asked_topics,
    get_confusion_areas,
    mark_confusion,
    get_learning_history,
    # Quiz session functions
    create_quiz_session,
    get_quiz_session,
    submit_quiz_answer,
    complete_quiz,
    get_previous_quiz_questions,
)

__all__ = [
    "conversation_store",
    "get_session_history",
    "append_turn",
    "get_frequently_asked_topics",
    "get_confusion_areas",
    "mark_confusion",
    "get_learning_history",
    # Quiz session functions
    "create_quiz_session",
    "get_quiz_session",
    "submit_quiz_answer",
    "complete_quiz",
    "get_previous_quiz_questions",
]
