# PromptSmith: lessons learned (Dec 2026)

Drawn from every PromptSmith working session so far: the first publish, the 5-bucket preview, the copy/download format, Magic Port, renames, Markdown cleaning, and the two live bot updates. Each item names the problem, how often it came up, and the rule that prevents it.

**This document keeps growing.** Whenever the user corrects something, rejects something or repeats an earlier complaint, add it here in the same turn: a new entry, or a higher count on an existing one.

For the step-by-step process of updating a bot from a live export, see [LIVE_UPDATE_PLAYBOOK.md](LIVE_UPDATE_PLAYBOOK.md).

---

## Part 1: problems that kept coming back

### 1. Layout and alignment broke after changes (about 11 times)

The logo and name were misaligned, as were the dropdown arrows, the space around AM/PM, two side-by-side boxes, the copy and download buttons and the variable/tool counts. The right panel dropped below the form once. "The UI is broken" and "this alignment is again broken" were both reported.

**Rule:**
- After **any** change that touches the page, look at it before reporting:
  - a screenshot at 1280 × 800 in the in-app browser;
  - mobile;
  - dark mode.
- Check alignment as a person would see it: baselines, button heights, padding either side of a control.
- A change elsewhere can move things too, so look at the neighbouring sections as well.

### 2. Bots drifted apart (about 7 times)

- A new or updated bot drew a control differently from the others: the time picker, the care-number preview, the font, the file list, the preview chips, the copy format, the bot-name fields.
- The NPA bots had their own file layout until it was brought in line.

**Rule:**
- Anything common is identical across **all** bots, including bots added later: pickers, number preview, chips, copy, downloads, file names, labels.
- Before adding or changing a field, look at how the other bots draw the same kind of value and reuse that control.
- When building a new bot, check every field type against the existing forms.

### 3. Things added that weren't needed (about 9 times)

Examples:
- sign-off and approval gates;
- locked switches you couldn't use;
- "Your bots" and "LIVE" labels;
- the line count and "5 sections" text;
- an explanatory hint about dialler variables;
- a duplicate "Bot's name in English" field;
- a bot name filled in by default.

Each was later removed with "why did we introduce this?" or "we never needed this".

**Rule:**
- Add nothing the user didn't ask for.
- A control that can't be changed is hidden, not shown locked.
- A text field starts empty: never pre-fill a client's name.
- When in doubt, ask, or leave it out.

### 4. The dialler name appeared in the page (3 times)

It showed up in a form hint and in file names, even though the platform was only looked at to learn from.

**Rule:**
- `grep -ci ringg dist/index.html` must be 0 after every build.
- Exports say `"dashboard": "promptsmith"`.
- The README and CHANGELOG may mention it; the page may not.

### 5. Hindi and English number speech (about 6 rounds)

- The care number was read only in English inside Hindi lines.
- Hindi used "ज़ीरो" instead of "शून्य".
- Hindi had commas between groups and English didn't.
- "double / triple" grouping was right for English but sounded wrong in colloquial Hindi.

**Rule:**
- Numbers are spoken in the language of the line.
  - **Hindi:** digit words with शून्य, grouped with commas.
  - **English:** "One Eight double Zero"; double and triple are used in English only.
- Punctuation is consistent between the two languages.
- Check the actual output text, not the code that makes it.

### 6. Hard-coding what the dialler sends (about 4 times)

The product label, the name variable, `emi_amount` and `client_loan_id` all came up.

**Rule:**
- A value the system sends on each call stays a variable (`@{{product_label}}`). It is never replaced by typed text.
- If fixed text is also useful, offer it as a setting alongside the variable.
- Variable names follow the user's system:
  - `callee_name` or `customer_name` (a setting for every bot);
  - `product_label`, `current_dpd`, `next_emi_due_date`, `total_due`;
  - `client_loan_id`, which is always declared in Magic Port;
  - `mobile_number`, which is never declared because the backend sends it.

### 7. Building before the user had seen it (repeated)

The user asked for "help me with sample UI" or "share a screenshot" before most visual changes, and a few were built first and redone.

