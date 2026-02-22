# AI-Powered Context-Aware Doubt Resolution & Learning Assistant
## Complete Technical Architecture & Implementation Guide

---

## Table of Contents
1. [System Overview](#system-overview)
2. [Technology Stack](#technology-stack)
3. [Project Structure](#project-structure)
4. [Database Requirements](#database-requirements)
5. [API Specifications](#api-specifications)
6. [RAG Pipeline Architecture](#rag-pipeline-architecture)
7. [Implementation Steps](#implementation-steps)
8. [Integration Points](#integration-points)

---

## System Overview

### Architecture Diagram (Conceptual)
```
┌─────────────────────────────────────────────────────────────┐
│                   REACT FRONTEND                             │
│  (Student Interface, Chat, Insights Panel)                   │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/WebSocket
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   FASTAPI BACKEND                            │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ • Authentication & Session Management                   ││
│  │ • Conversational Memory Handler                         ││
│  │ • RAG Pipeline Orchestrator                            ││
│  │ • LLM Inference Manager                                ││
│  │ • Confidence & Limitation Calculator                   ││
│  └─────────────────────────────────────────────────────────┘│
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
    ┌────────┐      ┌─────────┐      ┌──────────┐
    │Database│      │ RAG     │      │   LLM    │
    │(SQLite)│      │Vector DB│      │ (Local)  │
    │  or    │      │(Chroma) │      │Mistral   │
    │ PostgreSQL     │         │      │7b-inst   │
    └────────┘      └─────────┘      └──────────┘
        │                ▲                 
        │                │                 
        └────────────────┴─────────────────┘
         (Learning Materials & Embeddings)
```

### Key Features Implementation Map
- **RAG System**: Retrieval-Augmented Generation for syllabus-aware answers
- **Adaptive Explanations**: Three modes (Quick, Step-by-Step, Example-Based)
- **Confidence Scoring**: LLM explicitly states confidence levels
- **Conversational Memory**: Multi-turn dialogue tracking
- **Student Insights**: Analytics on doubts and learning patterns

---

## Technology Stack

### Frontend (React)
- **Framework**: React 18+
- **State Management**: Redux Toolkit or Context API
- **HTTP Client**: Axios or Fetch API
- **UI Components**: Material-UI, Shadcn/ui, or Tailwind CSS
- **Chat Interface**: Custom or react-chat-elements
- **Real-time Updates**: WebSocket (Socket.io) for live responses

### Backend (FastAPI)
- **Framework**: FastAPI (Python)
- **Async Support**: Built-in with uvicorn
- **Database ORM**: SQLAlchemy
- **Data Validation**: Pydantic
- **Task Queue**: Celery (optional, for heavy processing)
- **Logging**: Python logging with structlog

### LLM & RAG
- **Local LLM**: Mistral-7B-Instruct-v0.2 (GUFF format)
- **LLM Framework**: LLaMA-cpp-python or Ollama
- **Vector Database**: Chroma (lightweight) or Weaviate
- **Embedding Model**: sentence-transformers (all-MiniLM-L6-v2)
- **Document Processing**: LangChain or custom implementation
- **Backup API**: OpenAI/Anthropic API for fallback

### Database
- **Primary**: SQLite (development) or PostgreSQL (production)
- **Vector Store**: Chroma (embedded) or Pinecone/Weaviate (cloud)

---

## Project Structure

```
ai-doubt-resolver/
│
├── frontend/                          # React Application
│   ├── public/
│   │   └── index.html
│   │
│   ├── src/
│   │   ├── components/
│   │   │   ├── Chat/
│   │   │   │   ├── ChatWindow.jsx
│   │   │   │   ├── MessageBubble.jsx
│   │   │   │   ├── InputBox.jsx
│   │   │   │   └── ExplanationModeSelector.jsx
│   │   │   │
│   │   │   ├── StudentInsights/
│   │   │   │   ├── InsightsPanel.jsx
│   │   │   │   ├── FrequentTopics.jsx
│   │   │   │   ├── ConfusionAreas.jsx
│   │   │   │   └── LearningHistory.jsx
│   │   │   │
│   │   │   ├── SourceDisplay/
│   │   │   │   ├── SourceCard.jsx
│   │   │   │   └── SourceReference.jsx
│   │   │   │
│   │   │   ├── Auth/
│   │   │   │   ├── LoginPage.jsx
│   │   │   │   └── RegisterPage.jsx
│   │   │   │
│   │   │   └── Common/
│   │   │       ├── Header.jsx
│   │   │       ├── Sidebar.jsx
│   │   │       └── ConfidenceIndicator.jsx
│   │   │
│   │   ├── pages/
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── ChatPage.jsx
│   │   │   └── SettingsPage.jsx
│   │   │
│   │   ├── services/
│   │   │   ├── apiClient.js           # Axios/Fetch wrapper
│   │   │   └── websocketClient.js     # WebSocket connection
│   │   │
│   │   ├── store/
│   │   │   ├── authSlice.js
│   │   │   ├── chatSlice.js
│   │   │   └── insightsSlice.js
│   │   │
│   │   ├── hooks/
│   │   │   ├── useFetchDoubt.js
│   │   │   └── useWebSocket.js
│   │   │
│   │   ├── utils/
│   │   │   ├── formatters.js
│   │   │   └── validators.js
│   │   │
│   │   ├── styles/
│   │   │   └── index.css
│   │   │
│   │   ├── App.jsx
│   │   └── index.js
│   │
│   ├── package.json
│   ├── .env.example
│   └── vite.config.js (if using Vite)
│
├── backend/                           # FastAPI Application
│   ├── app/
│   │   ├── __init__.py
│   │   │
│   │   ├── main.py                   # Application entry point
│   │   │
│   │   ├── config.py                 # Configuration settings
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # Authentication endpoints
│   │   │   ├── doubts.py             # Doubt resolution endpoints
│   │   │   ├── insights.py           # Student insights endpoints
│   │   │   ├── materials.py          # Material upload/management
│   │   │   └── health.py             # Health check endpoints
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── database.py           # SQLAlchemy models
│   │   │   │   ├── User
│   │   │   │   ├── ConversationSession
│   │   │   │   ├── StudentDoubt
│   │   │   │   ├── LearningMaterial
│   │   │   │   └── StudentInsight
│   │   │   │
│   │   │   └── schemas.py            # Pydantic schemas
│   │   │       ├── DoubtRequest
│   │   │       ├── DoubtResponse
│   │   │       ├── MaterialUpload
│   │   │       └── InsightResponse
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── rag_pipeline.py       # RAG orchestration
│   │   │   │   ├── DocumentProcessor
│   │   │   │   ├── EmbeddingGenerator
│   │   │   │   └── DocumentRetriever
│   │   │   │
│   │   │   ├── llm_handler.py        # LLM interface
│   │   │   │   ├── LocalLLMManager (Mistral)
│   │   │   │   ├── BackupAPIManager (OpenAI/Anthropic)
│   │   │   │   └── FallbackHandler
│   │   │   │
│   │   │   ├── memory_handler.py     # Conversation memory
│   │   │   │   ├── ConversationMemory
│   │   │   │   └── ContextWindow
│   │   │   │
│   │   │   ├── explanation_adapter.py # Adaptive explanations
│   │   │   │   ├── ExplanationMode
│   │   │   │   └── DifficultyLevel
│   │   │   │
│   │   │   ├── confidence_scorer.py  # Confidence calculation
│   │   │   │
│   │   │   ├── insights_generator.py # Analytics & insights
│   │   │   │
│   │   │   └── vector_db_handler.py  # Vector database interface
│   │   │
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── session.py            # DB session management
│   │   │   └── migrations/           # Alembic migrations (optional)
│   │   │
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   ├── logger.py
│   │   │   ├── validators.py
│   │   │   └── helpers.py
│   │   │
│   │   └── middleware/
│   │       ├── __init__.py
│   │       ├── auth_middleware.py
│   │       └── error_handler.py
│   │
│   ├── learning_materials/           # Syllabus & course materials
│   │   ├── sample_notes/
│   │   │   └── course_notes.pdf
│   │   │
│   │   ├── textbooks/
│   │   │   └── chapter_1.pdf
│   │   │
│   │   └── syllabus/
│   │       └── course_syllabus.json
│   │
│   ├── models/                       # Downloaded LLM models
│   │   └── mistral-7b-instruct-v0.2.gguf
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_rag_pipeline.py
│   │   ├── test_llm_handler.py
│   │   └── test_api_endpoints.py
│   │
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Environment variables template
│   ├── .env                          # Environment variables (gitignored)
│   └── main.py                       # Run script
│
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── docker-compose.yml            # Local development setup
│
├── docs/
│   ├── API_DOCUMENTATION.md
│   ├── RAG_PIPELINE_FLOW.md
│   ├── DEPLOYMENT_GUIDE.md
│   └── USER_GUIDE.md
│
├── .gitignore
├── README.md
└── ARCHITECTURE.md
```

---

## Database Requirements

### Do You Need a Database for LLM?

**SHORT ANSWER: YES, you need a database, but for different purposes than the LLM itself.**

### What Database is Used For:

1. **Conversation Memory**: Store multi-turn dialogue history
   - User ID, Session ID, Message history, Timestamps
   
2. **Student Insights**: Track learning patterns
   - Frequently asked topics, confusion areas, progress
   
3. **Learning Materials Metadata**: Index information
   - Which materials are uploaded, versions, timestamps
   
4. **User Authentication**: Store user accounts
   - Credentials, preferences, enrolled courses

5. **Vector Store Metadata**: Reference documents
   - Document IDs, filenames, chunks, metadata

### What Database is NOT Used For:

- **LLM Parameters**: The LLM runs locally; weights/parameters are in the GGUF file
- **Embeddings Storage**: Stored in Chroma (vector database), not traditional DB
- **Real-time Inference**: LLM doesn't read from database during generation

### Recommended Database Stack:

#### Option 1: Lightweight (Development/Hackathon)
```
├── SQLite (Database)
└── Chroma (Vector DB - embedded, in-memory or SQLite backend)
```
**Pros**: Zero setup, single file, perfect for hackathon
**Cons**: Not production-grade, single-user limitation

#### Option 2: Production-Ready
```
├── PostgreSQL (Main database)
├── Chroma/Weaviate (Vector DB - can use PostgreSQL pgvector)
└── Redis (Optional - for caching & session management)
```
**Pros**: Scalable, multi-user, enterprise features
**Cons**: Requires setup

### Database Schema Overview:

```
Tables Required:
├── users
│   ├── id (PK)
│   ├── username
│   ├── email
│   ├── password_hash
│   ├── created_at
│   └── preferences (JSON)
│
├── conversation_sessions
│   ├── id (PK)
│   ├── user_id (FK)
│   ├── created_at
│   ├── updated_at
│   └── metadata (JSON)
│
├── student_doubts
│   ├── id (PK)
│   ├── session_id (FK)
│   ├── user_id (FK)
│   ├── question
│   ├── explanation_mode
│   ├── difficulty_level
│   ├── created_at
│   └── tagged_topics (JSON)
│
├── doubt_responses
│   ├── id (PK)
│   ├── doubt_id (FK)
│   ├── response_text
│   ├── sources (JSON) - References to materials
│   ├── confidence_score
│   ├── generated_at
│   └── model_used
│
├── learning_materials
│   ├── id (PK)
│   ├── filename
│   ├── content_type (pdf, text, etc)
│   ├── upload_date
│   ├── file_path
│   ├── indexed (boolean)
│   └── chunk_count
│
├── material_chunks
│   ├── id (PK)
│   ├── material_id (FK)
│   ├── chunk_index
│   ├── content
│   ├── embedding_id (references Chroma)
│   └── metadata (JSON)
│
├── student_insights
│   ├── id (PK)
│   ├── user_id (FK)
│   ├── most_asked_topics (JSON)
│   ├── confusion_areas (JSON)
│   ├── learning_score
│   └── updated_at
│
└── vector_store_metadata
    ├── id (PK)
    ├── material_chunk_id (FK)
    ├── vector_id (from Chroma)
    ├── document_source
    └── indexed_at
```

### Vector Database Setup (Chroma)

**Chroma Configuration**:
- **Mode 1 (Hackathon)**: Embedded SQLite backend
  ```python
  import chromadb
  client = chromadb.Client()  # Creates local .chroma directory
  ```
  
- **Mode 2 (Production)**: Server mode with PostgreSQL backend
  ```python
  import chromadb
  client = chromadb.HttpClient(host="localhost", port=8000)
  ```

---

## API Specifications

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication Flow

#### Endpoint: POST `/auth/register`
**Purpose**: User registration

**Request**:
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secure_password",
  "full_name": "John Doe",
  "enrolled_course": "CS101"
}
```

**Response** (201 Created):
```json
{
  "user_id": "uuid-string",
  "username": "john_doe",
  "email": "john@example.com",
  "message": "User registered successfully",
  "token": "jwt_token_here"
}
```

**Error Response** (400):
```json
{
  "error": "User already exists",
  "detail": "Email already registered"
}
```

---

#### Endpoint: POST `/auth/login`
**Purpose**: User login

**Request**:
```json
{
  "email": "john@example.com",
  "password": "secure_password"
}
```

**Response** (200):
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer",
  "user_id": "uuid-string",
  "username": "john_doe",
  "expires_in": 3600
}
```

---

#### Endpoint: POST `/auth/logout`
**Purpose**: User logout (token invalidation)

**Headers**: 
```
Authorization: Bearer {token}
```

**Response** (200):
```json
{
  "message": "Logged out successfully"
}
```

---

### Doubt Resolution Endpoints

#### Endpoint: POST `/doubts/resolve`
**Purpose**: Submit a doubt and get AI-powered explanation

**Headers**:
```
Authorization: Bearer {token}
Content-Type: application/json
```

**Request**:
```json
{
  "question": "What is the difference between supervised and unsupervised learning?",
  "explanation_mode": "step_by_step",
  "difficulty_level": "intermediate",
  "course_context": "CS101",
  "previous_context": ["string of previous doubts mentioned by user"]
}
```

**Query Parameters**:
- `explanation_mode`: `quick`, `step_by_step`, `example_based`
- `difficulty_level`: `beginner`, `intermediate`, `advanced`

**Response** (200):
```json
{
  "doubt_id": "doubt-uuid",
  "session_id": "session-uuid",
  "question": "What is the difference between supervised and unsupervised learning?",
  "explanation": {
    "main_answer": "Supervised learning uses labeled data where the algorithm learns to map inputs to known outputs...",
    "steps": [
      {
        "step_number": 1,
        "title": "What is Supervised Learning?",
        "content": "Supervised learning is..."
      },
      {
        "step_number": 2,
        "title": "What is Unsupervised Learning?",
        "content": "Unsupervised learning is..."
      }
    ],
    "examples": [
      {
        "title": "Supervised Example: Email Classification",
        "description": "Spam filter trained on labeled emails..."
      }
    ]
  },
  "sources": [
    {
      "source_id": "material-123",
      "title": "Chapter 3: Machine Learning Basics",
      "content": "Supervised learning is defined as...",
      "page": 45,
      "relevance_score": 0.95,
      "chunk_id": "chunk-456"
    },
    {
      "source_id": "material-124",
      "title": "Lecture Notes: Week 4",
      "content": "In this lecture, we discussed the difference...",
      "relevance_score": 0.87,
      "chunk_id": "chunk-457"
    }
  ],
  "confidence": {
    "overall_score": 0.92,
    "reasoning": "High confidence based on source materials covering this topic extensively",
    "limitations": "This explanation covers basic concepts; advanced algorithms not included"
  },
  "metadata": {
    "response_time_ms": 2340,
    "model_used": "mistral-7b-instruct-v0.2",
    "fallback_used": false,
    "timestamp": "2024-02-21T10:30:45Z"
  }
}
```

**Error Response** (400):
```json
{
  "error": "Invalid request",
  "detail": "Question cannot be empty"
}
```

**Error Response** (503):
```json
{
  "error": "Service unavailable",
  "detail": "LLM service not responding, attempting fallback API",
  "fallback_used": true
}
```

---

#### Endpoint: GET `/doubts/{doubt_id}`
**Purpose**: Retrieve a specific doubt and its response

**Headers**:
```
Authorization: Bearer {token}
```

**Response** (200):
```json
{
  "doubt_id": "doubt-uuid",
  "session_id": "session-uuid",
  "question": "What is the difference...",
  "explanation": { ... },
  "sources": [ ... ],
  "confidence": { ... },
  "metadata": { ... },
  "user_feedback": {
    "was_helpful": true,
    "clarity_rating": 4.5,
    "feedback_text": "Very clear explanation with good examples"
  }
}
```

---

#### Endpoint: POST `/doubts/{doubt_id}/feedback`
**Purpose**: Submit feedback on a doubt response

**Headers**:
```
Authorization: Bearer {token}
Content-Type: application/json
```

**Request**:
```json
{
  "was_helpful": true,
  "clarity_rating": 4.5,
  "accuracy_rating": 5,
  "feedback_text": "The step-by-step explanation was very clear",
  "confusion_remained": false
}
```

**Response** (200):
```json
{
  "message": "Feedback recorded successfully",
  "doubt_id": "doubt-uuid"
}
```

---

#### Endpoint: GET `/doubts/session/{session_id}`
**Purpose**: Retrieve conversation history for a session

**Headers**:
```
Authorization: Bearer {token}
```

**Response** (200):
```json
{
  "session_id": "session-uuid",
  "created_at": "2024-02-21T09:00:00Z",
  "doubts": [
    {
      "doubt_id": "doubt-uuid-1",
      "question": "What is supervised learning?",
      "explanation": { ... },
      "created_at": "2024-02-21T09:15:00Z"
    },
    {
      "doubt_id": "doubt-uuid-2",
      "question": "Can you explain clustering algorithms?",
      "explanation": { ... },
      "created_at": "2024-02-21T09:45:00Z"
    }
  ],
  "context_summary": {
    "topics_covered": ["supervised learning", "clustering"],
    "difficulty_progression": "beginner → intermediate"
  }
}
```

---

### Learning Materials Management Endpoints

#### Endpoint: POST `/materials/upload`
**Purpose**: Upload learning materials (PDF, text files)

**Headers**:
```
Authorization: Bearer {token}
Content-Type: multipart/form-data
```

**Request**:
```
Form Data:
- file: [binary file - PDF/TXT]
- material_type: "lecture_notes" | "textbook" | "syllabus"
- course_id: "CS101"
- metadata: {"chapter": 3, "week": 4}
```

**Response** (201):
```json
{
  "material_id": "material-uuid",
  "filename": "chapter_3_notes.pdf",
  "material_type": "lecture_notes",
  "status": "processing",
  "uploaded_at": "2024-02-21T10:30:00Z",
  "processing_status": {
    "chunks_created": 0,
    "embeddings_generated": false,
    "estimated_time_remaining": "30 seconds"
  },
  "message": "File uploaded and queued for processing"
}
```

---

#### Endpoint: GET `/materials`
**Purpose**: List all uploaded materials

**Headers**:
```
Authorization: Bearer {token}
```

**Query Parameters**:
- `course_id`: Filter by course
- `material_type`: Filter by type
- `status`: `processing`, `ready`, `failed`

**Response** (200):
```json
{
  "materials": [
    {
      "material_id": "material-uuid-1",
      "filename": "chapter_3_notes.pdf",
      "material_type": "lecture_notes",
      "course_id": "CS101",
      "uploaded_at": "2024-02-21T09:00:00Z",
      "status": "ready",
      "chunk_count": 45,
      "embeddings_count": 45
    },
    {
      "material_id": "material-uuid-2",
      "filename": "textbook_ch1.pdf",
      "material_type": "textbook",
      "course_id": "CS101",
      "uploaded_at": "2024-02-21T10:30:00Z",
      "status": "processing",
      "progress": 60
    }
  ],
  "total_count": 2,
  "total_chunks": 120
}
```

---

#### Endpoint: DELETE `/materials/{material_id}`
**Purpose**: Delete a learning material and its embeddings

**Headers**:
```
Authorization: Bearer {token}
```

**Response** (200):
```json
{
  "message": "Material deleted successfully",
  "material_id": "material-uuid",
  "chunks_deleted": 45,
  "embeddings_deleted": 45
}
```

---

### Student Insights Endpoints

#### Endpoint: GET `/insights/dashboard`
**Purpose**: Get personalized learning insights

**Headers**:
```
Authorization: Bearer {token}
```

**Query Parameters**:
- `time_period`: `week`, `month`, `all_time`

**Response** (200):
```json
{
  "user_id": "user-uuid",
  "time_period": "month",
  "summary": {
    "total_doubts_asked": 15,
    "doubts_resolved": 14,
    "average_clarity_rating": 4.3,
    "average_response_time_ms": 2100
  },
  "frequently_asked_topics": [
    {
      "topic": "Supervised Learning",
      "question_count": 4,
      "average_difficulty": "intermediate",
      "last_asked": "2024-02-20T14:30:00Z"
    },
    {
      "topic": "Feature Engineering",
      "question_count": 3,
      "average_difficulty": "advanced"
    }
  ],
  "confusion_areas": [
    {
      "topic": "Neural Networks",
      "confusion_indicators": [
        "Asked 5 clarification questions",
        "Feedback indicated low clarity on first attempt",
        "Requested step-by-step explanation 3 times"
      ],
      "severity": "medium"
    }
  ],
  "learning_progress": {
    "topics_mastered": ["Variables", "Data Types", "Loops"],
    "topics_in_progress": ["Functions", "Classes"],
    "topics_to_study": ["Inheritance", "Polymorphism"],
    "overall_progress_percentage": 45
  },
  "recommendations": [
    "Review neural network fundamentals - you've asked 5 related questions",
    "You're progressing well with supervised learning concepts",
    "Consider exploring the advanced materials on optimization"
  ]
}
```

---

#### Endpoint: GET `/insights/topics`
**Purpose**: Get insights on specific topics

**Headers**:
```
Authorization: Bearer {token}
```

**Query Parameters**:
- `topic`: "Supervised Learning" (required)
- `time_period`: `week`, `month`, `all_time`

**Response** (200):
```json
{
  "topic": "Supervised Learning",
  "statistics": {
    "questions_asked": 4,
    "clarification_rounds": 2,
    "average_clarity_rating": 4.5,
    "resolved_first_time": true
  },
  "related_materials": [
    {
      "material_id": "material-uuid-1",
      "title": "Chapter 3: Supervised Learning",
      "referenced_count": 4,
      "relevance_score": 0.95
    }
  ],
  "conversation_snippets": [
    {
      "doubt_id": "doubt-uuid-1",
      "question": "What is supervised learning?",
      "asked_at": "2024-02-15T10:30:00Z"
    }
  ]
}
```

---

#### Endpoint: POST `/insights/mark_confusion`
**Purpose**: Manually mark a topic as confusing (self-reported)

**Headers**:
```
Authorization: Bearer {token}
Content-Type: application/json
```

**Request**:
```json
{
  "topic": "Neural Networks",
  "confusion_level": "medium",
  "reason": "Don't understand backpropagation algorithm",
  "related_doubt_ids": ["doubt-uuid-1", "doubt-uuid-2"]
}
```

**Response** (200):
```json
{
  "message": "Confusion area recorded",
  "topic": "Neural Networks",
  "recommended_materials": [
    {
      "material_id": "material-uuid-5",
      "title": "Advanced: Backpropagation Deep Dive",
      "relevance": "high"
    }
  ]
}
```

---

### System Health & Monitoring Endpoints

#### Endpoint: GET `/health`
**Purpose**: Check system health

**Response** (200):
```json
{
  "status": "healthy",
  "components": {
    "database": "connected",
    "vector_store": "connected",
    "llm_service": "running",
    "fallback_api": "available"
  },
  "metrics": {
    "avg_response_time_ms": 2150,
    "total_requests_today": 1450,
    "error_rate": 0.02,
    "uptime_hours": 48
  },
  "llm_info": {
    "model": "mistral-7b-instruct-v0.2",
    "status": "loaded",
    "memory_usage_mb": 7250,
    "last_used": "2024-02-21T10:30:00Z"
  }
}
```

---

#### Endpoint: GET `/health/llm-status`
**Purpose**: Get detailed LLM status

**Response** (200):
```json
{
  "local_llm": {
    "status": "loaded",
    "model": "mistral-7b-instruct-v0.2",
    "memory_mb": 7250,
    "response_time_avg_ms": 2340,
    "requests_processed": 450,
    "error_count": 2
  },
  "backup_api": {
    "service": "openai",
    "status": "available",
    "last_tested": "2024-02-21T10:15:00Z",
    "fallbacks_triggered": 2
  }
}
```

---

## RAG Pipeline Architecture

### RAG System Flow

```
┌─────────────────────────────────────────────────────────────────┐
│  INPUT: Student Question                                        │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
         ┌─────────────────────────────────┐
         │  1. Query Preprocessing         │
         │  - Clean & normalize text       │
         │  - Extract keywords             │
         │  - Identify topics              │
         └──────────────┬────────────────┘
                        │
                        ▼
         ┌─────────────────────────────────────────────┐
         │  2. Query Embedding (Sentence Transformers) │
         │  - Convert question to vector (384-dims)    │
         │  - Model: all-MiniLM-L6-v2                  │
         └──────────────┬────────────────────────────┘
                        │
                        ▼
         ┌──────────────────────────────────────────────┐
         │  3. Vector Similarity Search (Chroma)       │
         │  - Search for top-K similar chunks (k=5)    │
         │  - Retrieve metadata & sources              │
         │  - Filter by course context                 │
         └──────────────┬─────────────────────────────┘
                        │
                        ▼
    ┌────────────────────────────────────────────────────┐
    │  4. Retrieved Context Assembly                    │
    │  - Concatenate top chunks                         │
    │  - Add source information                         │
    │  - Create context window (max 2000 tokens)        │
    └────────────────┬───────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │  5. Prompt Engineering & Construction            │
    │  - System prompt with confidence guidelines       │
    │  - Insert retrieved context                       │
    │  - Add conversation history                       │
    │  - Include difficulty/mode instructions           │
    └────────────────┬───────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │  6. LLM Inference (Mistral-7B)                   │
    │  - Load model from GGUF file                      │
    │  - Generate response with context constraints    │
    │  - Add confidence metadata                        │
    │  - Track sources used                             │
    └────────────────┬───────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │  7. Post-Processing & Validation                 │
    │  - Parse LLM output                               │
    │  - Extract confidence score                       │
    │  - Validate against sources                       │
    │  - Check hallucination probability                │
    └────────────────┬───────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │  8. Response Assembly & Formatting               │
    │  - Combine answer + sources + confidence          │
    │  - Format for frontend (steps, examples, etc)     │
    │  - Add citations                                  │
    └────────────────┬───────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────────────┐
    │  OUTPUT: Structured Response                      │
    │  - Main answer                                    │
    │  - Steps/Examples (based on mode)                 │
    │  - Sources & citations                           │
    │  - Confidence & limitations                       │
    └────────────────────────────────────────────────────┘
```

### Detailed Service Descriptions

#### 1. Document Processor Service
**Purpose**: Ingests and chunks learning materials

**Process**:
- Accept PDF/TXT files
- Extract text content
- Split into overlapping chunks (500 tokens, 50 overlap)
- Add metadata (source, page number, document type)
- Pass to embedding generator

**Implementation Details**:
- Use: LangChain TextSplitter or custom implementation
- Chunk size: 500 tokens (~2000 characters)
- Overlap: 50 tokens for context continuity
- Metadata tags: `{"source": "filename", "page": X, "chunk_idx": Y}`

---

#### 2. Embedding Generator
**Purpose**: Converts text chunks to vector representations

**Configuration**:
- Model: `sentence-transformers/all-MiniLM-L6-v2`
- Output dimension: 384
- Batch processing: 32 documents at a time
- Storage: Chroma vector database

**Batch Processing Example**:
```
Input: ["chunk_1", "chunk_2", ..., "chunk_32"]
Process: Generate 384-dimensional vectors
Output: Store in Chroma with metadata
```

---

#### 3. Document Retriever
**Purpose**: Finds most relevant source materials

**Retrieval Strategy**:
```
Query: "What is supervised learning?"
├─ Generate query embedding
├─ Search Chroma (cosine similarity)
├─ Retrieve top 5 chunks
├─ Filter by relevance score (>0.7)
├─ Rerank if needed
└─ Return with metadata & source info
```

**Parameters**:
- `top_k`: 5 (number of chunks to retrieve)
- `similarity_threshold`: 0.7
- `context_window_tokens`: 2000 (max tokens in prompt)

---

#### 4. LLM Handler (Local)
**Purpose**: Manages Mistral-7B inference

**Key Components**:

**A. Model Loading**:
```
File: models/mistral-7b-instruct-v0.2.gguf
Framework: llama-cpp-python
GPU Acceleration: Optional (CUDA/Metal)
Context Window: 4096 tokens
```

**B. Generation Parameters**:
```
temperature: 0.7 (for balanced response)
top_p: 0.9
top_k: 40
max_tokens: 1500
repetition_penalty: 1.1
```

**C. Prompt Template**:
```
System: "You are a helpful AI tutor. Answer based on provided materials.
Always cite sources. Be honest about confidence levels.
If unsure, say so explicitly."

Context: [Retrieved chunks from RAG]

User Question: {question}

Respond with:
1. Clear answer grounded in materials
2. Confidence level (low/medium/high)
3. Limitations
4. Source references
```

---

#### 5. Backup API Handler
**Purpose**: Fallback when local LLM unavailable

**Configuration Options**:
```json
{
  "primary": "local_llm",
  "fallback_options": [
    {
      "provider": "openai",
      "model": "gpt-3.5-turbo",
      "api_key": "sk-xxx",
      "rate_limit": 3000
    },
    {
      "provider": "anthropic",
      "model": "claude-instant",
      "api_key": "sk-ant-xxx",
      "rate_limit": 1000
    }
  ],
  "fallback_trigger": {
    "local_llm_unavailable": true,
    "local_response_time_exceeds_ms": 5000,
    "local_error_threshold": 3
  }
}
```

**Fallback Logic**:
1. Try local LLM first (2 sec timeout)
2. If fails, try OpenAI (with RAG context)
3. If fails, try Anthropic
4. Log fallback usage
5. Notify user of service mode

---

#### 6. Confidence Scorer
**Purpose**: Quantifies answer reliability

**Scoring Factors**:
```
Score Components:
├─ Source Coverage (40%): % of answer covered by materials
├─ Confidence Indicators (30%): Keywords like "based on", "according to"
├─ Consistency (20%): How well answer aligns with sources
└─ Hallucination Risk (10%): Detection of out-of-context claims

Range: 0.0 - 1.0
Output: {
  "overall_score": 0.92,
  "breakdown": {
    "source_coverage": 0.95,
    "confidence_language": 0.85,
    "consistency": 0.98,
    "hallucination_risk": 0.08
  },
  "recommendation": "high_confidence"
}
```

---

#### 7. Conversation Memory Handler
**Purpose**: Maintains multi-turn context

**Memory Structure**:
```
Session:
├─ session_id: UUID
├─ user_id: UUID
├─ created_at: Timestamp
├─ turns: [
│   {
│     "turn_number": 1,
│     "user_question": "What is...",
│     "ai_response": "...",
│     "timestamp": "...",
│     "doubt_id": "uuid",
│     "topics": ["topic1", "topic2"],
│     "difficulty": "intermediate"
│   },
│   ...
│ ]
├─ context_window: 5000 tokens
├─ active: true
└─ last_activity: Timestamp
```

**Memory Management**:
- Store last 10 turns in active memory
- Use sliding window to maintain context
- Archive old sessions to database
- Track topic progression

---

#### 8. Explanation Adapter
**Purpose**: Tailors response format

**Modes**:

**Quick Mode** (1-2 paragraphs):
```
Output structure:
- Concise answer (150-200 words)
- 1-2 key examples
- Direct source reference
- Confidence statement
```

**Step-by-Step Mode** (detailed):
```
Output structure:
- Introduction
- 3-5 numbered steps with explanations
- Example for each step
- Summary
- Sources for each step
```

**Example-Based Mode**:
```
Output structure:
- Brief definition (1 paragraph)
- 3-4 real-world examples
- Counter-examples if relevant
- Source materials
```

**Difficulty Levels**:
- **Beginner**: Use simple vocabulary, no jargon, basic concepts only
- **Intermediate**: Mix technical terms with explanations, build on basics
- **Advanced**: Assume foundational knowledge, dive into nuances

---

### Document Processing Pipeline (On Upload)

```
User uploads "chapter_3.pdf"
│
├─ Step 1: File Validation
│  ├─ Check file type (PDF/TXT)
│  ├─ Check file size (<50MB)
│  └─ Scan for corruption
│
├─ Step 2: Text Extraction
│  ├─ Use PyPDF2 for PDFs
│  ├─ Preserve structure (headings, lists)
│  └─ Handle OCR if needed
│
├─ Step 3: Text Cleaning
│  ├─ Remove special characters
│  ├─ Fix encoding issues
│  └─ Normalize whitespace
│
├─ Step 4: Chunking
│  ├─ Split into 500-token chunks
│  ├─ Add 50-token overlap
│  ├─ Preserve semantics (don't cut mid-sentence)
│  └─ Generate chunk metadata
│
├─ Step 5: Embedding Generation
│  ├─ Batch embed chunks (sentence-transformers)
│  ├─ Generate 384-dim vectors
│  ├─ Store in Chroma with metadata
│  └─ Create index
│
└─ Step 6: Database Registration
   ├─ Insert material record
   ├─ Insert chunk records with embedding IDs
   ├─ Update user's material list
   └─ Mark as "ready"
```

---

## Implementation Steps

### Phase 1: Setup & Infrastructure (Days 1-2)

**Backend Setup**:
1. Initialize FastAPI project structure
   ```bash
   mkdir backend && cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Set up database
   - SQLite for development (auto-created)
   - Create SQLAlchemy models
   - Initialize Alembic migrations

3. Configure Chroma vector database
   - Download sentence-transformers model
   - Initialize Chroma client
   - Create collections for documents

4. Download Mistral-7B GGUF model
   - Download from Hugging Face
   - Place in `backend/models/` directory
   - Verify ~7GB file size

5. Set up environment variables
   ```bash
   cp .env.example .env
   # Fill in:
   DATABASE_URL=sqlite:///./test.db
   OPENAI_API_KEY=sk-...
   JWT_SECRET_KEY=your-secret-key
   CHROMA_COLLECTION_NAME=learning_materials
   ```

**Frontend Setup**:
1. Initialize React project
   ```bash
   npx create-react-app frontend
   # or npx create-vite@latest frontend --template react
   cd frontend
   npm install
   ```

2. Install dependencies
   - UI library (Material-UI/Tailwind)
   - State management (Redux Toolkit)
   - HTTP client (Axios)
   - Chat UI components

---

### Phase 2: Core APIs (Days 2-4)

**Priority 1: Authentication & User Management**:
- Implement `/auth/register` and `/auth/login`
- JWT token generation & validation
- User session management
- Password hashing with bcrypt

**Priority 2: Doubt Resolution (Main Feature)**:
- Implement `/doubts/resolve` endpoint
- Integrate RAG pipeline
- Connect to Mistral-7B
- Add confidence scoring
- Implement fallback API logic

**Priority 3: Material Management**:
- Implement `/materials/upload`
- File validation & processing
- Chunking & embedding pipeline
- Chroma integration

**Priority 4: Basic Insights**:
- Implement `/insights/dashboard`
- Topic tracking from doubts
- Simple statistics calculation

---

### Phase 3: Frontend Development (Days 3-5)

**Phase 3A: Chat Interface**:
- Chat window component
- Message input & submission
- Explanation mode selector
- Difficulty level selector
- Loading states

**Phase 3B: Response Display**:
- Formatted response rendering (steps, examples)
- Source card display
- Confidence indicator with hover details
- Citation links

**Phase 3C: Insights Panel**:
- Dashboard with statistics
- Topic frequency chart
- Confusion areas list
- Learning progress visualization

**Phase 3D: Authentication UI**:
- Login/register pages
- JWT token storage (localStorage)
- Logout functionality
- Protected routes

---

### Phase 4: Integration & Testing (Days 5-6)

**Backend Testing**:
- Unit tests for RAG pipeline
- API endpoint tests
- LLM integration tests
- Database tests

**Frontend Testing**:
- Component tests
- API integration tests
- User flow testing

**End-to-End Testing**:
- Full question-answer cycle
- Multi-turn conversations
- Material upload & indexing
- Feedback submission

---

### Phase 5: Optimization & Deployment (Day 7)

**Backend Optimization**:
- Cache frequently retrieved materials
- Batch embedding generation
- Optimize vector search queries
- Profile and optimize bottlenecks

**Frontend Optimization**:
- Code splitting
- Lazy loading
- Image optimization
- CSS minification

**Deployment**:
- Docker containerization
- Environment setup
- Database migrations
- Health check implementation

---

## Integration Points

### Frontend ↔ Backend Communication

#### WebSocket Connection (For Real-time Responses)
**Purpose**: Stream LLM tokens as they're generated

**Connection URL**:
```
ws://localhost:8000/api/v1/ws/doubts
```

**Message Format - Client to Server**:
```json
{
  "type": "resolve_doubt",
  "payload": {
    "question": "What is machine learning?",
    "explanation_mode": "step_by_step",
    "difficulty_level": "intermediate",
    "session_id": "session-uuid"
  }
}
```

**Message Format - Server to Client** (streamed):
```json
{
  "type": "token_chunk",
  "data": "Machine"
}

{
  "type": "token_chunk",
  "data": " learning"
}

{
  "type": "response_complete",
  "data": {
    "doubt_id": "doubt-uuid",
    "full_response": "Machine learning is...",
    "sources": [...],
    "confidence": {...}
  }
}
```

---

### Vector Database Integration Points

**Chroma Client Initialization**:
```python
# In backend/app/services/vector_db_handler.py

from chromadb.config import Settings
import chromadb

# Development (embedded)
settings = Settings(
    chroma_db_impl="duckdb",
    persist_directory="./chroma_data",
    anonymized_telemetry=False
)
client = chromadb.Client(settings)

# Or production (server mode)
client = chromadb.HttpClient(host="localhost", port=8000)

# Create collection
documents_collection = client.get_or_create_collection(
    name="learning_materials",
    metadata={"hnsw:space": "cosine"}
)
```

**Adding Documents**:
```python
# Documents and embeddings can be added separately
documents_collection.add(
    ids=["doc1", "doc2"],
    documents=["text1", "text2"],
    embeddings=[[...], [...]]  # Optional, auto-generated if not provided
    metadatas=[{"source": "ch1.pdf", "page": 5}, {...}]
)
```

**Querying**:
```python
results = documents_collection.query(
    query_texts=["What is supervised learning?"],
    n_results=5,
    where={"source": "chapter_3.pdf"}  # Filter by metadata
)
```

---

### LLM Integration Points

**Local LLM (Mistral)**:
```python
# In backend/app/services/llm_handler.py

from llama_cpp import Llama

# Load model
llm = Llama(
    model_path="./models/mistral-7b-instruct-v0.2.gguf",
    n_gpu_layers=35,  # GPU acceleration
    n_ctx=4096,  # Context window
    n_threads=8
)

# Generate response
response = llm(
    prompt=formatted_prompt,
    max_tokens=1500,
    temperature=0.7,
    top_p=0.9,
    stop=["User:", "Question:"]
)
```

**Fallback API (OpenAI)**:
```python
import openai

openai.api_key = os.getenv("OPENAI_API_KEY")

response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ],
    temperature=0.7,
    max_tokens=1500
)
```

---

### Database Queries in Services

**Get User Session History**:
```python
# In backend/app/services/memory_handler.py

from app.models.database import ConversationSession, StudentDoubt

def get_session_history(user_id: str, session_id: str):
    session = db.query(ConversationSession).filter(
        ConversationSession.user_id == user_id,
        ConversationSession.id == session_id
    ).first()
    
    doubts = db.query(StudentDoubt).filter(
        StudentDoubt.session_id == session_id
    ).order_by(StudentDoubt.created_at).all()
    
    return {"session": session, "doubts": doubts}
```

**Track Frequently Asked Topics**:
```python
# In backend/app/services/insights_generator.py

from sqlalchemy import func

def get_frequent_topics(user_id: str, limit: int = 5):
    topics = db.query(
        StudentDoubt.tagged_topics,
        func.count(StudentDoubt.id).label("count")
    ).filter(
        StudentDoubt.user_id == user_id
    ).group_by(
        StudentDoubt.tagged_topics
    ).order_by(
        func.count(StudentDoubt.id).desc()
    ).limit(limit).all()
    
    return topics
```

---

### Error Handling & Logging

**Global Error Handler**:
```python
# In backend/app/middleware/error_handler.py

from fastapi import Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)

async def exception_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "detail": str(exc) if DEBUG else "An error occurred"
            }
        )
```

**Structured Logging**:
```python
import structlog

logger = structlog.get_logger()

# Log with context
logger.info(
    "doubt_resolved",
    user_id=user_id,
    doubt_id=doubt_id,
    response_time_ms=response_time,
    model_used="mistral-7b",
    confidence_score=confidence
)
```

---

### Frontend State Management

**Redux Store Structure**:
```javascript
// src/store/index.js

{
  auth: {
    user: { id, username, email },
    token: "jwt_token",
    isAuthenticated: true
  },
  
  chat: {
    currentSession: { id, createdAt },
    messages: [
      {
        id: "doubt-uuid",
        question: "...",
        response: { explanation, sources, confidence },
        mode: "step_by_step",
        difficulty: "intermediate"
      }
    ],
    loading: false,
    error: null
  },
  
  insights: {
    dashboard: {
      totalDoubts: 15,
      frequentTopics: [...],
      confusionAreas: [...]
    },
    loading: false
  }
}
```

---

## Database Configuration Summary

### For Hackathon (Recommended)
```
├── SQLite Database
│  └── Lightweight, zero-config
│
├── Chroma (Embedded mode)
│  └── In-memory or local SQLite backend
│
└── No external services needed
```

### Key Tables Required

| Table | Purpose | Critical Fields |
|-------|---------|-----------------|
| `users` | User accounts | id, email, password_hash |
| `conversation_sessions` | Chat sessions | id, user_id, created_at |
| `student_doubts` | Questions asked | id, session_id, question, tagged_topics |
| `doubt_responses` | AI answers | id, doubt_id, response_text, confidence_score |
| `learning_materials` | Uploaded PDFs | id, filename, status, chunk_count |
| `material_chunks` | Processed chunks | id, material_id, content, embedding_id |
| `student_insights` | Analytics | id, user_id, frequently_asked_topics, confusion_areas |

### Why Database is Essential (Not Just for LLM)

1. **Conversation Continuity**: Without DB, each question is isolated
2. **User Personalization**: Track individual learning patterns
3. **Insights Generation**: Analyze trends across multiple sessions
4. **Material Management**: Track uploaded files and indexing status
5. **Feedback Loop**: Store user feedback to improve system

---

## Summary Checklist

### ✅ What You Need

- [ ] **Frontend**: React 18+ with state management & UI library
- [ ] **Backend**: FastAPI with async support
- [ ] **Database**: SQLite for dev, PostgreSQL for production
- [ ] **Vector Store**: Chroma (embedded mode recommended)
- [ ] **LLM**: Mistral-7B GGUF model (~7GB)
- [ ] **Embedding Model**: sentence-transformers (auto-downloaded)
- [ ] **Python Packages**: See requirements.txt
- [ ] **Node Packages**: See package.json

### ✅ Key Integration Points

- [ ] FastAPI ↔ React via REST API + WebSocket
- [ ] FastAPI ↔ Mistral-7B via llama-cpp-python
- [ ] FastAPI ↔ Chroma via chromadb client
- [ ] FastAPI ↔ SQLite/PostgreSQL via SQLAlchemy
- [ ] Fallback: OpenAI/Anthropic APIs (with API keys)

### ✅ Database is Needed For

- [x] User authentication & sessions
- [x] Conversation history
- [x] Learning insights & analytics
- [x] Material metadata & indexing status
- [x] User feedback & ratings
- ✗ NOT for LLM weights (those are in GGUF file)

---

## Quick Start Commands

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py  # Runs on http://localhost:8000

# Frontend
cd frontend
npm install
npm run dev  # Runs on http://localhost:3000

# Download Mistral-7B
cd backend/models
curl -O https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf
```

---

## Conclusion

This architecture provides a robust, scalable foundation for your hackathon project. The key highlights:

1. **RAG-First Approach**: All answers grounded in uploaded materials
2. **Modular Services**: Each component is independent and testable
3. **Graceful Fallbacks**: Local LLM with API backup
4. **Rich Insights**: Built-in analytics for learning patterns
5. **Production-Ready**: Can be deployed with Docker/K8s

Good luck with your hackathon! 🚀

