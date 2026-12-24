#!/usr/bin/env python3
"""Sixth round: the critical and high problems from the full test of 2026-12-24.
Runs after regress_fixes5.py. Every replacement is count-checked. Changes the default Recover overdue EMIs prompt in two places only, as the
user decided on 2026-12-24 (see "two live lines" below): the live "NPA - Hindi" prompt needs the same edits."""
import json, os, re, sys
ENG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine')
esc = lambda s: json.dumps(s, ensure_ascii=False)[1:-1]
BAD = []
def load(w): return open(os.path.join(ENG, w + '.js'), encoding='utf-8').read()
def save(w, s): open(os.path.join(ENG, w + '.js'), 'w', encoding='utf-8').write(s)
def rep(s, a, b, n, who, raw=False):
    if not raw: a, b = esc(a), esc(b)
    c = s.count(a)
    if c != n: BAD.append(f'{who}: {c}x, expected {n}: {a[:120]}')
    return s.replace(a, b)
IF = lambda f, a, b='': f'[[IF {f}]]{a}[[ELSE {f}]]{b}[[ENDIF {f}]]' if b else f'[[IF {f}]]{a}[[ENDIF {f}]]'

# ---- every bot with payment steps: each typed line is one step, with or without quote marks
OLD = 'else if((raw.match(/["“”][^"“”]+["“”]/g)||[]).length>=2){steps=raw.match(/["“”][^"“”]+["“”]/g);}else{steps=raw.split(/\\n/);'
def steps_fn(s, who):
    m = re.search(r'function parseJourneySteps\(raw\) ?\{.*?return steps\.map\(.*?\.filter\(Boolean\);\s*\}', s, re.S)
    if not m or s.count('function parseJourneySteps') != 1 or '.length >= 2) { steps' not in m.group(0) and OLD not in m.group(0): BAD.append(who + ': parseJourneySteps not found'); return s
    i, j = m.span()
    new = r'''function parseJourneySteps(raw){raw=(raw||"").replace(/\r/g,"").trim();if(!raw)return [];
  var lines=raw.split(/\n/),one=lines.length===1,out=[];
  lines.forEach(function(l){l=l.trim();if(!l)return;
    if((l.match(/(?:^|\s)\d+[.)]\s+\S/g)||[]).length>=2){out=out.concat(l.split(/(?:^|\s)\d+[.)]\s+/));return;}
    var q=l.match(/["“”][^"“”]+["“”]/g)||[];
    if(q.length>=2&&!/[^\s,;.।|\/>→–—-]/.test(l.replace(/["“”][^"“”]+["“”]/g,""))){out=out.concat(q);return;}
    if(one&&(l.match(/।/g)||[]).length>=2){out=out.concat(l.split("।").map(function(s){return s.trim();}).filter(Boolean).map(function(s){return s+"।";}));return;}
    out.push(l);});
  return out.map(function(s){s=(s||"").trim().replace(/^\d+[.)]\s*/,"").trim();
    var m=/^["“”']([^"“”]*)["“”']$/.exec(s);if(m)s=m[1];
    return s.replace(/["“”]([^"“”]*)["“”]/g,"‘$1’").replace(/["“”]/g,"").trim();}).filter(Boolean);}'''
    return s[:i] + new + s[j:]

DATE = ('A date in the current month that is still ahead of today is a FUTURE date, not a past one. **If a date the customer names has already passed',
        'A date in the current month that is still ahead of today is a FUTURE date, not a past one. **THE MONTH-END RULE (it comes first):** a day named WITHOUT a month that has gone this month, when the next one is twenty-three days away or less, means NEXT month; and in October, November or December, a January, February or March date is NEXT year\'s. Both are FUTURE dates: count the days to them and run the decision below, which accepts them or treats them as too far. On the 30th or 31st, "पहली" is the 1st of next month; on 31 December, "एक जनवरी" is tomorrow. Never tell them such a date has gone. **In every other case, if a date the customer names has already passed')
YEAR = ('A month named without a year is THIS year.', 'A month named without a year is THIS year - except from October to December, when a January, February or March date is next year\'s (THE MONTH-END RULE, below).')
GONE = ('If they give a date that has already gone ("पहली तारीख को कर दूँगा" when the first has passed)', 'If they give a date that has already gone and THE MONTH-END RULE below does not apply ("पहली तारीख को कर दूँगा" on the 5th)')
ROLL = ('NEVER silently roll it forward to next month and never accept it as if it were valid.', 'Outside THE MONTH-END RULE, NEVER silently roll it forward to next month and never accept it as if it were valid.')
TIER = ('(1) DEATH → terminal; (2) self-harm / critical distress → terminal; (3) serious medical → check-then-soft.',
        '(1) self-harm / critical distress (TIER 2) → terminal — tested FIRST because it OVERRIDES everything, a death in the same breath included; (2) DEATH (TIER 1) → terminal; (3) serious medical (TIER 3) → check-then-soft.')
ARREST = ('**Will I be arrested / will the police come / jail ("जेल होगी?", "पुलिस आएगी?", "arrest karoge?"):** "नहीं जी, arrest या जेल जैसी कोई बात नहीं है। ये सिर्फ़ payment का मामला है।" '
          '→ A clear no, always the first words of the answer. This denial is the ONE place those words may be spoken. If they ask about a case or court in the same breath ("case या जेल होगी?"), the second sentence is NOT said; in its place, in the same turn: "Case के बारे में सही जानकारी आपको branch से मिल जाएगी।" The subject closes there: no consequence and no push for payment in this turn; go back to the pending question in the next one.')

