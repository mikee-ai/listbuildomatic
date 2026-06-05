"""The 7-day welcome sequence — generates default content and seeds the DB.

Pattern: Gift → Backstory → Common enemy → 3× content + soft sell →
Full pitch with Offer + Bonus + Urgency.

The defaults are written in a generic voice; the brand-aware agent can
re-render them through Claude using `brand.yaml` so they pick up your
voice, audience, and offers.

The day-1 email's download link is filled in via Liquid: subscriber.attrs
contains a `download_url` key set at subscribe time by `_do_subscribe()`
in `lbo.web.main`. Falls back to the site URL when missing.
"""

from __future__ import annotations

from textwrap import dedent

from sqlmodel import Session, select

from lbo.config import brand
from lbo.db import Sequence, SequenceEmail


WELCOME_SLUG = "welcome-7day"

# Used inside day-1 body — full URL so links work in email clients
_PUBLIC_BASE = "https://listbuilding.mikee.ai"


def default_emails(b=None) -> list[dict]:
    b = b or brand
    academy = next((o for o in b.offers if o["id"] == "academy"), b.offers[0])
    agency = next((o for o in b.offers if o["id"] == "agency"), b.offers[-1])
    enemy = b.common_enemies[0] if b.common_enemies else "the real-time grind"

    return [
        dict(
            position=1,
            delay_hours=0,
            role="gift",
            subject="Your agent + free course is ready, {{subscriber.first_name | default: 'friend'}}",
            preview="Direct download link inside + 6 more gifts on the way",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Here's your one-click download:

                **[⬇ Download listbuildomatic.zip]({_PUBLIC_BASE}{{{{subscriber.attrs.download_url | default: '/' }}}})**

                Unzip it, then in a terminal:

                ```
                cd listbuildomatic
                uv venv --python 3.11 && source .venv/bin/activate
                uv pip install -e . && playwright install chromium
                cp .env.example .env   # fill in keys
                lbo init-db && lbo doctor
                ```

                (Want Claude to do all this for you? The paste-once prompt is at
                {_PUBLIC_BASE}/download/#claude)

                Over the next 7 days I'm going to send more free stuff — swipe
                files, prompts, case studies. Worth checking back daily.

                Talk soon,
                Your friend at {b.name}

                P.S. Want more profitable ads? **[{academy["name"]}]({academy["url"]})**.
            """),
        ),
        dict(
            position=2,
            delay_hours=24,
            role="backstory",
            subject="The dumbest mistake I made in my first year buying ads",
            preview="A short story about an expensive lesson",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Before {b.name} was a real thing, I burned through my first ad budget
                in eleven days. I had no list, no follow-up, no welcome sequence —
                just a sales page and a credit card. Every visitor I paid for, I
                lost forever.

                The fix wasn't more traffic. It was building a *front door* to my
                business: an email list with a sequence that does the selling
                whether I show up or not. That's the system I'm walking you through.

                Tomorrow I'll introduce you to the enemy that keeps almost every
                list-builder I know stuck. You'll recognize it.

                Talk soon,
                Your friend at {b.name}
            """),
        ),
        dict(
            position=3,
            delay_hours=24,
            role="common-enemy",
            subject=f"The real enemy isn't your list size — it's {enemy.split(' (')[0].lower()}",
            preview="A common enemy you and I can agree on",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Real talk — every entrepreneur I know who burned out had the same
                enemy. Wasn't their offer. Wasn't their list. Wasn't their copy.

                It was: **{enemy}**.

                You and I are on the same team here. The fix is *cycles, not funnels*.
                Stop building dead-end sequences that abandon your subscribers after
                a few emails. Build a cycle that nurtures forever.

                More on that tomorrow.

                Your friend at {b.name}
            """),
        ),
        dict(
            position=4,
            delay_hours=24,
            role="content-soft-sell",
            subject="The 80% rule (where to put your opt-in)",
            preview="Form placement decides your conversion rate",
            cta_offer_id=academy["id"],
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                One thing that boosted my conversions overnight: I moved my opt-in
                form to **80% down the page** instead of at the very bottom or top.

                Why? Readers near the bottom are excited and trust you.
                Readers at the top haven't earned the right to opt in yet.

                Try it on your best blog post this week and watch the rate move.

                Your friend at {b.name}

                P.S. If you want more profitable ads, **[{academy["name"]}]({academy["url"]})** is for you.
            """),
        ),
        dict(
            position=5,
            delay_hours=24,
            role="content-soft-sell",
            subject="\"Oops, you need to be a subscriber first\"",
            preview="Why this CTA outperforms \"Enter your email\"",
            cta_offer_id=academy["id"],
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                One of my favorite tricks: when someone clicks "Download Now",
                pop up a box that says **"Oops, you need to be a subscriber first."**

                The subconscious tension does the work. They came for the thing;
                now they need closure. Subscriber rate goes up. Tested across
                dozens of pages.

                Your friend at {b.name}

                P.S. Want my full landing page swipe? It's inside **[{academy["name"]}]({academy["url"]})**.
            """),
        ),
        dict(
            position=6,
            delay_hours=24,
            role="content-soft-sell",
            subject="Want more clients or more profitable ads?",
            preview="Two paths — pick yours",
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                {{% if subscriber.tags contains "INTEREST - Client Getting" %}}
                I noticed you've been clicking the agency-growth stuff —
                you'll love **[{agency["name"]}]({agency["url"]})**.
                {{% else %}}
                If you need more profitable ads, you'll love
                **[{academy["name"]}]({academy["url"]})**.
                {{% endif %}}

                Your friend at {b.name}
            """),
        ),
        dict(
            position=7,
            delay_hours=24,
            role="full-pitch",
            subject="Last call — 7 days of gifts, now here's the offer",
            preview="Offer + Bonus + Urgency",
            cta_offer_id=academy["id"],
            body_md=dedent(f"""\
                Hey {{{{subscriber.first_name | default: "friend"}}}},

                Seven days of free stuff. Now — the offer.

                **[{academy["name"]}]({academy["url"]})** — {academy["blurb"]}

                **Bonus** (this week only): I'll personally review the first 30
                seconds of one of your ads and send you a Loom with 3 fixes.

                **Urgency:** The bonus closes Friday 11:59pm ET. After that the
                door's still open but the bonus is gone.

                If you've been enjoying these emails, you'll love what's inside.

                Your friend at {b.name}
            """),
        ),
    ]


def seed_default_welcome(session: Session) -> Sequence:
    seq = session.exec(select(Sequence).where(Sequence.slug == WELCOME_SLUG)).first()
    if seq:
        return seq
    seq = Sequence(
        slug=WELCOME_SLUG,
        name="7-day welcome (O+B+U pattern)",
        description="Gift → Backstory → Common enemy → 3× content+soft sell → Full pitch (O+B+U)",
        is_cycle=False,
    )
    session.add(seq)
    session.commit()
    session.refresh(seq)

    for ed in default_emails():
        session.add(SequenceEmail(sequence_id=seq.id, **ed))
    session.commit()
    return seq
