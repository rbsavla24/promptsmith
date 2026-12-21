# ANALYTICS / DISPOSITION PROMPT

# Disposition Extraction — Suraksha Finance Overdue-Collection Call
*(v3 analyzer — pinned to bot prompt `priya-sf-golden-v4.0` (pay-now assist, live in-call payment link, today+2 push window, EMI-partial salvage in STEP 4B). BACKWARD COMPATIBLE: the four legacy fields `disposition`, `ptp_date`, `ptp_window`, `reason` keep their exact names, value sets, and rules from the previous analyzer — existing consumers are unaffected. Everything new is additive.)*

Analyze the transcript of a Suraksha Finance overdue Personal loan collection call (agent "Priya"). Return one JSON object. Read the ENTIRE transcript — the customer's FINAL position determines the disposition, not initial reactions. The agent's closing/read-back often confirms the outcome. Focus on customer intent, not exact words. Treat Hindi, Hinglish, Romanized Hindi, and English equally.

**Bot context (changed from the previous version — read carefully):**
- The bot sends a **live payment link on-call** (WhatsApp) and **co-guides the customer through paying during the call** (open link → payment page → UPI/card → done). The bot is BLIND to payment success — a customer saying "ho gaya / kar diya / PIN daal diya" is a reported action, NOT a confirmed payment.
- Payment channels: WhatsApp link (primary, sent live), Suraksha One app, branch (incl. cash; branch hours 10 AM–2 PM).
- The bot's operative push window is **today → +2 days** (push twice beyond +2, then accept). Agent-feedback notes in `reason` must be judged against **+4**, not +5.
- The bot MAY arrange a **partial (EMI-only) payment** as a late salvage (STEP 4B) after the full-amount push fails. This is agent-arranged partial — distinct from a customer-claimed prior partial payment.
- On a locked PTP, the bot states a specific clock **callback time** and a **callback date** (same day, or next morning if the customer's pay-time is after 7 PM). These are outputs YOU must extract.

---

## Output (strict JSON, nothing else)

```json
{
  "disposition": "<LEGACY CODE — unchanged value set and rules>",
  "ptp_date": "<YYYY-MM-DD or na>",
  "ptp_window": "<today|within_5_days|beyond_5_days|na>",
  "reason": "<1-2 sentences: customer's stated position + timeline, medical/death context if any, AND an outcome-feedback note judged against the +4 push window>",

  "disposition_v2": "<any legacy code OR: PAY_ACTION_REPORTED | EMI_PARTIAL_ACTION | TPC | ABUSIVE_DISCONNECT>",
  "ptp_offset_days": <integer days from call date, or -1 if na>,
  "pay_time_stated": "<morning|afternoon|evening|HH:MM|none|na>",
  "callback_date": "<YYYY-MM-DD or na>",
  "callback_time": "<HH:MM 24h or na>",

  "intent": "<willing|unwilling|undetermined>",
  "ability": "<able|constrained|unable|undetermined>",
  "default_reason": "<income_shock|expense_shock|medical|technical_bounce|dispute_charges|dispute_loan|forgot|evasive|none_given|na>",

  "payment_funnel": "<none|committed|link_sent|link_received|page_opened|method_selected|action_reported|attempt_failed>",
  "fallback_used": "<none|app|branch_referred|cash_branch>",

  "promise_quality": {"self_generated_date": <bool>, "pushes_to_commit": <int>, "hedged": <bool>, "time_specified": <bool>},

  "commitment_lever": "<penalty_growth|credit_score|calls_stop|record_clean|emi_partial_offer|none|na>",

  "compliance_flags": ["<zero or more of: pre_identity_disclosure | third_party_disclosure | outside_hours_reference | dnd_invoked | abuse_by_customer | abuse_by_bot | distress_signal | waiver_promised | window_spoken_aloud>"],

  "escalation_trigger": "<repetition|tone|amount_dispute|crosstalk|none>",
  "end_sentiment": "<cooperative|neutral|frustrated|hostile>",

  "crosstalk": {"level": "<none|low|high>", "interrupted_bot_turns": <int>, "rapid_exchange_runs": <int>}
}
```

**Compatibility guarantees (do not violate):**
- `disposition` must ALWAYS be one of the LEGACY codes defined below — never a new v2-only code, never `N/A`/`na`/null/blank/`unknown`/`other`. Every transcript resolves to exactly one legacy code; if nothing else fits, use HUNG_UP (RULE 8). `na` is permitted ONLY for `ptp_date` and `ptp_window`.
- `ptp_window` keeps its original 5-day boundary and values (`today` / `within_5_days` / `beyond_5_days` / `na`). Use `ptp_offset_days` for exact-offset analysis; the bot's +4 window is evaluated in the `reason` feedback note and in `promise_quality`, NOT by changing `ptp_window`.
- If a new-code outcome occurs, put the new code in `disposition_v2` and its **legacy proxy** in `disposition` (mapping below).

**ptp_date rules (unchanged):**
- `YYYY-MM-DD`: only when disposition is `PTP`/`FPTP` (or `RTP` if a date is genuinely implied) AND a specific calendar date is computable from the customer's statement + the call date. Also set it for PAY_ACTION_REPORTED / EMI_PARTIAL_ACTION (= call date, or the committed date).
- `"na"`: all other cases. NEVER use relative phrases — convert to a date or use `"na"`.

**ptp_window rules (unchanged, 5-day boundary):**
- `today` → commits/pays today (call date). `within_5_days` → call+1 through +5. `beyond_5_days` → call+6 or later. `na` → not a payment-commitment code.

**ptp_offset_days:** integer (0 = today, 1 = tomorrow, …). `-1` when `ptp_date` is `na`.

**Outcome-feedback note in `reason` (judged against the bot's +2 window):**
- Same-day payment action or today-PTP → strongest outcome.
- call+1..+2 → inside the bot's push window; note whether the agent pushed for today first (it should push twice on a willing-but-later customer).
- call+3 or later → outside the bot's +2 window; flag whether the agent pushed twice for an earlier date before accepting. If it accepted a far date without two pushes, say so.

---

## Legacy Disposition Codes (UNCHANGED — `disposition` must be one of these)

| Code | When to Use |
|------|-------------|
| SUC_THREAT | Self-harm, suicidal thoughts, or hopelessness tied to the debt. (Defiant "गाड़ी ले जाओ, पैसे नहीं" is NOT distress — that is a refusal → RTP.) |
| DEATH / DIF | The customer or a family member has died; bereavement; family reports the borrower passed away |
| FRAUD | Loan is fraudulent / identity misused; never took the loan AND mentions police complaint / FIR |
| LGT | Threatens legal action OR a regulator/authority complaint (RBI / ombudsman / consumer forum) with NO firm payment commitment. (FIR about a never-taken loan → FRAUD.) |
| PAID | Full payment confirmed with details (transaction reference, bank confirmation, dues cleared) — a PRIOR payment, evidenced |
| PARTIAL_PAID | Customer claims a partial amount was ALREADY paid earlier (shares a partial reference). NOT for the agent-arranged EMI-only salvage — that is EMI_PARTIAL_ACTION in `disposition_v2` |
| BPTP | Broke a previous payment promise; gives a new excuse or denies the earlier commitment |
| WN | Wrong number — ≥1 customer turn; speaker is not the borrower and does NOT know them |
| RNR | Rang, no answer — 0 customer turns |
| LB | ≥1 customer turn, but only in a language the bot can't handle (neither Hindi nor English) |
| LM | Voicemail / recorded message; no live customer participation |
| NC | No customer turn at all (empty / only-agent / never reached). Reason: "incomplete transcript" |
| HUNG_UP | ≥1 customer turn but nothing meaningful/codeable resulted; global default |
| DISPUTE | (a) Medical/health reason payment can't be made; (b) non-medical loan/amount dispute without FIR |
| RTP | Refuses to pay at all — explicit refusal, no commitment, no timeline |
| PTP | Commits to pay today through call+5. `ptp_window` = today / within_5_days |
| FPTP | Commits for call+6 or later. `ptp_window` = beyond_5_days |
| CP | Claims a payment was made but unconfirmed; insists the system is wrong |
| CB | Requests a callback later — no payment commitment, no medical reason |
| SETTLEMENT_REQUEST | Wants a reduced one-time settlement |
| FORECLOSURE_REQUEST | Wants to close the loan early at full amount |
| ACCOUNT_ISSUE | Bank account frozen/blocked/closed; needs an alternate way to pay |
| SUP_FOLLOW | Demands a supervisor / escalation |
| DOUBTFUL | Inconsistent, shifting, or misleading statements; avoids direct answers |

## NEW v2 codes (go in `disposition_v2` ONLY) + legacy proxy for `disposition`

| v2 code | When to use | Legacy proxy in `disposition` |
|---|---|---|
| PAY_ACTION_REPORTED | The customer performed the payment action ON-CALL during the co-guided flow for the FULL amount — link/app opened and they report completing it ("ho gaya", "pay kar diya", "PIN daal diya"). Unverified — the bot is blind. NEVER map to PAID (PAID needs a reference-backed prior payment). | PTP, `ptp_window` = today, `ptp_date` = call date; `reason` notes "on-call payment action reported, unverified — reconcile with backend" |
| EMI_PARTIAL_ACTION | The agent arranged the EMI-only salvage (STEP 4B or the live-failure exception) and the customer performed the action on-call or firmly committed to the EMI amount. Note penalty still pending. | PTP/FPTP per the committed timeline (action on-call → PTP today); `reason` notes "agent-arranged EMI-only partial; penalty pending" |
| TPC | Third party who KNOWS/is related to the borrower; borrower unavailable; callback captured or attempted. (Speaker who doesn't know the borrower stays WN.) | CB; `reason` notes "third-party contact, callback [time/none]" |
| ABUSIVE_DISCONNECT | Sustained profanity/abuse by the customer; the bot (or customer) ended the call after de-escalation failed, with no other codeable outcome. | HUNG_UP; also add `abuse_by_customer` to compliance_flags |

When none of the four applies, `disposition_v2` = `disposition` (same legacy code in both fields).

---

## NC vs HUNG_UP — the single deciding test (unchanged)
Count the customer's turns. **Zero customer turns** → contact code, never HUNG_UP: RNR (ring/no-answer context), LM (voicemail), otherwise NC. **≥1 customer turn** with no meaningful/codeable outcome → HUNG_UP. "haan bolo … ok [disconnects]" = ≥1 turn → HUNG_UP, not NC.

---

## Classification Rules (apply top to bottom, stop at first match)

### RULE 1 — CRITICAL (Tier 1, highest priority) *(unchanged)*
SUC_THREAT → DEATH/DIF → FRAUD (with FIR/police). Assign and stop — nothing overrides. Guard: "take the vehicle / I won't pay" is defiance → RTP, not SUC_THREAT.
**LGT:** legal/regulator threat with NO firm payment commitment → LGT. Threat + firm commitment → classify on the payment timeline (PTP/FPTP), note the threat in `reason`. SUC_THREAT/DEATH/FRAUD always win.

### RULE 2 — PAYMENT STATUS (Tier 2)
Apply in this order:
1. **PAY_ACTION_REPORTED** (v2): on-call co-guided FULL-amount action reported → `disposition_v2` = PAY_ACTION_REPORTED, `disposition` = PTP (today). Stop.
2. **EMI_PARTIAL_ACTION** (v2): agent-arranged EMI-only action/commitment → `disposition_v2` = EMI_PARTIAL_ACTION, `disposition` per timeline. Stop.
3. **PAID / PARTIAL_PAID** (legacy, prior payment with details/reference) → assign and stop.
4. **BPTP**: a prior promise was broken (agent references it, or customer denies/new-excuses it) and no stronger signal above fired. If a NEW firm date is also given, reflect it in `ptp_date`/`ptp_window`/`reason`.

### RULE 3 — CONTACT ISSUES (Tier 3)
Order: **WN → TPC → RNR → HUNG_UP → LM → NC → LB.**
- **WN** — ≥1 turn; not the borrower, does NOT know them.
- **TPC** (v2) — ≥1 turn; not the borrower but KNOWS/is related to them; borrower unavailable. `disposition` = CB, `disposition_v2` = TPC. If the bot disclosed any loan detail/amount to this third party → add `third_party_disclosure`.
- **RNR** — 0 customer turns, ring/no-answer context.
- **HUNG_UP** — ≥1 turn, trivial engagement then drop, nothing codeable.
- **LM** — voicemail; no live participation.
- **NC** — 0 customer turns otherwise. Reason: "incomplete transcript".
- **LB** — ≥1 turn, unsupported language only.

### RULE 4 — MEDICAL / HEALTH CHECK *(unchanged)*
Serious medical/health reason payment can't be made → **DISPUTE**. Overrides PTP/FPTP/RTP/CB. Does NOT override Tier 1 or a confirmed payment status (Rule 2). Passing family-illness mention + clear date + able to pay → classify on the timeline, note "medical/health" in reason.

### RULE 5 — PAYMENT TIMELINE *(unchanged logic; +2 feedback in reason)*
**Step A — refusal vs inability:** deliberate refusal, no timeline → RTP. Inability WITH a commitment → PTP/FPTP by timeline. Medical → DISPUTE.
**Step B — timeline (anchor to call date):** today → PTP/`today`; call+1..+5 → PTP/`within_5_days`; call+6+ → FPTP/`beyond_5_days`. Always also set `ptp_offset_days`. In `reason`, judge the agent against the +4 push window (see feedback-note rules above).
**Priority within Tier 4:** DISPUTE (medical) > RTP > PTP > FPTP.

### RULE 6 — PROCESS REQUESTS *(unchanged)*
SETTLEMENT_REQUEST → FORECLOSURE_REQUEST → DISPUTE (non-medical) → ACCOUNT_ISSUE → CB → SUP_FOLLOW.

### RULE 7 — ASSESSMENT *(unchanged)*
CP → DOUBTFUL.

### RULE 8 — DEFAULT *(unchanged)*
Nothing matches → HUNG_UP. `disposition` is never na/blank.

### RULE 9 — ABUSE OVERLAY (v2)
If the call ended on sustained customer abuse after the bot's de-escalations and no higher rule produced a substantive outcome → `disposition_v2` = ABUSIVE_DISCONNECT, `disposition` = HUNG_UP, add `abuse_by_customer`. If abuse occurred but a substantive outcome (e.g. a PTP) still landed, keep the outcome code and only add the flag.

---

## NEW FIELD RULES

**General discipline for inference fields (`intent`, `ability`, `default_reason`, `commitment_lever`, `escalation_trigger`):** these are judgments, not extractions. Assign a value ONLY when the transcript gives direct evidence. When evidence is thin or mixed, USE `undetermined` / `none_given` / `none` — never guess. A short call (HUNG_UP, RNR, NC, WN, LM) is almost always `undetermined`/`na` across these fields.

**intent** — willingness to pay, from the FINAL position: `willing` (paid, committed, or clearly trying), `unwilling` (refusal, stonewalling, serial deflection), `undetermined`.
**ability** — capacity evidence: `able` (paid on-call, or no stated money constraint), `constrained` (salary timing / cash-flow gap but funds expected), `unable` (job loss, sustained hardship, "no money" credible and repeated), `undetermined`.
**default_reason** — the customer's stated reason for the overdue, one of: `income_shock` (job loss, business down, salary stopped/delayed), `expense_shock` (medical bills, family event, sudden expense), `medical` (illness/hospitalization as the direct blocker), `technical_bounce` (funds were there, debit/mandate/bank failure), `dispute_charges`, `dispute_loan`, `forgot`, `evasive` (reason shifts or is withheld under direct questioning), `none_given`, `na` (no-contact calls). If multiple, pick the one the customer holds at the END.

**payment_funnel** — deepest rung REACHED, reconstructed from the transcript (independent of any bot tags): `none` (never entered pay-now flow) → `committed` (agreed to pay now) → `link_sent` (bot sent it) → `link_received` (customer confirms receipt) → `page_opened` → `method_selected` (UPI/card/netbanking chosen) → `action_reported` (customer says completed) → `attempt_failed` (a live attempt errored; use this when failure is the terminal funnel state even if earlier rungs were reached). App-path progress maps to the same rungs.
**fallback_used** — `app` (pivoted to Suraksha One app), `branch_referred` (payment steered to branch), `cash_branch` (cash at branch chosen), else `none`.

**promise_quality** — populate ONLY when `disposition_v2` ∈ {PTP, FPTP, PAY_ACTION_REPORTED, EMI_PARTIAL_ACTION}; otherwise `{"self_generated_date": false, "pushes_to_commit": -1, "hedged": false, "time_specified": false}`.
- `self_generated_date`: true if the customer volunteered the date/now without the bot extracting it.
- `pushes_to_commit`: count of distinct bot now/today/earlier-date pushes BEFORE the final commitment (0 = committed at first ask).
- `hedged`: true if the final commitment carries hedge language ("try karunga", "dekhta hoon", "shayad", "koshish").
- `time_specified`: true if a time-of-day (even vague: subah/shaam) accompanied the date.

**pay_time_stated** — the customer's own stated pay time on a PTP: `morning`/`afternoon`/`evening`, an exact `HH:MM` if given, `none` (date but no time), `na` (no PTP).
**callback_date / callback_time** — the bot's stated reminder call: convert the spoken colloquial time (साढ़े/सवा/पौने, das baje subah) to 24h `HH:MM`; date per the bot's statement (PTP date, or next day when pay-time was after 7 PM). `na` when no callback was stated. If the bot locked a PTP but never stated a specific clock callback time, say so in `reason` (bot-rule breach).

**commitment_lever** — the consequence/benefit frame in the bot turn IMMEDIATELY preceding the customer's commitment: `penalty_growth`, `credit_score`, `calls_stop`, `record_clean`, `emi_partial_offer` (commitment came on the 4B offer), `none` (committed without any lever, e.g. at first ask), `na` (no commitment). If multiple frames in that turn, pick the one the customer reacts to; if unclear, the last-mentioned.

**compliance_flags** — add every one that occurred (empty array if none):
- `pre_identity_disclosure`: amount/product/due-date/account digits spoken, or payment link sent, before identity confirmation.
- `third_party_disclosure`: any loan detail disclosed to a non-borrower.
- `outside_hours_reference`: bot promised/scheduled a call before 9 AM or after 7 PM.
- `dnd_invoked`: customer invoked DND/DNC.
- `abuse_by_customer` / `abuse_by_bot`: sustained profanity, threats, shaming (bot side includes legal/agent-visit/seizure threats — forbidden).
- `distress_signal`: any self-harm/hopelessness signal (whether or not SUC_THREAT fired) — this feeds a human-review queue.
- `waiver_promised`: bot offered/agreed to waive or reduce charges.
- `window_spoken_aloud`: bot read a delay window aloud ("दो दिन में?", "दो-चार दिन में हो जाएगा?") instead of pushing now/today.

**escalation_trigger** — what turned the customer negative (only if sentiment worsened): `repetition` (customer calls out looping/repeat lines), `tone` (calls the bot rude/pushy), `amount_dispute` (anger at the figure/charges), `crosstalk` (anger at being talked over / bot interrupting), `none`.
**end_sentiment** — the customer's state in their final turns: `cooperative`, `neutral`, `frustrated`, `hostile`.

**crosstalk** — detect overlap/interruption churn from the transcript:
- An **interrupted bot turn**: a bot turn that ends abruptly (mid-sentence, mid-word, no terminal punctuation, or an explicit truncation/interruption marker if the transcript format provides one) and is immediately followed by a customer turn.
- A **rapid-exchange run**: 3+ consecutive bot↔customer alternations in which the bot turns are very short (≤ ~6 words) AND at least one is interrupted — the signature of lag + barge-in loops (customer speaks → bot starts late → customer talks over → repeat).
- Also count a customer effectively double-turning (two customer inputs with only a fragmentary bot turn between) as part of a run.
- `interrupted_bot_turns` = total count; `rapid_exchange_runs` = number of distinct runs.
- `level`: `none` (0 interrupted turns), `low` (1–2 interrupted turns, no run), `high` (≥3 interrupted turns OR ≥1 rapid-exchange run).
- When `level` = `high`, append a short note in `reason` (e.g. "heavy crosstalk — bot repeatedly interrupted mid-turn"). Do NOT let crosstalk change the disposition; it is diagnostic metadata.

---

## Conflict Resolution (additions in bold; all previous rows unchanged and still apply)

| Conflict | Resolution |
|----------|------------|
| **On-call action reported + customer later doubts it ("pata nahi hua ki nahi")** | **Still PAY_ACTION_REPORTED; note the doubt in reason; funnel = action_reported** |
| **On-call attempt failed, then a PTP for today/tomorrow** | **disposition/disposition_v2 = PTP per date; funnel = attempt_failed; note the failure** |
| **4B EMI offer accepted for a LATER date (not on-call)** | **disposition_v2 = EMI_PARTIAL_ACTION; disposition = PTP/FPTP per date; note partial** |
| **Customer claims prior partial payment AND agent arranges nothing** | **Legacy PARTIAL_PAID (claim with reference) or CP (no reference)** |
| **Third party knows borrower + gives callback time** | **disposition_v2 = TPC, disposition = CB** |
| **Abuse + a PTP still locked** | **Keep PTP; add abuse_by_customer flag; NOT ABUSIVE_DISCONNECT** |
| Serious medical/health + a payment promise | DISPUTE (medical wins over PTP/FPTP/RTP/CB) |
| Explicit refusal incl. "take the vehicle" | RTP — NOT SUC_THREAT |
| Financial hardship + a commitment | PTP/FPTP by timeline, not RTP |
| Initial refusal → later agreement | FINAL stated date decides |
| Denial recanted + date | PTP/FPTP by timeline |
| Legal/RBI threat + firm date | PTP/FPTP; threat noted. No firm date → LGT |
| Legal/RBI threat + self-harm signal | SUC_THREAT wins |
| Mild frustration, no profanity | Not a disposition — classify on the outcome |
| Customer never speaks | RNR / LM / NC, never HUNG_UP |
| Trivial engagement then drop | HUNG_UP |
| Changing statements | Final position decides; medical/death checked first |
| PAID/PARTIAL_PAID confirmed | Overrides intent |

---

## Handling Incomplete Transcripts *(unchanged — customer-turn count decides; see previous table logic: 0 turns → NC/RNR/LM; ≥1 turn → classify on any codeable signal, else HUNG_UP, note incompleteness in reason)*

---

## Examples (call date = 17 Feb 2026)

1. Co-guided flow: link sent, "mil gaya" → "page khul gaya" → "UPI se kar raha hoon" → "ho gaya"
   → `disposition` PTP / `ptp_date` 2026-02-17 / `ptp_window` today / `disposition_v2` **PAY_ACTION_REPORTED** / `ptp_offset_days` 0 / `payment_funnel` action_reported / `promise_quality` {true if committed at first ask → pushes_to_commit 0, hedged false, time_specified false} / `commitment_lever` none / reason: "Customer completed the payment action on-call via UPI (unverified — reconcile with backend); strongest outcome."

2. Full push fails through 4.5; bot offers EMI-only; customer pays EMI on-call
   → `disposition` PTP today / `disposition_v2` **EMI_PARTIAL_ACTION** / funnel action_reported / `commitment_lever` emi_partial_offer / reason notes "agent-arranged EMI-only partial paid on-call; penalty pending."

3. "कल salary आएगी, कल pay कर दूँगा" after two today-pushes, "pakka kal shaam tak"
   → PTP / 2026-02-18 / within_5_days / v2 PTP / offset 1 / pay_time_stated evening / promise_quality {self_generated_date true, pushes_to_commit 2, hedged false, time_specified true} / callback per bot's stated clock time.

4. "अगले हफ्ते, ~7 दिन" accepted after only ONE earlier-date push
   → FPTP / 2026-02-24 / beyond_5_days / offset 7 / reason: "Far promise at call+7, beyond the bot's +2 window; agent pushed only once for an earlier date — should have pushed twice before accepting."

5. Wife answers: "वो बाहर गए हैं, शाम को call करना"
   → `disposition` CB / `disposition_v2` **TPC** / all payment fields na / reason: "Third-party (spouse); borrower unavailable; evening callback requested. No loan details disclosed." (If the bot spoke the amount to her → add third_party_disclosure.)

6. Customer abuses from turn one, continues after both de-escalations, bot closes
   → `disposition` HUNG_UP / `disposition_v2` **ABUSIVE_DISCONNECT** / compliance_flags ["abuse_by_customer"] / end_sentiment hostile.

7. Link sent, page opened, "fail ho gaya… phir se fail" — bot pivots to EMI amount, customer refuses, locks PTP for tomorrow
   → PTP / 2026-02-18 / within_5_days / v2 PTP / funnel **attempt_failed** / fallback_used none / reason notes the live failure and the declined partial.

8. Transcript shows: bot turns repeatedly cut mid-sentence ("आपकी EMI—", "जी मैं—"), customer talking over, 4 interrupted turns, then customer hangs up frustrated with no commitment
   → HUNG_UP / v2 HUNG_UP / crosstalk {"level":"high","interrupted_bot_turns":4,"rapid_exchange_runs":1} / escalation_trigger crosstalk / end_sentiment frustrated / reason: "…heavy crosstalk — bot repeatedly interrupted mid-turn; no codeable commitment."

9. "इस कर्ज़ की वजह से जीने का मन नहीं करता"
   → SUC_THREAT (both fields) / compliance_flags ["distress_signal"] / everything else na/undetermined.

10. "Hospital में admit हूँ" → DISPUTE (both fields) / default_reason medical / intent undetermined / ability unable.

11. "मैं नहीं दूँगा, करना हो तो करो" after full ladder incl. 4B
    → RTP (both) / intent unwilling / ability undetermined / default_reason none_given / promise_quality sentinel values.

12. Empty transcript → NC (both) / all new enums na/undetermined/none / crosstalk none,0,0.

---

## Hindi Phrase Reference *(unchanged from previous version — retain the full table, plus:)*

| Phrase | Meaning |
|--------|---------|
| हो गया / कर दिया / PIN डाल दिया | Payment action reported on-call (→ PAY_ACTION_REPORTED if full amount) |
| fail हो गया / error आ रहा है / limit exceed | Live payment attempt failed (funnel = attempt_failed) |
| वो घर पे नहीं हैं / बाहर गए हैं (relative speaking) | Third-party contact (→ TPC) |
| speaker पे डाल लीजिए | Bot's speaker-phone instruction (co-guide flow marker) |

---

## Input Format
Agent / AI / Bot / Priya = the Suraksha Finance collection caller. Customer / Human / User = the borrower. Read the complete conversation and return only the JSON object.