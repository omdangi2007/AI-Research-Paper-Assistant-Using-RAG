from app.ingestion.chunker import SemanticChunker
from app.ingestion.pdf_processor import ExtractedDocument, ExtractedPage


def test_chunker_preserves_page_and_section_metadata():
    document = ExtractedDocument(title="Test", authors=None, abstract=None, page_count=1, pages=[ExtractedPage(page_number=1, text="Introduction\n\nThis is a paragraph about the first experiment.\n\nMethodology\n\nThe second paragraph explains the method in detail.")])
    chunks = SemanticChunker(chunk_size=90, chunk_overlap=15).chunk(document)
    assert chunks
    assert all(chunk.page_number == 1 for chunk in chunks)
    assert any(chunk.section == "Introduction" for chunk in chunks)
    assert any(chunk.section == "Methodology" for chunk in chunks)
