export default function Library({ documents, activeId, selectedIds, onSelect, onToggleCompare, onUpload, uploading }) {
  return <aside className="library-panel">
    <label className={`upload-control ${uploading ? "is-loading" : ""}`}><input type="file" accept="application/pdf" onChange={(event) => event.target.files?.[0] && onUpload(event.target.files[0])} disabled={uploading} />{uploading ? "Processing paper…" : "Upload PDF"}</label>
    <div className="library-heading"><span>Research library</span><span>{documents.length}</span></div>
    <div className="document-list">{documents.length === 0 ? <p className="muted">Upload a PDF to build your library.</p> : documents.map((document) => <article key={document.id} className={`document-card ${document.id === activeId ? "active" : ""}`}><button className="document-select" onClick={() => onSelect(document.id)}><strong>{document.title}</strong><span>{document.authors || document.filename}</span><small>{document.page_count} page{document.page_count === 1 ? "" : "s"} · {document.chunk_count} chunks</small></button><label className="compare-toggle"><input type="checkbox" checked={selectedIds.includes(document.id)} onChange={() => onToggleCompare(document.id)} /> Compare</label></article>)}</div>
  </aside>;
}
