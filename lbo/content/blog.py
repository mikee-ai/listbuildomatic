"""Blog writer — produces SEO blog posts wrapped around a lead magnet.

Each post:
  - Hooks (the threat-based hook pattern: "the 10 threats that happen if you don't…")
  - Top-X list teaser (10 of 50)
  - Mid-post and 80%-down content-upgrade modal triggers
  - "Want all 50? Drop your email" CTA
"""

from __future__ import annotations

from dataclasses import dataclass
from textwrap import dedent

from sqlmodel import Session

from lbo.config import brand
from lbo.db import BlogPost, LeadMagnet
from lbo.llm import claude


CONTENT_UPGRADE_MODAL_HTML = """\
<!-- ListBuildOMatic content-upgrade modal trigger -->
<div class="lbo-content-upgrade" data-magnet-slug="{magnet_slug}">
  <a href="#" data-lbo-modal="{magnet_slug}" class="lbo-cta-link">
    {cta_text}
  </a>
</div>
"""


@dataclass
class GeneratedBlogPost:
    title: str
    slug: str
    body_md: str
    cta_anchor_pct: int


class BlogWriter:
    def post_around_magnet(self, magnet: LeadMagnet, *, top_n_to_tease: int = 10) -> GeneratedBlogPost:
        sys = dedent(f"""\
            You are a copywriter writing in this brand voice:
            {brand.voice}

            Write a blog post that teases a free PDF lead magnet titled
            "{magnet.title}". Use the content-upgrade pattern:

              1. Threat-based hook in the first paragraph (what painful thing
                 happens to the reader if they don't know this).
              2. List the first {top_n_to_tease} items from the magnet with a
                 1-2 sentence description each.
              3. After item #{top_n_to_tease}, insert exactly this token on its
                 own line: <<CONTENT_UPGRADE_MIDPAGE>>
              4. Continue with 2 short sections of value (so they get reciprocal
                 value before the opt-in: why this list matters, how to use it).
              5. Near the end, insert exactly this token on its own line:
                 <<CONTENT_UPGRADE_80PCT>>
              6. Final paragraph: emotional appeal + soft CTA.

            Length: 1200-1800 words. US English. Punchy. No fluff. Use H2 for
            section titles, H3 for sub-sections. Don't number the list items
            beyond {top_n_to_tease} (we'll reveal the rest behind the opt-in).
        """).strip()
        user = (
            f"Brand: {brand.name}\n"
            f"Magnet kind: {magnet.kind}\n"
            f"Magnet title: {magnet.title}\n"
            f"Magnet file: {magnet.file_path}\n"
            f"\nWrite the post."
        )
        md = claude.text(role="act", system=sys, user=user, max_tokens=8000)

        # Replace tokens with content-upgrade triggers
        modal_mid = CONTENT_UPGRADE_MODAL_HTML.format(
            magnet_slug=magnet.slug, cta_text=f"👉 Want the full {magnet.kind.replace('-', ' ')}? Click here."
        )
        modal_end = CONTENT_UPGRADE_MODAL_HTML.format(
            magnet_slug=magnet.slug, cta_text=f"Get all of it — drop your email and I'll send the PDF."
        )
        md = md.replace("<<CONTENT_UPGRADE_MIDPAGE>>", modal_mid)
        md = md.replace("<<CONTENT_UPGRADE_80PCT>>", modal_end)

        # Derive title + slug from the first H1 or H2
        title = magnet.title
        for line in md.splitlines():
            if line.strip().startswith("# "):
                title = line.lstrip("# ").strip()
                break
        slug = title.lower().replace(" ", "-").replace(",", "")[:80]

        return GeneratedBlogPost(title=title, slug=slug, body_md=md, cta_anchor_pct=80)

    def save(self, session: Session, post: GeneratedBlogPost, *, magnet_id: int | None = None) -> BlogPost:
        bp = BlogPost(
            slug=post.slug,
            title=post.title,
            body_md=post.body_md,
            lead_magnet_id=magnet_id,
            cta_anchor_pct=post.cta_anchor_pct,
        )
        session.add(bp)
        session.commit()
        session.refresh(bp)
        return bp
