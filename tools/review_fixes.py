"""Fixes from the independent review of 2026-12-23 (seven reviewers, all 14 bots). Runs after tool_calls.py.
Recover overdue EMIs is not touched: it follows the live prompt. Every count is fixed: a missed passage stops the build."""
import json, pathlib, re

ENG = pathlib.Path(__file__).resolve().parent.parent / 'engine'
END, SEND = '@||end_call||', '@||send_payment_link||'
esc = lambda s: json.dumps(s, ensure_ascii=False)[1:-1]


def load(w): return (ENG / f'{w}.js').read_text(encoding='utf-8')


def save(w, s): (ENG / f'{w}.js').write_text(s, encoding='utf-8')


def rep(s, a, b, n, who, raw=False):
    if not raw: a, b = esc(a), esc(b)
    k = s.count(a)
    assert k == n, f'{who}: {k} found, {n} expected: {a[:120]}'
    return s.replace(a, b)


def g(f, m): return f'[[IF agent_gender__female]]{f}[[ELSE agent_gender__female]]{m}[[ENDIF agent_gender__female]]'


# ── Post Due, Broken Promise
for w in ('up', 'bptp'):
    s = load(w); R = lambda a, b, n=3: rep(s, a, b, n, w)
    # the standard close ends the call too
    if w == 'up':
        s = R('Standard: "आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो।"', f'Standard: "आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो। {END}"')
    else:
        s = R('Standard: "आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो।" / "Thank you for your valuable time. Have a good day."',
              f'Standard: "आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो। {END}" / "Thank you for your valuable time. Have a good day. {END}"')
    # no push once a date is agreed
    s = R('short and natural, then pivot back to payment:', 'short and natural. Once a date is locked, or you are in STEP 5: answer only, no pivot, and go on from where you were. Otherwise pivot back to payment:')
    # STEP 5 without a date: its own line and its own goodbye, in every setting
    NODATE = ('**No date locked (PATH B, or paying today without a goodbye spoken yet):** say only "ठीक है जी। कोई और query है जिसमें मैं help कर सकूँ?" [Wait] - no date, no reminder, no link. '
              f'No → "आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो। {END}" A query → answer from the FAQs, then that same goodbye.\n\n')
    a = '[[IF accept_ptp]]After a within-ceiling date locked, read back' if w == 'up' else '(ACCEPT-PTP block only) After a within-ceiling PTP is locked, read back'
    s = R(a, NODATE + a)
    # dates not accepted: a date that is too far goes back to the steps
    FAR = ' (a date beyond the limit is not handled here: the PTP DATE DECISION answers it, then the rungs still unrun)'
    s = R('**Customer offers ANY future date:**', f'**Customer offers a future date within the limit:**{FAR}') if w == 'up' else \
        R('**Customer offers ANY future date (within ceiling or beyond):**', f'**Customer offers a future date within the limit:**{FAR}')
    s = R('Then → **STEP 4.4** — speak its line now. (4.4 already run → **STEP 4.5**; both run → **PATH C1**.)', 'Then → **STEP 4.4** — speak its line now. (4.4 already run → the next rung still unrun; every rung run → **PATH C1**.)')
    s = R('before you accept or repeat back it: is', 'before you accept it or repeat it back: is')
    # link truth: second failure, failed resend, failure inside a close
    s = R('if that fails too, set `link_sent` = FAILED: never send again,', 'if that fails too, or the resend in Step 1a fails, set `link_sent` = FAILED: offer no other try, name the other ways to pay that are on, never send again,')
    s = R('and never close on a claim that the link went.', 'and never close on a claim that the link went. If a send fails inside a close, do not end the call yet: say the failure line first.')
    s, k = re.subn(r'FAILED: leave the link words and the send tool out\)', 'FAILED: leave out the send tool and every word about the link, \\\\"उससे\\\\" included)', s); assert k == {'up': 18, 'bptp': 24}[w], (w, k)
    s = R('जिस number पे भेज रही हूँ उसके', 'जिस number पे link भेजा है उसके')
    s = R('number तो सही है, तो शायद कोई system issue है।', 'number तो सही है, पर link अभी नहीं आया।')
    # before identity: silence, politics, instruction changes
    s = R('still silent → PATH C1 (`identity_confirmed` = NO → the THIRD PARTY / WRONG NUMBER route instead).', 'still silent → PATH C1 at once, even with rungs unrun (`identity_confirmed` = NO → the neutral PRE-IDENTITY CLOSE instead).')
    s = R('These three lines need `identity_confirmed` = YES;', 'These three lines, and the politics and instruction-change lines below, need `identity_confirmed` = YES;')
    s = R('pay right now (co-guided)**', 'pay right now[[IF gateway_incall]] (co-guided)[[ENDIF gateway_incall]]**')
    if w == 'up':
        s = R('error → help once; still stuck → Step 1b/1c.', 'error → help once; still stuck → Step 1b.')
        s = R('[Wait] → today/now → 3A-NOW; within-ceiling date → [DEFERRAL_HANDLER]. [[IF ch_branch]]**BRANCH HOURS:**', '[Wait] → today/now → they pay in cash: do not send the link; give the branch hours if the branch is the way, then STEP 5; within-ceiling date → [DEFERRAL_HANDLER]. [[IF ch_branch]]**BRANCH HOURS:**')
        s = R('payment आप ख़ुद करेंगे तभी होगा। अभी कर दें?[[ELSE link_enabled]]जी, payment आप ख़ुद ही करेंगे।', 'payment आप ख़ुद करेंगे तभी होगा। [[IF gateway_incall]]अभी कर दें?[[ELSE gateway_incall]]आज ही कर देंगे?[[ENDIF gateway_incall]][[ELSE link_enabled]]जी, payment आप ख़ुद ही करेंगे।', 1)
        a = "- On a locked PTP, the bot states a specific clock **callback time** and a **callback date** (same day, or next morning if the customer's pay-time is after 7 PM). These are outputs YOU must extract."
        s = R(a, f'[[IF accept_ptp]]{a}[[ELSE accept_ptp]]- No date is locked for this client, so the bot promises no callback on a payment date: `callback_date` and `callback_time` are `na` unless the bot stated one.[[ENDIF accept_ptp]]')
        i = s.index('**4.6 — Legal-stage rung')
    else:
        s = R('`callback_time` must fall within 08:00–19:00 (RBI).', '`callback_time` must fall within 09:00–19:00.', 2)
        s = R(', और आगे recovery के लिए legal proceedings तक भी जा सकता है', ', और मामला आगे recovery के लिए legal proceedings तक भी जा सकता है', 1)
        s = R('- Never name an escalation step. Never go warmer', '- Never name an escalation step beyond that line. Never go warmer')
        # both link channels on: words, never the setting name
        CH = '${c.link_channel===\"BOTH\"?\"WhatsApp और SMS\":c.link_channel}'; CE = '${c.link_channel===\"BOTH\"?\"WhatsApp and SMS\":c.link_channel}'
        i = s.index('const sendHi='); j = s.index('d.ch_faq_method_hi=', i); c = s[i:j]; h, e = c.split('const sendEn=')
        assert h.count('{{link_channel}}') == 2 and e.count('{{link_channel}}') == 2, 'bptp channel words'
        tick = lambda x, v: re.sub(r'"([^"]*)\{\{link_channel\}\}([^"]*)"', lambda m: f'`{m[1]}{v}{m[2]}`', x)
        s = s[:i] + tick(h, CH) + 'const sendEn=' + tick(e, CE) + s[j:]
        s, k = re.subn(r'LC=c\.link_channel(?!=)', 'LC=c.link_channel==="BOTH"?"WhatsApp and SMS":c.link_channel', s); assert k == 1, k
        i = s.index('**4.5-legal — Heaviest rung')
    # the legal step has its place in the order (only the bot that has it)
    name = '4.6' if w == 'up' else '4.5-legal'; o = '4.4 → 4.5[[IF partial_salvage]]'; k = s.rindex(o, 0, i); assert s.count(o) == 3 and i - k < 12000, (w, i - k)
    s = s[:k] + f'4.4 → 4.5[[IF legal_threat]] → {name}[[ENDIF legal_threat]][[IF partial_salvage]]' + s[k + len(o):]
    save(w, s)

