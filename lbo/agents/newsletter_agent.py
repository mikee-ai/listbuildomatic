"""NewsletterAgent — runs Session 2's playbook.

Responsibilities:
  - Maintain the 7-day welcome sequence (seeds defaults if missing)
  - Maintain an ongoing weekly content-cycle sequence (is_cycle=True)
  - Subscribe new emails (from forms, giveaways, co-reg)
  - Apply interest / purchase / flag tags based on link clicks
  - Generate fresh weekly broadcasts using Claude in brand voice
"""

from __future__ import annotations

from datetime import datetime

from sqlmodel import Session

from lbo.db import Sequence, Subscriber
from lbo.email.welcome import seed_default_welcome, WELCOME_SLUG
from lbo.email.automation import automation
from lbo.email.tags import apply_tag
from lbo.db.models import TagKind


class NewsletterAgent:
    def ensure_welcome_seed(self, session: Session) -> Sequence:
        return seed_default_welcome(session)

    def subscribe(
        self,
        session: Session,
        email: str,
        *,
        first_name: str = "",
        source: str = "manual",
        attrs: dict | None = None,
    ) -> Subscriber:
        existing = session.query(Subscriber).filter_by(email=email).first()
        if existing:
            return existing
        sub = Subscriber(
            email=email,
            first_name=first_name,
            source=source,
            attrs=attrs or {},
            confirmed_at=datetime.utcnow(),
        )
        session.add(sub)
        session.commit()
        session.refresh(sub)
        return sub

    def enroll_welcome(self, session: Session, subscriber_id: int) -> None:
        self.ensure_welcome_seed(session)
        automation.enroll(session, subscriber_id, WELCOME_SLUG)

    def tag_interest_from_click(self, session: Session, subscriber_id: int, link_url: str) -> None:
        """Map a link URL → interest tag using brand.offers config."""
        from lbo.config import brand
        for offer in brand.offers:
            if offer["url"] in link_url:
                apply_tag(session, subscriber_id, offer["interest_tag"], TagKind.interest)
                return
