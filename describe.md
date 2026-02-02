# NCERT Doubt Solver – End-to-End Description

## 1) What this project does
A local, production-ready Retrieval-Augmented Generation (RAG) system that answers NCERT textbook questions for grades 5–10, with subject filtering and English/Hindi support. It runs fully on your machine using a quantized Mistral-7B model (GGUF) accelerated by Apple Metal on M-series Macs and a local vector database (ChromaDB).

## 2) Key concepts explained

- RAG (Retrieval-Augmented Generation)
  - Retrieve relevant passages (context) from a knowledge base.
  - Provide that context to an LLM to ground its answer in the source.
  - Benefits: factuality, citations, smaller model requirements.

- Chunking
  - Splits textbook content into manageable “chunks” with metadata (grade, subject, chapter, page).
  - Each chunk gets an embedding vector and is stored in a vector DB to enable semantic search.

- Embeddings
  - Numerical representations of text used for semantic similarity.
  - Project uses Sentence-Transformers (multilingual-e5-large) for better Hindi/English coverage (1024-dim).

- Vector Store (ChromaDB)
  - Stores embeddings + metadata.
  - Supports cosine similarity search with filters (grade/subject/language).

- Local LLM with GGUF
  - Mistral-7B-Instruct v0.2 quantized (Q4_K_M) served via llama-cpp-python.
  - Low-latency on Apple Silicon using Metal acceleration.

## 3) Tech stack

- API
  - FastAPI for routing, Pydantic v2 for request/response models, Uvicorn ASGI server.

- Retrieval
  - ChromaDB (PersistentClient) with metadata filters.
  - Embeddings via Sentence-Transformers (intfloat/multilingual-e5-large).

- LLM
  - Mistral-7B (GGUF) loaded through llama-cpp-python.
  - Apple Metal acceleration using `n_gpu_layers`.

- Ingestion/OCR (tooling for data prep)
  - pytesseract, pdf2image, PyPDF2, pillow (used in notebooks/scripts for preparing NCERT content).

- Utilities and training (available, optional)
  - transformers, torch, peft, bitsandbytes, accelerate, datasets.

- Configuration
  - YAML config at `config/mistral_optimization.yaml` to tune model/runtime, vector DB settings, logging.

Note: Neither LangChain nor LangGraph is used; orchestration is custom.

## 4) Repository structure (important parts)

- `scripts/api_server.py`
  - FastAPI app.
  - Startup: initializes Chroma, loads multilingual embeddings, starts Mistral-7B via llama.cpp.
  - Endpoints:
    - `GET /` service status
    - `GET /health` readiness and collection count
    - `POST /query` main RAG pipeline
    - `GET /model-info` details of the loaded model

- `opea_microservices/retrieval/vector_store.py`
  - `OPEAVectorStore`: wraps ChromaDB PersistentClient.
  - `add_chunks()` adds vectors with flattened metadata.
  - `search()` runs semantic search with `$and` filters for grade/subject/language.

- `opea_microservices/orchestration/rag_orchestrator.py`
  - `OPEARAGOrchestrator`: end-to-end RAG flow.
  - Encodes query → searches Chroma → builds prompt → calls LLM → post-processes (esp. Hindi).
  - Includes simple Hindi/English handling and glossary-based replacements.

- `opea_microservices/llm/mistral_service.py`
  - `OPEAMistralService`: loads GGUF model via `Llama`, handles GPU/CPU fallback.
  - Builds Mistral instruction prompts.
  - Generates or streams tokens, returns token usage and model info.

- `config/mistral_optimization.yaml`
  - Model path/quantization, context window, generation params, M2 optimization, retrieval defaults.

- `requirements.txt`
  - Python libs. Suggestion: add `fastapi` and `uvicorn` here if not already present on your machine.

- `notebooks/`
  - OCR, chunking, embeddings, RAG pipeline, fine-tuning, evaluation.

## 5) How it works (top to bottom flow)

