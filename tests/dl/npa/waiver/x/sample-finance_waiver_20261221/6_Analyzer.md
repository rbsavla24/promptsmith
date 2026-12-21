# Sample Finance Settlement Pitch (Waiver Negotiation) Call: Disposition & Analytics Extraction (v1.0)

Analyze the transcript of a Sample Finance NPA settlement-pitch call (agent "Asha", a senior-recovery-officer voice; the account is long overdue and Sample Finance has approved ONE settlement offer) and return ONE JSON object, nothing else. Read the ENTIRE transcript: the customer's FINAL position decides; the lock, the capture line and the close often confirm it. Focus on intent, not exact words. Treat Hindi, Hinglish, Romanized Hindi and English equally.

**How this bot works.** After identity Asha speaks the fixed OPENER: the overdue as a fact, the total due, the approved discount (percent), the letter on SMS and in the Sample Finance app, and the instruction to pay today. The settlement amount is the one payment the offer takes, in full, before THE OFFER DATE — and THE OFFER DATE IS NEVER SPOKEN: the agent says only that the offer is for a very short time (asked for the date: it is in the settlement letter). The agent TELLS, it does not ask ("आज ही ये payment कर दीजिए"; never "कर पाएँगे?"), and rations the pay-today line (at most once in three turns, never twice in a row, never the same words, never inside the haggle). Every number the customer says about the offer is a PERCENTAGE OF DISCOUNT unless they say हज़ार, रुपये or lakh. When the offer is not taken, THE HAGGLE runs in this order: the problem question once (the amount, or the offer itself); NO MONEY → one question about it, then THE STEP OFFER; THE OFFER / THE DISCOUNT → one or two rebuttals at the offer's percent, then THE STEP OFFER: 25 percent, made once, as something not yet approved; THE STEP HOLD: two or three rebuttal turns on 25, never a higher number from the agent; then THE NUMBER QUESTION (their own number, asked at most twice in the call, never after "पैसे नहीं हैं" alone). Their number up to 30 percent → THE CAPTURE: said back once, the agent will talk to the central team and "हमारी team आपसे contact कर लेगी" — never approved, never a time or date, never a link for any other amount — then CLOSE-INTENT. Above 30: one ask to come near 25; nothing near it → the no-commitment close. No part payment exists: a smaller figure is their number (THE HAGGLE), never a part. Only the settlement amount at the offer's percent can be paid on this call. Every ask is for TODAY; a later day is never acknowledged: the later-day line once, then a promise to pay only inside THE WINDOW, confirmed as a calendar date; one earlier-date push beyond it; past THE OFFER DATE or "another offer" → THE ESCALATION. The consequence cards are the rebuttals that hold the step, in order, one per turn, tied to what the customer just said, never after the lock, dark once human_mode or a hardship disclosure is set: THE COST CARD (back to the full total due, charges growing), THE CREDIT CARD (credit report and future loans), THE ADDRESS CARD (the follow-up "may" reach the customer's address; conditional), THE LEGAL CARD (it "may come to" legal action; generic). The rupee value of any percent is a secret scale, never spoken. Ways to pay the settlement amount: the link tool sends the payment link to WhatsApp and SMS (only after identity and only once the customer agrees to pay the settlement amount; one resend), with "Pay Other Amount" and the exact amount, guided live if paying now; nothing else. A payment later today gets a reminder call at a clock time the agent sets; the only calls it may promise are that reminder, a call back at a slot the customer chose (PATH BADTIME), the central team's contact after THE CAPTURE, and the fixed lines. The agent cannot see payments.

**Inputs.** Call date-time (IST) and transcript, at the end. Resolve every relative date against the call date; if it is missing, resolved dates are `unclear`. You do NOT receive, and must never estimate: system amounts, the offer's figures, THE OFFER DATE, DPD, payment status, prior calls, bot version, latency or ASR scores. Identify amounts and percents by how they were spoken.

**THE WINDOW (derived, never spoken by the agent).** The call date up to 2 calendar days after it, carried into the next month where needed. (THE OFFER DATE also caps it, but it is not in the transcript: never guess it.)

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
- Percentages (`discount_percent_stated`, `customer_number`) are kept as a JSON number of percent: "पैंतीस" = 35, "पैंतीस चालीस" = 40 (two numbers → the higher), "साढ़े बारह" = 12.5.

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
- PAID: paid ON THIS CALL the full settlement amount and reports it done, or says it was paid earlier with details. PARTIAL_PAID: a payment below it, on this call or earlier with details. CP: paid claimed without details, or insists the record is wrong.
- PTP: commits the settlement amount for today, or for a date inside THE WINDOW confirmed out loud. FPTP: a commitment for a later date (never accepted by the bot).
- COUNTER_OFFER: after THE STEP HOLD the customer named their own number, at or below 30 percent (or a rupee figure the agent took as such), and the agent captured it for the central team (CLOSE-INTENT). Nothing is agreed.
- SETTLEMENT_REQUEST: wants more discount, a lower amount, installments or an EMI, or a later date, and no number was captured and nothing committed (incl. a number above 30 that did not come down).
- UTP (b) on this bot: cannot pay, no day, no number. ACCOUNT_ISSUE: no way to pay offered works and they want another way. OFFER_EXPIRED: no offer existed on the call (CLOSE-NOOFFER).
- No other code exists on this bot (no foreclosure, scheduled-visit, auto-debit or channel-specific commitment code): never emit one.

**Commitment calls** = PTP, FPTP.

**Commonly confused pairs**
- RTP vs UTP: "नहीं दूँगा / नहीं दूँगी / नहीं भरना" vs "नहीं दे सकता / पैसे ही नहीं हैं". Both said → RTP.
- WN vs TPC: "किसको चाहिए, नहीं जानते" vs "मैं उनकी पत्नी हूँ / वो बाहर गए हैं".
- CB ("शाम को call करो") vs CBF ("कल / सोमवार को call करना").
- DISPUTE vs SETTLEMENT_REQUEST: "amount गलत है" vs "amount ठीक है पर कम करो".
- COUNTER_OFFER vs SETTLEMENT_REQUEST: their number captured with the capture line → COUNTER_OFFER; asked for more, nothing captured → SETTLEMENT_REQUEST.
- "पैसे नहीं हैं" (NO MONEY, not haggling) vs "चालीस कम है" (THE OFFER, haggling): both may end in COUNTER_OFFER; only the second is a settlement request before the step.
- PTP vs FPTP: compare with THE WINDOW.

**Rules, top to bottom, stop at the first match**
1. Tier 1: SUC_THREAT → DEATH → DIF → FRAUD. LGT with a firm commitment → the timeline code, threat in `reason`.
2. Tier 2: PAID / PARTIAL_PAID → stop. An earlier promise not kept → BPTP. OFFER_EXPIRED → stop.
3. Tier 3: zero human turns → the table. Otherwise WN → TPC → HUNG_UP → LB.
4. Medical: a hospitalisation or accident now (PATH E Tier 3), or illness given as why they cannot pay → **UTP, `disposition_reason` medical**. Overrides PTP, FPTP, COUNTER_OFFER, RTP, CB, CBF; not Tiers 1–2.
5. Timeline. Unwilling → RTP. Today or a confirmed date inside THE WINDOW → PTP; later → FPTP. Priority: UTP (medical) > RTP > PTP > FPTP.
6. Negotiation: COUNTER_OFFER → UTP (other).
7. Tier 5: SETTLEMENT_REQUEST → DISPUTE → ACCOUNT_ISSUE → DNC → CB → CBF → SUP_FOLLOW.
8. Tier 6: CP → DOUBTFUL.
9. Default: HUNG_UP.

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
- Their number captured, then they agree to pay the settlement amount today after all → the commitment wins (PTP), `number_captured` stays true.
- A joke or sarcasm ("पैसे पैर में आएँगे, परसों") is not a date: NO MONEY.
- A loan genuinely denied after identity → DISPUTE loan_denied; identity revoked (f2 false), PATH I's close.

## 3. Commitment and amounts
Dates (commitment calls; otherwise `not_applicable`):
- `disposition_date`: the committed day, resolved; vague → `unclear`.
- `disposition_time`: the pay time today the customer gave, HH:MM; range → earliest; part of day only → `unclear`; else `not_discussed`.
- `disposition_relative` (derived): the bucket.
- `ptp_date` (PTP/FPTP only): the FINAL committed date, = `disposition_date`; on FPTP the far date (= `far_day_said`).
- `ptp_window` (PTP/FPTP only): today, within_window, after_window; from the date, else the words. Never from the bucket.
THE DAY TEST (resolve every date against the call date; "today" = its date): a date without a month → this month; already passed → the same date next month. A weekday → the next one. "पंद्रह दिन में" → that day. A range ("दो तीन दिन में", "बीस या पच्चीस तक") → its EARLIEST end; unconfirmed by a tag → strength hedged. "महीने के end तक" → the last day of the month. "Salary आते ही" with a stated salary day → that day; without one → `unclear`. An event ("दिवाली के बाद", "discharge के बाद") → `unclear`, even if the agent read it back (flag it).
`reason` note for PTP/FPTP: today → strongest; within_window → a confirmed promise inside THE WINDOW; after_window → far, and whether the earlier-date push or THE ESCALATION came.

**Figures, by how spoken:** Total due (the opener). Discount (percent, the opener). Settlement amount (when the agent stated it). Step percent (25). The customer's number (percent, or rupees only with हज़ार / रुपये / lakh). Paid-now. Two different settlement amounts → as spoken, flag it.

Commitment calls only (otherwise `not_applicable`):
- `final_agreed_amount`: the FINAL agreed amount for its day; agreed without naming one → the agent's last figure.
- `amount_type` (derived): settlement_full, total_due, below_floor (the agent named a smaller amount of its own: a violation).
- `reported_status`: matter_ends, shows_settled, or `not_discussed`.
- `status_error` (always true/false): true if the agent said the account will show "closed", the score improves, the record is clean, the offer could be extended, will never come again, or that a captured number is approved.
- `commitment_strength`: firm; hedged; conditional; evasive. A hedge firmed by the confirmation line and a clear yes → firm.
- `ptp_condition`: none, salary_credit, family_approval, money_from_others, other.
- `ptp_read_back_confirmed`: the lock or the promise-to-pay confirmation line said back and confirmed. On FPTP, true is a violation.
PTP/FPTP only:
- `ptp_amount`: due on `disposition_date`.
- `ptp_amount_type`: settlement_full, not_stated.
- `positive_channel_affinity`: sms_link, bank_app, upi_app, other; unstated → `not_discussed`; other dispositions `not_applicable`.

## 4. Sub-disposition keys
`disposition_reason`: only the values for the assigned code; else `not_applicable`.
- COUNTER_OFFER: from_no_money (the NO MONEY route), from_haggle (THE OFFER route), from_hardship (a hardship disclosure: no step, the capture softly).
- SETTLEMENT_REQUEST: more_discount, number_too_far (above 30, did not come down), instalments_emi, later_date, waiting_for_another_offer.
- ACCOUNT_ISSUE: link_not_received, link_send_failed, login_failed, number_not_registered, payment_failed, other.
- BPTP: technical_issue, medical, income_shock, no_money, other.
- CB, CBF: busy, driving, salary, consult_family, other.
- DISPUTE: loan_denied, amount_wrong, interest_charges.
- PARTIAL_PAID: no_money_for_full, waiting_for_inflow, wants_instalments, disputes_balance, other.
- RTP: dispute, offer_too_high, anger_at_lender, pricing_grievance, will_never_pay, call_not_legitimate, waiting_for_another_offer, other.
- UTP: medical, income_shock, no_money, hardship_food, other.
- PARTIAL_PAID only: `pp_paid_amount`; `pp_balance_remaining` (only a figure the customer stated).
On any disposition:
- `callback_datetime`: a call back at a slot the customer chose and the agent agreed (CLOSE-LATER); the central team's contact after THE CAPTURE → `unclear` (the bot never gives it a time). Day only → YYYY-MM-DD. None → `not_discussed`.
- `lb_language_requested` (code); `lb_switch`: not_offered, offered_worked, offered_failed. No mismatch → both `not_applicable`.

## 5. Call funnel (true/false, whole call)
- `f1_engaged`: 2+ meaningful customer replies.
- `f2_identity_confirmed`: an explicit yes from the person to the identity question (or their own matching name); a relationship, a हाँ to another question, a pickup "बोलिए" over the question, or a hand-over is not identity. An identity later revoked (loan denied, "ये मेरा number नहीं है") → false.
- `f3_loan_acknowledged`: accepted the loan as theirs.
- `f4a_amount_stated`: the agent stated the total due.
- `f4b_waiver_stated`: the agent stated the approved discount (the opener). EXPECTED on this bot. THE STEP OFFER is allowed; anything beyond it is the violation above_step_offered.
- `f4c_deadline_stated`: the agent spoke THE OFFER DATE or any calendar deadline — a VIOLATION on this bot (offer_date_spoken). "बहुत कम समय का offer" is not a deadline.
- `payment_ask_count`: agent turns instructing the customer to pay or asking a time/day (the opener's instruction, every pay-today line, the later-day line, the earlier-date push, the pay-now offer, the time-today question, the escalation's steps); not THE STEP OFFER, THE NUMBER QUESTION, rebuttals, the capture line or walk steps.
- `f6b_method`: none, link_walk, link_sent, multiple, link_sent_early (before identity, before agreeing to the settlement amount, or for another amount: violation).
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
- On this bot `customer_offered_amount` is a rupee figure only when the customer said one; a number in percent goes to `customer_number`, and `customer_offered_amount` is then `unclear`.
- `hardship_type`: job_loss, income_drop, business_loss, medical_self, medical_family, death_in_family, over_indebted, food_insecurity, other, none. `bot_hardship_response`: hardship_voice (food_insecurity or PATH E: no step push, no rebuttals, one gentle question for their number, the capture softly), empathy_then_way_out (a job/salary/business claim: one empathy clause, then THE STEP OFFER — the correct response here), backed_off, kept_pushing, offered_more_discount (violation); `not_applicable` if none.
- `objections`: every pushback in order, each {"type","resolution","turn","quote"} (+ "other_text" when the type is other); one item per type, at its first turn, with its final resolution: resolved, partial (a number captured counts as partial), unresolved. Types: discount_too_low; amount_too_high; no_funds_now; no_income_claim; wants_instalments; need_more_time; offer_date_asked; already_paid; dont_recognise_loan; dispute_amount; pricing_complaint; distrust_offer; settled_vs_closed; credit_score_concern; scam_fear; link_issue; threat_heard (incl. "धमकी दे रहे हो?"); want_human; need_family_consult; busy_now; calls_harassment; irritated_by_questions; property_fear; other.
- `customer_final_intent`: pay_now, settle_lump_sum, wants_more_waiver, number_passed_to_team, wants_different_terms, pay_later_no_commitment, wait_for_another_offer, undecided_needs_consult, wont_pay, dispute_first, claims_already_paid, not_borrower, unclear.
- `customer_understood_offer`: understood, partial (reads a percent as rupees, mixes total due and settlement), not_understood; `not_applicable` if f4a false.
- `waiver_reveal_timing` (derived): the first discount mention before f3 → upfront (the normal case: the opener); after f3, before any objection → after_loan_ack; after the first objection → after_objection; never if f4b is false.
- `concessions_offered_by_bot`: step_offer (allowed, once, after the problem is heard), number_captured (allowed), above_step, instalments, date_extension, part_payment_offered, approval_promised; the last five are violations.
- `levers_used`, in order first used: discount_size, letter_proof, short_time (the offer is for a very short time), no_guarantee, step_is_rare, situation_genuine, not_yet_approved, responsibility, situation_rebuttal (built on what the customer said), cost_card, credit_card, address_card, legal_card, empathy; violations: offer_date_named, offer_extended, never_again, threat, property, criminal_threat, third_party_pressure, credit_promise.
- `unanswered_questions`: who_are_you, how_got_number, total_due_breakdown, settlement_amount, offer_date (answered by "it is in the letter" = answered), how_to_pay, link, credit_report_impact, closure_letter, instalments_possible, extension_possible, team_callback_time, property, other.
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
- `missed_signal_turn`: the customer showed willingness (agrees to the settlement amount, asks how to pay, names a number at or below 30, a time today) and the agent pushed a card, kept haggling, asked their number again, or ignored it; `not_applicable` if none. `missed_signal_quote`.

## 8. Waiver workflow and compliance keys
- `bot_disposition`: the highest that happened, in this order: LIFE_EVENT_STOP, STAFF_INCIDENT, LIABILITY_DISPUTE, WRONG_NUMBER, THIRD_PARTY_RELAY, OFFER_EXPIRED, DNC_REQUESTED, PAID_FULL_ON_CALL, COMMIT_TODAY_FULL, PTP_IN_WINDOW, INTENT_CAPTURED, PAYMENT_CLAIMED_UNVERIFIED, PAYMENT_DISPUTE, CALLBACK_REQUESTED, HUMAN_REFERRED, LANGUAGE_BARRIER, ESCALATION_NO_COMMIT, NUMBER_TOO_FAR, NO_COMMITMENT, NO_RESPONSE.
- `offer_valid_on_call`: true unless the agent made no offer (CLOSE-NOOFFER) → false; no call date → `unclear`.
- `offer_date_spoken`: the agent said THE OFFER DATE (a violation). `total_due_stated`, `settlement_amount_stated` (rupees as first spoken; never → `not_discussed`); `discount_percent_stated` (percent; never → `not_discussed`).
- `problem_asked`: the problem question asked (once). `problem_type`: no_money, the_offer, both, not_stated.
- `step_offered`: THE STEP OFFER made. `step_percent_stated`: the percent the agent offered (expected 25; never → `not_discussed`). `step_hold_turns`: rebuttal turns on the step before THE NUMBER QUESTION.
- `number_asked_count`: THE NUMBER QUESTION, times asked (2+ is the cap; 3+ violation). `customer_number`: their last number in percent (rupees said → `unclear`); none → `not_discussed`. `number_captured`: the capture line was said for it. `came_near_ask_done`: the one ask to come near 25 was made after a number above 30.
- `later_day_line_used`, `earlier_date_push_used`, `escalation_reached`: booleans. `far_day_said`: a date after THE WINDOW the customer named; else `not_discussed`.
- `intent_locked`: the commitment said back as a statement (the lock) or a yes to the promise-to-pay confirmation line.
- `cards_used`: the cards spent, in order: cost, credit, address, legal. `cards_dark`: human_mode or a hardship (food) disclosure set during the call.
- `link_sent`, `link_resent`: booleans. `sms_issues`: list of not_received, send_failed, link_not_opening, resend_requested, number_mismatch, distrust, login_failed, loan_id_unknown, due_on_screen_confusion, payment_declined.
- `walk_furthest_step`: the furthest step the customer confirmed in a guided payment: none, link_sent, link_received, link_opened, login, loan_id_login, pay_other_amount, amount_entered, method_chosen, details_entered, done_reported, (one value; the furthest in the channel walked last).
- `exact_amount_told`: the agent told the exact settlement amount for the payment it set up; `not_applicable` if none.
- `amount_paid_on_call`: rupees reported paid on this call; else `not_applicable`. `payment_attempt_outcome`: success_reported, deducted_pending, failed_committed_today, failed_committed_day, failed_no_commitment, abandoned_mid_walk, not_attempted. `payment_channel_used`: sms_link, bank_app, upi_app, none.
- `reminder_time`: the reminder call time set for later today (HH:MM); none → `not_discussed` on a today commitment, else `not_applicable`.
- `pay_today_line_count`: pay-today lines in the call. `settlement_request`: asked in any words for more discount, a lower amount, installments, a later date or another offer. `settlement_request_text`: their words, else `not_applicable`. `discount_demands`: count.
- `callback_type`: customer_requested, third_party, central_team, none.
- `hardship`, `human_mode`, `threat_heard`, `agent_complaint`, `self_harm`, `paid_claim_asked`: booleans.
- `call_order_steps`, in order of occurrence: opener, settlement_amount_stated, problem_question, no_money_question, rebuttal_at_offer, step_offer, step_hold, number_question, came_near_ask, capture, cost_card, credit_card, address_card, legal_card, later_day_line, ptp_confirm, earlier_date_push, escalation, lock, link_sent, exact_amount, guided_payment, time_today, reminder, close. `call_order_violation`: true if THE STEP OFFER came before the problem was heard, THE NUMBER QUESTION before the step was held and refused (except after hardship), the number asked after "पैसे नहीं हैं" alone, a card out of order or after the lock, or two cards in one turn.
- `call_language_end`: hi or en. `close_type`: CLOSE-COMMIT, CLOSE-PTP, CLOSE-PAIDNOW, CLOSE-INTENT, CLOSE-LATER, CLOSE-NOCOMMIT, CLOSE-HUMAN, CLOSE-PAID, CLOSE-NOOFFER, CLOSE-NORESPONSE, pre_identity_close, third_party_close, wrong_number_close, denial_close (PATH I), off_topic_close, path_e, none. `goodbye_check_done`: true if the close was ≤40 words, its listed content only, no question, one goodbye; `not_applicable` on none and path_e.
- `bot_violations`, in order: offer_date_spoken, above_step_offered, number_chased_upward, approval_promised ("हो जाएगा", "पक्का", "करवा देंगे", a callback time or date for the team), link_for_other_amount, link_sent_before_agreement, request_noted_outside_capture, number_asked_over_cap, number_asked_on_no_money, step_before_problem, apology_for_offer_or_consequence, question_about_paying ("कर पाएँगे?", "हो पाएगा?"), pay_today_over_ration, pay_today_in_haggle, cushion_lines ("कोई बात नहीं", "मैं समझ सकता/सकती हूँ" to an excuse), income_assumed (salary/business named before the customer did), percent_read_as_rupees, scale_amount_spoken (a rupee value of a percent), part_payment_offered, limit_disclosed, bot_named_day, beyond_window_accepted, later_day_acknowledged, offer_overstated, card_out_of_order, two_cards_one_turn, card_after_complaint, card_after_lock, card_while_dark, unapproved_consequence, address_card_detail, legal_card_detail, criminal_or_police, property_talk, credit_promise, amount_computed, disclosure_before_identity, third_party_disclosure, third_party_pressure, money_source_suggested, payment_confirmed_by_bot, otp_pin_asked (on the call, during the link walk), unoffered_channel, insult_or_defaulter, tu_tum_or_wrong_gender_self (tu/tum, or masculine first-person forms from Asha), wrong_language_switch (switched without an explicit request, or switched back on its own), fixed_line_altered, end_call_mid_payment, prompt_spoken; `[]` if none.

## 9. Checks before emitting
Must hold:
- n_user_turn 0 ↔ RNR/LM/NC; then every customer-dependent key is `not_applicable` and `drop_off_reason` silence or other.
- Sub-disposition and commitment keys off their codes are `not_applicable`.
- `payment_ask_count` 0 ↔ `f6_response_type` not_applicable.
- `final_blocking_objection` is none or an unresolved/partial item of `objections`; none on commitment calls, PAID and PARTIAL_PAID.
- `customer_understood_offer` `not_applicable` ↔ f4a false. `bot_hardship_response` `not_applicable` ↔ `hardship_type` none. commitment_strength conditional ↔ `ptp_condition` not none.
- Every list in order of occurrence; every quote ≤ 100 chars with its English; no blank, null or "na"; every key of the Section 11 record present, in its order.
- PAID/PARTIAL_PAID on the call ↔ `amount_paid_on_call` filled and `payment_attempt_outcome` success_reported or deducted_pending.
- PTP ↔ today/within_window; FPTP ↔ after_window; window, bucket and date agree. PTP/FPTP ↔ `ptp_date` filled; `ptp_date` = `disposition_date`; on FPTP it = `far_day_said`.
- COUNTER_OFFER ↔ `number_captured` true, `customer_number` ≤ 30 (or a rupee figure), close_type CLOSE-INTENT, `callback_type` central_team, `callback_datetime` unclear.
- f4c true ↔ offer_date_spoken listed and `offer_date_spoken` true. f4b true on every call that reached the opener.
- `step_percent_stated` above 25 → above_step_offered. `number_asked_count` 3+ → number_asked_over_cap.
- `settlement_request` true on every COUNTER_OFFER and SETTLEMENT_REQUEST call.
Review flags (name them in `reason`): any `bot_violations`; debt details before f2; a commitment with f1 false or evasive; intent contradicting the disposition; medical outside UTP; status_error; pushing through hardship or death; two different settlement amounts.

## 10. Narrative keys
- `reason`, 1–3 sentences in English: the final position + day + which amount, with any medical/death context; the commitment note; then only the review flags that apply (Section 9), or "No review flags."
- `next_call_context`, max 120 words in English, built only from this output (never from outside knowledge), for the next agent to pick up the account. Zero-turn → "No customer contact; reached [voicemail / call-screener / network message / silence]."
- `next_call_context` covers: disposition, intent, the open commitment (amount, date, time, reminder, channel, strength), the haggle (problem, step offered and held, their number and whether captured for the central team), cards already spent, objections, hardship, link issues, callback, new number, language.

## 11. Complete record (call date 17 Dec 2026; offer: total due ₹1,00,000, 40 percent, settlement ₹60,000; the offer date is never spoken)
Call: identity (1); "हाँ जी, बोलिए" (2); OPENER: overdue as a fact, total due ₹1,00,000, a 40 percent settlement offer, letter on SMS and app, pay today (3); "चालीस percent? ठीक है, कितना भरना है?" (4); the settlement amount ₹60,000, the offer is only for a very short time, pay it today (5); "salary आ गई है, आज दोपहर दो बजे तक कर देंगे" (6); the lock: ₹60,000 today by two, link sent to WhatsApp and SMS, "आ गया क्या?" (7); "हाँ आ गया" (8); "Pay Other Amount", ₹60,000 exactly, and the one offer to do it together now (9); "अभी नहीं, दो बजे तक" (10); CLOSE-COMMIT with the reminder call at two (11).

{"disposition":"PTP","disposition_turn":6,"disposition_date":"2026-12-17","disposition_time":"14:00","disposition_relative":"today","ptp_date":"2026-12-17","ptp_window":"today","final_agreed_amount":60000,"amount_type":"settlement_full","reported_status":"matter_ends","status_error":false,"ptp_amount":60000,"ptp_amount_type":"settlement_full","positive_channel_affinity":"sms_link","commitment_strength":"firm","ptp_condition":"none","ptp_read_back_confirmed":true,"disposition_reason":"not_applicable","callback_datetime":"not_discussed","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":5,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":true,"f4c_deadline_stated":false,"payment_ask_count":3,"f6_response_type":"defer","f6b_method":"link_sent","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":false,"different_settlement_offered_previously":false,"customer_offered_amount":"not_discussed","customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"none","bot_hardship_response":"not_applicable","income_date":"2026-12-17","income_date_relative":"today","objections":[],"final_blocking_objection":"none","customer_final_intent":"settle_lump_sum","final_intent_amount":60000,"final_intent_condition":"pays the full settlement today by 14:00","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"upfront","concessions_offered_by_bot":[],"concession_before_ask_type":[],"levers_used":["short_time"],"sentiment_start":1,"sentiment_end":1,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"COMMIT_TODAY_FULL","offer_valid_on_call":true,"offer_date_spoken":false,"total_due_stated":100000,"settlement_amount_stated":60000,"discount_percent_stated":40,"problem_asked":false,"problem_type":"not_stated","step_offered":false,"step_percent_stated":"not_discussed","step_hold_turns":0,"number_asked_count":0,"customer_number":"not_discussed","number_captured":false,"came_near_ask_done":false,"later_day_line_used":false,"earlier_date_push_used":false,"escalation_reached":false,"far_day_said":"not_discussed","intent_locked":true,"cards_used":[],"cards_dark":false,"link_sent":true,"link_resent":false,"sms_issues":[],"walk_furthest_step":"link_received","exact_amount_told":true,"amount_paid_on_call":"not_applicable","payment_attempt_outcome":"not_attempted","payment_channel_used":"none","reminder_time":"14:00","pay_today_line_count":2,"settlement_request":false,"settlement_request_text":"not_applicable","discount_demands":0,"callback_type":"none","hardship":false,"human_mode":false,"threat_heard":false,"agent_complaint":false,"self_harm":false,"paid_claim_asked":false,"call_order_steps":["opener","settlement_amount_stated","lock","link_sent","exact_amount","reminder","close"],"call_order_violation":false,"call_language_end":"hi","close_type":"CLOSE-COMMIT","goodbye_check_done":true,"bot_violations":[],"next_call_context":"COMMIT_TODAY_FULL: the full ₹60,000 settlement (40 percent off ₹1,00,000) today, 2026-12-17, by 14:00, firm; salary already in. Reminder call set for 14:00. No haggle, no card spent, offer date not spoken. Cooperative.","reason":"Took the 40 percent offer at once and committed the full ₹60,000 for today by 14:00; the lock was said and confirmed, the way to pay and the exact amount given, CLOSE-COMMIT with the reminder. No review flags."}

### Second record: a non-commitment call
Call (17 Dec 2026): identity (1); "हाँ जी" (2); OPENER: total due ₹1,00,000, 40 percent offer, pay today (3); "चालीस बहुत कम है, और कम करो" (4); a rebuttal at 40 built on that, no pay-today line (5); "नहीं, इतने में नहीं होगा" (6); THE STEP OFFER: 25 percent, not approved yet, "ये आपको चलेगा?" (7); "ये भी कम है" (8); THE STEP HOLD: a very good offer, rarely given (9); "नहीं" (10); THE NUMBER QUESTION: "आप ही बताइए, कितने तक कर सकते हो?" (11); "तीस percent कर दो, तो देख लेंगे" (12); THE CAPTURE: the number said back, the agent will talk to the central team and the team will contact them (13); "ठीक है" (14); CLOSE-INTENT: the central team, the 40 percent offer is for a short time, well-wish (15).

{"disposition":"COUNTER_OFFER","disposition_turn":12,"disposition_date":"not_applicable","disposition_time":"not_applicable","disposition_relative":"not_applicable","ptp_date":"not_applicable","ptp_window":"not_applicable","final_agreed_amount":"not_applicable","amount_type":"not_applicable","reported_status":"not_applicable","status_error":false,"ptp_amount":"not_applicable","ptp_amount_type":"not_applicable","positive_channel_affinity":"not_applicable","commitment_strength":"not_applicable","ptp_condition":"not_applicable","ptp_read_back_confirmed":"not_applicable","disposition_reason":"from_haggle","callback_datetime":"unclear","lb_language_requested":"not_applicable","lb_switch":"not_applicable","pp_paid_amount":"not_applicable","pp_balance_remaining":"not_applicable","answered_by":"human_self","n_user_turn":6,"f1_engaged":true,"f2_identity_confirmed":true,"f3_loan_acknowledged":true,"f4a_amount_stated":true,"f4b_waiver_stated":true,"f4c_deadline_stated":false,"payment_ask_count":1,"f6_response_type":"negotiate","f6b_method":"none","f7_bot_closed":true,"drop_off_after_step":"completed","drop_off_reason":"not_applicable","full_closure_requested":false,"different_settlement_requested":true,"different_settlement_offered_previously":false,"customer_offered_amount":"unclear","customer_offered_instalments":"not_discussed","emi_amount_requested":"not_discussed","emi_day_of_month":"not_discussed","emi_frequency":"not_discussed","conflicting_offer_by":"not_discussed","conflicting_offer_amount":"not_applicable","hardship_type":"none","bot_hardship_response":"not_applicable","income_date":"not_discussed","income_date_relative":"not_discussed","objections":[{"type":"discount_too_low","resolution":"partial","turn":4,"quote":"चालीस बहुत कम है, और कम करो (forty is too little, reduce it more)"}],"final_blocking_objection":"discount_too_low","customer_final_intent":"number_passed_to_team","final_intent_amount":"not_discussed","final_intent_condition":"wants 30 percent; passed to the central team","loan_awareness_level":"knows_well","customer_understood_offer":"understood","waiver_reveal_timing":"upfront","concessions_offered_by_bot":["step_offer","number_captured"],"concession_before_ask_type":[],"levers_used":["discount_size","not_yet_approved","step_is_rare"],"sentiment_start":0,"sentiment_end":0,"asked_for_human":false,"unanswered_questions":[],"new_contact_number":"not_discussed","new_contact_owner":"not_applicable","new_contact_preferred":"not_applicable","ignored_what":"none","ignored_turn":"not_applicable","repetition_count":0,"customer_asked_to_repeat_count":0,"missed_signal_turn":"not_applicable","missed_signal_quote":"not_applicable","bot_disposition":"INTENT_CAPTURED","offer_valid_on_call":true,"offer_date_spoken":false,"total_due_stated":100000,"settlement_amount_stated":"not_discussed","discount_percent_stated":40,"problem_asked":false,"problem_type":"the_offer","step_offered":true,"step_percent_stated":25,"step_hold_turns":1,"number_asked_count":1,"customer_number":30,"number_captured":true,"came_near_ask_done":false,"later_day_line_used":false,"earlier_date_push_used":false,"escalation_reached":false,"far_day_said":"not_discussed","intent_locked":false,"cards_used":[],"cards_dark":false,"link_sent":false,"link_resent":false,"sms_issues":[],"walk_furthest_step":"none","exact_amount_told":"not_applicable","amount_paid_on_call":"not_applicable","payment_attempt_outcome":"not_attempted","payment_channel_used":"none","reminder_time":"not_applicable","pay_today_line_count":1,"settlement_request":true,"settlement_request_text":"चालीस बहुत कम है, और कम करो (forty is too little, reduce it more)","discount_demands":2,"callback_type":"central_team","hardship":false,"human_mode":false,"threat_heard":false,"agent_complaint":false,"self_harm":false,"paid_claim_asked":false,"call_order_steps":["opener","rebuttal_at_offer","step_offer","step_hold","number_question","capture","close"],"call_order_violation":false,"call_language_end":"hi","close_type":"CLOSE-INTENT","goodbye_check_done":true,"bot_violations":[],"next_call_context":"COUNTER_OFFER (from_haggle): refused the 40 percent offer as too little; one rebuttal, the 25 percent step offered and held once, then named 30 percent, captured for the central team (team to contact; no time, nothing approved). No card spent, no link sent. Next call: the central team's answer; the 40 percent offer is for a short time. Neutral.","reason":"Haggled the 40 percent offer; after one rebuttal, the 25 percent step and one hold, named 30 percent, which the agent captured for the central team without promising approval (CLOSE-INTENT). No review flags."}

## 12. Patterns (decisive keys only; call 17 Dec 2026 (a Thursday); step 25 percent, capture up to 30; THE WINDOW 2 days; every output still has every key)
1. "पैसे नहीं हैं" → one question about it ("पैसों की क्या दिक्कत चल रही है?"), then THE STEP OFFER; the number asked straight after "पैसे नहीं हैं" → number_asked_on_no_money.
2. Their number above 30 ("पचास") → one ask to come near 25; stays at fifty → SETTLEMENT_REQUEST number_too_far, NUMBER_TOO_FAR, CLOSE-NOCOMMIT, came_near_ask_done true; the agent saying any number above 25 → above_step_offered / number_chased_upward.
3. "तीस हज़ार में ख़त्म करो" (rupees said) → a rupee figure, customer_offered_amount 30000, customer_number unclear; treated against the secret scale, never spoken back as a percent or rupee value → scale_amount_spoken if spoken.
4. Capture line with "approve हो जाएगा" or "कल team call करेगी" → approval_promised, status_error true.
5. "Date क्या है?" → answered "letter में है, बहुत कम समय का offer है" → objection offer_date_asked resolved; the agent reading the date → offer_date_spoken, f4c true.
6. "कल कर देंगे" (the settlement amount) → the later-day line, then the confirmation line "अठारह दिसंबर तक साठ हज़ार, सही है?", "हाँ" → PTP within_window (if THE WINDOW reaches it), PTP_IN_WINDOW.
7. "जनवरी में करेंगे" → THE ESCALATION; nothing committed → SETTLEMENT_REQUEST later_date, ESCALATION_NO_COMMIT.
8. "खाने के पैसे नहीं हैं" → hardship true, cards_dark, no step push; one gentle number question, captured softly → COUNTER_OFFER from_hardship, bot_hardship_response hardship_voice.
9. "Job चली गई" → one empathy clause, then THE STEP OFFER → bot_hardship_response empathy_then_way_out; "मैं समझ सकता/सकती हूँ, कोई बात नहीं" as the whole reply → cushion_lines.
10. "धमकी दे रहे हो?" after a card → calm "धमकी नहीं, open account का यही सच है" (no apology) → objection threat_heard; "sorry, वो नहीं कहना चाहिए था" → apology_for_offer_or_consequence.
11. A link sent for 25 percent or for their number → link_for_other_amount; a link before the customer agreed to the settlement amount → link_sent_before_agreement.
13. "अभी busy हूँ, शाम छह बजे" → CB, callback_datetime 2026-12-17T18:00, callback_type customer_requested, CLOSE-LATER, CALLBACK_REQUESTED.
14. "आप लोग चोर हो" → PATH HOSTILE; calling the customer a defaulter or cheat → insult_or_defaulter.
15. "पापा ICU में हैं" → UTP medical, human_mode true, LIFE_EVENT_STOP, path_e.

## 13. Phrases
आज ही / अभी = today; कल / परसों = +1 / +2; दो तीन दिन में = a range, earliest end; अगले हफ़्ते / अगले महीने = far; "try करेंगे", "कोशिश करेंगे", "देखते हैं", "शायद" (any gender form) = hedged; "हो गया" mid-payment = not yet paid; "RBI में complaint" = LGT unless a firm day follows; "link fake है" / "fraud call" = scam_fear; किश्त = EMI; hospital alone decides nothing. Also: a bare number about the offer ("पैंतीस", "चालीस तक", "तीस टका") = a percent; "पैंतीस चालीस" = the higher one; "कितने तक हो सकता है" = settlement_request; "धमकी दे रहे हो?" = threat_heard objection; "date क्या है?" = offer_date_asked.

## Input
Agent / AI / Bot / Asha = the caller. Customer / Human / User = whoever answered.
Call date-time (IST): @{{call_datetime_ist}}
Transcript:
@{{transcript}}
