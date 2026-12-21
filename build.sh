#!/usr/bin/env bash
# Rebuild dist/index.html from engine/raw + app sources.
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/apply_fixes.py
python3 tools/fixes2.py
cp app/app.orig.js app/app.js
python3 app/hook.py
python3 app/build.py >/dev/null
echo "built dist/index.html"
