# NCERT Doubt Solver - RAG Pipeline

A production-ready Retrieval-Augmented Generation (RAG) system for solving NCERT-based student doubts using Mistral-7B LLM with local vector database.

## 🎯 Project Overview

### Architecture
- **Retrieval**: ChromaDB vector store with semantic search
- **Embedding Model**: Sentence Transformers (all-MiniLM-L6-v2)
- **LLM**: Mistral-7B-Instruct-v0.2 (GGUF quantized, 4-bit)
- **Orchestration**: OPEA microservices pattern
- **API**: FastAPI with async support

### Key Features
- ✅ Grade-specific responses (Grades 5-10)
- ✅ Subject filtering (science, mathematics, english, etc.)
- ✅ Multi-language support (English, Hindi)
- ✅ Citation tracking from NCERT textbooks
- ✅ GPU acceleration (Metal on M2 Mac)
- ✅ Local inference (no API keys needed)

## 📁 Project Structure

```
ncert-doubt-solver-opea/
├── config/                          # Configuration files
│   ├── mistral_optimization.yaml   # LLM optimization settings
│   └── __init__.py
├── data/
│   ├── chroma_db/                  # Vector database (persistent)
│   ├── processed/embeddings/       # Pre-computed embeddings
│   └── evaluation/                 # Test data
├── models/
│   └── mistral-7b-instruct-v0.2.gguf  # LLM model (4.1 GB)
├── notebooks/                      # Jupyter notebooks
│   ├── 01_ocr_extraction.ipynb
│   ├── 02_chunking_metadata.ipynb
│   ├── 03_embeddings_vectordb.ipynb
│   ├── 04_rag_pipeline.ipynb
│   ├── 05_finetuning.ipynb
│   └── 06_evaluation.ipynb
├── opea_microservices/             # Core RAG components
│   ├── retrieval/
│   │   └── vector_store.py         # ChromaDB wrapper
│   ├── orchestration/
│   │   └── rag_orchestrator.py     # RAG pipeline orchestrator
│   └── llm/
│       └── mistral_service.py      # Mistral-7B service
├── scripts/
│   ├── run_rag_with_mistral.py     # CLI interface
│   └── api_server.py               # FastAPI server (NEW)
├── utils/                          # Utilities
│   ├── helpers.py
│   ├── logger.py
│   └── metrics.py
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
cd /Users/ashutoshdas/Developer/ncert-doubt-solver-opea

# Create virtual environment
python3 -m venv myenv
source myenv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Download Model

Download Mistral-7B GGUF model:
```bash
cd models/
wget https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf
mv mistral-7b-instruct-v0.2.Q4_K_M.gguf mistral-7b-instruct-v0.2.gguf
cd ..
```

### 3. Initialize Vector Database

```bash
python opea_microservices/retrieval/vector_store.py
```

### 4. Setup FastAPI Server

**Important**: The FastAPI server code is currently in `config/__init__.py`. Move it to `scripts/api_server.py`:

```bash
# Copy FastAPI code to scripts directory
cp config/__init__.py scripts/api_server.py

# Restore config/__init__.py
echo "" > config/__init__.py
```

### 5. Start FastAPI Server

```bash
python scripts/api_server.py
```

Server will start at `http://localhost:8000`

**Output**:
```
Starting NCERT Doubt Solver - RAG API
📚 API Documentation: http://localhost:8000/docs
🔍 Alternative Docs: http://localhost:8000/redoc
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## 📡 API Endpoints

### 1. **Query Endpoint** (Main)

**POST** `/query`

Process a student query through the RAG pipeline.

**Request:**
```json
{
  "query": "What is photosynthesis?",
  "grade": 6,
  "subject": "science",
  "language": "english",
  "top_k": 5
}
```

**Response:**
```json
{
  "answer": "Photosynthesis is the process by which plants...",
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
      "metadata": {
        "grade": 6,
        "subject": "science",
        "chapter": "Chapter 1: Life Processes",
        "page_num": 45
      },
      "distance": 0.15
    }
  ],
  "tokens_used": 512,
  "model": "Mistral-7B-Instruct-v0.2"
}
```

### 2. **Health Check**

**GET** `/health`

Check API and component status.

**Response:**
```json
{
  "status": "healthy",
  "vector_store_ready": true,
  "llm_ready": true,
  "total_documents": 1250
}
```

### 3. **Model Info**

**GET** `/model-info`

Get LLM model details.

**Response:**
```json
{
  "model": "Mistral-7B-Instruct-v0.2",
  "quantization": "Q4_K_M (4-bit)",
  "size_gb": 4.1,
  "context_window": 2048,
  "gpu_enabled": true,
  "gpu_type": "Metal (M2 Mac)",
  "n_gpu_layers": 35
}
```

### 4. **Root Endpoint**

**GET** `/`

API status and available endpoints.

## 🧪 Testing the API

### Quick Test (Using cURL)

```bash
# 1. Test health check
curl http://localhost:8000/health

