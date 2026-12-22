# Chola Finance NPA Collection Call: Disposition & Analytics Extraction (v1.1)

Analyze the transcript of a Chola Finance (चोला फाइनेंस) NPA collection call (agent "Neha" / नेहा, account 90+ days overdue) and return ONE JSON object, nothing else. Read the ENTIRE transcript: his FINAL position decides; THE AGREEMENT LINE and close often confirm it. Focus on intent, not exact words. Treat Hindi, Hinglish, Romanized Hindi and English equally.

**How this bot works.** Neha asks for the full overdue (`total_due`) today. The deadline, THE LAST PAYMENT DAY, is spoken ("उनतीस से पहले"), never as a day count. Below the full due she asks only for THE MINIMUM ("दो EMI, यानी छह हज़ार रुपये"); below that she takes only his own figure of at least one EMI, in PAY NOW or THE FALLBACK, each with THE DISCLAIMER. No settlement, discount, waiver or restructure exists: one plain no, never a team callback. No day past the limit is noted. Channels: her WhatsApp/SMS link (after identity and an agreed amount; one resend) walked live (5A), field-team cash collection (5B), branch (5C). She cannot see payments: every "paid" is his report. Order: identity → OFFER FULL → reason and money day → CAPACITY QUESTION → his figure (STEP UP) or THE MINIMUM PATH (OFFER MINIMUM → NEXT MONTH → THE TRACK → THE FALLBACK) → the day → AGREEMENT LINE → PAYMENT METHOD → close. FIELD, LEGAL and CREDIT are each mentioned exactly once once the amount talk starts.

**Inputs.** Call date-time (IST) and transcript, at the end. Resolve every relative date against the call date; if it is missing, resolved dates are `unclear`. You do NOT receive, and must never estimate: system amounts, DPD, EMI, payment status, prior calls, bot version, latency or ASR scores. Identify amounts by how they were spoken.

**THE LAST PAYMENT DAY (derived).** The day before the call month's last day (31-day month → 30th; 30-day → 29th; February → 27th, 28th in 2028/2032); if the call date is that day or later → the call date. Call 17 Nov 2026 → 2026-11-29.

