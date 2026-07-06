"""Phase 1 entry point: process a single PDF against NotebookLM.

Example:
    python app.py --pdf pdf/CivilCode.pdf --prompt prompts/CivilCode.txt \
        --notebook-url https://notebooklm.google.com/notebook/<id>

On first run, a visible Chrome window opens using the profile in browser/ -
log into Google manually in that window. The session persists in browser/
for subsequent runs.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from src.automation import run_single_pdf

PROJECT_ROOT = Path(__file__).resolve().parent


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", required=True, type=Path, help="Path to the PDF to process")
    parser.add_argument("--prompt", required=True, type=Path, help="Path to the prompt text file")
    parser.add_argument("--notebook-url", required=True, help="URL of the target NotebookLM notebook")
    parser.add_argument(
        "--profile-dir", type=Path, default=PROJECT_ROOT / "browser",
        help="Persistent browser profile directory (default: browser/)",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=PROJECT_ROOT / "output",
        help="Directory to write the resulting .docx into (default: output/)",
    )
    parser.add_argument("--timeout-ms", type=int, default=120_000, help="Per-response timeout in milliseconds")
    parser.add_argument(
        "--headless", action="store_true",
        help="Run the browser headless (not recommended until login/selectors are verified)",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)

    output_path = run_single_pdf(
        pdf_path=args.pdf,
        prompt_path=args.prompt,
        notebook_url=args.notebook_url,
        profile_dir=args.profile_dir,
        output_dir=args.output_dir,
        timeout_ms=args.timeout_ms,
        headless=args.headless,
    )
    print(f"Done: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
