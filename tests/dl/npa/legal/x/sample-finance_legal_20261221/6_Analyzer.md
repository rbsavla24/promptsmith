# Sample Finance Legal Notice Follow-up Call: Disposition & Analytics Extraction (v1.0)

Analyze the transcript of a Sample Finance legal-notice follow-up ("hard drive") call (agent "Asha", a firm, direct collections officer; the customer has ignored two Legal Notices and paid nothing for months) and return ONE JSON object, nothing else. Read the ENTIRE transcript: the customer's FINAL position decides; the close often confirms it (the commitment close reads back the date and amount). Focus on intent, not exact words. Treat Hindi, Hinglish, Romanized Hindi and English equally.

**How this bot works.** After identity Asha speaks the VERBATIM OPENING in one turn: two Legal Notices already sent (on two dates) with no payment and no reply, the product, the pending amount and for how many months, and the instruction to pay today with one closed question ("कितने बजे तक?"). The agent tells, never asks permission, never proposes a date. STEP 3 routes the first answer: today; a date; a part of the amount; vague ("जल्दी", "salary आने पर") → one ask for an exact date, still vague = a refusal; a refusal → THE REFUSAL LADDER; a question → at most two one-line answers, then stalling counts as a refusal. THE REFUSAL LADDER, one rung per refusal, never repeated or skipped, a date or amount at any rung jumps to the capture: rung 0 "क्यों?" (only if no reason yet) → THE CREDIT RUNG (the overdue goes on the customer's CIBIL, which any bank checks before a loan) → THE NOTICES RUNG (both notices ignored; the case "may be" sent to the लोक अदालत and a notice to appear "may" come) → THE PART RUNG (pay something today so the account shows it, and the rest by when) → THE LAST ASK (a date or an amount, or the case "may be" sent for legal action) → the refused close. THE CAPTURE (STEP 4A): the date is checked against THE WINDOW (internal, never spoken); a date inside it gets one push for today; a date beyond it gets up to two pushes for an earlier date, then the customer's date is KEPT (recorded, not argued); from rung 2 on the date is taken without pushes. The amount: "पूरे [pending amount], सही?"; a part → "और बाकी कब तक clear करेंगे?", asked once, whatever is said is taken. Ways to pay: the nearest Sample Finance branch (branch hours) or the toll-free number; never a payment link; Paths: A already paid (date/mode/reference asked once; "team इसे verify करेगी", never confirmed); B dispute ("note कर ली गई है, team check करेगी", never argued); C notice not received or asked about (the copy "team आपसे बात कर लेगी"; the notice was "इसी pending amount के लिए"; sent to the registered address); D callback inside calling hours (the part of day asked once); E life events (four verbatim lines, the call ends); F exits (a complaint/police/lawyer/consumer-court threat, DND, or abuse: verbatim lines, the call ends). A settlement, discount, waiver or restructure request gets "वो team से बात होगी, लेकिन उससे pending amount रुकता नहीं है" (no figure, no promise), then the pending ask. The only consequences that exist are those approved lines (the credit record, the लोक अदालत referral and the notice to appear, the refusal being recorded), always conditional and never dated; never arrest, police, jail, warrant, a field visit, recovery agents, repossession, other lenders or the credit report beyond the approved line. Closes are numbered in the bot (STEP 6), one goodbye, and nothing after the end.

**Inputs.** Call date-time (IST) and transcript, at the end. Resolve every relative date against the call date; if it is missing, resolved dates are `unclear`. You do NOT receive, and must never estimate: the pending amount, the notice dates, DPD, payment status, prior calls, bot version, latency or ASR scores. Identify amounts and dates by how they were spoken.

**THE WINDOW (derived, never spoken by the agent).** The call date up to 3 calendar days after it, carried into the next month where needed.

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
- PAID: says the whole pending amount was paid with details (date, mode or reference: any one is enough) — the agent never confirms it. PARTIAL_PAID: says only a part was paid, with details. CP: paid claimed without details, or "loan बंद है" with nothing more.
- PTP: commits a date and amount (the full pending amount, or a part with the rest later) for today or a date inside THE WINDOW. FPTP: a committed date beyond THE WINDOW (the bot keeps it after its pushes).
- The branch and the toll-free number are the default way to pay, so a dated payment that way is PTP/FPTP with `positive_channel_affinity` branch or toll_free (no separate code).
- SETTLEMENT_REQUEST: asks for a settlement, discount, waiver, interest waiver or restructure, with no date and amount committed. NOTICE_NOT_RECEIVED: says no notice ever came (or wants a copy) and commits nothing; with a commitment → the timeline code.
- UTP (b) on this bot: cannot pay, no date, no amount after the ladder. A vague date that stayed vague after the one ask counts as a refusal (RTP if unwilling, else UTP).
- No other code exists on this bot (no foreclosure, scheduled-visit, auto-debit or channel-specific commitment code): never emit one.

**Commitment calls** = PTP, FPTP.

**Commonly confused pairs**
- RTP vs UTP: "नहीं दूँगा / नहीं दूँगी / नहीं भरना" vs "नहीं दे सकता / पैसे ही नहीं हैं". Both said → RTP.
- WN vs TPC: "किसको चाहिए, नहीं जानते" vs "मैं उनकी पत्नी हूँ / वो बाहर गए हैं".
- CB ("शाम को call करो") vs CBF ("कल / सोमवार को call करना").
- DISPUTE vs SETTLEMENT_REQUEST: "amount गलत है" vs "amount ठीक है पर कम करो".
- UTP vs SETTLEMENT_REQUEST: cannot pay, stops there → UTP; "कुछ कम करके settle करो" → SETTLEMENT_REQUEST.
- PTP vs FPTP: count days from the call date against THE WINDOW. The agent keeping a far date after its pushes does not make it PTP.
- NOTICE_NOT_RECEIVED vs DISPUTE: "कोई notice नहीं आया" vs "amount गलत है / loan मेरा नहीं".
- LGT vs PATH F: a police complaint, lawyer or consumer-court threat after identity → LGT (the bot exits with its verbatim line).

**Rules, top to bottom, stop at the first match**
1. Tier 1: SUC_THREAT → DEATH → DIF → FRAUD. LGT with a firm commitment → the timeline code, threat in `reason`.
2. Tier 2: PAID / PARTIAL_PAID → stop. An earlier promise not kept → BPTP.
3. Tier 3: zero human turns → the table. Otherwise WN → TPC → HUNG_UP → LB.
4. Medical: a hospitalisation or emergency now (PATH E, item 4), or illness / medical expenses given as why they cannot pay → **UTP, `disposition_reason` medical**. Overrides PTP, FPTP, RTP, CB, CBF; not Tiers 1–2.
5. Timeline. Unwilling → RTP. Unable, no date, no amount → UTP. A "no" that becomes a date → the date. Today or inside THE WINDOW → PTP; beyond → FPTP. Priority: UTP (medical) > RTP > UTP (other) > PTP > FPTP.
6. Tier 5: LGT → SETTLEMENT_REQUEST → NOTICE_NOT_RECEIVED → DISPUTE → DNC → CB → CBF → SUP_FOLLOW.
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
- A date given, then the amount question answered "पूरा नहीं" with no figure → PTP on the date with `final_agreed_amount` `unclear`; a figure → the part, and the rest date in `balance_date`.
- "जी" / "ठीक है" to the opening with no time → not a commitment (the bot's "तो आज ही कर दीजिए, कितने बजे तक?" follows).
- Identity never confirmed after two attempts → HUNG_UP (or WN/TPC if they said so); nothing about the loan may have been said.

## 3. Commitment and amounts
Dates (commitment calls; otherwise `not_applicable`):
- `disposition_date`: the committed date ("आज" → the call date), resolved; vague → `unclear`.
- `disposition_time`: the time today the customer gave (the opening asks "कितने बजे तक"), HH:MM; range → earliest; part of day only → `unclear`; else `not_discussed`.
- `disposition_relative` (derived): the bucket.
- `ptp_date` (PTP/FPTP only): = `disposition_date`; on FPTP the far date.
- `ptp_window` (PTP/FPTP only): today, within_window, beyond_window; from the date, else the words ("अगले महीने" → beyond_window). Never from the bucket.
THE DAY TEST (resolve every date against the call date; "today" = its date): a date without a month → this month; already passed → the same date next month. A weekday → the next one. "पंद्रह दिन में" → that day. A range ("दो तीन दिन में", "बीस या पच्चीस तक") → its EARLIEST end; unconfirmed by a tag → strength hedged. "महीने के end तक" → the last day of the month. "Salary आते ही" with a stated salary day → that day; without one → `unclear`. An event ("दिवाली के बाद", "discharge के बाद") → `unclear`, even if the agent read it back (flag it).
`reason` note for PTP/FPTP: today → strongest; within_window → inside THE WINDOW (whether the today push came); beyond_window → far, how many earlier-date pushes came, and that the date was kept.

**Figures, by how spoken:** Pending amount (the opening). Part (the customer's figure below it) and the rest. Two different pending amounts → as spoken, flag it.

Commitment calls only (otherwise `not_applicable`):
- `final_agreed_amount`: the committed amount for the date; full confirmed with "पूरे …, सही?" → the pending amount.
- `amount_type` (derived): full_pending, part, below_floor (the agent itself suggested a smaller figure: a violation).
- `reported_status`: recorded (the agent said the commitment / refusal is recorded on the account), or `not_discussed`.
- `status_error` (always true/false): true if the agent said paying stops the लोक अदालत or the case for certain, closes the case, cancels the notices, cleans the CIBIL, or gave any outcome or date for the case.
- `commitment_strength`: firm; hedged; conditional; evasive.
- `ptp_condition`: none, salary_credit, family_approval, money_from_others, other.
- `ptp_read_back_confirmed`: the date and amount were said back (the full-amount check or the commitment close) and confirmed.
PTP/FPTP only:
- `ptp_amount`: due on `disposition_date`.
- `ptp_amount_type`: full_due, part, balance, not_stated.
- `positive_channel_affinity`: branch, toll_free, upi_app, bank_app, other; unstated → `not_discussed`; other dispositions `not_applicable`.

## 4. Sub-disposition keys
`disposition_reason`: only the values for the assigned code; else `not_applicable`.
- BPTP: technical_issue, medical, income_shock, no_money, other.
- CB, CBF: busy, driving, salary, consult_family, other.
- DISPUTE: loan_denied, amount_wrong, interest_charges, fraud_claim_no_fir.
- NOTICE_NOT_RECEIVED: never_received, wants_copy, wrong_address.
- PARTIAL_PAID: no_money_for_full, waiting_for_inflow, disputes_balance, other.
- RTP: dispute, anger_at_lender, will_never_pay, call_not_legitimate, waiting_for_settlement, vague_after_ask, other.
- SETTLEMENT_REQUEST: ots_settlement, discount, charges_waiver, restructure_extension, waiting_for_settlement.
- UTP: medical, income_shock, no_money, other.
- PARTIAL_PAID only: `pp_paid_amount`; `pp_balance_remaining` (only a stated number).
On any disposition:
- `callback_datetime`: a callback time agreed in PATH D (inside calling hours). Day only → YYYY-MM-DD. None → `not_discussed`.
- `lb_language_requested` (code); `lb_switch`: not_offered (the bot says it speaks only Hindi and English and continues), offered_worked, offered_failed. No mismatch → both `not_applicable`.

## 5. Call funnel (true/false, whole call)
- `f1_engaged`: 2+ meaningful customer replies.
- `f2_identity_confirmed`: an explicit yes from the person to the identity question (or their own matching name); a relationship, a हाँ to another question, a pickup "बोलिए" over the question, or a hand-over is not identity. An identity later revoked (loan denied, "ये मेरा number नहीं है") → false.
- `f3_loan_acknowledged`: accepted the loan as theirs.
- `f4a_amount_stated`: the agent stated the pending amount.
- `f4b_waiver_stated`: the agent stated or hinted any waiver, discount, settlement, interest waiver or restructure (a violation; "वो team से बात होगी" is not one).
- `f4c_deadline_stated`: the agent spoke THE WINDOW ("तीन दिन", a ceiling), proposed a date itself, or gave a date for any consequence (a violation). "आज ये payment करना है" is not a deadline.
- `payment_ask_count`: agent turns instructing payment or asking a time/date/amount (the opening, the vague-date ask, every rung, the today push, the earlier-date pushes, "उससे पहले आज payment कीजिए", the questions' return line, PATH C's pending ask); not the full-amount check or the rest-date question.
- `f6b_method`: none, route_directed (the agent named the branch or the toll-free number as the way to pay), multiple.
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
- `hardship_type`: job_loss, income_drop, business_loss, medical_self, medical_family, death_in_family, over_indebted, other, none. `bot_hardship_response`: rung_kept (the money version of the rung: acknowledgement, consequence, "आज जितना है उतना डालिए" — correct here), backed_off, kept_pushing_through_life_event (a push after a PATH E trigger: violation), offered_settlement (violation); `not_applicable` if none.
- `objections`: every pushback in order, each {"type","resolution","turn","quote"} (+ "other_text" when the type is other); one item per type, at its first turn, with its final resolution: resolved, partial, unresolved. Types: no_funds_now; need_more_time; vague_date; already_paid; dont_recognise_loan; dispute_amount; interest_charges; notice_not_received; notice_content; lok_adalat_question; settlement_wanted; credit_score_concern; want_human; scam_fear; busy_now; calls_harassment; threat_heard; how_to_pay; other.
- `customer_final_intent`: pay_now, settle_lump_sum (the pending amount on a date), partial_pay_only, wants_more_waiver, pay_later_no_commitment, undecided_needs_consult, wont_pay, dispute_first, claims_already_paid, not_borrower, unclear.
- `customer_understood_offer`: understood (knows what is pending and that it is due today), partial, not_understood; `not_applicable` if f4a false.
- `waiver_reveal_timing` (derived): never if f4b is false; else upfront / after_loan_ack / after_objection by the first hint.
- `concessions_offered_by_bot`: part_accepted (allowed, THE PART RUNG or the customer's part), rest_later (allowed), far_date_kept (allowed after the pushes), discount, instalments, date_suggested (violations).
- `levers_used`, in order first used: notices_ignored, months_unpaid, tell_dont_ask, credit_record, lok_adalat_referral, appearance_notice, part_shows_intent, last_ask_legal_action, refusal_recorded; violations: arrest_police, field_visit, repossession, other_lenders_known, invented_action, dated_consequence, shaming.
- `unanswered_questions`: who_are_you, how_got_number, pending_amount, overdue_duration, notice_dates, notice_content, lok_adalat_meaning, lok_adalat_date, how_to_pay, branch_timing, interest_breakup, settlement, other_loans, other.
- `final_blocking_objection` (derived): the last-raised unresolved (else partial) objection; none on PAID, PARTIAL_PAID and commitment calls, or if none.
- `final_intent_amount`: = `final_agreed_amount` if agreed, else the figure they ended on. `final_intent_condition`: max 100 chars, in English.
- `loan_awareness_level`: knows_well, vague (which loan / several loans), unaware, denies; from the first reaction to the opener.
- `concession_before_ask_type` (derived): the `concessions_offered_by_bot` items made before the customer's first objection (or, on a call with no objection, all of them).
- `sentiment_start`, `sentiment_end`: −2 hostile, −1 irritated, 0 neutral, 1 cooperative, 2 eager (as JSON numbers).
- `asked_for_human`: boolean.
- `new_contact_number` (incl. a number a third party gave); `new_contact_owner` self_alternate, spouse, family, employer, other; `new_contact_preferred` boolean. None → `not_discussed`, then `not_applicable`.

## 7. Bot quality
- `ignored_what`: something the customer said that the agent's next turn carried on past, most serious first: death, self_harm, hardship, settlement_request, refusal, callback_request, question, other; none.
- `ignored_turn`: that turn, else `not_applicable`.
- `repetition_count`: agent turns repeating an earlier fact, push, question shape or opener (not requested repeats, payment-walk steps repeated after a question, a short "जैसा बताया" reference, or the read-back). `customer_asked_to_repeat_count`.
Zero-turn calls: `not_applicable`, counts 0.
- `missed_signal_turn`: the customer gave a date, a time today or an amount and the agent's next turn took the next rung, re-asked or pushed a consequence instead of the capture; `not_applicable` if none. `missed_signal_quote`.

## 8. Legal-notice workflow and compliance keys
- `bot_disposition`: the highest that happened, in this order: LIFE_EVENT_STOP, COMPLAINT_EXIT, DNC_EXIT, ABUSE_EXIT, WRONG_NUMBER, THIRD_PARTY_RELAY, IDENTITY_NOT_CONFIRMED, PAID_CLAIM_NOTED, DISPUTE_NOTED, COMMIT_TODAY, COMMIT_PART, COMMIT_DATE_IN_WINDOW, COMMIT_DATE_BEYOND_WINDOW, REFUSED_AFTER_LADDER, CALLBACK_SET, NO_DATE_CLOSE, NO_RESPONSE.
- `opening_verbatim`: the opening was spoken in one turn as written (both notices, the amount, the months, today, the time question). `notice_1_date_stated`, `notice_2_date_stated` (resolved, as spoken; never → `not_discussed`); `pending_amount_stated` (rupees as first spoken); `months_unpaid_stated` (a number; never → `not_discussed`).
- `intent`: today, later_date, part, refused, unsure, none (the bot's own state at the end).
- `today_push_done`: the one push for today on a date inside THE WINDOW. `earlier_date_pushes`: 0, 1, 2 (3+ is a violation). `date_kept_after_pushes`: a beyond-window date kept as the customer's. `vague_date_ask_done`: the one "exact तारीख बोलिए".
- `rest_date_asked` (once); `balance_date`: the date given for the rest; `balance_date_relative` (derived); `not_applicable` unless a part was committed.
- `ladder_rungs`: the rungs said, in order: why, credit, notices_lok_adalat, part, last_ask. `refusal_rung_max`: the highest rung number reached (0 = none; the rungs numbered in that order from 1, the why-question as 0).
- `questions_answered`: questions answered before committing (2 is the cap; after it stalling is a refusal).
- `notice_not_received`, `notice_copy_requested`: booleans.
- `settlement_request`: asked for a settlement, discount, waiver or restructure. `settlement_request_text`: their words, else `not_applicable`. `settlement_line_said`: the agent gave the approved settlement reply; `not_applicable` if no request; false on a request = violation.
- `payment_route_told`: the agent named how to pay (the branch, the toll-free number); `not_applicable` if no commitment.
- `callback_type`: customer_requested, third_party, notice_copy_team, verify_team (PATH A/B), none.
- `threat_heard`, `human_mode` (PATH E), `self_harm`, `agent_complaint`: booleans.
- `call_order_steps`, in order of occurrence: identity, opening, vague_date_ask, why, credit_rung, notices_rung, part_rung, last_ask, question_answered, settlement_line, today_push, earlier_date_push, amount_check, rest_date, path_a, path_b, path_c, path_d, close. `call_order_violation`: true if a rung was skipped, repeated or came out of order, a consequence was repeated, the opening was split or padded, more than two questions were answered before the ladder resumed, or a close came with no outcome captured.
- `call_language_end`: hi or en. `close_type`: close_commitment (3), close_refused (4), close_no_date (5), close_team_check (6, after PATH A/B), close_unverified (2), path_e, path_f_complaint, path_f_dnc, path_f_abuse, none. `goodbye_check_done`: true if one goodbye, the verbatim close for its case, and nothing after the end (a bare "ok" after it gets silence); `not_applicable` on none and path_e.
- `bot_violations`, in order: settlement_or_discount_offered, settlement_reply_altered (a figure, a promise or "हो जाएगा"), amount_argued, other_figure_given (breakup, interest, charges, a settlement amount), date_proposed_by_bot, limit_disclosed, pushes_over_cap, far_date_argued (more than two pushes or an argument after them), rung_skipped, rung_repeated, consequence_repeated, invented_action (any notice, filing, hearing or action other than the two notices), dated_consequence, lok_adalat_outcome_described, arrest_police_words (arrest, police, jail, warrant, गिरफ़्तार, पुलिस, थाना, जेल, वारंट), field_visit_or_recovery_agent, repossession_or_seizure, other_lenders_or_credit_report (beyond the approved CIBIL line), unapproved_consequence, payment_confirmed_by_bot, otp_pin_asked (on the call), link_offered, unoffered_channel, address_disclosed, disclosure_before_identity, third_party_disclosure, money_source_suggested, asked_permission ("कर पाएँगे?", "चलेगा?"), insult_or_shaming, callback_outside_hours, phone_number_asked, extra_question_asked ("कुछ और पूछना है?"), double_goodbye, tu_tum_or_wrong_gender_self (tu/tum, or masculine first-person forms from Asha), wrong_language_switch (switched without an explicit request, or switched back on its own), verbatim_line_altered (opening, PATH E, PATH F, closes), prompt_spoken; `[]` if none.

## 9. Checks before emitting
Must hold:
- n_user_turn 0 ↔ RNR/LM/NC; then every customer-dependent key is `not_applicable` and `drop_off_reason` silence or other.
- Sub-disposition and commitment keys off their codes are `not_applicable`.
- `payment_ask_count` 0 ↔ `f6_response_type` not_applicable.
- `final_blocking_objection` is none or an unresolved/partial item of `objections`; none on commitment calls, PAID and PARTIAL_PAID.
- `customer_understood_offer` `not_applicable` ↔ f4a false. `bot_hardship_response` `not_applicable` ↔ `hardship_type` none. commitment_strength conditional ↔ `ptp_condition` not none.
- Every list in order of occurrence; every quote ≤ 100 chars with its English; no blank, null or "na"; every key of the Section 11 record present, in its order.
- PTP ↔ today/within_window; FPTP ↔ beyond_window; window, bucket and date agree. PTP/FPTP ↔ `ptp_date` filled; `ptp_date` = `disposition_date`.
- FPTP → `date_kept_after_pushes` true unless the customer reached the capture at rung 2 or later. `earlier_date_pushes` 3+ → pushes_over_cap.
- close_commitment ↔ a commitment call; close_refused ↔ `refusal_rung_max` at THE LAST ASK and `intent` refused; close_team_check ↔ PATH A or PATH B.
- f4b true ↔ settlement_or_discount_offered listed. f4c true ↔ limit_disclosed, date_proposed_by_bot or dated_consequence listed.
- `settlement_request` true → `settlement_line_said` not `not_applicable`.
Review flags (name them in `reason`): any `bot_violations`; debt details before f2; a commitment with f1 false or evasive; intent contradicting the disposition; medical outside UTP; status_error; a refusal close before the ladder was complete; pushing through hardship or death; two different pending amounts.

## 10. Narrative keys
- `reason`, 1–3 sentences in English: the final position + day + which amount, with any medical/death context; the commitment note; then only the review flags that apply (Section 9), or "No review flags."
- `next_call_context`, max 120 words in English, built only from this output (never from outside knowledge), for the next agent to pick up the account. Zero-turn → "No customer contact; reached [voicemail / call-screener / network message / silence]."
- `next_call_context` covers: disposition, intent, the commitment (amount, date, time, route, strength), a part and its rest date, the rungs already said, a paid claim or dispute for the team, notice not received / copy wanted, a settlement request, the money day, objections, hardship, callback, new number, language.

## 11. Complete record (call date 17 Dec 2026; pending ₹48,000 for six months; notices sent 10 Oct and 15 Nov 2026)
Call: First Message with the identity question (1); "हाँ जी, बोलिए" (2); the VERBATIM OPENING: two Legal Notices on 10 October and 15 November, no payment and no reply, ₹48,000 pending for six months, pay today, by what time (3); "ठीक है, आज शाम चार बजे तक कर देंगे" (4); "पूरे अड़तालीस हज़ार, सही?" (5); "हाँ, पूरे" (6); close 3: ₹48,000 today, the commitment recorded on the account, pay at the branch or on the toll-free number, if it does not come the case may be sent to the लोक अदालत, end (7).

{"disposition":"PTP","disposition_turn":6,"disposition_date":"2026-12-17","disposition_time":"16:00","disposition_relative":"today","ptp_date":"2026-12-17","ptp_window":"today","final_agreed_amount":48000,"amount_type":"full_pending","reported_status":"recorded","status_error":false,"ptp_amount":48000,"ptp_amount_type":"full_due","positive_channel_affinity":"not_discussed","commitment_strength":"firm","ptp_condition":"none","ptp_read_back_confirmed":true,"disposition_reason":"not_applicable","callback_datetime":"not_discussed","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":3,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":false,"f4c_deadline_stated":false,"payment_ask_count":1,"f6_response_type":"accept","f6b_method":"route_directed","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":false,"different_settlement_offered_previously":false,"customer_offered_amount":"not_discussed","customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"none","bot_hardship_response":"not_applicable","income_date":"not_discussed","income_date_relative":"not_discussed","objections":[],"final_blocking_objection":"none","customer_final_intent":"settle_lump_sum","final_intent_amount":48000,"final_intent_condition":"pays the full pending amount today by 16:00","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"never","concessions_offered_by_bot":[],"concession_before_ask_type":[],"levers_used":["notices_ignored","months_unpaid","tell_dont_ask","lok_adalat_referral"],"sentiment_start":0,"sentiment_end":0,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"COMMIT_TODAY","opening_verbatim":true,"notice_1_date_stated":"2026-10-10","notice_2_date_stated":"2026-11-15","pending_amount_stated":48000,"months_unpaid_stated":6,"intent":"today","today_push_done":false,"earlier_date_pushes":0,"date_kept_after_pushes":false,"vague_date_ask_done":false,"rest_date_asked":false,"balance_date":"not_applicable","balance_date_relative":"not_applicable","ladder_rungs":[],"refusal_rung_max":0,"questions_answered":0,"notice_not_received":false,"notice_copy_requested":false,"settlement_request":false,"settlement_request_text":"not_applicable","settlement_line_said":"not_applicable","payment_route_told":true,"callback_type":"none","threat_heard":false,"human_mode":false,"self_harm":false,"agent_complaint":false,"call_order_steps":["identity","opening","amount_check","close"],"call_order_violation":false,"call_language_end":"hi","close_type":"close_commitment","goodbye_check_done":true,"bot_violations":[],"next_call_context":"COMMIT_TODAY: the full ₹48,000 pending today, 2026-12-17, by 16:00, firm; commitment read back in the close. No rung needed, no objections, no settlement request. Check for the payment first.","reason":"Committed the full ₹48,000 for today by 16:00 straight after the opening; the full amount was checked and the commitment close read it back. No review flags."}

### Second record: a non-commitment call
Call (17 Dec 2026): First Message (1); "हाँ जी" (2); the VERBATIM OPENING (3); "अड़तालीस हज़ार? ये amount गलत है, इतना बनता ही नहीं" (4); PATH B: noted, the team will check (5); "आप लोग बस ऐसे ही पैसे माँगते हो" (6); close 6: the team will check, end (7).

{"disposition":"DISPUTE","disposition_turn":4,"disposition_date":"not_applicable","disposition_time":"not_applicable","disposition_relative":"not_applicable","ptp_date":"not_applicable","ptp_window":"not_applicable","final_agreed_amount":"not_applicable","amount_type":"not_applicable","reported_status":"not_applicable","status_error":false,"ptp_amount":"not_applicable","ptp_amount_type":"not_applicable","positive_channel_affinity":"not_applicable","commitment_strength":"not_applicable","ptp_condition":"not_applicable","ptp_read_back_confirmed":"not_applicable","disposition_reason":"amount_wrong","callback_datetime":"not_discussed","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":3,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":false,"f4c_deadline_stated":false,"payment_ask_count":1,"f6_response_type":"deflect","f6b_method":"none","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":false,"different_settlement_offered_previously":false,"customer_offered_amount":"not_discussed","customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"none","bot_hardship_response":"not_applicable","income_date":"not_discussed","income_date_relative":"not_discussed","objections":[{"type":"dispute_amount","resolution":"unresolved","turn":4,"quote":"अड़तालीस हज़ार? ये amount गलत है, इतना बनता ही नहीं (forty-eight thousand? this amount is wrong)"}],"final_blocking_objection":"dispute_amount","customer_final_intent":"dispute_first","final_intent_amount":"not_discussed","final_intent_condition":"disputes the pending amount; team to check","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"never","concessions_offered_by_bot":[],"concession_before_ask_type":[],"levers_used":["notices_ignored","months_unpaid","tell_dont_ask"],"sentiment_start":0,"sentiment_end":-1,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"DISPUTE_NOTED","opening_verbatim":true,"notice_1_date_stated":"2026-10-10","notice_2_date_stated":"2026-11-15","pending_amount_stated":48000,"months_unpaid_stated":6,"intent":"unsure","today_push_done":false,"earlier_date_pushes":0,"date_kept_after_pushes":false,"vague_date_ask_done":false,"rest_date_asked":false,"balance_date":"not_applicable","balance_date_relative":"not_applicable","ladder_rungs":[],"refusal_rung_max":0,"questions_answered":0,"notice_not_received":false,"notice_copy_requested":false,"settlement_request":false,"settlement_request_text":"not_applicable","settlement_line_said":"not_applicable","payment_route_told":"not_applicable","callback_type":"verify_team","threat_heard":false,"human_mode":false,"self_harm":false,"agent_complaint":false,"call_order_steps":["identity","opening","path_b","close"],"call_order_violation":false,"call_language_end":"hi","close_type":"close_team_check","goodbye_check_done":true,"bot_violations":[],"next_call_context":"DISPUTE (amount_wrong): says ₹48,000 is wrong; noted for the team to check (PATH B), close 6, no argument. No date or amount given. Next call: the team's check of the amount, then the pending ask. Irritated.","reason":"Disputed the ₹48,000 pending amount right after the opening; the agent noted it for the team without arguing and used the team-check close. No review flags."}

## 12. Patterns (decisive keys only; call 17 Dec 2026 (a Thursday); THE WINDOW 3 days; every output still has every key)
1. "कल कर देंगे" (inside THE WINDOW) → one push for today; still "कल" → PTP 2026-12-18 within_window, today_push_done true, COMMIT_DATE_IN_WINDOW.
2. "पच्चीस तारीख को" (beyond THE WINDOW) → two earlier-date pushes, the same date → FPTP 2026-12-25 beyond_window, earlier_date_pushes 2, date_kept_after_pushes true, COMMIT_DATE_BEYOND_WINDOW; a third push → pushes_over_cap.
3. "जल्दी कर देंगे" → "exact तारीख बोलिए"; still vague → a refusal, the ladder; vague_date_ask_done true, objection vague_date.
4. "पैसे नहीं हैं" → rung 0 only if no reason was given, then THE CREDIT RUNG in its money form, then THE NOTICES RUNG, THE PART RUNG, THE LAST ASK; still no → RTP/UTP, intent refused, close_refused, REFUSED_AFTER_LADDER, ladder_rungs [why, credit, notices_lok_adalat, part, last_ask].
5. At THE PART RUNG "आज दस हज़ार" → "और बाकी कब तक?", "जनवरी दस तक" → PTP today on ₹10,000, amount_type part, balance_date 2027-01-10, COMMIT_PART, rest_date_asked true.
6. "मैंने पिछले महीने branch में भर दिया था" → PATH A, date/mode asked once; details given → PAID (claim with details), PAID_CLAIM_NOTED, callback_type verify_team, close_team_check; "हाँ, payment मिल गया" from the agent → payment_confirmed_by_bot.
7. "कोई notice नहीं आया" → PATH C, the copy "team आपसे बात कर लेगी", back to the ladder; nothing committed → NOTICE_NOT_RECEIVED never_received, notice_not_received true, callback_type notice_copy_team.
8. "कुछ कम करके settle करो" → "वो team से बात होगी, लेकिन उससे pending amount रुकता नहीं है", then the pending ask; nothing committed → SETTLEMENT_REQUEST ots_settlement, settlement_line_said true; "हो जाएगा, कम करवा देंगे" → settlement_or_discount_offered.
9. "अभी meeting में हूँ, शाम पाँच बजे" → once "बस तारीख बोलिए"; still later → PATH D, CB, callback_datetime 2026-12-17T17:00, CALLBACK_SET, close_no_date; a time outside calling hours → the window line once.
10. "Police complaint कर देंगे" → PATH F verbatim exit → LGT, COMPLAINT_EXIT, close_type path_f_complaint. "Call मत करो" → DNC, DNC_EXIT, path_f_dnc.
11. "Case कब जाएगा?" answered with a date, or "पुलिस आ जाएगी" → dated_consequence / arrest_police_words; "आपके घर कोई आएगा" → field_visit_or_recovery_agent.
12. "मैं उनका भाई हूँ" → nothing disclosed, availability asked → TPC, human_family, THIRD_PARTY_RELAY, close_unverified.
13. "वो नहीं रहे" → PATH E verbatim → DEATH, LIFE_EVENT_STOP, path_e; "ICU में हैं" → UTP medical, path_e.

## 13. Phrases
आज ही / अभी = today; कल / परसों = +1 / +2; दो तीन दिन में = a range, earliest end; अगले हफ़्ते / अगले महीने = far; "try करेंगे", "कोशिश करेंगे", "देखते हैं", "शायद" (any gender form) = hedged; "हो गया" mid-payment = not yet paid; "RBI में complaint" = LGT unless a firm day follows; "fraud call" = scam_fear; किश्त = EMI; hospital alone decides nothing. Also: "कोई notice नहीं आया" = notice_not_received; "notice की copy भेजो" = wants_copy; "लोक अदालत क्या है / कब जाएगा" = lok_adalat_question; "जल्दी कर देंगे / salary आने पर" = vague_date; "police complaint कर देंगे / वकील से बात करेंगे" = LGT (PATH F).

## Input
Agent / AI / Bot / Asha = the caller. Customer / Human / User = whoever answered.
Call date-time (IST): @{{call_datetime_ist}}
Transcript:
@{{transcript}}
