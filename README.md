# Promptsmith

**Rezolv's prompt builder for Hindi-English collections voice bots.**
Pick the kind of call, fill in the client's details, choose how the bot should behave, and get Ringg-ready prompt files — without hand-editing prompts.

![Your voice bots](docs/screenshots/home.png)

## Use it

1. Download `Promptsmith.html` from the [latest release](../../releases/latest) (or open `dist/index.html`).
2. Double-click it. It runs in any browser, fully offline — no install, no server, no internet.
3. Open a bot from **Your voice bots**, or press **Start a new bot** and answer a few questions.
4. Fill in **Basics → Payment options → Call behaviour → Escalation**. The live preview shows exactly what changes in the bot and the analyzer as you go.
5. **Review & build**: copy each file into Ringg, or download the Ringg `.zip`. Save the setup to reload it later.

| Start a new bot | Set up (NPA settlement) |
|---|---|
| ![New bot](docs/screenshots/new-bot.png) | ![Set up](docs/screenshots/npa-setup.png) |

## Bots included (14)

| Family | Bots | Prompt source |
|---|---|---|
| **Pre-due · PDM** — reminder before the due date | Non-NACH w/ PL · LR · HR no PL · HR w/ PL | UP/BPTP Bot Assembly Bench v9.68 |
| **Post-due · Ultra Pushy (UP)** — overdue, no prior promise | Bucket X (1–30) · Bucket 2 +Field (31–60) · Bucket 3 +Field +Legal (61–90) | Bench v9.68 |
| **BPTP · Ultra Pushy** — missed promise to pay | Bucket X · Bucket 2 (+Field) · Bucket 3 (+Field +Legal) | Bench v9.68 |
| **Written-off & long-overdue (NPA)** | Settlement · Waiver · Stabilize · Legal | NPA team's Voice Bot Prompt Builder |

Every bot's output is proven **byte-for-byte identical** to the builder it came from (bot prompt, analyzer and every Ringg file), apart from the deliberate fixes below.

### Deliberate changes vs the original builders
1. **Bucket X** — the corrupted refusal-close line (`XXNOMATCHXX…`) is repaired.
2. **Link actions** use the `@||name||` format: `@||send_payment_link||`, `@||resend_payment_link||`, `@||send_nach_registration_link||`.

## Repository layout

```
dist/index.html       the builder (single offline file) — this is what people use
sources/              original builders: source of truth for all prompt text
tools/gen_*/          lift each builder's templates + assembly code verbatim → engine/raw/
engine/raw/           generated engines, untouched
tools/apply_fixes.py  Rezolv's deliberate changes → engine/
app/                  UI code; build.py assembles dist/index.html
design/               approved design system (tokens, components, rules)
spec/                 forms and flows extracted from the source builders
tests/                parity tests (vs originals) and end-to-end tests (dist)
```

## Develop

Needs Python 3.9+ and Node 18+ with Playwright (`npm i playwright && npx playwright install chromium`).

```bash
./build.sh
```

```bash
node tests/test_up.js && node tests/test_bptp.js && node tests/test_pdm.js && node tests/test_npa.js
```

```bash
node tests/pw.js && node tests/pw2.js && node tests/pw_npa.js && node tests/pw_copy.js
```

**The 5 Buckets Copy rule (every bot, including bots added later):** on the review page, Copy on the 5 Buckets ZIP row gives all five sections, each under a top-level heading, in this order: `# First Message`, `# Objective`, `# Response Guidelines`, `# Conversation Flow`, `# FAQs`. Everything after First Message is exactly the PromptPort plugin's 2-bucket Main Prompt: empty sections are skipped, sections are separated by one blank line, and a heading inside a section that names a section is written as a setext heading. Each section is byte-for-byte its file in the ZIP. The text comes from `psAll()` in `app/build.py`. `./build.sh` stops if any Copy path copies the raw bot text instead, and `tests/pw_copy.js` checks every bot listed on the home page, so a new bot is covered without changing the test.

**When a source builder changes:** replace its file in `sources/`, regenerate the engine (`node tools/gen_up/gen.js` · `node tools/gen_bptp/build.js sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html engine/raw/bptp.js` · `node tools/gen_pdm/gen.js sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html engine/raw/pdm.js` · `python3 tools/gen_npa/gen.py`), run the parity tests, then `./build.sh` and the end-to-end tests. Record the change in `CHANGELOG.md`.

## Confidential

This repository contains Rezolv's production prompts. Keep it **private**. See [LICENSE](LICENSE).
