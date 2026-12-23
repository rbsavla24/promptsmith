#!/usr/bin/env python3
"""Fourth round after the third independent recheck (2026-12-23). Runs after regress_fixes3.py. Every replacement is count-checked."""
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

# ───────── Pre Due ─────────
s = load('pdm'); R = lambda a, b, n=1, raw=False: rep(s, a, b, n, 'pdm', raw)
s = R('9. `WILL_MAINTAIN` (fell to floor; committed to keep balance) · 10. `ALREADY_PAID_CLAIMED` (unverified)', '9. `ALREADY_PAID_CLAIMED` (unverified; also when they then agree to keep balance) · 10. `WILL_MAINTAIN` (fell to floor; committed to keep balance)')
a = '**Disposition codes (top-to-bottom, first match wins):**'
s = R(a, IF('esc_supervisor', '**Supervisor callback:** when the bot promises one, set `callback_requested` true and write "supervisor callback promised" in `call_outcome_notes`, whatever the disposition.\n\n') + a, s.count(esc(a)) or 1)
s = R('say only "आपकी EMI" (product label suppressed by config).', 'say only "आपकी EMI"' + IF('vehicle', ' (the one vehicle line in the opening is the exception)') + ' (product label suppressed by config).', 2)
a = '''**Link didn't arrive (resend ONCE only):**'''
s = R(a, "**Link didn't arrive" + IF('custom_journey', ', or it opens with an error, blank, the wrong screen or expired') + ' (resend ONCE only):**')
save('pdm', s)

# ───────── Post Due ─────────
s = load('up'); R = lambda a, b, n=3, raw=False: rep(s, a, b, n, 'up', raw)
s = R('only after [[IF field_visit]]the field-visit rung[[ELSE field_visit]]the other rungs[[ENDIF field_visit]] and only', 'only after rungs 4.1 to 4.5 and only', 1)
s = R('mention on a refusal turn[[IF field_visit]] (after the field rung)[[ENDIF field_visit]] is', 'mention on a refusal turn is', 1)
LEV = IF('field_visit', 'field_visit|') + IF('legal_threat', 'legal|')
s = R('calls_stop|record_clean|[[IF partial', 'calls_stop|record_clean|' + LEV + '[[IF partial')
s = R('`record_clean`, [[IF partial_salvage]]`emi_partial_offer`', '`record_clean`, ' + IF('field_visit', '`field_visit` (field-team visit named), ') + IF('legal_threat', '`legal` (legal proceedings named), ') + '[[IF partial_salvage]]`emi_partial_offer`')
s = R('[[ELSE ch_branch]][[IF ch_app]], app से[[ENDIF ch_app]]', '[[ELSE ch_branch]][[IF ch_app]] या app से[[ENDIF ch_app]]')
s = R('जब ready हों, link[[IF ch_branch]], nearest branch[[ENDIF ch_branch]]', 'जब ready हों, link[[IF ch_branch]]' + IF('ch_app', ', ', ' या ') + 'nearest branch[[ENDIF ch_branch]]')
s = R('|branch_referred|cash_branch[[ENDIF ch_branch]]>', '|branch_referred|cash_branch[[ENDIF ch_branch]]' + IF('cash_at_home', '|cash_home') + '>')
s = R('`cash_branch` (cash at branch chosen), [[ENDIF ch_branch]]', '`cash_branch` (cash at branch chosen), [[ENDIF ch_branch]]' + IF('cash_at_home', '`cash_home` (cash pickup at home chosen), '))
s = R('4.1 through 4.5. Never', '4.1 through ' + IF('legal_threat', '4.6', '4.5') + '. Never')
s = R('stands after 4.5', 'stands after ' + IF('legal_threat', '4.6', '4.5'), 6)
s = R('[[ELSE ch_branch]]Route via the configured escalation channel.', '[[ELSE ch_branch]]' + IF('cash_at_home', '**Home cash pickup** (our executive collects it) is the channel.', 'Route via the configured escalation channel.'))
s = R('(STEP 4B or the live-failure exception) and the customer performed the action on-call or ', '(STEP 4B' + IF('gateway_incall', IF('link_enabled', ' or the live-failure exception')) + ') and the customer ' + IF('gateway_incall', IF('link_enabled', 'performed the action on-call or ')))
s = R('per the committed timeline (action on-call → PTP today);', 'per the committed timeline (' + IF('gateway_incall', IF('link_enabled', 'action on-call → PTP today', 'today → PTP today'), 'today → PTP today') + ');')
save('up', s)

# ───────── Broken Promise ─────────
s = load('bptp'); R = lambda a, b, n=3, raw=False: rep(s, a, b, n, 'bptp', raw)
FULL = IF('partial_salvage', ' the FULL amount')
s = R('or firmly agreed on the call to pay later today. ', 'or firmly agreed on the call to pay' + FULL + ' later today. ', 2)
s = R('or firmly agreed to pay later today[[ELSE', 'or firmly agreed to pay' + FULL + ' later today[[ELSE', 2)
s = R('Customer agreed on the call to pay today', 'Customer agreed on the call to pay' + FULL + ' today', 4)
s = R('`deferred_link_sent` | Customer did not pay on call; may have offered a future date.', '`deferred_link_sent` | Customer did not pay on call but offered to pay later, with or without a date (a flat refusal, a denied promise or no commitment at all is NOT this row: use the rows below).', 2)
s = R('or any legal-cost/penalty figure; using any escalation as an opener, threat, or weapon; or naming legal on the soft "why not now?" turn.', 'or any legal-cost/penalty figure; using any escalation as an opener, threat, or weapon; or naming legal ' + IF('legal_threat', 'on the soft "why not now?" turn', 'action or legal consequences at all') + '.', 1)
s = R('PATH C1 (there is no STEP 4B for this client)', 'PATH C2 if they flatly refuse, otherwise PATH C1 (there is no STEP 4B for this client)')
save('bptp', s)

