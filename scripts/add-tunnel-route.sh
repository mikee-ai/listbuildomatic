#!/usr/bin/env bash
# Add listbuilding.mikee.ai → http://localhost:8000 as a public hostname on the
# existing Cloudflare Tunnel, via the Cloudflare API.
#
# Requires CLOUDFLARE_API_TOKEN with these permissions (zone-scoped to mikee.ai):
#   • Account → Cloudflare Tunnel → Edit
#   • Zone   → DNS                → Edit
# Create one at: dash.cloudflare.com → My Profile → API Tokens
set -euo pipefail

: "${CLOUDFLARE_API_TOKEN:?Set CLOUDFLARE_API_TOKEN first}"
ACCOUNT_ID="8f6601044146b89997df52e1978538cb"   # mikee's account
TUNNEL_ID="28075bbd-ab76-4ec2-8b15-f0c1128b7cf2" # existing remote-managed tunnel
HOSTNAME="listbuilding.mikee.ai"
SERVICE="http://localhost:8000"

CF() {
  curl -fsS -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
       -H "Content-Type: application/json" "$@"
}

echo "→ Fetching mikee.ai zone id"
ZONE_ID=$(CF "https://api.cloudflare.com/client/v4/zones?name=mikee.ai" \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['result'][0]['id'])")
echo "  zone: $ZONE_ID"

echo "→ Fetching tunnel CNAME target"
CNAME_TARGET="${TUNNEL_ID}.cfargotunnel.com"
echo "  $HOSTNAME → $CNAME_TARGET"

echo "→ Adding proxied DNS CNAME (idempotent: replaces if exists)"
EXISTING=$(CF "https://api.cloudflare.com/client/v4/zones/${ZONE_ID}/dns_records?name=${HOSTNAME}" \
  | python3 -c "import json,sys; r=json.load(sys.stdin)['result']; print(r[0]['id'] if r else '')")
if [ -n "$EXISTING" ]; then
  CF -X PUT "https://api.cloudflare.com/client/v4/zones/${ZONE_ID}/dns_records/${EXISTING}" \
     --data "{\"type\":\"CNAME\",\"name\":\"${HOSTNAME}\",\"content\":\"${CNAME_TARGET}\",\"proxied\":true,\"ttl\":1}" >/dev/null
  echo "  updated existing record"
else
  CF -X POST "https://api.cloudflare.com/client/v4/zones/${ZONE_ID}/dns_records" \
     --data "{\"type\":\"CNAME\",\"name\":\"${HOSTNAME}\",\"content\":\"${CNAME_TARGET}\",\"proxied\":true,\"ttl\":1}" >/dev/null
  echo "  created"
fi

echo "→ Reading current tunnel config"
CFG=$(CF "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}/configurations")

echo "→ Appending listbuilding.mikee.ai ingress (idempotent)"
NEW_CFG=$(echo "$CFG" | python3 - <<EOF
import json, sys
data = json.load(sys.stdin)
cfg = data.get('result') or {}
inner = cfg.get('config') or {}
ingress = inner.get('ingress') or [{'service': 'http_status:404'}]

# Strip any existing rule for our hostname
ingress = [r for r in ingress if r.get('hostname') != "$HOSTNAME"]
# Insert our rule before the catch-all (which must always be last)
catchall = ingress.pop()
ingress.append({"hostname": "$HOSTNAME", "service": "$SERVICE"})
ingress.append(catchall)

inner['ingress'] = ingress
print(json.dumps({'config': inner}))
EOF
)

CF -X PUT "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}/configurations" \
   --data "$NEW_CFG" >/dev/null
echo "  tunnel config updated"

echo ""
echo "✓ Done. Give DNS ~30s, then:"
echo "  curl -s https://${HOSTNAME}/api/health"