1. Data preparation (offline)
   - Use notebooks/scripts to OCR PDFs (if needed), clean text, chunk into passages with metadata.
   - Generate embeddings for each chunk with Sentence-Transformers.
   - Store chunks+embeddings+metadata in ChromaDB (`data/chroma_db`).

2. Server startup
   - `python scripts/api_server.py`
   - Loads:
     - Chroma persistent collection `ncert_chunks`.
     - Multilingual E5 embeddings for queries.
     - Mistral-7B GGUF model (Metal-accelerated if available).
   - Prepares the orchestrator with references to the vector store and LLM.

3. Handling a query: `POST /query`
   - Input: `query` (string), `grade` (int), `subject` (str), optional `language`, `top_k`.
   - Language heuristic: non-ASCII → “hindi”, ASCII → “english”; reduces `top_k` for Hindi to control context size.
   - Retrieval:
     - Optional term translation for Hindi queries to improve matching.
     - Encode query with multilingual E5.
     - Search Chroma with filters: grade, subject, language.
     - Fallback: if Hindi results empty, try English.
   - Prompt construction:
     - Context chunks truncated and annotated with “[Source N] Page: …”.
     - Grade-specific system prompt with language rules.
   - Generation:
     - llama.cpp generates response with given temperature/top_p/top_k and stop tokens.
     - Hindi post-processing: replace English terms with Hindi glossary, tidy mixed-language output; if still mixed, craft a pure Hindi fallback response.
   - Response: `answer`, `confidence` (placeholder), `citations`, `retrieved_chunks`, `tokens_used`, `model`.

4. Health and model info
   - `GET /health`: ensures vector store and LLM loaded; returns counts and flags.
   - `GET /model-info`: returns quantization, size, context window, GPU status, n_gpu_layers.

## 6) Deployment and performance notes

- Local-first design
  - No Docker/CI in repo by default. Intended for macOS Apple Silicon.
  - Model file must exist at `models/mistral-7b-instruct-v0.2.gguf` (~4.1 GB).

- Performance
  - Metal acceleration with `n_gpu_layers` speeds up inference.
  - Context size and `top_k` tuned to keep latency reasonable, especially for Hindi text.

- Reliability
  - Basic logging integrated.
  - Consider adding retries, tracing, metrics, and structured evaluation if productionizing further.

## 7) Setup quickstart

- Create venv and install
  - `python3 -m venv .venv && source .venv/bin/activate`
  - `pip install -r requirements.txt`
  - Add: `fastapi==0.115.*`, `uvicorn[standard]==0.32.*` if missing.

- Download model
  - Place GGUF at `models/mistral-7b-instruct-v0.2.gguf` (see README for link).

- Initialize vector DB (after embedding chunks)
  - Run your ingestion/chunking scripts/notebooks, then ensure `data/chroma_db` exists.

- Run API
  - `python scripts/api_server.py`
  - Open `http://localhost:8000/docs`.

## 8) Limitations and future improvements

- Language detection
  - Current heuristic is simplistic. Could use `langid` or fastText for robust detection.

- Retrieval quality
  - Add hybrid search (lexical + vector), re-ranking (e.g., cross-encoders), and better scoring.

- Observability
  - Tracing (e.g., OpenTelemetry), token accounting, latency breakdown per step.

- Deployment
  - Dockerfile + compose; optional GPU containers for Linux; CI workflows.
  - Model/runtime configuration via environment variables.

- Framework integrations (optional)
  - LangChain/LangGraph for faster experimentation with retrievers, chains, and agentic flows while keeping your local LLM and Chroma.

## 9) FAQ

- Does it require cloud keys?
  - No. Everything is local: embeddings, vector DB, and LLM.

- Can it answer in Hindi?
  - Yes. Retrieval and prompt support Hindi; output post-processing enforces pure Hindi style.

- Can I switch the vector store?
  - Yes, with code changes. Chroma is currently used; Qdrant client is commented as optional in requirements.

- What grades/subjects are supported?
  - Metadata-based filtering supports grades 5–10 and subjects like science, mathematics, english. Extend by adding more material/metadata.
