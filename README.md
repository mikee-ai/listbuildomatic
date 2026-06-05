# ListBuildOMatic 🤖📨

**Free open-source AI agent that runs a complete OPM list-building playbook end-to-end.** It generates lead magnets, writes blog posts, runs an automated newsletter on Resend, launches viral giveaways, manages Google Ads, and acquires leads with other people's money — by driving a real Chrome browser the way you would.

- 🆓 MIT license. No upsells, no SaaS lock-in.
- 🏠 Runs locally. Bring your own API keys.
- 🖱️ Real browser, human-like clicks via [Browser-Use](https://github.com/browser-use/browser-use).
- 📚 [Free course teaching every move](https://listbuilding.mikee.ai/course/).

> Companion site: **<https://listbuilding.mikee.ai>** — the free course, the agent download, and an opt-in form that's literally driven by this very agent.

## What it does

| Workshop session | Agent module | What it automates |
|---|---|---|
| 1. World's Easiest Lead Magnet | `LeadMagnetAgent` | Perplexity deep-research → book-list PDF → branded SEO blog post with content-upgrade modal at 80% page depth |
| 2. Automated Newsletter | `NewsletterAgent` + `Automation` | Kit-style sequences / snippets / flag tags / liquid templating, rebuilt on Resend. Cycles, not funnels. |
|   | | 7-day welcome sequence: gift → backstory → common enemy → 3× content+soft-sell → O+B+U full pitch |
| 3. Viral List Growth | `GiveawayAgent` | SparkLoop giveaway launch + viral-coefficient watcher (alerts when IR × CR < 1) |
| 4. 10,000 Leads / Day | `GoogleAdsAgent` | GDN 5×3 keyword themes + 3-phase scaling (CPC → CPA → DCO smart display) + automation kill-rule |
| 5. OPM Acquisition | `OPMAgent` | SparkLoop Creator Network co-registration + Paved + Jeeng newsletter sponsorships |

Plus a FastAPI dashboard at `/api/summary`, a Resend webhook receiver that auto-tags subscribers by link-click, and an Astro static site that ships ready-to-deploy at `listbuilding-site/`.

## Stack

- **Brain:** Claude API — Opus 4.7 (plan), Sonnet 4.6 (act), Haiku 4.5 (extract). Prompt caching on by default.
- **Browser:** [Browser-Use](https://github.com/browser-use/browser-use) (Playwright + LLM reasoning, with persistent profiles per platform).
- **Email:** [Resend](https://resend.com) — full Kit-style automation reimplemented on top.
- **DB:** SQLite via SQLModel.
- **Web:** FastAPI (API + StaticFiles host for the Astro `dist/`).
- **Schedule:** APScheduler.
- **Vector RAG:** ChromaDB (used by the orchestrator to ground actions in the workshop playbook).
- **Site:** Astro 5 + Tailwind v4 (in sibling `listbuilding-site/` dir).
- **Deploy:** Cloudflare Tunnel + systemd. Zero-cost hosting.

## Quick start (15 minutes from download to first email)

```bash
# Download + unzip
mkdir -p ~/listbuildomatic && cd ~/listbuildomatic
curl -L -o listbuildomatic.zip https://listbuilding.mikee.ai/listbuildomatic.zip
unzip listbuildomatic.zip && mv listbuildomatic/* . && rmdir listbuildomatic && rm listbuildomatic.zip

uv venv --python 3.11           # or `python -m venv .venv`
source .venv/bin/activate
uv pip install -e .             # or `pip install -e .`
playwright install chromium

cp .env.example .env
# Fill in: ANTHROPIC_API_KEY, PERPLEXITY_API_KEY, RESEND_API_KEY,
#         RESEND_FROM_EMAIL, PRIMARY_DOMAIN, OPERATOR_EMAIL
# Plus, when you're ready to use them:
#         GOOGLE_ADS_*, SPARKLOOP_*, PAVED_*, JEENG_*

lbo init-db
lbo doctor                       # verifies every key resolves
```

Then subscribe yourself + fire the day-1 welcome email:

```python
from sqlmodel import Session
from lbo.db.session import engine
from lbo.email.welcome import seed_default_welcome
from lbo.agents import NewsletterAgent

with Session(engine) as s:
    seed_default_welcome(s)
    a = NewsletterAgent()
    sub = a.subscribe(s, email="you@yourdomain.com", first_name="You")
    a.enroll_welcome(s, sub.id)

# Send any due emails:
# $ lbo tick
```

Inbox check. 🎉

## What you'll need

Before any platform driver works:

| Service | What it's used for | Setup notes |
|---|---|---|
| Anthropic API key | The brain | [console.anthropic.com](https://console.anthropic.com/) |
| Perplexity API key | Deep research for lead magnets | [perplexity.ai](https://www.perplexity.ai/settings/api) |
| Resend API key + verified domain | Send email | SPF / DKIM / DMARC on the sender domain — otherwise everything goes to spam |
| Google Ads dev token + OAuth | The GDN campaigns | [ads.google.com](https://ads.google.com) → API Center; needs basic-access approval |
| SparkLoop login | Giveaways + Creator Network | [app.sparkloop.app](https://app.sparkloop.app) |
| X / Twitter login | AutoDM | regular account; agent runs through your browser session |
| Paved login | Newsletter sponsorships | [paved.com](https://paved.com) advertiser side |
| Jeeng login | Newsletter sponsorships | [jeeng.com](https://jeeng.com) advertiser side |

First-time logins for browser-driven services are interactive — run the driver in non-headless mode (default), complete login + any 2FA in the real Chrome window, and the session is stored in `~/.cache/lbo/<driver>/` for next time.

## Run the orchestrator

The top-level agent at `lbo.agents.Orchestrator` accepts natural language and dispatches:

```python
from sqlmodel import Session
from lbo.db.session import engine
from lbo.agents import Orchestrator

orchestrator = Orchestrator()
plan = orchestrator.plan(
    "launch a list-building campaign in advertising with $50 in Google Ads, "
    "a SparkLoop giveaway with $200 seed, and enable OPM creator-network"
)
print(plan.summary)
for step in plan.steps:
    print(" •", step["agent"], step["method"], step.get("args"))

with Session(engine) as s:
    results = orchestrator.execute(s, plan)
```

The orchestrator caches the playbook docs in `lbo/playbook/` as Claude system context, so every decision is grounded in the same reference material.

## Layout

```
listbuildomatic/
├── lbo/
│   ├── config.py          env + brand.yaml loader + Claude model picker
│   ├── db/                SQLModel schema (Subscriber, Tag, Sequence, Send, Giveaway, AdCampaign, …)
│   ├── llm/               Claude (w/ prompt caching) + Perplexity
│   ├── email/             Resend client + Kit-style automation engine
│   │   ├── resend_client.py     send-the-email wrapper w/ retries
│   │   ├── liquid.py            Kit-flavored {% if subscriber.tags contains "X" %} + default filter
│   │   ├── tags.py              interest / purchase / flag helpers
│   │   ├── automation.py        sequence engine — cycles, not funnels
│   │   └── welcome.py           seeds the 7-day O+B+U sequence
│   ├── content/           lead magnets, blog posts, modals, PDFs
│   ├── browser/           Browser-Use drivers — perplexity, sparkloop, twitter, google_ads, paved, jeeng
│   ├── agents/            high-level agents + orchestrator
│   ├── api/               Google Ads SDK wrapper (stubbed in v0.1 — see #16)
│   ├── web/               FastAPI: /api/subscribe, webhooks, summary, mounts the static site
│   ├── scheduler/         APScheduler jobs: sequence tick / giveaway watch / ads sync
│   ├── playbook/          distilled workshop reference (RAG ground truth)
│   └── cli.py             `lbo` CLI: init-db, doctor, tick
├── config/brand.yaml      niche + voice + offers config
├── deploy/                Cloudflare Tunnel + systemd units
├── scripts/               build-and-serve, ops helpers
└── pyproject.toml
```

Companion site:

```
listbuilding-site/
├── astro.config.mjs
├── src/
│   ├── content/lessons/         the free course (markdown)
│   ├── layouts/                 Base + Lesson
│   ├── components/              Hero, OptInForm, CourseOutline, GitHubCard
│   └── pages/                   index, course, download, support, course/[...slug]
└── public/favicon.svg
```

## Self-host listbuilding.mikee.ai

The site is served by FastAPI's StaticFiles mount, and Cloudflare Tunnel routes `listbuilding.mikee.ai → localhost:8000`. One-time setup:

```bash
bash deploy/setup-tunnel.sh
```

That logs in to Cloudflare, creates the tunnel, writes the config, and routes DNS. Then for always-on:

```bash
sudo cp deploy/listbuildomatic.service /etc/systemd/system/
sudo cp deploy/cloudflared-listbuilding.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now listbuildomatic cloudflared-listbuilding
```

## Honest gaps (v0.1)

These are real, and `lbo doctor` warns about them where applicable:

1. **Google Ads SDK calls are stubbed.** The phase 1 / 2 / 3 surface returns placeholder campaign IDs. The browser-driven parts (kill rule, DCO wizard) work. Email [mikee@mikee.ai](mailto:mikee@mikee.ai) when you wire the real SDK calls.
2. **Browser drivers haven't been hardened against every UI change.** Browser-Use copes with most layout drift but flaky days happen. Run in non-headless and watch the first time.
3. **No Kit driver yet.** Resend is the only ESP; the contract is small (one `send()` method) so a `KitClient` is a half-day PR.
4. **CMS publish step is manual.** Blog posts get saved to the DB but pushing them to Webflow / WordPress is a TODO. Markdown → human paste works for now.

Suggestions and patches welcome — email [mikee@mikee.ai](mailto:mikee@mikee.ai) or read [CONTRIBUTING.md](CONTRIBUTING.md).

## Free course

Every move the agent makes is taught in plain English at **<https://listbuilding.mikee.ai/course/>** — 7 lessons covering all 5 workshop sessions plus a bonus. Read them even if you're going to operate by hand.

## License

MIT. Use it for anything — clients, products, services. No royalty.

## Credits

- Browser automation by [Browser-Use](https://github.com/browser-use/browser-use).
- Email by [Resend](https://resend.com).
- Site by [Astro](https://astro.build).
- LLM brain by [Anthropic Claude](https://anthropic.com).

Mikee Shattuk · [mikee@mikee.ai](mailto:mikee@mikee.ai)
