#!/usr/bin/env python3
"""Fifth round after the fourth independent recheck (2026-12-23). Runs after regress_fixes4.py. Every replacement is count-checked."""
import json, os, sys
ENG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine')
esc = lambda s: json.dumps(s, ensure_ascii=False)[1:-1]
BAD = []
def load(w): return open(os.path.join(ENG, w + '.js'), encoding='utf-8').read()
def save(w, s): open(os.path.join(ENG, w + '.js'), 'w', encoding='utf-8').write(s)
def rep(s, a, b, n, who):
    a, b = esc(a), esc(b); c = s.count(a)
    if c != n: BAD.append(f'{who}: {c}x, expected {n}: {a[:120]}')
    return s.replace(a, b)
IF = lambda f, a, b='': f'[[IF {f}]]{a}[[ELSE {f}]]{b}[[ENDIF {f}]]' if b else f'[[IF {f}]]{a}[[ENDIF {f}]]'

# Post Due: with a failed link the joining word after "उससे" goes too
s = load('up'); R = lambda a, b, n: rep(s, a, b, n, 'up')
a = 'every word about the link, "उससे" included)'
if not s.count(esc(a)): BAD.append('up: failed-link note missing')
s = R(a, 'every word about the link, "उससे" and the "या" or comma after it included)', s.count(esc(a)))
save('up', s)

# Broken Promise: pay_now is the full amount for every client; a denied promise followed by an offer is an offer
s = load('bptp'); R = lambda a, b, n: rep(s, a, b, n, 'bptp')
s = R('[[IF partial_salvage]] for the FULL amount[[ENDIF partial_salvage]]', ' for the FULL amount', 4)
s = R('[[IF partial_salvage]] the FULL amount[[ENDIF partial_salvage]]', ' the FULL amount', 8)
s = R('(a flat refusal, a denied promise or no commitment at all is NOT this row: use the rows below)', '(also when they first denied the earlier promise; a flat refusal or no commitment at all is NOT this row: use the rows below)', 2)
s = R('set `disposition` to the payment/PTP code and keep', 'set `disposition` to ' + IF('accept_ptp', 'the payment/PTP code', '`pay_now` for the full amount today' + IF('partial_salvage', ', `emi_partial` for a part today') + ' or `deferred_link_sent` for a later day') + ' and keep', 2)
a = 'every word about the link, "उससे" included)'
if not s.count(esc(a)): BAD.append('bptp: failed-link note missing')
s = R(a, 'every word about the link, "उससे" and the "या" or comma after it included)', s.count(esc(a)))
save('bptp', s)

# NPA
s = load('npa'); R = lambda a, b, n: rep(s, a, b, n, 'npa')
s = R('CAN BE SPLIT: truthfully, yes - the [[IF payment_page__amount_box]]link[[ELSE payment_page__amount_box]]page[[ENDIF payment_page__amount_box]] takes any amount - but', 'CAN BE SPLIT: truthfully, yes' + IF('pay_link', ' - the [[IF payment_page__amount_box]]link[[ELSE payment_page__amount_box]]page[[ENDIF payment_page__amount_box]] takes any amount') + ' - but', 1)
s = R('Not said when the minimum is the whole overdue.', 'Not said when the minimum is the whole overdue' + IF('min_offset__4', ', or when days overdue on the last payment day fall in 91 to 120 (the minimum is the same next month)') + '.', 1)
s = R('close_commitment ↔ a commitment call;', 'close_commitment ↔ a commitment call' + ', or PATH A with a part paid and a date given for the rest' + IF('part_payment', '', ' (write that date in `next_call_context`)') + ';', 1)
s = R('close_team_check ↔ PATH A or PATH B.', 'close_team_check ↔ PATH A or PATH B' + ' (PATH A with a date for the rest closes with close_commitment)' + '.', 1)
s = R('true if a step was skipped or out of order', 'true if a step was skipped or out of order' + IF('min_offset__4', ' (NEXT MONTH left out for 91 to 120 days overdue is not a skip)'), 1)
# extra-discount bot only: it never asks for a part
i = s.rfind('ON THIS BOT YOU NEVER OFFER OR ASK FOR A PART'); i = s.rfind(esc("THIS CALL'S JOB - A PAYMENT, COMMITTED TODAY (CRITICAL)"), 0, s.rfind('whatever part of it they can pay today'))
head, tail = s[:i], s[i:]
tail = rep(tail, 'the full settlement amount TODAY - and if that is beyond them today, after both holds, whatever part of it they can pay today, with the rest on a date by @{{offer_date}}.', 'the full settlement amount TODAY, in one payment; you never ask for a part of it.', 1, 'npa waiver')
tail = rep(tail, 'the ask stays the full settlement amount today until both holds are done (File 5).', 'the ask stays the full settlement amount today (File 5).', 1, 'npa waiver')
s = head + tail
save('npa', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes, fifth round: ok')
