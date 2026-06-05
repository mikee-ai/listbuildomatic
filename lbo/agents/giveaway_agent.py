"""GiveawayAgent — Session 3's viral list growth.

Wraps the SparkLoop browser driver and adds the math:

  viral_coefficient = invite_rate * conversion_rate
  >1 ⇒ growth sustains itself ("viral")

The giveaway rules built into this agent:
  - More than 1 winner (3-5)
  - Niche-specific prizes (not iPhones)
  - Multiple ways to earn entries
  - DO NOT charge (sweepstakes/lottery laws)
  - MUST have refer-for-entries + social proof of joining
  - Seed budget $200-$2,000 at ~$2/lead

Watcher loop: every 6 hours, pull metrics; if IR×CR < 1.0 for 24h, raise an
alert and ask Claude to suggest tweaks to invite copy, prize tier, or CTA.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from textwrap import dedent
from typing import Any

from sqlmodel import Session, select

from lbo.browser.sparkloop import SparkLoopDriver
from lbo.config import brand
from lbo.db import Campaign, Giveaway
from lbo.llm import claude


class GiveawayAgent:
    def __init__(self) -> None:
        self.sparkloop = SparkLoopDriver(headless=False)

    def launch(
        self,
        session: Session,
        *,
        name: str,
        prizes: list[str],
        num_winners: int = 3,
        days: int = 14,
        seed_budget_cents: int = 20000,
        no_charge_url: str = "https://yourdomain.com/giveaway-rules",
    ) -> Giveaway:
        end_iso = (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")

        # Create Campaign row first
        camp = Campaign(
            slug=f"giveaway-{name.lower().replace(' ', '-')}",
            name=name,
            channel="sparkloop",
            status="live",
            started_at=datetime.utcnow(),
        )
        session.add(camp)
        session.commit()
        session.refresh(camp)

        # Drive browser
        result = self.sparkloop.create_giveaway(
            name=name,
            prizes=prizes,
            num_winners=num_winners,
            end_date_iso=end_iso,
            no_charge_disclosure_url=no_charge_url,
        )

        gv = Giveaway(
            campaign_id=camp.id,
            prizes=prizes,
            num_winners=num_winners,
            refer_for_entries=True,
            require_social_proof=True,
            seed_budget_cents=seed_budget_cents,
            started_at=datetime.utcnow(),
            ends_at=datetime.utcnow() + timedelta(days=days),
        )
        # Try to extract a public URL from the agent's final answer.
        camp.attrs = {**(camp.attrs or {}), "landing_url": result.final_text.strip()}
        session.add_all([gv, camp])
        session.commit()
        session.refresh(gv)
        return gv

    def watch(self, session: Session) -> list[dict[str, Any]]:
        """Pull current metrics and update Giveaway rows. Returns the metrics."""
        result = self.sparkloop.get_viral_metrics()
        # The agent returns JSON-as-text; parse loosely.
        import json
        try:
            metrics = json.loads(result.final_text)
        except Exception:
            metrics = []

        for m in metrics:
            ir = float(m.get("IR", 0))
            cr = float(m.get("CR", 0))
            vc = ir * cr
            rows = session.exec(select(Giveaway)).all()
            for gv in rows:
                # crude match by sparkloop_id/name; refine when we have IDs
                if m.get("name", "").lower() in (gv.campaign_id or "").__str__().lower():
                    gv.invite_rate = ir
                    gv.conversion_rate = cr
                    gv.viral_coefficient = vc
                    session.add(gv)
            session.commit()
        return metrics

    def suggest_tweaks(self, gv: Giveaway) -> str:
        """If viral coefficient < 1, ask Claude for concrete tweaks."""
        if gv.viral_coefficient >= 1.0:
            return "Already viral — keep optimizing slowly."
        sys = dedent(f"""\
            You are a viral-growth strategist trained on the OPM list-building playbook.
            The current giveaway has IR={gv.invite_rate:.2f}, CR={gv.conversion_rate:.2f},
            VC={gv.viral_coefficient:.2f} (need > 1).

            Suggest 5 concrete tweaks ranked by expected lift. Reference whether
            each tweak targets IR (sharing) or CR (lander conversion). Be specific
            (exact copy, exact prize-tier change, exact lander layout change).
            Brand voice:
            {brand.voice}
        """).strip()
        user = f"Prizes: {gv.prizes}\nWinners: {gv.num_winners}\nDays running: live since {gv.started_at}"
        return claude.text(role="plan", system=sys, user=user, max_tokens=2000)