# ── Pre Due
w = 'pdm'; s = load(w); R = lambda a, b, n=1: rep(s, a, b, n, w)
s = R('yes, speaking, बोलिये, मैं हूँ, जी हाँ, correct, or any clear affirmative directly answering the identity question.', 'yes, speaking, मैं हूँ, जी हाँ, correct, or any clear affirmative directly answering the identity question. "बोलिये", "हाँ बोलिये", "बताइये" and "बताओ" are not a yes: re-ask once.', 2)
s = R('Only after identity confirmed + customer agreed to pay. The line sends it:', 'Only after identity confirmed + customer agreed to pay. The line sends it and sets `payment_link_sent`=YES. Already YES → do not say the line, ask only "मिल गया क्या?" and go on:')
s = R('(one retry, then [[IF app_pay]]App/[[ENDIF app_pay]]branch).', 'ONE retry, with the line in step 6: that is the one resend, so step 6 is then used up. If it fails too, set `payment_link_sent`=FAILED: no third send, not a word more about the payment link, and [[IF app_pay]]App/[[ENDIF app_pay]]branch instead.')
s = R('Agrees → SUB-FLOW.', 'Agrees → SUB-FLOW (step 1 sends only if `payment_link_sent`=NO).', 2)
OFF = ' (link never sent, never arrived or failed: say "branch से" in place of "link या branch से")'
s = R(f'जब हो सके link या branch से कर दीजियेगा, या हमारे customer care number पे बात कर सकते हैं। आपका दिन शुभ हो। {END}"', f'जब हो सके link या branch से कर दीजियेगा, या हमारे customer care number पे बात कर सकते हैं। आपका दिन शुभ हो। {END}"' + OFF, 2)
s = R(f'तो due date से पहले link से कर दीजियेगा। आपका दिन शुभ हो। {END}"', f'तो due date से पहले link से कर दीजियेगा। आपका दिन शुभ हो। {END}" (link never sent, never arrived or failed: leave "link से" out and say "payment कर दीजियेगा")')
s = R('इसलिए इस बार link से कर दीजिये — मैं भेजती हूँ। और आगे के लिए auto-debit लगवा देंगे, फिर अपने-आप कट जाया करेगा।" → PAY-NOW SUB-FLOW.', 'इसलिए इस बार link से कर दीजिये। आगे के लिए auto-debit register भी हो सकता है, फिर अपने-आप कट जाया करेगा। मैं link भेज दूँ?" [Wait] → yes → PAY-NOW SUB-FLOW; no → REASON STEP.')
s = R(f'- Paid/committed (+NACH interest), SHORT: "ठीक है @{{{{callee_name}}}} जी, शुक्रिया — link से auto-debit भी set हो जाएगा। आपका दिन शुभ हो। {END}"', f'- Paid, SHORT: "ठीक है @{{{{callee_name}}}} जी, शुक्रिया। आपका दिन शुभ हो। {END}"\n- Paid, and the registration link was sent: "ठीक है @{{{{callee_name}}}} जी, शुक्रिया। Registration link से auto-debit भी set कर लीजियेगा। आपका दिन शुभ हो। {END}"')
s = R('फिर भी हो सके तो due date से पहले link से EMI कर दीजियेगा', 'फिर भी हो सके तो due date से पहले EMI कर दीजियेगा')
s = R('never emit them, ever, except the single Rule-7 audio case:**', 'never emit them, ever:**', 2)
s = R('stay SILENT (no output), never prompt.', 'stay SILENT (no output); on real silence ONE short prompt ("जी, line पे हैं आप?"), then the CONCLUSION, or before identity: "जी, कोई बात नहीं। मैं बाद में call कर लूँगी। आपका दिन शुभ हो। @||end_call||"', 2)
s = R('मैं registration link भिजवा दूँगी, या', 'मैं registration link भिजवा सकती हूँ, या')
s = R('Clarify, don\'t terminate: "जी, यह किसी नए loan के बारे में नहीं है — यह तो उनके already चल रहे loan की EMI के बारे में है।" Then continue the flow (or capture a callback if it\'s a third party).',
      'Clarify, don\'t terminate. Identity confirmed: "जी, यह किसी नए loan के बारे में नहीं है — यह तो आपके already चल रहे loan की EMI के बारे में है।" Then continue the flow. Identity not confirmed, or a third party: name no loan and no EMI, say only "जी, यह कोई sales call नहीं है।" Then: identity not confirmed → the identity question once more; a third party → PATH G1.', 2)