# 2. Test query endpoint
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is photosynthesis?",
    "grade": 6,
    "subject": "science",
    "language": "english",
    "top_k": 5
  }'

# 3. Get model info
curl http://localhost:8000/model-info
```

### Using Python Test Script

Create `test_api.py` in project root:

```python
import requests
import json

# Test configuration
API_URL = "http://localhost:8000/query"

# Test cases
test_cases = [
    {
        "query": "What is photosynthesis?",
        "grade": 6,
        "subject": "science"
    },
    {
        "query": "Explain linear equations",
        "grade": 8,
        "subject": "mathematics"
    },
    {
        "query": "What are chemical reactions?",
        "grade": 10,
        "subject": "science"
    }
]

# Run tests
for i, test in enumerate(test_cases, 1):
    print(f"\n{'='*60}")
    print(f"Test {i}: Grade {test['grade']} {test['subject'].title()}")
    print(f"Query: {test['query']}")
    print('='*60)
    
    response = requests.post(API_URL, json=test)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ SUCCESS")
        print(f"\nAnswer: {result['answer'][:200]}...")
        print(f"\nConfidence: {result['confidence']:.2f}")
        print(f"Citations: {len(result['citations'])}")
        print(f"Model: {result['model']}")
    else:
        print(f"\n❌ FAILED: {response.status_code}")
        print(response.text)
```

Run the test:
```bash
python test_api.py
```

### Interactive API Documentation

**Swagger UI** (Recommended for testing):
- Visit: `http://localhost:8000/docs`
- Click on `/query` endpoint
- Click "Try it out"
- Fill in parameters:
  ```json
  {
    "query": "What is photosynthesis?",
    "grade": 6,
    "subject": "science",
    "language": "english",
    "top_k": 5
  }
  ```
- Click "Execute"

**ReDoc** (Alternative documentation):
- Visit: `http://localhost:8000/redoc`

### Expected Response Format

```json
{
  "answer": "Photosynthesis is the process by which green plants...",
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
      "metadata": {
        "grade": 6,
        "subject": "science",
        "chapter": "Chapter 1: Life Processes",
        "page_num": 45
      },
      "distance": 0.15
    }
  ],
  "tokens_used": 512,
  "model": "Mistral-7B-Instruct-v0.2"
}
```

## 🔧 Configuration

### Mistral Configuration

Edit `config/mistral_optimization.yaml` to adjust:
- Temperature (0.0-1.0): Lower = more deterministic
- Top-p: Nucleus sampling parameter
- Max tokens: Maximum response length
- GPU layers: Number of layers to offload to GPU

### Vector Store Configuration

Edit `opea_microservices/retrieval/vector_store.py`:
- Collection name
- Similarity metric (cosine, l2, ip)
- Metadata filtering rules

## 📊 Performance Metrics

- **Retrieval Time**: ~100-200ms (5 chunks)
- **Generation Time**: ~2-5s (512 tokens on M2 GPU)
- **Total Latency**: ~2.5-5.5s per query
- **Memory Usage**: ~6-8 GB (with GPU acceleration)

## 🐛 Troubleshooting

### Model not found
```
FileNotFoundError: Model not found at models/mistral-7b-instruct-v0.2.gguf
```
**Solution**: Download the model as shown in Quick Start step 2.

### Vector database empty
```
No results retrieved from vector store
```
**Solution**: Initialize the vector database by running:
```bash
python opea_microservices/retrieval/vector_store.py
```

### GPU not detected
```
Warning: GPU initialization failed, falling back to CPU
```
**Solution**: Ensure llama-cpp-python is built with Metal support:
```bash
CMAKE_ARGS="-DLLAMA_METAL=on" pip install --upgrade --force-reinstall llama-cpp-python
```

## 📚 CLI Usage

For interactive mode without API:

```bash
# Interactive chat
python scripts/run_rag_with_mistral.py --mode interactive

# Single query
python scripts/run_rag_with_mistral.py --mode single \
  --question "What is photosynthesis?" \
  --grade 6 \
  --subject science

# Batch processing
python scripts/run_rag_with_mistral.py --mode batch \
  --input questions.json \
  --output answers.json
```

## 🔐 Security Notes

- No API keys required (local inference)
- All data stays on your machine
- Model runs locally on CPU/GPU
- Vector database is persistent and local

## 📖 Supported Grades & Subjects

**Grades**: 5, 6, 7, 8, 9, 10

**Subjects**:
- Science
- Mathematics
- English
- Social Studies
- Hindi

## 🤝 Contributing

To add new features:
1. Update relevant microservice
2. Add tests in `tests/`
3. Update API documentation
4. Test with FastAPI server

## 📝 License

MIT License - See LICENSE file for details

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review notebook examples
3. Check logs in `scripts/api_server.py` output
