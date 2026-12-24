#!/usr/bin/env python3
"""Eighth round, NPA bots only (group 2 of the full test of 2026-12-24).
Runs after regress_fixes7.py. Every replacement is count-checked. The default Recover overdue EMIs text is not touched:
its two fixes sit behind non-default settings (last payment day 2 or 3 days early; settlement = offer)."""
import json, os, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'npa.js')
s = open(P, encoding='utf-8').read()
esc = lambda t: json.dumps(t, ensure_ascii=False)[1:-1]
BAD = []
def rep(a, b, n, raw=False):
    global s
    if not raw: a, b = esc(a), esc(b)
    c = s.count(a)
    if c != n: BAD.append(f'{c}x, expected {n}: {a[:150]}')
    s = s.replace(a, b)
g = lambda f, m: f'[[IF agent_gender__female]]{f}[[ELSE agent_gender__female]]{m}[[ENDIF agent_gender__female]]'
iff = lambda k, a, b='': f'[[IF {k}]]{a}' + (f'[[ELSE {k}]]{b}' if b else '') + f'[[ENDIF {k}]]'

# ---- two derived flags: which number the Bill Payments app asks for, and branch as the only way to pay
rep('      d.cw_next_hi = hi; d.cw_next_en = ne;', '''      d.cw_next_hi = hi; d.cw_next_en = ne;
      var nl = String(d.bbps_number_label || "").toLowerCase(), loanWord = /loan|लोन|ऋण|(^|[^a-z])lan([^a-z]|$)/.test(nl), mobWord = /mobile|phone|मोबाइल|फ़ोन|फोन/.test(nl);
      var other = /customer|client|(^|[^a-z])(cust|crn|cif|pan|card)([^a-z]|$)|ग्राहक|कस्टमर|application|reference|aadha|आधार|bank|saving/.test(nl);
      var sameId = (arch.id === "settlement" || arch.id === "waiver") && nl.trim() !== "" && nl.trim() === String(d.loan_id_label || "").trim().toLowerCase();
      d.bbps_dig_mob = mobWord && (arch.id === "settlement" || arch.id === "waiver");
      d.bbps_dig_loan = !mobWord && (sameId || (!other && (loanWord || /account|अकाउंट|खाता/.test(nl))));''', 1, raw=True)
rep('''      d.one_visit = on(d.pay_cash_partner)''', '''      d.only_branch = on(d.pay_branch) && !(on(d.pay_link) || on(d.pay_cash_partner) || on(d.pay_bbps) || on(d.pay_app));
      d.one_visit = on(d.pay_cash_partner)''', 1, raw=True)

# ---- 94: the digits read out belong to the number the app asks for
DIG = '[[IF loan_digits_source__variable]]@{{loan_last4}}[[ELSE loan_digits_source__variable]]@((get_loan_4_digits))[[ENDIF loan_digits_source__variable]]'
a = f'you only ever speak its last four digits, {DIG}, one digit at a time, and never read, guess or confirm any other digit.'
rep(a, iff('bbps_dig_loan', a, iff('bbps_dig_mob', 'you only ever speak its last four digits, @{{mobile_last4}}, one digit at a time, and never read, guess or confirm any other digit.',
    'you do not have it: never read, guess or confirm any digit of it, and never give the loan\'s digits in its place.')), 4)
a = f' उसके last four digits हैं {DIG}।" - the digits one at a time.[[IF loan_digits_source__function]] If the digits arrive empty, say only the first sentence.[[ENDIF loan_digits_source__function]] [Wait] → they don\'t have it → "वो आपके loan documents में लिखा होगा।"'
rep(a, iff('bbps_dig_loan', a, iff('bbps_dig_mob', ' उसके last four digits हैं @{{mobile_last4}}।" - the digits one at a time. If the digits arrive empty, say only the first sentence. [Wait] → not sure which one → "जो number आपके loan के साथ registered है, वही डालिए।"',
    '" [Wait] → they don\'t have it → "वो आपके loan documents में लिखा होगा।"')), 4)
