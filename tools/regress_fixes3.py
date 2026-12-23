#!/usr/bin/env python3
"""Third round after the second independent recheck (2026-12-23). Runs after regress_fixes2.py. Every replacement is count-checked."""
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

# ───────── Pre Due: the due amount IS one EMI, so "at least one EMI" is the full amount ─────────
s = load('pdm')
s = rep(s, "c.partial_salvage=pm!=='none';", "c.partial_salvage=pm==='any';", 1, 'pdm', True)
save('pdm', s)

# ───────── Post Due, Broken Promise ─────────
for w in ('up', 'bptp'):
    s = load(w); R = lambda a, b, n=3, raw=False: rep(s, a, b, n, w, raw)
    s = R('"N दिन बाद" = one day more than N. Compare', '"N दिन बाद" = N days from today. Compare')
    s = R('[[ELSE ch_branch]]{{cash_fallback}}[[ENDIF ch_branch]][[ENDIF ch_app]] हो जाने पर', '[[ELSE ch_branch]]' + IF('cash_at_home', 'हमारे executive आपके घर आकर cash collect कर सकते हैं।', '{{cash_fallback}}') + '[[ENDIF ch_branch]][[ENDIF ch_app]] हो जाने पर')
    s = R('Please pay at your nearest branch today.[[ELSE ch_branch]]{{cash_fallback}}[[ENDIF ch_branch]]', 'Please pay at your nearest branch today.[[ELSE ch_branch]]' + IF('cash_at_home', 'Our executive can collect the cash from your home.', '{{cash_fallback}}') + '[[ENDIF ch_branch]]')
    s = R('they pay in cash: do not send the link; give the branch hours if the branch is the way, then STEP 5', 'they pay in cash: ' + IF('link_enabled', 'do not send the link; ') + IF('ch_branch', 'give the branch hours if the branch is the way, ') + 'then STEP 5')
    L = '4.6' if w == 'up' else '4.5-legal'
    s = R('every applicable rung — 4.1, 4.3, 4.4, 4.5[[IF partial_salvage]]', f'every applicable rung — 4.1, 4.3, 4.4, 4.5' + IF('legal_threat', f', {L} if they kept refusing') + '[[IF partial_salvage]]')
    s = R('4.1–4.5 fail', '4.1–4.5' + IF('legal_threat', f' (and {L})') + ' fail')
    s = R('  if(c.link_channel==="BOTH") d.link_channel="WhatsApp और SMS";', '  if(c.link_channel==="BOTH") d.link_channel="WhatsApp और SMS";\n  d.link_channel_en=c.link_channel==="BOTH"?"WhatsApp and SMS":d.link_channel;', 1, True)
    if w == 'up':
        s = R('[[ELSE ch_branch]]via our customer care[[ENDIF ch_branch]]', '[[ELSE ch_branch]]' + IF('cash_at_home', 'in cash, our executive can collect it from your home', 'via our customer care') + '[[ENDIF ch_branch]]')
        s = R('[[ELSE ch_branch]]customer care[[ENDIF ch_branch]]', '[[ELSE ch_branch]]' + IF('cash_at_home', 'घर पर cash pickup', 'customer care') + '[[ENDIF ch_branch]]', 6)
        s = R('[[ELSE ch_app]]हमारे customer care[[ENDIF ch_app]]', '[[ELSE ch_app]]' + IF('cash_at_home', 'घर पर cash pickup', 'हमारे customer care') + '[[ENDIF ch_app]]', 6)
        for a in ("I'll send a link to your {{link_channel}} right now", 'A link will reach your {{link_channel}} right after', 'sent to their {{link_channel}} during', 'reaches their {{link_channel}} right after', '(1) **{{link_channel}} payment link**', 'sends the {{link_channel}} payment link', 'on-call** ({{link_channel}})', 'after the call** ({{link_channel}})', '{{link_channel}} link (primary', 'digits of the {{link_channel}}/phone'):
            s = R(a, a.replace('{{link_channel}}', '{{link_channel_en}}'))
        s = R('"जी, दो मिनट का ही काम है — आज ही कर लेते हैं?"', '"जी, ' + IF('ch_app', 'दो मिनट का ही काम है', IF('link_enabled', 'दो मिनट का ही काम है', 'जितनी जल्दी हो जाए उतना अच्छा है')) + ' — आज ही कर लेते हैं?"')
        s = R('EMI-partial salvage in STEP 4B', IF('partial_any', 'part-payment', 'EMI-partial') + ' salvage in STEP 4B')
        s = R('FULL amount — link/app opened', 'FULL amount — link' + IF('ch_app', '/app') + ' opened')
        s = R('only after any field-visit rung and only', 'only after ' + IF('field_visit', 'the field-visit rung', 'the other rungs') + ' and only', 1)
        s = R('{{esc_dispute}}। वहाँ details verify होंगी और dispute properly resolve होगा।', '{{esc_dispute_line}}')
        s = R('  d.esc_dispute = escBoth("please nearest branch में जाइये","toll-free number {{support_number_spoken_hi}} पे call करें","please रुकिए — "+supHi);',
              '  d.esc_dispute_line = (eb||et) ? escBoth("please nearest branch में जाइये","toll-free number {{support_number_spoken_hi}} पे call करें",supHi)+"। वहाँ details verify होंगी और dispute properly resolve होगा।" : supHi+"। वो details verify करके dispute resolve करवा देंगे।";', 1, True)
    else:
        for a in ('sent to their {{link_channel}} during', 'reaches their {{link_channel}} right after', 'payment link to your {{link_channel}} right after'):
            s = R(a, a.replace('{{link_channel}}', '{{link_channel_en}}'))
        s = R('"X दिन बाद"→+X counted as after (one day beyond "within X").', '"X दिन बाद"→+X.', 2)
        s = R('[[ELSE link_enabled]]**"अभी नहीं / बाद में करूँगा":** "जी, दो मिनट का ही काम है — आज ही कर लेते हैं?"', '[[ELSE link_enabled]]**"अभी नहीं / बाद में करूँगा":** "जी, ' + IF('ch_app', 'दो मिनट का ही काम है', 'जितनी जल्दी हो जाए उतना अच्छा है') + ' — आज ही कर लेते हैं?"')
        s = R('[[IF field_visit]]the field-visit consequence has[[ELSE field_visit]]the other consequences have[[ENDIF field_visit]] already landed', 'the other consequence rungs have already landed', 1)
        s = R('    d.ch_bx_objective=oi.map(', '    if(!oi.length&&c.cash_at_home) oi.push("**Home cash pickup** (our executive collects it from the customer\'s home).");\n    d.ch_bx_objective=oi.map(', 1, True)
        s = R('aAp?"app":null].filter(Boolean).join(" / ");', 'aAp?"app":null,!_lo&&!aBr&&!aAp&&c.cash_at_home?"home cash pickup":null].filter(Boolean).join(" / ");', 1, True)
        a = 'Customer completed the payment action on the call'
        s = R(a, a + IF('partial_salvage', ' for the FULL amount'), s.count(esc(a)) or 1)
    save(w, s)

