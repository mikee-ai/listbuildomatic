"""Browser driver for SparkLoop — used for Session 3 (viral giveaways) and Session 5 (OPM Creator Network).

SparkLoop has limited public API; most operations are UI-only, which is
where Browser-Use earns its keep.
"""

from __future__ import annotations

from textwrap import dedent

from lbo.browser.base import BrowserDriver, RunResult
from lbo.config import settings


class SparkLoopDriver(BrowserDriver):
    name = "sparkloop"

    def _login_instructions(self) -> str:
        return dedent(f"""\
            If asked to log in to SparkLoop, use:
            - Email: {settings.sparkloop_email}
            - Password: {settings.sparkloop_password}
            Solve any 2FA prompt by asking the user (do not fabricate codes).
        """)

    def create_giveaway(
        self,
        *,
        name: str,
        prizes: list[str],
        num_winners: int,
        end_date_iso: str,
        no_charge_disclosure_url: str,
    ) -> RunResult:
        prize_list = "\n".join(f"  - {p}" for p in prizes)
        task = dedent(f"""\
            Open https://app.sparkloop.app/giveaways/new.
            {self._login_instructions()}

            Create a new giveaway with the following:
              Name: {name}
              Prizes (one row each, with the "Add Prize" button between):
{prize_list}
              Number of winners: {num_winners}
              Ends: {end_date_iso}
              Require refer-for-extra-entries: YES (turn the toggle on)
              Show social proof on the landing page: YES
              Display "No purchase necessary" disclosure linking to: {no_charge_disclosure_url}

            Save the giveaway and capture the public landing-page URL.
            Return the landing-page URL as the final result.
        """).strip()
        return self.run(task, max_steps=40)

    def enable_creator_network(self) -> RunResult:
        """Turn on SparkLoop Creator Network (the OPM Co-registration play from Session 5)."""
        task = dedent(f"""\
            Open https://app.sparkloop.app/co-registration.
            {self._login_instructions()}

            Enable Creator Network if not already enabled. Set:
              - Audience type: relevant to the user's niche (read it from the
                Settings page first, then match).
              - Minimum payout per recommended subscriber: $1.50 (the platform default).
              - Auto-approve recommended newsletters in our niche: YES.

            Once enabled, capture the recommendation page URL and return it.
        """).strip()
        return self.run(task, max_steps=30)

    def get_viral_metrics(self) -> RunResult:
        """Pull invite rate and conversion rate for active giveaways."""
        task = dedent(f"""\
            Open the SparkLoop dashboard at https://app.sparkloop.app.
            {self._login_instructions()}

            For each active giveaway, capture:
              - Invite Rate (IR) — referrals per subscriber
              - Conversion Rate (CR) — referrals that converted to subscribers
              - Total subscribers gained from referrals

            Compute viral coefficient = IR * CR for each.
            Return a JSON array of {{name, IR, CR, viral_coefficient, subs_gained}} objects.
        """).strip()
        return self.run(task, max_steps=20)
