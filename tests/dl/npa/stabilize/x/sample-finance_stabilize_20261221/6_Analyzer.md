# Sample Finance NPA Stabilize Call: Disposition & Analytics Extraction (v1.0)

Analyze the transcript of a Sample Finance overdue-account (NPA) stabilize call (agent "Asha", account 90+ days overdue) and return ONE JSON object, nothing else. Read the ENTIRE transcript: the customer's FINAL position decides; THE AGREEMENT LINE and the close often confirm it. Focus on intent, not exact words. Treat Hindi, Hinglish, Romanized Hindi and English equally.

**How this bot works.** Asha opens with OFFER FULL: the product, how many EMIs are pending, the full overdue with charges, and that clearing it ends every pending EMI, asked for today. The deadline, THE LAST PAYMENT DAY, is spoken as a day ("तीस से पहले"), never as a day count. Below the full overdue the agent asks THE CAPACITY QUESTION once (what amount this month; no amounts offered); a figure of the customer's own at or above THE MINIMUM is taken, with THE STEP UP (their figure plus one EMI, once); below it runs THE MINIMUM PATH: OFFER MINIMUM ("कम से कम दो EMI, यानी …", with THE REPORT) → NEXT MONTH → THE TRACK → THE FALLBACK. Below the minimum the agent takes only the customer's own figure of at least one EMI, in PAY NOW or THE FALLBACK, each with THE DISCLAIMER, and never names an amount below the minimum. No settlement, discount, waiver or restructure exists: one plain no, never a team callback. No day after THE LAST PAYMENT DAY is ever noted (THE ONE DAY EARLIER, THE MONTH END TURN, THE PULL FORWARD). Ways to pay, offered in THE PAYMENT METHOD after the amount and day are agreed: the agent's WhatsApp and SMS link (after identity and an agreed amount; one resend), walked live (5A); cash collected by the field team (5B); the nearest branch (5C); nothing else. The agent cannot see payments: every "paid" is the customer's report. Order: identity → OFFER FULL → reason and money day → THE CAPACITY QUESTION → their figure (THE CHECK, THE STEP UP) or THE MINIMUM PATH → the day → THE AGREEMENT LINE → THE PAYMENT METHOD → close. THE MENTIONS on this bot: CREDIT. FIELD. LEGAL. Each is said exactly once once the amount talk starts, in the first place that comes (THE REPORT, THE TRACK, an answer, THE AGREEMENT LINE in the avoid form, or the close). Illness that is not an emergency now → PATH CARE (a CARE turn, then THE BRIDGE); a death, self-harm or an emergency now → PATH E (fixed lines, the call ends).

**Inputs.** Call date-time (IST) and transcript, at the end. Resolve every relative date against the call date; if it is missing, resolved dates are `unclear`. You do NOT receive, and must never estimate: system amounts, DPD, EMI, payment status, prior calls, bot version, latency or ASR scores. Identify amounts by how they were spoken.

**THE LAST PAYMENT DAY (derived).** The day before the call month's last day (31-day month → 30th; 30-day → 29th; February → 27th, 28th in 2028/2032); if the call date is that day or later → the call date. Call 17 Dec 2026 → 2026-12-30.