# ───────── NPA ─────────
s = load('npa'); R = lambda a, b, n=1, raw=False: rep(s, a, b, n, 'npa', raw)
AD = 'language_switch__auto_detect'
# one extra discount: every discount pushback runs the same order
s = R('Their number - File 4, 4.N: ask it, work it down, and only then the central-team capture line.', 'THE HAGGLE - File 4, 4.N, in its order: the problem question, the rebuttals, the {{waiver_step_pct}} percent step, their number last; only then the central-team capture line.')
s = R('A bigger discount is answered by asking their number (File 4, 4.N), not by refusing.', 'A bigger discount is answered by THE HAGGLE (File 4, 4.N, their number last), not by refusing.')
s = R('a pushback on the discount is their number (4.N)', 'a pushback on the discount is THE HAGGLE (4.N)')
s = R('a demand for more discount gets their number asked and worked down, and goes', 'a demand for more discount goes through THE HAGGLE, with their number asked last and worked down, and goes', 2)
s = R('If what is really behind it is the amount, their number (4.N).', 'If what is really behind it is the amount, THE HAGGLE (4.N).', s.count(esc('If what is really behind it is the amount, their number (4.N).')) or 1)
s = R('points, years, or "CIBIL"', 'points, years, or any bureau name other than "{{bureau_word}}"')
a = ' जी। बस इतना बताइए, ये amount ही ज़्यादा लग रहा है, या अभी पैसे हाथ में नहीं हैं?"\n\nTHE FIRST REBUTTAL, with THE COST CARD'
s = R(a, a.replace('अभी पैसे हाथ में नहीं हैं', 'अभी payment करने में दिक्कत है'))
# the link goes where the setting says
s = R('आपके WhatsApp और SMS पे [[IF agent', 'आपके {{link_channels_hi_and}} पे [[IF agent')
s = R('सही WhatsApp और SMS number', 'सही {{link_channels_hi_and}} number', 4)
s = R('"SMS या WhatsApp पर {{bank_name}}', '"{{link_channels_hi_and}} पर {{bank_name}}')
s = R('on SMS or WhatsApp.', 'on {{link_channels}}.')
# worked records
s = R('"offer_date_said_in_full":true', '"offer_date_said_in_full":' + IF('payment_structure__two_shot', '"not_applicable"', 'true'), 2)
s = R('Reminder call set for 14:00', 'Reminder call set for {{cw_ex_time}}', 2)
s = R('कितने तक कर सकते हो?', 'कितने तक हो पाएगा?')
# one extra discount, second record: two holding turns, as the bot is told; later turns move by two
i = s.find(esc('### Second record: a non-commitment call\nCall (17 Dec 2026): identity (1); "हाँ जी" (2); OPENER: total due ₹1,00,000, 40')); j = s.find(esc('"next_call_context"'), i)
if i < 0 or j < i: BAD.append('npa: second record')
rec = s[i:j]
def RR(a, b):
    global rec
    if rec.count(esc(a)) != 1: BAD.append(f'npa record: {rec.count(esc(a))}x {a[:60]}')
    rec = rec.replace(esc(a), esc(b))