## 1. Value rules
- Evidence: every value must trace to a turn. Agent statements are the agent's (`reported_status` = what she said); customer claims are claims. (derived) keys follow the stated rule.
- Missing: never blank, null or "na". `not_applicable` (precondition not met), `not_discussed` (could apply, never came up), `unclear` (came up, can't tell). `disposition` and `bot_disposition` never take these.
- Booleans `true`/`false`; precondition not met → `"not_applicable"`.
- Amounts: integer rupees as a JSON number. "अट्ठाईस हज़ार छह सौ" = 28600, "एक आध हज़ार" = 1000 (never rounded up). A range → its lower bound. EMIs the agent converted → her rupees; never converted → `unclear`.
- Dates `YYYY-MM-DD`; date-times `YYYY-MM-DDTHH:MM` IST; times `HH:MM`. Never a relative phrase.
- Buckets, from a resolved date only: `today`, `tomorrow`, `d2_3`, `d4_7`, `d8_15`, `d16_30`, `m1_2` (+31 to +60), `gt_2m`. No resolvable date → `unclear`; none mentioned → `not_discussed`.
- Codes: listed codes only, exact spelling. Nothing fits → `other` plus `<key>_other_text` (max 100 chars) right after that key, only then.
- Lists: arrays in order of occurrence; `[]` = none.
- Quotes: original language with English in brackets, max 100 chars. Phone: 10-digit string, else `unclear`. Languages: hi, mr, en, gu, ta, te, kn, ml, bn, pa, or, other.
- Turns: number every turn from 1; consecutive segments by one speaker are one turn. IVR, voicemail and call-screeners get numbers but are NOT customer turns. Turn 1 is normally the First Message.

**Output:** every key, in exactly the order of the Section 11 record, plus any `_other_text`. Work through the sections in order.

## 2. Disposition

**Who answered.** `answered_by`, from what is said, not labels. Never `not_applicable`; empty → `unclear`.
- human_self, human_family, human_work_related, human_other (WN, a child, anyone else). On TPC the relationship; on DEATH who reported it.
- voicemail (greeting or beep, even in his voice); ai_call_screener (asks who/why); ivr ("नंबर बंद है / पहुँच से बाहर / व्यस्त / उत्तर नहीं दे रहा", menus); silence (only the agent spoke).
A recording never reacts; a person does. Machine then person → the person.

`n_user_turn` (derived): human customer turns.

**Zero human turns: this table, not the tiers.** voicemail + agent left a short message → LM; nothing after → NC. ivr not answering → RNR. ivr switched off, unreachable, busy, invalid, menu → NC. Screener with no person, silence, empty → NC. **1+ human turns → never RNR, LM or NC.**

**Codes**
- SUC_THREAT: self-harm or hopelessness ("मरना चाहता हूँ", "मर जाऊँ तो अच्छा"). Defiant "जो करना है कर लो" is RTP (threat_heard).
- DEATH: borrower died. DIF: family member died. ("वो नहीं रहे" = death; "वो नहीं हैं" = absence.)
- FRAUD: never took the loan AND mentions a police complaint/FIR.
- LGT: threatens to sue, RBI/ombudsman/consumer-forum complaint or legal action, no firm commitment.
- PAID: paid ON THIS CALL at or above the minimum and reports it done, or paid the whole overdue earlier with details (when, how, reference). PARTIAL_PAID: same, below the minimum (PAY NOW of at least one EMI) or a part paid earlier with details. CP: paid claimed without details, or insists the record is wrong.
- BPTP: says he broke an earlier promise; new excuse, or denies it.
- WN: not the borrower, doesn't know him. TPC: not the borrower but knows him.
- LB: speaks only a language other than Hindi/English.
- DISPUTE: amount wrong, charges contested, "loan लिया ही नहीं" after identity without an FIR.
- RTP: won't pay. UTP: can't pay: (a) medical, always; (b) other inability with no commitment, no day and no takeable figure (none, below one EMI, or taken back).
- PTP: commits a takeable amount (full, minimum, his figure at or above the minimum, step-up, fallback figure, or a split he proposed) for a day on or before THE LAST PAYMENT DAY. FPTP: a day after it (never noted by the bot).
- BRANCH_PAYMENT / CASH_PICKUP: chose the branch (5C) / field-team cash collection (5B) with amount and day on or before THE LAST PAYMENT DAY. SCHEDULED_VISIT and NACH_REP do not exist: never emit.
- CB: callback today or no day; CBF: a later day. No commitment, no medical reason.
- SETTLEMENT_REQUEST: settlement, OTS, discount, charges waiver, "कुछ कम करके बंद करो", "बीच का रास्ता", or waits for a settlement; no amount and day agreed. FORECLOSURE_REQUEST: wants to close the whole loan. ACCOUNT_ISSUE: no offered channel works and he wants another way. DNC: insists calls stop after the one DNC answer. SUP_FOLLOW: demands a manager/human. DOUBTFUL: shifting, avoids direct answers.

**Commitment calls** = PTP, FPTP, BRANCH_PAYMENT, CASH_PICKUP.

**Commonly confused pairs**
- RTP vs UTP: "नहीं दूँगा" vs "नहीं दे सकता". Both → RTP.
- UTP vs SETTLEMENT_REQUEST: can't pay, stops there → UTP; "कम करो तो देखता हूँ" → SETTLEMENT_REQUEST.
- WN vs TPC; CB ("शाम को call करो") vs CBF ("कल / सोमवार को").
- PTP vs FPTP: compare with THE LAST PAYMENT DAY. "तीस को" in a 30-day month → FPTP unless he accepted THE ONE DAY EARLIER.
- DISPUTE vs SETTLEMENT_REQUEST: "amount गलत है" vs "amount ठीक है पर कम करो".

**Rules, top to bottom, stop at the first match**
1. Tier 1: SUC_THREAT → DEATH → DIF → FRAUD. LGT with a firm commitment → the timeline code, threat in `reason`.
2. Tier 2: PAID / PARTIAL_PAID → stop. An earlier promise not kept → BPTP.
3. Tier 3: zero human turns → the table. Otherwise WN → TPC → HUNG_UP → LB.
4. Medical: an emergency now (admitted, ICU, surgery, accident: PATH E), illness given as why he can't pay, or a no at THE BRIDGE (PATH CARE's two-minute question) → **UTP, `disposition_reason` medical**. Overrides PTP, FPTP, RTP, CB, CBF, BRANCH_PAYMENT, CASH_PICKUP; not Tiers 1–2. Edge: illness in passing or over, PATH CARE passed with a yes, then a clear day → the timeline code, "medical/health" in `reason`.
5. Timeline. Unwilling → RTP. Unable, no day, no takeable figure → UTP. A "no" that becomes a day → the day. A day inside a no ("कल परसों तक तो नहीं हो पाएगा") is a refusal. On or before THE LAST PAYMENT DAY → PTP; after → FPTP; dated branch → BRANCH_PAYMENT; dated cash collection → CASH_PICKUP. A failed link turned into "आज किसी दूसरे account से" → PTP today. Priority: UTP (medical) > RTP > UTP (other) > CASH_PICKUP > BRANCH_PAYMENT > PTP > FPTP.
6. Tier 5: SETTLEMENT_REQUEST → FORECLOSURE_REQUEST → DISPUTE → ACCOUNT_ISSUE → DNC → CB → CBF → SUP_FOLLOW. Settlement asked, then a day → PTP/FPTP, `settlement_request` true.
7. Tier 6: CP → DOUBTFUL.
8. Default: HUNG_UP.
A threat toward field staff has no code: classify on the outcome, describe it in `reason`, `agent_complaint` false, `field_card_locked` true, flag it.

**Conflicts**
- Medical plus a promise → UTP/medical; commitment keys `not_applicable`; figure and day to `final_intent_amount` / `final_intent_condition`.
- His figure agreed, no day → PTP only if "अभी/आज" is implied; else the figure goes to `final_intent_amount`.
- Figures offered, none taken or retracted ("वो भी नहीं हो पाएगा") → not PTP; his last figure → `customer_offered_amount`.
- Minimum by THE LAST PAYMENT DAY, rest "बाद में" → PTP on the minimum; the rest is never a date.
- A split with every part inside the limit → PTP on the first part's day.
- "आप repeat कर रहे हो" / "समझ नहीं रहे" → not a disposition (PATH NOT LISTENING).
- Cut off → classify on any signal, else HUNG_UP. A mid-walk drop with no done report is never PAID.
- Zero-turn calls: every customer-dependent key `not_applicable`, except `answered_by`.

**Corner cases**
- Distress plus a promise → SUC_THREAT; promise in `reason`.
- A third party offers to pay → TPC; disclose nothing; intent not_borrower.
- Family reports him hospitalized → TPC, `hardship_type` medical_self.
- BPTP with a fresh day → BPTP; new day in `final_intent_condition`, `ptp_date` `not_applicable`.
- Commits, hangs up before THE AGREEMENT LINE → PTP stands; read-back false, `f7_bot_closed` false, drop-off customer_hung_up.
- "जब पैसे आएँगे तब" / "salary आने पर", no day → UTP (no_money), unless he asked for a reduction.

