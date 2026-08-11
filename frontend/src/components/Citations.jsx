export function CitationChips({ citations = [] }) {
  if (!citations.length) return null;
  return <div className="citation-row">{citations.map((citation) => <button className="citation-chip" key={citation.marker} title={citation.excerpt}>[{citation.marker}] {citation.paper_title}, p. {citation.page_number}</button>)}</div>;
}

export function EvidencePanel({ evidence = [] }) {
  if (!evidence.length) return null;
  return <details className="evidence-panel"><summary>Retrieved evidence ({evidence.length})</summary><div className="evidence-list">{evidence.map((item) => <article key={item.chunk_id} className="evidence-item"><div className="evidence-meta">{item.title} · p. {item.page_number}{item.section ? ` · ${item.section}` : ""}</div><p>{item.text}</p><small>Hybrid {item.hybrid_score.toFixed(2)} · Semantic {item.semantic_score.toFixed(2)} · BM25 {item.bm25_score.toFixed(2)}</small></article>)}</div></details>;
}
