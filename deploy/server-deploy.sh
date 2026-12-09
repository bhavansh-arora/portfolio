#!/usr/bin/env bash
# Run ON THE SERVER to publish the latest main:  bash /opt/portfolio/deploy/server-deploy.sh
#
# 1. Pulls main into /opt/portfolio (served by Caddy at /srv/portfolio/public).
# 2. Reads the config Caddy is ACTUALLY using (inside the crm-caddy-1 container), swaps only
#    the codebunny blocks, writes it back into the container, validates and reloads.
#    (The container's single-file mount of /opt/crm/Caddyfile had drifted from the host file
#    once, so the container copy is treated as the source of truth.)
# 3. Keeps /opt/crm/Caddyfile identical to what Caddy runs (backup kept), so a future
#    container restart can't bring back an old config.
# If Caddy rejects anything, the previous config and site files are restored automatically.
set -euo pipefail
SITE=/opt/portfolio
HOST_CADDYFILE=/opt/crm/Caddyfile
CONTAINER=crm-caddy-1
G="git -c safe.directory=$SITE -C $SITE"
WORK=$(mktemp -d)
LIVE="$WORK/Caddyfile.live"
PREV="$WORK/Caddyfile.previous"

docker exec "$CONTAINER" cat /etc/caddy/Caddyfile > "$LIVE"
cp "$LIVE" "$PREV"
OLD=$($G rev-parse HEAD)

rollback() {
  echo "!! Caddy rejected the new config. Restoring the previous config and site..."
  docker exec -i "$CONTAINER" sh -c 'cat > /etc/caddy/Caddyfile' < "$PREV"
  $G reset -q --hard "$OLD"
  docker exec "$CONTAINER" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile || true
  echo "Rolled back to $($G log --oneline -1). Nothing else changed."
  exit 1
}

$G pull --ff-only
python3 "$SITE/deploy/update-caddy.py" "$LIVE"
docker exec -i "$CONTAINER" sh -c 'cat > /etc/caddy/Caddyfile' < "$LIVE"
docker exec "$CONTAINER" caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile || rollback
docker exec "$CONTAINER" caddy reload --config /etc/caddy/Caddyfile --adapter caddyfile || rollback

# keep the host copy in step with what Caddy runs (in place, backup first)
if ! cmp -s "$LIVE" "$HOST_CADDYFILE"; then
  cp "$HOST_CADDYFILE" "$HOST_CADDYFILE.bak-$(date +%Y%m%d-%H%M%S)"
  cat "$LIVE" > "$HOST_CADDYFILE"
  echo "Synced $HOST_CADDYFILE with the running config (backup kept)."
fi
echo
echo "Deployed: $($G log --oneline -1)"

# Tell IndexNow engines (Bing, Yandex, Seznam, Naver) about every URL so new and changed pages get crawled fast.
# Bing's index also feeds ChatGPT search, Copilot and DuckDuckGo. A failed ping never fails the deploy.
KEY=$(cd "$SITE/tools" && python3 -c "from content import SITE;print(SITE['indexnow_key'])")
HOSTNAME_=$(cd "$SITE/tools" && python3 -c "from content import SITE;print(SITE['base'].split('//')[1])")
python3 - "$SITE/public/sitemap.xml" "$KEY" "$HOSTNAME_" > "$WORK/indexnow.json" <<'PY'
import json, re, sys
urls = re.findall(r"<loc>(.*?)</loc>", open(sys.argv[1]).read())
print(json.dumps({"host": sys.argv[3], "key": sys.argv[2], "keyLocation": f"https://{sys.argv[3]}/{sys.argv[2]}.txt", "urlList": urls}))
PY
curl -s -o /dev/null -w "IndexNow ping: HTTP %{http_code}\n" -X POST https://api.indexnow.org/indexnow \
  -H "Content-Type: application/json; charset=utf-8" --data @"$WORK/indexnow.json" || echo "IndexNow ping skipped (network)"