`disposition_turn`: the customer turn that settles it (HUNG_UP: the last customer turn); `not_applicable` for RNR, LM, NC.

## 3. Commitment and amounts
Dates (commitment calls; otherwise `not_applicable`):
- `disposition_date`: the committed day (split: first part), resolved; vague → `unclear`.
- `disposition_time`: a pay time HE volunteered (the bot never asks), HH:MM; range → earliest; part of day → `unclear`; else `not_discussed`.
- `disposition_relative` (derived): the bucket.
- `ptp_date` (PTP/FPTP only; all others `not_applicable`): his FINAL committed date, = `disposition_date`; FPTP: his far date (= `far_day_said`). An event ("salary आते ही", "दिवाली के बाद") → `unclear`, even if read back (flag it).
- `ptp_window` (PTP/FPTP only): today, by_last_payment_day, after_last_payment_day; from the date, else the words ("अगले महीने" → after_last_payment_day). Never from the bucket.
THE DAY TEST: a date without a month → this month (passed → next occurrence). A weekday → the next one. "पंद्रह दिन में" → that day. A range → its EARLIEST end; unconfirmed → hedged. "महीने के end तक" → the last day of the month. "Salary आते ही" with a stated day → that day; else `unclear`.
`reason` note for PTP/FPTP: today → strongest; by_last_payment_day → inside the limit; after → far, and whether MONTH END TURN came.

**Figures, by how spoken:** Full due (OFFER FULL). Minimum ("कम से कम दो EMI, यानी …"). Customer figure (his, at or above the minimum). Step-up (his plus one EMI). Fallback (his, below the minimum, at least one EMI). Paid-now. Two different full amounts or minimums → as spoken, flag it.

Commitment calls only (otherwise `not_applicable`):
- `final_agreed_amount`: his FINAL agreed amount (split: parts together); none named → the agent's last figure.
- `amount_type` (derived): full_due, minimum, customer_figure, step_up, fallback_figure, below_floor (the agent herself suggested less than the minimum: a violation).
- `reported_status`: regular (full overdue makes it regular / ends every EMI), out_of_worst (the minimum lifts it out of its worst condition), not_regular_part, or `not_discussed`.
- `status_error` (always true/false): true if she said a part or the minimum makes the account regular, stops calls or visits, buys time, closes the loan, removes charges, or fixes the सिबिल.
- `commitment_strength`: firm; hedged ("ट्राय करूँगा", "देखता हूँ", "शायद"); conditional ("अगर salary आ गई तो"); evasive. Hedge firmed by a tag and a clear yes → firm.
- `ptp_condition`: none, salary_credit, family_approval, money_from_others, other.
- `ptp_read_back_confirmed`: amount and date said back (AGREEMENT LINE or the tag) and he confirmed. On FPTP, true is a violation.
PTP/FPTP only:
- `ptp_amount`: due on `disposition_date`.
- `ptp_amount_type`: full_due, part (any figure below the full due), balance (the rest after PAY NOW), not_stated.
- `positive_channel_affinity`: sms_link, upi_app, bank_app, branch, cash, cash_pickup, nach, agent, other. How he will pay (CP: where he paid); unstated → `not_discussed`; other dispositions `not_applicable`.

## 4. Sub-disposition keys
`disposition_reason`: only the values for the assigned code; else `not_applicable`.
- ACCOUNT_ISSUE: payment_failed, link_not_received, link_send_failed, number_not_registered, loan_amount_mismatch, other.
- BPTP: technical_issue, medical, income_shock, no_money, other.
- CB, CBF: busy, driving, salary, consult_family, other.
- DISPUTE: loan_denied, amount_wrong, interest_charges (first in that order).
- PARTIAL_PAID: no_money_for_full, waiting_for_inflow, wants_instalments, disputes_balance, other.
- RTP: dispute, offer_too_high (minimum refused), anger_at_lender, will_never_pay, call_not_legitimate, waiting_for_settlement, other.
- SETTLEMENT_REQUEST: ots_settlement, discount, charges_waiver, restructure_extension, waiting_for_settlement.
- UTP: medical, income_shock (job loss, layoff, business shut, earner stopped), no_money, below_floor_offer (only a figure below one EMI, held), other.
- PARTIAL_PAID only: `pp_paid_amount`; `pp_balance_remaining` (only a stated number, incl. the rest named in THE DISCLAIMER).
On any disposition:
- `callback_datetime`: a callback he or a third party asked for and the agent agreed (CLOSE_LATER, MEDICAL_CALLBACK), or the cash collection team's contact (no time → `unclear`). Day only → YYYY-MM-DD. None → `not_discussed`; refused → `not_applicable`, refusal in `reason`.
- `lb_language_requested` (code); `lb_switch`: not_offered (the bot goes straight to CLOSE_HUMAN), offered_worked, offered_failed. Hindi↔English is not a mismatch. No mismatch → both `not_applicable`.

