"""GoogleAdsAgent — Session 4's 10,000-leads-a-day GDN playbook.

Implements the 3-phase scaling model:

  Phase 1: 5x3 keyword-targeted GDN, CPC bidding, $1 CPC max, kill rule
           (10,000+ imp + cost > 3x CPA = pause). Goal: 100 conversions.
  Phase 2: Duplicate, switch to Target CPA bidding. Punish phase-1 CPC to $0.60.
           Goal: another 100 conversions on phase-2.
  Phase 3: Enable DCO smart-display, scale budget to $100k/day. Retire.

Uses the Google Ads API for everything programmatic. Falls back to the
GoogleAdsDriver (browser-use) for things the API doesn't expose well —
specifically the automation-rule UI and the DCO smart-display creative
template wizard.
"""

from __future__ import annotations

from dataclasses import dataclass
from textwrap import dedent
from typing import Optional

from sqlmodel import Session

from lbo.api.google_ads import GoogleAdsClient
from lbo.browser.google_ads import GoogleAdsDriver
from lbo.config import brand
from lbo.db import AdCampaign, Campaign
from lbo.llm import claude


@dataclass
class KeywordTheme:
    name: str
    keywords: list[str]  # ~5 themed variants


class GoogleAdsAgent:
    def __init__(self) -> None:
        self.api = GoogleAdsClient()
        self.browser = GoogleAdsDriver(headless=False)

    # ─── Theme generation ─────────────────────────────────────────────────

    def generate_keyword_themes(self, *, topic: str, n_themes: int = 5) -> list[KeywordTheme]:
        """Generate keyword *themes* (not variations).

        Themes: Fork / Knife / Plate / Bowl / Spatula / Spoon — semantically distinct.
        Variations: Fork / Forks / Metal Fork / Plastic Fork / Salad Fork — only
        morphological variants of the same word, which under-perform on GDN.
        """
        sys = dedent(f"""\
            You design Google GDN keyword themes following the 5x3 rule:
            5 themes, each with 3-5 *distinct* keyword variants (NOT just
            morphological variations like singular/plural).

            Brand voice: {brand.voice}
            Audience: {brand.audience}

            Return strict JSON: an array of {{name: str, keywords: [str]}}.
            Names should be short topical labels.
        """).strip()
        user = f"Topic: {topic}\nReturn {n_themes} themes."
        data = claude.json(role="plan", system=sys, user=user, max_tokens=2000)
        return [KeywordTheme(name=t["name"], keywords=t["keywords"]) for t in data]

    # ─── Phase 1 ─────────────────────────────────────────────────────────

    def phase1_launch(
        self,
        session: Session,
        *,
        topic: str,
        landing_url: str,
        target_cpa_cents: int = 500,  # $5 default
        daily_budget_cents: int = 500,
    ) -> AdCampaign:
        themes = self.generate_keyword_themes(topic=topic)
        camp = Campaign(
            slug=f"gdn-phase1-{topic.lower().replace(' ', '-')}",
            name=f"GDN Phase 1 — {topic}",
            channel="google-ads",
            status="live",
        )
        session.add(camp)
        session.commit()
        session.refresh(camp)

        gads_id = self.api.create_phase1_campaign(
            name=camp.name,
            landing_url=landing_url,
            themes=[(t.name, t.keywords) for t in themes],
            max_cpc_cents=100,
            daily_budget_cents=daily_budget_cents,
        )

        ad = AdCampaign(
            campaign_id=camp.id,
            phase=1,
            google_ads_campaign_id=gads_id,
            keyword_themes=[t.name for t in themes],
            max_cpc_cents=100,
            daily_budget_cents=daily_budget_cents,
        )
        session.add(ad)
        session.commit()

        # Install kill rule via the UI (API support is partial)
        self.browser.install_kill_rule(gads_id, target_cpa_cents)
        return ad

    # ─── Phase 2 ─────────────────────────────────────────────────────────

    def phase2_unlock_cpa(self, session: Session, ad: AdCampaign, target_cpa_cents: int) -> AdCampaign:
        new_id = self.api.duplicate_campaign_with_cpa(
            source_campaign_id=ad.google_ads_campaign_id,
            target_cpa_cents=target_cpa_cents * 2,  # Phase 2 default: CPA target 2x current
        )
        self.api.lower_cpc(ad.google_ads_campaign_id, cents=60)

        new_ad = AdCampaign(
            campaign_id=ad.campaign_id,
            phase=2,
            google_ads_campaign_id=new_id,
            keyword_themes=ad.keyword_themes,
            max_cpc_cents=200,  # not used in CPA mode
            daily_budget_cents=ad.daily_budget_cents,
        )
        session.add(new_ad)
        session.commit()
        return new_ad

    # ─── Phase 3 ─────────────────────────────────────────────────────────

    def phase3_dco_smart_display(self, session: Session, ad: AdCampaign, daily_budget_dollars: int) -> AdCampaign:
        # API has some DCO support, but the smart-display creative wizard is UI-only.
        self.browser.enable_dco_smart_display(ad.google_ads_campaign_id, daily_budget_dollars)
        new_ad = AdCampaign(
            campaign_id=ad.campaign_id,
            phase=3,
            google_ads_campaign_id=ad.google_ads_campaign_id,
            keyword_themes=ad.keyword_themes,
            max_cpc_cents=0,
            daily_budget_cents=daily_budget_dollars * 100,
        )
        session.add(new_ad)
        session.commit()
        return new_ad
