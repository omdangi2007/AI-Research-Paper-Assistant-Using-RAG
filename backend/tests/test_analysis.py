def test_summary_and_extraction_return_structured_evidence_backed_information(client, research_pdf_bytes):
    uploaded = client.post("/api/documents/upload", files={"file": ("study.pdf", research_pdf_bytes, "application/pdf")})
    document_id = uploaded.json()["document"]["id"]

    summary = client.post(f"/api/papers/{document_id}/summarize")
    assert summary.status_code == 200, summary.text
    body = summary.json()
    assert body["document_id"] == document_id
    assert "BM25" in body["information"]["methodology"]
    assert body["citations"]
    assert body["citations"][0]["page_number"] == 1

    extracted = client.post(f"/api/papers/{document_id}/extract")
    assert extracted.status_code == 200
    assert set(extracted.json()["information"]) == {"problem", "motivation", "methodology", "datasets", "models", "metrics", "results", "limitations", "future_work"}


def test_analysis_returns_not_found_for_unknown_document(client):
    response = client.post("/api/papers/missing/summarize")
    assert response.status_code == 404
