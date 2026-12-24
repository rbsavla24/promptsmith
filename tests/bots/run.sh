#!/bin/sh
# Bot-side tests. Run from anywhere.
cd "$(dirname "$0")/../.."
JSC=$(ls /System/Library/Frameworks/JavaScriptCore.framework/Versions/*/Helpers/jsc | head -1)
"$JSC" tests/bots/steps.js
