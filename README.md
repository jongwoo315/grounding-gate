# Grounding Gate

Grounding Gate is a FastAPI + React workbench for debugging **RAG retrieval failures** before they ship.

Instead of acting like another chatbot wrapper, it makes the backend workflow visible:

• ingestion fixtures and metadata contracts
• hybrid retrieval and reranking outcomes
• failure classification across retrieval, ranking, context construction, and grounding
• trace-style spans for regression review

This project is intentionally aligned to a data-service AI role:

• **RAG / knowledge systems:** labeled retrieval cases, citations, and grounded answer checks
• **data pipeline thinking:** metadata-aware ingestion contract and index-refresh style corpus fixtures
• **FastAPI orchestration:** typed API serving dashboard data and trace details
• **LLMOps / observability:** trace spans and regression cases that can be promoted into CI

## Stack

• `backend/` — FastAPI + Pydantic + uv
• `frontend/` — React + Vite

## What the MVP demonstrates

1. A small corpus with document metadata and chunking context
2. Eval cases with expected support documents
3. Automatic failure typing:
   • retrieval
   • ranking
   • context construction
   • grounding
4. Trace records that show where the pipeline broke

## Run locally

### Backend

```bash
cd backend
uv sync
uv run uvicorn grounding_gate_backend.app:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend expects the API at `http://127.0.0.1:8000` by default.
Override with `VITE_API_BASE` if needed.

## Verify

```bash
cd backend && uv run pytest
cd frontend && npm run build
```
