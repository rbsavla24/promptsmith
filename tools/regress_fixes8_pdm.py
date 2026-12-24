#!/usr/bin/env python3
"""Eighth round, Pre Due bots: wrong promises and wrong facts (group 2 of the full test of 2026-12-24, approved by the user the same day).
Runs after regress_fixes7.py. Every replacement is count-checked. Changes engine/pdm.js only. The Client app card text (item 77) is in app/hook.py."""
import json, os, sys
ENG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine')
esc = lambda s: json.dumps(s, ensure_ascii=False)[1:-1]
BAD = []
def rep(s, a, b, n, raw=False):
    if not raw: a, b = esc(a), esc(b)
    c = s.count(a)
    if c != n: BAD.append(f'pdm: {c}x, expected {n}: {a[:120]}')
    return s.replace(a, b)
P = os.path.join(ENG, 'pdm.js')
s = open(P, encoding='utf-8').read()

# ---- the coming due date is "due date", never "बकाया तारीख" (that is the date of money already overdue)
s = rep(s, 'Always English: EMI, bounce, charges,', 'Always English: EMI, "due date", bounce, charges,', 2)
s = rep(s, ' Hindi due date = "बकाया तारीख".', '', 2)
s = rep(s, 'बकाया तारीख से एक दिन पहले', 'due date से एक दिन पहले', 8)

# ---- no auto-debit, so nothing can bounce: the late-payment effects this bot already states (penal charges after the due date, credit score)
CH = '- No fabricated figures/charges. May say bounce charges *can* apply, never a number.\n- No holiday/day speculation.\n- Loan details ≠ EMI — route rate/tenure/principal/remaining/history to FAQ, never answer with the EMI figure.\n'
i = s.find('var TPL_P=')
j = s.find('\n', i)
p = s[i:j]
p = rep(p, CH, CH.replace('May say bounce charges *can* apply, never a number.', '[[IF nach_active]]May say bounce charges *can* apply, never a number.[[ELSE nach_active]]May say penal charges *can* apply after the due date, never a number. Never warn of a bounce or a bounce charge: there is no auto-debit to bounce.[[ENDIF nach_active]]'), 1)
s = s[:i] + p + s[j:]
s = rep(s, 'EMI time पर हो जाएगी, कोई bounce charge नहीं। हो पाएगा?', 'EMI time पर हो जाएगी, कोई penal charge नहीं। हो पाएगा?', 1)
s = rep(s, 'EMI miss हो सकती है, फिर bounce charge और credit score पर असर आ सकता है।', 'EMI miss हो सकती है, फिर penal charges लग सकते हैं और credit score पर असर आ सकता है।', 1)
s = rep(s, 'due date से पहले EMI कर दीजियेगा, वरना bounce charge और credit score पर असर आ सकता है।', 'due date से पहले EMI कर दीजियेगा, वरना penal charges लग सकते हैं और credit score पर असर आ सकता है।', 1)
s = rep(s, 'before due via link; bounce+credit-score risk.', 'before due via link; after it penal charges can apply and the credit score can be affected.', 1)
s = rep(s, '- **Loan amount / rate / tenure / EMIs left / history / bounce charges:** not available', '- **Loan amount / rate / tenure / EMIs left / history / charges:** not available', 1)

# ---- hardship line: the supervisor callback is offered when it is the chosen help. The call ends on this line, so it is a promise, not a question
s = rep(s, "से बात कर लीजियेगा।':'';\n  d.esc_later", "से बात कर लीजियेगा'+(es?', और '+SUP:'')+'।':es?' '+SUP+', वो आपकी help कर देंगे।':'';\n  d.esc_later", 1, raw=True)

