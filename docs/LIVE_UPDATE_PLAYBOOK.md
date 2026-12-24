# Updating a bot from a live export: playbook

Lessons from the first two live updates (Dec 2026):

- **Recover overdue EMIs**, from the live "NPA - Hindi" export (`tools/stabilize_live.py`).
- **Settle in one or two payments**, from the live "NPA 1 shot" and "NPA 2shots - New(Hindi) - PL" exports (`tools/settle_live.py`).

Follow these steps for the next bot. Each step names the mistake it prevents.

The problems that recurred across the whole project (layout, consistency between bots, unneeded additions, number speech, publishing) are in [LESSONS_LEARNED.md](LESSONS_LEARNED.md). Read both.

---

## 1. Before touching anything

1. **Unpack each export into its own empty folder**, outside the repo. A Magic Port ZIP holds the five prompt files, `magicport.json` and a README.
   - `magicport.json` contains real credentials (Authorization headers, webhook URLs). Never print, copy or commit them.
   - When you inspect it, mask any key named auth, token, url or header.
2. **Check whether several exports are really one bot.** The 1-shot and 2-shot exports shared about 95% of their wording.
   - They became **one bot with a setting** (The offer → Payment plan), not two bots.
   - Diff the exports against each other first. Every difference should be explainable by one setting.
3. **Build our current output with the live values**: company, bot name, voice, number, store, loan-id label and calling hours. Without these, setting values show up as false wording differences.

## 2. Compare, then decide (with the user)

1. **Normalise known noise before diffing**, or the real differences drown:
   - pronouns (he/him/his vs they/them/their, plus verb agreement);
   - variable renames;
   - how the end-call and send tools are written (ours: inside the quoted line, no brackets, `tools/tool_calls.py`; LESSONS_LEARNED 16);
   - "two" vs "2".

   `tools/live_update/cmp.py LIVE.md OURS.md OUT.txt [2]` does this paragraph by paragraph (the trailing `2` uses the 2-shot variable map; edit `VM`/`DROP` at the top for a new bot).
2. **Sort every remaining difference into one of four groups:**
   - **A. In live only:** the user's newer core. Adopt it.
   - **B. In ours only:** PromptSmith settings or shared blocks (call language, gender-neutral customer, runtime values, number and date speech, the "Call data" table, the today cap, trigger lanes). Keep them unless the user says otherwise.
   - **C. Wording only.**
   - **Settings:** values the user fills in, such as Airtel, the toll-free number, 8 AM and "Loan Contract Number". **These are never core.**

   Splitting the four files across four parallel reviewers worked well. Verify every reviewer finding yourself before acting on it.
3. **Ask the user the decisions that recur.** These were the answers this time; ask again for each bot, never assume them:

   | Question | Recover overdue EMIs | Settlement |
   |---|---|---|
   | Core wording | live, word for word at defaults | live core, settings kept |
   | Customer pronoun | gender-neutral | gender-neutral ("they") |
   | Variable names | live names offered as a setting | keep PromptSmith names |
   | End-call and send tools | as live (after the line) | inside the quoted line, no brackets |
   | Live card / step naming | — | CARD 1–4 (live) |
   | Live-only analysis keys | from the export | add all |

## 3. Choosing how to apply it

| Situation | Approach | Example |
|---|---|---|
| The live prompt is quite different from our template, or must be word for word at defaults | **Rebuild** the bot from the export files in `sources/<bot>_live/`, adding settings as area modules | `tools/stabilize_live.py` + `tools/stabilize/*.py` |
| The live prompt is our template plus edits | **Patch** our template towards live | `tools/settle_live.py` |

Rules for either approach:

- **Never edit `engine/raw/` or `dist/`.** Add a script to `build.sh` after the step it depends on: `apply_fixes` → `fixes2` → `stabilize_live` → `settle_live` → `untick_vars` → `prompt_fixes` → `tool_calls` → `review_fixes` → app build.
- **Every replace asserts its count** (`R(old, new, min_n)` / `rep(...)`). A replace that silently matches nothing is the most common way an update fails. Rebuild after each batch of edits.
- **Change only the bot being updated.** Shared text reaches other bots in three ways:
  - **Shared core blocks** (`[[INCLUDE core/x]]`): copy the block into this bot only (`inline()` in `settle_live.py`) and edit the copy. **Strip the block's header** (everything before `<!-- BODY-START -->`), or `<!-- core/… -->` comments leak into the prompt.
  - **Add-on modules** shared by several bots (`hosts: [settlement, waiver]`): give this bot its own renamed copy of each snippet (`snippet__settle`) and point only this bot's `contributions` / `analyzer` maps at it.
  - **Engine-wide behaviour** (derivers, key building): add it as a generic, opt-in feature, such as the `arch__<id>` key flag or the `hi_and` deriver, so other bots are unaffected.
- **Find the exact template text before writing a replace.** Template lines are split by conditions: gender (`[[IF agent_gender__female]]…`), loan-digit source, payment structure and payment methods. A sentence that reads as one line in the output may be three pieces in the template. `tools/live_update/ctx.py "text" …` prints every occurrence in the settlement templates with its context (change the archetype name inside for another bot).
- **Include the analyser (`6_Analyzer.md`) in renames.** The first card rename missed it.
- **After a rename, look for doubled labels.** For example, "CARD 3 (THE ADDRESS CARD)" became "CARD 3 (CARD 3)".
- **When a live line differs only by a setting value, make the setting reach that line; never hard-code the value.**
  - The link-channel setting didn't reach four Hindi lines, so a small Hindi deriver (`{{link_channels_hi_and}}`) was added.
  - Hours are spoken in words through the `en_words` deriver.