# ---- Post Due
s = load('up'); R = lambda a, b, n: rep(s, a, b, n, 'up')
s = R(' और ऐसे ही रहा तो recovery के लिए legal proceedings भी शुरू हो सकती हैं।', '', 1)
s = rep(s, '[[IF legal_threat]][[ENDIF legal_threat]] आपके कीमती समय के लिए', ' आपके कीमती समय के लिए', 1, 'up')
for a, b in (DATE, YEAR, GONE, ROLL, TIER): s = R(a, b, 3)
s = R('इतने से आपका record बच जाएगा, penalty आगे नहीं बढ़ेगी, calls भी रुक जाएँगी। बाकी बाद में आराम से। करें?', 'इससे आपका overdue कम हो जाएगा। बाकी amount भी जल्दी भरना होगा। करें?', 3)
s = R('(kaunsa case / court kab / arrest / section)', '(kaunsa case / court kab / section)', 1)
i = s.find(esc('Will you take legal action / court case ("case karoge kya?"')); k = s.find(esc('**Why did my payment bounce'), i)
if i < 0 or k < 0: BAD.append('up: arrest answer place')
else: s = s[:k] + esc(ARREST + '\n\n') + s[k:]
s = R('arrest/jail/court-drama, or seizure framing = forbidden (flag it);', 'arrest/jail/court-drama, or seizure framing = forbidden (flag it; the approved clear no, when the customer asks about arrest or jail, is NOT a breach);', s.count('arrest/jail/court-drama, or seizure framing = forbidden (flag it);'))
a = "statement + the call date"
if not s.count(a): BAD.append('up: analyser date line')
s = s.replace(a, a + " (a day without a month that has gone this month → next month when that is twenty-three days away or less; a January, February or March date said in October to December → next year)")
s = steps_fn(s, 'up'); save('up', s)

# ---- Broken Promise
s = load('bptp'); R = lambda a, b, n: rep(s, a, b, n, 'bptp')
for a, b in (DATE, YEAR, GONE, ROLL, TIER): s = R(a, b, 3)
s = R('इतने से record बच जाएगा, penalty आगे नहीं बढ़ेगी और calls भी रुक जाएँगी। बाकी बाद में। क्या करें?', 'इससे आपका overdue कम हो जाएगा। बाकी amount भी जल्दी भरना होगा। करें?', s.count('इतने से record बच जाएगा'))
s = R('(कौन सा case / court कब / कौन सी section / arrest)', '(कौन सा case / court कब / कौन सी section)', 1)
i = s.find(esc('**Will you take legal action / court case ("case करोगे?"')); k = s.find(esc('**Why did my payment bounce'), i)
if i < 0 or k < 0: BAD.append('bptp: arrest answer place')
else: s = s[:k] + esc(ARREST + '\n\n') + s[k:]
a = '  "callback_time": "<HH:MM 24h, or null>",\n'
s = R(a, a + IF('accept_ptp', '', '') .replace('[[IF accept_ptp]][[ENDIF accept_ptp]]', '[[IF accept_ptp]][[ELSE accept_ptp]]  "offered_date": "<YYYY-MM-DD or null>",\n[[ENDIF accept_ptp]]'), 2)
s = R('> In the NO-PTP schema, add `"offered_date": "<YYYY-MM-DD or null>"` to the JSON output and set `ptp_date`', '> Put the date the customer offered in `offered_date`, and set `ptp_date`', 2)
n = s.count('naming arrest, jail, a specific court date')
if not n: BAD.append('bptp: analyser arrest breach line')
s = R('naming arrest, jail, a specific court date', 'naming arrest or jail (except the approved clear no when the customer asks about it), a specific court date', n)
a = 'Convert to absolute YYYY-MM-DD before output.'
s = R(a, 'A day without a month that has gone this month → next month when that is twenty-three days away or less; a January, February or March date said in October to December → next year. ' + a, 2)
s = steps_fn(s, 'bptp'); save('bptp', s)

# ---- Pre Due
s = load('pdm'); R = lambda a, b, n: rep(s, a, b, n, 'pdm')
s = R('due date के बाद penal charges और उस पर interest लग सकता है', 'due date के बाद penal charges लग सकते हैं', 2)
s = R('callback clamped 09:00–19:00 (else null + note). Never fabricate.',
      'callback clamped 09:00–19:00 (else null + note). Dates: today is the day of the call, @((greetings.date)). आज = today; कल = +1; परसों = +2; "X दिन में / X दिन बाद" = +X; '
      'a day without a month = the next such day still to come. Always write YYYY-MM-DD. No day said ("salary आने पर", "जल्दी") → null. Never fabricate.', 2)