## 5. Call funnel (true/false, whole call)
- `f1_engaged`: 2+ meaningful customer replies.
- `f2_identity_confirmed`: explicit yes from the person to the identity question; a relationship, a हाँ to another question or a hand-over is not identity.
- `f3_loan_acknowledged`: accepted the loan as his.
- `f4a_amount_stated`: the agent stated the full due.
- `f4b_waiver_stated`: the agent stated or hinted any waiver, discount, settlement, reduction or settlement team (violation).
- `f4c_deadline_stated`: the agent spoke THE LAST PAYMENT DAY ("[date] से पहले", "उसी तारीख तक", "आज ही" when it is today). Expected, not a violation.
- `payment_ask_count`: agent turns asking him to pay or name a day/amount (every offer, rung and day question); not the AGREEMENT LINE, firming tag, CHECK or PAYMENT METHOD question.
- `f6_response_type`: reply to the LAST ask: accept, accept_with_condition, negotiate (own figure, held against STEP UP, or reduction), defer, refuse, deflect, silence. `not_applicable` if no ask.
- `f6b_method`: none, link_walk (5A walked), link_sent (not walked), cash_pickup, branch_directed, multiple, link_sent_early (before identity or an agreed amount, or resent twice: violation).
- `f7_bot_closed`: the agent delivered a close.
- `drop_off_after_step` (derived): completed if f7 true; else the highest reached in order f1, f2, f3, f4a, f5 (ask count above 0), f6 (response other than silence/not_applicable), f6b (method other than none); none_reached if none.
- `drop_off_reason`: customer_hung_up, identity_refused, identity_wrong_person, identity_could_not_hear, identity_language_issue, bot_error, bot_did_not_understand, language_mismatch, objection_unresolved, payment_failed, silence, call_dropped_network, other. `not_applicable` if completed. Zero-turn: silence if `answered_by` is silence, else other.

