import { CitationChips } from "./Citations";

const labels = { problem: "Problem", motivation: "Motivation", methodology: "Methodology", datasets: "Datasets", models: "Models", metrics: "Metrics", results: "Results", limitations: "Limitations", future_work: "Future work" };

export default function Analysis({ result, loading, onSummarize, onExtract, activeDocument }) {
  return <aside className="analysis-panel"><div className="panel-heading"><span>Paper intelligence</span>{activeDocument && <small>{activeDocument.title}</small>}</div>{!activeDocument ? <p className="muted">Select a paper to summarize its research contribution.</p> : <><div className="action-row"><button onClick={onSummarize} disabled={loading}>{loading ? "Working…" : "Summarize"}</button><button className="secondary" onClick={onExtract} disabled={loading}>Extract JSON</button></div>{result && <div className="analysis-result">{Object.entries(result.information).map(([key, value]) => <div className="analysis-field" key={key}><strong>{labels[key]}</strong><p>{Array.isArray(value) ? (value.join(" · ") || "Not found") : (value || "Not found")}</p></div>)}<CitationChips citations={result.citations} /></div>}</>}</aside>;
}