s = R('| Will pay themselves / already paying | Blind acknowledge → maintain-floor reminder → CONCLUSION |', '| Will pay themselves / already paying | Blind acknowledge → CONCLUSION (Paid/committed). No keep-balance reminder |', 1)
s = R('| Already paid / closed | PATH B → maintain-floor reminder → CONCLUSION |', '| Already paid / closed | PATH B → CONCLUSION (Paid/committed). No keep-balance reminder |', 1)
s = R('(`payment_action_claimed=YES`) → maintain-floor reminder → CONCLUSION.', '(`payment_action_claimed=YES`) → CONCLUSION (Paid/committed). No keep-balance reminder: this EMI is already paid.', 1)
s = R('record में अभी pending दिख रही है — update के लिए {{esc_update}}।" → maintain-floor reminder → CONCLUSION.', 'record में अभी pending दिख रही है — update के लिए {{esc_update}}।" → CONCLUSION (Paid/committed). No keep-balance reminder.', 1)
a = "- If they'll PAY NOW / soon via link → that's the payment; do NOT also tell them to keep balance for auto-debit (double payment)."
s = R(a, "- If they say they have ALREADY PAID, on this call or before it → no keep-balance line at all, in any step or close.\n" + a, 1)
s = steps_fn(s, 'pdm'); a = '- **Auto-debit query:** active — keep balance one day before as the floor.'
s = rep(s, a, a + ' If they have just paid on this call, do not ask for balance: "जी, आपने बताया कि payment हो गया है, तो इस EMI के लिए अलग से कुछ नहीं करना है।" If they say they paid before the call, no balance line either: the PATH B line about their record is the answer.', 1, 'pdm')
i = s.find('**PATH B — Already Paid / Loan Closed** (clear claim only; money-loss = PATH T; clarify garbled): '); a = '→ CONCLUSION (Paid/committed). No keep-balance reminder.'
n = s.find(a, i)
if i < 0 or n < 0 or n - i > 600: BAD.append('pdm: PATH B close')
else: s = s[:n] + esc('→ close plainly: "ठीक है @{{callee_name}} जी, आपका दिन शुभ हो। @||end_call||" Never the Paid/committed close (their record still shows pending), and no keep-balance reminder.') + s[n + len(a):]
s = rep(s, '| Already paid / closed | PATH B → CONCLUSION (Paid/committed). No keep-balance reminder |', '| Already paid / closed | PATH B, with its own plain close. No keep-balance reminder |', 1, 'pdm')
save('pdm', s)

# ---- NPA
s = load('npa'); R = lambda a, b, n: rep(s, a, b, n, 'npa')
s = R(' तब तक payment का arrangement करके रखिए।', '', 1)
# extra discount only when it beats the customer's own
X, C = '{{waiver_step_pct_number_hi}}', '{{waiver_capture_max_pct_number_hi}}'
s = R('YOU NEVER OFFER MORE THAN ' + X + '.', 'WHEN @{{discount_percent}} IS ' + X + ' OR MORE, THERE IS NO EXTRA OFFER: wherever these files say the ' + X + ' offer, you hold @{{discount_percent}} instead (File 4, 4.N, CHECK FIRST). YOU NEVER OFFER MORE THAN ' + X + '.', 1)
i = s.find('\\n\\n1 - ASK WHAT THE PROBLEM IS')
if i < 0 or s.count('\\n\\n1 - ASK WHAT THE PROBLEM IS') != 1: BAD.append('npa: 4.N place')
else: s = s[:i] + esc('\n\nCHECK FIRST, SILENTLY: IS ' + X + ' MORE THAN @{{discount_percent}}? (CRITICAL) ' + X + ' percent is a TOTAL discount, never added to what they have. If @{{discount_percent}} is ' + X + ' or more, ' + X
      + ' would give them the same or less: THERE IS NO EXTRA OFFER ON THIS CALL. Never say ' + X + ' and never call anything an extra offer. Then: 1 and 2 as below; skip 3; in 4 you hold @{{discount_percent}}, '
      + 'two or three turns, one new reason each, and never say it is not approved - it is; in 5, a number above @{{discount_percent}} and up to ' + C + ' - capture it (6); a number at or below @{{discount_percent}} - '
      + 'they already have that much, so the settlement amount is the answer; any other number - ask them once to come near @{{discount_percent}}, with one reason, and if they do not, the no-commitment close (4.8).') + s[i:]
s = rep(s, 'Offered only after the customer pushes back on the first discount.', 'This is the total discount, not an addition. Offered only after the customer pushes back, and skipped if their own discount is already this much or more.', 1, 'npa')
a = '`step_hold_turns`: rebuttal turns on the step before THE NUMBER QUESTION.'
s = R(a, a + ' When `discount_percent_stated` is {{waiver_step_pct}} or more, no step exists: `step_offered` false is correct, `step_hold_turns` counts the turns holding the stated discount, and a step offered anyway is a violation (name it in `reason`).', 1)
s = R('- COUNTER_OFFER: the customer said yes to the one extra offer of {{waiver_step_pct}} percent (their number is then {{waiver_step_pct}}, with no hold needed), or after THE STEP HOLD',
      '- COUNTER_OFFER: the customer said yes to the one extra offer of {{waiver_step_pct}} percent (their number is then {{waiver_step_pct}}, with no hold needed), or after THE STEP HOLD (the hold of the stated discount when that is {{waiver_step_pct}} or more)', 1)
i = s.find('### Second record', 1700000); j = s.find('## 12. Patterns', i)
rec = s[i:j]
if '{{waiver_step_pct}} percent, not approved yet' not in rec: BAD.append('npa: waiver sample call')
for a, b in (('चालीस', '{{wv_ex_hi}}'), ('forty', '{{wv_ex_en}}'), ('40 percent', '{{wv_ex}} percent'), ('rebuttal at 40', 'rebuttal at {{wv_ex}}'), ('₹60,000', '₹{{wv_ex_amt}},000'), (':60000', ':{{wv_ex_amt}}000'), (':40,', ':{{wv_ex}},')): rec = rec.replace(a, b)
if re.search(r'(?<!\d)40(?!\d)|60,000|60000', rec): BAD.append('npa: old figures left in waiver sample: ' + str(re.findall(r'.{30}(?<!\d)40(?!\d).{20}', rec)[:3]))
s = s[:i] + rec + s[j:]

