"""Lead-magnet factory — Session 1: the World's Easiest Lead Magnet.

Pipeline:
  1) Perplexity deep research → top-N book list (or checklist / template / etc)
  2) Claude rewrites in brand voice + adds Amazon affiliate placeholders
  3) WeasyPrint → branded PDF
  4) Saves a LeadMagnet row pointing at the file

Why book lists: they work in every market, take ~30 minutes to set up with
deep research, have universal appeal, provide utility (the reader saves the
research time), and instantly position you as an expert on the topic.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from textwrap import dedent

from sqlmodel import Session

from lbo.config import ROOT, brand
from lbo.content.pdf import md_to_pdf
from lbo.db import LeadMagnet
from lbo.llm import claude, perplexity

ASSETS = ROOT / "data" / "assets"


@dataclass
class GeneratedMagnet:
    title: str
    md: str
    pdf_path: Path
    sources: list[str]


class LeadMagnetFactory:
    def book_list(self, *, topic: str, count: int = 50, brand_voice: str | None = None) -> GeneratedMagnet:
        """Generate the classic book-list lead magnet for a niche."""
        # 1) Research
        query = (
            f"Compile the top {count} most-recommended books about {topic}. "
            "For each: title, author, 2-sentence description, one key takeaway. "
            "Group by sub-topic. Cite sources. Format as a numbered list."
        )
        research = perplexity.deep_research(query)
        research_text = research["choices"][0]["message"]["content"]
        sources = []
        if "citations" in research:
            sources = research["citations"]
        elif "search_results" in research:
            sources = [r.get("url", "") for r in research["search_results"]]

        # 2) Voice rewrite
        voice = brand_voice or brand.voice
        sys = dedent(f"""\
            You are a copywriter writing in this brand voice:
            {voice}

            Take the research below and turn it into a polished lead-magnet PDF
            in Markdown. Requirements:
              - Cover page (H1 title + tagline)
              - Brief intro: who this list is for, why these books, how to use it
              - Numbered entries with TITLE in bold, author italic, then the
                description in a normal paragraph
              - Add an Amazon affiliate placeholder under each book:
                  [Buy on Amazon →](AMAZON_AFFILIATE_URL_FOR_<asin or slug>)
              - End with a CTA inviting them to the brand's primary URL.
            Use US English. Keep it punchy. No fluff.
        """).strip()
        user = f"Topic: {topic}\nResearch (cite via footnotes if helpful):\n\n{research_text}"
        md = claude.text(role="act", system=sys, user=user, max_tokens=8000)

        # 3) PDF
        title = f"Top {count} Books on {topic.title()}"
        slug = topic.lower().replace(" ", "-")
        out = ASSETS / "lead-magnets" / f"{slug}-books-top{count}.pdf"
        md_to_pdf(md, out_path=out, title=title)

        return GeneratedMagnet(title=title, md=md, pdf_path=out, sources=sources)

    def save(self, session: Session, gen: GeneratedMagnet, *, kind: str = "book-list") -> LeadMagnet:
        slug = gen.title.lower().replace(" ", "-").replace(",", "")[:80]
        lm = LeadMagnet(
            slug=slug,
            title=gen.title,
            kind=kind,
            file_path=str(gen.pdf_path),
            sources=gen.sources,
        )
        session.add(lm)
        session.commit()
        session.refresh(lm)
        return lm