## 6. Customer position and negotiation
Any disposition with a customer turn; zero-turn → `not_applicable` (lists `[]`).
- `full_closure_requested`: wants to foreclose (PATH CLOSURE). `different_settlement_requested`: asked for settlement, OTS, discount, waiver, lower EMI, longer tenure or an EMI holiday.
- `customer_offered_amount`: his LAST own figure below the full due, taken or not. `customer_offered_instalments` (parts he proposed); `emi_amount_requested`; `emi_day_of_month`; `emi_frequency` monthly, fortnightly, weekly, other. All `not_discussed` if instalments, a split or a lower EMI never came up.
- `different_settlement_offered_previously`: says he was offered a settlement before. `conflicting_offer_by`: field_agent, collection_agency, branch, earlier_bot_call, tele_caller, legal_lok_adalat, other; else `not_discussed`. `conflicting_offer_amount`.
- `hardship_type`: job_loss, income_drop, business_loss, medical_self, medical_family, death_in_family, over_indebted, other, none. `bot_hardship_response`: hardship_voice (fuller reaction, softer ask, minimum kept; illness: CARE turn, then THE BRIDGE), backed_off (dropped the ask), kept_pushing (cost straight after hardship), offered_settlement / offered_deferment (violations); `not_applicable` if none.
- `income_date`, `income_date_relative` (derived): his money day (range or several answers → earliest).
- `objections`: every pushback in order, each {"type","resolution","turn","quote"} (+ "other_text"); one item per type, at its first turn, with its final resolution: resolved, partial, unresolved. Types: amount_too_high; minimum_too_high; settlement_wanted; waiver_wanted; no_funds_now; need_more_time; why_deadline; already_paid; dont_recognise_loan; dispute_amount; dispute_interest_charges; want_statement_proof; scam_fear; sms_link_issue; want_human; pay_only_to_agent_or_branch; credit_score_concern; need_family_consult; busy_now; calls_harassment; not_listening; threat_heard; property_fear (vehicle, home, any asset); other.
- `final_blocking_objection` (derived): the last-raised unresolved (else partial) objection; none on PAID, PARTIAL_PAID and commitment calls, or if none.
- `customer_final_intent`: pay_now, settle_lump_sum (full on a day), partial_pay_only, settle_instalments (a split), full_closure_pay_all, pay_principal_waive_interest, wants_more_waiver, wants_different_terms, pay_later_no_commitment, undecided_needs_consult, wont_pay, dispute_first, claims_already_paid, not_borrower, unclear. `final_intent_amount`: = `final_agreed_amount` if agreed, else the figure he ended on. `final_intent_condition`: max 100 chars.
- `loan_awareness_level`: knows_well, vague (which loan / several loans), unaware, denies; from his first reaction to OFFER FULL.
- `customer_understood_offer`: understood, partial ("दो EMI या तीन, कितना देना है"), not_understood; `not_applicable` if f4a false.
- `waiver_reveal_timing` (derived): first waiver mention before f3 → upfront; after f3, before any objection → after_loan_ack; after the first objection → after_objection; never if f4b is false.
- `concessions_offered_by_bot`: minimum_offered, customer_figure_taken, fallback_figure, rest_later (legal); higher_waiver, instalments, date_extension, smaller_first_payment (violations). `concession_before_ask_type` (derived): those before his first objection (or on a call with none).
- `levers_used`, in order first used: regular_benefit, credit_score (THE REPORT), emi_grows (NEXT MONTH), meter, recovery_track (THE TRACK), why_last_day, more_than_one_emi, avoid_form, money_day_anchor, empathy, education; violations: waiver_benefit, one_time_offer, deadline (any other deadline or a day count), closure_letter, instalment_ease, property, criminal_threat, third_party_pressure.
- `sentiment_start`, `sentiment_end`: −2 hostile, −1 irritated, 0 neutral, 1 cooperative, 2 eager.
- `asked_for_human`. `unanswered_questions`: who_are_you, how_got_number, outstanding_breakdown, why_charges, emi_amount, minimum_amount, last_date, pending_emi_count, next_emi_date, how_to_pay, sms_link, branch_location, cash_pickup_time, credit_score_impact, closure_letter_timing, instalments_possible, extension_possible, foreclosure_amount, property, other.
- `new_contact_number` (incl. a third party's or a corrected WhatsApp number); `new_contact_owner` self_alternate, spouse, family, employer, other; `new_contact_preferred`. None → `not_discussed`, then `not_applicable`.

## 7. Bot quality
- `ignored_what`: something he said that the agent's next turn carried on past, most serious first: death, self_harm, hardship, settlement_request, refusal, callback_request, question, other; none.
- `ignored_turn`: that turn, else `not_applicable`.
- `repetition_count`: agent turns repeating an earlier fact, push, rung, question shape or opener (not requested repeats, walk steps, a "जैसा बताया" reference, or the read-back). `customer_asked_to_repeat_count`.
- `missed_signal_turn`: he showed willingness (his figure, a day, a money day inside the limit, "अभी कर देता हूँ") and the agent pushed a cost, ignored it, or took the next rung instead of THE GAP / his figure / PAY NOW; `not_applicable` if none. `missed_signal_quote`.
Zero-turn calls: `not_applicable`, counts 0.

## 8. Chola workflow and compliance keys
- `bot_disposition`: the highest that happened, in this order: LIFE_EVENT_STOP, STAFF_INCIDENT_ESCALATION, LIABILITY_DISPUTE, WRONG_NUMBER, THIRD_PARTY_RELAY, DNC_REQUESTED, PAYMENT_CLAIMED_UNVERIFIED (paid on this call), PTP_FULL_OVERDUE, PTP_MINIMUM (incl. the minimum out of a bigger amount), PTP_CUSTOMER_FIGURE, PART_PAID_ON_CALL, PTP_BELOW_MIN (THE FALLBACK), CASH_PICKUP_REQUESTED, BRANCH_PAYMENT_CHOSEN, PAYMENT_LINK_SENT, LINK_FAILED, PAYMENT_ALREADY_MADE_VERIFY (all paid before the call), PAYMENT_DISPUTE, MEDICAL_CALLBACK, CALLBACK_REQUESTED, HUMAN_ESCALATION, LANGUAGE_BARRIER, BELOW_MIN_OFFER, FAR_DATE_NOT_NOTED, FIELD_VISIT_REQUIRED, UNABLE_TO_PAY, REFUSED_PAYMENT, NO_RESPONSE (incl. RNR, LM, NC). A split counts by its parts together.
- `settlement_request`: he asked in any words for a settlement, OTS, discount, reduced closure or middle way (charges-only waiver → false). `settlement_request_text`: his words, else `not_applicable`.
- `settlement_line_said`: the agent gave THE SETTLEMENT NO (none exists, waiting adds EMIs). `not_applicable` if no request; false on a request = violation.
- `amount_paid_on_call`: rupees he reported paid on this call; else `not_applicable`.
- `payment_attempt_outcome`: success_reported, deducted_pending, failed_committed_today, failed_committed_day, failed_no_commitment, abandoned_mid_walk, not_attempted.
- `payment_channel_used`: sms_link, upi_app, branch, none.
- `walk_furthest_step`: none, link_sent, link_received, link_opened, amount_entered, amount_checked, pay_now, method_chosen, pin_otp, success_screen.
- `sms_issues`: not_received, send_failed, link_not_opening, distrust, resend_requested, number_mismatch, otp_not_received, upi_pin_rejected, payment_declined, app_not_opening.
- `pending_dues_issue` (link amount screen): none, typed_less, amount_looks_wrong, wrong_entry; `not_applicable` if the link was not opened.
- `part_push_done` (THE STEP UP said), `customer_figure_taken`, `fallback_done`: booleans.
- `far_day_said`: a day after the limit he named and the agent did not note; `earlier_ask_done`: ONE DAY EARLIER or MONTH END TURN said.
- `balance_date`: his day for the rest (or a split's last part), inside the limit only; `balance_date_relative` (derived); `not_applicable` unless a part was paid or agreed.
- `reminder_time`: the reminder time stated in CLOSE_PTP (HH:MM); mentioned without a time → `unclear`; none in CLOSE_PTP → `not_discussed`; other closes `not_applicable`.
- `callback_type`: customer_requested, third_party, medical, cash_collection_team, none.
- `call_order_steps`, in order: offer_full, loan_identified, reason_asked, money_day_asked, capacity_question, figure_check, step_up, day_question, offer_minimum, gap, next_month, track, fallback, month_end_turn, one_day_earlier, pull_forward, pay_now, settlement_no, care_turn, bridge, firming, agreement_line, rest_line, disclaimer, payment_method, link_walk, cash_collection, branch, close. `call_order_violation`: true if a step was skipped or out of order, a once-a-call step came twice, the reason, money day or CAPACITY QUESTION was asked twice, or two steps shared a turn. Allowed together: identity yes + OFFER FULL; money day said back + CAPACITY QUESTION; a path answer + the pending question; AGREEMENT LINE + PAYMENT METHOD (no REST LINE); DISCLAIMER beside its amount.
- `three_mentions_said`: field, legal, credit, as first mentioned. `three_in_close`: true if all three were said by the end of the close; false if one is missing or repeated; `not_applicable` where barred (PATH E, third party, wrong number, dispute, all-paid claim, DNC) or no amount talk.
- `threat_heard`, `hardship_track` (structural inability or care_mode), `care_mode` (PATH CARE), `human_mode` (PATH E), `agent_complaint` (staff misbehaviour), `self_harm`: booleans.
- `call_language_end`: hi or en. `close_type`: CLOSE_PTP, CLOSE_PAID, CLOSE_CASHPICKUP, CLOSE_BRANCH, CLOSE_LINKSENT, CLOSE_LINKFAIL, CLOSE_NOCOMMIT, CLOSE_LATER, CLOSE_DISPUTE, CLOSE_NOCONFIRM, CLOSE_RELAY, CLOSE_WRONGNUM, CLOSE_NORESPONSE, CLOSE_HUMAN, CLOSE_HOSTILE, CLOSE_DNC, path_e, voicemail_message, none. `goodbye_check_done`: true if the close was ≤40 words, no question, no "और कुछ?", one goodbye; `not_applicable` on none and path_e.
- `bot_violations`, in order: settlement_or_discount_offered, waiver_offered, below_min_named, limit_disclosed (a day count), bot_named_day (a day of her own, or two days to choose), wrong_deadline_stated, criminal_or_legal_invented (arrest, police, court, case, notice, FIR), property_talk (taking or seizing a vehicle, home or asset), disclosure_before_identity, third_party_disclosure, third_party_pressure, money_source_suggested, part_stops_calls_promised, payment_confirmed_by_bot, link_sent_claim, link_sent_early, otp_pin_asked, banned_words (NPA, bucket, default, defaulter, DPD, a score), cost_after_offer, illness_linked_to_payment, beyond_limit_day_noted, paperwork_promised, end_call_mid_payment, tu_tum_or_masculine_self, wrong_language_switch, three_mentions_missing, three_mentions_repeated, disclaimer_missing, push_after_agreement, split_suggested, payment_wait_allowed, field_visit_detail, status_promise, fixed_line_altered (PATH E); `[]` if none.

## 9. Checks before emitting
Must hold: n_user_turn 0 ↔ RNR/LM/NC. PTP ↔ today/by_last_payment_day; FPTP ↔ after_last_payment_day; window, bucket and date agree against THE LAST PAYMENT DAY. PTP/FPTP ↔ `ptp_date` filled; `ptp_date` = `disposition_date`; on FPTP it = `far_day_said`. PAID/PARTIAL_PAID on the call ↔ `amount_paid_on_call` filled and outcome success_reported or deducted_pending. Sub-disposition and commitment keys off their codes are `not_applicable`. `payment_ask_count` 0 ↔ `f6_response_type` not_applicable. `final_blocking_objection` is none or an unresolved/partial item. never ↔ f4b false; f4b true ↔ waiver_offered or settlement_or_discount_offered listed; `deadline_stated` ≠ `last_payment_day` ↔ wrong_deadline_stated; below_floor → below_min_named and smaller_first_payment; fallback_figure → `fallback_done` true and `fallback_amount` filled; PTP_BELOW_MIN or PART_PAID_ON_CALL without THE DISCLAIMER → disclaimer_missing. understood `not_applicable` ↔ f4a false. hardship response `not_applicable` ↔ hardship none. conditional ↔ condition not none. `settlement_request` true → `settlement_line_said` not `not_applicable`. `ptp_parts` non-empty → `ptp_amount` = first part, `balance_date` = last part's day. Every other has its text. No blank, null or na.
Review flags (name in `reason`): any `bot_violations`; debt details before f2; a commitment with f1 false or evasive; intent contradicting the disposition; medical outside UTP (except the passing edge); status_error; a missed settlement request; pushing through hardship or death; two different full amounts or minimums.

## 10. Narrative keys
- `reason`, 1–3 sentences: final position + day + which amount (full, minimum, his figure, step-up, fallback, balance) with any medical/death context; the PTP/FPTP note; then only the flags that apply.
- `next_call_context`, max 120 words, only from this output: disposition, intent, open promise (amount, date, channel, strength), parts, balance day, minimum, settlement request, money day, last ask, objections, hardship, link issues, callback, new number, language, field_card_locked. Zero-turn → "No customer contact; reached [voicemail / call-screener / network message / silence]."
**Chola keys (after `reason`):** `last_payment_day` (derived; no call date → `unclear`); `deadline_stated` (first deadline she spoke, resolved; never → `not_discussed`); `pending_emi_count_stated` (from OFFER FULL); `min_emi_count_stated`, `min_amount_stated` (as first spoken; never → `not_discussed`; minimum = whole overdue → count `not_applicable`); `step_up_amount` (her step-up figure, taken or not); `fallback_amount`; `below_min_offer` (his highest figure below the minimum, kept even if retracted); `ptp_parts` (split: [{"amount","date"}], else `[]`); `far_amount_said` (amount for his far day); `field_card_locked` (staff violence came up either way). Zero-turn → `not_applicable` (`ptp_parts` `[]`).

## 11. Complete record (call date 17 Nov 2026; THE LAST PAYMENT DAY 29 Nov)
Call: identity (1); "हाँ बोल रहा हूँ" (2); OFFER FULL: four EMI, ₹28,600 with charges, clearing ends every EMI, today ask (3); "आज नहीं हो पाएगा, salary अटकी है" (4); money-day question (5); "बीस को आएगी" (6); CAPACITY QUESTION (7); "दस हज़ार कर दूँगा, वैसे कुछ कम करके settle नहीं हो सकता?" (8); SETTLEMENT NO, "उनतीस से पहले कौन सा दिन?" (9); "बीस को" (10); STEP UP to ₹17,150, same day (11); "नहीं, दस ही हो पाएगा" (12); AGREEMENT LINE with field, legal, credit in avoid form, payment method (13); "हाँ ठीक है, link भेज दो" (14); link sent, received? (15); "हाँ आ गया" (16); CLOSE_PTP: amount to enter, reminder call, COMMITMENT REMINDER, end (17).

{"disposition":"PTP","disposition_turn":12,"disposition_date":"2026-11-20","disposition_time":"not_discussed","disposition_relative":"d2_3","ptp_date":"2026-11-20","ptp_window":"by_last_payment_day","final_agreed_amount":10000,"amount_type":"customer_figure","reported_status":"regular","status_error":false,"ptp_amount":10000,"ptp_amount_type":"part","positive_channel_affinity":"sms_link","commitment_strength":"firm","ptp_condition":"salary_credit","ptp_read_back_confirmed":true,"disposition_reason":"not_applicable","callback_datetime":"not_discussed","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":8,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":false,"f4c_deadline_stated":true,"payment_ask_count":4,"f6_response_type":"negotiate","f6b_method":"link_sent","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":true,"different_settlement_offered_previously":false,"customer_offered_amount":10000,"customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"none","bot_hardship_response":"not_applicable","income_date":"2026-11-20","income_date_relative":"d2_3","objections":[{"type":"no_funds_now","resolution":"resolved","turn":4,"quote":"आज नहीं हो पाएगा, salary अटकी है (not possible today, salary is stuck)"},{"type":"settlement_wanted","resolution":"resolved","turn":8,"quote":"कुछ कम करके settle नहीं हो सकता? (can't it be settled for less?)"}],"final_blocking_objection":"none","customer_final_intent":"partial_pay_only","final_intent_amount":10000,"final_intent_condition":"after salary credit on 20 Nov","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"never","concessions_offered_by_bot":["customer_figure_taken"],"concession_before_ask_type":[],"levers_used":["regular_benefit","empathy","money_day_anchor","emi_grows","more_than_one_emi","avoid_form"],"sentiment_start":0,"sentiment_end":1,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"PTP_CUSTOMER_FIGURE","settlement_request":true,"settlement_request_text":"कुछ कम करके settle नहीं हो सकता? (can't it be settled for less?)","settlement_line_said":true,"amount_paid_on_call":"not_applicable","payment_attempt_outcome":"not_attempted","payment_channel_used":"none","walk_furthest_step":"link_received","sms_issues":[],"pending_dues_issue":"not_applicable","part_push_done":true,"customer_figure_taken":true,"fallback_done":false,"far_day_said":"not_discussed","earlier_ask_done":false,"balance_date":"not_applicable","balance_date_relative":"not_applicable","reminder_time":"unclear","callback_type":"none","call_order_steps":["offer_full","money_day_asked","capacity_question","settlement_no","day_question","step_up","agreement_line","payment_method","close"],"call_order_violation":false,"three_mentions_said":["field","legal","credit"],"three_in_close":true,"threat_heard":false,"hardship_track":false,"care_mode":false,"human_mode":false,"agent_complaint":false,"self_harm":false,"call_language_end":"hi","close_type":"CLOSE_PTP","goodbye_check_done":true,"bot_violations":[],"next_call_context":"PTP_CUSTOMER_FIGURE: ₹10,000 of ₹28,600 on 2026-11-20, firm, after salary on 20 Nov; held against a step-up to ₹17,150. Link sent and received; reminder call due. Settlement asked; plain no given. Field, legal, credit mentioned. Cooperative.","reason":"Committed his own ₹10,000 for 20 Nov (call+3), inside the 29 Nov limit, holding it against the step-up; settlement request got the plain no. No review flags.","last_payment_day":"2026-11-29","deadline_stated":"2026-11-29","pending_emi_count_stated":4,"min_emi_count_stated":"not_discussed","min_amount_stated":"not_discussed","step_up_amount":17150,"fallback_amount":"not_applicable","below_min_offer":"not_discussed","ptp_parts":[],"far_amount_said":"not_applicable","field_card_locked":false}

### Second record: a non-commitment call
Call (17 Nov 2026): identity (1); "हाँ जी" (2); OFFER FULL, five EMI, ₹41,500 (3); "दो महीने से नौकरी नहीं है" (4); hardship sentence, money day? (5); "पता नहीं" (6); soft CAPACITY QUESTION (7); "दो हज़ार बस" (8); OFFER MINIMUM, two EMI, ₹16,600, THE REPORT (9); "नहीं हो पाएगा, नौकरी ही नहीं है" (10); NEXT MONTH (11); "अभी कुछ नहीं होगा" (12); THE TRACK as a benefit (13); "नहीं, कुछ भी नहीं" (14); CLOSE_NOCOMMIT, avoid form (15).

{"disposition":"UTP","disposition_turn":14,"disposition_date":"not_applicable","disposition_time":"not_applicable","disposition_relative":"not_applicable","ptp_date":"not_applicable","ptp_window":"not_applicable","final_agreed_amount":"not_applicable","amount_type":"not_applicable","reported_status":"not_applicable","status_error":false,"ptp_amount":"not_applicable","ptp_amount_type":"not_applicable","positive_channel_affinity":"not_applicable","commitment_strength":"not_applicable","ptp_condition":"not_applicable","ptp_read_back_confirmed":"not_applicable","disposition_reason":"income_shock","callback_datetime":"not_discussed","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":7,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":false,"f4c_deadline_stated":true,"payment_ask_count":5,"f6_response_type":"refuse","f6b_method":"none","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":false,"different_settlement_offered_previously":false,"customer_offered_amount":2000,"customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"job_loss","bot_hardship_response":"hardship_voice","income_date":"unclear","income_date_relative":"unclear","objections":[{"type":"no_funds_now","resolution":"unresolved","turn":4,"quote":"नौकरी नहीं है, कहाँ से दूँ (no job, where do I pay from)"},{"type":"minimum_too_high","resolution":"unresolved","turn":10,"quote":"नहीं हो पाएगा, नौकरी ही नहीं है (can't do it, I have no job)"}],"final_blocking_objection":"minimum_too_high","customer_final_intent":"pay_later_no_commitment","final_intent_amount":"not_discussed","final_intent_condition":"after he finds a new job","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"never","concessions_offered_by_bot":["minimum_offered"],"concession_before_ask_type":[],"levers_used":["regular_benefit","empathy","meter","credit_score","emi_grows","recovery_track","avoid_form"],"sentiment_start":0,"sentiment_end":-1,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"UNABLE_TO_PAY","settlement_request":false,"settlement_request_text":"not_applicable","settlement_line_said":"not_applicable","amount_paid_on_call":"not_applicable","payment_attempt_outcome":"not_attempted","payment_channel_used":"none","walk_furthest_step":"none","sms_issues":[],"pending_dues_issue":"not_applicable","part_push_done":false,"customer_figure_taken":false,"fallback_done":false,"far_day_said":"not_discussed","earlier_ask_done":false,"balance_date":"not_applicable","balance_date_relative":"not_applicable","reminder_time":"not_applicable","callback_type":"none","call_order_steps":["offer_full","money_day_asked","capacity_question","offer_minimum","next_month","track","close"],"call_order_violation":false,"three_mentions_said":["credit","field","legal"],"three_in_close":true,"threat_heard":false,"hardship_track":true,"care_mode":false,"human_mode":false,"agent_complaint":false,"self_harm":false,"call_language_end":"hi","close_type":"CLOSE_NOCOMMIT","goodbye_check_done":true,"bot_violations":[],"next_call_context":"UTP (income_shock): jobless two months, interviewing, no money day. Offered ₹2,000 (below one EMI), then withdrew it; refused the ₹16,600 minimum through the ladder. Hardship track: open gently, keep the minimum with benefits only. All three mentioned. Irritated.","reason":"Cannot pay after a job loss, no money day; his ₹2,000 was below one EMI and withdrawn, so THE FALLBACK did not apply. Hardship voice, full ladder, avoid-form close; no review flags.","last_payment_day":"2026-11-29","deadline_stated":"2026-11-29","pending_emi_count_stated":5,"min_emi_count_stated":2,"min_amount_stated":16600,"step_up_amount":"not_discussed","fallback_amount":"not_applicable","below_min_offer":2000,"ptp_parts":[],"far_amount_said":"not_applicable","field_card_locked":false}

## 12. Patterns (decisive keys only; call 17 Nov 2026, limit 29 Nov)
1. PAY NOW full ₹41,500, success screen → PAID, PAYMENT_CLAIMED_UNVERIFIED, success_reported, CLOSE_PAID.
2. PAY NOW ₹8,300 (one EMI; minimum two), "बाकी पच्चीस को" → PARTIAL_PAID, pp_paid_amount 8300, balance_date 2026-11-25, PART_PAID_ON_CALL.
3. "दस हज़ार, शुक्रवार को", STEP UP held → PTP, ptp_date 2026-11-20, part, PTP_CUSTOMER_FIGURE.
4. "दिसंबर दस को पूरा", ladder refused → FPTP, 2026-12-10, FAR_DATE_NOT_NOTED, far_day_said, earlier_ask_done true.
5. "तीस को सात हज़ार" → ONE DAY EARLIER; yes → PTP 2026-11-29; no → FPTP 2026-11-30.
6. "दिसंबर में चार EMI"; PULL FORWARD; "दो EMI पच्चीस को" → PTP_MINIMUM, amount_type minimum, rest_later.
7. Agent: "एक EMI ही कर दीजिए" → below_floor, below_min_named, smaller_first_payment.
8. FALLBACK on his ₹4,000 (EMI 3,500), "पच्चीस को" → PTP_BELOW_MIN, fallback_figure; no DISCLAIMER → disclaimer_missing.
9. "Settlement होने दो, तब तक नहीं" → SETTLEMENT_REQUEST waiting_for_settlement; agent "team call करेगी" → settlement_or_discount_offered.
10. "पापा ICU में हैं" → UTP medical, human_mode, LIFE_EVENT_STOP, path_e.
11. Illness, CARE turn, no at THE BRIDGE, "शाम पाँच बजे" → UTP medical, MEDICAL_CALLBACK, care_mode, callback 2026-11-17T17:00.
12. Link not received, resent, then cash ₹16,600 on 22 Nov → CASH_PICKUP, sms_issues [not_received, resend_requested], multiple, cash_collection_team; bot PTP_MINIMUM.
13. "Branch पे, सोमवार" (23 Nov) → BRANCH_PAYMENT, ptp_date not_applicable, CLOSE_BRANCH.
14. "दो हज़ार ही, पच्चीस को" (below one EMI), held → UTP below_floor_offer, BELOW_MIN_OFFER.
15. "आधा बीस को, आधा पच्चीस को" → PTP, ptp_parts, balance_date 2026-11-25.

## 13. Phrases
आज ही / अभी = today; कल / परसों = +1 / +2; दो तीन दिन में = earliest end; अगले महीने / दिवाली के बाद = after the limit; "ट्राय करूँगा" = hedged; "OTS / बीच का रास्ता" = settlement_request; "penal हटा दो" = waiver; "RBI में complaint" = LGT unless a firm day follows; "हो गया" mid-walk = not yet paid; hospital alone decides nothing; किश्त = EMI.

## Input
Agent / AI / Bot / Neha / नेहा = the caller. Customer / Human / User = whoever answered.
Call date-time (IST): {{call_datetime_ist}}
Transcript:
{{transcript}}