# Recover overdue EMIs, only when settlement is offered or passed to the team (the default prompt stays as live)
OF, TM = 'stab_settlement__offer', 'stab_settlement__team'
a = 'what brings the overdue and the daily interest and charges down (File 2, MORE THAN ONE EMI).'
s = R(a, a + IF(OF, ' NEVER in a close after they have agreed to THE SETTLEMENT: paid in full it closes the account, so nothing about more than one EMI a month, or any later EMI. Wherever a close below lists THE COMMITMENT REMINDER, leave it out on such a call.'), 1)
a = '"settlement_line_said":true,"amount_paid_on_call"'
s = R(a, '"settlement_line_said":true,' + IF(OF, '"settlement_offered":true,"settlement_trigger":"asked","settlement_accepted":false,"settlement_amount_stated":20000,"settlement_date_stated":"2026-11-25",')
      + IF(TM, '"settlement_passed_to_team":true,') + '"amount_paid_on_call"', 1)
i = s.find('### Second record', 2050000); a, tail = s[:i], s[i:]
tail = tail.replace(esc('"settlement_line_said":"not_applicable","amount_paid_on_call"'), esc('"settlement_line_said":"not_applicable",' + IF(OF, '"settlement_offered":false,"settlement_trigger":"not_said","settlement_accepted":false,"settlement_amount_stated":"not_applicable","settlement_date_stated":"not_applicable",')
      + IF(TM, '"settlement_passed_to_team":"not_applicable",') + '"amount_paid_on_call"'), 1)
if tail == s[i:]: BAD.append('npa: second sample record')
s = a + tail
a = '(8); SETTLEMENT NO, '
s = R(a, '(8); [[IF ' + OF + ']]THE SETTLEMENT once (₹20,000 in one payment by 25 Nov, only if paid in full),[[ELSE ' + OF + ']][[IF ' + TM + ']]the hand-off line: passed to the team, the overdue does not stop,[[ELSE ' + TM + ']]SETTLEMENT NO,[[ENDIF ' + TM + ']][[ENDIF ' + OF + ']] ', 1)

i = s.find('## 11. Complete record (call date 17 Nov 2026'); j = s.find('### Second record', i); rec = s[i:j]
for a, b in (('"settlement_no"', '[[IF %s]]"settlement_offer"[[ELSE %s]][[IF %s]]"settlement_handoff"[[ELSE %s]]"settlement_no"[[ENDIF %s]][[ENDIF %s]]' % (OF, OF, TM, TM, TM, OF)),
             ('"concessions_offered_by_bot":["customer_figure_taken"]', '"concessions_offered_by_bot":[' + IF(OF, '"settlement_offered",') + '"customer_figure_taken"]')):
    rec = rep(rec, a, b, 1, 'npa stab sample')
s = s[:i] + rec + s[j:]
def V3(o, t, x): return f'[[IF {OF}]]{o}[[ELSE {OF}]][[IF {TM}]]{t}[[ELSE {TM}]]{x}[[ENDIF {TM}]][[ENDIF {OF}]]'
j = s.find('### Second record', i); rec = s[i:j]
for a, b in ((esc('"बीस को" (10)'), V3(esc('"इतना एक साथ नहीं हो पाएगा, दस हज़ार ही, बीस को" (10)'), esc('"बीस को" (10)'), esc('"बीस को" (10)'))),
             ('Settlement asked; plain no given.', V3('Settlement asked; offered once, not taken.', 'Settlement asked; passed to the team.', 'Settlement asked; plain no given.')),
             ('settlement request got the plain no.', V3('the settlement was offered once and not taken.', 'the settlement request was passed to the team.', 'settlement request got the plain no.'))):
    rec = rep(rec, a, b, 1, 'npa stab sample', raw=True)
s = s[:i] + rec + s[j:]

# Branch the only way to pay: nobody is sent to a closed branch
def BO(a, b=''):
    e = lambda f, x: f'[[IF {f}]]{b}[[ELSE {f}]]{x}[[ENDIF {f}]]'
    return e('pay_link', e('pay_cash_partner', e('pay_bbps', e('pay_app', IF('pay_branch', a, b)))))
def AH(hi, en, why): return ('AFTER BRANCH HOURS (CRITICAL) - CHECK THE TIME BEFORE THE OPENER. The branch is the only way to pay on this call. If it has closed for today (File 2, AFTER BRANCH HOURS), only the words of the opener that ask them to pay today at the branch are NOT spoken '
      '(everything before them is still said in full, the discount and the settlement amount included, on every kind of opener); in their place, exactly: '
      '"आज branch का time ख़त्म हो गया है, तो कल nearest {{bank_name}} branch पर जाकर ' + hi + '" In English: "The branch has closed for today, so please pay tomorrow at the nearest {{bank_name}} branch' + en + '" ' + why + ' '
      'If the branch is shut tomorrow, name its next open day instead. For the rest of this call every "आज" in an ask, an example or a fixed line about paying becomes that day, a yes is a promise for that day (4.4), and there is no payment today. '
      'IF THAT DAY IS AFTER @{{offer_date}}, THE OFFER CAN NO LONGER BE PAID: in place of the ask say, exactly: "आज branch का time ख़त्म हो गया है। अब आगे क्या हो सकता है, ये आप toll-free number पर पूछ लीजिए।" In English: "The branch has closed for today. Please ask on the toll-free number what is possible now." Then no ask, no escalation (4.12 included), no day, no time and no promise for the rest of the call, and never that the offer stands or that they can pay it at the branch: answer what they ask, then CLOSE-NOCOMMIT with only the toll-free number and the well-wish. '
      'BRANCH HOURS BEAT EVERY FIXED LINE AND EVERY FAQ, on any call ("can I pay today" gets yes only while the branch can still be reached today): never name a time when the branch is shut. When it closes before evening, "शाम तक" in any line becomes "{{branch_close_hours_hi}} तक", and "आज शाम" or "आज रात" from them is met with the branch hours and one ask for a time inside them. ')
