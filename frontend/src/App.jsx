import { useEffect, useMemo, useState } from "react";
import { api } from "./services/api";
import Library from "./components/Library";
import Chat from "./components/Chat";
import Analysis from "./components/Analysis";
import { CitationChips } from "./components/Citations";
import Evaluation from "./components/Evaluation";

function App() {
  const [documents, setDocuments] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [selectedIds, setSelectedIds] = useState([]);
  const [messages, setMessages] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [status, setStatus] = useState({ online: false, demo: false });
  const [error, setError] = useState("");
  const [uploading, setUploading] = useState(false);
  const [pending, setPending] = useState(false);
  const [analysisLoading, setAnalysisLoading] = useState(false);
  const [debug, setDebug] = useState(false);
  const [evaluation, setEvaluation] = useState(null);

  const activeDocument = useMemo(() => documents.find((document) => document.id === activeId) || null, [documents, activeId]);
  const activeScope = selectedIds.length ? selectedIds : activeId ? [activeId] : undefined;

  async function refresh() {
    try {
      const [health, library, latestEvaluation] = await Promise.all([api.health(), api.documents(), api.evaluation()]);
      setStatus({ online: health.status === "ok", demo: health.demo_mode });
      setDocuments(library);
      setEvaluation(latestEvaluation);
      setActiveId((current) => current || library[0]?.id || null);
    } catch (requestError) { setError(requestError.message); }
  }
  useEffect(() => { refresh(); }, []);

  async function upload(file) {
    setUploading(true); setError("");
    try { const result = await api.upload(file); await refresh(); setActiveId(result.document.id); if (result.duplicate) setError("This PDF is already indexed; its existing document was selected."); }
    catch (requestError) { setError(requestError.message); }
    finally { setUploading(false); }
  }
  function toggleCompare(id) {
    setSelectedIds((current) => current.includes(id) ? current.filter((item) => item !== id) : current.length === 5 ? current : [...current, id]);
    setComparison(null);
  }
  async function send(question) {
    setPending(true); setError(""); setMessages((current) => [...current, { role: "user", content: question }]);
    try {
      const prior = [...messages].reverse().find((message) => message.role === "assistant");
      const result = await api.chat({ question, conversation_id: prior?.conversationId, document_ids: activeScope, debug });
      setMessages((current) => [...current, { role: "assistant", content: result.answer, conversationId: result.conversation_id, citations: result.citations, evidence: result.evidence, debug: result.debug }]);
    } catch (requestError) { setError(requestError.message); }
    finally { setPending(false); }
  }
  async function runAnalysis(kind) {
    if (!activeId) return;
    setAnalysisLoading(true); setError("");
    try { setAnalysis(kind === "summary" ? await api.summarize(activeId) : await api.extract(activeId)); }
    catch (requestError) { setError(requestError.message); }
    finally { setAnalysisLoading(false); }
  }
  async function compare() {
    if (selectedIds.length < 2) { setError("Select at least two papers in the library to compare."); return; }
    setError("");
    try { setComparison(await api.compare(selectedIds)); }
    catch (requestError) { setError(requestError.message); }
  }

  return <main className="app-shell"><header className="topbar"><div className="brand"><span className="brand-mark">R</span><div><strong>ResearchRAG</strong><span>AI-powered research paper intelligence</span></div></div><div className="top-actions"><label className="debug-toggle"><input type="checkbox" checked={debug} onChange={(event) => setDebug(event.target.checked)} /> Debug pipeline</label><span className={`status ${status.online ? "online" : "offline"}`}>{status.online ? "API connected" : "API offline"}</span>{status.demo && <span className="mode">Demo mode</span>}</div></header>{error && <div className="error-banner" role="alert">{error}<button onClick={() => setError("")}>×</button></div>}<div className="workspace"><Library documents={documents} activeId={activeId} selectedIds={selectedIds} onSelect={(id) => { setActiveId(id); setAnalysis(null); }} onToggleCompare={toggleCompare} onUpload={upload} uploading={uploading} /><Chat messages={messages} onSend={send} pending={pending} debug={debug} /><Analysis result={analysis} loading={analysisLoading} onSummarize={() => runAnalysis("summary")} onExtract={() => runAnalysis("extract")} activeDocument={activeDocument} /></div><section className="comparison"><div><p className="eyebrow">Cross-paper analysis</p><h2>Compare selected papers</h2><p>{selectedIds.length}/5 selected. Choose two to five papers from the library.</p></div><button onClick={compare} disabled={selectedIds.length < 2}>Compare papers</button>{comparison && <div className="comparison-result"><div className="comparison-scroll"><table><thead><tr><th>Aspect</th>{comparison.papers.map((paper) => <th key={paper.document_id}>{paper.title}</th>)}</tr></thead><tbody>{comparison.rows.map((row) => <tr key={row.aspect}><th>{row.aspect}</th>{row.cells.map((cell, index) => <td key={`${row.aspect}-${index}`}>{cell.text || "Not found"}{cell.citation_markers.length > 0 && <span className="cell-citations"> {cell.citation_markers.map((marker) => `[${marker}]`).join(" ")}</span>}</td>)}</tr>)}</tbody></table></div><CitationChips citations={comparison.citations} /></div>}</section><Evaluation result={evaluation} /></main>;
}

export default App;
