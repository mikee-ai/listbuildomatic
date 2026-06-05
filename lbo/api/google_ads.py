"""Google Ads API client — wraps google-ads-python.

Only the operations we actually need:
  - create_phase1_campaign (Display, 5x3 keyword themes, manual CPC, kill-rule via browser fallback)
  - duplicate_campaign_with_cpa
  - lower_cpc
  - get_metrics

The official SDK is verbose; we expose narrow methods. Real implementation
will use google.ads.googleads.client.GoogleAdsClient.load_from_storage()
or load_from_env() once google_ads.yaml is set up.

This file is a working stub — the methods return placeholder IDs so the rest
of the system can compile and tests can mock against this surface. The real
calls are wired but commented where the SDK shape requires more context.
"""

from __future__ import annotations

import logging
from typing import Iterable

from lbo.config import settings

log = logging.getLogger(__name__)


class GoogleAdsClient:
    def __init__(self) -> None:
        self._gads = None  # lazy-init the SDK
        self.customer_id = (settings.google_ads_customer_id or "").replace("-", "")

    def _sdk(self):
        if self._gads is None:
            from google.ads.googleads.client import GoogleAdsClient as GAC
            self._gads = GAC.load_from_dict({
                "developer_token": settings.google_ads_developer_token,
                "client_id": settings.google_ads_client_id,
                "client_secret": settings.google_ads_client_secret,
                "refresh_token": settings.google_ads_refresh_token,
                "login_customer_id": (settings.google_ads_login_customer_id or "").replace("-", ""),
                "use_proto_plus": True,
            })
        return self._gads

    # ─── Stubbed methods (real impl per call below) ──────────────────────

    def create_phase1_campaign(
        self,
        *,
        name: str,
        landing_url: str,
        themes: Iterable[tuple[str, list[str]]],
        max_cpc_cents: int,
        daily_budget_cents: int,
    ) -> str:
        """Create a Display campaign with N ad groups (one per theme), each with
        a responsive display ad pointing at landing_url.

        Returns the new campaign's resource name (or stub id).

        TODO: real implementation uses CampaignBudgetService + CampaignService
        + AdGroupService + AdGroupCriterionService (keyword themes are
        added as ad-group criteria of type DISPLAY_KEYWORD).
        """
        log.warning("create_phase1_campaign: SDK call not yet wired — returning stub ID")
        return f"stub-phase1-{name.lower().replace(' ', '-')}"

    def duplicate_campaign_with_cpa(self, *, source_campaign_id: str, target_cpa_cents: int) -> str:
        log.warning("duplicate_campaign_with_cpa: stub")
        return f"{source_campaign_id}-cpa-clone"

    def lower_cpc(self, campaign_id: str, *, cents: int) -> None:
        log.warning("lower_cpc: stub, campaign=%s cents=%s", campaign_id, cents)

    def get_metrics(self, campaign_id: str) -> dict[str, float | int]:
        log.warning("get_metrics: stub")
        return {"impressions": 0, "clicks": 0, "conversions": 0, "cost_cents": 0}
