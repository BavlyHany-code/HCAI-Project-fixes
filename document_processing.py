"""In-memory PDF validation and text extraction for leaflet uploads."""
from __future__ import annotations

from io import BytesIO

from pypdf import PdfReader

MAX_PDF_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 100
MAX_EXTRACTED_CHARS = 20_000


class DocumentError(ValueError):
    """A user-correctable PDF upload or extraction problem."""


def extract_pdf_text(data: bytes, filename: str, content_type: str | None) -> dict:
    """Validate and extract text in memory; never write the upload to disk."""
    if not filename or not filename.lower().endswith(".pdf"):
        raise DocumentError("Please choose a PDF file.")
    if content_type not in {"application/pdf", "application/octet-stream"}:
        raise DocumentError("The uploaded file must be a PDF.")
    if not data:
        raise DocumentError("The PDF is empty.")
    if len(data) > MAX_PDF_BYTES:
        raise DocumentError("The PDF is larger than the 10 MB limit.")
    if not data.lstrip().startswith(b"%PDF-"):
        raise DocumentError("This file does not appear to be a valid PDF.")

    try:
        reader = PdfReader(BytesIO(data), strict=True)
        if reader.is_encrypted:
            raise DocumentError("This PDF is password-protected. Please provide an unlocked PDF.")
        if not reader.pages:
            raise DocumentError("The PDF has no pages.")
        if len(reader.pages) > MAX_PDF_PAGES:
            raise DocumentError("The PDF has more than 100 pages. Please use a shorter leaflet.")

        extracted_pages = []
        for number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                extracted_pages.append((number, text))
    except DocumentError:
        raise
    except Exception as exc:
        raise DocumentError("I could not read this PDF. Please check that it is not damaged.") from exc

    if not extracted_pages:
        raise DocumentError(
            "No selectable text was found. This may be a scanned PDF; paste readable text instead."
        )

    parts = [f"[[PAGE:{number}]]\n{text}" for number, text in extracted_pages]
    full_text = "\n\n".join(parts)
    truncated = len(full_text) > MAX_EXTRACTED_CHARS
    leaflet_text = full_text[:MAX_EXTRACTED_CHARS]
    return {
        "filename": filename[:255],
        "pages": len(reader.pages),
        "pages_with_text": len(extracted_pages),
        "leaflet_text": leaflet_text,
        "truncated": truncated,
    }
