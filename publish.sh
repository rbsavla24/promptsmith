#!/usr/bin/env bash
# One-time: create the private GitHub repo with description + topics, push, and publish release v1.0.0.
# Usage: ./publish.sh <github-owner>     (needs GitHub CLI: gh auth login)
set -euo pipefail
cd "$(dirname "$0")"
OWNER="${1:?usage: ./publish.sh <github-owner>}"
REPO="$OWNER/promptsmith"
DESC="Rezolv's offline prompt builder for Hindi-English collections voice bots — PDM, UP, BPTP and NPA bots, Ringg-ready export."
git remote remove origin 2>/dev/null || true   # drop the bundle remote if cloned from promptsmith.bundle
gh repo create "$REPO" --private --description "$DESC" --disable-wiki --source . --remote origin --push
git push origin --tags
gh repo edit "$REPO" --add-topic voice-bot --add-topic prompt-engineering --add-topic collections --add-topic ringg --add-topic hindi --add-topic prompt-builder
cp dist/index.html /tmp/Promptsmith.html
gh release create v1.0.0 /tmp/Promptsmith.html --repo "$REPO" --title "Promptsmith v1.0.0" --notes-file .github/RELEASE_NOTES_v1.0.0.md
echo "Done: https://github.com/$REPO"
