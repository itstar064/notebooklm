"""Builds one Word document per PDF, with a section per page."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK


class WordWriter:
    """Accumulates per-page Question/Response sections into a single .docx."""

    def __init__(self, output_path: Path):
        self.output_path = output_path
        self._document: Document | None = None

    def start_document(self) -> None:
        self._document = Document()

    def add_page_section(self, page_number: int, qa_pairs: list[tuple[str, str]]) -> None:
        """qa_pairs is a list of (question_text, response_text).

        One pair for single-prompt mode; multiple pairs (merged under the
        same page heading) for multiple-prompts-per-page mode.
        """
        if self._document is None:
            raise RuntimeError("start_document() must be called before add_page_section()")

        doc = self._document
        doc.add_heading(f"Page {page_number}", level=1)

        for question, response in qa_pairs:
            doc.add_heading("Question", level=2)
            self._add_multiline_paragraph(question)

            doc.add_heading("NotebookLM Response", level=2)
            self._add_multiline_paragraph(response)

        # Visual separator before the next page's section.
        separator = doc.add_paragraph()
        separator.paragraph_format.space_after = None
        run = separator.add_run()
        run.add_break(WD_BREAK.LINE)

    def _add_multiline_paragraph(self, text: str) -> None:
        paragraph = self._document.add_paragraph()
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if i > 0:
                paragraph.add_run().add_break(WD_BREAK.LINE)
            paragraph.add_run(line)

    def save(self) -> None:
        if self._document is None:
            raise RuntimeError("start_document() must be called before save()")
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self._document.save(self.output_path)
