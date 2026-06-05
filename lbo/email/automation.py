"""The automation engine — the Kit replacement.

Responsibilities:
  - Enroll subscribers in sequences (welcome + ongoing cycles)
  - Tick the scheduler: for any Enrollment.next_send_at <= now, render & send
  - Apply liquid templating + snippet substitution
  - Dispatch via Resend, log Send rows, ingest webhook events
  - Honor unsubscribe + bounce + complaint state
  - Implement the "cycles, not funnels" pattern — sequences flagged is_cycle=True
    re-enroll subscribers from position 1 after the last email

Tick frequency: every 5 minutes via APScheduler. See lbo.scheduler.jobs.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta
from typing import Iterable

import markdown
from sqlmodel import Session, select

from lbo.config import brand, settings
from lbo.db import (
    Enrollment,
    EnrollmentState,
    Send,
    Sequence,
    SequenceEmail,
    Snippet,
    Subscriber,
)
from lbo.email.chaining import next_sequence
from lbo.email.liquid import render_liquid
from lbo.email.resend_client import resend_client
from lbo.email.tags import get_subscriber_tags
from lbo.email.template import style_inline, wrap_html

log = logging.getLogger(__name__)

_SNIPPET_RE = re.compile(r"\{\{\s*snippet:([\w_-]+)\s*\}\}")


class Automation:
    """Sequence + broadcast runner."""

    # ─── Enrollment ─────────────────────────────────────────────────────────

    def enroll(self, session: Session, subscriber_id: int, sequence_slug: str) -> Enrollment:
        seq = session.exec(select(Sequence).where(Sequence.slug == sequence_slug)).one()
        existing = session.exec(
            select(Enrollment).where(
                Enrollment.subscriber_id == subscriber_id,
                Enrollment.sequence_id == seq.id,
                Enrollment.state == EnrollmentState.active,
            )
        ).first()
        if existing:
            return existing
        e = Enrollment(
            subscriber_id=subscriber_id,
            sequence_id=seq.id,
            state=EnrollmentState.active,
            current_position=0,
            next_send_at=datetime.utcnow(),  # send first email immediately
        )
        session.add(e)
        session.commit()
        session.refresh(e)
        return e

    # ─── Tick ──────────────────────────────────────────────────────────────

    def tick(self, session: Session, now: datetime | None = None) -> int:
        """Send any enrollments due. Returns number of emails sent."""
        now = now or datetime.utcnow()
        due = session.exec(
            select(Enrollment).where(
                Enrollment.state == EnrollmentState.active,
                Enrollment.next_send_at != None,  # noqa: E711
                Enrollment.next_send_at <= now,
            )
        ).all()

        sent = 0
        for enroll in due:
            try:
                self._advance(session, enroll, now)
                sent += 1
            except Exception:
                log.exception("tick failure for enrollment %s", enroll.id)
        return sent

    def _advance(self, session: Session, enroll: Enrollment, now: datetime) -> None:
        seq = session.get(Sequence, enroll.sequence_id)
        next_pos = enroll.current_position + 1

        # Find next email
        email = session.exec(
            select(SequenceEmail)
            .where(
                SequenceEmail.sequence_id == seq.id,
                SequenceEmail.position == next_pos,
                SequenceEmail.enabled == True,  # noqa: E712
            )
        ).first()

        if not email:
            # End of sequence
            if seq.is_cycle:
                # Loop back to position 1 — "cycles, not funnels"
                enroll.current_position = 0
                enroll.next_send_at = now + timedelta(hours=24)
            else:
                enroll.state = EnrollmentState.completed
                enroll.completed_at = now
                enroll.next_send_at = None
                # Chain into the next sequence if one is defined
                next_slug = next_sequence(seq.slug)
                if next_slug:
                    try:
                        self.enroll(session, enroll.subscriber_id, next_slug)
                    except Exception:
                        log.exception("chaining %s → %s failed for subscriber %s",
                                      seq.slug, next_slug, enroll.subscriber_id)
            session.add(enroll)
            session.commit()
            return

        sub = session.get(Subscriber, enroll.subscriber_id)
        if not sub or sub.unsubscribed_at or sub.bounced:
            enroll.state = EnrollmentState.unsubscribed
            enroll.next_send_at = None
            session.add(enroll)
            session.commit()
            return

        html, text = self._render(session, sub, email)
        result = resend_client.send(
            to=sub.email,
            subject=self._render_string(session, sub, email.subject),
            html=html,
            text=text,
            tags=[
                {"name": "sequence", "value": seq.slug},
                {"name": "position", "value": str(email.position)},
            ],
        )

        send = Send(
            subscriber_id=sub.id,
            sequence_email_id=email.id,
            resend_message_id=result.message_id,
            subject=email.subject,
            sent_at=now,
        )
        session.add(send)

        enroll.current_position = email.position
        enroll.next_send_at = now + timedelta(hours=email.delay_hours)
        session.add(enroll)
        session.commit()

    # ─── Rendering ─────────────────────────────────────────────────────────

    def _render(self, session: Session, sub: Subscriber, email: SequenceEmail) -> tuple[str, str]:
        body_md = self._inject_snippets(session, email.body_md)
        body_md = self._render_string(session, sub, body_md)
        inner_html = markdown.markdown(body_md, extensions=["extra", "sane_lists"])
        inner_html = style_inline(inner_html)
        preview = self._render_string(session, sub, email.preview or "")
        html = wrap_html(inner_html, preview=preview)
        text = body_md  # keep markdown source as text/plain fallback
        return html, text

    def _render_string(self, session: Session, sub: Subscriber, src: str) -> str:
        tags = get_subscriber_tags(session, sub.id)
        return render_liquid(
            src,
            subscriber={
                "first_name": sub.first_name or "friend",
                "last_name": sub.last_name,
                "email": sub.email,
                "tags": tags,
                **sub.attrs,
            },
        )

    def _inject_snippets(self, session: Session, body: str) -> str:
        def _sub(m: re.Match[str]) -> str:
            slug = m.group(1)
            snip = session.exec(select(Snippet).where(Snippet.slug == slug)).first()
            return snip.body_md if snip else ""
        return _SNIPPET_RE.sub(_sub, body)


automation = Automation()
