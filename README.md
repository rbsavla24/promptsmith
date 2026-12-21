# promptsmith

Rezolv's prompt builder for Hindi-English collections voice bots. One offline HTML file: pick a bot, fill in the client details and settings, watch the live prompt, then copy or download the bot prompt, analyzer and Ringg files.

**Open:** `dist/index.html` (double-click; no server, no internet needed).

## Bot families

| Family | Bots | Source of the prompts |
|---|---|---|
| Pre-due · PDM | Non-NACH w/ PL, LR, HR no PL, HR w/ PL | UP/BPTP Bot Assembly Bench v9.68 |
| Post-due · Ultra Pushy (UP) | Bucket X, Bucket 2 (+Field), Bucket 3 (+Field +Legal) | Bench v9.68 |
| BPTP · Ultra Pushy | Bucket X, Bucket 2 (+Field), Bucket 3 (+Field +Legal) | Bench v9.68 |
| Written-off & long-overdue (NPA) | Settlement, Waiver, Stabilize, Legal | NPA team's Voice Bot Prompt Builder |

## How it is made

```
sources/            original builders (the source of truth for prompt text)
tools/gen_*/        lift each builder's templates + assembly code verbatim → engine/raw/*.js
tests/test_*.js     parity: drive the original builder in a browser, compare output byte-for-byte with engine/raw
tools/apply_fixes.py  Rezolv's deliberate changes on top → engine/*.js
app/                UI (approved design in design/) + build.py → dist/index.html
tests/pw*.js        end-to-end checks of dist/index.html
```

Deliberate changes vs the original builders (`tools/apply_fixes.py`):
1. Bucket X: the corrupted `XXNOMATCHXX…` refusal-close line is repaired.
2. Link actions use `@||send_payment_link||`, `@||resend_payment_link||`, `@||send_nach_registration_link||`.

## Rebuild and test

Needs Python 3 and Node 18+ with Playwright (`npm i playwright && npx playwright install chromium`).

```bash
./build.sh                                     # engine/raw → engine → dist/index.html
node tests/test_up.js && node tests/test_bptp.js && node tests/test_pdm.js && node tests/test_npa.js   # parity with originals
node tests/pw.js && node tests/pw2.js && node tests/pw_npa.js      # end-to-end on dist
```

When a source builder changes: replace the file in `sources/`, regenerate (`node tools/gen_up/gen.js`, `node tools/gen_pdm/gen.js <bench> engine/raw/pdm.js`, `node tools/gen_bptp/build.js <bench> engine/raw/bptp.js`, `python3 tools/gen_npa/gen.py`), run the parity tests, then `./build.sh`.

Design system: `design/system/` (tokens, components, rules). Specs extracted from the source builders: `spec/`.

**Private:** this repo contains production prompts. Keep it private.
