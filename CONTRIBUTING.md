# Contributing to ListBuildOMatic

The agent system is free and MIT-licensed. Patches and ideas welcome — email
[mikee@mikee.ai](mailto:mikee@mikee.ai) with a diff or a description.

## Quick orientation

- `lbo/db/` — SQLModel schema
- `lbo/email/` — Resend client + Kit-style automation engine
- `lbo/content/` — lead-magnet factory + blog writer
- `lbo/browser/` — Browser-Use drivers per platform
- `lbo/agents/` — high-level agents that wrap the above
- `lbo/playbook/` — distilled workshop reference (RAG)
- `lbo/web/` — FastAPI dashboard + opt-in endpoint
- `lbo/cli.py` — `lbo` CLI

The course website lives in the sibling `listbuilding-site/` directory (Astro).

## Where help is wanted (low → high effort)

### Low

- Better error messages in `lbo doctor`.
- Snippets / templates for niches other than the default media-buyer demo.
- Translations of the playbook docs.
- Bug reports and reproductions for browser-driver flakiness on specific platforms.

### Medium

- A `KitClient` so users on Kit / ConvertKit can swap out Resend (
  `lbo/email/resend_client.py` is the contract — keep it small).
- A WordPress / Webflow publish driver in `lbo/content/cms_publisher.py`.
- Plain Playwright + stealth fallback when Browser-Use is overkill.
- Tests against fixture HTML for the SparkLoop / Paved / Jeeng drivers.

### High

- Wire the real Google Ads SDK calls in `lbo/api/google_ads.py`. See `lbo/agents/google_ads_agent.py` for the surface we expect. Issue #16.
- Implement an `AnthropicComputerUseDriver` as a fallback when Browser-Use gets stuck on canvas / captcha walls.
- Vector-DB-backed long-term memory for the orchestrator (Chroma is already a dep — wire it).

## Dev setup

```bash
# Download + unzip
mkdir -p ~/listbuildomatic && cd ~/listbuildomatic
curl -L -o listbuildomatic.zip https://listbuilding.mikee.ai/listbuildomatic.zip
unzip listbuildomatic.zip && mv listbuildomatic/* . && rmdir listbuildomatic && rm listbuildomatic.zip

uv venv --python 3.11
source .venv/bin/activate
uv pip install -e .
playwright install chromium
cp .env.example .env
lbo init-db
lbo doctor
python -m compileall -q lbo   # quick smoke test
```

## Style

- Python 3.11+, type hints, no `from __future__ import annotations` removal.
- Pydantic v2, SQLModel, FastAPI.
- 4-space indent. No black / ruff opinion enforced yet — match the surrounding code.
- One module = one concept. Don't over-abstract.

## Commit + PR

- Conventional commits welcome but not required (`fix:`, `feat:`, `docs:`).
- Small PRs are easier to review than big ones.
- For browser drivers, paste a recording or screenshot showing the flow worked end-to-end.

## Code of conduct

Be kind. Spam, abuse, or harassment gets you banned and your PRs closed.

Email: mikee@mikee.ai
