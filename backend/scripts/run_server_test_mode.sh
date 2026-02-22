#!/usr/bin/env bash
# Run API server in TEST_MODE for TestSprite / pytest (no LLM or vector store).
cd "$(dirname "$0")/.."
export TEST_MODE=1
exec python scripts/api_server.py