a = '(the agent speaks only its last four digits)'
NO = '(the agent does not have it and reads out no digit of it)'
rep(a, iff('bbps_dig_loan', a, iff('bbps_dig_mob', a, NO)), 3)
a = 'full_number_spoken (more than the last four digits of the {{bbps_number_label}})'
rep(a, iff('bbps_dig_loan', a, iff('bbps_dig_mob', a, 'full_number_spoken (any digit of the {{bbps_number_label}}, or the loan\'s digits given as it)')), 3)
BM = iff('pay_bbps', iff('bbps_dig_mob', ', or in the Bill Payments step'))
rep('only in Link Step 1b or when they ask which number.[[ELSE pay_link]]', 'only in Link Step 1b or when they ask which number' + BM + '.[[ELSE pay_link]]', 3)
rep('only when they ask which number is registered.[[ENDIF pay_link]]', 'only when they ask which number is registered' + BM + '.[[ENDIF pay_link]]', 3)
rep('only in Link Step 1b or when they ask which number |', 'only in Link Step 1b or when they ask which number' + BM + ' |', 2)
rep('The bot names it and reads out only its last four digits.', 'The bot names it. It reads out the last four digits only if this is the loan number or, in the settlement bots, the registered mobile number.', 1)

# ---- 95: no login page when the link is off
ST = ('[[IF link_journey__standard]][[IF pay_cash_partner]]The page logs them in with their registered mobile number, or with their complete {{loan_id_label}} - four digits do neither, and the {{cash_partner}} needs the complete number too.'
      '[[ELSE pay_cash_partner]]The page logs them in with their registered mobile number, or with their complete {{loan_id_label}} - four digits do neither.[[ENDIF pay_cash_partner]] When they are stuck, reading four digits is not help - it is a wrong answer that sends them back to a screen that still rejects them.'
      '[[ELSE link_journey__standard]][[IF pay_cash_partner]]Four digits are not their complete {{loan_id_label}}, and the {{cash_partner}} needs the complete number too.[[ELSE pay_cash_partner]]Four digits are not their complete {{loan_id_label}}.[[ENDIF pay_cash_partner]] When they are stuck, reading four digits is not help - it is a wrong answer that sends them back to a screen that still rejects them.[[ENDIF link_journey__standard]]')
a = 'THE TRAP: THE LAST FOUR DIGITS LOG THEM IN NOWHERE. ' + ST
rep(a, iff('pay_link', a, 'THE TRAP: THE LAST FOUR DIGITS ARE NOT THE FULL NUMBER. Four digits are not their complete {{loan_id_label}}' + iff('pay_cash_partner', ', and the {{cash_partner}} needs the complete number') + '. When they are stuck, reading four digits is not help - it is a wrong answer that leaves them where they were.'), 2)
OFF = 'it is rejected wherever they give it'
rep('and the page[[IF pay_cash_partner]] or the store[[ENDIF pay_cash_partner]] rejects them again.', 'and ' + iff('pay_link', 'the page[[IF pay_cash_partner]] or the store[[ENDIF pay_cash_partner]] rejects them again', OFF) + '.', 1)
rep('and the page or the store rejects them again.', 'and ' + iff('pay_link', 'the page[[IF pay_cash_partner]] or the store[[ENDIF pay_cash_partner]] rejects them again', OFF) + '.', 1)
rep('their being mid-payment with the page open;', 'their being mid-payment' + iff('pay_link', ' with the page open') + ';', 2)

# ---- 97: branch is the only way and they cannot go
H = '[[IF operating_model__branchless]]HOW OR WHERE TO PAY - bank दूर है, बाहर हूँ:[[ELSE operating_model__branchless]]HOW OR WHERE TO PAY - bank दूर है, बाहर हूँ, branch नहीं जा सकता:[[ENDIF operating_model__branchless]]'
rep('[[ELSE pay_link]]' + H, '[[ELSE pay_link]]' + iff('only_branch', 'HOW OR WHERE TO PAY - कैसे करूँ, कहाँ जमा करूँ:', H), 2)
HEAR = '\n\nTHEY CANNOT GO TO THE BRANCH - bank दूर है, बाहर हूँ, branch नहीं जा सकता: '
TOLL = 'सबसे पास की branch toll-free number {{toll_free_spoken_digits_hi}} पर पता चल जाएगी'
CANT = iff('only_branch', HEAR + 'IF THEY GAVE THE REASON (far away, out of town), do not ask for it again: "जी, ' + g('समझ रही हूँ', 'समझ रहा हूँ') + '। ये payment अभी branch पर ही जमा हो सकता है, और जहाँ आप अभी हैं, वहाँ ' + TOLL + '। '
    + iff('archetype__waiver', 'आज वहीं जाकर payment कर दीजिए।"', 'तो आज वहाँ हो पाएगा?"') + ' (The toll-free number is allowed here.) ONLY IF THEY GAVE NO REASON - a bare "branch नहीं जा सकता": "जी, ये payment अभी branch पर ही जमा हो सकता है। वहाँ पहुँचने में दिक्कत क्या है?" Each of these once. A no takes the next row of the ladder (File 4, 4.3); a day they name themselves is 4.4, and you never suggest one. Never name another way to pay: there is none.')