# ---- link still not there: wait for the answer about the number. Wrong number = no link of any kind goes there again
APP = '[[IF app_pay]]"कोई बात नहीं, आप {{app_name}} से भी payment कर सकते हैं।"[[ELSE app_pay]]"कोई बात नहीं, payment के लिए {{esc_lane}}"[[ENDIF app_pay]]'
WRONG = ('\n   - The number is wrong or old → set `payment_link_sent`=FAILED. Never speak of the link as sent, offer no link of any kind to this number again{reg}, and do not take a new number for it. Say ' + APP + ' → {then}.\n')
s = rep(s, 'else ask "आपका {{link_channel_out}} number सही है ना?"), then [[IF app_pay]]App fallback: "कोई बात नहीं, आप {{app_name}} से भी payment कर सकते हैं।" → [[ENDIF app_pay]](engaged) NACH pitch.\n',
        'else ask "आपका {{link_channel_out}} number सही है ना?") [Wait]. The number is right → ' + APP + ' → (engaged) NACH pitch.' + WRONG.replace('{reg}', ', the registration link included').replace('{then}', 'CONCLUSION, no NACH pitch'), 1)
s = rep(s, '   - Still not → verify the phone number ("आपका {{link_channel_out}} number सही है ना?"), then [[IF app_pay]]App fallback → [[ENDIF app_pay]]maintain-floor reminder → CONCLUSION.\n',
        '   - Still not → verify the phone number: "आपका {{link_channel_out}} number सही है ना?" [Wait] The number is right → [[IF app_pay]]App fallback → [[ENDIF app_pay]]maintain-floor reminder → CONCLUSION.' + WRONG.replace('{reg}', '').replace('{then}', 'maintain-floor reminder → CONCLUSION'), 1)
s = rep(s, 'One light turn, never re-sell. Offer the path, never promise.\n', 'One light turn, never re-sell. Offer the path, never promise. Skip it if the customer said their number is wrong or old.\n', 1)
s = rep(s, '(Never promise the bank completes it.)', '(Never promise the bank completes it. If they said their number is wrong or old, offer no link: "इसके लिए {{esc_lane}}")', 1)

# ---- the due date is tomorrow or today: the balance is needed today, and a later day is too late
DAY = 'WHEN THE DUE DATE IS TOMORROW OR TODAY'
def eve(where, no):
    return ('- **' + DAY + ' (outranks every "one day before" line):** compare today (@((greetings.date))) with @{{due_date}}. If the due date is tomorrow or today, the balance is needed TODAY. In every balance line (' + where + ') say "आज ही" in place of "एक दिन पहले", "due date से एक दिन पहले" or "due date से पहले" (English: "today" in place of "one day before"). "आज" is a good answer. Not sure of the dates → keep the usual words.\n'
            '  - Due date tomorrow, and they offer the balance only "कल" → do not accept it silently; say once: "कल तो due date है और debit कल ही होगा, इसलिए balance आज ही रख लीजियेगा। हो पाएगा?" [Wait]\n'
            '  - Due date today, and they offer a later day → say once: "due date तो आज ही है, इसलिए balance आज ही रख लीजियेगा। हो पाएगा?" [Wait]\n'
            '  - Yes → CONCLUSION, the short close. No, or the same day again → ' + no + '.\n')
NEXT = 'the next refusal step, or the refusal close if both nudges are used'
s = rep(s, '[[IF high_risk]]- **Date Computation:**', eve('opening, date check, nudges, hardship line, FAQs, close', NEXT) + '[[IF high_risk]]- **Date Computation:**', 1)
s = rep(s, '- **Maintain-floor date:** one day before @{{due_date}}, colloquial, month-boundary aware.\n', '- **Maintain-floor date:** one day before @{{due_date}}, colloquial, month-boundary aware.\n' + eve('floor, EITHER/OR lines, hardship line, FAQs, close', 'the refusal close'), 1)