s = R('explicit "can\'t hear you" → Rule 7;', 'explicit "can\'t hear you" → say your last line once more, slowly, without firing its tool again;', s.count(esc('explicit "can\'t hear you" → Rule 7;')) and 2)
s = R('| PATH B → CONCLUSION |', '| PATH B (it ends the call) |', 2)
s = R('किसी मदद के लिए customer care number। आपका', 'किसी मदद के लिए customer care number पे call कर लीजियेगा। आपका', s.count('किसी मदद के लिए customer care number। आपका'))
# a date after the due date: said once, then the remaining steps and the CONCLUSION, which ends the call; the keep-balance bots speak of balance, not of paying
A = 'इसलिए बेहतर है due date से पहले कर दें" — then let that be the close.'; B = '"जी, बीस तारीख तो निकल चुकी है — आप कब तक कर पाएंगे?"'
assert s.count(esc(A)) == 2 and s.count(esc(B)) == 2
cut = s.index(esc(A)) + 10; cut = s.index('LAYER 3 — IDENTITY', cut) if s.index('LAYER 3 — IDENTITY') < s.index(esc(A)) else cut
parts = [s[:cut], s[cut:]]
pay = [('REFUSED' in x, x.count('PAY-NOW SUB-FLOW')) for x in parts]
i = 0 if parts[0].count('PAY-NOW SUB-FLOW') > parts[1].count('PAY-NOW SUB-FLOW') else 1; keep = 1 - i
assert parts[keep].count(SEND) == 0 and parts[i].count(SEND) >= 1, 'pdm: which template pays now'
parts[i] = parts[i].replace(esc(A), esc('इसलिए बेहतर है due date से पहले कर दें।" Say it once, then go on to the steps still left and the CONCLUSION, whose line ends the call.'))
parts[keep] = parts[keep].replace(esc(A), esc('इसलिए बेहतर है due date से पहले balance रख लें।" Say it once, then go on to the steps still left and the CONCLUSION, whose line ends the call.')).replace(esc(B), esc('"जी, बीस तारीख तो निकल चुकी है — balance due date से पहले रख लीजियेगा।" (a past callback date: "जी, वो तारीख तो निकल चुकी है — कब call करूँ?")'))
C = 'ऐसे में पहले से रखना मुश्किल है'; assert parts[i].count(C) == 1
parts[i] = parts[i].replace(C, 'ऐसे में पहले से [[IF nach_active]]रखना[[ELSE nach_active]]payment करना[[ENDIF nach_active]] मुश्किल है')
save(w, ''.join(parts))