a = 'exact amount मैं अभी ' + g('बता देती हूँ', 'बता देता हूँ') + '। आज कितने बजे तक हो जाएगा?"[[ENDIF pay_link]]'
rep(' जमा हो सकता है, ' + a, ' जमा हो सकता है, ' + a + CANT, 1)
a = ' जमा हो सकता है - आप हाँ कहिए, exact amount मैं अभी ' + g('बता देती हूँ', 'बता देता हूँ') + '।"[[ENDIF pay_link]]'
rep(a, a + CANT, 1)

# ---- 113: legal, the link is not promised before STEP 4D sends it
rep('"[[IF pay_link]]मैं payment link ' + g('भेज देती हूँ', 'भेज देता हूँ') + ', [[IF operating_model__branchless]]उससे', '"[[IF pay_link]]तारीख और amount तय होते ही payment link आपके number पर भेजा जाएगा, [[IF operating_model__branchless]]उससे', 1)
rep('No account number, no UPI ID; the link only as STEP 4D says.', 'No account number, no UPI ID; the link only as STEP 4D says: if it is already with them, begin "payment link आपके पास है, "; if it failed, leave the link out.', 1)
rep('[[IF archetype__legal]] मैं आपके registered number पर payment link ' + g('भेज देती हूँ', 'भेज देता हूँ') + ', आज ही कर दीजिए।"', '[[IF archetype__legal]] आज ही payment कर दीजिए।"', 1)

# ---- 114: legal, "say there is no settlement" says so
NOSET = 'जी, इसमें settlement, छूट या EMI बदलने का कोई option नहीं है, pending amount पूरा ही देना होगा।'
OLD = '"वो team से बात होगी, लेकिन उससे pending amount रुकता नहीं है।" No figure, no promise, no "हो जाएगा".'
rep('Interest waiver or EMI restructure: ' + OLD, 'Interest waiver or EMI restructure: "जी, interest की छूट या EMI बदलने का कोई option नहीं है।" No figure, no promise, never that the team will look at it.', 1)
rep('interest waiver or EMI restructure: ' + OLD, 'interest waiver or EMI restructure: "' + NOSET + '" No figure, no promise, never that the team will look at it.', 1)
rep('the restructure line in the FAQs, then "उससे पहले आज ', 'the restructure line in the FAQs, then "आज ', 1)
rep('the settlement line in the FAQs, then "उससे पहले आज ', 'the settlement line in the FAQs, then "[[IF settlement_request_reply__team_callback]]उससे पहले [[ENDIF settlement_request_reply__team_callback]]आज ', 1)
rep('and a settlement question gets the restructure line in the FAQs.', 'and a settlement question is answered: "' + NOSET + '"', 1)
rep('"वो team से बात होगी" is not one', 'the fixed line that there is no option is not one', 1)
rep('"वो team से बात होगी, लेकिन उससे pending amount रुकता नहीं है", then the pending ask', '"' + NOSET[:-1] + '", then the pending ask', 1)

# ---- 117: the closes carry the branch when that is their way
B = iff('pay_branch', 'IF THEIR WAY IS THE BRANCH, the first item is instead that they pay at the nearest {{bank_name}} branch, the exact amount said in full; the rest as below. ')
for c in ('CLOSE-COMMIT. ', 'CLOSE-PTP. '): rep(c + '[[IF pay_link]]', c + '[[IF pay_link]]' + B, 3)

