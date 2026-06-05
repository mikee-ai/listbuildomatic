"""Browser driver for Jeeng — newsletter ad network (publisher + advertiser side).

Use Jeeng alongside Paved for inventory diversity. Same idea: buy newsletter
inventory programmatically through a marketplace UI.
"""

from __future__ import annotations

from textwrap import dedent

from lbo.browser.base import BrowserDriver, RunResult
from lbo.config import settings


class JeengDriver(BrowserDriver):
    name = "jeeng"

    def _login_instructions(self) -> str:
        return dedent(f"""\
            If asked to log in to Jeeng, use:
            - Email: {settings.jeeng_email}
            - Password: {settings.jeeng_password}
            Solve any 2FA prompt by asking the user.
        """)

    def buy_inventory(
        self,
        *,
        topic: str,
        budget_dollars: int,
        landing_url: str,
        copy: str,
    ) -> RunResult:
        task = dedent(f"""\
            Open https://jeeng.com (or the advertiser dashboard at
            https://advertise.jeeng.com if it exists).
            {self._login_instructions()}

            Create a new campaign:
              - Vertical / topic: {topic}
              - Total budget: ${budget_dollars}
              - Landing URL: {landing_url}
              - Ad copy:
              ---
              {copy}
              ---
              - Run dates: next 7 days

            Submit. Capture the campaign ID and return it.
        """).strip()
        return self.run(task, max_steps=40)
