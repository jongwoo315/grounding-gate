from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .service import build_dashboard, get_trace

app = FastAPI(
    title="Grounding Gate API",
    version="0.1.0",
    summary="RAG retrieval debugger with ingestion, ranking, grounding, and trace views.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/dashboard")
async def dashboard():
    return build_dashboard()


@app.get("/api/traces/{trace_id}")
async def trace_detail(trace_id: str):
    trace = get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace
