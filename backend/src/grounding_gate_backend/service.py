from __future__ import annotations

from collections import Counter

from .data import CASES, CORPUS, TRACES
from .models import DashboardOverview, DashboardPayload, EvaluationCase, EvaluationResult, FailureType, TraceRecord


def classify_case(case: EvaluationCase) -> EvaluationResult:
    expected = set(case.expected_document_ids)
    retrieved = [hit.document_id for hit in case.retrieved_hits]
    cited = set(case.cited_document_ids)

    if not expected.intersection(retrieved):
        return EvaluationResult(
            case_id=case.id,
            failure_type="retrieval",
            score=24,
            why="Expected source never appeared in the retrieved set.",
            next_action="Inspect chunking, embedding coverage, and filter constraints before reranking.",
        )

    best_expected_rank = min(retrieved.index(doc_id) for doc_id in expected if doc_id in retrieved)
    if best_expected_rank > 0:
        return EvaluationResult(
            case_id=case.id,
            failure_type="ranking",
            score=56,
            why="The right document was retrieved but ranked below a less relevant hit.",
            next_action="Tune reranker features and add hard business-rule boosts for high-signal metadata.",
        )

    if any(not hit.metadata_pass for hit in case.retrieved_hits if hit.document_id in expected):
        return EvaluationResult(
            case_id=case.id,
            failure_type="context_construction",
            score=48,
            why="The right document exists, but metadata/filter quality degraded the final context bundle.",
            next_action="Validate ingestion contracts and fail the pipeline when required metadata is null.",
        )

    if not expected.issubset(cited):
        return EvaluationResult(
            case_id=case.id,
            failure_type="grounding",
            score=63,
            why="Answer generation cited a different source than the validated retrieval target.",
            next_action="Add citation guards that require answer spans to map back to the selected support documents.",
        )

    return EvaluationResult(
        case_id=case.id,
        failure_type="pass",
        score=93,
        why="Retrieval, ranking, context construction, and citation grounding all aligned.",
        next_action="Use this case as a regression fixture in CI and before index refreshes.",
    )


def build_dashboard() -> DashboardPayload:
    evaluations = [classify_case(case) for case in CASES]
    failure_breakdown = Counter(result.failure_type for result in evaluations)
    pass_rate = round(100 * failure_breakdown.get("pass", 0) / len(evaluations)) if evaluations else 0
    avg_latency = round(sum(trace.latency_ms for trace in TRACES) / len(TRACES)) if TRACES else 0

    overview = DashboardOverview(
        project="Grounding Gate",
        focus="RAG retrieval debugging for backend and data-platform teams",
        corpus_documents=len(CORPUS),
        evaluation_cases=len(CASES),
        pass_rate=pass_rate,
        avg_latency_ms=avg_latency,
        failure_breakdown=dict(failure_breakdown),
        ingestion_stages=[
            "Source sync fixtures -> chunk + metadata validation",
            "Hybrid retrieval -> metadata filters -> reranking",
            "Citation check -> failure classification -> trace review",
        ],
    )
    return DashboardPayload(
        overview=overview,
        cases=CASES,
        evaluations=evaluations,
        traces=TRACES,
        corpus=CORPUS,
    )


def get_trace(trace_id: str) -> TraceRecord | None:
    return next((trace for trace in TRACES if trace.trace_id == trace_id), None)
