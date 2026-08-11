def test_chat_returns_grounded_evidence_and_persists_conversation(client, research_pdf_bytes):
    uploaded = client.post("/api/documents/upload", files={"file": ("study.pdf", research_pdf_bytes, "application/pdf")})
    assert uploaded.status_code == 201, uploaded.text
    document_id = uploaded.json()["document"]["id"]

    first = client.post("/api/chat", json={"question": "What does the paper say about retrieval quality?", "document_ids": [document_id], "debug": True})
    assert first.status_code == 200, first.text
    first_body = first.json()
    assert first_body["evidence"]
    assert first_body["answer"].startswith("Based on the retrieved evidence:")
    assert first_body["model"] == "local-grounded-demo"
    assert first_body["citations"]
    assert first_body["citations"][0]["page_number"] == 1
    assert "[1]" in first_body["answer"]
    assert first_body["debug"]["query_type"] == "factual"

    follow_up = client.post("/api/chat", json={"question": "What methodology did they use?", "conversation_id": first_body["conversation_id"], "document_ids": [document_id], "debug": True})
    assert follow_up.status_code == 200, follow_up.text
    follow_body = follow_up.json()
    assert "Previous user topic for retrieval disambiguation" in follow_body["debug"]["rewritten_query"]
    assert follow_body["evidence"]


def test_chat_refuses_without_evidence(client):
    response = client.post("/api/chat", json={"question": "What dataset was used?"})
    assert response.status_code == 200
    assert response.json()["answer"] == "I couldn't find sufficient evidence in the uploaded papers to answer this."
    assert response.json()["evidence"] == []
    assert response.json()["citations"] == []
