import { useEffect, useMemo, useState } from 'react'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://127.0.0.1:8000'

function StatusPill({ value }) {
  return <span className={`pill pill-${value}`}>{value.replace('_', ' ')}</span>
}

function MetricCard({ label, value, hint }) {
  return (
    <div className="metric-card">
      <p>{label}</p>
      <h3>{value}</h3>
      <span>{hint}</span>
    </div>
  )
}

function App() {
  const [data, setData] = useState(null)
  const [selectedCaseId, setSelectedCaseId] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch(`${API_BASE}/api/dashboard`)
      .then(async (response) => {
        if (!response.ok) throw new Error('Failed to load dashboard data')
        return response.json()
      })
      .then((payload) => {
        setData(payload)
        setSelectedCaseId(payload.cases[0]?.id ?? null)
      })
      .catch((err) => setError(err.message))
  }, [])

  const selected = useMemo(() => {
    if (!data || !selectedCaseId) return null
    const testCase = data.cases.find((item) => item.id === selectedCaseId)
    const evaluation = data.evaluations.find((item) => item.case_id === selectedCaseId)
    const trace = data.traces.find((item) => item.case_id === selectedCaseId)
    return { testCase, evaluation, trace }
  }, [data, selectedCaseId])

  if (error) {
    return <main className="page"><div className="error-box">{error}</div></main>
  }

  if (!data) {
    return <main className="page"><div className="loading">Loading Grounding Gate…</div></main>
  }

  return (
    <main className="page">
      <section className="hero">
        <div>
          <p className="eyebrow">Grounding Gate</p>
          <h1>RAG regression workbench for retrieval, ranking, and grounded citations</h1>
          <p className="lede">Built as a portfolio artifact for data-service AI teams: inspect ingestion contracts, hybrid retrieval, reranking failures, and trace-level grounding issues without hiding them behind a chatbot shell.</p>
        </div>
        <div className="hero-panel">
          <p>Pipeline</p>
          <ol>
            {data.overview.ingestion_stages.map((stage) => (
              <li key={stage}>{stage}</li>
            ))}
          </ol>
        </div>
      </section>

      <section className="metrics-grid">
        <MetricCard label="Corpus docs" value={data.overview.corpus_documents} hint="Fixture corpus with metadata contracts" />
        <MetricCard label="Eval cases" value={data.overview.evaluation_cases} hint="Each case labels the expected support doc" />
        <MetricCard label="Pass rate" value={`${data.overview.pass_rate}%`} hint="Regression health across retrieval and grounding" />
        <MetricCard label="Avg latency" value={`${data.overview.avg_latency_ms}ms`} hint="Langfuse-style trace signal for slow runs" />
      </section>

      <section className="layout-grid">
        <div className="panel">
          <div className="panel-header">
            <div>
              <p className="eyebrow">Failure map</p>
              <h2>Eval cases</h2>
            </div>
          </div>

          <div className="case-list">
            {data.cases.map((item) => {
              const evaluation = data.evaluations.find((result) => result.case_id === item.id)
              return (
                <button
                  key={item.id}
                  className={`case-card ${selectedCaseId === item.id ? 'active' : ''}`}
                  onClick={() => setSelectedCaseId(item.id)}
                >
                  <div className="case-card-top">
                    <strong>{item.id}</strong>
                    <StatusPill value={evaluation.failure_type} />
                  </div>
                  <p>{item.question}</p>
                </button>
              )
            })}
          </div>
        </div>

        {selected && (
          <div className="panel detail-panel">
            <div className="panel-header">
              <div>
                <p className="eyebrow">Selected case</p>
                <h2>{selected.testCase.id}</h2>
              </div>
              <StatusPill value={selected.evaluation.failure_type} />
            </div>

            <div className="detail-block">
              <h3>Question</h3>
              <p>{selected.testCase.question}</p>
            </div>

            <div className="detail-block two-col">
              <div>
                <h3>Expected docs</h3>
                <ul>
                  {selected.testCase.expected_document_ids.map((doc) => <li key={doc}>{doc}</li>)}
                </ul>
              </div>
              <div>
                <h3>Cited docs</h3>
                <ul>
                  {selected.testCase.cited_document_ids.map((doc) => <li key={doc}>{doc}</li>)}
                </ul>
              </div>
            </div>

            <div className="detail-block">
              <h3>Retrieved hits</h3>
              <div className="hit-table">
                {selected.testCase.retrieved_hits.map((hit, index) => (
                  <div key={hit.document_id} className="hit-row">
                    <div>
                      <strong>#{index + 1} {hit.title}</strong>
                      <p>{hit.snippet}</p>
                    </div>
                    <div className="hit-meta">
                      <span>{hit.score}</span>
                      <span>{hit.matched_on}</span>
                      <span>{hit.metadata_pass ? 'metadata ok' : 'metadata fail'}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="detail-block">
              <h3>Diagnosis</h3>
              <p>{selected.evaluation.why}</p>
              <p className="next-action">Next action: {selected.evaluation.next_action}</p>
            </div>

            <div className="detail-block">
              <h3>Trace spans</h3>
              <div className="trace-list">
                {selected.trace.spans.map((span) => (
                  <div key={span.step} className={`trace-item trace-${span.status}`}>
                    <div>
                      <strong>{span.step}</strong>
                      <p>{span.detail}</p>
                    </div>
                    <span>{span.status}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </section>

      <section className="panel corpus-panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Ingestion fixtures</p>
            <h2>Corpus + metadata contract</h2>
          </div>
        </div>
        <div className="corpus-grid">
          {data.corpus.map((doc) => (
            <article key={doc.id} className="corpus-card">
              <div className="corpus-card-top">
                <strong>{doc.title}</strong>
                <span>{doc.source_type}</span>
              </div>
              <p>{doc.body}</p>
              <div className="tag-row">
                {doc.tags.map((tag) => <span key={tag}>{tag}</span>)}
              </div>
              <div className="meta-list">
                {Object.entries(doc.metadata).map(([key, value]) => (
                  <div key={key}><strong>{key}</strong><span>{value}</span></div>
                ))}
              </div>
            </article>
          ))}
        </div>
      </section>
    </main>
  )
}

export default App
