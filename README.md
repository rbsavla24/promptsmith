# Promptsmith

**Rezolv's prompt builder for Hindi-English collections voice bots.**
Pick the kind of call, fill in the client's details, choose how the bot should behave, and get clean Markdown prompt files ready for the Ringg and Rezolv panels — without hand-editing prompts.

![Home page](docs/screenshots/home.png)

## Use it

1. Download `Promptsmith.html` from the [latest release](../../releases/latest) (or open `dist/index.html`).
2. Double-click it. It runs in any browser — no install, no server. Building bots works fully offline; only **Translate** needs the internet.
3. Open a bot from the home page (grouped by loan life cycle: Pre Due → Post Due → Post Due – Broken Promise to Pay → NPA / Settlements), or press **Start a new bot** and answer a few questions.
4. Fill in **Basics → Payment options → Call behaviour → Escalation**. The live preview shows exactly what changes in the bot and the analyzer as you go.
   The client's own payment steps: every line you type becomes one step (a number inside a line doesn't split it), and a step that asks the customer to tell an OTP, PIN, CVV, password or card number stops the build.
5. **Review & build** → **Files**:
   - **Magic Port ZIP** — the full bot for the PromptPort plugin's Magic Port import (checked with v5.9.6; a full migration runs on 2-field bots, 5-field bots take the prompt files only), in the plugin's own export format: the 5 prompt files, `magicport.json` (variables — every one the prompt uses plus `client_loan_id` — languages, post-call analysis prompt and keys) and `README-magicport.txt`. Recover overdue EMIs and Settle in one or two payments also carry the live on-call `send_payment_link` tool (only when the prompt can send the link; Authorization is the placeholder `Basic <base_64>`) and the webhook. Pre-call tools are never included; add them in the dashboard.
   - **Analyser Variables** — the post-call analysis keys on their own, as a ZIP with `post-call-analysis-keys.json` (PromptPort keys-export format) or copied as JSON.
   - **Post Call Analyser word count** — shown next to the file, counted the way the voice panel counts words; red, with a warning in Checks, when it is over the 5,000-word analysis limit.
   - **5 Buckets ZIP** — the five prompt files (`1_First_Message.md` … `5_FAQs.md`). **Copy** gives all five under `# First Message`, `# Objective`, `# Response Guidelines`, `# Conversation Flow`, `# FAQs`.
   - **Post Call Analyser** — the analyzer prompt.
   - **PromptSmith Bot-Config** — download the setup to reload it later. Only this file counts as saved: leaving a changed setup without it asks first. The browser's Back and Forward keep what you typed.

   Import with the PromptPort plugin: on Ringg each file goes into its own field; on Rezolv the plugin fills First message and combines the other four into Main prompt.

| Start a new bot | Set up (NPA settlement) |
|---|---|
| ![New bot](docs/screenshots/new-bot.png) | ![Set up](docs/screenshots/npa-setup.png) |

## Translate

**Translate** (top right) turns a finished prompt into Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu or Assamese.

1. In **Settings**, paste your own Sarvam key (needed) and Claude key (optional second reviewer; skipped if the key is wrong, expired, out of credit or at its monthly cap), press **Save**, then **Test key**. Keys stay in your browser only, for 7 days, and go only to the service they belong to.
2. In **Translate**, add `.md` files or a 5-bucket, 2-bucket or Magic Port ZIP, or paste any text. Pick the languages and, if you like, a tone (Warm, Firm, Serious).
3. Only the Indian-language lines are sent, including those typed in English letters. English text, variables, tools and layout are put back exactly as they were.
4. Every line is checked. One that can't be trusted is listed under **Needs you**, to retry, type or keep. Then download one ZIP per language, with the same file names.
5. If a service stops answering or its answers can't be used, the run stops, keeps the finished lines and offers **Continue**. Files in a ZIP that can't be read or are there twice are named.

A line goes to "Needs you" when the translation loses or adds a "not", swaps before and after, changes a number, a day or who calls whom, adds a threat, or says someone has died; warnings about OTP, PIN, CVV and passwords are checked most strictly.

Have a native speaker read each language before it goes live. Tests: `tests/translate/run.sh`.

## Bots included (14)

