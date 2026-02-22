#!/usr/bin/env python3
"""
FastAPI server for NCERT Doubt Solver RAG Pipeline
Single endpoint: POST /query with grade, subject, and query parameters
"""

import os
import sys
import time
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from dotenv import load_dotenv
    load_dotenv(project_root / ".env")
except ImportError:
    pass

from services.retrieval.vector_store import VectorStore
from services.orchestration.rag_orchestrator import RAGOrchestrator
from services.llm.mistral_service import MistralConfig
from services.memory.conversation_memory import (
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
from services.ingestion.document_processor import process_uploaded_file
from services.mindmap.mindmap_generator import MindmapGenerator, generate_mindmap_from_content

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ========================
# Request/Response Models
# ========================
class QueryRequest(BaseModel):
    """Request model for RAG query"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "What is photosynthesis?",
                "grade": 6,
                "subject": "science",
                "language": "english",
                "top_k": 5,
                "session_id": "optional-uuid",
                "explanation_mode": "quick",
                "difficulty_level": "intermediate",
            }
        }
    )
    query: str
    grade: int
    subject: str
    language: Optional[str] = "english"
    top_k: Optional[int] = 5
    session_id: Optional[str] = None
    explanation_mode: Optional[str] = "quick"  # quick | step_by_step | example_based
    difficulty_level: Optional[str] = "intermediate"  # beginner | intermediate | advanced


class Citation(BaseModel):
    """Citation information from retrieved chunks"""
    chapter: str
    page: int
    distance: float


class RetrievedChunk(BaseModel):
    """Retrieved chunk from vector store"""
    chunk_id: str
    text: str
    metadata: dict
    distance: float


class QueryResponse(BaseModel):
    """Response model for RAG query"""
    answer: str
    grade: int
    subject: str
    language: str
    confidence: float
    citations: List[Citation]
    retrieved_chunks: List[RetrievedChunk]
    tokens_used: Optional[int] = None
    model: str = "Mistral-7B-Instruct-v0.2"
    suggested_clarification: Optional[str] = None
    follow_up_question: Optional[str] = None


class ModelInfo(BaseModel):
    """Model information"""
    model: str
    quantization: str
    size_gb: float
    context_window: int
    gpu_enabled: bool
    gpu_type: str
    n_gpu_layers: int


class MarkConfusionRequest(BaseModel):
    """Request to record self-reported confusion"""
    topic: str
    confusion_level: Optional[str] = "medium"  # low | medium | high
    reason: Optional[str] = None
    session_id: Optional[str] = None


class QuizGenerateRequest(BaseModel):
    """Request to generate MCQ quiz from a previous Q&A"""
    session_id: Optional[str] = None
    question: Optional[str] = None
    answer: Optional[str] = None
    grade: Optional[int] = 6
    language: Optional[str] = "english"
    num_questions: Optional[int] = 5


class QuizAnswerRequest(BaseModel):
    """Request to submit an answer for a quiz question"""
    quiz_id: str
    question_number: int
    selected_option: str  # A, B, C, or D


class QuizCompleteRequest(BaseModel):
    """Request to complete a quiz and get results"""
    quiz_id: str


class MindmapGenerateRequest(BaseModel):
    """Request to generate a visual mindmap for a topic"""
    topic: Optional[str] = None
    session_id: Optional[str] = None
    question: Optional[str] = None
    answer: Optional[str] = None
    grade: Optional[int] = 6
    language: Optional[str] = "english"
    max_branches: Optional[int] = 6
    max_subbranches: Optional[int] = 4


# ========================
# Initialize FastAPI App
# ========================
app = FastAPI(
    title="NCERT Doubt Solver - RAG API",
    description="FastAPI endpoint for NCERT doubt solving using RAG (Retrieval-Augmented Generation)",
    version="1.0.0"
)

# Add CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances (initialized on startup)
rag_orchestrator: Optional[RAGOrchestrator] = None
vector_store: Optional[VectorStore] = None

# In-memory list of uploaded materials (for GET /materials). Replace with DB when needed.
uploaded_materials: List[Dict[str, Any]] = []


# ========================
# Startup/Shutdown Events
# ========================
@app.on_event("startup")
async def startup_event():
    """Initialize RAG components on startup"""
    global rag_orchestrator, vector_store
    
    test_mode = os.getenv("TEST_MODE", "").strip().lower() in ("1", "true", "yes")
    if test_mode:
        logger.info("🚀 Starting in TEST_MODE (RAG/LLM skipped for TestSprite/CI)")
        return
    
    try:
        logger.info("🚀 Starting up RAG API...")
        
        # Initialize vector store: prefer env, then try known locations
        vector_store_path = os.getenv("VECTOR_STORE_PATH")
        if vector_store_path:
            vector_store_path = Path(vector_store_path)
            if not vector_store_path.is_absolute():
                vector_store_path = project_root / vector_store_path
        else:
            vector_store_path = project_root / "data" / "chroma_db"
        if not vector_store_path.exists():
            alt_path = project_root / "services" / "retrieval" / "data" / "chroma_db"
            if alt_path.exists():
                vector_store_path = alt_path
                logger.info(f"Using alternate vector store path: {vector_store_path}")
        logger.info(f"Initializing vector store at {vector_store_path}...")
        vector_store = VectorStore(persist_directory=str(vector_store_path))
        logger.info("✓ Vector store initialized")
        
        # Initialize RAG orchestrator
        logger.info("Initializing RAG orchestrator...")
        mistral_config = MistralConfig(
            model_path=str(project_root / "models" / "mistral-7b-instruct-v0.2.gguf")
        )
        
        # Use multilingual embedding model that matches rebuilt vector store
        embedding_model = "intfloat/multilingual-e5-large"  # 1024 dimensions, multilingual
        logger.info(f"Using embedding model: {embedding_model} (multilingual, 1024 dims)")
        
        rag_orchestrator = RAGOrchestrator(
            embedding_model_name=embedding_model,
            vector_store=vector_store,
            use_mistral=True,
            mistral_config=mistral_config
        )
        logger.info("✓ RAG orchestrator initialized")
        logger.info("✅ RAG API ready!")
        
    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 Shutting down RAG API...")
    if vector_store:
        vector_store.persist()
    logger.info("✓ Cleanup complete")


# ========================
# API Endpoints
# ========================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API status"""
    return {
        "status": "online",
        "service": "NCERT Doubt Solver - RAG API",
        "version": "1.0.0",
        "endpoints": {
            "query": "POST /query",
            "materials_upload": "POST /materials/upload",
            "materials_list": "GET /materials",
            "model_info": "GET /model-info",
            "health": "GET /health",
            "insights_frequently_asked": "GET /insights/frequently-asked",
            "insights_confusion_areas": "GET /insights/confusion-areas",
            "insights_mark_confusion": "POST /insights/mark-confusion",
            "insights_history": "GET /insights/history",
            "quiz_generate": "POST /quiz/generate",
            "docs": "GET /docs"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "vector_store_ready": vector_store is not None,
        "llm_ready": rag_orchestrator is not None,
        "total_documents": vector_store.collection.count() if vector_store else 0,
    }


@app.post("/query", response_model=QueryResponse, tags=["RAG Query"])
async def process_query(request: QueryRequest) -> QueryResponse:
    """
    Process a query using the RAG pipeline.
    
    **Parameters:**
    - **query**: The student's question (string)
    - **grade**: Grade level (5-10)
    - **subject**: Subject name (e.g., "science", "mathematics", "english")
    - **language**: Response language (optional, default: "english")
    - **top_k**: Number of chunks to retrieve (optional, default: 5)
    
    **Returns:**
    - **answer**: Generated answer from Mistral LLM
    - **citations**: Source citations from NCERT textbooks
    - **retrieved_chunks**: Retrieved context chunks
    - **confidence**: Confidence score of the answer
    - **tokens_used**: Number of tokens used by LLM
    """
    
    if rag_orchestrator is None:
        raise HTTPException(
            status_code=503,
            detail="RAG orchestrator not initialized"
        )
    
    try:
        # Prefer request language; else detect from query (Hindi if non-ASCII)
        detected_lang = "hindi" if not request.query.isascii() else "english"
        if request.language and str(request.language).lower() in ("hindi", "hi"):
            pipeline_language = "hindi"
        else:
            pipeline_language = detected_lang
        response_language = pipeline_language
        
        # Reduce top_k for Hindi to avoid context overflow (Hindi text is longer)
        adjusted_top_k = min(request.top_k, 5) if pipeline_language == "hindi" else request.top_k
        
        # Multi-turn: get previous turns for this session (in-memory)
        previous_turns: List[Dict[str, Any]] = []
        if request.session_id:
            previous_turns = get_session_history(request.session_id, last_n=10)
        
        explanation_mode = (request.explanation_mode or "quick").lower()
        if explanation_mode not in ("quick", "step_by_step", "example_based"):
            explanation_mode = "quick"
        difficulty_level = (request.difficulty_level or "intermediate").lower()
        if difficulty_level not in ("beginner", "intermediate", "advanced"):
            difficulty_level = "intermediate"
        
        logger.info(f"Processing query: '{request.query}' (Grade {request.grade}, {request.subject}, Language: {pipeline_language}, mode={explanation_mode}, difficulty={difficulty_level}, top_k: {adjusted_top_k})")
        
        # Process query through RAG pipeline
        rag_response = rag_orchestrator.process_query(
            query=request.query,
            grade=request.grade,
            subject=request.subject,
            top_k=adjusted_top_k,
            language=pipeline_language,
            explanation_mode=explanation_mode,
            difficulty_level=difficulty_level,
            previous_turns=previous_turns,
        )
        
        # Format citations (safe int for page)
        def _safe_page(m: dict) -> int:
            p = m.get('page_num', m.get('page', -1))
            try:
                return int(p) if p not in (None, 'Unknown', '') else -1
            except (TypeError, ValueError):
                return -1

        citations = [
            Citation(
                chapter=chunk.get('metadata', {}).get('chapter', 'Unknown'),
                page=_safe_page(chunk.get('metadata', {})),
                distance=chunk.get('distance', 0.0)
            )
            for chunk in rag_response.retrieved_chunks
        ]
        
        # Format retrieved chunks
        retrieved_chunks = [
            RetrievedChunk(
                chunk_id=chunk['chunk_id'],
                text=chunk['text'],
                metadata=chunk['metadata'],
                distance=chunk['distance']
            )
            for chunk in rag_response.retrieved_chunks
        ]
        
        # Get tokens used from LLM service
        tokens_used = 0
        if hasattr(rag_orchestrator.llm_service, 'config'):
            tokens_used = rag_orchestrator.llm_service.config.max_tokens
        
        # Store turn in conversation memory for multi-turn and insights (in-memory)
        if request.session_id:
            append_turn(
                session_id=request.session_id,
                query=request.query,
                answer=rag_response.answer,
                subject=request.subject,
                grade=request.grade,
            )
        
        logger.info("✓ Query processed successfully")
        
        return QueryResponse(
            answer=rag_response.answer,
            grade=request.grade,
            subject=request.subject,
            language=response_language,
            confidence=rag_response.confidence,
            citations=citations,
            retrieved_chunks=retrieved_chunks,
            tokens_used=tokens_used,
            model="Mistral-7B-Instruct-v0.2",
            suggested_clarification=getattr(rag_response, "suggested_clarification", None),
            follow_up_question=getattr(rag_response, "follow_up_question", None),
        )
        
    except Exception as e:
        logger.error(f"❌ Query processing failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Query processing failed: {str(e)}"
        )


@app.get("/model-info", response_model=ModelInfo, tags=["Model Info"])
async def get_model_info():
    """
    Get information about the LLM model being used.
    
    **Returns:**
    - Model name and version
    - Quantization details
    - GPU acceleration status
    - Context window size
    """
    
    if rag_orchestrator is None or rag_orchestrator.llm_service is None:
        raise HTTPException(
            status_code=503,
            detail="LLM service not initialized"
        )
    
    try:
        model_info = rag_orchestrator.llm_service.get_model_info()
        
        return ModelInfo(
            model=model_info['model'],
            quantization=model_info['quantization'],
            size_gb=model_info['size_gb'],
            context_window=model_info['context_window'],
            gpu_enabled=model_info['gpu_enabled'],
            gpu_type=model_info['gpu_type'],
            n_gpu_layers=model_info['n_gpu_layers']
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to get model info: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get model info: {str(e)}"
        )


# ========================
# Student Insights (in-memory; use PostgreSQL for persistence)
# ========================

@app.get("/insights/frequently-asked", tags=["Insights"])
async def insights_frequently_asked(top_n: int = Query(10, ge=1, le=50)):
    """Get frequently asked topics (by subject/grade). In-memory only."""
    return {"frequently_asked_topics": get_frequently_asked_topics(top_n=top_n)}


@app.get("/insights/confusion-areas", tags=["Insights"])
async def insights_confusion_areas():
    """Get self-reported confusion areas. In-memory only."""
    return {"confusion_areas": get_confusion_areas()}


@app.post("/insights/mark-confusion", tags=["Insights"])
async def insights_mark_confusion(body: MarkConfusionRequest):
    """Record a self-reported confusion area (topic, level, reason)."""
    result = mark_confusion(
        topic=body.topic,
        confusion_level=body.confusion_level or "medium",
        reason=body.reason,
        session_id=body.session_id,
    )
    return result


@app.get("/insights/history", tags=["Insights"])
async def insights_history(session_id: str = Query(..., description="Session ID")):
    """Get learning history (Q&A turns) for a session. In-memory only."""
    history = get_learning_history(session_id)
    return {"session_id": session_id, "turns": history}


# ========================
# Quiz: MCQ with 4 options, submit answers, get results, retake with different questions
# ========================

@app.post("/quiz/generate", tags=["Quiz"])
async def quiz_generate(body: QuizGenerateRequest):
    """
    Generate an MCQ quiz with 4 options (A, B, C, D) per question.
    Returns quiz_id for tracking answers. Use /quiz/answer to submit, /quiz/complete to finish.
    Provide session_id (uses last Q&A) or both question and answer.
    For retake, pass session_id - it will avoid previously asked questions.
    """
    if rag_orchestrator is None or rag_orchestrator.llm_service is None:
        raise HTTPException(status_code=503, detail="LLM service not initialized")
    question = body.question
    answer = body.answer
    session_id = body.session_id or f"quiz-session-{int(time.time())}"
    
    if body.session_id:
        history = get_session_history(body.session_id, last_n=1)
        if not history:
            raise HTTPException(
                status_code=400,
                detail="No previous Q&A found for this session_id. Ask a question first, then request a quiz.",
            )
        last = history[-1]
        question = question or last.get("query", "")
        answer = answer or last.get("answer", "")
    if not question or not answer:
        raise HTTPException(
            status_code=400,
            detail="Provide session_id (to use last Q&A) or both question and answer.",
        )
    grade = body.grade or 6
    language = (body.language or "english").lower()
    num_questions = min(max(1, body.num_questions or 5), 10)
    
    # Get previous questions to avoid repetition (for retake)
    previous_questions = get_previous_quiz_questions(session_id)
    
    result = rag_orchestrator.llm_service.generate_quiz_questions(
        question=question,
        answer=answer,
        grade=grade,
        language=language,
        num_questions=num_questions,
        previous_questions=previous_questions,
    )
    if not result["success"]:
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Quiz generation failed"),
        )
    
    # Create quiz session
    import uuid
    quiz_id = f"quiz_{uuid.uuid4().hex[:8]}"
    create_quiz_session(
        quiz_id=quiz_id,
        session_id=session_id,
        questions=result["questions"],
        source_question=question,
        source_answer=answer,
        grade=grade,
        language=language,
    )
    
    return {
        "quiz_id": quiz_id,
        "session_id": session_id,
        "questions": result["questions"],
        "source_question": question[:200] + ("..." if len(question) > 200 else ""),
        "grade": grade,
        "language": language,
        "num_questions": len(result["questions"]),
        "instructions": "Submit answers to /quiz/answer, then /quiz/complete to get results.",
    }


@app.post("/quiz/answer", tags=["Quiz"])
async def quiz_answer(body: QuizAnswerRequest):
    """
    Submit an answer for a quiz question.
    Returns whether the answer is correct (but doesn't reveal correct answer until quiz is complete).
    """
    result = submit_quiz_answer(
        quiz_id=body.quiz_id,
        question_number=body.question_number,
        selected_option=body.selected_option,
    )
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to submit answer"))
    
    # Don't reveal correct answer yet - just confirm if correct or not
    return {
        "success": True,
        "question_number": body.question_number,
        "is_correct": result["is_correct"],
        "message": "Correct!" if result["is_correct"] else "Incorrect. Continue with next question.",
    }


@app.post("/quiz/complete", tags=["Quiz"])
async def quiz_complete(body: QuizCompleteRequest):
    """
    Complete the quiz and get full results with score, wrong answers, and correct answers.
    Shows each question with user's answer vs correct answer.
    """
    result = complete_quiz(body.quiz_id)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to complete quiz"))
    
    return {
        "quiz_id": body.quiz_id,
        "score": result["score"],
        "total_questions": result["total_questions"],
        "correct_answers": result["correct_answers"],
        "results": result["results"],
        "message": f"You scored {result['correct_answers']}/{result['total_questions']} ({result['score']:.0f}%). Use /quiz/generate with same session_id to retake with different questions.",
    }


@app.get("/quiz/{quiz_id}", tags=["Quiz"])
async def get_quiz(quiz_id: str):
    """Get quiz session details (questions, current answers, status)."""
    quiz = get_quiz_session(quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz session not found")
    
    # Don't include correct answers in response (to prevent cheating)
    questions_for_display = []
    for q in quiz["questions"]:
        questions_for_display.append({
            "number": q["number"],
            "question": q["question"],
            "options": q["options"],
            "user_answer": quiz["user_answers"].get(q["number"]),
        })
    
    return {
        "quiz_id": quiz_id,
        "session_id": quiz["session_id"],
        "questions": questions_for_display,
        "completed": quiz.get("completed", False),
        "score": quiz.get("score"),
        "num_answered": len(quiz["user_answers"]),
        "total_questions": len(quiz["questions"]),
    }


# ========================
# Mindmap: Visual learning mindmap generation
# ========================

@app.post("/mindmap/generate", tags=["Mindmap"])
async def mindmap_generate(body: MindmapGenerateRequest):
    """
    Generate a visual mindmap for a topic/question.
    Returns JSON structure ready for frontend rendering with libraries like:
    - react-mindmap
    - d3.js
    - mermaid.js
    - vis.js
    
    Provide either:
    - topic: Direct topic name
    - session_id: Uses last Q&A from session
    - question + answer: Custom content
    
    Similar to Google NotebookLM's mindmap feature.
    """
    topic = body.topic
    context = body.answer
    
    # If session_id provided, get last Q&A
    if body.session_id:
        history = get_session_history(body.session_id, last_n=1)
        if history:
            last = history[-1]
            topic = topic or last.get("query", "")
            context = context or last.get("answer", "")
    
    # If question provided but no answer, try to get from session
    if body.question and not context and body.session_id:
        history = get_session_history(body.session_id, last_n=1)
        if history:
            context = history[-1].get("answer", "")
    
    # Use question as topic if no topic specified
    if not topic:
        topic = body.question or "Untitled Topic"
    
    # Get LLM service if available
    llm_service = None
    if rag_orchestrator and rag_orchestrator.llm_service:
        llm_service = rag_orchestrator.llm_service
    
    # Generate mindmap
    generator = MindmapGenerator(llm_service=llm_service)
    mindmap = generator.generate_mindmap(
        topic=topic,
        context=context,
        grade=body.grade or 6,
        language=body.language or "english",
        max_branches=body.max_branches or 6,
        max_subbranches=body.max_subbranches or 4,
    )
    
    return {
        "success": True,
        "mindmap": mindmap,
        "topic": topic,
        "grade": body.grade,
        "language": body.language,
        "rendering_hint": "Use libraries like react-mindmap, d3.js, or mermaid.js to render this structure",
    }


@app.get("/mindmap/templates", tags=["Mindmap"])
async def mindmap_templates():
    """Get example mindmap rendering templates for frontend integration."""
    return {
        "templates": {
            "react_mindmap": {
                "description": "Use with react-mindmap library",
                "example_import": "import Mindmap from 'react-mindmap'",
                "data_key": "mindmap",
            },
            "d3_js": {
                "description": "Use with D3.js for custom visualization",
                "structure": "Hierarchical tree with central_node as root",
            },
            "mermaid": {
                "description": "Convert to Mermaid diagram syntax",
                "example": "graph TD\n    A[Central] --> B[Branch 1]\n    B --> C[Sub 1]",
            },
        },
        "data_structure": {
            "central_node": {"id": "string", "label": "string", "is_central": "boolean"},
            "branches": [
                {
                    "id": "string",
                    "label": "string", 
                    "color": "hex color",
                    "sub_branches": [{"id": "string", "label": "string"}]
                }
            ]
        }
    }


# ========================
# Materials upload (class notes, PDFs, textbooks) for RAG context
# ========================

@app.post("/materials/upload", tags=["Materials"])
async def upload_material(
    file: UploadFile = File(..., description="PDF or TXT file"),
    grade: Optional[str] = Form(None, description="Grade level - optional"),
    subject: Optional[str] = Form(None, description="Subject - optional"),
    language: Optional[str] = Form(None, description="Language - optional"),
    session_id: Optional[str] = Form(None, description="Session ID - optional"),
    material_type: Optional[str] = Form(None, description="Material type - optional"),
):
    """
    Upload a file (PDF or TXT) to use as context for doubt resolution.
    """
    if rag_orchestrator is None or vector_store is None:
        raise HTTPException(status_code=503, detail="RAG or vector store not initialized")
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename required")
    suffix = Path(file.filename).suffix.lower()
    if suffix not in (".pdf", ".txt"):
        raise HTTPException(status_code=400, detail="Only .pdf and .txt files are supported")
    
    # Set defaults for optional fields
    actual_grade = 6  # Default grade
    if grade:
        try:
            actual_grade = int(grade)
        except ValueError:
            pass  # Keep default if not a valid integer
    
    actual_subject = subject if subject else "general"
    actual_language = language if language else "english"
    actual_material_type = material_type if material_type else "class_notes"
    
    try:
        content = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {e}")
    
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 50 MB)")
    
    try:
        chunks = process_uploaded_file(
            file_content=content,
            filename=file.filename,
            grade=actual_grade,
            subject=actual_subject,
            language=actual_language,
            session_id=session_id,
            material_type=actual_material_type,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Document processing failed")
        raise HTTPException(status_code=500, detail=f"Processing failed: {e}")
    if not chunks:
        return {
            "material_id": None,
            "filename": file.filename,
            "chunks_created": 0,
            "status": "no_content",
            "message": "No text could be extracted from the file.",
        }
    try:
        texts = [c["text"] for c in chunks]
        embeddings = rag_orchestrator.embedding_model.encode(
            texts, batch_size=8, convert_to_numpy=True, show_progress_bar=True
        )
        for c, emb in zip(chunks, embeddings):
            c["embedding"] = emb.tolist()
        vector_store.add_chunks(chunks)
    except Exception as e:
        logger.exception("Embedding or index failed")
        raise HTTPException(status_code=500, detail=f"Embedding failed: {e}")
    import time
    material_id = f"upload_{session_id or 'default'}_{Path(file.filename).stem}_{int(time.time())}"
    uploaded_materials.append({
        "material_id": material_id,
        "filename": file.filename,
        "chunks_created": len(chunks),
        "grade": actual_grade,
        "subject": actual_subject,
        "language": actual_language,
        "material_type": actual_material_type,
        "session_id": session_id,
    })
    logger.info(f"Uploaded {file.filename}: {len(chunks)} chunks")
    return {
        "material_id": material_id,
        "filename": file.filename,
        "chunks_created": len(chunks),
        "status": "ready",
        "message": "File processed and added to RAG context. Use the same grade/subject/language when querying to retrieve from this material.",
    }


@app.get("/materials", tags=["Materials"])
async def list_materials(
    session_id: Optional[str] = Query(None, description="Filter by session"),
):
    """List uploaded materials (in-memory). Use same grade/subject when querying to include them."""
    items = uploaded_materials
    if session_id is not None:
        items = [m for m in items if m.get("session_id") == session_id]
    return {"materials": items, "total_count": len(items)}


# ========================
# Error Handlers
# ========================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


# ========================
# Run Server
# ========================

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting NCERT Doubt Solver - RAG API")
    logger.info("📚 API Documentation: http://localhost:8000/docs")
    logger.info("🔍 Alternative Docs: http://localhost:8000/redoc")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
