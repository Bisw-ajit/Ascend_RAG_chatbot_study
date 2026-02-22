# How to Run NCERT Doubt Solver

## 1. Setup (first time)

```bash
cd /Users/ashutoshdas/Developer/ncert-doubt-solver-opea

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Optional: Vector store path

The API looks for the ChromaDB vector store at:

- `./data/chroma_db`, or
- `./services/retrieval/data/chroma_db` if that exists, or
- Path from env: `VECTOR_STORE_PATH`

To use a custom path:

```bash
export VECTOR_STORE_PATH=./services/retrieval/data/chroma_db
```

## 3. Optional: LLM model

For full RAG + quiz you need the Mistral GGUF model. If missing, the server may fail at startup.

- Place the model file at: `models/mistral-7b-instruct-v0.2.gguf`
- Or set: `MISTRAL_MODEL_PATH=/path/to/mistral-7b-instruct-v0.2.gguf` in `.env`

Download example:

```bash
mkdir -p models
cd models
# Download from Hugging Face (TheBloke/Mistral-7B-Instruct-v0.2-GGUF), then rename to mistral-7b-instruct-v0.2.gguf
```

## 4. Start the API server

From the project root (with venv activated):

```bash
python scripts/api_server.py
```

Or with uvicorn directly:

```bash
uvicorn scripts.api_server:app --host 0.0.0.0 --port 8000
```

You should see:

- Server: **http://localhost:8000**
- API docs: **http://localhost:8000/docs**
- ReDoc: **http://localhost:8000/redoc**

## 5. Quick test

**Health:**

```bash
curl http://localhost:8000/health
```

**Ask a question (RAG):**

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query":"What is photosynthesis?","grade":6,"subject":"science","language":"english"}'
```

**Generate quiz (after a response):**

```bash
curl -X POST http://localhost:8000/quiz/generate \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is photosynthesis?",
    "answer": "Photosynthesis is the process by which green plants make food using sunlight, carbon dioxide and water. It produces glucose and oxygen.",
    "grade": 6,
    "language": "english",
    "num_questions": 5
  }'
```

Or use the same `session_id` you used for the question:

```bash
curl -X POST http://localhost:8000/quiz/generate \
  -H "Content-Type: application/json" \
  -d '{"session_id": "your-session-id"}'
```

## 6. Summary

| Step              | Command / action                          |
|-------------------|-------------------------------------------|
| Activate venv     | `source venv/bin/activate`                |
| Install deps      | `pip install -r requirements.txt`        |
| (Optional) Vector | Set `VECTOR_STORE_PATH` or use defaults   |
| (Optional) Model  | Put GGUF in `models/` or set in `.env`   |
| Start server      | `python scripts/api_server.py`            |
| Docs              | Open http://localhost:8000/docs           |
