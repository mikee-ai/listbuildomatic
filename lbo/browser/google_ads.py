"""Browser driver for Google Ads UI — for things the Google Ads API doesn't
expose cleanly (DCO smart-display creative templates, "Recommendations" tab,
automation-rule UI for the kill rule, etc.).

For everything programmatic (campaign creation, keyword themes, bidding,
budget changes), prefer lbo.api.google_ads which uses the official Google Ads
API SDK.
"""

from __future__ import annotations

from textwrap import dedent

from lbo.browser.base import BrowserDriver, RunResult
from lbo.config import settings


class GoogleAdsDriver(BrowserDriver):
    name = "google-ads"

    def base_url(self) -> str:
        cid = settings.google_ads_customer_id.replace("-", "")
        return f"https://ads.google.com/aw/campaigns?ocid={cid}"

    def install_kill_rule(self, campaign_id: str, target_cpa_cents: int) -> RunResult:
        """Install the standard automation kill-rule:
          IF impressions > 10,000 AND cost > 3 * target_CPA THEN pause ad group.
        """
        target_dollars = target_cpa_cents / 100
        kill_threshold = target_dollars * 3
        task = dedent(f"""\
            Open the Google Ads UI: {self.base_url()}
            If not logged in, stop and ask the user to log in once.

            Navigate to the campaign with ID {campaign_id}.
            Open Tools & Settings → Bulk Actions → Rules → Create rule.

            Configure the rule:
              - Type: Pause ad groups
              - Apply to: this campaign's ad groups
              - Condition 1: Impressions > 10000
              - Condition 2: Cost > ${kill_threshold:.2f}
              - Condition 3: Conversions = 0
              - Frequency: Daily at 06:00
              - Email me when the rule pauses something: YES

            Save the rule. Capture the rule ID and return it.
        """).strip()
        return self.run(task, max_steps=40)

    def enable_dco_smart_display(self, campaign_id: str, daily_budget_dollars: int) -> RunResult:
        """Phase 3: turn on DCO + smart display, scale budget."""
        task = dedent(f"""\
            Open campaign {campaign_id} in Google Ads.
            Switch its type to Smart Display with DCO (dynamic creative
            optimization) responsive ads enabled.

            Set daily budget to ${daily_budget_dollars}.
            Bidding: Target CPA (use the current campaign's converted CPA).
            Save.

            Confirm the daily budget shows ${daily_budget_dollars} and the
            "Smart" badge appears next to the campaign name. Return success
            once both are visible.
        """).strip()
        return self.run(task, max_steps=40)