RR('rarely given (9); "नहीं" (10); THE NUMBER', 'rarely given (9); "नहीं" (10); THE STEP HOLD again, a new angle (11); "नहीं, कम है" (12); THE NUMBER')
RR('हो पाएगा?" (11);', 'हो पाएगा?" (13);'); RR('तो देख लेंगे" (12);', 'तो देख लेंगे" (14);'); RR('will contact them (13); "ठीक है" (14);', 'will contact them (15); "ठीक है" (16);'); RR('well-wish (15).', 'well-wish (17).')
RR('"disposition_turn":12', '"disposition_turn":14'); RR('"n_user_turn":6', '"n_user_turn":7'); RR('"step_hold_turns":1', '"step_hold_turns":2')
s = s[:i] + rec + s[j:]
# auto-detect: English is not only on request
for a, b, n in ((' English words once they have asked for English - followed', ' English words once the call is in English - followed', None),
                ('Once they have asked for English, the same figures', 'Once the call is in English, the same figures', None),
                ('exactly the same meaning in English once they have asked for English)', 'exactly the same meaning in English once the call is in English)', None),
                ('If they have asked for English: "Am I', 'If the call is in English: "Am I', None),
                ("If they have asked for English, the lane's English", "If the call is in English, the lane's English", None),
                ('IF THEY HAVE ASKED FOR ENGLISH,', 'IF THE CALL IS IN ENGLISH,', None),
                ('(natural English once they have asked for English)', '(natural English once the call is in English)', None)):
    s = R(a, IF(AD, b, a), s.count(esc(a)))
