"""Phase 1 orchestrator: single PDF, single prompt, no retry, no config file."""

from __future__ import annotations

import logging
from pathlib import Path

from playwright.sync_api import sync_playwright

from src.notebooklm import NotebookLM
from src.pdf_reader import iter_pages
from src.word_writer import WordWriter

logger = logging.getLogger(__name__)


def run_single_pdf(
    pdf_path: Path,
    prompt_path: Path,
    notebook_url: str,
    profile_dir: Path,
    output_dir: Path,
    timeout_ms: int = 120_000,
    headless: bool = False,
) -> Path:
    """Processes one PDF end-to-end and returns the path to the saved .docx."""
    prompt_text = prompt_path.read_text(encoding="utf-8").strip()
    output_path = output_dir / f"{pdf_path.stem}.docx"

    writer = WordWriter(output_path)
    writer.start_document()

    with sync_playwright() as playwright:
        nb = NotebookLM(playwright, profile_dir=profile_dir, headless=headless, default_timeout_ms=timeout_ms)
        nb.launch()
        try:
            nb.goto_notebook(notebook_url)

            for page_number, page_text in iter_pages(pdf_path):
                combined = f"{prompt_text}\n\n{page_text}"
                logger.info("Processing %s page %d", pdf_path.name, page_number)
                try:
                    nb.send_message(combined)
                    nb.wait_for_response_complete(timeout_ms=timeout_ms)
                    response = nb.copy_last_response()
                except Exception:
                    failure_path = output_dir / "screenshots" / f"{pdf_path.stem}_page{page_number}_failure.png"
                    nb.screenshot(failure_path)
                    logger.exception(
                        "Failed processing %s page %d; screenshot saved to %s",
                        pdf_path.name, page_number, failure_path,
                    )
                    raise

                writer.add_page_section(page_number, [(combined, response)])

            writer.save()
            logger.info("Saved %s", output_path)
        finally:
            nb.close()

    return output_path
