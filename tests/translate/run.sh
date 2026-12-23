#!/bin/sh
# all Translate tests, offline, side by side. macOS: uses the system's JavaScript shell.
cd "$(dirname "$0")" || exit 1; J=/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc; T=$(mktemp -d); bad=0
for f in t*_*.js; do "$J" "$f" >"$T/$f" 2>&1 & done; (cd ../..; exec "$J" tests/translate/translit.js) >"$T/translit.js" 2>&1 & wait
for f in t*_*.js translit.js; do o=$(cat "$T/$f"); echo "$o" | cut -c1-400 | tail -14; case "$o" in *FAIL*|*rror:*) bad=1;; *"ok "*|*OK*) ;; *) bad=1; echo "no result: $f";; esac; done; rm -r "$T"; exit $bad
