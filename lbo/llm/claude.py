"""Claude client with prompt caching.

Per the claude-api skill: apps should include prompt caching.
Caching is highest-value for the playbook (static system + RAG context),
so we mark playbook docs with cache_control.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Literal

from anthropic import Anthropic

from lbo.config import CLAUDE_MODELS, ClaudeRole, settings

ROLE_DEFAULTS: dict[ClaudeRole, dict[str, int | float]] = {
    "plan":    {"max_tokens": 8000,  "temperature": 0.2},
    "act":     {"max_tokens": 4000,  "temperature": 0.2},
    "extract": {"max_tokens": 2000,  "temperature": 0.0},
}


@dataclass
class CacheChunk:
    """A piece of context we want pinned in the prompt cache (>=1024 tokens)."""
    text: str
    label: str = ""

    def to_block(self) -> dict[str, Any]:
        return {
            "type": "text",
            "text": self.text,
            "cache_control": {"type": "ephemeral"},
        }


class ClaudeClient:
    def __init__(self, api_key: str | None = None) -> None:
        self._client = Anthropic(api_key=api_key or settings.anthropic_api_key)

    # ─── Core call ──────────────────────────────────────────────────────────

    def call(
        self,
        *,
        role: ClaudeRole = "act",
        system: str,
        user: str,
        cache_chunks: Iterable[CacheChunk] = (),
        tools: list[dict] | None = None,
        max_tokens: int | None = None,
        temperature: float | None = None,
        model: str | None = None,
    ) -> Any:
        """Single-shot call. Returns the raw Anthropic Message.

        cache_chunks are prepended to `system` as cached text blocks so they
        cost ~10% on cache hits across calls within the 5-min TTL.
        """
        defaults = ROLE_DEFAULTS[role]
        max_tokens = int(max_tokens or defaults["max_tokens"])
        temperature = float(temperature if temperature is not None else defaults["temperature"])
        model = model or CLAUDE_MODELS[role]

        system_blocks: list[dict[str, Any]] = [c.to_block() for c in cache_chunks]
        if system:
            # final system block is *not* cached (changes per call)
            system_blocks.append({"type": "text", "text": system})

        kwargs: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system_blocks or system,
            "messages": [{"role": "user", "content": user}],
        }
        if tools:
            kwargs["tools"] = tools

        return self._client.messages.create(**kwargs)

    # ─── Convenience helpers ────────────────────────────────────────────────

    def text(self, **kw: Any) -> str:
        msg = self.call(**kw)
        return "".join(b.text for b in msg.content if getattr(b, "type", None) == "text").strip()

    def json(self, **kw: Any) -> Any:
        import json
        return json.loads(self.text(**kw))

    # ─── Cache helpers ──────────────────────────────────────────────────────

    @staticmethod
    def load_playbook_cache(playbook_dir: Path) -> list[CacheChunk]:
        """Load all playbook *.md files into a single cached chunk per file.

        Used by every agent as ground-truth reference about the workshop.
        """
        chunks: list[CacheChunk] = []
        if not playbook_dir.exists():
            return chunks
        for f in sorted(playbook_dir.glob("*.md")):
            chunks.append(CacheChunk(text=f.read_text(), label=f.stem))
        return chunks


claude = ClaudeClient()
