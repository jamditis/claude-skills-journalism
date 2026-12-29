#!/usr/bin/env bash
# Publish a visual-explainer page with the Vercel CLI, without an account.
# Usage: share.sh <html-file>
# The CLI prints a public URL, a claim URL, and the expiry time.

set -euo pipefail

HTML_FILE="${1:-}"
if [ -z "$HTML_FILE" ] || [ ! -f "$HTML_FILE" ]; then
    echo "Usage: $0 <html-file>" >&2
    exit 1
fi
if ! command -v vercel >/dev/null 2>&1; then
    echo "The Vercel CLI is not installed. Install it with: npm install -g vercel" >&2
    exit 1
fi

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

# Upload the page and only the vendor files that it loads.
cp "$HTML_FILE" "$STAGE/index.html"
SOURCE_DIR="$(dirname "$HTML_FILE")"
{ grep -oE '(\./)?vendor/[A-Za-z0-9._-]+' "$HTML_FILE" || true; } | sed 's#^\./##' | sort -u |
while IFS= read -r asset; do
    if [ ! -f "$SOURCE_DIR/$asset" ]; then
        echo "The page loads $asset, but that file is not beside it." >&2
        exit 1
    fi
    mkdir -p "$STAGE/vendor"
    cp "$SOURCE_DIR/$asset" "$STAGE/$asset"
done

cd "$STAGE"
vercel deploy --temporary
