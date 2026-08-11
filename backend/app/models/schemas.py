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


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=4000)
    top_k: int | None = Field(default=None, ge=1, le=50)
    document_ids: list[str] | None = Field(default=None, max_length=20)
    section: str | None = Field(default=None, max_length=255)


class SearchResult(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    title: str
    page_number: int
    section: str | None
    text: str
    semantic_score: float
    bm25_score: float
    hybrid_score: float


class SearchResponse(BaseModel):
    results: list[SearchResult]


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=4000)
    conversation_id: str | None = None
    document_ids: list[str] | None = Field(default=None, max_length=20)
    debug: bool = False


class EvidenceResponse(SearchResult):
    """Retrieved evidence returned alongside a grounded answer."""


class ChatDebugResponse(BaseModel):
    query_type: str
    rewritten_query: str
    context: str


class CitationResponse(BaseModel):
    marker: int
    chunk_id: str
    document_id: str
    paper_title: str
    page_number: int
    excerpt: str


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    model: str | None
    evidence: list[EvidenceResponse]
    citations: list[CitationResponse]
    latency_ms: float
    debug: ChatDebugResponse | None = None


class ResearchInformationResponse(BaseModel):
    problem: str
    motivation: str
    methodology: str
    datasets: list[str]
    models: list[str]
    metrics: list[str]
    results: str
    limitations: str
    future_work: str


class AnalysisResponse(BaseModel):
    document_id: str
    information: ResearchInformationResponse
    citations: list[CitationResponse]


class ComparisonRequest(BaseModel):
    document_ids: list[str] = Field(min_length=2, max_length=5)


class ComparisonPaperResponse(BaseModel):
    document_id: str
    title: str


class ComparisonCellResponse(BaseModel):
    text: str
    citation_markers: list[int]


class ComparisonRowResponse(BaseModel):
    aspect: str
    cells: list[ComparisonCellResponse]


class ComparisonResponse(BaseModel):
    papers: list[ComparisonPaperResponse]
    rows: list[ComparisonRowResponse]
    citations: list[CitationResponse]


class EvaluationResponse(BaseModel):
    id: str
    dataset_name: str
    question_count: int
    retrieval_precision: float
    retrieval_recall: float
    faithfulness: float
    citation_accuracy: float
    average_latency_ms: float
    details: list[dict[str, object]]
    created_at: datetime