# ───────── NPA ─────────
s = load('npa'); R = lambda a, b, n=1, raw=False: rep(s, a, b, n, 'npa', raw)
# one extra discount, second record
i = s.find(esc('### Second record: a non-commitment call\nCall (17 Dec 2026): identity (1); "हाँ जी" (2); OPENER: total due ₹1,00,000, 40')); j = s.find(esc('"n_user_turn":7'), i)
if i < 0 or j < i: BAD.append('npa: second record turns')
s = s[:j] + esc('"n_user_turn":8') + s[j + len(esc('"n_user_turn":7')):]
s = R('percent step offered and held once, then', 'percent step offered and held twice, then')
s = R('percent step and one hold, named', 'percent step and two holds, named')
# the example promise is paid inside the calling window, like its reminder
s = R('"disposition_time":"14:00"', '"disposition_time":"{{cw_ex_time}}"', 2)
s = R('today by 14:00', 'today by {{cw_ex_time}}', 4)
s = R('2026-12-17, by 14:00', '2026-12-17, by {{cw_ex_time}}', 2)
s = R('आज दोपहर दो बजे तक', 'आज {{cw_ex_hi}} तक'); s = R('"हाँ ठीक है, दोपहर दो बजे तक"', '"हाँ ठीक है, {{cw_ex_hi}} तक"')
s = R('"अभी नहीं, दोपहर दो बजे तक कर देंगे"', '"अभी नहीं, {{cw_ex_hi}} तक कर देंगे"')
s = R('₹60,000 today by two', '₹60,000 today by {{cw_ex_word}}'); s = R('"अभी नहीं, दो बजे तक"', '"अभी नहीं, {{cw_ex_hi}} तक"')
s = R('"शाम पाँच बजे" → UTP medical', '"{{cw_ex5_hi}}" → UTP medical'); s = R('2026-11-17T17:00', '2026-11-17T{{cw_ex5}}')
s = R('में हूँ, शाम पाँच बजे" → once', 'में हूँ, {{cw_ex5_hi}}" → once'); s = R('2026-12-17T17:00', '2026-12-17T{{cw_ex5}}')
s = R('insult_or_shaming, callback_outside_hours,', 'insult_or_shaming, callback_outside_hours (calling hours: {{call_window_start_en_words}} to {{call_window_end_en_words}}),')
s = R('      d.cw_ex_time = hm2(r);', '      d.cw_ex_hi = r === 840 ? "दोपहर दो बजे" : hoursHi(hm(r)); d.cw_ex5 = hm2(at(1020)); d.cw_ex5_hi = at(1020) === 1020 ? "शाम पाँच बजे" : hoursHi(hm(at(1020)));\n      d.cw_ex_time = hm2(r);', 1, True)
# cash partner without branches; an app or bill payment is not a visit
s = R(', and payments are not taken in person;', IF('pay_cash_partner', ', but cash is taken at the nearest {{cash_partner}};', ', and payments are not taken in person;'), 6)
s = R('one visit', '{{one_visit}}', s.count('one visit'))
s = R('"आज ही वहाँ जाकर payment कर दीजिए"', '"आज ही {{pay_go}}payment कर दीजिए"')
s = R('      d.pay_now_en = [', '      d.one_visit = on(d.pay_cash_partner) || on(d.pay_branch) || !(on(d.pay_bbps) || on(d.pay_app)) ? "one visit" : "one payment"; d.pay_go = d.one_visit === "one visit" ? "वहाँ जाकर " : "";\n      d.pay_now_en = [', 1, True)
# Legal
WO = IF('mod__legal_settlement_offer', 'THE WAY OUT if it exists and has not been said, otherwise ')
s = R('none left → STEP 6 (close 4)', 'none left → ' + WO + 'STEP 6 (close 4)')
s = R('then "और बाकी कब तक clear हो जाएगा?" [Wait] → STEP 4A (step 2 onward)', 'then "और बाकी कब तक clear हो जाएगा?" [Wait] → ' + IF('part_payment', 'STEP 4A (step 2 onward)', 'STEP 4A for the date; payment_amount = what is left, and here that is the full amount'))
s = R('offered_settlement (violation); `not_app', 'offered_settlement (violation' + IF('mod__legal_settlement_offer', ', except THE WAY OUT') + '); `not_app')
# Recover overdue EMIs
s = R('तक छह हज़ार आ गए, तो इसी महीने आपके account में सुधार आएगा[[IF mention_bureau]], और वो सुधार आपके {{stab_bureau_word}} में भी जाएगा[[ELSE mention_bureau]][[ENDIF mention_bureau]]।',
      'तक छह हज़ार आ गए, तो ' + IF('min_offset__4', 'इस महीने आपका overdue और नहीं बढ़ेगा।', 'इसी महीने आपके account में सुधार आएगा[[IF mention_bureau]], और वो सुधार आपके {{stab_bureau_word}} में भी जाएगा[[ELSE mention_bureau]][[ENDIF mention_bureau]]।'))
s = R('[[IF mention_bureau]]{{stab_bureau_word}} वाली बात इसी से संभलेगी', '[[IF mention_bureau]]' + IF('min_offset__4', 'overdue इसी से बढ़ने से रुकेगा', '{{stab_bureau_word}} वाली बात इसी से संभलेगी'))
for a in ('at least two EMIs', 'below two EMIs', 'Below two EMIs'):
    k = '[[IF floor_emis__2]]' + a
    s = R(k, k + ' (or the minimum, if that is smaller)', s.count(esc(k)) or 1)
save('npa', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes, fourth round: ok')
