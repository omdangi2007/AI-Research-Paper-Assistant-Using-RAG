"""Section-aware chunking that preserves page citations and meaningful paragraphs."""

from dataclasses import dataclass
import re

from app.ingestion.pdf_processor import ExtractedDocument
from app.ingestion.section_detector import detect_heading


@dataclass(frozen=True)
class ChunkRecord:
    chunk_index: int
    page_number: int
    section: str | None
    subsection: str | None
    text: str
    char_start: int
    char_end: int


class SemanticChunker:
    """Build paragraph-first chunks without crossing page boundaries."""

    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be less than chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, document: ExtractedDocument) -> list[ChunkRecord]:
        records: list[ChunkRecord] = []
        current_section: str | None = None
        for page in document.pages:
            paragraphs, current_section = self._paragraphs(page.text, current_section)
            position = 0
            page_chunks = self._pack(paragraphs)
            for text, section in page_chunks:
                start = page.text.find(text, position)
                if start < 0:
                    start = position
                end = start + len(text)
                records.append(ChunkRecord(chunk_index=len(records), page_number=page.page_number, section=section, subsection=None, text=text, char_start=start, char_end=end))
                position = end
        return records

    def _paragraphs(self, text: str, section: str | None) -> tuple[list[tuple[str, str | None]], str | None]:
        items: list[tuple[str, str | None]] = []
        active_section = section
        for block in re.split(r"\n\s*\n", text):
            block = block.strip()
            if not block:
                continue
            lines = block.splitlines()
            paragraph_lines: list[str] = []
            for line in lines:
                heading = detect_heading(line)
                if heading:
                    if paragraph_lines:
                        items.append((" ".join(paragraph_lines).strip(), active_section))
                        paragraph_lines = []
                    active_section = heading
                else:
                    paragraph_lines.append(line.strip())
            if paragraph_lines:
                items.append((" ".join(paragraph_lines).strip(), active_section))
        return items, active_section

    def _pack(self, paragraphs: list[tuple[str, str | None]]) -> list[tuple[str, str | None]]:
        packed: list[tuple[str, str | None]] = []
        buffer = ""
        buffer_section: str | None = None
        for paragraph, section in paragraphs:
            for piece in self._split_long_paragraph(paragraph):
                candidate = f"{buffer}\n\n{piece}" if buffer else piece
                if buffer and (len(candidate) > self.chunk_size or section != buffer_section):
                    packed.append((buffer, buffer_section))
                    overlap = buffer[-self.chunk_overlap :].strip() if self.chunk_overlap else ""
                    buffer = f"{overlap}\n\n{piece}" if overlap else piece
                    buffer_section = section
                else:
                    buffer = candidate
                    buffer_section = section
        if buffer:
            packed.append((buffer, buffer_section))
        return packed

    def _split_long_paragraph(self, paragraph: str) -> list[str]:
        if len(paragraph) <= self.chunk_size:
            return [paragraph]
        sentences = re.split(r"(?<=[.!?])\s+", paragraph)
        pieces: list[str] = []
        current = ""
        for sentence in sentences:
            if len(sentence) > self.chunk_size:
                if current:
                    pieces.append(current)
                    current = ""
                pieces.extend(sentence[offset : offset + self.chunk_size] for offset in range(0, len(sentence), self.chunk_size))
            elif current and len(current) + 1 + len(sentence) > self.chunk_size:
                pieces.append(current)
                current = sentence
            else:
                current = f"{current} {sentence}".strip()
        if current:
            pieces.append(current)
        return pieces
