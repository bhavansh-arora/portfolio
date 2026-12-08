#!/usr/bin/env bash
# Run ON THE SERVER to publish the latest main:  bash /opt/portfolio/deploy/server-deploy.sh
# Pulls the site, refreshes the codebunny blocks in the shared Caddyfile, validates, reloads.
# If Caddy rejects the config, the old config AND the old site files are restored automatically.
set -euo pipefail
SITE=/opt/portfolio
CADDYFILE=/opt/crm/Caddyfile
CONTAINER=crm-caddy-1
G="git -c safe.directory=$SITE -C $SITE"

OLD=$($G rev-parse HEAD)
cp "$CADDYFILE" "$CADDYFILE.predeploy"

rollback() {
  echo "!! Caddy rejected the new config. Restoring the previous config and site..."
  cat "$CADDYFILE.predeploy" > "$CADDYFILE"   # in place, so the container sees it
  $G reset -q --hard "$OLD"
  docker exec "$CONTAINER" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile || true
  echo "Rolled back to $($G log --oneline -1). Nothing else changed."
  exit 1
}

$G pull --ff-only
python3 "$SITE/deploy/update-caddy.py" "$CADDYFILE"
docker exec "$CONTAINER" caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile || rollback
docker exec "$CONTAINER" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile || rollback
echo
echo "Deployed: $($G log --oneline -1)"