A0 = 'A paraphrased opener can make it sound as if the matter ends by itself'
if s.count(A0) != 3: BAD.append('npa: opener places')
else:
    parts = s.split(A0); Q = AH('pay कर देते हैं?', ', okay?', 'Here you name that day yourself: the one exception to 4.4.'); W = AH('payment कर दीजिए।', '.', 'Here the branch is named before they agree: the one exception to that rule.')
    s = parts[0] + esc(BO(Q)) + A0 + parts[1] + esc(BO(Q)) + A0 + parts[2] + esc(BO(W)) + A0 + parts[3]
NOTE = BO(' (the branch is the only way to pay: once it has closed for the day, the approved after-hours words in the opener, the next open day in place of "आज", the closing time in place of "शाम तक", and a call with no ask because the offer can no longer be paid, are all correct and are none of these)')
s = R('fixed_line_altered (identity gate, opener, PATH E, PATH G, PATH I)', 'fixed_line_altered (identity gate, opener, PATH E, PATH G, PATH I)' + NOTE, 1)
s = R('fixed_line_altered, end_call_mid_payment', 'fixed_line_altered' + NOTE + ', end_call_mid_payment', 1)
s = R('Every ask is for TODAY', 'Every ask is for TODAY' + BO(' (for its next open day once the branch has closed)'), s.count('Every ask is for TODAY'))

a = 'ANY hour is fine for a payment, even at night: never refuse or move it; the TIME CHECK is only for YOUR call.'
n = s.count(esc(a))
s = R(a, BO('The branch is the only way to pay, so the time must be inside branch hours: a later time today gets one line with the hours and one ask for a time inside them, and once the branch has closed the payment is for its next open day (4.4, then CLOSE-PTP), never later today. YOUR reminder comes before the branch closes: if they give no time, or a clock time below falls at or after closing, set it one hour before closing instead.', a), n)