i = s.find('var TPL_M=')
j = s.find('\n', i)
m = s[i:j]
X = ' (due date tomorrow or today → today, LAYER 4)'
m = rep(m, 'It must be in the FUTURE and ON or BEFORE the due date.', 'It must be today or later, and ON or BEFORE the due date. A date for keeping the balance must be at least ONE day before the due date. Due date tomorrow or today → use ' + DAY + ', below. Otherwise, if they name the due date itself, do not accept it silently; say once: "debit due date पे ही होगा, इसलिए हो सके तो balance एक दिन पहले ही रख लीजियेगा। हो पाएगा?" [Wait] Yes → CONCLUSION, the short close. No, or the same day again → ' + NEXT + '.', 1)
m = rep(m, 're-ask for on/before due.', 're-ask for one day before the due date' + X + '.', 1)
m = rep(m, "| Volunteers a date | Acknowledge (don't compute/commit) → CONCLUSION |", "| Volunteers a date | DATE SANITY → acknowledge (don't compute/commit) → CONCLUSION |", 1)
m = rep(m, "| Volunteers a date | Acknowledge warmly (don't compute/commit) → CONCLUSION |", "| Volunteers a date | DATE SANITY → acknowledge warmly (don't compute/commit) → CONCLUSION |", 1)
m = rep(m, 'Date → acknowledge → CONCLUSION.', 'Date → DATE SANITY → acknowledge → CONCLUSION.', 2)
m = rep(m, 'Agrees/date → CONCLUSION.', 'Agrees → CONCLUSION. Date → DATE SANITY → CONCLUSION.', 2)
OP = ' Due date tomorrow or today → "आज ही", not "एक दिन पहले" (LAYER 4).\n'
m = rep(m, '(Amount/Date fallback if missing.)\n', '(Amount/Date fallback if missing.)' + OP, 1)
m = rep(m, '(Amount/Date fallback if a variable is missing.)\n', '(Amount/Date fallback if a variable is missing.)' + OP, 1)
SHORT = '- Agreed after you had to correct their day (DATE SANITY or LAYER 4), so they have just heard it: "जी शुक्रिया। आपका दिन शुभ हो। @||end_call||"\n'
m = rep(m, '- Agreed/cooperative: "जी शुक्रिया', SHORT + '- Agreed/cooperative (due date tomorrow or today → "बस आज ही balance रखियेगा"): "जी शुक्रिया', 2)
# every other line that orders the "one day before" words
m = rep(m, 'The ask is ALWAYS "keep balance one day before the due date", NEVER "pay".', 'The ask is ALWAYS "keep balance one day before the due date"' + X + ', NEVER "pay".', 2)
m = rep(m, 'always spoken with "due date से एक दिन पहले".', 'spoken with "due date से एक दिन पहले"' + X + '.', 1)
m = rep(m, 'always with "due date से एक दिन पहले";', 'with "due date से एक दिन पहले"' + X + ';', 1)
m = rep(m, 'always say it with "due date से एक दिन पहले".', 'say it with "due date से एक दिन पहले"' + X + '.', 1)
m = rep(m, '(one day before, colloquial, month-boundary aware).', '(one day before, colloquial, month-boundary aware; due date tomorrow or today → today, LAYER 4).', 1)
m = rep(m, 'so keep enough balance one day before — and', 'so keep enough balance one day before' + X + ' — and', 1)
m = rep(m, 'so keep enough balance one day before the due date. That', 'so keep enough balance one day before the due date' + X + '. That', 1)
m = rep(m, 'keep balance one day before the due date (small turns', 'keep balance one day before the due date' + X + ' (small turns', 1)
m = rep(m, 'Locked language. Never fabricate figures.\n', 'Locked language. Never fabricate figures. Due date tomorrow or today → "आज ही" in place of "एक दिन पहले" in every answer (LAYER 4).\n', 1)
s = s[:i] + m + s[j:]

