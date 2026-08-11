import { useState } from "react";
import { CitationChips, EvidencePanel } from "./Citations";

export default function Chat({ messages, onSend, pending, debug }) {
  const [question, setQuestion] = useState("");
  function submit(event) { event.preventDefault(); const trimmed = question.trim(); if (!trimmed || pending) return; onSend(trimmed); setQuestion(""); }
  return <section className="chat-panel"><div className="chat-intro"><p className="eyebrow">Evidence-first research chat</p><h1>Ask your papers, not the internet.</h1><p>Answers are grounded only in indexed PDFs and include page-level evidence.</p></div><div className="message-list">{messages.length === 0 ? <div className="empty-chat"><span>⌁</span><p>Try: “What methodology does this paper use?”</p></div> : messages.map((message, index) => <article className={`message ${message.role}`} key={`${message.role}-${index}`}><div className="message-label">{message.role === "user" ? "You" : "ResearchRAG"}</div><p>{message.content}</p>{message.citations && <CitationChips citations={message.citations} />}{message.evidence && <EvidencePanel evidence={message.evidence} />}{message.debug && debug && <details className="debug-panel"><summary>Pipeline debug</summary><pre>{JSON.stringify(message.debug, null, 2)}</pre></details>}</article>)}</div><form className="chat-composer" onSubmit={submit}><textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask a question about the selected papers…" rows="2" /><button disabled={pending}>{pending ? "Thinking…" : "Send"}</button></form></section>;
}
