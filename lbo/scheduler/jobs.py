"""APScheduler jobs — the heartbeat of ListBuildOMatic.

Jobs:
  - sequence_tick: every 5 min — send any due sequence emails
  - giveaway_watch: every 6 h — pull SparkLoop IR/CR, alert if VC<1
  - google_ads_sync: every hour — refresh ad-campaign metrics
"""

from __future__ import annotations

import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlmodel import Session

from lbo.config import settings
from lbo.db.session import engine

log = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone=settings.default_send_tz)


def _sequence_tick() -> None:
    from lbo.email.automation import automation
    with Session(engine) as s:
        n = automation.tick(s)
    if n:
        log.info("sequence_tick: sent %d", n)


def _giveaway_watch() -> None:
    from lbo.agents.giveaway_agent import GiveawayAgent
    with Session(engine) as s:
        try:
            GiveawayAgent().watch(s)
        except Exception:
            log.exception("giveaway_watch failed")


def _google_ads_sync() -> None:
    # placeholder — wire to GoogleAdsClient.get_metrics
    log.debug("google_ads_sync tick (stub)")


def start_scheduler() -> BackgroundScheduler:
    scheduler.add_job(_sequence_tick, IntervalTrigger(minutes=5), id="seq", replace_existing=True)
    scheduler.add_job(_giveaway_watch, IntervalTrigger(hours=6), id="vc", replace_existing=True)
    scheduler.add_job(_google_ads_sync, IntervalTrigger(hours=1), id="ads", replace_existing=True)
    scheduler.start()
    log.info("Scheduler started")
    return scheduler