**Rule:**
- For any visual change, show a sample first, using the real design system and components.
- A screenshot is better than a description.
- Build only after the user picks.

### 8. "Check only" meant check only (3 times)

The user wrote "Do not make any changes for now", "Do not do any changes in the HTML yet" and "DO NOT MAKE ANY CHANGES FOR NOW".

**Rule:**
- When asked to check, explain or compare, report and stop.
- Large rewrites, such as the first live bot update, are tried in a separate dummy copy first and merged only when the user says so.

### 9. Not testing independently enough (repeated)

The user asked several times for "thoroughly test", "multiple agents, multiple tabs" and "NEVER ASSUME ANYTHING". Some problems were only found by those wider runs: orphan `@{{token}}` variables, settings carrying over between bots, a filter that never ran.

**Rule:**
- Test what the user will see and download, not what the code should produce:
  - real buttons;
  - real downloads, unzipped;
  - every bot.
- Use unique test values, so hard-coded live values stand out.
- Check reviewer findings yourself before acting on them, and expect some false alarms.
- After building one bot and starting another, nothing may carry over (no cache, no leftover values).

### 10. Working on an old build (once, made a standing rule)

**Rule:** always change the latest build. Rebuild with `./build.sh` before testing, and never edit `dist/` or `engine/raw/` by hand.

### 11. Publishing steps forgotten (twice)

The GitHub description, the README and `main` were missed.

**Rule:** publish only on "Yes, publish". Every publish then:
1. updates the CHANGELOG and README, and the GitHub description where needed;
2. pushes the branch and `main`;
3. copies `dist/index.html` to `gh-pages`;
4. downloads the live page and compares it byte for byte.

### 12. Exports had to match the plugin exactly (several rounds)

- Copy had to give all 5 sections under `#` headings, the way the plugin's 5→2 copy works.
- The Markdown had to be clean, so the plugin pastes it correctly on both panels.
- Magic Port had to follow the plugin's own export format.
- The analyser word count had to match the dashboard's own count.

**Rule:**
- The plugin's format is the contract. When the plugin changes, run our exports through its own import code (as was done for v5.9.5 and v5.9.6).
- The Authorization value is always the placeholder `Basic <base_64>`.
- Never copy credentials out of an export.

### 13. Variables written two ways (once, 23 Dec 2026)

The same prompt had both @{{emi_amount}} and the variable wrapped in backticks: 193 places across the 10 Pre Due, Post Due and Broken Promise bots, plus Settlement's analyser. They came from the original templates.

**Rule:**
- Variables, tool values and `[Use …]` actions are written plainly, never inside backticks.
- `tools/untick_vars.py` runs last over the engine files in every build, so updated and new bots are covered too.

### 14. Lines that claim something the bot didn't do, and settings that reach only the prompt (2026-12-23)
- Closing lines said "link भेज रही हूँ" with no send action; one said "link भेज दिया है" always. The analyser judged a fixed 4-day window whatever the setting.
- A line that claims an action carries that action, and has exact words for each case (not sent, already sent, after the call). Never ask the bot to swap phrases itself: it produced broken Hindi.
- Every setting must reach the prompt **and** the analyser.
- Nothing about the loan is said before identity is verified, in any path or FAQ.
- Search every form of a verb (भेज रही / भेजती / भेज देती / भेजूँ) before calling a wording fix complete, and test every link setting, not just the default. The first round missed "भेजती हूँ"; independent call walk-throughs found it.

---

### 15. One rule reused where it doesn't fit (2026-12-23)
- What happened: the "9 AM–7 PM only" time check was pasted onto the customer's pay-time as well as our call times, so the bot refused a night payment that the next line allowed. "A date does not end the ladder" also covered dates already agreed.
- Fix: say what each rule applies to (our call or their payment; date agreed or date too far), in every bot that shares the text. Look for the same sentence in the other bot families before fixing one.

