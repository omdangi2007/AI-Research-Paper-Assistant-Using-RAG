"""Document upload and inspection routes."""

from hashlib import sha256
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session, selectinload

from app.core.config import Settings, get_settings
from app.core.security import PDF_CONTENT_TYPE, safe_pdf_filename, validate_pdf_signature
from app.db import crud
from app.db.database import get_db
from app.db.models import Document
from app.ingestion.chunker import SemanticChunker
from app.ingestion.pdf_processor import PyMuPDFProcessor
from app.models.schemas import ChunkResponse, DocumentDetailResponse, DocumentResponse, UploadResponse
from app.retrieval.factory import create_retriever

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


def serialize_document(document: Document) -> DocumentResponse:
    return DocumentResponse(id=document.id, filename=document.filename, title=document.title, authors=document.authors, abstract=document.abstract, page_count=document.page_count, status=document.status, created_at=document.created_at, chunk_count=len(document.chunks))


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> UploadResponse:
    filename = safe_pdf_filename(file.filename)
    if file.content_type and file.content_type != PDF_CONTENT_TYPE:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="The upload content type must be application/pdf.")
    payload = await file.read()
    max_size = settings.max_upload_size_mb * 1024 * 1024
    if not payload:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The uploaded PDF is empty.")
    if len(payload) > max_size:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=f"PDF exceeds the {settings.max_upload_size_mb} MB limit.")
    validate_pdf_signature(payload)
    digest = sha256(payload).hexdigest()
    duplicate = crud.get_document_by_hash(db, digest)
    if duplicate:
        logger.info("duplicate_document_detected hash=%s", digest)
        return UploadResponse(document=serialize_document(duplicate), duplicate=True)

    stored_filename = f"{uuid4()}-{filename}"
    destination = settings.upload_dir / stored_filename
    try:
        destination.write_bytes(payload)
        extracted = PyMuPDFProcessor().extract(destination)
        chunks = SemanticChunker(settings.chunk_size, settings.chunk_overlap).chunk(extracted)
        if not chunks:
            raise ValueError("No indexable text could be extracted from this PDF.")
        document = crud.create_document(db, filename=filename, stored_filename=stored_filename, sha256=digest, extracted=extracted, chunks=chunks)
        create_retriever(db, settings).sync()
        logger.info("document_processed document_id=%s pages=%s chunks=%s", document.id, document.page_count, len(chunks))
        return UploadResponse(document=serialize_document(document))
    except ValueError as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        destination.unlink(missing_ok=True)
        logger.exception("document_processing_failed filename=%s", filename)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to process the PDF.") from exc


@router.get("", response_model=list[DocumentResponse])
def list_uploaded_documents(db: Session = Depends(get_db)) -> list[DocumentResponse]:
    return [serialize_document(item) for item in crud.list_documents(db)]


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_uploaded_document(document_id: str, db: Session = Depends(get_db)) -> DocumentDetailResponse:
    document = db.query(Document).options(selectinload(Document.chunks)).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    summary = serialize_document(document)
    return DocumentDetailResponse(**summary.model_dump(), chunks=[ChunkResponse.model_validate(chunk) for chunk in document.chunks])
