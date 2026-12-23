# Changelog

## Unreleased
- Fixes from an independent review of all 14 bots (`tools/review_fixes.py`; Recover overdue EMIs unchanged):
  - Tools: the Post Due and Broken Promise standard close ends the call; the "one extra discount" line that sends the link carries the tool; the credit-report openers offer the link instead of claiming to send it.
  - Link: sent once wherever it was sent; a retry is the one resend (Settlement, one extra discount, Pre Due pay now); after a second failure the link is not mentioned again; Legal has a step that sends it.
  - Identity: "बोलिए" / "बताओ" is not a yes in Pre Due, Settlement, one extra discount and Legal. A relative asking Legal for a call later hears nothing about a payment.
  - Settlement and one extra discount: payment is accepted at any hour; after seven the bot calls the next morning. The toll-free number is spoken in the language of the call.
  - Post Due and Broken Promise: no push once a date is agreed; a goodbye for calls without a date; a date that is too far goes back to the steps even when dates are not accepted; cash today does not send a link.
  - Pre Due: a date after the due date gets the consequence once, then the remaining steps and the normal close. Silence before identity ends politely.
  - After a recheck: a link that arrives but does not open goes to the app; silence or a question after an agreed date brings no push; cash today never sends a link in Broken Promise; a link that never arrived is not mentioned again, in the FAQ too; the analysers can record the next-morning call. "BOTH" is never spoken.
- Tools inside the spoken line (`tools/tool_calls.py`, last prompt step of the build), every bot except Recover overdue EMIs, which follows the live prompt:
  - every written close ends with `@||end_call||` inside its quotes, no brackets; it replaces `[END CALL]`, `[END]` and `[@||end_call||]`. Notes stay outside the quotes. "END" as a word reads "end the call".
  - a line that sends the link carries `@||send_payment_link||` right after "भेज रही हूँ"; lines that only offer it, or say it has already gone, carry no tool. The Pre Due resend and auto-debit registration tools sit in their lines the same way.
  - each bot is told to say only the words and never the tool name, and that only the tool ends the call. Settlement bots: Link Step 1 no longer sends again when the line before it already sent.
- Independent prompt check, fixes (`tools/prompt_fixes.py`, last step of every build; it stops the build if a passage is missing):
  - Post Due and Broken Promise, payment link: the bot tracks `link_sent` and says the link went only when it did; lines that say it is being sent now send it; one resend, no third send; clients whose link goes after the call get their own wording everywhere.
  - Post Due and Broken Promise, identity: "बोलिए" / "बताओ" no longer confirm identity; the bounce answer, off-topic lines and "who are you" name nothing before identity.
  - Post Due analyser: the promise window and push/accept rules follow the settings (no fixed +4). Broken Promise analyser: today's date as `@((greetings.date))`; `pay_now` fits the link setting.
  - Post Due Bucket 3: the closing line keeps its goodbye with field visits on. Read-back with the link off no longer repeats "से कर दीजिएगा".
  - Pre Due: customer name written `@{{callee_name}}` everywhere and follows the chosen name variable; link error goes to the resend step; `bank_acc_last4` listed; "voice assistant" is never said.
  - Settle with one extra discount: the opener says the settlement amount; the hospital case asks its question. Settlement, Waiver, Legal: care number in Hindi digits in Hindi lines; analysers use `{{transcript}}` and `{{call_datetime_ist}}` as in the live exports.
  - Post Due and Broken Promise, after a date is agreed: a pay-time after 7 PM is accepted and the bot says it will call the next day ("अगले दिन"); the 9 AM–7 PM window limits only the bot's own calls. A locked date ends the pushing and goes to the close; only a date that is too far returns to the ladder.
  - Recover overdue EMIs: unchanged, word for word.
