#!/usr/bin/env bash
# Deploys public/ to the Cloudflare Pages project.
# Usage: op run --env-file=.env.op -- ./deploy.sh [branch]
#   branch defaults to main (production). Any other name makes a preview
#   deployment at <branch>.devbookclub-org.pages.dev.
set -euo pipefail
cd "$(dirname "$0")"
: "${CLOUDFLARE_API_TOKEN:?Run via: op run --env-file=.env.op -- ./deploy.sh}"

WRANGLER_HIDE_BANNER=true npx -y wrangler@4 pages deploy public \
  --project-name=devbookclub-org \
  --branch="${1:-main}" \
  --commit-dirty=true
