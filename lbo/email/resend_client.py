"""Thin Resend API wrapper.

Resend = transactional/marketing SMTP API. It does NOT have visual automation,
subscriber DB, sequence engine, snippets, tagging, or liquid templating.

We build all of that ourselves in lbo.email.automation; this module is just
the send-the-email layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import resend
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from lbo.config import settings


@dataclass
class SendResult:
    message_id: str
    raw: dict[str, Any]


class ResendClient:
    def __init__(self, api_key: str | None = None) -> None:
        resend.api_key = api_key or settings.resend_api_key
        self.from_email = settings.resend_from_email
        self.reply_to = settings.resend_reply_to or None

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=1, max=30),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def send(
        self,
        *,
        to: str | list[str],
        subject: str,
        html: str,
        text: str | None = None,
        tags: list[dict[str, str]] | None = None,
        headers: dict[str, str] | None = None,
    ) -> SendResult:
        params: dict[str, Any] = {
            "from": self.from_email,
            "to": [to] if isinstance(to, str) else to,
            "subject": subject,
            "html": html,
        }
        if text:
            params["text"] = text
        if self.reply_to:
            params["reply_to"] = self.reply_to
        if tags:
            params["tags"] = tags
        if headers:
            params["headers"] = headers

        raw = resend.Emails.send(params)
        msg_id = raw.get("id", "") if isinstance(raw, dict) else ""
        return SendResult(message_id=msg_id, raw=raw if isinstance(raw, dict) else {"raw": raw})

    def get(self, message_id: str) -> dict[str, Any]:
        return resend.Emails.get(message_id)


resend_client = ResendClient()