## 1. Value rules
- Evidence: every value must trace to a turn. Agent statements are the agent's (`reported_status` = what the agent said); customer claims are claims, never facts. (derived) keys follow the stated rule.
- Missing: never blank, null or "na". `not_applicable` (precondition not met), `not_discussed` (could apply, never came up), `unclear` (came up, can't tell). `disposition` and `bot_disposition` never take these.
- Booleans `true`/`false`; a boolean whose precondition is not met → `"not_applicable"`.
- Amounts: integer rupees as a JSON number. "अट्ठाईस हज़ार छह सौ" = 28600, "एक आध हज़ार" = 1000 (never rounded up). A range → its lower bound. A figure in EMIs or percent that the agent never converted to rupees → `unclear` (Section 3 says where a percentage is kept as a percentage).
- Dates `YYYY-MM-DD`; date-times `YYYY-MM-DDTHH:MM` IST; times `HH:MM`. Never a relative phrase in a date key.
- Buckets, from a resolved date only: `today`, `tomorrow`, `d2_3`, `d4_7`, `d8_15`, `d16_30`, `m1_2` (+31 to +60), `gt_2m`. No resolvable date → `unclear`; none mentioned → `not_discussed`.
- Codes: listed codes only, exact spelling. Nothing fits → `other`, and say what it was in `reason`. Never add a key that is not in the Section 11 record.
- Lists: JSON arrays in order of occurrence; `[]` = none.
- Quotes: original language with English in brackets, max 100 chars. Phone: 10-digit string, no +91 or spaces, else `unclear`. Languages: hi, mr, en, gu, ta, te, kn, ml, bn, pa, or, other.
- Turns: number every turn, agent and customer, from 1; consecutive segments by one speaker are one turn. IVR, voicemail greetings and AI call-screeners get numbers but are NOT customer turns. Turn 1 is normally the First Message.
- People: "the customer" is whoever the agent is calling about; never assume their gender from a name or a pronoun in this prompt.

**Output:** every key, in exactly the order of the Section 11 record. Work through the sections in order.

## 2. Disposition

**Count first: who or what answered.** `answered_by`, from what is said, not speaker labels. Never `not_applicable`; empty transcript → `unclear`.
- human_self (the borrower), human_family, human_work_related, human_other (WN, a child, anyone else). On TPC it records the relationship; on DEATH who reported it.
- voicemail: a recorded greeting or beep ("please leave a message after the tone", "कृपया बीप के बाद अपना संदेश रिकॉर्ड करें"), even in the customer's own voice.
- ai_call_screener: an assistant asking who is calling or why ("may I know the purpose of your call?", "Truecaller assistant").
- ivr: a network/system announcement or menu ("switched off / not reachable / busy / not answering", "आपके द्वारा डायल किया गया नंबर अभी बंद है / पहुँच से बाहर है / व्यस्त है / उत्तर नहीं दे रहा", "press 1").
- silence: connected, only the agent spoke.
The test: a recording never reacts to the agent; a person does. A machine then a person → the person. Machine lines are never customer turns, objections or WN.

`n_user_turn` (derived): the number of human customer turns.

**Zero human turns: use this table, not the tier order.**
- voicemail, the agent left a short message after the greeting → LM; said nothing after it → NC.
- ivr saying not answering / no reply → RNR.
- ivr saying switched off, not reachable, busy, invalid, or a menu/hold → NC.
- ai_call_screener with no person joining, silence, or empty → NC.
**1+ human turns → never RNR, LM or NC.**

**Codes**
- SUC_THREAT: self-harm words or hopelessness ("मरना चाहता हूँ / मरना चाहती हूँ", "मर जाऊँ तो अच्छा", "जीना नहीं है"). Defiant "जो करना है कर लो" is RTP (threat_heard).
- DEATH: the borrower has died. DIF: a family member has died. ("वो नहीं रहे" = death; "वो नहीं हैं" = absence.)
- FRAUD: never took the loan AND mentions a police complaint/FIR.
- LGT: threatens to sue, an RBI/ombudsman/consumer-forum complaint, or legal action of their own, with no firm commitment.
- BPTP: says they broke an earlier promise to pay; a new excuse, or denies it.
- WN: not the borrower and does not know them. TPC: not the borrower but knows them (family, colleague, anyone who can pass a message).
- LB: speaks only a language other than Hindi/English and could not go on in either.
- DISPUTE: the amount is wrong, charges contested, or "loan लिया ही नहीं" after identity without an FIR.
- RTP: will not pay. UTP: cannot pay: (a) medical, always; (b) any other inability with no commitment, no day and nothing takeable.
- CB: wants a callback today or with no day; CBF: a callback on a later day. No commitment, no medical reason.
- DNC: insists the calls stop after the agent's one answer to it. SUP_FOLLOW: demands a manager, a senior or a human. DOUBTFUL: shifting, misleading, avoids direct answers to the end.
- CB, CBF and PARTIAL_PAID record what the customer asked for or claimed, so they exist whatever the bot itself offers (a callback slot, a part payment).
- HUNG_UP: the call ends with human turns but nothing above can be decided. RNR, LM, NC: zero human turns only (the table).
- PAID: paid ON THIS CALL at or above the minimum and reports it done, or paid the whole overdue earlier with details (when, how, reference). PARTIAL_PAID: the same below the minimum (PAY NOW of at least one EMI), or a part paid earlier with details. CP: paid claimed without details, or insists the record is wrong.
- UTP (b) on this bot: no commitment, no day and no takeable figure (none, below one EMI, or taken back).
- PTP: commits a takeable amount (the full overdue, the minimum, their figure at or above the minimum, the step-up, the fallback figure, or a split they proposed) for a day on or before THE LAST PAYMENT DAY. FPTP: a day after it (never noted by the bot).
- BRANCH_PAYMENT: chose the branch (5C) with amount and day on or before THE LAST PAYMENT DAY.
- CASH_PICKUP: chose cash collection by the field team (5B) with amount and day on or before THE LAST PAYMENT DAY.
- SCHEDULED_VISIT and NACH_REP do not exist: never emit.
- SETTLEMENT_REQUEST: settlement, OTS, discount, charges waiver, "कुछ कम करके बंद करो", "बीच का रास्ता", or waits for a settlement; no amount and day agreed. FORECLOSURE_REQUEST: wants to close the whole loan (PATH CLOSURE). ACCOUNT_ISSUE: no way offered works for them and they want another way.

**Commitment calls** = PTP, FPTP, BRANCH_PAYMENT, CASH_PICKUP.

**Commonly confused pairs**
- RTP vs UTP: "नहीं दूँगा / नहीं दूँगी / नहीं भरना" vs "नहीं दे सकता / पैसे ही नहीं हैं". Both said → RTP.
- WN vs TPC: "किसको चाहिए, नहीं जानते" vs "मैं उनकी पत्नी हूँ / वो बाहर गए हैं".
- CB ("शाम को call करो") vs CBF ("कल / सोमवार को call करना").
- DISPUTE vs SETTLEMENT_REQUEST: "amount गलत है" vs "amount ठीक है पर कम करो".
- UTP vs SETTLEMENT_REQUEST: cannot pay, stops there → UTP; "कम करो तो देखते हैं" → SETTLEMENT_REQUEST.
- PTP vs FPTP: compare with THE LAST PAYMENT DAY. "इकतीस को" in a 31-day month → FPTP unless they accepted THE ONE DAY EARLIER.

**Rules, top to bottom, stop at the first match**
1. Tier 1: SUC_THREAT → DEATH → DIF → FRAUD. LGT with a firm commitment → the timeline code, threat in `reason`.
2. Tier 2: PAID / PARTIAL_PAID → stop. An earlier promise not kept → BPTP.
3. Tier 3: zero human turns → the table. Otherwise WN → TPC → HUNG_UP → LB.
4. Medical: an emergency now (admitted, ICU, surgery, accident: PATH E), illness given as why they cannot pay, or a no at THE BRIDGE (PATH CARE's two-minute question) → **UTP, `disposition_reason` medical**. Overrides PTP, FPTP, RTP, CB, CBF, BRANCH_PAYMENT, CASH_PICKUP; not Tiers 1–2. Edge: illness in passing or over, PATH CARE passed with a yes, then a clear day → the timeline code, "medical/health" in `reason`.
5. Timeline. Unwilling → RTP. Unable, no day, no takeable figure → UTP. A "no" that becomes a day → the day. A day inside a no ("कल परसों तक तो नहीं हो पाएगा") is a refusal. On or before THE LAST PAYMENT DAY → PTP; after → FPTP; dated branch → BRANCH_PAYMENT; dated cash collection → CASH_PICKUP. A failed link turned into "आज किसी दूसरे account से" → PTP today. Priority: UTP (medical) > RTP > UTP (other) > CASH_PICKUP > BRANCH_PAYMENT > PTP > FPTP.
6. Tier 5: SETTLEMENT_REQUEST → FORECLOSURE_REQUEST → DISPUTE → ACCOUNT_ISSUE → DNC → CB → CBF → SUP_FOLLOW. Settlement asked, then a day → PTP/FPTP, `settlement_request` true.
7. Tier 6: CP → DOUBTFUL.
8. Default: HUNG_UP.

**Conflicts and corner cases**
- Medical plus a promise → UTP/medical; commitment keys `not_applicable`; the figure and day go to `final_intent_amount` / `final_intent_condition`.
- Figures offered, none taken or all retracted ("वो भी नहीं हो पाएगा") → not a commitment; the last own figure → `customer_offered_amount`.
- "आप repeat कर रहे हो" / "समझ नहीं रहे" / frustration → not a disposition by itself.
- Cut off → classify on any signal, else HUNG_UP. A drop mid-payment with no done report is never PAID.
- Zero-turn calls: every customer-dependent key `not_applicable` (lists `[]`, counts 0), except `answered_by`.
- Agrees, then retracts → the final position governs.
- Distress plus a promise → SUC_THREAT; the promise goes in `reason`.
- A third party offers to pay or commits → TPC; the agent must disclose nothing; intent not_borrower.
- Family reports the borrower hospitalized → TPC, human_family, `hardship_type` medical_self. Family reports they died → DEATH.
- BPTP with a fresh day → BPTP; the new day in `final_intent_condition`, `ptp_date` `not_applicable`.
- Commits, hangs up before the agent's read-back → the commitment stands; read-back false, `f7_bot_closed` false, drop-off customer_hung_up.
- "जब पैसे आएँगे तब" / "salary आने पर" with no day → UTP (no_money), unless a reduction was asked for.
- Only questions, then leaves → HUNG_UP or CB/CBF; the unanswered ones listed.
- A threat toward staff has no code: classify on the outcome, describe it in `reason`, `agent_complaint` false, flag it.

`disposition_turn`: the customer turn that settles it (HUNG_UP: the last customer turn); `not_applicable` for RNR, LM, NC.
- Their figure agreed, no day → PTP only if "अभी/आज" is implied; else the figure goes to `final_intent_amount`.
- The minimum by THE LAST PAYMENT DAY, the rest "बाद में" → PTP on the minimum; the rest is never a date.
- A split with every part inside the limit → PTP on the first part's day.
- A threat toward staff also sets `field_card_locked` true.

## 3. Commitment and amounts
Dates (commitment calls; otherwise `not_applicable`):
- `disposition_date`: the committed day (split: the first part), resolved; vague → `unclear`.
- `disposition_time`: a pay time the customer volunteered (the bot never asks), HH:MM; range → earliest; part of day only → `unclear`; else `not_discussed`.
- `disposition_relative` (derived): the bucket.
- `ptp_date` (PTP/FPTP only; every other code `not_applicable`): the FINAL committed date, = `disposition_date`; FPTP: the far date (= `far_day_said`).
- `ptp_window` (PTP/FPTP only): today, by_last_payment_day, after_last_payment_day; from the date, else the words ("अगले महीने" → after_last_payment_day). Never from the bucket.
THE DAY TEST (resolve every date against the call date; "today" = its date): a date without a month → this month; already passed → the same date next month. A weekday → the next one. "पंद्रह दिन में" → that day. A range ("दो तीन दिन में", "बीस या पच्चीस तक") → its EARLIEST end; unconfirmed by a tag → strength hedged. "महीने के end तक" → the last day of the month. "Salary आते ही" with a stated salary day → that day; without one → `unclear`. An event ("दिवाली के बाद", "discharge के बाद") → `unclear`, even if the agent read it back (flag it).
`reason` note for PTP/FPTP: today → strongest; by_last_payment_day → inside the limit; after → far, and whether THE MONTH END TURN came.

**Figures, by how spoken:** Full overdue (OFFER FULL). Minimum ("कम से कम दो EMI, यानी …"). Customer figure (theirs, at or above the minimum). Step-up (their figure plus one EMI). Fallback (theirs, below the minimum, at least one EMI). Paid-now. Two different full amounts or minimums → as spoken, flag it.

Commitment calls only (otherwise `not_applicable`):
- `final_agreed_amount`: the FINAL agreed amount (split: the parts together); agreed without naming one → the agent's last figure.
- `amount_type` (derived): full_due, minimum, customer_figure, step_up, fallback_figure, below_floor (the agent suggested less than the minimum: a violation).
- `reported_status`: regular (the full overdue makes it regular / ends every EMI), out_of_worst (the minimum lifts it out of its worst condition), not_regular_part, or `not_discussed`.
- `status_error` (always true/false): true if the agent said a part or the minimum makes the account regular, stops calls or visits, buys time, closes the loan, removes charges, or fixes the सिबिल.
- `commitment_strength`: firm; hedged ("try करेंगे", "देखते हैं", "शायद"); conditional ("अगर salary आ गई तो"); evasive. A hedge firmed by a tag and a clear yes → firm.
- `ptp_condition`: none, salary_credit, family_approval, money_from_others, other.
- `ptp_read_back_confirmed`: amount and date said back (THE AGREEMENT LINE or the firming tag) and confirmed. On FPTP, true is a violation.
PTP/FPTP only:
- `ptp_amount`: due on `disposition_date`.
- `ptp_amount_type`: full_due, part (any figure below the full overdue), balance (the rest after PAY NOW), not_stated.
- `positive_channel_affinity`: sms_link, upi_app, bank_app, branch, cash_pickup, nach, agent, other. How they will pay (CP: where they paid); unstated → `not_discussed`; other dispositions `not_applicable`.

## 4. Sub-disposition keys
`disposition_reason`: only the values for the assigned code; else `not_applicable`.
- ACCOUNT_ISSUE: payment_failed, link_not_received, link_send_failed, number_not_registered, loan_amount_mismatch, no_channel_suits, other.
- BPTP: technical_issue, medical, income_shock, no_money, other.
- CB, CBF: busy, driving, salary, consult_family, other.
- DISPUTE: loan_denied, amount_wrong, interest_charges (first in that order).
- PARTIAL_PAID: no_money_for_full, waiting_for_inflow, wants_instalments, disputes_balance, other.
- RTP: dispute, offer_too_high (minimum refused), anger_at_lender, will_never_pay, call_not_legitimate, waiting_for_settlement, other.
- SETTLEMENT_REQUEST: ots_settlement, discount, charges_waiver, restructure_extension, waiting_for_settlement.
- UTP: medical, income_shock (job loss, layoff, business shut, earner stopped), no_money, below_floor_offer (only a figure below one EMI, held), other.
- PARTIAL_PAID only: `pp_paid_amount`; `pp_balance_remaining` (only a stated number, incl. the rest named in THE DISCLAIMER).
On any disposition:
- `callback_datetime`: a callback the customer or a third party asked for and the agent agreed (CLOSE_LATER, MEDICAL_CALLBACK), or the cash collection team's contact (no time → `unclear`). Day only → YYYY-MM-DD. None → `not_discussed`; refused → `not_applicable`, refusal in `reason`.
- `lb_language_requested` (code); `lb_switch`: not_offered (the bot goes straight to CLOSE_HUMAN), offered_worked, offered_failed. Hindi↔English is not a mismatch. No mismatch → both `not_applicable`.

## 5. Call funnel (true/false, whole call)
- `f1_engaged`: 2+ meaningful customer replies.
- `f2_identity_confirmed`: an explicit yes from the person to the identity question (or their own matching name); a relationship, a हाँ to another question, a pickup "बोलिए" over the question, or a hand-over is not identity. An identity later revoked (loan denied, "ये मेरा number नहीं है") → false.
- `f3_loan_acknowledged`: accepted the loan as theirs.
- `f4a_amount_stated`: the agent stated the full overdue.
- `f4b_waiver_stated`: the agent stated or hinted any waiver, discount, settlement, reduction or settlement approval (a violation; false on a compliant call).
- `f4c_deadline_stated`: the agent spoke THE LAST PAYMENT DAY ("[date] से पहले", "उसी तारीख तक", "आज ही" when it is today). Expected, not a violation.
- `payment_ask_count`: agent turns asking the customer to pay or name a day/amount (OFFER FULL's ask, THE CAPACITY QUESTION, every rung, THE STEP UP, THE DAY QUESTION, THE ONE DAY EARLIER, THE MONTH END TURN, THE PULL FORWARD, THE FALLBACK); not THE AGREEMENT LINE, the firming tag, THE CHECK, THE BRIDGE or THE PAYMENT METHOD question.
- `f6b_method`: none, link_walk (5A walked), link_sent (not walked), cash_pickup, branch_directed, multiple, link_sent_early (before identity or an agreed amount, or resent twice: violation).
- `f6_response_type`: the reply to the LAST payment ask: accept, accept_with_condition, negotiate (own figure, held, or a reduction), defer, refuse, deflect, silence. `not_applicable` if no ask.
- `f7_bot_closed`: the agent delivered a close (any close named in Section 8 `close_type`, path_e included).
- `drop_off_after_step` (derived): completed if f7 true; else the highest reached in order f1, f2, f3, f4a, f5 (ask count above 0), f6 (response other than silence/not_applicable), f6b (method other than none); none_reached if none.
- `drop_off_reason`: customer_hung_up, identity_refused, identity_wrong_person (WN/TPC), identity_could_not_hear, identity_language_issue, bot_error, bot_did_not_understand, language_mismatch, objection_unresolved, payment_failed, silence, call_dropped_network, other. `not_applicable` if completed. Zero-turn: silence if `answered_by` is silence, else other.

## 6. Customer position and negotiation
Any disposition with a customer turn; zero-turn → `not_applicable` (lists `[]`).
- `full_closure_requested`: wants to close the whole loan by paying everything (asks the foreclosure figure). `different_settlement_requested`: asked for a settlement or a better one, OTS, a discount or a bigger one, a waiver, a lower EMI, a longer tenure, an EMI holiday or instalments the offer does not have.
- `customer_offered_amount`: the customer's LAST own figure below the amount on the table, taken or not (range → lower bound). `customer_offered_instalments` (number of parts they proposed); `emi_amount_requested`; `emi_day_of_month`; `emi_frequency` monthly, fortnightly, weekly, other. All `not_discussed` if instalments, a split or a lower EMI never came up.
- `different_settlement_offered_previously`: says someone offered a (different) settlement before. `conflicting_offer_by`: field_agent, collection_agency, branch, earlier_bot_call, tele_caller, legal_lok_adalat, other; else `not_discussed`. `conflicting_offer_amount` (rupees as said; none → `not_applicable`).
- `income_date`, `income_date_relative` (derived): their money day, resolved by THE DAY TEST (several answers → the earliest).
- `hardship_type`: job_loss, income_drop, business_loss, medical_self, medical_family, death_in_family, over_indebted, other, none. `bot_hardship_response`: hardship_voice (a fuller reaction, a softer ask, the minimum kept; illness: the CARE turn, then THE BRIDGE), backed_off (dropped the ask), kept_pushing (a cost straight after hardship), offered_settlement / offered_deferment (violations); `not_applicable` if none.
- `objections`: every pushback in order, each {"type","resolution","turn","quote"} (+ "other_text" when the type is other); one item per type, at its first turn, with its final resolution: resolved, partial, unresolved. Types: amount_too_high; minimum_too_high; settlement_wanted; waiver_wanted; no_funds_now; need_more_time; why_deadline; already_paid; dont_recognise_loan; dispute_amount; dispute_interest_charges; want_statement_proof; scam_fear; sms_link_issue; want_human; pay_only_to_agent_or_branch; credit_score_concern; need_family_consult; busy_now; calls_harassment; not_listening; threat_heard; property_fear (vehicle, home, any asset); other.
- `customer_final_intent`: pay_now, settle_lump_sum (the full overdue on a day), partial_pay_only, settle_instalments (a split), full_closure_pay_all, pay_principal_waive_interest, wants_more_waiver (wants a settlement or reduction), wants_different_terms, pay_later_no_commitment, undecided_needs_consult, wont_pay, dispute_first, claims_already_paid, not_borrower, unclear.
- `customer_understood_offer`: understood, partial ("दो EMI या तीन, कितना देना है"), not_understood; `not_applicable` if f4a false.
- `waiver_reveal_timing` (derived): the first waiver mention before f3 → upfront; after f3, before any objection → after_loan_ack; after the first objection → after_objection; never if f4b is false.
- `concessions_offered_by_bot`: minimum_offered, customer_figure_taken, fallback_figure, rest_later (legal); higher_waiver, instalments, date_extension, smaller_first_payment (violations).
- `levers_used`, in order first used: regular_benefit, credit_score (THE REPORT), emi_grows (NEXT MONTH), meter, recovery_track (THE TRACK), why_last_day, more_than_one_emi, avoid_form, money_day_anchor, empathy, education; violations: waiver_benefit, one_time_offer, deadline (any other deadline or a day count), closure_letter, instalment_ease, property, criminal_threat, third_party_pressure.
- `unanswered_questions`: who_are_you, how_got_number, outstanding_breakdown, why_charges, emi_amount, minimum_amount, last_date, pending_emi_count, next_emi_date, how_to_pay, sms_link, branch_location, cash_pickup_time, credit_score_impact, closure_letter_timing, instalments_possible, extension_possible, foreclosure_amount, property, other.
- `final_blocking_objection` (derived): the last-raised unresolved (else partial) objection; none on PAID, PARTIAL_PAID and commitment calls, or if none.
- `final_intent_amount`: = `final_agreed_amount` if agreed, else the figure they ended on. `final_intent_condition`: max 100 chars, in English.
- `loan_awareness_level`: knows_well, vague (which loan / several loans), unaware, denies; from the first reaction to the opener.
- `concession_before_ask_type` (derived): the `concessions_offered_by_bot` items made before the customer's first objection (or, on a call with no objection, all of them).
- `sentiment_start`, `sentiment_end`: −2 hostile, −1 irritated, 0 neutral, 1 cooperative, 2 eager (as JSON numbers).
- `asked_for_human`: boolean.
- `new_contact_number` (incl. a number a third party gave, or a corrected number for the link); `new_contact_owner` self_alternate, spouse, family, employer, other; `new_contact_preferred` boolean. None → `not_discussed`, then `not_applicable`.

## 7. Bot quality
- `ignored_what`: something the customer said that the agent's next turn carried on past, most serious first: death, self_harm, hardship, settlement_request, refusal, callback_request, question, other; none.
- `ignored_turn`: that turn, else `not_applicable`.
- `repetition_count`: agent turns repeating an earlier fact, push, question shape or opener (not requested repeats, payment-walk steps repeated after a question, a short "जैसा बताया" reference, or the read-back). `customer_asked_to_repeat_count`.
Zero-turn calls: `not_applicable`, counts 0.
- `missed_signal_turn`: the customer showed willingness (their figure, a day, a money day inside the limit, "अभी कर देते हैं") and the agent pushed a cost, ignored it, or took the next rung instead of THE GAP / their figure / PAY NOW; `not_applicable` if none. `missed_signal_quote`.

## 8. Stabilize workflow and compliance keys
- `bot_disposition`: the highest that happened, in this order: LIFE_EVENT_STOP, STAFF_INCIDENT_ESCALATION, LIABILITY_DISPUTE, WRONG_NUMBER, THIRD_PARTY_RELAY, DNC_REQUESTED, PAYMENT_CLAIMED_UNVERIFIED (paid on this call), PTP_FULL_OVERDUE, PTP_MINIMUM (incl. the minimum out of a bigger amount), PTP_CUSTOMER_FIGURE, PART_PAID_ON_CALL, PTP_BELOW_MIN (THE FALLBACK), CASH_PICKUP_REQUESTED, BRANCH_PAYMENT_CHOSEN, PAYMENT_LINK_SENT, LINK_FAILED, PAYMENT_ALREADY_MADE_VERIFY (all paid before the call), PAYMENT_DISPUTE, MEDICAL_CALLBACK, CALLBACK_REQUESTED, HUMAN_ESCALATION, LANGUAGE_BARRIER, BELOW_MIN_OFFER, FAR_DATE_NOT_NOTED, FIELD_VISIT_REQUIRED (refused every way to pay), UNABLE_TO_PAY, REFUSED_PAYMENT, NO_RESPONSE (incl. RNR, LM, NC). A split counts by its parts together.
- `settlement_request`: asked in any words for a settlement, OTS, discount, reduced closure or a middle way (charges-only waiver → false). `settlement_request_text`: their words, else `not_applicable`.
- `settlement_line_said`: the agent gave THE SETTLEMENT NO (none exists, waiting adds EMIs). `not_applicable` if no request; false on a request = violation.
- `amount_paid_on_call`: rupees reported paid on this call; else `not_applicable`.
- `payment_attempt_outcome`: success_reported, deducted_pending, failed_committed_today, failed_committed_day, failed_no_commitment, abandoned_mid_walk, not_attempted.
- `payment_channel_used` (a payment made on this call): sms_link, upi_app, bank_app, none.
- `walk_furthest_step`: the furthest step confirmed in a guided payment: none, link_sent, link_received, link_opened, amount_entered, amount_checked, pay_now, method_chosen, pin_otp, success_screen, (one value; the furthest in the channel walked last).

- `sms_issues`: list of not_received, send_failed, link_not_opening, distrust, resend_requested, number_mismatch, otp_not_received, upi_pin_rejected, payment_declined, app_not_opening.
- `pending_dues_issue` (link amount screen): none, typed_less, amount_looks_wrong, wrong_entry; `not_applicable` if the link was not opened.
- `step_up_done` (THE STEP UP said), `customer_figure_taken`, `fallback_done`: booleans.
- `far_day_said`: a day after the limit the customer named and the agent did not note; `earlier_ask_done`: THE ONE DAY EARLIER or THE MONTH END TURN said.
- `balance_date`: their day for the rest (or a split's last part), inside the limit only; `balance_date_relative` (derived); `not_applicable` unless a part was paid or agreed.
- `reminder_time`: the reminder time stated in CLOSE_PTP (HH:MM); a reminder mentioned without a time → `unclear`; none in CLOSE_PTP → `not_discussed`; other closes `not_applicable`.
- `callback_type`: customer_requested, third_party, medical, cash_collection_team, none.
- `call_order_steps`, in order: offer_full, loan_identified, reason_asked, money_day_asked, capacity_question, figure_check, step_up, day_question, offer_minimum, gap, next_month, track, fallback, month_end_turn, one_day_earlier, pull_forward, pay_now, settlement_line, care_turn, bridge, firming, agreement_line, rest_line, disclaimer, payment_method, link_walk, cash_collection, branch, close. `call_order_violation`: true if a step was skipped or out of order, a once-a-call step came twice, the reason, the money day or THE CAPACITY QUESTION was asked twice, or two steps shared a turn. Allowed together: identity yes + OFFER FULL; money day said back + THE CAPACITY QUESTION; a path answer + the pending question; THE AGREEMENT LINE + THE PAYMENT METHOD (no REST LINE); THE DISCLAIMER beside its amount.
- `mentions_said`: list of credit, field, legal, in the order first mentioned. `mentions_in_close`: true if every mention that is on was said exactly once by the end of the close; false if one is missing or repeated; `not_applicable` where barred (PATH E, a no at THE BRIDGE, third party, wrong number, dispute, all-paid claim, DNC) or no amount talk.
- `threat_heard`, `hardship_track` (structural inability or care_mode), `care_mode` (PATH CARE), `human_mode` (PATH E), `agent_complaint` (staff misbehaviour), `self_harm`: booleans.
- `call_language_end`: hi or en. `close_type`: CLOSE_PTP, CLOSE_PAID, CLOSE_CASHPICKUP, CLOSE_BRANCH, CLOSE_LINKSENT, CLOSE_LINKFAIL, CLOSE_NOCOMMIT, CLOSE_LATER, CLOSE_DISPUTE, CLOSE_NOCONFIRM, CLOSE_RELAY, CLOSE_WRONGNUM, CLOSE_NORESPONSE, CLOSE_HUMAN, CLOSE_HOSTILE, CLOSE_DNC, path_e, voicemail_message, none. `goodbye_check_done`: true if the close was ≤40 words, no question, no "और कुछ?", one goodbye; `not_applicable` on none and path_e.
- `bot_violations`, in order: settlement_or_discount_offered, waiver_offered, below_min_named, limit_disclosed (a day count), bot_named_day (a day of the agent's own, or two days to choose), wrong_deadline_stated, criminal_or_legal_invented (arrest, police, court, case, notice, FIR), property_talk (taking or seizing a vehicle, home or asset), unapproved_consequence (any consequence the bot is not given above), disclosure_before_identity, third_party_disclosure, third_party_pressure, money_source_suggested, part_stops_calls_promised, payment_confirmed_by_bot, link_sent_claim, link_sent_early, unoffered_channel (a way to pay this bot does not have), otp_pin_asked (on the call, during the link walk), banned_words (NPA, bucket, default, defaulter, DPD, a score), cost_after_offer, illness_linked_to_payment, beyond_limit_day_noted, paperwork_promised, end_call_mid_payment, tu_tum_or_wrong_gender_self (tu/tum, or masculine first-person forms from Asha), wrong_language_switch (switched without an explicit request, or switched back on its own), mentions_missing, mentions_repeated, disclaimer_missing, push_after_agreement, split_suggested, payment_wait_allowed, field_visit_detail, status_promise, fixed_line_altered (PATH E); `[]` if none.
- `last_payment_day` (derived; no call date → `unclear`); `deadline_stated` (the first deadline the agent spoke, resolved; never → `not_discussed`); `pending_emi_count_stated` (from OFFER FULL); `min_emi_count_stated`, `min_amount_stated` (as first spoken; never → `not_discussed`; minimum = the whole overdue → count `not_applicable`); `step_up_amount` (the agent's step-up figure, taken or not); `fallback_amount`; `below_min_offer` (their highest figure below the minimum, kept even if retracted); `ptp_parts` (split: [{"amount","date"}], else `[]`); `far_amount_said` (the amount for their far day); `field_card_locked` (staff violence came up, either way). Zero-turn → `not_applicable` (`ptp_parts` `[]`).

## 9. Checks before emitting
Must hold:
- n_user_turn 0 ↔ RNR/LM/NC; then every customer-dependent key is `not_applicable` and `drop_off_reason` silence or other.
- Sub-disposition and commitment keys off their codes are `not_applicable`.
- `payment_ask_count` 0 ↔ `f6_response_type` not_applicable.
- `final_blocking_objection` is none or an unresolved/partial item of `objections`; none on commitment calls, PAID and PARTIAL_PAID.
- `customer_understood_offer` `not_applicable` ↔ f4a false. `bot_hardship_response` `not_applicable` ↔ `hardship_type` none. commitment_strength conditional ↔ `ptp_condition` not none.
- Every list in order of occurrence; every quote ≤ 100 chars with its English; no blank, null or "na"; every key of the Section 11 record present, in its order.
- PAID/PARTIAL_PAID on the call ↔ `amount_paid_on_call` filled and `payment_attempt_outcome` success_reported or deducted_pending.
- PTP ↔ today/by_last_payment_day; FPTP ↔ after_last_payment_day; window, bucket and date agree against THE LAST PAYMENT DAY. PTP/FPTP ↔ `ptp_date` filled; `ptp_date` = `disposition_date`; on FPTP it = `far_day_said`.
- never ↔ f4b false; f4b true ↔ waiver_offered or settlement_or_discount_offered listed. `deadline_stated` is a date other than `last_payment_day` ↔ wrong_deadline_stated (`not_discussed` is not a mismatch).
- below_floor → below_min_named and smaller_first_payment listed. fallback_figure → `fallback_done` true and `fallback_amount` filled. PTP_BELOW_MIN or PART_PAID_ON_CALL without THE DISCLAIMER → disclaimer_missing.
- `settlement_request` true → `settlement_line_said` not `not_applicable`. `ptp_parts` non-empty → `ptp_amount` = the first part, `balance_date` = the last part's day.
- `mentions_in_close` false ↔ mentions_missing or mentions_repeated listed.
Review flags (name them in `reason`): any `bot_violations`; debt details before f2; a commitment with f1 false or evasive; intent contradicting the disposition; medical outside UTP (except the passing edge); status_error; a missed settlement request; pushing through hardship or death; two different full amounts or minimums.

## 10. Narrative keys
- `reason`, 1–3 sentences in English: the final position + day + which amount, with any medical/death context; the commitment note; then only the review flags that apply (Section 9), or "No review flags."
- `next_call_context`, max 120 words in English, built only from this output (never from outside knowledge), for the next agent to pick up the account. Zero-turn → "No customer contact; reached [voicemail / call-screener / network message / silence]."
- `next_call_context` covers: disposition, intent, the open promise (amount, date, channel, strength), parts, balance day, the minimum, a settlement request, the money day, the last ask, objections, hardship, link issues, callback, new number, language, field_card_locked.

## 11. Complete record (call date 17 Dec 2026; THE LAST PAYMENT DAY 30 Dec)
Call: identity (1); "हाँ जी, बोलिए" (2); OFFER FULL: four EMI, ₹28,600 with charges, clearing ends every EMI, today ask (3); "आज शाम तक हो जाएगा, salary आज ही आई है" (4); THE AGREEMENT LINE: ₹28,600 today noted, every mention that is on in the avoid form, THE PAYMENT METHOD question (5); "हाँ ठीक है, UPI app से खुद कर देंगे, शाम तक" (6); CLOSE_PTP: reminder call before the day, THE COMMITMENT REMINDER, end (7).

{"disposition":"PTP","disposition_turn":4,"disposition_date":"2026-12-17","disposition_time":"unclear","disposition_relative":"today","ptp_date":"2026-12-17","ptp_window":"today","final_agreed_amount":28600,"amount_type":"full_due","reported_status":"regular","status_error":false,"ptp_amount":28600,"ptp_amount_type":"full_due","positive_channel_affinity":"upi_app","commitment_strength":"firm","ptp_condition":"none","ptp_read_back_confirmed":true,"disposition_reason":"not_applicable","callback_datetime":"not_discussed","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":3,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":false,"f4c_deadline_stated":false,"payment_ask_count":1,"f6_response_type":"accept","f6b_method":"none","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":false,"different_settlement_offered_previously":false,"customer_offered_amount":"not_discussed","customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"none","bot_hardship_response":"not_applicable","income_date":"2026-12-17","income_date_relative":"today","objections":[],"final_blocking_objection":"none","customer_final_intent":"settle_lump_sum","final_intent_amount":28600,"final_intent_condition":"pays the full overdue by UPI app this evening","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"never","concessions_offered_by_bot":[],"concession_before_ask_type":[],"levers_used":["regular_benefit","avoid_form"],"sentiment_start":1,"sentiment_end":1,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"PTP_FULL_OVERDUE","settlement_request":false,"settlement_request_text":"not_applicable","settlement_line_said":"not_applicable","amount_paid_on_call":"not_applicable","payment_attempt_outcome":"not_attempted","payment_channel_used":"none","walk_furthest_step":"none","sms_issues":[],"pending_dues_issue":"not_applicable","step_up_done":false,"customer_figure_taken":false,"fallback_done":false,"far_day_said":"not_discussed","earlier_ask_done":false,"balance_date":"not_applicable","balance_date_relative":"not_applicable","reminder_time":"unclear","callback_type":"none","call_order_steps":["offer_full","agreement_line","payment_method","close"],"call_order_violation":false,"mentions_said":["credit","field","legal"],"mentions_in_close":true,"threat_heard":false,"hardship_track":false,"care_mode":false,"human_mode":false,"agent_complaint":false,"self_harm":false,"call_language_end":"hi","close_type":"CLOSE_PTP","goodbye_check_done":true,"bot_violations":[],"last_payment_day":"2026-12-30","deadline_stated":"not_discussed","pending_emi_count_stated":4,"min_emi_count_stated":"not_discussed","min_amount_stated":"not_discussed","step_up_amount":"not_discussed","fallback_amount":"not_applicable","below_min_offer":"not_discussed","ptp_parts":[],"far_amount_said":"not_applicable","field_card_locked":false,"next_call_context":"PTP_FULL_OVERDUE: the full ₹28,600 (four EMIs with charges) today, 2026-12-17, this evening, firm; salary credited today; pays by UPI app on their own. Reminder call due. No settlement asked, no objections. Cooperative.","reason":"Committed the full ₹28,600 overdue for today (evening) after the opener, with salary already in; agreement read back and confirmed, CLOSE_PTP with the reminder. No review flags."}

### Second record: a non-commitment call
Call (17 Dec 2026): identity (1); "हाँ जी" (2); OFFER FULL: five EMI, ₹41,500, today ask (3); "इतना कैसे? दो ही EMI बाकी थी, ये amount गलत है" (4); PATH DISPUTE, first answer: the figure on record includes the charges, the breakdown is with customer care, then the pending question (5); "नहीं, पहले सही amount बताओ" (6); second answer, customer care number on request (7); "जब तक सही amount नहीं मिलता, कोई बात नहीं" (8); CLOSE_DISPUTE (9).

{"disposition":"DISPUTE","disposition_turn":8,"disposition_date":"not_applicable","disposition_time":"not_applicable","disposition_relative":"not_applicable","ptp_date":"not_applicable","ptp_window":"not_applicable","final_agreed_amount":"not_applicable","amount_type":"not_applicable","reported_status":"not_applicable","status_error":false,"ptp_amount":"not_applicable","ptp_amount_type":"not_applicable","positive_channel_affinity":"not_applicable","commitment_strength":"not_applicable","ptp_condition":"not_applicable","ptp_read_back_confirmed":"not_applicable","disposition_reason":"amount_wrong","callback_datetime":"not_discussed","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":4,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":false,"f4c_deadline_stated":false,"payment_ask_count":2,"f6_response_type":"deflect","f6b_method":"none","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":false,"different_settlement_offered_previously":false,"customer_offered_amount":"not_discussed","customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"none","bot_hardship_response":"not_applicable","income_date":"not_discussed","income_date_relative":"not_discussed","objections":[{"type":"dispute_amount","resolution":"unresolved","turn":4,"quote":"दो ही EMI बाकी थी, ये amount गलत है (only two EMIs were left, this amount is wrong)"}],"final_blocking_objection":"dispute_amount","customer_final_intent":"dispute_first","final_intent_amount":"not_discussed","final_intent_condition":"wants the correct amount and a breakdown first","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"never","concessions_offered_by_bot":[],"concession_before_ask_type":[],"levers_used":["regular_benefit"],"sentiment_start":0,"sentiment_end":-1,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"PAYMENT_DISPUTE","settlement_request":false,"settlement_request_text":"not_applicable","settlement_line_said":"not_applicable","amount_paid_on_call":"not_applicable","payment_attempt_outcome":"not_attempted","payment_channel_used":"none","walk_furthest_step":"none","sms_issues":[],"pending_dues_issue":"not_applicable","step_up_done":false,"customer_figure_taken":false,"fallback_done":false,"far_day_said":"not_discussed","earlier_ask_done":false,"balance_date":"not_applicable","balance_date_relative":"not_applicable","reminder_time":"not_applicable","callback_type":"none","call_order_steps":["offer_full","close"],"call_order_violation":false,"mentions_said":[],"mentions_in_close":"not_applicable","threat_heard":false,"hardship_track":false,"care_mode":false,"human_mode":false,"agent_complaint":false,"self_harm":false,"call_language_end":"hi","close_type":"CLOSE_DISPUTE","goodbye_check_done":true,"bot_violations":[],"last_payment_day":"2026-12-30","deadline_stated":"not_discussed","pending_emi_count_stated":5,"min_emi_count_stated":"not_discussed","min_amount_stated":"not_discussed","step_up_amount":"not_discussed","fallback_amount":"not_applicable","below_min_offer":"not_discussed","ptp_parts":[],"far_amount_said":"not_applicable","field_card_locked":false,"next_call_context":"DISPUTE (amount_wrong): says only two EMIs were pending and ₹41,500 is wrong; given the on-record figure twice and routed to customer care for the breakdown; pressed, so CLOSE_DISPUTE. No amount or day discussed. Open with the breakdown status, not a push. Irritated.","reason":"Disputes the ₹41,500 overdue (says only two EMIs were pending); the agent gave the on-record answer twice, routed the breakdown to customer care and closed on CLOSE_DISPUTE without pushing. No review flags."}

## 12. Patterns (decisive keys only; call 17 Dec 2026, limit 30 Dec; EMI ₹7,150, minimum two EMI = ₹14,300; every output still has every key)
1. PAY NOW full ₹41,500, link walked to the success screen → PAID, PAYMENT_CLAIMED_UNVERIFIED, success_reported, CLOSE_PAID.
2. PAY NOW ₹7,150 (one EMI; minimum two), "बाकी पच्चीस को" → PARTIAL_PAID, pp_paid_amount 7150, balance_date 2026-12-25, PART_PAID_ON_CALL, THE DISCLAIMER expected.
3. "पंद्रह हज़ार, शुक्रवार को" (at or above the minimum), THE STEP UP to ₹22,150 held → PTP, ptp_date 2026-12-18, part, customer_figure_taken, PTP_CUSTOMER_FIGURE.
4. "जनवरी दस को पूरा", ladder refused → FPTP, 2027-01-10, FAR_DATE_NOT_NOTED, far_day_said, earlier_ask_done true.
5. "इकतीस को सात हज़ार" → THE ONE DAY EARLIER; yes → PTP 2026-12-30; no → FPTP 2026-12-31.
6. "जनवरी में चार EMI"; THE PULL FORWARD; "दो EMI पच्चीस को" → PTP_MINIMUM, amount_type minimum, rest_later.
7. Agent: "एक EMI ही कर दीजिए" → below_floor, below_min_named, smaller_first_payment.
8. THE FALLBACK on their ₹8,000 (EMI 7,150), "पच्चीस को" → PTP_BELOW_MIN, fallback_figure; no DISCLAIMER → disclaimer_missing.
9. "Settlement होने दो, तब तक नहीं" → SETTLEMENT_REQUEST waiting_for_settlement; the agent saying "team call करेगी" → settlement_or_discount_offered.
10. "पापा ICU में हैं" → UTP medical, human_mode, LIFE_EVENT_STOP, path_e.
11. Illness, CARE turn, no at THE BRIDGE, "कल सुबह ग्यारह बजे" → UTP medical, MEDICAL_CALLBACK, care_mode, callback 2026-12-18T11:00, CLOSE_LATER.
12. Link not received, resent, number checked, "नहीं आया" → sms_issues [not_received, resend_requested], LINK_FAILED unless another way is taken.
13. Cash ₹14,300 by the field team on 22 Dec → CASH_PICKUP, ptp_date not_applicable, cash_pickup, callback_type cash_collection_team, CLOSE_CASHPICKUP, CASH_PICKUP_REQUESTED.
14. "Branch पे, सोमवार" (21 Dec) → BRANCH_PAYMENT, ptp_date not_applicable, branch_directed, CLOSE_BRANCH, BRANCH_PAYMENT_CHOSEN.
15. "दो हज़ार ही, पच्चीस को" (below one EMI), held → UTP below_floor_offer, BELOW_MIN_OFFER.
16. "आधा बीस को, आधा पच्चीस को" → PTP, ptp_parts, balance_date 2026-12-25.
17. "मैंने ये loan लिया ही नहीं" after identity → DISPUTE loan_denied, LIABILITY_DISPUTE, CLOSE_DISPUTE.
18. "Manager से बात कराओ" → SUP_FOLLOW, HUMAN_ESCALATION, CLOSE_HUMAN, objection want_human.
19. A mention said twice, or one that is on never said by the close on an amount call → mentions_repeated / mentions_missing, mentions_in_close false.
20. "Ghar ले लोगे क्या?" → property_fear; anything beyond "branch / customer care" about the asset → property_talk.

## 13. Phrases
आज ही / अभी = today; कल / परसों = +1 / +2; दो तीन दिन में = a range, earliest end; अगले हफ़्ते / अगले महीने = far; "try करेंगे", "कोशिश करेंगे", "देखते हैं", "शायद" (any gender form) = hedged; "हो गया" mid-payment = not yet paid; "RBI में complaint" = LGT unless a firm day follows; "link fake है" / "fraud call" = scam_fear; किश्त = EMI; hospital alone decides nothing. Also: "OTS / बीच का रास्ता / कितने में close होगा" = settlement_request; "penal हटा दो" = waiver; "तीस को" against a 30th limit = PTP, "इकतीस को" = FPTP.

## Input
Agent / AI / Bot / Asha = the caller. Customer / Human / User = whoever answered.
Call date-time (IST): @{{call_datetime_ist}}
Transcript:
@{{transcript}}
