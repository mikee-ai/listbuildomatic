#!/usr/bin/env bash
# Build the Astro site and start FastAPI on :8000.
# Used by the systemd unit and for local end-to-end testing.
set -euo pipefail

HERE=$(cd "$(dirname "$0")/.." && pwd)
SITE="$HERE/../listbuilding-site"

# 1. Build site
if [[ -d "$SITE" ]]; then
  echo "→ Building Astro site at $SITE"
  (cd "$SITE" && npm install --no-audit --no-fund >/dev/null && npm run build)
else
  echo "⚠  Astro site dir not found at $SITE — running API-only"
fi

# 2. Serve
echo "→ Starting FastAPI on http://127.0.0.1:8000"
exec "$HERE/.venv/bin/uvicorn" lbo.web.main:app --host 127.0.0.1 --port 8000
