"""Playwright wrapper around the NotebookLM web UI.

This module is expected to need live calibration: NotebookLM is a dynamic
Angular/Material single-page app whose DOM can change at any time, and there
is no way to verify exact selectors without a live session. Every locator is
isolated in its own `_..._locator()` method below so a broken selector can be
patched in one place without touching the calling code in `automation.py`.

If a locator turns out to be wrong, run with a visible (non-headless)
browser, reproduce the failure, and inspect the screenshot written by
`screenshot()` (or the live page via Playwright Inspector) to find the
correct role/label/text to target.
"""

from __future__ import annotations

import logging
import re
import time
from pathlib import Path

from playwright.sync_api import BrowserContext, Page, Playwright

logger = logging.getLogger(__name__)

POLL_INTERVAL_S = 0.25
STABILITY_WINDOW_S = 0.6


class NotebookLMError(Exception):
    """Base class for errors raised by this module."""


class GenerationTimeoutError(NotebookLMError):
    """Raised when a response does not finish generating within the timeout."""


class GoogleAuthRequiredError(NotebookLMError):
    """Raised when navigation lands on a Google login/challenge page instead
    of NotebookLM, meaning the persisted session is missing or expired."""


class NotebookLM:
    """Drives one NotebookLM notebook via a persistent browser profile."""

    def __init__(
        self,
        playwright: Playwright,
        profile_dir: Path,
        browser_channel: str = "chrome",
        headless: bool = False,
        default_timeout_ms: int = 120_000,
    ):
        self._playwright = playwright
        self._profile_dir = profile_dir
        self._browser_channel = browser_channel
        self._headless = headless
        self._default_timeout_ms = default_timeout_ms
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    # -- lifecycle ---------------------------------------------------------

    def launch(self) -> None:
        self._profile_dir.mkdir(parents=True, exist_ok=True)
        self._context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=str(self._profile_dir),
            channel=self._browser_channel,
            headless=self._headless,
        )
        self._context.set_default_timeout(self._default_timeout_ms)
        self._page = self._context.pages[0] if self._context.pages else self._context.new_page()

    def close(self) -> None:
        if self._context is not None:
            self._context.close()
            self._context = None
            self._page = None

    @property
    def page(self) -> Page:
        if self._page is None:
            raise NotebookLMError("launch() must be called before using the page")
        return self._page

    def goto_notebook(self, notebook_url: str) -> None:
        self.page.goto(notebook_url, wait_until="domcontentloaded")
        if "accounts.google.com" in self.page.url:
            raise GoogleAuthRequiredError(
                "Landed on a Google login/verification page instead of NotebookLM. "
                "The persisted session in the browser profile is missing or expired — "
                "log in manually in the open browser window, then re-run."
            )

    # -- locators (isolated for live calibration) ---------------------------

    def _chat_box_locator(self):
        # Placeholder guess: NotebookLM's chat input is a contenteditable/
        # textbox at the bottom of the notebook view. Needs calibration.
        return self.page.get_by_role("textbox").last

    def _send_button_locator(self):
        return self.page.get_by_role("button", name=re.compile("send", re.I))

    def _stop_button_locator(self):
        return self.page.get_by_role("button", name=re.compile("stop", re.I))

    def _generating_indicator_locator(self):
        return self.page.locator("[class*='generating'], [class*='loading'], [class*='spinner']")

    def _copy_button_locator(self):
        return self.page.get_by_role("button", name=re.compile("copy", re.I)).last

    def _response_text_locator(self):
        # Placeholder guess: the last chat-message/response container.
        return self.page.locator("[class*='message'], [class*='response']").last

    # -- actions -------------------------------------------------------------

    def send_message(self, text: str) -> None:
        chat_box = self._chat_box_locator()
        chat_box.click()
        chat_box.fill(text)
        self._send_button_locator().click()

    def wait_for_response_complete(self, timeout_ms: int | None = None) -> None:
        timeout_s = (timeout_ms if timeout_ms is not None else self._default_timeout_ms) / 1000
        deadline = time.monotonic() + timeout_s

        stable_since: float | None = None
        last_text: str | None = None
        signal_seen = {"stop": False, "generating": False, "copy": False}

        while time.monotonic() < deadline:
            stop_visible = self._is_visible(self._stop_button_locator())
            generating_visible = self._is_visible(self._generating_indicator_locator())
            copy_visible = self._is_visible(self._copy_button_locator())
            text = self._safe_inner_text(self._response_text_locator())

            signal_seen["stop"] |= stop_visible
            signal_seen["generating"] |= generating_visible
            signal_seen["copy"] |= copy_visible

            stop_gone = not stop_visible
            animation_stopped = not generating_visible
            text_stable = text is not None and text == last_text
            last_text = text

            if stop_gone and animation_stopped and copy_visible and text_stable:
                if stable_since is None:
                    stable_since = time.monotonic()
                elif time.monotonic() - stable_since >= STABILITY_WINDOW_S:
                    return
            else:
                stable_since = None

            time.sleep(POLL_INTERVAL_S)

        for name, seen in signal_seen.items():
            if not seen:
                logger.warning(
                    "Completion signal '%s' was never observed during this wait — "
                    "its locator in notebooklm.py likely needs calibration.",
                    name,
                )
        raise GenerationTimeoutError(
            f"NotebookLM response did not stabilize within {timeout_s:.0f}s"
        )

    def copy_last_response(self) -> str:
        text = self._safe_inner_text(self._response_text_locator())
        if text:
            return text
        raise NotebookLMError(
            "Could not read response text from the DOM; clipboard fallback not yet implemented"
        )

    def screenshot(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.page.screenshot(path=str(path), full_page=True)
        except Exception:
            logger.exception("Failed to capture failure screenshot at %s", path)

    # -- helpers ---------------------------------------------------------

    @staticmethod
    def _is_visible(locator) -> bool:
        try:
            return locator.is_visible()
        except Exception:
            return False

    @staticmethod
    def _safe_inner_text(locator) -> str | None:
        try:
            if locator.count() == 0:
                return None
            return locator.inner_text()
        except Exception:
            return None
