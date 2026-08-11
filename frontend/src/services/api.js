const baseUrl = import.meta.env.VITE_API_URL || "/api";

async function request(path, options = {}) {
  const response = await fetch(`${baseUrl}${path}`, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${response.status})`);
  }
  return response.json();
}

export const api = {
  health: () => request("/health"),
  documents: () => request("/documents"),
  document: (id) => request(`/documents/${id}`),
  upload: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/documents/upload", { method: "POST", body: form });
  },
  search: (payload) => request("/search", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
  chat: (payload) => request("/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }),
  summarize: (id) => request(`/papers/${id}/summarize`, { method: "POST" }),
  extract: (id) => request(`/papers/${id}/extract`, { method: "POST" }),
  compare: (documentIds) => request("/papers/compare", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ document_ids: documentIds }) }),
  evaluation: () => request("/evaluation"),
};
