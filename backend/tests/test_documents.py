def test_upload_list_detail_and_duplicate_detection(client, research_pdf_bytes):
    files = {"file": ("study.pdf", research_pdf_bytes, "application/pdf")}
    created = client.post("/api/documents/upload", files=files)
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["duplicate"] is False
    assert body["document"]["page_count"] == 1
    assert body["document"]["chunk_count"] >= 1
    document_id = body["document"]["id"]

    listed = client.get("/api/documents")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    detail = client.get(f"/api/documents/{document_id}")
    assert detail.status_code == 200
    assert detail.json()["chunks"][0]["page_number"] == 1

    duplicate = client.post("/api/documents/upload", files=files)
    assert duplicate.status_code == 201
    assert duplicate.json()["duplicate"] is True


def test_rejects_non_pdf_upload(client):
    response = client.post("/api/documents/upload", files={"file": ("notes.txt", b"not a pdf", "text/plain")})
    assert response.status_code == 415