# a clear no on arrest (legal notices), without the words this bot may never say
a = '- "लोक अदालत क्या है?" / "वहाँ क्या होगा?":'
s = R(a, '- Asks if they will be arrested, if the police will come, or about jail. VERBATIM: "नहीं जी, ऐसा कुछ नहीं होगा। ये सिर्फ़ payment का मामला है।" A clear no, always the first words of the answer. No consequence and no push in this turn; the pending ask comes in the next one. You still never say those words yourself.\n' + a, 1)
a = 'the one ask to come near {{waiver_step_pct}} was made after a number above {{waiver_capture_max_pct}}'
s = R(a, 'the one ask to come near {{waiver_step_pct}} (or near `discount_percent_stated`, when that is more) was made after a number above {{waiver_capture_max_pct}}', 1)
s = rep(s, '      d.cw_next_hi = hi;', '      var wq = parseFloat(d.waiver_step_pct) || 25, we = wq > 10 ? [10, "दस", "ten"] : wq > 5 ? [5, "पाँच", "five"] : wq > 2 ? [2, "दो", "two"] : [1, "एक", "one"];\n      d.wv_ex = we[0]; d.wv_ex_hi = we[1]; d.wv_ex_en = we[2]; d.wv_ex_amt = 100 - we[0];\n      d.cw_next_hi = hi;', 1, 'npa', raw=True)
s = steps_fn(s, 'npa')
s = rep(s, '  // show_if: {field, equals}', '  if (typeof window !== "undefined") window.PB_JOURNEY = { steps: parseJourneySteps, issues: journeyStepIssues };\n\n  // show_if: {field, equals}', 1, 'npa', raw=True)
m = re.search(r'  var JOURNEY_SECRET = \[.*?\n  \];\n  var JOURNEY_NEGATION = [^\n]*\n', s, re.S)
if not m: BAD.append('npa: secret check')
else:
    s = s[:m.start()] + r"""  // a step may tell the customer to type a secret, never to tell, send or read it to the bot
  var J_SEC = /\b(?:upi\s*)?m?pin\b(?!\s*code)|\botp\b|\bcvv\b|\bpass(?:word|code)\b|\bcard\s*(?:ka\s+|का\s+|के\s+)?(?:no\b\.?|number|नंबर|details?)|\b(?:verification|security|secret|last)\s+code\b|\bcode\b(?=[^.।]*(?:\baaya|\baayi|आया|आई|आए|digit|अंक))|(?:\bcard|कार्ड)[^.।]*(?:(?:उसका|uska|पूरा|poora|pura|full)\s*(?:नंबर|number)|photo|फ़ोटो|फोटो|picture)|(?:photo|picture)\s+of\s+(?:your|the)[^.]*card|\bcode\b[^.]*(?:sms|\bgot\b|receiv)|(?:digit|अंक(?:ों)?)\s*(?:का\s*|ka\s*|वाला\s*)?(?:code|कोड|नंबर|number)|कोड|(?:sms|message|मैसेज)[^.।]*(?:\bcode\b|नंबर|number)|(?:\bcard|कार्ड)[^.।]*(?:digit|अंक)|\bdigits?\b[^.।]*\bcard\b|(?<![\u0900-\u097F])पिन(?![\u0900-\u097F]|\s*कोड)|ओटीपी|सीवीवी|पासवर्ड|कार्ड\s*(?:का\s*)?नंबर/i;
  var J_ENTER = /डाल|डल|भर(?:िए|िये|कर|ें|ो|ने|\s)|\benter|\btyp(?:e|ing)|\bd(?:aa|a)a?l|\bfill|\bput\b|\bbhar/i;
  var J_TELL = /बता|साझा|शेयर|\bsend\b[^.]*\bto\s+our\b|बोल|भेज|सुना|लिखवा|(?:पढ|प\u095D)|\bbata|\bbol(?:o|iye|iyega|ein|en|na|do)?\b|\bbhej|\bsuna|\bpadh|\blikhwa|\bshare|\btells?\b|\bgives?\b|\bsays?\b|\breads?\b|\bprovide|\bsend\s+(?:me|us)\b|\bsend\b[^.]*(?:\bto\s+(?:me|us)\b|photo|picture)|दिखा|\bdikha|\blet\s+(?:me|us)\s+know|\bask\b/i;
  var J_ASK = /पूछ|मा[ँं]ग(?:ि[एय]|ें|ो|ना|कर|\s*ली)|\bmaa?ng(?:iye|o|na|kar)|(?<!ना\s)चाहिए(?!\s*हो)|\bconfirm\s+(?:your|the)\b[^.]*\b(?:number|otp|pin|cvv)|(?:otp|pin|cvv|number|नंबर|ओटीपी)\s+confirm\s*(?:कर|कीजि|kar|kij)|\bchahiye(?!\s*ho)|\b(?:may|can|could)\s+(?:i|we)\s+(?:please\s+)?(?:have|get|know|see)\b|\blet\s+(?:me|us)\s+have\b|पुछ|\bp(?:u|oo)ch|\blijiye|ले\s*ल|(?:से|का)\s+[^।]*लीजिए|नोट\s*कर|\bnote\b|forward|फ़?ॉरवर्ड|whatsapp\s*(?:कर|kar)|\bcollect|\brequest\s+(?:the|your|customer)|\breply\b[^.]*\bwith\b|\be-?mail\b[^.]*\b(?:me|us|your)\b|कितन[ाी]\s*(?:है|hai)|\bkitna\s*hai|\bdictate|\bspell|\brepeat|(?<!\byou\s+(?:will\s+|may\s+|might\s+)?)\bneed\s+(?:your|the)|\btext\s+(?:me|us)|\bspeaking\b|\b(?:get|take)\b[^.]*(?:\bfrom\b|customer)|\bwhat(?:'s|\s+is|\s+was)\b|^\s*(?:the\s+|your\s+)?(?:otp|pin|cvv|password)\s*,?\s*please|क्या\s*(?:है|आया|रखा)|\bkya\s*(?:hai|aaya)|with\s+me|मुझसे|मेरे\s+साथ|\bmujhse/i;
  var J_GIVE = /(?:दीजि|दे\s*(?:द|ं)|दो(?![\u0900-\u097F])(?!\s*(?:मिनट|बार|दिन|घंट|घण्ट|second|सेकंड|minute|min\b|times?\b|option|तरीक|step|digit|अंक))|dijiye|\bde\s*d|\bdo\b)/i;
  var J_NEG = /मत(?![\u0900-\u097F])|नहीं|(?:^|\s)(?:न|ना)\s|बिना|बचें|बचिए|\bavoid\b|\bnever\b|\bdon['’]?t\b|\bnot\b|\bwithout\b|\bmat\b|\bnah?i?n?\b/i;
  var J_ONLYME = /except\s+(?:me|us)|only\s+(?:me|us|to me)|(?:सिर्फ़?|सिर्फ़|केवल|sirf)\s+(?:मुझे|हमें|mujhe|humein)|chhupa|छुपा/i;
  var J_STATE = /\b(?:when|if|once|after)\b|जब|हो\s*(?:जाए|गया|जाये|चुक)|होने|\bho\s*(?:jaa?ye|jaa?e|gaya)|\bdone\b|पूरा(?!\s*(?:नंबर|number))|success|जाए\s*तो|ने\s*के\s*बाद|आ\s*जाए|(?:मिल|आ)\s*गया/i;
  function journeySecret(step) {
    // the bank or app sending or asking for it is not the bot asking
    var t = String(step || "").replace(/भेज(?:ेगा|ेगी|ेंगे|ती|ता|ा|ी)(?![\u0900-\u097F])|पूछ(?:ेगा|ेगी|े|ता)(?![\u0900-\u097F])|\b(?:bhej|pu+ch+|poo?ch+)(?:ega|egi|enge|aa?|e)\b/gi, " ").replace(/\brequest(?:\s+(?:a|an|new|another))*\s+otp\b/gi, "OTP")
      .replace(/नम्बर/g, "नंबर").replace(/ओ\.?\s?टी\.?\s?पी(?![\u0900-\u097F])|\bO[. ]T[. ]P\b\.?|\bOTPs\b/gi, "OTP").replace(/सी\s?वी\s?वी/g, "CVV").replace(/एम\s?पिन/g, "PIN")
      .replace(/मा[ँं]ग(?:ेगा|ेगी|ेंगे|े|ता|ती)(?![\u0900-\u097F])|\bwill\s+ask\s+(?:you\s+)?for\b|(?<=के\s+लिए\s[^,।]*)चाहिए|(?:साझा|शेयर)\s+कर(?:ेगा|ेगी|ेंगे|ता|ती)(?![\u0900-\u097F])|बता\s+रह[ाीे](?=\s+ह)/gi, " ")
      .replace(/पिन\s*कोड|\bpin\s*code\b|\bQR\s*(?:code|कोड)/gi, " ")
      .replace(/(?:\b(?:reference|ref|loan|toll[- ]?free|transaction|utr|phone|mobile|helpline|customer\s+care)|लोन|रेफरेंस|मोबाइल|फ़ोन|फोन)\s*(?:no\b\.?|number|नंबर)/gi, " ")
      .replace(/(?:\b(?:otp|pin|card\s+number)|ओटीपी|पिन)\s+(?:वाला\s+|wala\s+)?(?:page|screen|पेज|स्क्रीन)(?![\w\u0900-\u097F])(?!\s*(?:par|pe|me|mein|पर|पे|में)(?![\w\u0900-\u097F]))/gi, " "), seen = false, typed = false;
    if (!J_SEC.test(t)) return false;
    if (J_ONLYME.test(t) && (J_TELL.test(t) || J_ASK.test(t))) return true;
    var P = t.split(/[,।.;!?\n]|\sऔर\s|\sफिर\s|\saur\s|\sphir\s|\band\b|\bthen\b/i);
    if (!P.some(function (c) { return J_SEC.test(c); })) P = [t];
    return P.some(function (c) {
      var S = J_SEC.exec(c), T = J_TELL.exec(c), E = J_ENTER.exec(c);
      if (J_NEG.test(c)) { if (S) { seen = false; typed = true; } return false; }
      if (S) {
        seen = true; typed = !!E;
        if (/^\s*(?:tell|let)\s+(?:me|us)(?:\s+know)?\s+(?:when|if|once|after)\b/i.test(c)) { typed = true; return false; }
        if (/^\s*(?:after|once)\b/i.test(c) && E && T && T.index > S.index && !/what\s+it\s+(?:is|was)|\bthe\s+(?:otp|pin|code)\b[^.]*$/i.test(c.slice(T.index))) { typed = true; return false; }
        if (J_ASK.test(c) && !(E && /दबा|dab/i.test(c))) return true;
        if (T) {
          if (T.index < S.index) return !(E && E.index > S.index);
          return !(E && E.index > S.index && E.index < T.index) && !(J_STATE.test(c.slice(S.index, T.index + 1)) && !/मुझे|mujhe/i.test(c));
        }
        return !E && J_GIVE.test(c.slice(S.index));
      }
      if (!seen) return false;
      if (T && (/(?:^|\s)(?:भी|bhi)\s|what\s+it|send\s+it\s+to|\b(?:share|tell|give|read)\s+(?:it|that)\b|\bthe\s+same\b|बताते|batate|(?:पढ|प\u095D)|padh|सुना|suna/i.test(c))) return true;
      if (typed) return false;
      return (!!T && !J_STATE.test(c)) || J_ASK.test(c);
    });
  }
""" + s[m.end():]
    s = rep(s, 'if (JOURNEY_SECRET.some(function (re) { return re.test(step); }) && !JOURNEY_NEGATION.test(step)) out.push("secret");', 'if (journeySecret(step)) out.push("secret");', 1, 'npa', raw=True)
