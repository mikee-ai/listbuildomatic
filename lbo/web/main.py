"""FastAPI dashboard + Resend webhook receiver + static site host + gated agent download.

In production, this single process serves the listbuilding.mikee.ai static
site AND the agent API. Cloudflare Tunnel routes listbuilding.mikee.ai →
localhost:8000.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Annotated

from fastapi import Body, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session, select

from lbo.config import ROOT, settings
from lbo.db import (
    AdCampaign,
    Campaign,
    Giveaway,
    Send,
    SendEvent,
    Subscriber,
    init_db,
)
from lbo.db.session import engine
from lbo.web.download_token import make_token, verify_token

# Site dist (built Astro output)
SITE_DIST = Path(os.environ.get("LBO_SITE_DIST", str(ROOT.parent / "listbuilding-site" / "dist")))

app = FastAPI(title="ListBuildOMatic", version="0.1.0")

# CORS for local dev (Astro :4321 → FastAPI :8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:4321",
        "http://localhost:4321",
        "https://listbuilding.mikee.ai",
    ],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


_scheduler_handle = None


@app.on_event("startup")
def _startup() -> None:
    global _scheduler_handle
    init_db()
    # Seed sequences (idempotent) so /api/subscribe enrollments find them.
    try:
        from sqlmodel import Session
        from lbo.email.welcome import seed_default_welcome
        from lbo.email.soap_opera import seed_soap_opera
        with Session(engine) as s:
            seed_default_welcome(s)
            seed_soap_opera(s)
    except Exception:
        import logging
        logging.exception("startup: failed to seed sequences")

    # Start the in-process scheduler so sequences auto-drip without manual ticking.
    if os.environ.get("LBO_DISABLE_SCHEDULER") != "1":
        try:
            from lbo.scheduler.jobs import start_scheduler
            _scheduler_handle = start_scheduler()
        except Exception:
            import logging
            logging.exception("startup: scheduler failed to start")


@app.on_event("shutdown")
def _shutdown() -> None:
    global _scheduler_handle
    if _scheduler_handle is not None:
        try:
            _scheduler_handle.shutdown(wait=False)
        except Exception:
            pass


# ─── Health ──────────────────────────────────────────────────────────────

@app.get("/api/health")
def health() -> dict:
    return {
        "ok": True,
        "service": "listbuildomatic",
        "version": "0.1.0",
        "agent_zip_available": settings.agent_zip_path.exists(),
    }


@app.get("/api/scheduler-status")
def scheduler_status() -> dict:
    """Quick verification that the in-process APScheduler is running."""
    try:
        from lbo.scheduler.jobs import scheduler
        jobs = [
            {
                "id": j.id,
                "next_run_time": j.next_run_time.isoformat() if j.next_run_time else None,
                "trigger": str(j.trigger),
            }
            for j in scheduler.get_jobs()
        ]
        return {"running": scheduler.running, "jobs": jobs}
    except Exception as e:
        return {"running": False, "error": f"{type(e).__name__}: {e}"}


# ─── Subscribe + gated download ──────────────────────────────────────────

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _add_to_resend_audience(email: str, first_name: str = "") -> None:
    """Best-effort sync of a subscriber to the Resend audience. Never raises."""
    if not (settings.resend_api_key and settings.resend_audience_id and email):
        return
    try:
        import httpx
        body: dict = {"email": email, "unsubscribed": False}
        if first_name:
            body["first_name"] = first_name
        httpx.post(
            f"https://api.resend.com/audiences/{settings.resend_audience_id}/contacts",
            json=body,
            headers={"Authorization": f"Bearer {settings.resend_api_key}"},
            timeout=5.0,
        )
    except Exception:
        pass


def _do_subscribe(payload: dict) -> dict:
    email = (payload.get("email") or "").strip().lower()
    if not _EMAIL_RE.match(email):
        raise HTTPException(status_code=400, detail="invalid email")
    if payload.get("website"):
        # honeypot trip — silently accept but don't actually subscribe
        return {"ok": True, "subscriber_id": None, "download_url": None}

    from lbo.agents.newsletter_agent import NewsletterAgent
    agent = NewsletterAgent()
    with Session(engine) as s:
        sub = agent.subscribe(
            s,
            email=email,
            first_name=(payload.get("first_name") or "").strip(),
            source=(payload.get("source") or "web").strip(),
            attrs=payload.get("attrs", {}),
        )
        # Persist download URL into attrs so the welcome email's liquid template can find it
        token = make_token(sub.id)
        sub.attrs = {**(sub.attrs or {}), "download_url": f"/api/agent.zip?t={token}"}
        s.add(sub)
        s.commit()
        s.refresh(sub)
        _add_to_resend_audience(email, (payload.get("first_name") or "").strip())
        try:
            meta_capi.send_lead(email=email, ip=(request.client.host if request.client else None),
                                user_agent=request.headers.get("user-agent", ""),
                                fbp=request.cookies.get("_fbp"), fbc=request.cookies.get("_fbc"),
                                source_url=request.headers.get("referer"))
        except Exception:
            pass
        agent.enroll_welcome(s, sub.id)
        return {
            "ok": True,
            "subscriber_id": sub.id,
            "download_url": f"/api/agent.zip?t={token}",
        }


@app.post("/api/subscribe")
def subscribe_api(payload: dict = Body(...)) -> dict:
    return _do_subscribe(payload)


@app.post("/subscribe")
def subscribe_legacy(payload: dict = Body(...)) -> dict:
    return _do_subscribe(payload)


@app.get("/api/agent.zip")
def get_agent(t: str = Query(..., description="HMAC-signed token from /api/subscribe")):
    sid = verify_token(t)
    if not sid:
        raise HTTPException(status_code=403, detail="invalid or expired download token — opt in again at https://listbuilding.mikee.ai")
    zip_path = settings.agent_zip_path
    if not zip_path.exists():
        raise HTTPException(status_code=503, detail="agent build not available yet — check back in a minute")
    return FileResponse(
        path=str(zip_path),
        media_type="application/zip",
        filename="listbuildomatic.zip",
        headers={"Cache-Control": "no-store"},
    )


# Old public path — kill the ungated flow. 410 Gone with no-store so caches
# don't keep serving stale copies. Returns a small HTML redirect-on-pretty-page
# instead of just an error code for the rare visitor who follows an old link.
@app.get("/listbuildomatic.zip")
def gone_listbuildomatic_zip():
    from fastapi.responses import HTMLResponse
    body = """<!doctype html>
