"""Sequential text extraction from PDF files, page by page."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterator

import fitz  # PyMuPDF

logger = logging.getLogger(__name__)


def iter_pages(pdf_path: Path) -> Iterator[tuple[int, str]]:
    """Yield (page_number, text) for every non-blank page of pdf_path, in order.

    page_number is 1-indexed. Pages whose extracted text is empty after
    whitespace normalization are skipped (and logged), not yielded.
    """
    doc = fitz.open(pdf_path)
    try:
        for index, page in enumerate(doc):
            page_number = index + 1
            text = page.get_text("text").strip()
            if not text:
                logger.info("Skipping blank page %d of %s", page_number, pdf_path.name)
                continue
            yield page_number, text
    finally:
        doc.close()