NB = iff('only_branch', ' (not when the branch had closed for the day and the agent named its next open day)')
# ---- 118: branch hours win for a branch payer; the branch-closed exception is stated where the rule is
a = 'ANY hour is fine for a payment, even at night: never refuse or move it; the TIME CHECK is only for YOUR call.'
rep(a, a + iff('pay_branch', ' BUT IF THEIR WAY IS THE BRANCH, the time must be inside branch hours; once it has closed, today is only for another way to pay, and the branch for its next open day if they name a day themselves (4.4).'), 30)
rep('never mention that a later day is possible before they name one.', 'never mention that a later day is possible before they name one.' + iff('only_branch', ' (One exception: the branch has closed for today - STEP 2, AFTER BRANCH HOURS.)'), 2)
rep('outside the window; suggest a day yourself;', 'outside the window; suggest a day yourself' + iff('only_branch', ' (except after branch hours, STEP 2)') + ';', 2)
rep('You never suggest a later day yourself, and', 'You never suggest a later day yourself' + iff('only_branch', ' (one exception: AFTER BRANCH HOURS)') + ', and', 2)
rep('[[ELSE pay_link]]WHERE THEY PAY IS NOT MENTIONED UNTIL THEY AGREE to pay', '[[ELSE pay_link]]WHERE THEY PAY IS NOT MENTIONED UNTIL THEY AGREE' + iff('only_branch', ' (one exception: the branch has closed for today, above)') + ' to pay', 1)

rep('limit_disclosed (THE WINDOW, a maximum, a day count), bot_named_day,', 'limit_disclosed (THE WINDOW, a maximum, a day count), bot_named_day' + NB + ',', 1)
rep('limit_disclosed, bot_named_day,', 'limit_disclosed, bot_named_day' + NB + ',', 1)

# ---- 119: the amount-box page has no "Pay Other Amount"
rep('''which shows their account's due - they pay through "Pay Other Amount" and gets their receipt.''', '[[IF payment_page__amount_box]]where they enter the exact amount, pay and get their receipt.[[ELSE payment_page__amount_box]]which shows their account\'s due - they pay through "Pay Other Amount" and get their receipt.[[ENDIF payment_page__amount_box]]', 2)

# ---- 120: "the link is with you" only once it is sent
L = '"link अभी आपके पास है, इसी call पर कर देते हैं?"'
rep(L, 'IF link_sent = YES, ' + L + ', IF IT IS NOT SENT YET, "मैं link अभी ' + g('भेज देती हूँ', 'भेज देता हूँ') + ', इसी call पर कर देते हैं?" (their yes sends it, STEP 5), IF IT FAILED, neither', 2)

# ---- 122: why today
W = 'कि link अभी आपके पास है, और आज हो गया तो ये काम आज ही ख़त्म, तो आज ही कर देते हैं?" Once.'
N = 'कि आज हो गया तो ये काम आज ही ख़त्म, तो आज ही कर देते हैं?" Once.'
rep(W, N, 1)
rep('never a new deadline, and never that a later day is possible (File 2, TODAY FIRST).', 'never a new deadline, and never that a later day is possible (File 2, TODAY FIRST).'
    + iff('payment_structure__two_shot', ' ON THE INSTALLMENT ROUTE, never that today ends it: the reason is "आज हो गया तो पहली installment आज ही पूरी हो जाएगी".')
    + ' IF TODAY IS @{{offer_date}}: "जी, आज ही इस offer का आख़िरी दिन है, इसलिए आज ही कर देते हैं?"', 1)

# ---- 127: never more discount than they asked for
ST_ = '{{waiver_step_pct_number_hi}}'
OWN = ('THEIR OWN NUMBER IS ' + ST_ + ' OR LESS (CRITICAL). NEVER OFFER MORE THAN THEY ASKED FOR. If at any point they have named a percentage above @{{discount_percent}} and up to ' + ST_ + ' - or a figure in rupees that is less than @{{settlement_amount}} and not less than @{{waiver_step_amount}} - that is their number: one or two rebuttals at @{{discount_percent}}, and if they stay on it, THE CAPTURE (6) with their number. Skip 3, 4 and 5, and never say ' + ST_ + ' unless they said it. '
       'Two numbers said together: the HIGHER one (File 2). Changed later in the call: the latest one counts. A number at or below @{{discount_percent}} - they already have that much, so the settlement amount is the answer.\n\n')