# nothing marks the customer's gender
s = R('"सब ठीक है? क्या आप अभी बात कर सकते हैं?"', '"सब ठीक है? क्या अभी बात हो सकती है?"')
s = R('आप {{bank_name}} customer care पर कर सकते हैं।', 'वो {{bank_name}} customer care पर हो सकती है।')
s = R('आप इसे आसानी से दो installments में भी दे सकते हैं।', 'ये आसानी से दो installments में भी हो सकता है।', 2)
s = R('और link में आप अपने registered mobile number से भी login कर सकते हैं, वो', 'और link में registered mobile number से भी login हो जाता है, वो')
s = R('जो आप use करते हैं, वो चुन लीजिए', 'जो use करना हो, वो चुन लीजिए', s.count(esc('जो आप use करते हैं, वो चुन लीजिए')) or 1)
s = R('आप कौन सा app use करते हैं?', 'कौन सा app use करना है?', s.count(esc('आप कौन सा app use करते हैं?')) or 1)
# Legal
P = 'part_payment'
s = R('then it is a payment against the pending amount (the settlement not noted)', IF(P, 'then it is a payment against the pending amount (the settlement not noted)', 'then it is not accepted: a refusal, no amount noted'))
s = R('refusal_rung (0, max 4)', 'refusal_rung (0, max ' + IF(P, '4', '3') + ')', 2)
s = R('the highest rung number reached (0 = none; the rungs numbered in that order from 1, the why-question as 0).', "the highest rung number reached, by the bot's own numbers (0 = none, or only the why-question; " + IF('mention_credit', 'credit 1, ') + 'notices_lok_adalat 2, ' + IF(P, 'part 3, last_ask 4', 'last_ask 3') + ').')
s = R('acknowledgement, consequence, "आज जितना है उतना डालिए" — correct here', 'acknowledgement, consequence, "' + IF(P, 'आज जितना है उतना डालिए', 'आज पूरा payment कीजिए') + '" — correct here')
s = R('of what they have, today ("आज जितना है").', 'of ' + IF('mod_no_part', 'the full amount, today.', 'what they have, today ("आज जितना है").'))
s = R('still no → the refused close', 'still no → the refused close, or, when it was given on their request, the ladder goes on')
LAD = '; given on their request, before the ladder was done → STEP 4B at the first rung not yet said, and the settlement is not offered again'
s = R('- Still no → intent = refused → STEP 6 (close 4).\nNever lower it', '- Still no → given after the last ask: intent = refused → STEP 6 (close 4)' + LAD + '.\nNever lower it')
s = R('still later → intent = refused → STEP 6 (close 4).\n- Less than @{{settlement_amount}}', 'still later → as "Still no" below.\n- Less than @{{settlement_amount}}')
s = R('not accepted: intent = refused → STEP 6 (close 4); the settlement is not noted.', 'not accepted → as "Still no" below; the settlement is not noted.')
s = R('payment_date = that date → STEP 6 (close 3), with the settlement', 'payment_date = that date → ' + IF('pay_link', 'STEP 4D, then ') + 'STEP 6 (close 3), with the settlement')
s = R('Once a payment date and amount are captured (STEP 4A)', 'Once a payment date and amount are captured (STEP 4A' + IF('mod__legal_settlement_offer', ' or THE WAY OUT') + ')')
s = R('; the credit record shows it as settled, not as paid in full - never that the record becomes clean.', IF('mention_credit', '; the credit record shows it as settled, not as paid in full - never that the record becomes clean', ' - and nothing about the credit record') + '.')
a = '8. "कुछ कम करके settle करो" → "वो team'
s = R(a, '8. ' + IF('mod__legal_settlement_offer', '(only when no settlement could be offered on this call; otherwise W2) ') + a[3:])
a = '8. "कुछ कम करके settle करो" → the team line'
s = R(a, '8. ' + IF('mod__legal_settlement_offer', '(only when no settlement could be offered on this call; otherwise W2) ') + a[3:])
s = R('"जी, वो {{bank_name}} के customer care number पर call कर सकते हैं।"', '"जी, इसके लिए {{bank_name}} के customer care number पर call कर लीजिए।"')
s = R('the toll-free number[[IF pay_link]], the link[[ENDIF pay_link]]); `not_app', 'the toll-free number[[IF pay_link]], the link[[ENDIF pay_link]][[IF pay_bbps]], BBPS[[ENDIF pay_bbps]][[IF pay_app]], the {{app_name}}[[ENDIF pay_app]]); `not_app')
# Recover overdue EMIs, "minus four"
s = R('[[ELSE mention_bureau]]account की हालत इसी से संभलेगी[[ENDIF mention_bureau]]', '[[ELSE mention_bureau]]' + IF('min_offset__4', 'overdue इसी से बढ़ने से रुकेगा', 'account की हालत इसी से संभलेगी') + '[[ENDIF mention_bureau]]')
a = 'उस दिन हो गया तो [[IF mention_field_visit]][[IF mention_legal]]field visit और legal recovery[[ELSE mention_legal]]field visit[[ENDIF mention_legal]][[ELSE mention_field_visit]]legal recovery[[ENDIF mention_field_visit]] जैसी नौबत से भी बचेंगे।'
s = R(a, IF('min_offset__4', 'उस दिन हो गया तो इस महीने overdue और नहीं बढ़ेगा।', a))
save('npa', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes, third round: ok')