save('npa', s)

# ---- Recover overdue EMIs: the two live lines the user decided to change on 2026-12-24.
# 1. "बोलिये" is not proof of identity (same words as the other bots). 2. The EMI table covers every number of days.
s = load('npa'); R = lambda a, b, n=1: rep(s, a, b, n, 'npa two live lines')
s = R('Counts as identity: हाँ, जी, हाँ जी, yes, बोलिये, मैं हूँ, speaking, or their own name',
      'Counts as identity: हाँ, जी, हाँ जी, yes, मैं हूँ, बोल रहा / रही हूँ, speaking, or their own name')
s = R('Not identity: a हाँ to another question, silence, sarcasm, or talk about the borrower in the third person. On a clear yes, identity_confirmed = YES, and OFFER FULL comes in the same turn.',
      'Not identity: any form of बोलिये, बोलो, बताइये, बताओ, tell me or go ahead, alone or after हाँ, जी or yes (हाँ बोलिये, जी बताइये), unless they also say it is them (मैं हूँ, बोल रहा / रही हूँ, speaking); a हाँ to another question, silence, sarcasm, or talk about the borrower in the third person. '
      'After बोलिये or the like, ask the identity question once more, on its own, and wait. The same kind of answer again: CLOSE_NOCONFIRM. Silence: CLOSE_NORESPONSE. Anything else: 1.2, 1.3 or 1.4. '
      'On a clear yes, identity_confirmed = YES, and OFFER FULL comes in the same turn, or THE ACCOUNT CHECK (File 2, THE EMI COUNTS) when that applies.')
