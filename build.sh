#!/usr/bin/env bash
# Rebuild dist/index.html from engine/raw + app sources.
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/apply_fixes.py
python3 tools/fixes2.py
python3 tools/stabilize_live.py   # Recover overdue EMIs: the live prompt, with settings
python3 tools/settle_live.py      # Settle in one or two payments: live core wording
python3 tools/untick_vars.py      # every bot: variables without backticks
python3 tools/prompt_fixes.py     # every bot: fixes from the independent prompt check
python3 tools/tool_calls.py       # every bot: end-call and send tools inside the spoken line
python3 tools/review_fixes.py     # every bot: fixes from the independent review
python3 tools/regress_fixes.py    # every bot: fixes from the full regression test
python3 tools/regress_fixes2.py   # every bot: lines the first round missed (independent recheck)
python3 tools/regress_fixes3.py   # every bot: third round (second independent recheck)
python3 tools/regress_fixes4.py   # every bot: fourth round
python3 tools/regress_fixes5.py   # every bot: fifth round
python3 tools/regress_fixes6.py   # every bot: sixth round (critical and high problems from the full test)
python3 tools/regress_fixes7.py   # every bot: seventh round (safety and privacy)
python3 tools/regress_fixes8_pdm.py   # Pre Due bots: eighth round (wrong promises and facts)
python3 tools/regress_fixes8_npa.py   # NPA bots: eighth round (wrong promises and facts)
python3 tools/regress_fixes9_npa.py   # Recover overdue EMIs: four approved changes to the live wording
python3 tools/regress_fixes8_due.py   # Post Due, Broken Promise: eighth round (wrong promises and facts)
cp app/app.orig.js app/app.js
python3 app/hook.py
python3 app/build.py >/dev/null
echo "built dist/index.html"