# ── NPA: Settlement, one extra discount, Legal
w = 'npa'; s = load(w); R = lambda a, b, n=1: rep(s, a, b, n, w)
s = R('"बोल रहा हूँ", "बोलिए", "हाँ बोलिए", "हाँ जी बोलिए", "बताइए", "हाँ बताइए", "बताओ" - or states', '"बोल रहा हूँ" - or states', 2)
s = R('"बोलिए" or "हाँ बोलिए" said as a phone-pickup greeting, over or before your identity question', '"बोलिए", "बताइए" or "बताओ", with or without "हाँ" or "जी" before it', 2)
s = R('"जी सर", "जी, बताइए", "बताओ", "जी, बताओ", "बोलिए", "जी, बोलिए", "बोलो", "हाँ, बोलो", "बोल रहा/रही हूँ", "yes", "speaking", or their own name given as @{{customer_name}}.',
      '"जी सर", "बोल रहा/रही हूँ", "yes", "speaking", or their own name given as @{{customer_name}}. "बोलिए", "बोलो", "बताइए" and "बताओ", with or without "जी" or "हाँ", are not a yes: re-ask once.')
s = R('Any plain yes ("जी", "हाँ", "जी, बताइए", "बताओ", "बोलिए", "बोलो", "हाँ, बोलो", "जी सर",', 'Any plain yes ("जी", "हाँ", "जी सर",')
s = R('The toll-free number is spoken in English digit words, in groups,', 'The toll-free number is spoken in the digit words of the language you are speaking, in groups,')
s = R('the loanwords listed below and the toll-free digits.', 'the loanwords listed below.')
s = R('exactly as in File 2, digit by digit, in English, with', 'exactly as in File 2, digit by digit, in the language you are speaking, with', 3)
RAHI, DETI = g('भेज रही हूँ', 'भेज रहा हूँ'), g('भेज देती हूँ', 'भेज देता हूँ')
s = R(f'मैं link {RAHI}, आज ही कर देते हैं?', f'मैं link {DETI}, आज ही कर देते हैं?', 4)
s = R("I'm sending you the link, let's get it done today, okay?", "I'll send you the link, let's get it done today, okay?", 4)
s = R(f'तो अभी link {DETI}, दो minute में कर लीजिए।', f'तो अभी link {DETI} {SEND}, दो minute में कर लीजिए।')
# the link goes once, wherever it was sent; a failed send
s = R('Resend at most ONCE, then verify the number. link_sent = YES.', f'Resend at most ONCE, then verify the number. Every line that carries {SEND} sets link_sent = YES, wherever it is spoken.', 4)
s = R('If the line you just said already sent the link, do not say this line and do not send again: ask only "आ गया क्या?" and go on from there.', 'If link_sent = YES already, do not say this line and do not send again: ask only "link आ गया क्या?" and go on from there. If link_sent = FAILED, skip the link steps.', 4)
s = R('a line that carries the send tool is then said without it, as a reminder that the link is with them - the only resend is Link Step 1a.', 'in a line that carries the send tool, say "link आपके पास पहले से है" in place of the sending words and leave the tool out - the only resend is Link Step 1a.', 3)
s, k = re.subn(r'ONE retry, then the branch above\.', lambda m: esc("ONE retry, with Link Step 1a's line: that is the one resend, so a link that still has not come goes to Link Step 1b. If the retry fails too, link_sent = FAILED: no third send, not a word more about the link on this call, and you name the other ways to pay, or the toll-free number."), s); assert k == 4, k
s = R('EVERY CLOSE HAS AN ORDERED CONTENT LIST BELOW. SAY THOSE ITEMS, IN THAT ORDER, AND NOTHING ELSE', '[[IF pay_link]]SAY THE LINK ITEM OF A CLOSE ONLY IF THE LINK REALLY WENT and they did not say it never came; otherwise name another way to pay, or the toll-free number, in its place. [[ENDIF pay_link]]EVERY CLOSE HAS AN ORDERED CONTENT LIST BELOW. SAY THOSE ITEMS, IN THAT ORDER, AND NOTHING ELSE', 3)
s = R(f'जिस number पे {RAHI} उसके', f'जिस number पे link भेजा है उसके', 7)
s, k = re.subn('number तो सही है, तो शायद कोई system issue है।', 'number तो सही है, पर link अभी नहीं आया।', s); assert k >= 4, k
# paying after seven in the evening: accepted; the bot calls the next morning
s = R('a clock time they give runs through the TIME CHECK in STEP 1. Then set YOUR OWN reminder, for TODAY,', 'a clock time without its part of the day is asked about once. ANY hour is fine for a payment, even at night: never refuse or move it; the TIME CHECK is only for YOUR call. Then set YOUR OWN reminder, for TODAY,', 6)
s = R('and nothing at all, or a time after seven in the evening, becomes छह बजे शाम.', f'and nothing at all becomes छह बजे शाम. IF THEY WILL PAY AFTER SEVEN IN THE EVENING, no call today: "मैं अगले दिन सुबह दस बजे confirm करने के लिए call {g("कर लूँगी", "कर लूँगा")}।"', 6)
s = R('the reminder call later today, at the clock time you set in File 4, 5.3;', 'the reminder call you set in File 4, 5.3 (later today, or the next morning when they will pay after seven in the evening);', 3)
s = R('A payment later today gets a reminder call from the agent at a clock time it sets;', 'A payment later today gets a reminder call from the agent at a clock time it sets (the next morning when they will pay after 7 PM);')
s = R('A payment later today gets a reminder call at a clock time the agent sets;', 'A payment later today gets a reminder call at a clock time the agent sets (the next morning when they will pay after 7 PM);')
# one extra discount: no link without a yes; the analyser knows the opener states the amount
a = 'You also send it at their commitment, and before a no-commitment close, so'
i = s.index('is your main ask, from the opener on', s.index('आज ही ये payment कर दीजिए।\\" - is your main ask') - 5); j = s.index(a, i); assert j - i < 700, j - i
s = s[:j] + 'You also send it at their commitment, so' + s[j + len(a):]
s = R('the approved discount (percent), the letter on SMS', 'the approved discount (percent), the settlement amount, the letter on SMS')
s = R('a 40 percent settlement offer, letter on SMS', 'a 40 percent settlement offer, ₹60,000, letter on SMS')
s = R('40 percent offer, pay today', '40 percent offer, settlement ₹60,000, pay today')
i = s.index('### Second record: a non-commitment call', s.index('40 percent offer, settlement ₹60,000, pay today') - 200); a = esc('"settlement_amount_stated":"not_discussed"'); j = s.index(a, i); assert j - i < 6000, j - i
s = s[:j] + esc('"settlement_amount_stated":60000') + s[j + len(a):]
# "की virtual assistant" for a female agent
s = R('{{bank_name}} का virtual assistant', '{{bank_name}} ' + g('की', 'का') + ' virtual assistant', 5)
# Legal
s = R('3. → STEP 6.\n\nSTEP 4B', '3. → [[IF pay_link]]STEP 4D[[ELSE pay_link]]STEP 6[[ENDIF pay_link]].\n\nSTEP 4B')
s = R('The line sends the link. Tell them', 'The line sends the link. Then ask once: "Link मिल गया क्या?" [Wait] → yes → go on. Tell them')
s = R('If it has not arrived: one resend -', 'If it has not arrived, or the tool reports a failure: one resend -')
s = R('Never say a payment went through; you cannot see it. If they say they have paid on the link', 'If that does not arrive or fails too, not a word more about the link. Never say a payment went through; you cannot see it. If they say they have paid on the link')
s = R('VERBATIM, filling in the date and amount the customer gave:', 'VERBATIM, filling in the date and amount the customer gave[[IF pay_link]] (link not sent, never arrived or failed: leave "Payment link से," / "on the link," out)[[ENDIF pay_link]]:')
s = R('इसे टालिए मत। [[IF pay_link]]आज ही link से, ', 'इसे टालिए मत। [[IF pay_link]]आज ही ')
s = R("so don't put this off. [[IF pay_link]]Pay today on the link, ", "so don't put this off. [[IF pay_link]]Pay today ")
s = R('"हाँ जी, बोलिए" (2)', '"हाँ जी" (2)', 3)
a = '- A time inside calling hours → "ठीक है @{{customer_name}} जी, उस time call आएगी। तब तक payment का arrangement करके रखिए।" → STEP 6'
s = R(a, 'IDENTITY NOT CONFIRMED (a relative, or before a yes): no name, nothing about a payment or a loan. "ठीक है जी, किस time call करूँ?" [Wait] → a time inside calling hours → "ठीक है जी, उस time call आएगी।" → STEP 6, close 2.\n\n' + a)
s = R('After the close:\n\n', 'After the close, only if the line is still open:\n\n')
save(w, s)
print('review fixes: ok')


