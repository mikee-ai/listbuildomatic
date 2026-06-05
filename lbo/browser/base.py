"""Base Browser-Use driver.

Browser-Use is the open-source agent that drives a real browser with an LLM
brain. It "clicks like a human" — random small delays, scroll-then-click,
etc. Repo: https://github.com/browser-use/browser-use

Every platform-specific driver (twitter, sparkloop, google_ads, …) subclasses
BrowserDriver and provides task methods that wrap `self.run(task)` with a
domain-specific natural-language task description.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from browser_use.agent.service import Agent
from browser_use.browser.profile import BrowserProfile
from browser_use.browser.session import BrowserSession
from browser_use.llm import ChatAnthropic

from lbo.config import settings

log = logging.getLogger(__name__)


@dataclass
class RunResult:
    success: bool
    final_text: str
    artifacts: dict[str, Any]


class BrowserDriver:
    """Base wrapper around browser-use Agent."""

    name: str = "base"

    def __init__(self, *, headless: bool = False, profile_dir: Path | None = None) -> None:
        # Persistent profile keeps cookies/logins between runs
        self.profile_dir = profile_dir or (Path.home() / ".cache" / "lbo" / self.name)
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.headless = headless

    def _llm(self):
        return ChatAnthropic(
            model="claude-sonnet-4-6",
            api_key=settings.anthropic_api_key,
            temperature=0.0,
        )

    def _browser_session(self) -> BrowserSession:
        profile = BrowserProfile(
            user_data_dir=str(self.profile_dir),
            headless=self.headless,
            keep_alive=False,
        )
        return BrowserSession(browser_profile=profile)

    async def _run_async(self, task: str, *, max_steps: int = 30) -> RunResult:
        session = self._browser_session()
        agent = Agent(
            task=task,
            llm=self._llm(),
            browser_session=session,
        )
        history = await agent.run(max_steps=max_steps)
        final = history.final_result() if history else ""
        ok = bool(history.is_successful()) if history else False
        return RunResult(success=ok, final_text=final or "", artifacts={})

    def run(self, task: str, *, max_steps: int = 30) -> RunResult:
        """Sync entry point."""
        return asyncio.run(self._run_async(task, max_steps=max_steps))
