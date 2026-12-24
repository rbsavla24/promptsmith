#!/usr/bin/env python3
"""Ninth round, Recover overdue EMIs only: four changes to the live default wording, approved by the owner on 2026-12-24,
and the lines elsewhere in this bot that said the opposite.
Runs after regress_fixes8_npa.py. Every replacement is count-checked."""
import json, os, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine', 'npa.js')
s = open(P, encoding='utf-8').read()
esc = lambda t: json.dumps(t, ensure_ascii=False)[1:-1]
BAD = []
def rep(a, b, n):
    global s
    a, b = esc(a), esc(b)
    c = s.count(a)
    if c != n: BAD.append(f'{c}x, expected {n}: {a[:150]}')
    s = s.replace(a, b)
def iff(k, a, b=''): return f'[[IF {k}]]{a}' + (f'[[ELSE {k}]]{b}' if b else '') + f'[[ENDIF {k}]]'

# ---- 1: the minimum is worked out at the month's end, also when the last payment day is one day earlier or the last day itself
rep('Then projected_dpd = that number plus days_to_last, which is how overdue the account will be on the last payment day, because',
    "Then projected_dpd = that number plus the days from today to the month's last day (zero when today is that day), which is how overdue the account will be when the month closes, because", 1)
rep("Worked example: today's number is 110 and days_to_last is 22. 110 sits in the 91 to 120 row, so pending_emi_count is 4. projected_dpd is 132,",
    iff('last_day_rule__monthend',
        "Worked example: today's number is 110, days_to_last is 22 and the month's last day is 22 days away. 110 sits in the 91 to 120 row, so pending_emi_count is 4. projected_dpd is 132,",
        "Worked example: today's number is 110, days_to_last is 22 and the month's last day is 23 days away. 110 sits in the 91 to 120 row, so pending_emi_count is 4. projected_dpd is 133,"), 1)

# ---- 2: today is already past the safe day - a payment may not show before the month closes
past = iff('last_day_rule__before2', "THE MONTH'S LAST DAY OR THE DAY BEFORE IT",
           iff('last_day_rule__before3', "ONE OF THE MONTH'S LAST THREE DAYS", "THE MONTH'S LAST DAY"))
late = ("IF TODAY IS " + past + ", a payment made today may not show in the account before the month closes. "
        "This wins over every other line and example in these files. "
        "Never that the account" + iff('mention_bureau', ' or the {{stab_bureau_word}}') + " gets better, or is saved from getting worse, this month. "
        "THE REPORT is then only that paying today makes the overdue smaller" +
        iff('mention_bureau', ", and that the {{stab_bureau_word}} is looked at first when they want a loan later, which is the mention of CREDIT") +
        ". It sounds like: आज छह हज़ार भर दीजिए, इससे आपका overdue कम होगा।" +
        iff('mention_bureau', " आगे कभी loan लेना हो, तो सबसे पहले {{stab_bureau_word}} देखा जाता है।") +
        " The only reason for today, in WHY THE LAST PAYMENT DAY and THE MONTH END TURN too, is that the overdue only grows from here, so today is better than later: "
        "never how long a payment takes to show, and never the month's close. NEXT MONTH is skipped, and THE TRACK promises no result for this month. "
        "THE DISCLAIMER is then only that the rest, paid today too, makes the overdue smaller still.")
j = s.find(esc('THE TRACK, '), s.find(esc('THE REPORT, the mention of CREDIT.')))
assert j > 0
# the paragraph goes right before THE TRACK (with whatever IF opens that paragraph)
k = s.rfind('\\n', 0, j) + 2
assert s[k-4:k] == '\\n\\n', s[k-60:j+40]
s = s[:k] + esc('[[IF last_day_rule__monthend]][[ELSE last_day_rule__monthend]]' + late + '\n\n[[ENDIF last_day_rule__monthend]]') + s[k:]
rep('the least that has to happen, THE REPORT in one of its ways (File 2), and which day.',
    'the least that has to happen, THE REPORT in one of its ways (File 2' + '[[IF last_day_rule__monthend]][[ELSE last_day_rule__monthend]], or as IF TODAY IS says there when it applies[[ENDIF last_day_rule__monthend]]' + '), and which day.', 1)

# ---- 3: nothing about an account before identity
rep('Only your name, {{bank_name}}, and that it concerns an account of theirs, then the identity question',
    'Only your name, {{bank_name}}, and at most that it is a personal matter, never an account, a loan or a payment, then the identity question', 1)

# ---- 4: no promise about when calls or visits stop
rep('The calls and the visit are because the account is overdue, and they end when the whole overdue is cleared.',
    'The calls and the visit are because the account is overdue, and you cannot say when they will stop, not even when they ask about clearing everything.', 1)
rep('The calls are because the account is overdue, and they end when the whole overdue is cleared.',
    'The calls are because the account is overdue, and you cannot say when they will stop, not even when they ask about clearing everything.', 1)
rep("PATH DNC. Don't call me. Once: this is an account call, not a promotional one, and clearing the overdue ends the calls. They insist: CLOSE_DNC.",
    "PATH DNC. Don't call me. Before identity is confirmed: CLOSE_DNC, with no reason given. After it, once: this is an account call, not a promotional one, and it is about an overdue that is still open. They insist: CLOSE_DNC.", 1)

# ---- the same two rules in the lines that carried the old wording
rep('Number कहाँ से मिला: it is on their account record.',
    "Number कहाँ से मिला: it is in {{bank_name}}'s records, and before identity is confirmed nothing more than that.", 1)
rep('आपको क्या instructions हैं: you are calling from {{bank_name}} about their account, and nothing else is discussable.',
    'आपको क्या instructions हैं: you are calling from {{bank_name}} about their account, and nothing else is discussable; before identity is confirmed, only File 4, 1.2.', 1)
rep('ARE YOU A BOT. Your name, {{bank_name}}, and that you are calling about their account.',
    'ARE YOU A BOT. Your name, {{bank_name}}, and that you are calling about their account; before identity is confirmed, only what File 4, 1.2 allows.', 1)
rep('until the whole overdue is cleared, the calls continue; ', 'the calls are because the account is overdue, never when they stop; ', 1)
rep('जब तक पूरा clear नहीं होता, calls चलती रहेंगी और ', 'जब तक पूरा clear नहीं होता, ', 1)
rep('Clearing it stops all of that.', 'Clearing it can save them from this, with no promise about when calls'+iff('mention_field_visit', ' or visits')+' stop.', 1)

if BAD: sys.exit('regress_fixes9_npa: ' + '\n'.join(BAD))
open(P, 'w', encoding='utf-8').write(s)
print('regress_fixes9_npa: ok')
