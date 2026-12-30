#!/usr/bin/env bash
# Run INSIDE the Sprite, from the postmark-sprite/ folder.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== tests =="
python3 -m unittest discover -s tests
echo "== connector =="
if ! command -v sprite-env >/dev/null 2>&1; then
  echo "sprite-env not found; are you inside the Sprite?"
  exit 1
fi
FOUND="$(sprite-env connectors find github)" || {
  echo "No granted GitHub connector found for this Sprite."
  echo "In the Fly dashboard: organization > Connectors > GitHub > grant this Sprite, then re-run."
  exit 1
}
echo "$FOUND"
GATEWAY="$(printf '%s\n' "$FOUND" | grep -Eo 'https?://[^[:space:]]+/gateway/github/[^[:space:]/]+' | head -n 1 || true)"
if [ -z "$GATEWAY" ]; then
  echo "Connector found but no gateway base URL in its output; cannot register honestly."
  exit 1
fi
REPO="${POSTMARK_GITHUB_REPO:-roxy4798/postmark}"
echo "== service =="
echo "Register Lusi as the http service on 8080 with the gateway base set."
sprite-env services create http --port 8080 \
  --cwd "$PWD/app" \
  --env "PORT=8080" \
  --env "POSTMARK_STATE=$HOME/postmark-state.json" \
  --env "SPRITES_GATEWAY_BASE=$GATEWAY" \
  --env "POSTMARK_GITHUB_REPO=$REPO" \
  -- python3 server.py || \
sprite-env service register http --port 8080 --cwd "$PWD/app" \
  --env "PORT=8080" \
  --env "POSTMARK_STATE=$HOME/postmark-state.json" \
  --env "SPRITES_GATEWAY_BASE=$GATEWAY" \
  --env "POSTMARK_GITHUB_REPO=$REPO" \
  -- python3 server.py
echo "Done. Make the URL public from your machine:"
echo "  fly sprites config update postmark --url-auth public"
echo "Then open the URL and press Check connector."
