"""Isolated filesystem and database fixtures for backend tests."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("PROCESSED_DIR", str(tmp_path / "processed"))
    monkeypatch.setenv("VECTOR_DB_PATH", str(tmp_path / "vectors"))
    monkeypatch.setenv("DEMO_MODE", "true")
    from app.core.config import get_settings
    get_settings.cache_clear()
    from app.db.database import Base, engine
    engine.dispose()
    from app.main import create_app
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(create_app()) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)
    get_settings.cache_clear()


@pytest.fixture()
def research_pdf_bytes() -> bytes:
    import pymupdf
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Synthetic Retrieval Study\nAda Lovelace, Grace Hopper\n\nAbstract\nThis paper studies hybrid retrieval for scientific question answering.\n\n1 Introduction\nRetrieval quality improves when semantic and lexical signals are combined.\n\n2 Methodology\nWe evaluate a BM25 and embedding-based pipeline on a synthetic benchmark.")
    payload = pdf.tobytes()
    pdf.close()
    return payload
