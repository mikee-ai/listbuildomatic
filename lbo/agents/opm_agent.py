"""OPMAgent — Session 5's "Build Your List with Other People's Money".

Three monetization / acquisition strategies in the OPM playbook:

  1. Co-registration via SparkLoop Creator Network (Kit Creator Network) —
     other newsletters recommend YOU; you pay only per opt-in, often
     subsidized by network revenue share.
  2. Buy newsletter sponsorships through Paved + Jeeng — direct sponsorship
     ads in other newsletters.
  3. Sell sponsor spots in YOUR newsletter and use the revenue to fund more
     acquisition (the "self-funded" loop). Profitable immediately.

This agent ties together those three drivers and tracks ROI per channel.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlmodel import Session

from lbo.browser.jeeng import JeengDriver
from lbo.browser.paved import PavedDriver
from lbo.browser.sparkloop import SparkLoopDriver
from lbo.db import Campaign


class OPMAgent:
    def __init__(self) -> None:
        self.sparkloop = SparkLoopDriver(headless=False)
        self.paved = PavedDriver(headless=False)
        self.jeeng = JeengDriver(headless=False)

    def enable_creator_network(self, session: Session) -> dict[str, Any]:
        result = self.sparkloop.enable_creator_network()
        camp = Campaign(
            slug=f"opm-creator-network-{int(datetime.utcnow().timestamp())}",
            name="OPM — SparkLoop Creator Network",
            channel="sparkloop",
            status="live",
            started_at=datetime.utcnow(),
            attrs={"recommendation_url": result.final_text.strip()},
        )
        session.add(camp)
        session.commit()
        return {"ok": result.success, "url": result.final_text}

    def buy_paved(self, session: Session, *, query: str, budget: int, landing_url: str, copy: str) -> dict[str, Any]:
        result = self.paved.buy_sponsorship(
            newsletter_query=query, budget_dollars=budget, landing_url=landing_url, copy=copy
        )
        camp = Campaign(
            slug=f"opm-paved-{int(datetime.utcnow().timestamp())}",
            name=f"OPM — Paved ({query})",
            channel="paved",
            status="live",
            started_at=datetime.utcnow(),
            attrs={"paved_orders": result.final_text},
        )
        session.add(camp)
        session.commit()
        return {"ok": result.success, "orders": result.final_text}

    def buy_jeeng(self, session: Session, *, topic: str, budget: int, landing_url: str, copy: str) -> dict[str, Any]:
        result = self.jeeng.buy_inventory(
            topic=topic, budget_dollars=budget, landing_url=landing_url, copy=copy
        )
        camp = Campaign(
            slug=f"opm-jeeng-{int(datetime.utcnow().timestamp())}",
            name=f"OPM — Jeeng ({topic})",
            channel="jeeng",
            status="live",
            started_at=datetime.utcnow(),
            attrs={"jeeng_campaign": result.final_text},
        )
        session.add(camp)
        session.commit()
        return {"ok": result.success, "campaign": result.final_text}
