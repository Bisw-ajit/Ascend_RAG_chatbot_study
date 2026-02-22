# NCERT Doubt Solver - Complete Project Overview

> A production-ready AI-powered doubt resolution system for NCERT students using RAG (Retrieval-Augmented Generation) with local LLM inference.

---

## Table of Contents

1. [Project Summary](#project-summary)
2. [Key Features](#key-features)
3. [Technology Stack](#technology-stack)
4. [System Architecture](#system-architecture)
5. [Project Structure](#project-structure)
6. [Core Components](#core-components)
7. [API Endpoints](#api-endpoints)
8. [Data Flow](#data-flow)
9. [Installation & Setup](#installation--setup)
10. [Configuration](#configuration)
11. [Usage Examples](#usage-examples)
12. [Performance Metrics](#performance-metrics)
13. [Current Limitations](#current-limitations)
14. [Future Roadmap](#future-roadmap)

---

## Project Summary

**NCERT Doubt Solver** is an intelligent tutoring system designed to help students (Grades 5-10) get accurate, syllabus-aligned answers to their academic questions. The system uses:

- **RAG (Retrieval-Augmented Generation)** to fetch relevant content from NCERT textbooks
- **Mistral-7B LLM** running locally for answer generation
- **ChromaDB** for vector storage and semantic search
- **FastAPI** backend with RESTful endpoints

### Problem It Solves

- Students often get generic or incorrect answers from AI chatbots
- No citation of sources makes verification difficult
- Language barriers (Hindi/English) in education
- Lack of adaptive explanations based on student level

### Solution Approach

- Answers are **grounded only in NCERT textbooks** - no hallucinations
- **Source citations** included in every response
- **Multi-language support** (English & Hindi)
- **Adaptive explanations** (quick, step-by-step, example-based)
- **Confidence scoring** with limitations clearly stated

---

## Key Features

### ✅ Core Features (Implemented)

| Feature | Description | Status |
|---------|-------------|--------|
| **RAG-based Answering** | Retrieves relevant content from NCERT textbooks before generating answers | ✅ Done |
| **Source Citations** | Every answer includes citations like `[Source 1, Page: 54]` | ✅ Done |
| **Grade-Specific Responses** | Filters content by grade (5-10) for age-appropriate answers | ✅ Done |
| **Subject Filtering** | Supports science, mathematics, english, social studies, hindi | ✅ Done |
| **Multi-Language Support** | English and Hindi responses with proper citations | ✅ Done |
| **Adaptive Explanations** | Three modes: quick, step-by-step, example-based | ✅ Done |
| **Difficulty Levels** | Beginner, intermediate, advanced | ✅ Done |
| **Conversational Memory** | Multi-turn dialogue with session tracking | ✅ Done |
| **Confidence Scoring** | LLM states confidence level and limitations | ✅ Done |
| **Student Insights** | Frequently asked topics, confusion areas, learning history | ✅ Done |
| **MCQ Quiz Generation** | Generate quizzes from Q&A with answer submission | ✅ Done |
| **Mindmap Generation** | Visual mindmaps for topics (like Google NotebookLM) | ✅ Done |
| **Materials Upload** | Upload PDFs/TXT files to extend RAG context | ✅ Done |
| **GPU Acceleration** | Metal support for M2 Mac, CUDA for NVIDIA GPUs | ✅ Done |

### 🚫 Out of Scope (Current)

- User authentication (login/signup)
- Database persistence (uses in-memory storage)
- Frontend UI (API-only currently)

---

## Technology Stack

### Backend

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | FastAPI | Async REST API with automatic documentation |
| **LLM** | Mistral-7B-Instruct-v0.2 (GGUF, 4-bit quantized) | Local inference, no API keys |
| **LLM Runtime** | llama-cpp-python | Python bindings for GGUF models |
| **Vector Database** | ChromaDB | Persistent local vector storage |
| **Embedding Model** | intfloat/multilingual-e5-large | 1024-dim multilingual embeddings |
| **OCR** | pytesseract, pdf2image | PDF text extraction |
| **PDF Processing** | PyPDF2, Pillow | Document handling |

### Infrastructure

| Component | Technology | Notes |
|-----------|------------|-------|
| **Database** | None (in-memory) | PostgreSQL planned for production |
| **Vector Store** | ChromaDB (DuckDB backend) | Persistent on disk |
| **GPU** | Metal (M2 Mac) | 35 GPU layers offloaded |
| **API Server** | Uvicorn | ASGI server |

### Key Dependencies

```
# Core
fastapi==0.109.0
uvicorn==0.27.0
pydantic==2.9.2

# LLM
llama-cpp-python==0.3.2

# Embeddings & Vector DB
sentence-transformers==2.7.0
chromadb==0.5.5
torch==2.6.0

# Document Processing
pytesseract==0.3.13
pdf2image==1.17.0
PyPDF2==3.0.1
```

---

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      CLIENT REQUEST                              │
│            (Grade, Subject, Query, Language)                     │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI BACKEND                               │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │ 1. Query Preprocessing (Language detection, validation)     ││
│  │ 2. Session Management (Conversation memory)                 ││
│  │ 3. RAG Pipeline Orchestration                               ││
│  └─────────────────────────────────────────────────────────────┘│
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
┌──────────────┐    ┌─────────────────┐    ┌──────────────┐
│  Embedding   │    │   Vector DB     │    │     LLM      │
│   Model      │    │   (ChromaDB)    │    │  (Mistral)   │
│ multilingual │───▶│  Similarity     │───▶│  Generation  │
│   e5-large   │    │    Search       │    │              │
└──────────────┘    └─────────────────┘    └──────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  NCERT Textbook │
                    │   Chunks +      │
                    │   Metadata      │
                    └─────────────────┘
```

### RAG Pipeline Flow

```
1. Query Input
   └── Language detection (Hindi/English)
   └── Grade & subject filtering

2. Embedding Generation
   └── Query → 1024-dim vector (multilingual-e5-large)

3. Vector Search
   └── ChromaDB similarity search (top-k chunks)
   └── Metadata filtering (grade, subject, language)

4. Context Assembly
   └── Concatenate retrieved chunks
   └── Add source citations
   └── Max ~4000 chars context window

5. Prompt Engineering
   └── System prompt (grade-specific, language-aware)
   └── Explanation mode instructions
   └── Difficulty level adjustments
   └── Previous conversation context

6. LLM Generation
   └── Mistral-7B inference (GPU accelerated)
   └── Temperature: 0.3, Max tokens: 512

7. Response Formatting
   └── Extract answer with citations
   └── Calculate confidence score
   └── Store in conversation memory
```

---

## Project Structure

```
ncert-doubt-solver-opea/
│
├── config/                          # Configuration files
│   └── mistral_optimization.yaml    # LLM settings (temp, tokens, GPU)
│
├── data/
│   ├── chroma_db/                   # Vector database (persistent)
│   └── processed/
│       └── embeddings/              # Pre-computed embeddings
│
├── models/
│   └── mistral-7b-instruct-v0.2.gguf  # LLM weights (4.1 GB)
│
├── notebooks/                       # Jupyter notebooks for pipeline
│   ├── 01_ocr_extraction.ipynb      # PDF OCR & text extraction
│   ├── 02_chunking_metadata.ipynb   # Text chunking with metadata
│   └── 03_embeddings_vectordb.ipynb # Embedding generation & indexing
│
├── scripts/
│   ├── api_server.py                # FastAPI server (main entry point)
│   ├── run_rag_with_mistral.py      # CLI interface
│   ├── rebuild_vector_store_multilingual.py  # Rebuild vector DB
│   └── reextract_hindi_pdf.py       # Hindi PDF extraction
│
├── services/                        # Core microservices
│   │
│   ├── ingestion/
│   │   └── document_processor.py    # PDF/TXT upload processing
│   │
│   ├── llm/
│   │   └── mistral_service.py       # Mistral-7B wrapper
│   │
│   ├── memory/
│   │   └── conversation_memory.py   # Session & insight storage
│   │
│   ├── mindmap/
│   │   └── mindmap_generator.py     # Visual mindmap generation
│   │
│   ├── orchestration/
│   │   └── rag_orchestrator.py      # RAG pipeline coordinator
│   │
│   └── retrieval/
│       └── vector_store.py          # ChromaDB wrapper
│
├── utils/
│   ├── helpers.py                   # Utility functions
│   ├── logger.py                    # Logging configuration
│   └── metrics.py                   # Performance metrics
│
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
└── README.md                        # Quick start guide
```

---

## Core Components

### 1. Vector Store (`services/retrieval/vector_store.py`)

**Purpose**: Manages ChromaDB operations for storing and retrieving document embeddings.

**Key Methods**:
- `add_chunks()` - Add document chunks with embeddings
- `similarity_search()` - Find similar chunks by query embedding
- `get_collection_stats()` - Get vector DB statistics

**Metadata Structure**:
```python
{
    "grade": 6,                    # Grade level (5-10)
    "subject": "science",          # Subject name
    "language": "english",         # english | hindi
    "chapter": "Chapter 1",        # Chapter title
    "page_num": 45,                # Page number in textbook
    "source": "NCERT Class 6 Science"
}
```

### 2. Mistral Service (`services/llm/mistral_service.py`)

**Purpose**: Wrapper for Mistral-7B LLM with prompt engineering.

**Key Features**:
- GPU acceleration (Metal for M2 Mac)
- Grade-specific system prompts
- Multi-language support (Hindi/English)
- Explanation mode adaptation
- Quiz generation capability

**Configuration**:
```python
@dataclass
class MistralConfig:
    model_path: str = "models/mistral-7b-instruct-v0.2.gguf"
    n_ctx: int = 4096           # Context window
    n_threads: int = 8          # CPU threads
    n_gpu_layers: int = 35      # Metal GPU layers
    temperature: float = 0.3    # Low for deterministic
    max_tokens: int = 512       # Response length
```

### 3. RAG Orchestrator (`services/orchestration/rag_orchestrator.py`)

**Purpose**: Coordinates the entire RAG pipeline.

**Pipeline Steps**:
1. Embed query using multilingual model
2. Retrieve relevant chunks from vector store
3. Build prompt with context and instructions
4. Generate answer using Mistral
5. Calculate confidence score
6. Return structured response

### 4. Conversation Memory (`services/memory/conversation_memory.py`)

**Purpose**: In-memory storage for sessions and insights.

**Storage Types**:
- `_conversations` - Session → Q&A turns
- `_faq_counts` - (subject, grade) → count
- `_confusion_areas` - Self-reported confusion
- `_quiz_sessions` - Quiz tracking

**Note**: Data is lost on restart. PostgreSQL planned for production.

### 5. Document Processor (`services/ingestion/document_processor.py`)

**Purpose**: Process uploaded PDFs/TXT files for RAG.

**Pipeline**:
1. Extract text (OCR for scanned PDFs)
2. Chunk text (500-1000 chars)
3. Add metadata (grade, subject, language)
4. Return chunks for embedding

---

## API Endpoints

### Base URL
```
http://localhost:8000
```

### Interactive Documentation
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

### Core Endpoints

#### 1. POST `/query` - Main Query Endpoint

**Request**:
```json
{
  "query": "What is photosynthesis?",
  "grade": 6,
  "subject": "science",
  "language": "english",
  "top_k": 5,
  "session_id": "optional-session-uuid",
  "explanation_mode": "quick",
  "difficulty_level": "intermediate"
}
```

**Response**:
```json
{
  "answer": "Photosynthesis is the process by which green plants make their own food using sunlight, water, and carbon dioxide. The leaves contain a green pigment called chlorophyll which helps capture sunlight energy [Source 1, Page: 45].",
  "grade": 6,
  "subject": "science",
  "language": "english",
  "confidence": 0.92,
  "citations": [
    {
      "chapter": "Chapter 1: Life Processes",
      "page": 45,
      "distance": 0.15
    }
  ],
  "retrieved_chunks": [
    {
      "chunk_id": "chunk_001",
      "text": "Photosynthesis is...",
      "metadata": {...},
      "distance": 0.15
    }
  ],
  "tokens_used": 512,
  "model": "Mistral-7B-Instruct-v0.2"
}
```

#### 2. GET `/health` - Health Check

```json
{
  "status": "healthy",
  "vector_store_ready": true,
  "llm_ready": true,
  "total_documents": 1250
}
```

#### 3. GET `/model-info` - LLM Information

```json
{
  "model": "Mistral-7B-Instruct-v0.2",
  "quantization": "Q4_K_M (4-bit)",
  "size_gb": 4.1,
  "context_window": 4096,
  "gpu_enabled": true,
  "gpu_type": "Metal (M2 Mac)",
  "n_gpu_layers": 35
}
```

---

### Student Insights Endpoints

#### 4. GET `/insights/frequently-asked`

Returns most frequently asked topics by subject/grade.

#### 5. GET `/insights/confusion-areas`

Returns self-reported confusion areas.

#### 6. POST `/insights/mark-confusion`

```json
{
  "topic": "Neural Networks",
  "confusion_level": "medium",
  "reason": "Don't understand backpropagation",
  "session_id": "session-uuid"
}
```

#### 7. GET `/insights/history?session_id=...`

Returns Q&A turns for a session.

---

### Quiz Endpoints

#### 8. POST `/quiz/generate`

Generate MCQ quiz from previous Q&A.

```json
{
  "session_id": "session-uuid",
  "num_questions": 5,
  "language": "english"
}
```

#### 9. POST `/quiz/answer`

Submit answer for a quiz question.

```json
{
  "quiz_id": "quiz_abc123",
  "question_number": 1,
  "selected_option": "B"
}
```

#### 10. POST `/quiz/complete`

Complete quiz and get results.

---

### Mindmap Endpoints

#### 11. POST `/mindmap/generate`

Generate visual mindmap for a topic.

```json
{
  "topic": "Photosynthesis",
  "session_id": "session-uuid",
  "grade": 6,
  "language": "english"
}
```

**Response Structure**:
```json
{
  "mindmap": {
    "central_node": {"id": "photosynthesis", "label": "Photosynthesis"},
    "branches": [
      {
        "id": "definition",
        "label": "Definition",
        "color": "#4CAF50",
        "sub_branches": [...]
      }
    ]
  }
}
```

---

### Materials Endpoints

#### 12. POST `/materials/upload`

Upload PDF/TXT to extend RAG context.

**Form Data**:
- `file`: PDF or TXT file
- `grade`: Grade level
- `subject`: Subject name
- `language`: Content language
- `material_type`: class_notes | textbook | syllabus

#### 13. GET `/materials`

List uploaded materials.

---

## Data Flow

### Query Processing Flow

```
User Query
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│ 1. API Layer (api_server.py)                            │
│    - Validate request                                    │
│    - Detect language (Hindi if non-ASCII)               │
│    - Get previous turns from memory                      │
└─────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│ 2. RAG Orchestrator (rag_orchestrator.py)               │
│    - Embed query (multilingual-e5-large)                │
│    - Vector search in ChromaDB                          │
│    - Filter by grade, subject, language                 │
└─────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│ 3. Mistral Service (mistral_service.py)                 │
│    - Build prompt with context                          │
│    - Add system instructions (grade-specific)           │
│    - Generate answer with GPU acceleration              │
└─────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│ 4. Response Assembly                                     │
│    - Extract citations from answer                      │
│    - Calculate confidence score                         │
│    - Store turn in conversation memory                  │
│    - Return structured response                         │
└─────────────────────────────────────────────────────────┘
```

---

## Installation & Setup

### Prerequisites

- Python 3.10+
- 8GB+ RAM (16GB recommended)
- 10GB+ disk space (for model + vector DB)
- M2 Mac (for Metal GPU) or NVIDIA GPU (for CUDA)

### Step 1: Clone & Setup Environment

```bash
# Navigate to project
cd /Users/ashutoshdas/Developer/ncert-doubt-solver-opea

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Download Mistral Model

```bash
cd models/

# Download 4-bit quantized Mistral-7B
wget https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf

# Rename for consistency
mv mistral-7b-instruct-v0.2.Q4_K_M.gguf mistral-7b-instruct-v0.2.gguf

cd ..
```

### Step 3: Initialize Vector Database

```bash
# Build vector store from NCERT PDFs
python scripts/rebuild_vector_store_multilingual.py
```

### Step 4: Start API Server

```bash
python scripts/api_server.py
```

**Expected Output**:
```
Starting NCERT Doubt Solver - RAG API
📚 API Documentation: http://localhost:8000/docs
🔍 Alternative Docs: http://localhost:8000/redoc
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 5: Test the API

```bash
# Health check
curl http://localhost:8000/health

# Test query
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is photosynthesis?",
    "grade": 6,
    "subject": "science",
    "language": "english"
  }'
```

---

## Configuration

### Mistral Configuration (`config/mistral_optimization.yaml`)

```yaml
model:
  name: "mistral-7b-instruct-v0.2"
  quantization: "Q4_K_M"
  
generation:
  temperature: 0.3      # Lower = more deterministic
  top_p: 0.95          # Nucleus sampling
  top_k: 40            # Top-k sampling
  max_tokens: 512      # Max response length
  
performance:
  n_ctx: 4096          # Context window size
  n_threads: 8         # CPU threads
  n_gpu_layers: 35     # GPU layers (M2 Mac)
```

### Environment Variables (`.env`)

```bash
# Vector store path
VECTOR_STORE_PATH=./data/chroma_db

# Model path
MODEL_PATH=./models/mistral-7b-instruct-v0.2.gguf

# API settings
API_HOST=0.0.0.0
API_PORT=8000
```

---

## Usage Examples

### Example 1: Basic Query (English)

**Request**:
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are natural numbers?",
    "grade": 6,
    "subject": "mathematics"
  }'
```

**Response**:
```json
{
  "answer": "Natural numbers are the numbers used for counting: 1, 2, 3, 4, 5, and so on. They are also called counting numbers. Natural numbers start from 1 and go on infinitely [Source 1, Page: 5].",
  "confidence": 0.95,
  "citations": [{"chapter": "Chapter 1: Numbers", "page": 5}]
}
```

### Example 2: Hindi Query

**Request**:
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "प्रकाश संश्लेषण क्या है?",
    "grade": 6,
    "subject": "science",
    "language": "hindi"
  }'
```

**Response** (in Hindi):
```json
{
  "answer": "प्रकाश संश्लेषण वह प्रक्रिया है जिसमें हरे पौधे सूर्य के प्रकाश का उपयोग करके अपना भोजन बनाते हैं। इसमें पौधे कार्बन डाइऑक्साइड और पानी का उपयोग करते हैं [स्रोत 1, पृष्ठ: 45]।",
  "language": "hindi"
}
```

### Example 3: Step-by-Step Explanation

**Request**:
```json
{
  "query": "How does digestion work?",
  "grade": 7,
  "subject": "science",
  "explanation_mode": "step_by_step",
  "difficulty_level": "beginner"
}
```

### Example 4: Multi-turn Conversation

**First Query**:
```json
{
  "query": "What is evaporation?",
  "grade": 6,
  "subject": "science",
  "session_id": "session-123"
}
```

**Follow-up Query** (same session):
```json
{
  "query": "Give me examples of it",
  "grade": 6,
  "subject": "science",
  "session_id": "session-123"
}
```

The system will understand "it" refers to evaporation from previous context.

### Example 5: Generate Quiz

```bash
# After asking a question, generate quiz
curl -X POST "http://localhost:8000/quiz/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session-123",
    "num_questions": 5
  }'
```

---

## Performance Metrics

### Typical Response Times (M2 Mac)

| Operation | Time |
|-----------|------|
| Vector search (5 chunks) | 100-200ms |
| LLM generation (512 tokens) | 2-5s |
| Total query latency | 2.5-5.5s |

### Resource Usage

| Resource | Usage |
|----------|-------|
| RAM | 6-8 GB (with GPU) |
| GPU Memory | ~4 GB |
| Model size | 4.1 GB |
| Vector DB | ~500 MB (varies by content) |

### Optimization Tips

1. **Reduce `top_k`** for faster retrieval (default: 5)
2. **Lower `max_tokens`** for shorter responses
3. **Increase `n_gpu_layers`** for better GPU utilization
4. **Use smaller embedding model** for faster encoding

---

## Current Limitations

### No Database Persistence

- All conversation history stored in-memory
- Data lost on server restart
- **Solution**: PostgreSQL integration planned

### No User Authentication

- No login/signup system
- Sessions tracked by client-provided session_id
- **Solution**: JWT-based auth planned

### Single-User Focus

- In-memory storage limits concurrent users
- No horizontal scaling
- **Solution**: Redis + PostgreSQL for production

### Limited Context Window

- Mistral context: 4096 tokens
- Long conversations may lose earlier context
- **Solution**: Summarization of old turns

---

## Future Roadmap

### Phase 1: Persistence (Planned)

- [ ] PostgreSQL database integration
- [ ] User authentication (JWT)
- [ ] Persistent conversation history
- [ ] Quiz results storage

### Phase 2: Frontend (Planned)

- [ ] React frontend with chat interface
- [ ] Mindmap visualization (react-mindmap)
- [ ] Student insights dashboard
- [ ] Material upload UI

### Phase 3: Advanced Features

- [ ] Voice input (speech-to-text)
- [ ] Image-based questions (multimodal)
- [ ] Adaptive difficulty adjustment
- [ ] Learning path recommendations

### Phase 4: Production Ready

- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Load balancing
- [ ] Monitoring & logging (Prometheus, Grafana)

---

## Contributing

### Development Setup

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

### Code Style

- Follow PEP 8 for Python
- Use type hints
- Add docstrings to functions
- Update API documentation

---

## Support

### Troubleshooting

| Issue | Solution |
|-------|----------|
| Model not found | Download from HuggingFace |
| Vector DB empty | Run `rebuild_vector_store_multilingual.py` |
| GPU not detected | Reinstall llama-cpp-python with Metal support |
| Slow responses | Reduce `top_k` or `max_tokens` |

### Resources

- **API Docs**: `http://localhost:8000/docs`
- **Notebooks**: `notebooks/` directory
- **Logs**: Check terminal output

---

## License

MIT License - See LICENSE file for details.

---

## Quick Reference

### Start Server
```bash
python scripts/api_server.py
```

### Test Query
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is photosynthesis?", "grade": 6, "subject": "science"}'
```

### API Documentation
Open `http://localhost:8000/docs` in browser.

---

*Last Updated: February 2026*
