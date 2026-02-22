# TestSprite Setup for NCERT Doubt Solver

This project is configured to use [TestSprite](https://www.testsprite.com/) (AI API testing) via MCP in Cursor for the **whole project** (backend API + frontend).

## 1. Get your TestSprite API key

1. Sign up or sign in at **[TestSprite Dashboard](https://www.testsprite.com/dashboard)**.
2. Go to **Settings → API Keys**.
3. Click **New API Key**, copy it (it won’t be shown again).

## 2. Add the API key in this project

```bash
cp .cursor/mcp.json.example .cursor/mcp.json
```

Open **`.cursor/mcp.json`** and replace `YOUR_TESTSPRITE_API_KEY` with your real key.  
(The file `.cursor/mcp.json` is in `.gitignore` so your key is never committed.)

## 3. Restart Cursor

- Fully quit Cursor and reopen this project folder (`ncert-doubt-solver-opea`).
- MCP servers load only at startup, so the TestSprite server will appear after restart.

## 4. Enable TestSprite in Cursor

- In Cursor: **Chat → Auto-Run** (or **Tools & Integration**) set to **“Ask every time”** or **“Run everything”** so TestSprite can run tests (sandbox can limit it).
- You should see **TestSprite** under MCP / integrated tools in Cursor.

## 5. Run the backend (for API tests)

TestSprite will call your backend API. From the repo root:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python scripts/api_server.py
```

Backend runs at **http://localhost:8000**. OpenAPI spec: **http://localhost:8000/openapi.json**.

**For TestSprite / CI (no LLM or vector store):** Start with `TEST_MODE=1` so the API starts without loading the model:

```bash
TEST_MODE=1 python scripts/api_server.py
```

Then run the project’s API tests: `pytest tests/ -v` (from `backend/`).

## 6. Use TestSprite for the whole project

- **Backend (FastAPI):** Use TestSprite to create/run API tests against `http://localhost:8000` (e.g. from the TestSprite UI or MCP tools: “Create tests for this API” and point to `/openapi.json` or the base URL).
- **Frontend (Next.js in `ai-chatbot-app/`):** Use TestSprite’s UI/front-end testing features against your running Next.js app (e.g. `npm run dev` in `ai-chatbot-app`), so the “whole project” is covered.

In Cursor you can ask the AI to “run TestSprite tests” or “create TestSprite tests for the backend and frontend” once the MCP is connected.

## 7. One-click install (alternative)

If you prefer not to edit `mcp.json` manually:

1. In Cursor go to **Settings (⌘⇧J) → Tools & Integration → Add custom MCP**.
2. Use TestSprite’s [one-click install](https://docs.testsprite.com/mcp/getting-started/installation) and enter your API key when prompted.

Once you have `.cursor/mcp.json` with your key and restart Cursor, TestSprite is configured for this whole project.
