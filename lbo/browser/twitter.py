"""Browser driver for Twitter / X — runs the "AutoDM" lead-magnet play.

The script:
  1) Post a tweet teasing the lead magnet
  2) Watch comments for a configurable trigger phrase ("me", "yes", "send")
  3) DM the link to each commenter

Twitter has a paid v2 API but it's expensive and rate-limited. Browser-Use
through a real session is more reliable for small operators.
"""

from __future__ import annotations

from textwrap import dedent

from lbo.browser.base import BrowserDriver, RunResult


class TwitterDriver(BrowserDriver):
    name = "twitter"

    def post_lead_magnet_tease(self, tweet_text: str, magnet_name: str) -> RunResult:
        task = dedent(f"""\
            Open https://x.com/home. If not logged in, stop and ask the user
            to log in once (we'll remember the session).

            Compose a new tweet with this exact text:
            ---
            {tweet_text}
            ---

            Publish it. After publishing, capture the URL of the published tweet
            and return it. We'll use this URL to seed an AutoDM campaign for
            "{magnet_name}".
        """).strip()
        return self.run(task, max_steps=20)

    def reply_dm_commenters(
        self,
        tweet_url: str,
        magnet_link: str,
        *,
        trigger_phrases: tuple[str, ...] = ("me", "yes", "send", "drop it"),
        max_replies: int = 50,
    ) -> RunResult:
        triggers = ", ".join(repr(t) for t in trigger_phrases)
        task = dedent(f"""\
            Open this tweet: {tweet_url}

            Scroll through the replies. For each unique commenter whose reply
            contains any of these trigger phrases (case-insensitive): {triggers},
            send them a direct message with this body:
            ---
            Hey! Here's the link you asked about: {magnet_link}

            (sent by ListBuildOMatic on behalf of the account owner)
            ---

            Skip anyone already DM'd in this session.
            Stop after {max_replies} DMs.
            Return a JSON array of usernames you DM'd.
        """).strip()
        return self.run(task, max_steps=80)
