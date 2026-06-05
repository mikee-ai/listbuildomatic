"""Tag helpers — apply/remove tags, query subscribers by tag.

Tags come in three kinds:
  INTEREST - <topic>   ← link-click segmentation
  PURCHASE - <product> ← bought / affiliate
  FLAG - <milestone>   ← used to move people in/out of sequences
"""

from __future__ import annotations

from datetime import datetime

from sqlmodel import Session, select

from lbo.db import Subscriber, SubscriberTag, Tag, TagKind


def get_or_create_tag(session: Session, name: str, kind: TagKind = TagKind.flag) -> Tag:
    tag = session.exec(select(Tag).where(Tag.name == name)).first()
    if tag:
        return tag
    tag = Tag(name=name, kind=kind)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


def apply_tag(session: Session, subscriber_id: int, tag_name: str, kind: TagKind = TagKind.flag) -> None:
    tag = get_or_create_tag(session, tag_name, kind)
    existing = session.exec(
        select(SubscriberTag).where(
            SubscriberTag.subscriber_id == subscriber_id,
            SubscriberTag.tag_id == tag.id,
            SubscriberTag.removed_at == None,  # noqa: E711
        )
    ).first()
    if existing:
        return
    session.add(SubscriberTag(subscriber_id=subscriber_id, tag_id=tag.id))
    session.commit()


def remove_tag(session: Session, subscriber_id: int, tag_name: str) -> None:
    tag = session.exec(select(Tag).where(Tag.name == tag_name)).first()
    if not tag:
        return
    link = session.exec(
        select(SubscriberTag).where(
            SubscriberTag.subscriber_id == subscriber_id,
            SubscriberTag.tag_id == tag.id,
            SubscriberTag.removed_at == None,  # noqa: E711
        )
    ).first()
    if not link:
        return
    link.removed_at = datetime.utcnow()
    session.add(link)
    session.commit()


def list_subscribers_by_tag(session: Session, tag_name: str) -> list[Subscriber]:
    tag = session.exec(select(Tag).where(Tag.name == tag_name)).first()
    if not tag:
        return []
    rows = session.exec(
        select(Subscriber)
        .join(SubscriberTag, SubscriberTag.subscriber_id == Subscriber.id)
        .where(SubscriberTag.tag_id == tag.id, SubscriberTag.removed_at == None)  # noqa: E711
    ).all()
    return list(rows)


def get_subscriber_tags(session: Session, subscriber_id: int) -> list[str]:
    rows = session.exec(
        select(Tag.name)
        .join(SubscriberTag, SubscriberTag.tag_id == Tag.id)
        .where(SubscriberTag.subscriber_id == subscriber_id, SubscriberTag.removed_at == None)  # noqa: E711
    ).all()
    return list(rows)