| Group (life-cycle order) | Bots | Prompt source |
|---|---|---|
| **Pre Due** — the EMI isn't due yet | Auto-debit set up — Low risk · keep balance ready<br>Auto-debit set up — High risk · keep balance ready<br>Auto-debit set up — High risk · pay now on the call<br>No auto-debit — Any risk · pay now on the call | UP/BPTP Bot Assembly Bench v9.68 |
| **Post Due** — overdue, no earlier promise | Bucket X — 1–30 days overdue<br>Bucket 2 — 31–60 days overdue<br>Bucket 3 — 61–90 days overdue | Bench v9.68 |
| **Post Due – Broken Promise to Pay** — missed a promised date | Bucket X — 1–30 days overdue<br>Bucket 2 — 31–60 days overdue<br>Bucket 3 — 61–90 days overdue | Bench v9.68 |
| **NPA / Settlements** — long-overdue or written-off | No offer — Recover overdue EMIs<br>Notices sent — Follow up on legal notices<br>Fixed offer — Settle in one or two payments<br>Negotiable offer — Settle, with one extra discount | NPA team's Voice Bot Prompt Builder; Recover overdue EMIs: the live "NPA - Hindi" bot export; Settle in one or two payments: core wording from the live "NPA 1 shot / 2shots - New(Hindi) - PL" exports |

Every bot's prompt wording is proven identical to the builder it came from, apart from the deliberate changes below. The exported files are also Markdown-cleaned (formatting only — see **Markdown rule**).

### Deliberate changes vs the original builders
1. **Bucket X** — the corrupted refusal-close line (`XXNOMATCHXX…`) is repaired.
2. **Link actions** use the `@||name||` format: `@||send_payment_link||`, `@||resend_payment_link||`, `@||send_nach_registration_link||`.
3. **Placeholder variables** `@{{token}}`, `@{{tokens}}` and the empty `@{{}}` are removed from the Post Due and Broken Promise bots.
4. **NPA analyser headings** drop the internal "(v1.0)" label.
5. **Date token** in the Pre Due, Post Due and Broken Promise prompts is `@((greetings.date))`, the pre-call `greetings` tool's value, as in the NPA bots.
6. **Recover overdue EMIs (NPA, no offer)** is the live "NPA - Hindi" bot's prompt and Post Call Analyser, word for word (`sources/stabilize_live/`, applied by `tools/stabilize_live.py`), with these settings:
   - company name with an English version (used after a switch to English, and in the analyser), and the bot's name;
   - bot voice Female or Male: the bot's own Hindi verb forms and the analyser's pronouns follow it; the customer is always gender-neutral (customer quotes in both forms, "they" in the analyser);
   - customer's name variable `callee_name` or `customer_name` (the other variables are always `product_label`, `current_dpd`, `next_emi_due_date`);
   - loan product sent by your system on each call, or the same typed text for every call;
   - customer-care number and hours; the bot reads the number in the language of the call (Hindi digit by digit, English with double / triple).

   The defaults give the live text word for word, except two rules changed on 24 Dec 2026: "बोलिये" is not a yes to the identity question, and the EMI table covers every number of days overdue (under 91 days or missing: no count, no amount, customer care). Every setting below changes the prompt and the analyser together (area modules in `tools/stabilize/`, applied in order values → rules → pay → settle → say), in 8 groups:
   - **Company and bot** — company names, bot's name, voice, recording line.
   - **Customer care** — number and hours, where unanswerable questions go (branch or care, care only, branch only), branch timings (never, or opening / closing time and days).
   - **Customer data** — name variable, loan product, credit-bureau word and its script.
   - **Calling hours** — call-back window, next-EMI mention window.
   - **Settlement** — refuse plainly, pass to the team (with a callback time), or offer the approved settlement your dialler sends (`settlement_amount`, `discount_percent`, `offer_date`).
   - **Ways to pay** — payment link, branch, field cash pickup (at least one); link channels, methods and resends. Steps renumber over the ways that are on; with the link off Magic Port drops `send_payment_link`.
   - **Call behaviour** — whether the bot mentions field visits, legal recovery and the credit report.
   - **Collection rules** — last payment day, minimum ask, smallest amount, step up, rounding, and per-call limits (charges, refusals, deflections, name, identity, off-topic, close and turn length).

   The analyser stays under the 5,000-word limit in every combination (longest about 4,920).

   Its Magic Port ZIP carries the live bot's on-call `send_payment_link` tool (Authorization is the placeholder `Basic <base_64>`, never a real key) and its webhook; no pre-call tools. English is the secondary language.

