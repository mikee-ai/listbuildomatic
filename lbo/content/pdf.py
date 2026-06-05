"""Markdown → branded PDF via WeasyPrint."""

from __future__ import annotations

from pathlib import Path

import markdown
from weasyprint import HTML

DEFAULT_CSS = """
@page { size: Letter; margin: 0.75in; }
body { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; line-height: 1.5; color: #111; }
h1 { font-size: 28pt; margin-bottom: 0.2em; }
h2 { font-size: 18pt; margin-top: 1.4em; border-bottom: 1px solid #ddd; padding-bottom: 0.1em; }
h3 { font-size: 13pt; margin-top: 1em; }
a { color: #c2410c; text-decoration: none; }
ol, ul { margin: 0.5em 0; padding-left: 1.2em; }
li { margin: 0.25em 0; }
blockquote { border-left: 3px solid #c2410c; margin: 1em 0; padding: 0.3em 1em; color: #555; }
hr { border: 0; border-top: 1px solid #ddd; margin: 2em 0; }
"""


def md_to_pdf(md_text: str, *, out_path: Path, css: str | None = None, title: str = "") -> Path:
    html = markdown.markdown(md_text, extensions=["extra", "sane_lists", "tables"])
    full = f"""<!doctype html><html><head><meta charset='utf-8'><title>{title}</title>
<style>{css or DEFAULT_CSS}</style></head><body>{html}</body></html>"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=full).write_pdf(str(out_path))
    return out_path
