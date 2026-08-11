import pymupdf


def _pdf_bytes(title: str, text: str) -> bytes:
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 72), f"{title}\n\nAbstract\n{text}\n\n1 Methodology\n{text}\n\n2 Results\n{text}")
    payload = pdf.tobytes()
    pdf.close()
    return payload


def test_compare_two_papers_returns_cited_table(client):
    first = client.post("/api/documents/upload", files={"file": ("paper-a.pdf", _pdf_bytes("Paper A", "Paper A uses BM25 retrieval on Dataset Alpha and reports improved accuracy."), "application/pdf")})
    second = client.post("/api/documents/upload", files={"file": ("paper-b.pdf", _pdf_bytes("Paper B", "Paper B uses embedding retrieval on Dataset Beta and reports improved recall."), "application/pdf")})
    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text

    response = client.post("/api/papers/compare", json={"document_ids": [first.json()["document"]["id"], second.json()["document"]["id"]]})
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body["papers"]) == 2
    assert len(body["rows"]) == 8
    assert all(len(row["cells"]) == 2 for row in body["rows"])
    assert body["citations"]
    methodology = next(row for row in body["rows"] if row["aspect"] == "Methodology")
    assert methodology["cells"][0]["citation_markers"]
    assert methodology["cells"][1]["citation_markers"]


def test_compare_rejects_invalid_number_or_duplicates(client):
    one = client.post("/api/papers/compare", json={"document_ids": ["only-one"]})
    assert one.status_code == 422

    duplicate = client.post("/api/papers/compare", json={"document_ids": ["same", "same"]})
    assert duplicate.status_code == 422