### 16. End-call and send tools written three ways (2026-12-23)
- What happened: `[END CALL]`, `[END]` and `[@||end_call||]` across bots, and 10 bots never named the tool. The user wants the tool inside the quoted sentence.
- Rule: a close is `"…आपका दिन शुभ हो। @||end_call||"`; a sending line is `"…link भेज रही हूँ @||send_payment_link|| …"`. Never in an offer or a "link भेज दिया है" line (it would send twice).
- While building it, a loose text match put end-call into two lines that were not closes, and the totals still looked right. Compare line by line with the old prompt (same line, same marker), and read the changed lines; totals are not proof.

### 17. A rule fixed in some bots only (2026-12-23)
- What happened: "बोलिए is not a yes", pay at any hour, Hindi toll-free digits and "stop after two failed sends" had reached the Post Due and Broken Promise bots, or only the spoken lines, but not every bot. My own checks passed because they tested only what I had changed.
- Rule: when the user gives a rule, search ALL bots for the old behaviour, including the instruction text, the analyser and every setting (two payments, credit-report openers, dates off, link off, after the call). List the bots it does not reach.
- Fixes create new clashes: the recheck of the first 16 fixes found about 25 more points, some caused by my own wording. After a round of fixes, recheck the fixes the same way before calling it done.
- Before publishing a change across bots, have reviewers who don't know my conclusions act out the calls. Include Settlement in two payments and its credit-report openers in every test run.

## Part 2: updating existing bots: what happened

| | Recover overdue EMIs | Settle in one or two payments |
|---|---|---|
| Source | live "NPA - Hindi" export | live "NPA 1 shot" and "NPA 2shots" exports |
| Approach | rebuilt from the export, with settings added as modules | our template patched towards live |
| Result | word for word at default settings | live core wording, all settings kept; one bot with a Payment plan setting |

### Recurring problems during the bot updates

1. **Edits that silently did nothing.** A text replace matched nothing because the template splits sentences by gender, payment structure or method. → Every replace asserts its count; find the exact template text first.
2. **Shared text changed other bots.** Core blocks and add-ons are shared by NPA bots, and Waiver nearly got Settlement's card names. → Copy shared pieces for the bot being changed; compare every bot against the published build.
3. **Template comments leaked into the prompt** (`<!-- core/… -->`). → Strip block headers when copying.
4. **1-shot showed 2-shot wording** ("two installments", "AFTER THE SPLIT"). → Wrap structure-specific text in its condition; test both structures.
5. **The analyser was left out of a rename**, and labels doubled ("CARD 3 (CARD 3)"). → Renames cover all 6 files; search for doubles afterwards.
6. **Setting values mistaken for core wording** (Airtel, the number, 8 AM). → Build our version with the live values before comparing.
7. **A setting didn't reach every line** (link channels in Hindi). → When a live line differs only by a value, make the setting reach it.
8. **A key overrode its switch.** Adding `disposition_reason_other_text` made the free-text switch useless. → Never add what a switch already controls; change the switch's default.
9. **A tool filter never ran**, because it read page state that the export script can't see. → Filter on the prompt itself.
10. **Decisions assumed instead of asked**: pronoun, variable names, end-call token, live naming, extra keys. → Ask every time (the table in the playbook).
11. **Tests were slowed or blocked by the environment**: a hook that couldn't start blocked every tool, and a hidden browser pane slowed test loops. → Wait and retry; show the pane during long runs.

12. **A switch reached some lines, not all** (branch off, part payments off, call-back off, calling hours, two-part plan). → After changing a setting, search the whole prompt AND the analyser for the words that setting controls, for every value, not just the default.
13. **Text for one plan stayed in another plan's analyser or examples.** → Test the analyser's examples with every value of a plan setting.
14. **A setting that is hidden still blocked the build, or a visible one did nothing.** → A blocker applies only while its control is visible; a control that changes nothing is hidden.
15. **"All fixed" was said too early.** The first round fixed the reported line, but the same idea stood in other words elsewhere (labels, analyser examples, English instructions). → After a fix, search for the idea, not the sentence, and let agents that did not write the fix recheck it before saying it is done.
16. **A fix introduced its own fault** (an empty branch/support line, an unfilled channel name). → Run the random-settings sweep after every build, before any agent or person sees it.
17. **A page fix broke "Load a saved setup"** because it used a name that exists only inside another function; the prompt sweep cannot see that. → After every change to the page code, load a saved setup for all 14 bots and compare the prompts, and check the console.
18. **Narrowing one row of a "first match wins" list sent the call to a wrong row** (a denied promise followed by an offer to pay). → After changing one row, walk the same call through every other row and the ranking rules, with the setting on and off.