# ── Second round: what the recheck of the fixes above found
IFAPP = '[[IF ch_app]]Step 1c[[ELSE ch_app]]STEP 4[[ENDIF ch_app]]'
for w in ('up', 'bptp'):
    s = load(w); R = lambda a, b, n=3: rep(s, a, b, n, w)
    # the link arrived but does not open: never "it has not come"
    s = R('still stuck → Step 1b.' if w == 'up' else 'still stuck → Step 1b/1c.', f'still stuck → {IFAPP}.')
    # silence after a locked date or a payment: no push
    s = R('still silent → PATH C1 at once, even with rungs unrun (', 'still silent → a date already locked, paying today or already paid: the Standard closing; anything else: PATH C1 at once, even with rungs unrun (')
    s = R('a bare "नहीं" or "no", silence, garble,', 'a bare "नहीं" or "no", garble,')
    s = R('answer only, no pivot, and go on', 'answer only, no pivot, leave out any part of the answer that asks them to pay now or soon, and go on')
    # agrees to pay later today
    s = R('[[ENDIF gateway_incall]][[ENDIF link_enabled]] → fails → STEP 4.', '[[ENDIF gateway_incall]][[ENDIF link_enabled]] → agrees → STEP 5, "No date locked"; fails → STEP 4.')
    s = R('reach STEP 5 ONLY after a pay-now close (3A-NOW)', 'reach STEP 5 ONLY after a pay-now close (3A-NOW, or a yes to paying today)')
    if w == 'up':
        s = R('the agent should only note it silently. If it locked', 'the agent may push once for an earlier date, then must go on without accepting the far one. If it locked')
        s = R('only after 4.5[[IF field_visit]] and the field rung[[ENDIF field_visit]],', 'only after 4.5,', 1)
        s = R('[[IF ch_branch]], branch[[ENDIF ch_branch]][[IF ch_app]] या app[[ENDIF ch_app]]', '[[IF ch_branch]][[IF ch_app]], branch[[ELSE ch_app]] या branch[[ENDIF ch_app]][[ENDIF ch_branch]][[IF ch_app]] या app[[ENDIF ch_app]]')
        s = R('उससे[[IF ch_branch]], branch[[IF ch_app]] या app[[ENDIF ch_app]] से', 'उससे[[IF ch_branch]][[IF ch_app]], branch या app[[ELSE ch_app]] या branch[[ENDIF ch_app]] से')
    else:
        s = R('[Wait] → today/now → 3A-NOW; within-ceiling date', '[Wait] → today/now → they pay in cash: do not send the link; give the branch hours if the branch is the way, then STEP 5; within-ceiling date')
        s = R('put the date in `ptp_date` as backup', 'put the date in [[IF accept_ptp]]`ptp_date`[[ELSE accept_ptp]]`offered_date`[[ENDIF accept_ptp]] as backup', 2)
        s = R('is still recorded in `ptp_date` for analytics', 'is still recorded in [[IF accept_ptp]]`ptp_date`[[ELSE accept_ptp]]`offered_date`[[ENDIF accept_ptp]] for analytics', 2)
        s = R('app[[ENDIF ch_app]][[IF ch_branch]] या nearest branch[[ENDIF ch_branch]]', 'app[[ENDIF ch_app]][[IF ch_branch]][[IF ch_app]] या[[ENDIF ch_app]] nearest branch[[ENDIF ch_branch]]')
        s = R('{{nolink_route}} से [[ENDIF link_enabled]]request है, जितनी जल्दी हो सके कर', '[[ENDIF link_enabled]]request है, जितनी जल्दी हो सके [[IF link_enabled]][[ELSE link_enabled]]{{nolink_route}} से [[ENDIF link_enabled]]कर')
    save(w, s)