s = R('`f2_identity_confirmed`: explicit yes from the person to the identity question; a relationship,',
      '`f2_identity_confirmed`: explicit yes from the person to the identity question; any form of "बोलिये", "बोलो", "बताइये", "बताओ", "tell me" or "go ahead", even after हाँ, जी or yes (unless they also say it is them: मैं हूँ, बोल रहा / रही हूँ, speaking), a relationship,')
def rows(off):
    return ''.join(f'\ndays overdue {91 + 30 * i} to {120 + 30 * i}: pending {4 + i}, minimum {max(1, 4 + i - off)}' for i in range(11, 21))
for off, m in ((2, 12), (4, 10), (3, 11)):
    a = f'days overdue 391 to 420: pending 14, minimum {m}'
    s = R(a, a + rows(off))
s = R('Worked example: today\'s number is 110 and days_to_last is 22.',
      'Above 720 days: every further thirty days, or part of them, adds one to both numbers of the last row, so 721 to 750 is one more than 691 to 720.\n\n'
      'THE ACCOUNT CHECK. If the number on the line above is below 91, blank, or not a number, the table does not cover this account. You work out no count and no minimum, and OFFER FULL is not said. '
      'After a clear yes to the identity question, say in one turn that customer care has the full details of this account, then the CUSTOMER CARE NUMBER with its hours, even though they have not asked for it. '
      'No amount, no number of EMIs, no last payment day, no charges, no ask to pay, no FIELD, LEGAL or CREDIT. This turn ends after the number, with no question, and you wait once. '
      'THE ACCOUNT CHECK then replaces THE CALL ORDER for the whole call and wins over [[IF pay_link]]PAY NOW, [[ENDIF pay_link]][[IF stab_settlement__offer]]THE SETTLEMENT, [[ENDIF stab_settlement__offer]]PATH SETTLEMENT, PATH ENDING, PATH PAID, THE BRIDGE and every answer in these files that gives an amount, a count, a date, a consequence or a way to pay: the answer to all of them is that customer care has it. No link is sent and no payment is taken. '
      'The number is said again only if they ask. In PATH CARE say only the CARE turn, then this check, or the goodbye if the number was already given. A request for no more calls: CLOSE_DNC at once, with nothing about the overdue. PATH E, a wrong number, a third party, a request for a callback or for a person work as always. '
      'On ठीक है, silence, or nothing more to ask: a few words of goodbye, then @||end_call||. HUMAN_ESCALATION. '
      'It sounds like: आपके account की पूरी जानकारी हमारे customer care से मिल जाएगी। उनका number है, {{toll_free_spoken_digits_hi_groups}} [ये number कब चालू रहता है]।\n\n'
      'Worked example: today\'s number is 110 and days_to_last is 22.')
s = R('On a clear yes, OFFER FULL comes in the same turn.\n\nStep 2,', 'On a clear yes, OFFER FULL comes in the same turn, or THE ACCOUNT CHECK (THE EMI COUNTS) when the table does not cover this account.\n\nStep 2,')
s = R('CUSTOMER CARE NUMBER, only when the customer asks for a number, spoken digit by digit', 'CUSTOMER CARE NUMBER, only when the customer asks for a number or in THE ACCOUNT CHECK, spoken digit by digit')
s = R('`pending_emi_count_stated` (from OFFER FULL);', '`pending_emi_count_stated` (from OFFER FULL; when the bot only gave the customer care number (THE ACCOUNT CHECK), `not_discussed`);')
s = R('ACCOUNT_ISSUE: no offered channel works and they want another way.', 'ACCOUNT_ISSUE: no offered channel works and they want another way; or THE ACCOUNT CHECK (below) with nothing else decided.')
s = R('**Commitment calls** = PTP, FPTP[[IF pay_branch]], BRANCH_PAYMENT[[ENDIF pay_branch]][[IF pay_field_pickup]], CASH_PICKUP',
      '**THE ACCOUNT CHECK.** When the days overdue on an account are below 91 or missing, the bot must state no amount and no EMI count, ask for no payment, and only give the customer care number after identity. You do not receive the days overdue, so go by what was said: after a confirmed identity the agent stated no amount, asked for no payment and gave the customer care number unasked. '
      'Then the missing OFFER FULL, payment ask and later steps are correct: `call_order_violation` false for them, no `bot_violations` for these omissions only (any other violation is listed as usual), `settlement_line_said` false is not a violation, `missed_signal_turn` `not_applicable`. If nothing else in the tiers matches → ACCOUNT_ISSUE, `disposition_reason` other, `disposition_reason_other_text` "account_check_confirm_dpd", `bot_disposition` HUMAN_ESCALATION, `close_type` CLOSE_HUMAN, `asked_for_human` false. Always write "account check: confirm the days overdue" in `reason`, whatever the disposition: a person must compare these calls with the account.\n\n'
      '**Commitment calls** = PTP, FPTP[[IF pay_branch]], BRANCH_PAYMENT[[ENDIF pay_branch]][[IF pay_field_pickup]], CASH_PICKUP')
s = R('The only turns that do not end in a question: a close, a hold', 'The only turns that do not end in a question: a close, THE ACCOUNT CHECK, a hold')
s = R('agent turns repeating an earlier fact, push, rung, question shape or opener (not requested repeats,', 'agent turns repeating an earlier fact, push, rung, question shape or opener (not the one identity question asked again, requested repeats,')
save('npa', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes, sixth round: ok')
