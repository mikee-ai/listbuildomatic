"""Orchestrator — the top-level agent.

Lets you say things like:
  "launch a new list-building campaign in the advertising niche with $50 in
   ads, a SparkLoop giveaway with $200 seed, and OPM creator-network on"

…and it plans + dispatches to the right sub-agents.

The orchestrator uses Claude Opus 4.7 (planner role) with the full distilled
playbook docs loaded as cached context.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent

from sqlmodel import Session

from lbo.agents.giveaway_agent import GiveawayAgent
from lbo.agents.google_ads_agent import GoogleAdsAgent
from lbo.agents.lead_magnet_agent import LeadMagnetAgent
from lbo.agents.newsletter_agent import NewsletterAgent
from lbo.agents.opm_agent import OPMAgent
from lbo.config import ROOT, brand
from lbo.llm import claude
from lbo.llm.claude import CacheChunk

PLAYBOOK_DIR = ROOT / "lbo" / "playbook"


@dataclass
class Plan:
    summary: str
    steps: list[dict]  # [{agent, method, args}]


class Orchestrator:
    def __init__(self) -> None:
        self.lead_magnet = LeadMagnetAgent()
        self.newsletter = NewsletterAgent()
        self.giveaway = GiveawayAgent()
        self.google_ads = GoogleAdsAgent()
        self.opm = OPMAgent()

    # ─── Planning ─────────────────────────────────────────────────────────

    def plan(self, request: str) -> Plan:
        cache_chunks = claude.load_playbook_cache(PLAYBOOK_DIR)
        sys = dedent(f"""\
            You are the orchestrator for ListBuildOMatic. Your job is to take
            an operator's natural-language request and produce a JSON plan.

            Brand:
              name: {brand.name}
              voice: {brand.voice}
              audience: {brand.audience}

            Available agents and methods:
              lead_magnet.run_book_list(topic: str, count: int=50)
              newsletter.subscribe(email: str, first_name: str, source: str)
              newsletter.enroll_welcome(subscriber_id: int)
              giveaway.launch(name: str, prizes: [str], num_winners: int, days: int, seed_budget_cents: int)
              giveaway.watch()
              google_ads.phase1_launch(topic: str, landing_url: str, target_cpa_cents: int, daily_budget_cents: int)
              google_ads.phase2_unlock_cpa(ad_campaign_id: int, target_cpa_cents: int)
              google_ads.phase3_dco_smart_display(ad_campaign_id: int, daily_budget_dollars: int)
              opm.enable_creator_network()
              opm.buy_paved(query: str, budget: int, landing_url: str, copy: str)
              opm.buy_jeeng(topic: str, budget: int, landing_url: str, copy: str)

            Return JSON: {{"summary": str, "steps": [{{"agent": str, "method": str, "args": dict}}]}}
            Be conservative with budgets — default to the "$100 safe-start plan"
            unless the operator explicitly authorizes more.
        """).strip()
        return Plan(**claude.json(role="plan", system=sys, user=request, cache_chunks=cache_chunks, max_tokens=4000))

    # ─── Execution ───────────────────────────────────────────────────────

    def execute(self, session: Session, plan: Plan) -> list[dict]:
        results: list[dict] = []
        for step in plan.steps:
            agent_name = step["agent"]
            method = step["method"]
            args = step.get("args", {})

            agent = getattr(self, agent_name, None)
            if not agent:
                results.append({"step": step, "error": f"unknown agent {agent_name}"})
                continue

            fn = getattr(agent, method, None)
            if not fn:
                results.append({"step": step, "error": f"unknown method {agent_name}.{method}"})
                continue

            try:
                # All agent methods receive session as first arg when relevant
                import inspect
                params = inspect.signature(fn).parameters
                if "session" in params:
                    result = fn(session, **args)
                else:
                    result = fn(**args)
                results.append({"step": step, "result": str(result)[:1000]})
            except Exception as e:
                results.append({"step": step, "error": f"{type(e).__name__}: {e}"})
        return results
