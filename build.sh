#!/usr/bin/env bash
# Rebuild dist/index.html from engine/raw + app sources.
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/apply_fixes.py
python3 tools/fixes2.py
python3 tools/stabilize_live.py   # Recover overdue EMIs: the live prompt, with settings
python3 tools/settle_live.py      # Settle in one or two payments: live core wording
cp app/app.orig.js app/app.js
python3 app/hook.py
python3 app/build.py >/dev/null
echo "built dist/index.html"
