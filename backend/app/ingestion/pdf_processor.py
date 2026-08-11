"""PDF extraction with a pluggable OCR fallback boundary."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import re

import pymupdf

from app.ingestion.document_cleaner import clean_text


@dataclass(frozen=True)
class ExtractedPage:
    page_number: int
    text: str
    used_ocr: bool = False


@dataclass(frozen=True)
class ExtractedDocument:
    title: str
    authors: str | None
    abstract: str | None
    page_count: int
    pages: list[ExtractedPage]


class DocumentProcessor(ABC):
    """Abstraction for page-aware document extraction."""

    @abstractmethod
    def extract(self, path: Path) -> ExtractedDocument:
        """Extract clean text and document metadata from a PDF."""


class OCRProcessor(ABC):
    """Optional provider invoked only for text-poor pages."""

    @abstractmethod
    def extract_page(self, pdf_path: Path, page_number: int) -> str:
        """Return OCR text for a one-based page number."""


class PyMuPDFProcessor(DocumentProcessor):
    """Local PDF processor using PyMuPDF; OCR is opt-in and page selective."""

    def __init__(self, ocr_processor: OCRProcessor | None = None, min_text_characters: int = 40) -> None:
        self.ocr_processor = ocr_processor
        self.min_text_characters = min_text_characters

    def extract(self, path: Path) -> ExtractedDocument:
        try:
            pdf = pymupdf.open(path)
        except (pymupdf.FileDataError, RuntimeError) as exc:
            raise ValueError("The PDF is corrupted or cannot be opened.") from exc
        try:
            if pdf.page_count == 0:
                raise ValueError("The PDF contains no pages.")
            pages: list[ExtractedPage] = []
            for index, page in enumerate(pdf):
                text = clean_text(page.get_text("text"))
                used_ocr = False
                if len(text) < self.min_text_characters and self.ocr_processor is not None:
                    text = clean_text(self.ocr_processor.extract_page(path, index + 1))
                    used_ocr = True
                pages.append(ExtractedPage(page_number=index + 1, text=text, used_ocr=used_ocr))
            if not any(page.text for page in pages):
                raise ValueError("No readable text was found in this PDF. Configure OCR for scanned documents.")
            first_text = "\n".join(page.text for page in pages[:2])
            metadata = pdf.metadata or {}
            title = clean_text(metadata.get("title") or "") or _infer_title(first_text, path.stem)
            authors = clean_text(metadata.get("author") or "") or _infer_authors(first_text, title)
            abstract = _extract_abstract("\n".join(page.text for page in pages))
            return ExtractedDocument(title=title, authors=authors or None, abstract=abstract, page_count=pdf.page_count, pages=pages)
        finally:
            pdf.close()


def _infer_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        candidate = line.strip()
        if 8 <= len(candidate) <= 250 and not candidate.lower().startswith("abstract") and len(candidate.split()) >= 3:
            return candidate
    return fallback.replace("_", " ").replace("-", " ").title()


def _infer_authors(text: str, title: str) -> str | None:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    try:
        start = lines.index(title)
    except ValueError:
        start = 0
    for line in lines[start + 1 : start + 5]:
        if "@" in line or re.search(r"\b(university|institute|department)\b", line, re.I):
            continue
        if 3 <= len(line) <= 180 and re.search(r"[A-Za-z]", line):
            return line
    return None


def _extract_abstract(text: str) -> str | None:
    match = re.search(r"(?:^|\n)\s*abstract\s*[:.\-]?\s*(.+?)(?=\n\s*(?:\d+\.?\s+)?introduction\b|\n\s*keywords?\b|\Z)", text, re.I | re.S)
    return clean_text(match.group(1)) if match else None
