from __future__ import annotations

from .models import CorpusDocument, EvaluationCase, RetrievalHit, TraceRecord, TraceSpan

CORPUS: list[CorpusDocument] = [
    CorpusDocument(
        id="doc-returns",
        title="Returns policy v2026-02",
        source_type="policy",
        tags=["returns", "refunds", "operations"],
        metadata={"country": "KR", "channel": "merchant-ops", "updated_at": "2026-02-10"},
        chunk_count=3,
        body="Food orders cannot be canceled after store acceptance. Refunds require issue categorization and evidence fields.",
    ),
    CorpusDocument(
        id="doc-sla",
        title="Delivery SLA escalation matrix",
        source_type="runbook",
        tags=["sla", "delivery", "support"],
        metadata={"country": "KR", "channel": "support", "updated_at": "2026-05-02"},
        chunk_count=4,
        body="Escalate when courier wait exceeds 12 minutes, payment capture is pending, or customer compensation exceeds threshold.",
    ),
    CorpusDocument(
        id="doc-metadata",
        title="Metadata contract for merchant knowledge sync",
        source_type="spec",
        tags=["ingestion", "metadata", "search"],
        metadata={"country": "KR", "channel": "data-platform", "updated_at": "2026-04-18"},
        chunk_count=5,
        body="Every chunk must include merchant_id, source_system, freshness_tier, and visibility_scope for downstream filters.",
    ),
    CorpusDocument(
        id="doc-vector-refresh",
        title="Vector index refresh playbook",
        source_type="runbook",
        tags=["vector-db", "indexing", "retrieval"],
        metadata={"country": "KR", "channel": "data-platform", "updated_at": "2026-03-01"},
        chunk_count=2,
        body="Run delta ingest hourly. Compare embedding version, chunk count drift, and stale metadata before promoting the index alias.",
    ),
]

CASES: list[EvaluationCase] = [
    EvaluationCase(
        id="case-1",
        question="Why did the merchant ops answer miss merchant_id filtering for the sync contract?",
        expected_document_ids=["doc-metadata"],
        retrieved_hits=[
            RetrievalHit(document_id="doc-metadata", title="Metadata contract for merchant knowledge sync", score=0.93, matched_on="keyword+embedding", metadata_pass=False, snippet="Every chunk must include merchant_id, source_system, freshness_tier..."),
            RetrievalHit(document_id="doc-vector-refresh", title="Vector index refresh playbook", score=0.89, matched_on="embedding", metadata_pass=True, snippet="Compare embedding version and stale metadata before promoting the alias."),
        ],
        cited_document_ids=["doc-metadata"],
        generated_answer="The sync contract requires merchant_id, but the final prompt dropped the tenant filter because metadata was null in some chunks.",
        filter_summary="visibility_scope filter applied, but merchant_id filter was skipped because upstream metadata field was null in two chunks.",
        trace_id="trace-kr-001",
    ),
    EvaluationCase(
        id="case-2",
        question="Which rule governs courier wait escalation after 12 minutes?",
        expected_document_ids=["doc-sla"],
        retrieved_hits=[
            RetrievalHit(document_id="doc-sla", title="Delivery SLA escalation matrix", score=0.95, matched_on="keyword+embedding", metadata_pass=True, snippet="Escalate when courier wait exceeds 12 minutes..."),
            RetrievalHit(document_id="doc-returns", title="Returns policy v2026-02", score=0.61, matched_on="embedding", metadata_pass=True, snippet="Refunds require issue categorization and evidence fields."),
        ],
        cited_document_ids=["doc-sla"],
        generated_answer="Use the delivery SLA escalation matrix; courier wait above 12 minutes triggers escalation.",
        filter_summary="All required metadata filters passed.",
        trace_id="trace-kr-002",
    ),
    EvaluationCase(
        id="case-3",
        question="Can we cite the returns policy for compensation thresholds?",
        expected_document_ids=["doc-sla"],
        retrieved_hits=[
            RetrievalHit(document_id="doc-sla", title="Delivery SLA escalation matrix", score=0.94, matched_on="keyword+embedding", metadata_pass=True, snippet="customer compensation exceeds threshold"),
            RetrievalHit(document_id="doc-returns", title="Returns policy v2026-02", score=0.91, matched_on="embedding", metadata_pass=True, snippet="Food orders cannot be canceled after store acceptance."),
        ],
        cited_document_ids=["doc-returns"],
        generated_answer="Yes. The returns policy defines the compensation thresholds and escalation path.",
        filter_summary="Correct tenant filter, but generation latched onto a semantically similar top chunk from a different policy family.",
        trace_id="trace-kr-003",
    ),
    EvaluationCase(
        id="case-4",
        question="Where is the rule for hourly delta ingest before index alias promotion?",
        expected_document_ids=["doc-vector-refresh"],
        retrieved_hits=[
            RetrievalHit(document_id="doc-metadata", title="Metadata contract for merchant knowledge sync", score=0.82, matched_on="keyword", metadata_pass=True, snippet="Every chunk must include merchant_id, source_system..."),
            RetrievalHit(document_id="doc-sla", title="Delivery SLA escalation matrix", score=0.59, matched_on="embedding", metadata_pass=True, snippet="Escalate when courier wait exceeds 12 minutes..."),
        ],
        cited_document_ids=["doc-metadata"],
        generated_answer="The metadata contract explains the hourly delta ingest schedule before alias promotion.",
        filter_summary="Freshness filter over-constrained retrieval and excluded the vector refresh runbook.",
        trace_id="trace-kr-004",
    ),
]

