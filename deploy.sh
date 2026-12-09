#!/usr/bin/env bash
# Publish site/ to the Cloudflare Pages project that serves https://akasaquantlabs.com.
# Direct upload (no Git integration): needs CLOUDFLARE_API_TOKEN with Pages Edit on the
# account, and CLOUDFLARE_ACCOUNT_ID. Pass --preview to deploy to a preview URL instead.
set -euo pipefail
cd "$(dirname "$0")"
branch=main
[[ "${1:-}" == "--preview" ]] && branch="preview-$(git rev-parse --short HEAD)"
exec npx --yes wrangler@4.86.0 pages deploy site --project-name aql-site --branch "$branch"
