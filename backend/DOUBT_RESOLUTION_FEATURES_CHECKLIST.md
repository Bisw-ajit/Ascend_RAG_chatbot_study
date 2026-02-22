# AI-Driven Doubt Resolution System — Features Checklist

Build an AI-driven doubt resolution system that answers student questions using trusted learning material, adapts explanations to the student's level, and clearly communicates confidence and limitations.

**Scope (current):** No login/signup; no database in use yet. When a database is introduced, use **PostgreSQL**. RAG uses **ChromaDB** (already in use).

---

## Core: Context-Aware Answering (RAG)

| # | Feature | Status | Notes |
|---|--------|--------|--------|
| 1 | **Retrieval-Augmented Generation (RAG)** using class notes, PDFs, and textbooks (sample content) | ✅ Done | ChromaDB + sentence-transformers / multilingual-e5-large; vector store with grade/subject/language filters |
| 2 | **Source-grounded answers only** | ✅ Done | Answers constrained to retrieved context; citations in body (e.g. [Source N, Page: X] / [स्रोत N, पृष्ठ: X]) |
| 3 | **Maintaining syllabus alignment** | ✅ Done | RAG over NCERT/learning materials only; prompts enforce “only from provided context” |

---

## Preventing Hallucinations & Handling Questions

| # | Feature | Status | Notes |
|---|--------|--------|--------|
| 4 | **Preventing hallucinations** | ✅ Done | RAG-only answers; prompts instruct “if not in context, say so”; confidence in response |
| 5 | **Handling vague or incomplete questions** | ✅ Done | Prompt instructs LLM to ask one short clarifying question when question is vague; response can include `suggested_clarification` / `follow_up_question` |

---

## Adaptive Explanation Engine

| # | Feature | Status | Notes |
|---|--------|--------|--------|
| 6 | **Adapting explanation depth** | ✅ Done | `explanation_mode` and `difficulty_level` in API and LLM prompts |
| 7 | **Modes: quick answer, step-by-step, example-based** | ✅ Done | `POST /query` accepts `explanation_mode`: quick \| step_by_step \| example_based; prompts tailor response style |
| 8 | **Difficulty adjustment based on student choice** | ✅ Done | `POST /query` accepts `difficulty_level`: beginner \| intermediate \| advanced; prompts adjust vocabulary and depth |

---

## Confidence & Limitations

| # | Feature | Status | Notes |
|---|--------|--------|--------|
| 9 | **Clearly communicate confidence and limitations** | ✅ Done | Confidence score in response; prompts ask for honest confidence and limitations |

---

## Conversational Memory

| # | Feature | Status | Notes |
|---|--------|--------|--------|
| 10 | **Multi-turn doubt handling** | ✅ Done | In-memory session store; send `session_id` in `POST /query`; last 10 turns passed to LLM as context |
| 11 | **Follow-up clarification questions by AI** | ✅ Done | Prompt asks for one clarifying question when vague; response may include `follow_up_question` |
| 12 | **Avoid repeating explanations unnecessarily** | ✅ Done | Previous conversation context injected into prompt; LLM instructed to refer back instead of repeating |

---

## Student Insight Panel

| # | Feature | Status | Notes |
|---|--------|--------|--------|
| 13 | **Frequently asked topics** | ✅ Done | `GET /insights/frequently-asked`; in-memory aggregation by (subject, grade); use PostgreSQL for persistence when needed |
| 14 | **Self-reported confusion areas** | ✅ Done | `GET /insights/confusion-areas`, `POST /insights/mark-confusion` (topic, level, reason); in-memory |
| 15 | **Learning history (lightweight)** | ✅ Done | `GET /insights/history?session_id=...` returns Q&A turns for session; in-memory |

---

## Infrastructure (Current Decisions)

| # | Item | Status | Notes |
|---|------|--------|--------|
| 16 | **No login / signup** | ✅ By design | Not implemented; out of scope for now |
| 17 | **No database in use** | ✅ By design | When DB is added → use **PostgreSQL** |
| 18 | **RAG vector store: ChromaDB** | ✅ Done | In use for embeddings and retrieval |

---

## Summary

| Category | Done | Not done |
|----------|------|----------|
| Context-aware answering (RAG) | 3 | 0 |
| Hallucination / vague questions | 2 | 0 |
| Adaptive explanation engine | 3 | 0 |
| Confidence & limitations | 1 | 0 |
| Conversational memory | 3 | 0 |
| Student insight panel | 3 | 0 |
| Infrastructure | 2 | 0 |
| **Total** | **17** | **0** |

---

### Implementation notes (current)

- **No login/signup or database** in use. When you add a DB, use **PostgreSQL**.
- **Conversation memory & insights** use in-memory storage (`services/memory/conversation_memory.py`). Data is per-process and lost on restart. Replace with PostgreSQL for persistence.
- **RAG** uses **ChromaDB** (unchanged).
- **Adaptive engine**: `POST /query` accepts optional `session_id`, `explanation_mode` (quick \| step_by_step \| example_based), `difficulty_level` (beginner \| intermediate \| advanced).
- **Insights**: `GET /insights/frequently-asked`, `GET /insights/confusion-areas`, `POST /insights/mark-confusion`, `GET /insights/history?session_id=...`.

*Last updated after implementing unchecked features: all checklist items implemented (in-memory where no DB).*