- All bots: variables, today's date and the payment-link action are written without backticks (Pre Due, Post Due, Broken Promise; the analyser in Broken Promise and Settlement). Wording unchanged. `tools/untick_vars.py` enforces it in every build.
- NPA bots: the preview shows "+ Add …" chips for empty settings (company, bot's name, care number, partner store, app…), like the other bots; a chip jumps to its field. Prompts and exports unchanged.
- Playbook: preview chips are a required check for updated and new bots.
- Pre Due: switches the chosen bot already decides are no longer shown (High-risk posture on the Low/High risk bots, Auto-debit (NACH) on all four); the Any risk bot keeps High-risk posture.
- Magic Port export: stamped for PromptPort 5.9.6 (format 1 unchanged; all 14 bots checked with the 5.9.6 import code).
- Docs: docs/LIVE_UPDATE_PLAYBOOK.md, how to update a bot from a live export, with tools/live_update/ comparison scripts.
- Settle in one or two payments: core wording follows the live "NPA 1 shot / 2shots - New(Hindi) - PL" exports — CARD 1–4, live Hindi lines (आप-wording, "क्या मैं … जी से बात कर रहा/रही हूँ?"), the hospital comfort question, PATH HUMAN / STEP 1 references, [individually] digit cues, "refreshed every morning", times spoken in words. Kept: gender-neutral customer, PromptSmith variable names, @||end_call||. Fixed: 2-shot figures list named the first installment twice.
- Settle in one or two payments, review fixes: no installment/split wording in 1-shot (R2–R4 pack, ask set); store lines only with cash at a partner store; link-channel setting reaches every Hindi/English line; trigger-lane sentence only with the trigger on; female voice forms in the new-credit lanes; old card names gone from the analyser and add-ons (Waiver keeps its own); missing space with cash off.
- Settle in one or two payments, exports: Magic Port ZIP carries the live send_payment_link tool (placeholder Authorization, dropped when the prompt has no link) and webhook; analysis keys match the live export (ptp_time, disposition_v2; disposition_reason_other_text via the free-text switch, now on by default for this bot).
- NPA bots: the "# File 2 - Objective" heading is kept with auto-detect language (all NPA bots).
- No sign-off or approval gates anywhere. Pre-due, Post-due and Broken Promise bots: the compliance sign-off notes, tags, counts, reminder and dialog are gone (they never changed the prompt). NPA bots: add-ons and credit-report situations work as soon as they are on, with no approval reference; approval fields, tags, dialog and blockers are removed, and the build lists no approvals. Prompts are identical to the previous build with approvals given (checked on every add-on and 123 regression cases).
- NPA bots: time pickers (calling hours, branch hours) stack one per row so the hour, minutes and AM/PM always fit.
- NPA bots: the bot's name starts empty (no prefilled "Asha"). Recover overdue EMIs: "Bot's name in English" is removed; the English-switch line and the analyser use the bot's name.
- Analyser Variables file ends with a line break, matching the PromptPort keys export byte for byte in layout.
- Review page: the Analyser Variables row's Copy and Download buttons use the same small icons as the rows above, so all three rows line up.
- Live preview header, every bot: Bot / Analyser toggle and the action button on one row, lined up with the section cards; caption below reads "N Variables · N Tools" (tools the bot calls) on Bot and the word count on Analyser. Removed: the "Live preview" title, the hide button, the change note, the line count, "5 sections" and "Show removed parts". Narrow screens drop "(.zip)" from the button.
- Analyser tab matches the Bot tab: one "Post Call Analyser" card with copy and download icons, and a Copy button in the header; both copy the analyser for the current settings as Markdown.
- Review page: Files and Checks start beside Your settings and stay in view while scrolling (no clipping).
- Review page: new "Analyser Variables" row under the Magic Port group (N keys, Copy, Download). Download gives a ZIP with post-call-analysis-keys.json in the PromptPort keys-export format, the same keys as the Magic Port ZIP.
- Review page: the Files and Checks column ends level with Your settings and is never cut off (no inner scroll).
- NPA bots: the company-name spelling check no longer flags ALL-CAPS step names (THE TEST, THE LOCK…) when the company name is the same word, e.g. "test". Real case slips are still caught. Prompt text unchanged.
- Recover overdue EMIs is fully configurable in 8 groups: Company and bot, Customer care, Customer data, Calling hours, Settlement, Ways to pay, Call behaviour, Collection rules. Defaults are still the live "NPA - Hindi" text word for word; every setting changes the prompt and the analyser together. Tested on 20 page builds and about 250 offline combinations, with an independent review; the analyser stays under 5,000 words in all 3,024 measured combinations. The name variable is now just `callee_name` or `customer_name`. Other 13 bots unchanged.
- Same controls in every bot: all NPA time fields (calling hours, branch hours) use the hour / minutes / AM-PM picker, with the spoken Hindi shown for quarter and half hours too, and the customer-care number shows how the bot says it in Hindi and English.
- Recover overdue EMIs (NPA, no offer) is now the live "NPA - Hindi" bot: its prompt and Post Call Analyser word for word (4,808 words), 78 analysis keys, and in Magic Port its `send_payment_link` tool (Authorization `Basic <base_64>`) and webhook. New settings: company and bot names with English versions, bot voice Female / Male (customer always gender-neutral), variable names `callee_name…` or `customer_name…`, loan product from your system or typed, care number read in the call's language. The old template's offer, hours and payment settings and its settlement add-on no longer apply to this bot. Other 13 bots unchanged.
- Review page: the Post Call Analyser row shows its word count, counted the way the voice panel counts it (split on whitespace). Over 5,000 words it turns red and Checks warns to shorten it before pasting; the build is not blocked.
- Magic Port ZIP matches the PromptPort plugin's own export: languages `hi-IN`/`en-IN`, analysis keys with lowercase types and a `default`, source names PromptSmith with its build date and template id, and a `README-magicport.txt`. Variables stay: every variable the prompt uses, plus `client_loan_id` always.
- Pre Due, Post Due and Broken Promise bots: the date token is `@((greetings.date))` (the pre-call `greetings` tool's value, as the NPA bots and live Ringg bots use), not the `@{{greetings.date}}` variable, which doesn't exist on Ringg. Analysers unchanged.
- Home: search box and the Load a saved setup / Start a new bot buttons sit on one row, the same height; the bot count ("14 bots", or "N matches" while searching) is inside the search box.
- Home: the "Your voice bots" title, its intro line and the Live tags on bot cards are removed; the count reads "14 bots".
- Every section of every bot now goes through a Markdown tidy (formatting only, words untouched): headings inside a section start at `##`, ALL-CAPS label lines become `##` headings, a blank line around each heading, no double blank lines. Guarded in build.py.
- Markdown tidy also: `·` fake bullets become `-` bullets, a bare `<N>` is escaped so it isn't eaten as an HTML tag, a stray `.` after a table row is dropped, and lists get a blank line after a paragraph (so items like `5.` render as list items).

- Copy on the 5 Buckets ZIP row now gives all five sections under `#` headings (First Message, Objective, Response Guidelines, Conversation Flow, FAQs), matching the PromptPort plugin's 2-bucket Main Prompt below First Message. A build check and `tests/pw_copy.js` keep it that way for every bot, including new ones.
- "Your bots" removed from the header path on every page; the PromptSmith logo goes home.

## v1.0.0 — 2026-12-21

First release.

- One offline builder for 14 collections voice bots in four families: Pre-due PDM (4), Post-due Ultra Pushy (3), BPTP Ultra Pushy (3), and written-off / long-overdue NPA (4: settlement, waiver, stabilize, legal).
- Guided "Start a new bot" questions; set-up with live bot and analyzer preview and a note of what each change did; sign-offs for review-gated settings; Review & build with per-file copy/download, Ringg zip, and save/load setup.
- Prompts lifted verbatim from the UP/BPTP Bot Assembly Bench v9.68 and the NPA Voice Bot Prompt Builder; parity proven byte-for-byte (UP 21, BPTP 22, PDM 34, NPA 37 configurations).
- Fixed: corrupted `XXNOMATCHXX` refusal-close line in Post-due Bucket X.
- Changed: link actions use `@||send_payment_link||`, `@||resend_payment_link||`, `@||send_nach_registration_link||`.
- Known, carried over from the source builders: UP and BPTP produce 6 Ringg files (variables at the end of `5_FAQs.md`); NPA flags a one-letter company name in its casing check; NPA's settlement notice ladder and softer-wording add-ons cannot be on together.
