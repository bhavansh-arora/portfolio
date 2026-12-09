#!/usr/bin/env bash
# Deploy from your own computer:  DEPLOY_HOST=root@45.195.129.15 ./deploy/deploy.sh
# Logs in to the server and publishes the latest main (deploy/server-deploy.sh), which also pings IndexNow.
set -euo pipefail
: "${DEPLOY_HOST:?Set DEPLOY_HOST, e.g. DEPLOY_HOST=root@45.195.129.15}"
cd "$(dirname "$0")/.."
ssh "$DEPLOY_HOST" 'bash /opt/portfolio/deploy/server-deploy.sh'

# The server script pings IndexNow itself after publishing.
