"""Validation helpers for untrusted uploaded files."""

from pathlib import Path

from fastapi import HTTPException, status


PDF_CONTENT_TYPE = "application/pdf"


def safe_pdf_filename(filename: str | None) -> str:
    """Return a safe basename for a PDF upload or raise a client-facing error."""
    candidate = Path(filename or "upload.pdf").name
    if not candidate.lower().endswith(".pdf"):
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Only PDF files are supported.")
    if candidate in {"", ".", ".."}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid filename.")
    return candidate


def validate_pdf_signature(payload: bytes) -> None:
    """Reject uploads that do not have the PDF file signature."""
    if not payload.startswith(b"%PDF-"):
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Uploaded file is not a valid PDF.")
