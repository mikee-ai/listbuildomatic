"""Browser driver for Paved — newsletter ad-buying marketplace.

Paved makes buying email ads in newsletters about as easy as setting up
Facebook or Google ad campaigns — pick newsletters, set a budget, ship copy.
"""

from __future__ import annotations

from textwrap import dedent

from lbo.browser.base import BrowserDriver, RunResult
from lbo.config import settings


class PavedDriver(BrowserDriver):
    name = "paved"

    def _login_instructions(self) -> str:
        return dedent(f"""\
            If asked to log in to Paved, use:
            - Email: {settings.paved_email}
            - Password: {settings.paved_password}
            Solve any 2FA prompt by asking the user.
        """)

    def buy_sponsorship(
        self,
        *,
        newsletter_query: str,
        budget_dollars: int,
        landing_url: str,
        copy: str,
    ) -> RunResult:
        task = dedent(f"""\
            Open https://paved.com.
            {self._login_instructions()}

            Search for newsletters matching: "{newsletter_query}".
            Filter by audience size > 5,000 and price per click < $2.
            Sort by relevance.

            Pick the top 3 newsletters that match. For each:
              - Open it
              - Click "Buy a Sponsorship"
              - Set budget to ${budget_dollars}
              - Use this destination URL: {landing_url}
              - Paste this ad copy:
              ---
              {copy}
              ---
              - Schedule for the next available slot
              - Confirm and submit

            Capture the order IDs of all 3 sponsorships and return them as JSON.
        """).strip()
        return self.run(task, max_steps=60)
