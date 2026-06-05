# Playbook 02 — Automated Newsletter

## Stories operators tell themselves to stay on the broadcast hamster wheel

1. *I don't have time to write a weekly newsletter.*
2. *Automating it would kill the personality and freshness.*

Both wrong. Automation trades one rough week of setup for years of hands-off output.

## The freshness trap

Reader doesn't care if content was written today. They care that it still works. Netflix's most-watched shows aren't from this year. Google's top organic result for "business ideas" is often months old. Old content is fine when you can demonstrate it still delivers.

## Funnels vs cycles

| Funnel | Cycle |
|---|---|
| Lead → launch sequence → dead end | Lead → emails (always going) → pitches (every week) → sales (every week) ⤴ loop |
| Subscribers abandoned at the bottom | Subscribers perpetually nurtured and re-pitched |

Practical pattern: front door of the business is *email subscription*. Every ad, every SEO ranking, every OPM channel drives to opt-in first; the cycle pitches them later.

## Three primitives

```
LEAD MAGNET → MESSAGE SEQUENCE → FLAG TAGS (side sequences)
                 ↑       ↑       ↑
              snippet snippet snippet
```

### 1. The sequence

Re-entrant series of emails. In Kit, set "999 days after" on the last email so subscribers never exit (3-year buffer to backfill). In ListBuildOMatic, set `is_cycle=True` — engine loops back to position 1.

Load ≥12 weeks at launch. Add 1–2 emails/week. Prune the worst-performer monthly. Within a year, the cycle holds only winners.

### 2. Snippets — the freshness window

Reusable block embedded via `{{snippet:slug}}`. Edit centrally → all emails containing it pick up new copy on the next send.

Practical snippets:
- `workshop_of_the_month` — headline + description + link, refreshed monthly
- `this_week_in_industry` — weekly link roundup, generated via deep research
- `super_signature` — bio + recurring offer at the bottom of each email
- `live_call_promo` — recurring weekly call promo

### 3. Flag tags — side sequences

Three kinds:

| Kind | Used for | Example |
|---|---|---|
| INTEREST | Topic segmentation by link clicks | `INTEREST - Client Getting` |
| PURCHASE | What they've bought | `PURCHASE - Academy` |
| FLAG | Moving subscribers between sequences | `FLAG - Welcome Complete` |

Flag tags pull a subscriber off the main highway into a side sequence (often a focused sales sequence) and return them when done.

Use case: subscriber on email 53 of the cycle clicks an agency-program link → flag fires → moves them into a 5-email agency-sales sequence → completion flag fires → returns to position 54 of main cycle.

## Liquid templating

Most modern ESPs use Shopify Liquid. Two everyday patterns:

```liquid
Hey {{subscriber.first_name | default: "friend"}},

{% if subscriber.tags contains "INTEREST - Client Getting" %}
  Need more clients? Try → Pilot Agency
{% else %}
  Need more profitable ads? Try → Pilot Academy
{% endif %}
```

ListBuildOMatic implements the same syntax on Jinja2 (see `lbo.email.liquid`). The `default` filter is applied with `boolean=true` so empty strings also trigger the default (matching Kit's behavior, not vanilla Jinja's).

## Broadcasts vs sequences

| Tool | When |
|---|---|
| Broadcast | Announcements, reminders, corrections, special-delivery one-offs |
| Sequence | Onboarding, nurturing, upselling — anything new subscribers should see in the same order regardless of join date |

## Optimization cadence

Monthly: review open rates of every email, prune the worst, replace with a candidate. Year over year the cycle becomes nothing but winners.

## ListBuildOMatic ↔ Kit mapping

| Kit feature | ListBuildOMatic equivalent |
|---|---|
| Sequence (with 999-day trap) | `Sequence` row; `is_cycle=True` loops back to position 1 |
| Snippet | `Snippet` row + `{{snippet:slug}}` token |
| Interest / purchase / flag tag | `TagKind.interest / purchase / flag` |
| Visual-automation trigger | `Automation.enroll(session, subscriber_id, sequence_slug)` |
| Liquid templating | `lbo.email.liquid.render_liquid()` |
| Broadcast | `Broadcast` row, sent via APScheduler at `scheduled_at` |
| Send-time scheduling | `default_send_hour=19` (7pm) per env |
| Delivery webhook | `/api/webhooks/resend` records open / click / bounce → updates `Send` + applies INTEREST tag by click URL |