<html><head><meta charset="utf-8"><title>Moved — listbuilding.mikee.ai</title>
<meta http-equiv="refresh" content="2;url=/download/#get">
<style>body{font-family:system-ui;max-width:40em;margin:4em auto;padding:1em;line-height:1.5}</style>
</head><body>
<h1>The download moved</h1>
<p>This file now requires a quick email opt-in so I can also send you the
   7-day welcome sequence (which is the agent demoing itself).</p>
<p><a href="/download/#get">→ Get the download link</a></p>
</body></html>"""
    return HTMLResponse(
        content=body,
        status_code=410,
        headers={"Cache-Control": "no-store, no-cache, must-revalidate", "Location": "/download/#get"},
    )


# ─── Resend webhook ─────────────────────────────────────────────────────

@app.post("/api/webhooks/resend")
@app.post("/webhooks/resend")
async def resend_webhook(
    request: Request,
    svix_id: Annotated[str | None, Header()] = None,
    svix_timestamp: Annotated[str | None, Header()] = None,
    svix_signature: Annotated[str | None, Header()] = None,
) -> dict:
    body = await request.body()
    if settings.resend_webhook_secret and svix_signature:
        sig_input = f"{svix_id}.{svix_timestamp}.{body.decode()}".encode()
        secret = settings.resend_webhook_secret.split("_", 1)[-1]
        expected = hmac.new(secret.encode(), sig_input, hashlib.sha256).hexdigest()
        if not any(hmac.compare_digest(expected, s.split(",", 1)[-1]) for s in svix_signature.split(" ")):
            raise HTTPException(status_code=401, detail="bad signature")

    payload = json.loads(body)
    kind = payload.get("type", "")
    data = payload.get("data", {})
    resend_id = data.get("email_id") or data.get("id")

    with Session(engine) as s:
        send = s.exec(select(Send).where(Send.resend_message_id == resend_id)).first()
        if send:
            now = datetime.utcnow()
            if kind == "email.opened":
                send.opened_at = send.opened_at or now
            elif kind == "email.clicked":
                send.clicked_at = send.clicked_at or now
                url = data.get("click", {}).get("link", "")
                if url:
                    from lbo.agents.newsletter_agent import NewsletterAgent
                    NewsletterAgent().tag_interest_from_click(s, send.subscriber_id, url)
            elif kind in ("email.bounced", "email.complained"):
                send.bounced_at = now
                sub = s.get(Subscriber, send.subscriber_id)
                if sub:
                    sub.bounced = True
                    s.add(sub)
            s.add(send)
            s.add(SendEvent(send_id=send.id, kind=kind, payload=payload))
            s.commit()
    return {"ok": True}


# ─── Dashboard ──────────────────────────────────────────────────────────

@app.get("/api/summary")
def api_summary() -> dict:
    with Session(engine) as s:
        n_subs = s.exec(select(Subscriber)).all()
        n_camps = s.exec(select(Campaign)).all()
        n_gv = s.exec(select(Giveaway)).all()
        n_ad = s.exec(select(AdCampaign)).all()
        return {
            "subscribers": len(n_subs),
            "campaigns": len(n_camps),
            "giveaways": [
                {"name": g.campaign_id, "IR": g.invite_rate, "CR": g.conversion_rate, "VC": g.viral_coefficient}
                for g in n_gv
            ],
            "ad_campaigns": len(n_ad),
        }


# ─── Static site (mounted last so /api/* takes priority) ────────────────

if SITE_DIST.exists():
    app.mount("/", StaticFiles(directory=str(SITE_DIST), html=True), name="site")
else:
    @app.get("/")
    def root_noop() -> dict:
        return {
            "ok": True,
            "site_built": False,
            "hint": f"Build Astro site to populate {SITE_DIST}: `cd ../listbuilding-site && npm run build`",
        }
