"""OCR provider boundary; Mistral integration will be added once credentials are configured."""

from app.ingestion.pdf_processor import OCRProcessor


class MistralOCRProcessor(OCRProcessor):
    """Validates configuration and prevents accidental OCR API usage in Phase 2."""

    def __init__(self, api_key: str | None, model: str | None) -> None:
        self.api_key = api_key
        self.model = model

    def extract_page(self, pdf_path, page_number: int) -> str:  # type: ignore[no-untyped-def]
        raise RuntimeError("Mistral OCR is configured as an optional provider but is not enabled in Phase 2.")
