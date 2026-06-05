"""HMAC-signed tokens for gating the agent ZIP download behind email opt-in.

Token format: `<subscriber_id>.<unix_ts>.<sig16>` where `sig16` is the first 16
hex chars of HMAC-SHA256(secret, "<id>.<ts>"). Tokens expire after
`download_token_max_age_days` (default 30).
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from pathlib import Path

from lbo.config import DATA, settings

_SECRET_FILE = DATA / "download-token-secret.txt"


def _get_secret() -> str:
    if settings.download_token_secret:
        return settings.download_token_secret
    if _SECRET_FILE.exists():
        return _SECRET_FILE.read_text().strip()
    # Generate on first call, persist so tokens survive restarts
    DATA.mkdir(parents=True, exist_ok=True)
    s = secrets.token_hex(32)
    _SECRET_FILE.write_text(s)
    _SECRET_FILE.chmod(0o600)
    return s


def make_token(subscriber_id: int) -> str:
    ts = int(time.time())
    payload = f"{subscriber_id}.{ts}"
    sig = hmac.new(_get_secret().encode(), payload.encode(), hashlib.sha256).hexdigest()[:16]
    return f"{payload}.{sig}"


def verify_token(token: str) -> int | None:
    try:
        sid_s, ts_s, sig = token.split(".")
        payload = f"{sid_s}.{ts_s}"
        expected = hmac.new(_get_secret().encode(), payload.encode(), hashlib.sha256).hexdigest()[:16]
        if not hmac.compare_digest(sig, expected):
            return None
        if int(time.time()) - int(ts_s) > settings.download_token_max_age_days * 86400:
            return None
        return int(sid_s)
    except Exception:
        return None