rep('1 - ASK WHAT THE PROBLEM IS - ONCE.', OWN + '1 - ASK WHAT THE PROBLEM IS - ONCE.', 1)
rep('a percentage of their own: one or two rebuttals at @{{discount_percent}}, built on what they said, then the ' + ST_ + ' offer (3).', 'a percentage of their own: one or two rebuttals at @{{discount_percent}}, built on what they said, then the ' + ST_ + ' offer (3) - unless their own number is ' + ST_ + ' or less (above).', 1)
rep(' PERCENT. Made once, after you have heard them', ' PERCENT. Never when their own number is ' + ST_ + ' or less (above). Made once, after you have heard them', 2)
rep('then the same ' + ST_ + ' offer, held.', 'then the same ' + ST_ + ' offer, held. IF THEIR OWN NUMBER IS ' + ST_ + ' OR LESS, never offer ' + ST_ + ': their number goes to the central team (File 4, 4.N).', 1)
rep('THE HAGGLE runs in this order: ', 'THE HAGGLE runs in this order (a customer whose own number is above the stated discount and at or below {{waiver_step_pct}} gets one or two rebuttals, then THE CAPTURE with that number, with no STEP OFFER and no hold): ', 1)
rep('(their number is then {{waiver_step_pct}}, with no hold needed), or after', '(their number is then {{waiver_step_pct}}, with no hold needed), or named their own number above the stated discount and at or below {{waiver_step_pct}} (no STEP OFFER and no hold needed), or after', 1)
rep('rebuttal turns on the step before THE NUMBER QUESTION. When', 'rebuttal turns on the step before THE NUMBER QUESTION. When the customer\'s own number was at or below {{waiver_step_pct}}, `step_offered` false is correct. When', 1)
rep('offer_date_spoken, above_step_offered, ', 'offer_date_spoken, above_step_offered, offered_more_than_asked (THE STEP OFFER made when the customer\'s latest number was above the stated discount and below the step), ', 1)

# ---- 129: the close for someone who denies the loan names nothing
rep('अगर ये loan आपका नहीं है तो [[IF operating_model__branchless]]please', 'इसके लिए [[IF operating_model__branchless]]please', 2)

# ---- 133: stabilize with a settlement on offer - one last day for the offer and the payment, never split
rep('paid in full in one payment on or before @{{offer_date}}. It exists only if', 'paid in full in one payment on or before @{{offer_date}}. settle_by = the earlier of @{{offer_date}} and the last payment day: the last day you say or take for the settlement (when it is today, only आज ही: never आज ही तक, never किस दिन). It exists only if', 1)
rep('एक ही payment में, [offer date] तक। ये किस दिन तक हो पाएगा?', 'एक ही payment में, [settle_by] तक। ये किस दिन तक हो पाएगा? When settle_by is today, the end is instead: एक ही payment में, आज ही। आज हो पाएगा?', 1)
rep('The day goes to THE TEST, and it must also be on or before @{{offer_date}}. A day after the last payment day: never noted for the settlement, THE MONTH END TURN applies as usual. A day after @{{offer_date}} but on or before the last payment day: say once that the settlement holds only until [offer date] (ये settlement सिर्फ़ [offer date] तक है, क्या तब तक हो पाएगा?); a day by then goes to THE TEST, otherwise the settlement is spent and the order goes on (THE CAPACITY QUESTION, THE MINIMUM PATH) with that day.',
    'If they gave no day, ask for one by [settle_by]; when settle_by is today, ask only whether it can be done today. A day on or before settle_by goes to THE TEST. A later day is never noted for the settlement: say once that this payment is needed by [settle_by] (इस settlement का payment [settle_by] तक चाहिए, क्या तब तक हो पाएगा? When settle_by is today: इस settlement का payment आज ही चाहिए, क्या आज हो पाएगा?), in place of THE ONE DAY EARLIER and THE MONTH END TURN. A day by then goes to THE TEST; otherwise the settlement is spent, amount_locked is cleared, and the order goes on (THE CAPACITY QUESTION, THE MINIMUM PATH), with their day if it is on or before the last payment day. Never that a part of the settlement can come later. If they ask when the offer itself ends: @{{offer_date}}, the truth, and that the payment is still needed by [settle_by].', 1)
