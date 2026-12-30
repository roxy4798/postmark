#!/usr/bin/env bash
# Run INSIDE the Sprite, from the postmark-sprite/ folder.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== tests =="
python3 -m unittest discover -s tests
echo "== connector =="
if command -v sprite-env >/dev/null 2>&1; then
  sprite-env connectors find github || {
    echo "No granted GitHub connector found for this Sprite."
    echo "In the Fly dashboard: organization > Connectors > GitHub > grant this Sprite, then re-run."
    exit 1
  }
else
  echo "sprite-env not found; are you inside the Sprite?"
  exit 1
fi
echo "== service =="
echo "Register Duepost as the http service on 8080. If your sprite-env"
echo "version wants different flags, check: sprite-env services --help"
sprite-env services create http --port 8080 \
  --cwd "$PWD/app" \
  --env "PORT=8080" \
  --env "POSTMARK_STATE=$HOME/postmark-state.json" \
  -- python3 server.py || \
sprite-env service register http --port 8080 --cwd "$PWD/app" -- python3 server.py
echo "Done. Set SPRITES_GATEWAY_BASE (printed above) and POSTMARK_GITHUB_REPO"
echo "in the service env, make the URL public from your machine:"
echo "  fly sprites config update postmark --url-auth public"
echo "Then open the URL and press Prove connector."