---

## Part 3: rules already saved for future sessions

- No dialler name anywhere in the page.
- Always change the latest build.
- Never assume; test independently.
- Publish only on "Yes, publish", and update docs and `main` each time.
- Localhost runs only in the in-app browser, at 1280 × 800.
- Common controls are identical across all bots, including future ones: time picker, number preview, preview chips.
- 5 Buckets Copy gives all 5 sections under `#` headings, for every bot.
- Magic Port follows the plugin's format; Authorization is `Basic <base_64>`.
- Before updating a bot from a live export, read the playbook.
- A design rejected twice: show 2 or 3 options as real pictures and let the user pick.
- Asked to match another screen: open and use the real screen first, not only its code.
- Fix only what was confirmed; confirm each smaller report before changing it.
- Translate: detection covers every Indian language typed in English letters, and English words typed in every Indian script, in the source and in what comes back.
- Keys last 7 days, in that person's browser only. Never in the page, an export or a message.
- Split large work across several agents, each on its own files; people who did not write the code test it.
- A test must not sit out a real time limit: use a pretend clock and run suites side by side.
- Sarvam works on two languages at a time; the next starts when one is through its translation and Sarvam review.
- A value used by two screens (the pasted text, the job's files) needs its own name in each; a draft belongs to its line and language.
- Every fault a tester finds becomes a permanent test (`tests/translate/t7_attack.js`).
- A check that refuses bad translations is also tested with many correct ones: sister languages (Punjabi, Marathi, Gujarati) share words with Hindi.
- A key box needs its own Save: Save shows while the box differs from what is stored, then Test key takes its place. Key boxes keep plain text only, whatever is pasted.
- First run with the real service (23 Dec 2026, Pre Due low risk, Tamil, 34 requests): the pretend service hid faults. Sarvam mixes the nearby text ("w") into the answer and copies the ▢ sign; its review adds instructions to spoken lines and passes wrong meanings. Always try the real service before calling a translation change finished.
- Second real run (23 Dec 2026, Broken Promise, Tamil, firm, 72 requests): Sarvam pasted a ready tone phrase over a question to a third party ("do you know them?" became "payment is still pending, when will you pay?"), turned परसों into the day BEFORE yesterday, misspelled the company name everywhere, and said "link sent" for "sending the link". Phrases must never reach lines for another person; day words, names and sent/sending need their own checks.
- Third real run (23 Dec 2026, same Broken Promise bot, Tamil, warm, 60 requests): the same line can be right in one run and wrong in the next, so one good run proves nothing. परसों was wrong in both tones. New faults: "I will call later" became "you call later", a closing became a question right before the call ends, "sent" and "sending" swapped, "sir" added without knowing who the customer is, stray letters.
- Number words stay words when translating (owner's rule, 23 Dec 2026): toll-free, customer care and any other number spoken in words becomes number words of the new language, never digits. The page fills phone numbers in itself and turns stray digits back into words; the instructions say the same (guide.js rule 8).
- After every real translation run, read every line, not only the counts. The run with "0 digits, 4 lines need you" still had: "the matter may move ahead" as a court case, "नहीं रहे" (has died) as "is not here", a lost [time] placeholder, lost second halves, a badly spelled company name. Each is now fixed text or a check, with a test in tests/translate/t8_meaning.js.
- "मामला आगे बढ़ सकता है" may be translated as "may go to the next stage"; only a certain "will go" or a legal word is wrong.
- A new instruction can break something else: "leave out जी at the start" made a lone "जी" come back empty. After changing an instruction, run a real bot again.
- The reviewer must be told what the tone changes on purpose, or it disputes good lines and they land in "Needs you".
- Every exported file ends with its last line of text: no `---`, no blank lines (owner's rule, 23 Dec 2026). The comparison missed it because my "original" files had the same fault: check the export on its own, not only against the original.
- A phrase that points at another sentence (say "A" in place of "B") must be copied from the translated sentence, not translated separately, or the two stop matching.
- Rules about Hindi itself turn wrong when only their quoted words are translated: "ALWAYS रही हूँ, NEVER रहा हूँ" became the same Tamil words on both sides, and "जी after the name" became "yes after the name". The export rewrites these; read the rule lines of an export, not only the spoken ones.
- Result sections on the Translate page fold like the live view: first one open, the rest closed, and they stay as the user left them.
- Independent test of 24 Dec 2026 (14 bots, 532 findings): a word filter needs both lists. The first OTP check passed its own tests and still missed 28 of 53 ways to ask and blocked harmless "type your PIN" steps. Test with lines written by someone else, in Hindi, Hinglish and English, for both "must stop" and "must allow" (`tests/bots/steps.js`).
- When a rule changes in the bot, change it in the FAQs, the closes, the sample calls, their JSON records and the analyser in the same round. Each of the retests found the old rule alive in one of these.
- "Branch only" is its own case: check the call before opening, after closing, and on the offer's last day.
- A sample record that uses a setting's number must still be right for the smallest and largest value of that setting.
- When adding a hook to a test copy of the page, anchor it to exact text; a wrong place looks like a fault in the page.
- A table the bot reads from must say what to do outside its first and last row, and when the number is missing. If a live prompt has the gap, ask the owner before changing it and list the edits needed in the live prompt.
- A new "do not do this here" case must say what it wins over. The under-91-days rule was clear on its own, yet FAQs, the payment-link path and the settlement line still gave the amount. Search for every line that speaks an amount, a count or sends a link.
- A word that means "yes" can also be a verb (Marathi हो, Assamese হয়, Punjabi ਹਾਂ). Test the clean-up on questions as well as statements.
- A rule that takes something back (identity, a promise) needs an answer for each case: the same person, a new person, not sure, coming back, and what happens to everything agreed before. The first version of the identity rule missed four of these and let a wife pass as the customer.
- A trigger phrase can mean something else at another step: "गलत number है" is also a normal answer to the payment-link number check. Search every question in the prompt that the phrase could answer.
- An analyser note marked "check first" outranks everything below it. Say what it never replaces (death, self-harm, serious illness).
- When a sensitive case gets a line for before identity, give its milder sibling one too: serious illness was fixed, and "feeling unwell, no money" next to it still named the EMI.
- The pretend translation service must carry real words for "not", before, after and died; made-up letters hid that the check did nothing.

- A new way to pay or a "chosen" way needs a rule for changing it: the latest choice decides. "They chose the branch" without that sent a customer who said yes to the link back to the branch, again and again.
- A new flow (home pickup) must be traced through every route into the old one: the date handler, the pay-now step, the part-payment step, the read-back, the analyser, and English.
- "One day before" rules need their own words for the day before and the day itself.
- Don't add facts nobody gave: branches shut on Sundays, or a bot that knows the time.
- A new CSS class can already mean something on the page ("skip" is the hidden skip link). The text was in the page but not on the screen: look at a picture, don't only read the text.
- Show a status only where it was asked for. SKIPPED belongs in the step list during the run; an extra row on the finished screen was not wanted and had to be removed.
- The writer's own test set always looks perfect. Lines by another tester found 39 wrong answers accepted where the writer's set found none.
- Changing one rule is not enough: search the whole bot for every other line with the same idea. The four approved Recover overdue EMIs lines needed ten more edits in examples, FAQs and the "may say" list.
- An easy test line that works does not prove the service works: count failures of the real lines too, or a run sends thousands of requests for nothing (group 3, 24 Dec 2026).
- Loading an older file must never switch on something the old bot did not do. Carrying over branch hours made the bot start saying them.
- A timer of 0.7 s is not enough against double-clicks on a slow computer: also look at the browser's click count.
- Fixing agents add small things nobody asked for (a "Back to setup" link). Read every changed line for additions before merging.