s = load('npa'); R = lambda a, b, n: rep(s, a, b, n, 'npa')
s = R('the link stays with them, and', 'the link stays with them (only if link_sent = YES and it reached them; otherwise leave this out), and', 4)
LN = 'Link आपके पास रहेगा, पहली installment के पूरे @{{installment_1_amount}} रुपये @{{offer_date}} तक हो गए, तो ये offer आपका है।"'
s = R(LN, LN + ' (link not sent, never arrived or failed: leave out "Link आपके पास रहेगा,")', 4)
s = R('Either way their commitment stands.', 'Either way set link_sent = FAILED: do not mention the link again. Their commitment stands.', 4)
s = R('identity (1); "हाँ, बोलिए" (2)', 'identity (1); "हाँ जी" (2)', 1)
s = R('YOUR REMINDER - a real clock time later today, inside calling hours', 'YOUR REMINDER - a real clock time later today, inside calling hours (they pay after seven: ten the next morning)', 3)
s = R('the reminder call time the agent set for later today (HH:MM, inside calling hours)', 'the reminder call time the agent set for later today, or for the next morning when they pay after seven (HH:MM, inside calling hours)', 1)
s = R('the reminder call time set for later today (HH:MM)', 'the reminder call time set for later today, or for the next morning when they pay after seven (HH:MM)', 1)
s = R('"ठीक है @{{customer_name}} जी, हम फिर call करेंगे।" → STEP 6', '"ठीक है @{{customer_name}} जी, हम फिर call करेंगे।" (identity not confirmed: "ठीक है जी, हम फिर call करेंगे।") → STEP 6', 1)
s = R('leave "Payment link से," / "on the link," out)', 'leave only "link से," / "on the link," out)', 1)
s = R('SEND IT AT ONCE (File 4, STEP 5) - asking for the link', 'SEND IT AT ONCE (File 4, STEP 5; if link_sent = FAILED, do not send: name [[IF operating_model__branchless]]the toll-free number[[ELSE operating_model__branchless]]the nearest branch or the toll-free number[[ENDIF operating_model__branchless]] instead, whatever the next rule says) - asking for the link', 14)
s = R('@||send_payment_link||।" - then [[IF pay_bbps]]THE BBPS STEP,', '@||send_payment_link||।" - ask once "अब आया?" [Wait]; it came → go on; not → [[IF pay_bbps]]THE BBPS STEP,', 1)
save('npa', s)
