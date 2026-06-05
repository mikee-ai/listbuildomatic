"""SQLModel schema.

Models the entities the OPM playbook works with:

- Subscriber + Tag (interest / purchase / flag)
- Sequence + SequenceEmail (the 7-day welcome + ongoing cycles)
- Enrollment (a subscriber's progress through a sequence)
- Send + SendEvent (deliveries, opens, clicks, bounces — webhooks from Resend)
- Broadcast (one-off announcements)
- Snippet (block snippets / "Hey {{first_name}}" liquid blocks)
- Campaign + AdCampaign (Google Ads GDN 5x3 phased)
- Giveaway (SparkLoop viral)
- LeadMagnet + BlogPost (content upgrades)
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlmodel import Column, Field, JSON, SQLModel


# ─── Subscribers + tags ─────────────────────────────────────────────────────
#
# We deliberately skip SQLModel/SA Relationships for the many-to-many between
# Subscriber and Tag. We query via SubscriberTag explicitly in lbo.email.tags
# so we can track applied_at / removed_at audit timestamps.

class Subscriber(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    first_name: str = ""
    last_name: str = ""
    source: str = ""  # "blog:book-list", "giveaway:summer-25", "google-ads:phase1", ...
    referrer_id: Optional[int] = Field(default=None, foreign_key="subscriber.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    confirmed_at: Optional[datetime] = None
    unsubscribed_at: Optional[datetime] = None
    bounced: bool = False

    # arbitrary attributes — utm, referral path, country, etc.
    attrs: dict = Field(default_factory=dict, sa_column=Column(JSON))


class TagKind(str, Enum):
    interest = "interest"  # INTEREST - Client Getting
    purchase = "purchase"  # PURCHASE - Academy
    flag = "flag"          # FLAG - Welcome Sequence Complete


class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)  # e.g. "INTEREST - Client Getting"
    kind: TagKind = TagKind.flag
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SubscriberTag(SQLModel, table=True):
    """Explicit join so we can track when a tag was applied/removed."""
    subscriber_id: int = Field(foreign_key="subscriber.id", primary_key=True)
    tag_id: int = Field(foreign_key="tag.id", primary_key=True)
    applied_at: datetime = Field(default_factory=datetime.utcnow)
    removed_at: Optional[datetime] = None


# ─── Sequences (cycles + welcome) ───────────────────────────────────────────

class Sequence(SQLModel, table=True):
    """A re-entrant cycle (the 'cycles, not funnels' pattern)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(unique=True, index=True)   # "welcome-7day", "weekly-content-cycle"
    name: str
    description: str = ""
    is_cycle: bool = False  # True = loop forever; False = finite (welcome)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SequenceEmail(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sequence_id: int = Field(foreign_key="sequence.id", index=True)
    position: int  # 1, 2, 3...
    delay_hours: int = 24
    role: str = ""  # gift | backstory | common-enemy | content-soft-sell | full-pitch
    subject: str
    preview: str = ""
    body_md: str            # markdown w/ liquid tags & {{snippet:X}} markers
    cta_offer_id: str = ""  # which brand.offers id, if any
    enabled: bool = True


class EnrollmentState(str, Enum):
    active = "active"
    paused = "paused"
    completed = "completed"
    unsubscribed = "unsubscribed"


class Enrollment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    subscriber_id: int = Field(foreign_key="subscriber.id", index=True)
    sequence_id: int = Field(foreign_key="sequence.id", index=True)
    state: EnrollmentState = EnrollmentState.active
    current_position: int = 0  # last position sent
    next_send_at: Optional[datetime] = None
    enrolled_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


# ─── Sends + webhook events ─────────────────────────────────────────────────

class Send(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    subscriber_id: int = Field(foreign_key="subscriber.id", index=True)
    sequence_email_id: Optional[int] = Field(default=None, foreign_key="sequenceemail.id")
    broadcast_id: Optional[int] = Field(default=None, foreign_key="broadcast.id")
    resend_message_id: str = Field(index=True, default="")
    subject: str = ""
    sent_at: datetime = Field(default_factory=datetime.utcnow)
    opened_at: Optional[datetime] = None
    clicked_at: Optional[datetime] = None
    bounced_at: Optional[datetime] = None


class SendEvent(SQLModel, table=True):
    """Raw Resend webhook events for audit."""
    id: Optional[int] = Field(default=None, primary_key=True)
    send_id: Optional[int] = Field(default=None, foreign_key="send.id", index=True)
    kind: str  # delivered | opened | clicked | bounced | complained
    payload: dict = Field(default_factory=dict, sa_column=Column(JSON))
    received_at: datetime = Field(default_factory=datetime.utcnow)


class Broadcast(SQLModel, table=True):
    """One-off announcement / promo / correction."""
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(unique=True)
    subject: str
    body_md: str
    audience_tag: str = ""  # send only to subscribers with this tag
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None


class Snippet(SQLModel, table=True):
    """Reusable block snippet inserted into emails via {{snippet:slug}}."""
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(unique=True)
    body_md: str
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# ─── Content upgrades / blog ───────────────────────────────────────────────

class LeadMagnet(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(unique=True)
    title: str
    kind: str  # book-list | checklist | template | spreadsheet | webinar | printable | swipe-file
    file_path: str = ""  # local path to PDF / XLSX / ZIP
    download_url: str = ""
    upload_url: str = ""  # cloud-hosted asset
    sources: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)


class BlogPost(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(unique=True, index=True)
    title: str
    body_md: str
    lead_magnet_id: Optional[int] = Field(default=None, foreign_key="leadmagnet.id")
    cta_anchor_pct: int = 80   # default form placement: 80% down the page (readers near the bottom convert best)
    published_url: str = ""
    published_at: Optional[datetime] = None


# ─── Campaigns (Google Ads + giveaways + general) ──────────────────────────

class Campaign(SQLModel, table=True):
    """Top-level campaign across channels (ads, organic, OPM)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(unique=True)
    name: str
    channel: str  # google-ads | sparkloop | twitter | paved | jeeng | seo
    status: str = "draft"  # draft | live | paused | archived
    started_at: Optional[datetime] = None
    notes: str = ""
    attrs: dict = Field(default_factory=dict, sa_column=Column(JSON))


class AdCampaign(SQLModel, table=True):
    """Google Ads GDN sub-state for a Campaign (3-phase scaling model)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_id: int = Field(foreign_key="campaign.id", index=True)
    phase: int = 1  # 1=CPC, 2=CPA, 3=DCO/Smart Display
    google_ads_campaign_id: str = ""
    keyword_themes: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    max_cpc_cents: int = 100   # $1 max
    daily_budget_cents: int = 500  # $5/day default
    conversions: int = 0
    cost_cents: int = 0
    last_synced_at: Optional[datetime] = None


class Giveaway(SQLModel, table=True):
    """SparkLoop viral giveaway state."""
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_id: int = Field(foreign_key="campaign.id", index=True)
    sparkloop_id: str = ""
    prizes: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    num_winners: int = 3
    refer_for_entries: bool = True
    require_social_proof: bool = True
    seed_budget_cents: int = 20000  # $200 default
    invite_rate: float = 0.0
    conversion_rate: float = 0.0
    viral_coefficient: float = 0.0  # IR * CR
    started_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None
