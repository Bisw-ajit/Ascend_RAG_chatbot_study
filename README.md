# ASCEND AI: NCERT Doubt Solver (Genetic Lords Edition)

ASCEND AI is a state-of-the-art, context-aware RAG (Retrieval-Augmented Generation) pipeline designed specifically for students using NCERT textbooks. It provides high-performance, private, and localized doubt resolution using local LLMs.

## 🚀 Key Features

- **Context-Aware Doubt Resolution**: Uses RAG to retrieve precise information from NCERT textbooks.
- **Local Inference**: Powered by Mistral-7B (GGUF) running locally via Metal (Apple Silicon) for maximum privacy and performance.
- **Multilingual Support**: Handles queries in English and Hindi.
- **Grade-Specific Personalization**: Tailors explanations based on the student's grade level.
- **Integrated Ecosystem**:
  - **Landing Page**: Immersive, high-performance web experience.
  - **AI Chatbot App**: Interactive Next.js interface for real-time doubt solving.
  - **FastAPI Backend**: Robust API orchestrating the RAG pipeline.

## 🛠 Tech Stack

- **Frontend**: Vite, React, GSAP, Lenis (Smooth Scroll), Tailwind CSS.
- **Chatbot**: Next.js, React, Framer Motion, Lucide React.
- **Backend**: FastAPI, Python 3.10+.
- **LLM**: Mistral-7B-Instruct-v0.2 (quantized GGUF).
- **Vector Store**: ChromaDB with Multilingual-E5-Large embeddings.

## 🏃‍♂️ Quick Start

To run the entire ecosystem on your local machine (optimized for M2 Mac):

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Ash-D3v/PS-HK19_Genetic_Lords_ASCEND-AI.git
   cd PS-HK19_Genetic_Lords_ASCEND-AI
   ```

2. **Ensure prerequisites**:
   - Node.js (v18+)
   - Python 3.10+
   - NCERT textbook chunks indexed in ChromaDB.

3. **Start all services**:
   ```bash
   ./run.sh
   ```
   *This script will parallelize the startup of the backend, chatbot, and landing page, automatically opening your browser once ready.*

## 📂 Project Structure

- `/Frontend`: The cinematic landing page.
- `/ai-chatbot-app`: The student interaction interface.
- `/backend`: The RAG pipeline core, API server, and model services.
- `run.sh`: Unified service orchestrator.

## 📝 Configuration

- Backend environment variables are managed in `backend/.env`.
- LLM optimization parameters are in `backend/config/mistral_optimization.yaml`.

---
**Developed by Genetic Lords (Team PS-HK19)**
