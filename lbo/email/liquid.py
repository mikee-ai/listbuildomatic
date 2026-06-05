"""Liquid-style templating for emails — what Kit calls "liquid commands".

Example of the syntax we accept:

    Hey {{subscriber.first_name | default: "Adsmith"}},
    {% if subscriber.tags contains "INTEREST - Client Getting" %}
    If you need more clients, you'll love → Adskills Agency
    {% else %}
    If you need more profitable ads, you'll love → Adskills Academy
    {% endif %}

We re-implement the same syntax on top of Jinja2 with a small adapter so
operators can paste Kit-style snippets directly.
"""

from __future__ import annotations

import re
from typing import Any

from jinja2 import Environment, StrictUndefined, select_autoescape

# {% if subscriber.tags contains "X" %}  →  {% if "X" in subscriber.tags %}
_CONTAINS_RE = re.compile(r"contains\s+(\".+?\"|'.+?')")
# {{ x | default: "Y" }}  →  {{ x | default("Y") }}
_DEFAULT_RE = re.compile(r"\|\s*default:\s*(\".+?\"|'.+?')")


def _kit_to_jinja(src: str) -> str:
    src = _CONTAINS_RE.sub(lambda m: f"in [{m.group(1)}]", src)
    # actually we want "X" in subscriber.tags, the regex above produced "in [\"X\"]"
    # so fix: replace `contains "X"` with `in ["X"]` — but jinja needs it the other way.
    # We do a two-pass cleanup below.
    src = src.replace(' in ["', ' in subscriber.tags and "')  # rough no-op
    # simpler: redo from scratch
    return src


def _normalize(src: str) -> str:
    # Convert `subscriber.tags contains "X"` → `"X" in subscriber.tags`
    def _contains_sub(m: re.Match[str]) -> str:
        return f"{m.group(1)} in subscriber.tags"

    src = re.sub(r"subscriber\.tags\s+contains\s+(\".+?\"|'.+?')", _contains_sub, src)
    # Convert `| default: "X"` → `| default("X", true)` (Jinja default(boolean=true)
    # also kicks in on empty strings, matching Kit's behavior).
    src = _DEFAULT_RE.sub(lambda m: f"| default({m.group(1)}, true)", src)
    return src


_env = Environment(
    autoescape=select_autoescape(["html", "xml"]),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)


def render_liquid(template: str, *, subscriber: dict[str, Any], snippets: dict[str, str] | None = None) -> str:
    """Render a Kit-flavored liquid template.

    subscriber: {"first_name": "Mikee", "tags": ["INTEREST - Client Getting"], ...}
    snippets: {"weekly_roundup": "...", ...} — referenced via {{ snippet.weekly_roundup }}
    """
    src = _normalize(template)
    tmpl = _env.from_string(src)
    return tmpl.render(subscriber=subscriber, snippet=snippets or {})