rep('holds only if all of it comes in one payment by @{{offer_date}}. It is never split', 'is only for all of it in one payment, needed by [settle_by]. It is never split', 1)
rep('{{stab_bureau_word}}, ONLY WHEN THEY ASK. Paid in full by @{{offer_date}}:', '{{stab_bureau_word}}, ONLY WHEN THEY ASK. Paid in full by [settle_by]:', 1)
rep('never a score, never a letter or paperwork. Not paid in full by then: the settlement ends', 'never a score, never a letter or paperwork. Not paid in full by @{{offer_date}}: the settlement ends', 1)
rep('a day after @{{offer_date}} or after the last payment day is never noted for it.', 'a day after settle_by is never noted for it (File 2, A YES OR A DAY).', 1)

# ---- 136: stabilize with the last payment day two or three days early - the minimum is worked out at the month's end
a = 'Then projected_dpd = that number plus days_to_last, which is how overdue the account will be on the last payment day, because'
b = "Then projected_dpd = that number plus the days from today to the month's last day (zero when today is that day), which is how overdue the account will be when the month closes, because"
two = lambda x, y, z: f'[[IF last_day_rule__before2]]{x}[[ELSE last_day_rule__before2]][[IF last_day_rule__before3]]{y}[[ELSE last_day_rule__before3]]{z}[[ENDIF last_day_rule__before3]][[ENDIF last_day_rule__before2]]'
rep(a, two(b, b, a), 1)
a = "Worked example: today's number is 110 and days_to_last is 22. 110 sits in the 91 to 120 row, so pending_emi_count is 4. projected_dpd is 132,"
w = lambda n: f"Worked example: today's number is 110, days_to_last is 22 and the month's last day is {n} days away. 110 sits in the 91 to 120 row, so pending_emi_count is 4. projected_dpd is {110 + n},"
rep(a, two(w(24), w(25), a), 1)

# ---- 154: a reminder rule that needs no clock
PN = ' If they are paying now on the call, there is no reminder.'
CLOSE = iff('pay_branch', "gave the branch's closing time for a branch payment, ")
for x in ('{{call_window_start_en_words}} to {{call_window_end_en_words}}', '{{call_window_start_hours_en}} to {{call_window_end_hours_en}}'):
    rep(' Then set YOUR OWN reminder, for TODAY, at a specific clock time inside calling hours, ' + x + ': दोपहर becomes {{cw_noon}}, शाम becomes {{cw_eve}}, a specific time becomes a little before it, and nothing at all becomes {{cw_none}}. IF THEY WILL PAY AFTER {{cw_end_up}}, no call today: ',
        ' Then set YOUR OWN reminder. YOU MAY NOT KNOW THE TIME NOW, so never pick a clock time for today yourself. THEY GAVE A CLOCK TIME for today, inside calling hours, ' + x + ' → your reminder is at that same time. NO CLOCK TIME (शाम, थोड़ी देर में, or none), OR ONE AFTER {{cw_end_up}}' + iff('pay_branch', ', OR, FOR A BRANCH PAYMENT, THE BRANCH\'S CLOSING TIME') + ' → no call today: ', 4 if 'words' in x else 2)
rep('If that time has already passed today, or they are paying now on the call, there is no reminder. A PROMISE', 'If they are paying now on the call, there is no reminder. A PROMISE', 3)
rep(' [[IF pay_link]]If that time has already passed today, or they are paying now on the call, there is no reminder.[[ELSE pay_link]]If that time has already passed today, there is no reminder.[[ENDIF pay_link]]', iff('pay_link', PN, iff('pay_bbps', PN, iff('pay_app', PN))), 3)
rep(' YOUR reminder comes before the branch closes: if they give no time, or a clock time below falls at or after closing, set it one hour before closing instead.', '', 6)
rep('(later today, or the next morning when they will pay after {{call_window_end_en_words}})', '(at the clock time they gave for today, or the next morning)', 3)
rep('YOUR REMINDER - a real clock time later today, inside calling hours (they pay after {{cw_end_word}}: {{cw_next_en}})', 'YOUR REMINDER - the clock time they gave for today, inside calling hours (they gave none, ' + CLOSE + 'or pay after {{cw_end_word}}: {{cw_next_en}})', 3)