7. **Settle in one or two payments (NPA, fixed offer)** takes its core wording from the live "NPA 1 shot" and "NPA 2shots - New(Hindi) - PL" exports (applied by `tools/settle_live.py`). One bot covers both: **The offer → Payment plan** is *One payment* (1 shot) or *Full amount, or two parts* (2 shots). Deliberately kept from PromptSmith: the customer is gender-neutral ("they"), the variable names (`customer_name`, `mobile_last4`, `offer_date`, `installment_1_amount`, `installment_2_amount`, `installment_2_date`) and `@||end_call||`. The objection cards are numbered CARD 1–4 as in live. Every setting stays configurable (company, bot, voice, numbers, hours, partner store, loan-id label, link channels, payment methods, consequences, trigger lanes, add-ons). Its Magic Port ZIP has the live payment-link tool and webhook, and the live analysis keys (80; 79 with the free-text reason switch off).

8. **"N दिन बाद"** means N days from today in the Post Due and Broken Promise bots and in the Broken Promise analyser.
9. **Pre Due → Part payments** offers *Full amount only* or *Any amount*; the due amount is already one EMI, so "At least one EMI" is gone. Old setups that used it load as *Full amount only*.

Updating a bot from a live export: follow [docs/LIVE_UPDATE_PLAYBOOK.md](docs/LIVE_UPDATE_PLAYBOOK.md). Recurring problems and the rules that prevent them: [docs/LESSONS_LEARNED.md](docs/LESSONS_LEARNED.md).

## Repository layout

```
dist/index.html       the builder (single file; only Translate goes online) — this is what people use
sources/              original builders: source of truth for all prompt text
tools/gen_*/          lift each builder's templates + assembly code verbatim → engine/raw/
engine/raw/           generated engines, untouched
tools/apply_fixes.py  Rezolv's deliberate changes → engine/
tools/untick_vars.py   variables written without backticks, every bot
tools/prompt_fixes.py  fixes from the independent prompt check (identity, payment-link truth, analyser window); stops the build if a passage is missing
tools/tool_calls.py    end-call and send tools inside the spoken line, every bot except Recover overdue EMIs
tools/review_fixes.py  fixes from the independent review of all 14 bots
tools/regress_fixes*.py  fixes from the regression tests of all 14 bots (six to nine: the full test of 24 Dec 2026), applied in order; each stops the build if a passage is missing
app/                  UI code; build.py assembles dist/index.html
design/               approved design system (tokens, components, rules)
spec/                 forms and flows extracted from the source builders
tests/                parity tests (vs originals) and end-to-end tests (dist); bots/run.sh and translate/run.sh run on a Mac without node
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

**The Markdown rule (every bot, including bots added later):** every section passes through `psFmt()` in `app/build.py` before any Copy, ZIP or Magic Port export. It changes formatting only, never a word:
- headings inside a section start at `##` (only the five section names are ever `#`), never skip a level, and have a blank line around them;
- standalone ALL-CAPS label lines (e.g. `STEP 1. IDENTITY`) become `##` headings;
- `·` fake bullets become `-` bullets; lists get a blank line after a paragraph, so items like `5.` render as list items;
- a bare `<N>` is escaped so renderers don't drop it as an HTML tag; a stray `.` after a table row is removed;
- at most one blank line in a row, no trailing spaces; code blocks are left alone.

`./build.sh` stops if any section skips `psFmt()`. Check a change by comparing the words of every section before and after (heading marks ignored) — they must be identical.

**When a source builder changes:** replace its file in `sources/`, regenerate the engine (`node tools/gen_up/gen.js` · `node tools/gen_bptp/build.js sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html engine/raw/bptp.js` · `node tools/gen_pdm/gen.js sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html engine/raw/pdm.js` · `python3 tools/gen_npa/gen.py`), run the parity tests, then `./build.sh` and the end-to-end tests. Record the change in `CHANGELOG.md`.

## Confidential

This repository contains Rezolv's production prompts. Keep it **private**. See [LICENSE](LICENSE).
