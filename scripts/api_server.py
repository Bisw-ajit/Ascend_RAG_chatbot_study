#!/usr/bin/env python3
"""
FastAPI server for NCERT Doubt Solver RAG Pipeline
Single endpoint: POST /query with grade, subject, and query parameters
"""

import sys
from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from opea_microservices.retrieval.vector_store import OPEAVectorStore
from opea_microservices.orchestration.rag_orchestrator import OPEARAGOrchestrator
from opea_microservices.llm.mistral_service import MistralConfig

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
    query: str
    grade: int
    subject: str
    language: Optional[str] = "english"
    top_k: Optional[int] = 5

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is photosynthesis?",
                "grade": 6,
                "subject": "science",
                "language": "english",
                "top_k": 5
            }
        }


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


class ModelInfo(BaseModel):
    """Model information"""
    model: str
    quantization: str
    size_gb: float
    context_window: int
    gpu_enabled: bool
    gpu_type: str
    n_gpu_layers: int


# ========================
# Initialize FastAPI App
# ========================
app = FastAPI(
    title="NCERT Doubt Solver - RAG API",
    description="FastAPI endpoint for NCERT doubt solving using RAG (Retrieval-Augmented Generation)",
    version="1.0.0"
)

# Global instances (initialized on startup)
rag_orchestrator: Optional[OPEARAGOrchestrator] = None
vector_store: Optional[OPEAVectorStore] = None


# ========================
# Startup/Shutdown Events
# ========================
@app.on_event("startup")
async def startup_event():
    """Initialize RAG components on startup"""
    global rag_orchestrator, vector_store
    
    try:
        logger.info("🚀 Starting up RAG API...")
        
        # Initialize vector store
        vector_store_path = project_root / "data" / "chroma_db"
        logger.info(f"Initializing vector store at {vector_store_path}...")
        vector_store = OPEAVectorStore(persist_directory=str(vector_store_path))
        logger.info("✓ Vector store initialized")
        
        # Initialize RAG orchestrator
        logger.info("Initializing RAG orchestrator...")
        mistral_config = MistralConfig(
            model_path=str(project_root / "models" / "mistral-7b-instruct-v0.2.gguf")
        )
        
        # Use multilingual embedding model that matches rebuilt vector store
        # Vector store was rebuilt with intfloat/multilingual-e5-large for Hindi support
        embedding_model = "intfloat/multilingual-e5-large"  # 1024 dimensions, multilingual
        logger.info(f"Using embedding model: {embedding_model} (multilingual, 1024 dims)")
        
        rag_orchestrator = OPEARAGOrchestrator(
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
            "model_info": "GET /model-info",
            "health": "GET /health",
            "docs": "GET /docs"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    if rag_orchestrator is None or vector_store is None:
        raise HTTPException(
            status_code=503,
            detail="RAG components not initialized"
        )
    
    return {
        "status": "healthy",
        "vector_store_ready": vector_store is not None,
        "llm_ready": rag_orchestrator is not None,
        "total_documents": vector_store.collection.count() if vector_store else 0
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
        # Detect language from query (simple heuristic)
        detected_lang = "hindi" if not request.query.isascii() else "english"
        
        # Use the language from request if provided, otherwise use detected language
        response_language = request.language if request.language != "english" else detected_lang
        
        # Reduce top_k for Hindi to avoid context overflow (Hindi text is longer)
        adjusted_top_k = min(request.top_k, 3) if detected_lang == "hindi" else request.top_k
        
        logger.info(f"Processing query: '{request.query}' (Grade {request.grade}, {request.subject}, Detected: {detected_lang}, Response: {response_language}, top_k: {adjusted_top_k})")
        
        # Process query through RAG pipeline
        rag_response = rag_orchestrator.process_query(
            query=request.query,
            grade=request.grade,
            subject=request.subject,
            top_k=adjusted_top_k,
            language=detected_lang
        )
        
        # Format citations
        citations = [
            Citation(
                chapter=chunk['metadata'].get('chapter', 'Unknown'),
                page=int(chunk['metadata'].get('page_num', -1)),
                distance=chunk['distance']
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
            model="Mistral-7B-Instruct-v0.2"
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
