#!/usr/bin/env bash
# Set up the Cloudflare Tunnel for listbuilding.mikee.ai.
#
# Run me once (interactively). Steps:
#   1. Authenticate cloudflared against your Cloudflare account.
#   2. Create the tunnel.
#   3. Render config.yml with the real tunnel id.
#   4. Create the DNS CNAME (listbuilding.mikee.ai → <tunnel>.cfargotunnel.com).
#   5. Print the systemd-enable instructions.
set -euo pipefail

TUNNEL_NAME=${TUNNEL_NAME:-listbuilding-mikee-ai}
HOSTNAME=${HOSTNAME:-listbuilding.mikee.ai}
HERE=$(cd "$(dirname "$0")" && pwd)

if ! command -v cloudflared >/dev/null 2>&1; then
  echo "cloudflared not installed. Install: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/install-and-setup/installation/" >&2
  exit 1
fi

# 1. Login (creates ~/.cloudflared/cert.pem). Skips if already logged in.
if [[ ! -f "$HOME/.cloudflared/cert.pem" ]]; then
  echo "→ Logging in to Cloudflare. A browser window will open."
  cloudflared tunnel login
fi

# 2. Create tunnel (idempotent — skips if exists)
if ! cloudflared tunnel list | grep -q "$TUNNEL_NAME"; then
  echo "→ Creating tunnel $TUNNEL_NAME"
  cloudflared tunnel create "$TUNNEL_NAME"
else
  echo "→ Tunnel $TUNNEL_NAME already exists"
fi

# 3. Render config
TUNNEL_ID=$(cloudflared tunnel list -o json | python3 -c "
import json, sys
data = json.load(sys.stdin)
for t in data:
    if t['name'] == '$TUNNEL_NAME':
        print(t['id'])
        break
")
echo "→ Tunnel ID: $TUNNEL_ID"

CONFIG_OUT="$HOME/.cloudflared/config.yml"
sed -e "s|REPLACE_WITH_TUNNEL_ID|$TUNNEL_ID|g" \
    "$HERE/cloudflared.config.yml" > "$CONFIG_OUT"
echo "→ Wrote $CONFIG_OUT"

# 4. Create DNS route
echo "→ Routing $HOSTNAME → $TUNNEL_NAME"
cloudflared tunnel route dns "$TUNNEL_NAME" "$HOSTNAME" || true

# 5. Print next steps
cat <<EOF

✓ Tunnel set up.

Test:
  cloudflared tunnel run "$TUNNEL_NAME"
  (in another shell) lbo serve              # starts FastAPI on :8000
  open https://$HOSTNAME

For always-on (systemd):
  sudo cp $HERE/listbuildomatic.service /etc/systemd/system/
  sudo cp $HERE/cloudflared-listbuilding.service /etc/systemd/system/
  sudo systemctl daemon-reload
  sudo systemctl enable --now listbuildomatic cloudflared-listbuilding
EOF
