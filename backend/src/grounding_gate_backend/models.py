from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

FailureType = Literal["retrieval", "ranking", "context_construction", "grounding", "pass"]


class CorpusDocument(BaseModel):
    id: str
    title: str
    source_type: str
    tags: list[str]
    metadata: dict[str, str]
    chunk_count: int
    body: str


class RetrievalHit(BaseModel):
    document_id: str
    title: str
    score: float
    matched_on: str
    metadata_pass: bool
    snippet: str


class EvaluationCase(BaseModel):
    id: str
    question: str
    expected_document_ids: list[str]
    retrieved_hits: list[RetrievalHit]
    cited_document_ids: list[str]
    generated_answer: str
    filter_summary: str
    trace_id: str


class EvaluationResult(BaseModel):
    case_id: str
    failure_type: FailureType
    score: int = Field(ge=0, le=100)
    why: str
    next_action: str


class TraceSpan(BaseModel):
    step: str
    status: Literal["ok", "warning", "error"]
    detail: str


class TraceRecord(BaseModel):
    trace_id: str
    case_id: str
    latency_ms: int
    token_count: int
    reranker: str
    spans: list[TraceSpan]


class DashboardOverview(BaseModel):
    project: str
    focus: str
    corpus_documents: int
    evaluation_cases: int
    pass_rate: int
    avg_latency_ms: int
    failure_breakdown: dict[str, int]
    ingestion_stages: list[str]


class DashboardPayload(BaseModel):
    overview: DashboardOverview
    cases: list[EvaluationCase]
    evaluations: list[EvaluationResult]
    traces: list[TraceRecord]
    corpus: list[CorpusDocument]