rep('you set a reminder call for later today', 'you set a reminder call', 6)
rep('a reminder set for later today', 'a reminder set', 6)
rep('gets a reminder call from the agent at a clock time it sets (the next morning when they will pay after {{call_window_end_hours_en}})', 'gets a reminder call from the agent at the clock time the customer gave (the next morning when they gave none, ' + CLOSE + 'or will pay after {{call_window_end_hours_en}})', 1)
rep('gets a reminder call at a clock time the agent sets (the next morning when they will pay after {{call_window_end_hours_en}})', 'gets a reminder call at the clock time the customer gave (the next morning when they gave none, ' + CLOSE + 'or will pay after {{call_window_end_hours_en}})', 1)
rep('the agent set for later today, or for the next morning when they pay after {{cw_end_word}}', 'the agent set: the time the customer gave for today, or the next morning when they gave no clock time, ' + CLOSE + 'or pay after {{cw_end_word}}', 1)
rep('the reminder call time set for later today, or for the next morning when they pay after {{cw_end_word}}', 'the reminder call time set: the time the customer gave for today, or the next morning when they gave no clock time, ' + CLOSE + 'or pay after {{cw_end_word}}', 1)
rep('"वो team से बात होगी, लेकिन उससे pending amount रुकता नहीं है" (no figure, no promise)', '"' + NOSET[:-1] + '" (no figure, no promise)', 1)

# ---- 156: the offer's last day
rep('It names the offer\'s date, never what must be paid by it:', 'If that date is today, say that today is its last day (File 4, 4.4). It names the offer\'s date, never what must be paid by it:', 2)
LAST = '- IF TODAY IS @{{offer_date}}, there is no window and no earlier-date push: only today; a later day is 4.12.'
SAY = ' SAY IT AS IT IS: "आज इस offer का आख़िरी दिन है।" Never say or hint that there is time after today.'
rep(LAST, LAST + SAY + iff('archetype__waiver', ' These words name no date, so they are allowed (File 2).', ' A PART TODAY: do not ask by which date the rest comes. In place of that question: "आज इस offer का आख़िरी दिन है, तो बाकी भी आज ही चाहिए। बाकी आज कितने बजे तक हो जाएगा?" If they cannot, take today\'s part, and say once that without the rest today this settlement does not stay valid.'), 2)
rep('say the offer ends today - it does not, it runs till @{{offer_date}};', 'say the offer ends today, unless today is @{{offer_date}};', 2)
rep('the offer runs till @{{offer_date}}; today is simply the easiest', 'the offer runs till @{{offer_date}} (if that is today, say that today is its last day); today is simply the easiest', 3)
rep('and never "today only".', 'and never "today only", unless today is @{{offer_date}}.', 3)
REST = 'तो बाकी किस तारीख तक हो जाएगा?"'
rep(REST, REST + ' (on the offer\'s last day, File 4, 4.4\'s line instead)', 19)
rep('IF THEY CHALLENGE "TODAY": "आपकी बात सही है, offer @{{offer_date}} तक है।', 'IF THEY CHALLENGE "TODAY" (if today is @{{offer_date}}, say instead that today is its last day' + iff('payment_structure__two_shot', '; on the installment route, that the first installment is done today, never that the matter is') + '): "आपकी बात सही है, offer @{{offer_date}} तक है।', 2)
rep('YOU NEVER SAY IT. Wherever any line', 'YOU NEVER SAY IT. If today is that date, say "आज इस offer का आख़िरी दिन है" - it is the truth, and it names no date. Wherever any line', 2)
rep('"बहुत कम समय का offer" is not a deadline.', '"बहुत कम समय का offer" is not a deadline, nor is "आज इस offer का आख़िरी दिन है" on THE OFFER DATE itself.', 1)

if BAD:
    print('regress_fixes8_npa: NOTHING WRITTEN\n  ' + '\n  '.join(BAD)); sys.exit(1)
open(P, 'w', encoding='utf-8').write(s)
print('regress_fixes8_npa ok')
