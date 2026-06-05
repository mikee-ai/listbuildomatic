"""LeadMagnetAgent — runs Session 1's playbook end-to-end.

Steps:
  1) Generate book-list PDF via Perplexity + Claude
  2) Generate blog post around it
  3) Save BlogPost + LeadMagnet rows
  4) (Optional) publish to blog via CMS driver
  5) (Optional) post AutoDM tease on Twitter
  6) (Optional) launch $5/day Google Ads to the blog post
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlmodel import Session

from lbo.config import brand
from lbo.content.blog import BlogWriter
from lbo.content.lead_magnet import LeadMagnetFactory
from lbo.db import BlogPost, LeadMagnet


@dataclass
class LeadMagnetRun:
    magnet: LeadMagnet
    post: BlogPost


class LeadMagnetAgent:
    def __init__(self) -> None:
        self.factory = LeadMagnetFactory()
        self.blogger = BlogWriter()

    def run_book_list(self, session: Session, topic: str | None = None, *, count: int = 50) -> LeadMagnetRun:
        topic = topic or brand.book_list_topic
        gen = self.factory.book_list(topic=topic, count=count)
        magnet = self.factory.save(session, gen, kind="book-list")
        post = self.blogger.post_around_magnet(magnet)
        saved_post = self.blogger.save(session, post, magnet_id=magnet.id)
        return LeadMagnetRun(magnet=magnet, post=saved_post)
