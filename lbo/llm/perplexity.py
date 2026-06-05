"""Perplexity client — used for deep research (book lists, swipe files, niche stats).

Perplexity has an OpenAI-compatible API at https://api.perplexity.ai/chat/completions.
We use `sonar-pro` for fast w/ citations, `sonar-deep-research` for the heavy lifts.
"""

from __future__ import annotations

from typing import Any, Literal

import httpx

from lbo.config import settings

PerplexityModel = Literal["sonar", "sonar-pro", "sonar-reasoning", "sonar-deep-research"]


class PerplexityClient:
    BASE = "https://api.perplexity.ai"

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or settings.perplexity_api_key

    def search(
        self,
        query: str,
        *,
        model: PerplexityModel = "sonar-pro",
        system: str = "You are a research assistant. Cite every claim.",
        max_tokens: int = 4000,
    ) -> dict[str, Any]:
        with httpx.Client(timeout=120) as c:
            r = c.post(
                f"{self.BASE}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": query},
                    ],
                    "max_tokens": max_tokens,
                    "return_citations": True,
                },
            )
            r.raise_for_status()
            return r.json()

    def deep_research(self, query: str, **kw: Any) -> dict[str, Any]:
        """Long-running deep research call. Returns text + citation list."""
        return self.search(query, model="sonar-deep-research", **kw)


perplexity = PerplexityClient()