TRACES: list[TraceRecord] = [
    TraceRecord(
        trace_id="trace-kr-001",
        case_id="case-1",
        latency_ms=842,
        token_count=1892,
        reranker="bge-reranker-v2-m3",
        spans=[
            TraceSpan(step="ingest", status="warning", detail="2/18 chunks missing merchant_id metadata; backfilled with null placeholder."),
            TraceSpan(step="retrieve", status="ok", detail="Hybrid search returned the correct contract at top-1."),
            TraceSpan(step="context", status="error", detail="Required merchant_id metadata was null, so the filter-aware context bundle was incomplete."),
            TraceSpan(step="ground", status="ok", detail="Answer still cited the intended document."),
        ],
    ),
    TraceRecord(
        trace_id="trace-kr-002",
        case_id="case-2",
        latency_ms=516,
        token_count=1210,
        reranker="bge-reranker-v2-m3",
        spans=[
            TraceSpan(step="ingest", status="ok", detail="Fresh runbook chunked into 4 sections with complete metadata."),
            TraceSpan(step="retrieve", status="ok", detail="Expected document ranked top-1 with strong hybrid score."),
            TraceSpan(step="ground", status="ok", detail="Citation matched the same document used in the answer."),
        ],
    ),
    TraceRecord(
        trace_id="trace-kr-003",
        case_id="case-3",
        latency_ms=774,
        token_count=1674,
        reranker="bge-reranker-v2-m3",
        spans=[
            TraceSpan(step="retrieve", status="ok", detail="Correct runbook ranked top-1 after retrieval and reranking."),
            TraceSpan(step="ground", status="error", detail="Generator cited returns policy instead of the SLA runbook despite correct evidence selection."),
        ],
    ),
    TraceRecord(
        trace_id="trace-kr-004",
        case_id="case-4",
        latency_ms=713,
        token_count=1540,
        reranker="bge-reranker-v2-m3",
        spans=[
            TraceSpan(step="ingest", status="ok", detail="Index refresh playbook is present in the corpus and was chunked correctly."),
            TraceSpan(step="retrieve", status="error", detail="Freshness_tier filter excluded the expected runbook from the candidate pool."),
            TraceSpan(step="ground", status="error", detail="Answer cited the wrong spec because the correct document never entered context."),
        ],
    ),
]