- **Wrap structure-specific wording in its condition.** 1-shot builds leaked "two installments" and "AFTER THE SPLIT" from samples written for 2-shot (`[[IF payment_structure__two_shot]]…[[ELSE …]]…`).

## 4. Exports (Magic Port, keys, Bot-Config)

- **Tools and webhook come from the user's export.** Compare them with ones already in `MP_EXTRA`. Settlement's payment-link tool and webhook were identical to Recover overdue EMIs', so the bot reused them.
- **The Authorization value is always the literal `Basic <base_64>`.** Exports often arrive already masked (`Bas***UVU`).
- **Pre-call tools whose URL contains the dialler's host cannot be embedded** (no-dialler-name rule). Tell the user to add them by hand in the dashboard. `get_loan_4_digits` matters for NPA bots.
- **Tool filters can't read the page's state.** The magicport script can't see `S`, so the old "link off → drop `send_payment_link`" check never ran. Filter on the prompt itself: drop the tool when no prompt file mentions it.
- **Analysis keys:** match the live export's names and order, minus the `<key>_other_text` placeholder.
  - Add bot-only keys with `optional['arch__<bot>']` and place them with the `after` map.
  - **Don't add a key that a switch already controls.** Adding `disposition_reason_other_text` permanently made the "free-text reason" switch do nothing. Use `default_by_archetype` to turn the switch on instead.
- **Check that every variable the prompt uses is declared**, that installment variables appear only in 2-shot, and that `client_loan_id` is always present.

## 5. Testing (do all of it, every time)

All of these run in the **in-app browser at 1280 × 800**. Show the Browser pane during long runs: a hidden pane slows page timers to a crawl.

1. **Engine combinations, a few hundred.**
   - **Cases:** every setting on its own (both structures), payment-method and consequence mixes, both voices, every trigger-lane subset, all on, all off, and random mixes.
   - **Values:** fill each text setting with a **unique value** (Zeta Finance, Kavya, Nexa Mart…), so a live value baked into the core (Home Credit, Airtel, 0124…) shows up.
   - **Checks:**
     - no template tags, build tokens or `<!--` left;
     - no dialler name, no old names;
     - each value appears **only** when its setting is on;
     - gender forms follow the voice;
     - structure purity: no 2-shot wording in 1-shot;
     - the File 2 heading is present, and the identity line is as live has it.
   - **Expect false alarms** from rule text ("ALWAYS बोल रहा हूँ … NEVER …"), customer quotes and the word "null" in instructions. Confirm before fixing.
2. **Parallel review agents** on saved outputs and on per-setting diffs, each with its own angle:
   - what each setting changes;
   - 1-shot coherence;
   - 2-shot and lanes;
   - add-ons, language and analyser.

   Ask each to separate new bugs from old ones, and check the old ones against the published build.
3. **Regression against the published build.** Serve `gh-pages:index.html` on a second port and hash every bot's output (prompt, analyser and keys) in both builds. Only the intended bot may differ; any other difference must be explained.
4. **Export harness**, through the real buttons:
   - build a Bot-Config for each combination and load it through `#ldFile` (`DataTransfer`);
   - press every Download on the review page, catching the files by hooking `URL.createObjectURL` and anchor `click`;
   - unzip in the page.

   Then check:
   - Magic Port ZIP = 5 Buckets ZIP = engine (ignoring the export's Markdown headings);
   - analyser file = Magic Port analysis prompt;
   - keys file = Magic Port keys = engine;
   - tools follow the prompt; the Authorization value is the placeholder;
   - the webhook is present;
   - the Bot-Config round-trips;
   - a blocked setup gives no download.

   Run long loops in the background and poll.
5. **Preview chips.** With every text setting empty, the bot's preview must show a "+ Add …" chip wherever a setting is used, and no blank gaps like "and 's". Clicking a chip must focus its field, and filling it must turn the chip into the highlighted value. New text settings need a short label in `NMISSL` (NPA, `app/npa_app.js`) or `MISSL` (other bots). This applies to new bots too.
6. **Run `tools/stabilize/check.py`** (must print OK; it checks the text before `tools/regress_fixes6.py`, which then changes two rules on purpose: identity 1.1 and THE EMI COUNTS) and `grep -ci ringg dist/index.html` (must be 0) after every build.

## 6. Publishing

Only on the user's explicit "Yes, publish". Then:

1. Update `CHANGELOG.md` and the README (bot table, Magic Port section, deliberate changes).
2. Check the GitHub description.
3. Commit, push the branch and `main`.
4. Publish `dist/index.html` to `gh-pages`.
5. Check the published copy with `cmp`, and download the live page to compare.

## 7. Environment gotchas

- **A hook that can't start** (the `block-tailscale` hook's Python failing to launch) blocks **every** tool call, browser actions included. It isn't a decision by the hook; wait and retry.
- **Node isn't installed**, so `tests/*.js` can't run. Test in the browser instead.
- **The first commit-and-push command usually has to be repeated once**, because of the auto-mode review.

## Still open after the Settlement update

- Card numbers keep gaps when a card is off (1, 2, 4). Kept as fixed ids, matching live.
- The amount-box payment page also removes unrelated text; a blocked 1-shot amount-box build still produces half-converted files.
- Text with no setting:
  - the company app is mentioned about 21 times;
  - the "Pay Other Amount" and "Login using …" labels are fixed;
  - the promise window is tied to a hidden switch.
- The call window has no 8 AM–7 PM limit.
- In the trigger lanes, the REPAYING card order differs from the File 2 rule.
- Turning a topic off also removes its analyser violation.
- The Settlement analyser is about 6,700 words (over the 5,000-word guide).
- The Payment plan labels could say "1 shot" and "2 shots" outright.