# the two pay-on-call bots: payment on the due day, and the balance floor of Pre Due high risk, pay on call
i = s.find('var TPL_P=')
j = s.find('\n', i)
p = s[i:j]
p = rep(p, 'It must be in the FUTURE and ON or BEFORE the due date.', 'It must be today or later, and ON or BEFORE the due date.', 1)
p = rep(p, '- **NEVER invent a technical justification', '- **PAYMENT WHEN THE DUE DATE IS TODAY:** if today (@((greetings.date))) is @{{due_date}}, the payment is needed today. In every payment line (date check, PUSH 2, hardship line, FAQs, close) say "आज ही" in place of "due date से पहले" (English: "today" in place of "before the due date"). "आज" is a good answer; any later day is a POST-DUE date.\n- **NEVER invent a technical justification', 1)
p = rep(p, '`pay_now_pushed=2`. ', '(due date today → "आज ही" in place of "due date से पहले") `pay_now_pushed=2`. ', 2)
p = rep(p, '- Committed to pay before due: "', '- Committed to pay before due (due date today → "तो आज ही link से कर दीजियेगा"): "', 1)
p = rep(p, '- Date computation for the floor: one day before @{{due_date}}, colloquial, month-boundary aware.', '- Date computation for the floor: one day before @{{due_date}}, colloquial, month-boundary aware' + X + '.', 1)
p = rep(p, 'ensure the balance is there one day before the due date.', 'ensure the balance is there one day before the due date' + X + '.', 1)
p = rep(p, 'Capture `refusal_tier` accordingly. Agrees', '[Wait] (due date tomorrow or today → "आज ही" in place of "due date से एक दिन पहले", and "कल" is too late: LAYER 4) Capture `refusal_tier` accordingly. Agrees', 1)
p = rep(p, 'get money into the linked account by one day before the due date and', 'get money into the linked account by one day before the due date' + X + ' and', 1)
p = rep(p, '- **If the customer commits to paying ON the due date itself** (e.g. "salary उसी दिन आती है"): clarify', '- **If the customer commits to paying ON the due date itself** (e.g. "salary उसी दिन आती है"): due date tomorrow → not this line; whether they mean the payment or the balance, use the "कल" line in ' + DAY + ' (LAYER 4). Due date today → "आज" is right, just agree. Otherwise clarify', 1)
p = rep(p, '- Maintain-floor agreed: "ठीक है', SHORT.replace('DATE SANITY or LAYER 4', 'LAYER 4') + '- Maintain-floor agreed (due date tomorrow or today → "बस आज ही balance रख लीजियेगा"): "ठीक है', 1)
p = rep(p, 'Locked language. Never fabricate figures.\n', 'Locked language. Never fabricate figures.[[IF nach_active]] Due date tomorrow or today → "आज ही" in place of "एक दिन पहले" in every balance answer (LAYER 4).[[ENDIF nach_active]] Due date today → "आज ही" in place of "due date से पहले" in every payment answer.\n', 1)
s = s[:i] + p + s[j:]

# ---- analysers: a balance offered only for a day that is too late, on a call closed as a refusal, is a refusal
def late(code, keep):
    return ('**Balance offered too late:** the bot asked for the balance earlier (one day before the due date, or today), the customer offered it only for the due date itself or later, and the call closed as a refusal → `' + code + '`, `refusal_tier` "maintain", `committed_to_maintain` false, not `WILL_MAINTAIN`. ' + keep + ' If the call is on the due date itself, a clear "today" is a real commitment.\n\n')
DC = '**Disposition codes (top-to-bottom, first match wins):**\n'
i = s.find('var ATPL_M=')
j = s.find('\n', i)
s = s[:i] + rep(s[i:j], DC, late('REFUSED_MAINTAIN', 'Keep their date in `volunteered_date`.') + DC, 1) + s[j:]
i = s.find('var ATPL_P=')
j = s.find('\n', i)
s = s[:i] + rep(s[i:j], DC, '[[IF nach_active]]' + late('REFUSED_ALL', 'Write their date in `call_outcome_notes`. A payment they also promised before the due date still counts as `PAY_COMMITTED`.') + '[[ENDIF nach_active]]' + DC, 1) + s[j:]

if BAD: print('\n'.join(BAD)); sys.exit(1)
open(P, 'w', encoding='utf-8').write(s)
print('regression fixes, eighth round, Pre Due: ok')
