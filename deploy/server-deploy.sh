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

# Lead receiver for the contact forms (deploy/leads.py), in its own small container on Caddy's network.
# Leads + mail settings live in /opt/portfolio-leads (outside the repo, survives redeploys).
# A problem here is reported but never blocks the site deploy.
start_leads() {
  local dir=/opt/portfolio-leads net
  mkdir -p "$dir" && chmod 700 "$dir"
  net=$(docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{println $k}}{{end}}' "$CONTAINER" | grep -v '^$' | head -1)
  if [ -z "$net" ] || [ "$net" = "bridge" ] || [ "$net" = "host" ]; then
    net=codebunny
    docker network inspect "$net" >/dev/null 2>&1 || docker network create "$net" >/dev/null
    docker network connect "$net" "$CONTAINER" 2>/dev/null || true
  fi
  docker rm -f cb-leads >/dev/null 2>&1 || true
  docker run -d --name cb-leads --restart unless-stopped --network "$net" --memory 128m \
    -v "$SITE/deploy:/app:ro" -v "$dir:/data" python:3.12-alpine python -u /app/leads.py >/dev/null
  sleep 2
  docker exec cb-leads wget -qO- http://127.0.0.1:8787/ >/dev/null && echo "Lead receiver running (cb-leads on network $net)."
  [ -f "$dir/smtp.env" ] || echo "NOTE: leads are being saved, but no mail settings yet. Create $dir/smtp.env (see README) to get them by email."
}
start_leads || echo "!! Lead receiver did not start; the site still deployed. Check: docker logs cb-leads"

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
