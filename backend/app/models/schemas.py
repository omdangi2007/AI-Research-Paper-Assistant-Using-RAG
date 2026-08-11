"""Request and response schemas for currently implemented endpoints."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "ResearchRAG"
    version: str = "0.1.0"
    demo_mode: bool


class ChunkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    chunk_index: int
    page_number: int
    section: str | None
    subsection: str | None
    text: str


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    filename: str
    title: str
    authors: str | None
    abstract: str | None
    page_count: int
    status: str
    created_at: datetime
    chunk_count: int = Field(ge=0)


class DocumentDetailResponse(DocumentResponse):
    chunks: list[ChunkResponse]


class UploadResponse(BaseModel):
    document: DocumentResponse
    duplicate: bool = False
