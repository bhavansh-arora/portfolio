#!/usr/bin/env bash
# Deploy from your own computer:  DEPLOY_HOST=root@45.195.129.15 ./deploy/deploy.sh
# Logs in to the server, publishes the latest main (deploy/server-deploy.sh), then pings IndexNow.
set -euo pipefail
: "${DEPLOY_HOST:?Set DEPLOY_HOST, e.g. DEPLOY_HOST=root@45.195.129.15}"
cd "$(dirname "$0")/.."
ssh "$DEPLOY_HOST" 'bash /opt/portfolio/deploy/server-deploy.sh'

# Tell Bing / Yandex / Seznam / Naver about every URL right away (IndexNow).
KEY=$(python3 -c "import sys;sys.path.insert(0,'tools');from content import SITE;print(SITE['indexnow_key'])")
URLS=$(python3 -c "import re;print(','.join('\"'+u+'\"' for u in re.findall(r'<loc>(.*?)</loc>',open('public/sitemap.xml').read())))")
curl -s -o /dev/null -w "IndexNow ping: HTTP %{http_code}\n" -X POST https://api.indexnow.org/indexnow \
  -H "Content-Type: application/json; charset=utf-8" \
  -d "{\"host\":\"www.codebunny.net\",\"key\":\"$KEY\",\"keyLocation\":\"https://www.codebunny.net/$KEY.txt\",\"urlList\":[$URLS]}"
