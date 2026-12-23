#!/usr/bin/env python3
"""Second round after the independent recheck (2026-12-23): lines the first round missed. Runs after regress_fixes.py.
Every replacement is count-checked."""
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
def safe_headings(s, w):
    # every heading in the client's own text goes one level below the prompt's section headings, however it is written
    s, n = re.subn(r"\.replace\(/\^#\{1,2\}\[ \\t\]\+\(\?=.*?/gim,'### '\)", lambda m: r".replace(/^#{1,2}(?=[ \t])/gm,'###')", s)
    if n != 1: BAD.append(f'{w}: client headings {n}x')
    return s

# ───────── Pre Due ─────────
s = load('pdm'); R = lambda a, b, n, raw=False: rep(s, a, b, n, 'pdm', raw)
s = safe_headings(s, 'pdm')
s = R('तो please death certificate के लिए हमारे customer care number पे बात कर लीजियेगा, वहाँ आगे की process में आपकी मदद कर दी जाएगी।',
      'तो death certificate पास रखकर हमारे customer care number पे बात कर लीजियेगा, वहाँ आगे की process में आपकी मदद कर दी जाएगी।', 2)
a = ' (product_label is a mandatory field; the call fails to initiate if blank, so it is always present.)'
s = R('[[ENDIF say_product_label]]' + a, '[[ENDIF say_product_label]]' + IF('say_product_label', a), 1)
s = R('`bank_branch`, ', IF('say_bank_branch', '`bank_branch`, '), 2)
s = R('name from @{{bank_name}}/@{{bank_branch}};', 'name from @{{bank_name}}' + IF('say_bank_branch', '/@{{bank_branch}}') + ';', 1)
i = s.rfind(esc('The HONEST reason to keep balance one day before')); z = esc('acknowledge and route to {{esc_short}}.'); j = s.find(z, i)
if i < 0 or not 0 < j - i < 1200: BAD.append('pdm: honest reason')
s = s[:i] + IF('nach_active', s[i:j + len(z)], esc('No auto-debit is active on this loan: never give a debit date and never ask them to keep balance for a debit. If the customer complains about a past early/wrong debit, do NOT explain or defend it — ') + z) + s[j + len(z):]
s = R('- **Partial payment:** full EMI @{{emi_amount}} रुपये; hardship → REASON STEP/PATH T.', '- **Partial payment:** ' + IF('partial_salvage', 'the full EMI @{{emi_amount}} रुपये first; if they can\'t, the part-payment line in these FAQs.', 'full EMI @{{emi_amount}} रुपये; hardship → REASON STEP/PATH T.'), 1)
s = R('proceed कर दीजिये, पूरा amount।"', 'proceed कर दीजिये' + IF('partial_salvage', '।', ', पूरा amount।') + '"', 1)
for t in ('`payment_link_sent`, `payment_action_claimed`, `ptp_date`', '`payment_link_sent`, `payment_action_claimed`, `nach_link_to_send`'):
    s = R(t, t.replace('`payment_action_claimed`, ', '`payment_action_claimed`, ' + IF('partial_salvage', '`emi_partial_paid`, ')), 1)
s = R('"payment_action_claimed": <true|false>,', '"payment_action_claimed": <true|false>,' + IF('partial_salvage', '\n  "emi_partial_paid": <true|false>,'), 1)
# the pay-now opening asks for one thing only: no "keep balance" beside "pay now"
i = s.find(esc('**Beat 2 (ask):**')); h, t = s[:i], s[i:]
for a in (' इसलिए हमेशा की तरह एक दिन पहले ही balance रख लीजियेगा।', ' So please keep the balance ready one day before, as always.'):
    k = h.rfind(esc(a))
    if k > i - 6000 and k > 0: h = h[:k] + h[k + len(esc(a)):]
    elif a[1] == 'S':
        k = t.find(esc(a))
        if not 0 <= k < 3000: BAD.append('pdm: weekend English')
        else: t = t[:k] + t[k + len(esc(a)):]
    else: BAD.append('pdm: weekend Hindi')
s = h + t
save('pdm', s)

# ───────── Post Due, Broken Promise ─────────
for w in ('up', 'bptp'):
    s = load(w); R = lambda a, b, n=3, raw=False: rep(s, a, b, n, w, raw)
    A = lambda a, any_, n=3: rep(s, a, IF('partial_any', any_, a), n, w)
    T = 'toll-free number' if w == 'up' else 'customer support number'
    s = R(f'please death certificate के लिए हमारे {T}', f'death certificate पास रखकर हमारे {T}')
    s = R('पर आज कुछ भी हो जाए तो record बच जाता है। हो पाएगा आज?', 'पर जितना रुकेंगे, overdue उतना बढ़ता जाएगा। आज हो पाएगा?')
    s = R('ONE retry, then [[IF ch_app]]app[[ELSE ch_app]]branch[[ENDIF ch_app]].', 'ONE retry, then [[IF ch_app]]app[[ELSE ch_app]][[IF ch_branch]]branch[[ELSE ch_branch]]STEP 4[[ENDIF ch_branch]][[ENDIF ch_app]].')
    s = A('### PARTIAL / EMI-ONLY SALVAGE', '### PART PAYMENT SALVAGE', 3 if w == 'up' else 6)
    s = A('(EMI-now, penalty-later)', '(any amount now, the rest later)')
    s = A('The EMI-now option', 'The part-payment option')
    s = A('reveal the EMI-only salvage', 'reveal the part-payment option')
    s = R('"दो दिन में" = within; "दो दिन बाद" = one ' + ('further' if w == 'up' else 'day further = after') + '. Re-read before step 2.', '"N दिन में" = N days at most; "N दिन बाद" = one day more than N. Compare with the limit in step 2.')
    s = R('tail=" और अगर cash ही देना हो तो हमारे customer support से संपर्क कर सकते हैं।"', 'tail=" और अगर cash ही देना हो तो nearest branch में बात कर सकते हैं।"', 1, True)
    if w == 'bptp': s = R('LC=c.link_channel==="BOTH"?"WhatsApp and SMS":', 'LC=c.link_channel==="BOTH"?"WhatsApp और SMS":', 1, True)
    if w == 'up':
        s = A('EMI-only (@{{emi_amount}}) salvage is allowed', 'A part payment of any amount is allowed')
        s = A('still insists EMI-only after', 'still insists on paying a part after')
        s = A('EMI-only figure for STEP 4B partial salvage', 'One EMI, a reference figure for STEP 4B only')
        s = A('**partial (EMI-only) payment**', '**partial payment of any amount**')
        s = A('agent-arranged EMI-only', 'agent-arranged', 12)
        s = A('The agent arranged the EMI-only salvage', 'The agent arranged a part payment of any amount')
        s = A('firmly committed to the EMI amount', 'firmly committed to a part amount')
        s = A('bot offers EMI-only; customer pays EMI on-call', 'bot offers a part payment; customer pays a part on-call')
        s = A('4B EMI offer accepted', '4B part-payment offer accepted')
        s = R('bot pivots to EMI amount, customer refuses,', IF('partial_salvage', IF('partial_any', 'bot asks for whatever they can pay now, customer refuses,', 'bot pivots to EMI amount, customer refuses,'), 'bot retries once, customer stops trying,'))
        s = R('reason notes the live failure and the declined partial.', 'reason notes the live failure' + IF('partial_salvage', ' and the declined partial') + '.')
        a = '  d.link_channel_full=(c.link_channel==="WhatsApp"'
        s = R(a, '  d.nolink_route=[c.ch_app&&(c.app_name?c.app_name+" ":"")+"app",c.ch_branch&&"nearest branch",c.cash_at_home&&"घर बैठे cash pickup"].filter(Boolean).join(" या ")||"हमारे customer support";\n' + a, 1, True)
        s = R('guide them to app/branch, ', 'guide them to {{nolink_route}}, ')
        s = R('via app / branch / home (per enabled channels)', 'via {{nolink_route}}')
        s = R('collect via app / branch / home instead', 'collect via {{nolink_route}} instead')
        s = R('payment is via app / branch / home cash pickup only', 'payment is only via {{nolink_route}}')
        s = R('| @{{current_dpd}} | Days past due', IF('vehicle', '| @{{vehicle_number}} | Vehicle number, spoken only after identity |\n') + '| @{{current_dpd}} | Days past due')
    else:
        s = A('A partial (EMI-only, @{{emi_amount}}) salvage IS allowed', 'A part payment of any amount IS allowed')
        s = A('(EMI-only, never before STEP 4B)', '(one EMI, a reference figure, never before STEP 4B)')
        s = A('Still insists EMI-only after', 'Still insists on paying a part after')
        s = A('performed the EMI-only partial on the call', 'performed a part payment of any amount on the call', 2)
        s = A('EMI-only partial committed/performed', 'Part payment of any amount committed/performed', 2)
        s = R('ONLY after a consequence/field rung has', 'ONLY after a consequence' + IF('field_visit', '/field') + ' rung has', 1)
        s = R('Explicit refusal after full STEP 4 incl. 4B', 'Explicit refusal after full STEP 4' + IF('partial_salvage', ' incl. 4B'), 4)
        s = R('{{nolink_route}} से दो मिनट में हो जाता है', '{{nolink_route}} से ' + IF('ch_app', 'दो मिनट में ') + 'हो जाता है')
        s = R('{{nolink_route}} से दो मिनट में हो जाएगा', '{{nolink_route}} से ' + IF('ch_app', 'दो मिनट में', 'आज ही') + ' हो जाएगा')
        s = R('कहीं से भी हो जाता है जी — {{nolink_route}} से अभी कर लीजिएगा।', IF('ch_app', 'कहीं से भी हो जाता है जी — {{nolink_route}} से अभी कर लीजिएगा।', 'कोई बात नहीं जी — {{nolink_route}} से जल्द से जल्द कर लीजिएगा।'))
        s = R('तो उसी बीच जाइएगा। या [[IF link_enabled]]link[[IF ch_app]]/app[[ENDIF ch_app]] से कभी भी।[[ELSE link_enabled]][[IF ch_app]]app से कभी भी।[[ELSE ch_app]]branch time पे।[[ENDIF ch_app]][[ENDIF link_enabled]]',
              'तो उसी बीच जाइएगा।[[IF link_enabled]] या link[[IF ch_app]]/app[[ENDIF ch_app]] से कभी भी।[[ELSE link_enabled]][[IF ch_app]] या app से कभी भी।[[ENDIF ch_app]][[ENDIF link_enabled]]')
        s = R('(link sent live + action reported).', '(link sent live + action reported), or firmly agreed on the call to pay later today.', 2)
        s = R('Customer completed the payment action on the call[[ELSE gateway_incall]]', 'Customer completed the payment action on the call, or firmly agreed to pay later today[[ELSE gateway_incall]]', 2)
        s = R('है और ये overdue है। आप {{esc_bx_agent}}।', 'है और ये overdue है। {{esc_bx_agent_line}}।')
        s = R('तो please {{esc_bx_scope}}। वहाँ details verify होंगी और dispute properly resolve होगा।', 'तो {{esc_bx_dispute_line}}')
        a = "    const aBr=c.ch_branch!==false, aAp=c.ch_app!==false,"
        s = R(a, "    {const on=eb||et;d.esc_bx_agent_line=(on?'आप ':'')+d.esc_bx_agent;d.esc_bx_dispute_line=on?'please '+d.esc_bx_scope+'। वहाँ details verify होंगी और dispute properly resolve होगा।':d.esc_bx_scope+'। वो details verify करके dispute resolve करवा देंगे।';}\n" + a, 1, True)
        s = R('**Out of scope:** "जी, इस topic की information के लिए {{esc_bx_scope}}।" → pivot.', '**Out of scope:** "जी, इस topic की information के लिए {{esc_bx_scope}}।" → pivot.'
              + IF('vehicle', '\n\n**Vehicle number query ("कौन सी गाड़ी?", "which vehicle?"), only after identity:** "जी, आपके vehicle number @{{vehicle_number}} वाले account की बात हो रही है।" [speak one character at a time — see TTS rules] → pivot.'))
        s = safe_headings(s, 'bptp')
    save(w, s)

# ───────── NPA ─────────
s = load('npa'); R = lambda a, b, n, raw=False: rep(s, a, b, n, 'npa', raw)
TWO, NOP = 'payment_structure__two_shot', 'part_payment'
# English on speech: every line that names the switch
s = R('changes only on their explicit request, see CALL LANGUAGE', IF('language_switch__auto_detect', 'changes as CALL LANGUAGE says', 'changes only on their explicit request, see CALL LANGUAGE'), 2)
s = R('or English, but only after they have asked for English (LANGUAGE, below)', IF('language_switch__auto_detect', 'or English, once the call has switched to English (LANGUAGE, below)', 'or English, but only after they have asked for English (LANGUAGE, below)'), 1)
s = R('English sentence - only after they have asked for English - English', 'English sentence - only after ' + IF('language_switch__auto_detect', 'the call has switched to English', 'they have asked for English') + ' - English', 1)
s = R('Until they ask for English, the Hindi words above; once they have asked for English,', IF('language_switch__auto_detect', 'While the call is in Hindi, the Hindi words above; once it has switched to English,', 'Until they ask for English, the Hindi words above; once they have asked for English,'), 1)
# extra discount: the haggle comes first, the bot's one extra offer second, the customer's own number last
s = R('When they push back on the discount, their number is asked first (4.N); the holds are the rebuttals you make on their number - or at @{{discount_percent}} percent if they will not name one.',
      'When they push back on the discount, THE HAGGLE runs in its own order (4.N): the problem question, the rebuttals, the one extra offer, and only then their number.', 4)
s = R('that is where you ask their number (File 4, 4.N).', 'that is THE HAGGLE (File 4, 4.N) - their number comes last in it, never first.', 1)
s = R('When they push back on the amount, you ask what they can settle for (File 4, 4.N) - that number is the intent you capture.', 'When they push back on the amount, run THE HAGGLE (File 4, 4.N); if the one extra offer is refused too, you ask what they can settle for - that number is the intent you capture.', 1)
s = R('कम करो - their number: File 4, 4.N.', 'कम करो - THE HAGGLE: File 4, 4.N.', 1)
s = R('- COUNTER_OFFER: after THE STEP HOLD the customer named their own number,', '- COUNTER_OFFER: the customer said yes to the one extra offer of {{waiver_step_pct}} percent (their number is then {{waiver_step_pct}}, with no hold needed), or after THE STEP HOLD the customer named their own number,', 1)
s = R('THE STEP HOLD: two or three rebuttal turns on {{waiver_step_pct}}', 'a yes to it → THE CAPTURE at once with {{waiver_step_pct}} as their number (COUNTER_OFFER); otherwise THE STEP HOLD: two or three rebuttal turns on {{waiver_step_pct}}', 1)
s = R('THE REST, ON A DATE AFTER @{{offer_date}} - never हाँ first: "नहीं, उस तारीख तक ये settlement valid नहीं रहेगा, बाकी offer के रहते-रहते चाहिए। तो बाकी किस तारीख तक हो जाएगा?"\n\n', '', 1)
# the bureau word the client chose
s = R('credit score पर असर तो पड़ ही चुका है', '{{bureau_word}} पर असर तो पड़ ही चुका है', 1)
s = R('and their credit score keeps getting worse; any bank', 'and their {{bureau_word}} keeps getting worse; any bank', 1)
s = R('जुड़ता रहेगा और credit score गिरता जाएगा', 'जुड़ता रहेगा और {{bureau_word}} गिरता जाएगा', s.count(esc('जुड़ता रहेगा और credit score गिरता जाएगा')))
# analyser examples stay inside the calling hours
s = R('"reminder_time":"14:00"', '"reminder_time":"{{cw_ex_time}}"', 2)
s = R('"अभी busy हूँ, शाम छह बजे" →', '"अभी busy हूँ, {{cw_ex_cb_hi}}" →', 2)
s = R('callback_datetime 2026-12-17T18:00', 'callback_datetime 2026-12-17T{{cw_ex_cb}}', 2)
s = R('the reminder call at two', 'the reminder call at {{cw_ex_word}}', s.count(esc('the reminder call at two')))
s = R('      d.cw_changed = a !== 540 || b !== 1140;\n', '''      d.cw_changed = a !== 540 || b !== 1140;
      var hm2 = function (t) { var x = hm(t); return x.length < 5 ? "0" + x : x; }, r = at(840), q = at(1080);
      d.cw_ex_time = hm2(r); d.cw_ex_word = r === 840 ? "two" : en(r).replace(/ in the \\w+$/, "");
      d.cw_ex_cb = hm2(q); d.cw_ex_cb_hi = q === 1080 ? "शाम छह बजे" : hoursHi(hm(q));
''', 1, True)
# two-part settlement: the opener names no date, so the analyser's worked records do not either
s = R('40 percent settlement, ₹60,000 by 31 January 2027,', f'40 percent settlement, ₹60,000[[IF {TWO}]][[ELSE {TWO}]] by 31 January 2027[[ENDIF {TWO}]],', 1)
s = R('40 percent, ₹60,000 by 31 January 2027,', f'40 percent, ₹60,000[[IF {TWO}]][[ELSE {TWO}]] by 31 January 2027[[ENDIF {TWO}]],', 1)
i = s.find(esc('40 percent settlement, ₹60,000')); L = 0
def dates(m):
    global L; L += 1
    a, b = ('false', 'true') if 'f4c' in m[1] else ('not_discussed', '2027-01-31')
    return m[1] + f'[[IF {TWO}]]{a}[[ELSE {TWO}]]{b}[[ENDIF {TWO}]]'
seg = s[i:i + 26000]
seg = re.sub(r'(\\"f4c_deadline_stated\\":)(true)', dates, seg); seg = re.sub(r'(\\"offer_date_stated\\":\\")(2027-01-31)', dates, seg)
if L != 4: BAD.append(f'npa: two-part records {L}x')
s = s[:i] + seg + s[i + 26000:]
s = R('- `holds_made`: 0, 1 or 2 (a fresh angle with its consequence, then the assumptive ask, after an amount problem or a discount demand).', '- `holds_made`: ' + IF(TWO, '0 (this plan has no holds on the full settlement; the split comes instead)', '0, 1 or 2 (a fresh angle with its consequence, then the assumptive ask, after an amount problem or a discount demand)') + '.', 1)
s = R('आप जो दिन बता रहे हैं, उससे थोड़ा जल्दी, किस तारीख तक हो जाएगा?', 'आपके बताए दिन से थोड़ा जल्दी, किस तारीख तक हो जाएगा?', 2)
s = R('क्या आप उनसे बात करवा सकते हैं?', 'क्या उनसे बात हो सकती है?', 2)

# call-back switched off: no close promises one
s = R(' हम बाद में call करेंगे। आपका दिन शुभ हो।', IF('callback_offer', ' हम बाद में call करेंगे।') + ' आपका दिन शुभ हो।', 9)
a = 'मैं बाद में [[IF agent_gender__female]]call कर लूँगी[[ELSE agent_gender__female]]call कर लूँगा[[ENDIF agent_gender__female]]।'
s = R('जी, कोई बात नहीं। ' + a + ' आपका दिन', 'जी, कोई बात नहीं।' + IF('callback_offer', ' ' + a) + ' आपका दिन', 2)
# Legal
s = R('[[ELSE mention_credit]] ([[ENDIF mention_credit]] the लोक अदालत', '[[ELSE mention_credit]] (the[[ENDIF mention_credit]][[IF mention_credit]] the[[ENDIF mention_credit]] लोक अदालत', 1)
s = R('Rung 4 (last ask):', 'Rung ' + IF('part_payment', '4', '3') + ' (last ask):', 1)
s = R('after Rung 4 is refused', 'after the last ask is refused', 1)
FULL = 'पूरे @{{pending_amount}} रुपये'
s = R('कोई तारीख, कोई amount बोलिए, वरना', IF(NOP, 'कोई तारीख, कोई amount बोलिए', 'पूरे amount की एक पक्की तारीख बोलिए') + ', वरना', 1)
s = R('[Wait] → a date or amount → STEP 4A ', '[Wait] → a date' + IF(NOP, ' or amount') + ' → STEP 4A ', 1)
s = R('still less → never accept it: intent = refused → STEP 4B.', 'still less → never accept it: intent = refused → the next STEP 4B rung not yet said; none left → STEP 6 (close 4).', 1)
s = R('"आज कितना जमा होगा?", "आपको notice', IF(NOP, '"आज कितना जमा होगा?", ') + '"आपको notice', 1)
s = R('or "किस तारीख तक हो जाएगा?", "कितना जमा होगा?" - never', 'or "किस तारीख तक हो जाएगा?"[[IF mod_no_part]][[ELSE mod_no_part]], "कितना जमा होगा?"[[ENDIF mod_no_part]] - never', 1)
s = R('      d.cw_changed = a !== 540', '      d.mod_no_part = arch.id === "legal" && !(d.part_payment === true || d.part_payment === "true");\n      d.cw_changed = a !== 540', 1, True)
s = R('answered "पूरा नहीं" with no figure → PTP on the date with `final_agreed_amount` `unclear`' + '[[IF part_payment]]', 'answered "पूरा नहीं" with no figure → ' + IF(NOP, 'PTP on the date with `final_agreed_amount` `unclear`', 'not a promise: the bot asks once more for the full amount; still not the full amount → RTP or UTP by the reason') + '[[IF part_payment]]', 1)
s = R('"जी, हमारी team @{{customer_name}} जी को दोबारा call करेगी।"', IF('callback_offer', '"जी, हमारी team @{{customer_name}} जी को दोबारा call करेगी।"', '"जी, वो {{bank_name}} के customer care number पर call कर सकते हैं।"'), 1)
OFF = 'mod__legal_settlement_offer'
s = R('- PTP vs FPTP: count days from the call date against THE WINDOW. The agent', '- PTP vs FPTP: count days from the call date against THE WINDOW' + IF(OFF, ' (the settlement amount: against THE OFFER DATE instead)') + '. The agent', 1)
s = R('Today or inside THE WINDOW → PTP; beyond → FPTP. Priority: UTP (medical) > RTP > UTP (other) > PTP > FPTP.\n6. Tier 5: LGT', 'Today or inside THE WINDOW → PTP; beyond → FPTP' + IF(OFF, ' (the settlement amount: PTP on or before THE OFFER DATE)') + '. Priority: UTP (medical) > RTP > UTP (other) > PTP > FPTP.\n6. Tier 5: LGT', 1)
s = R('FPTP ↔ beyond_window; window, bucket and date agree.', 'FPTP ↔ beyond_window; window, bucket and date agree' + IF(OFF, ' (a settlement promise by THE OFFER DATE is PTP whatever the window)') + '.', 1)
s = R('→ their own figure → STEP 4A (step 2 onward) as a payment against the pending amount; the settlement is not noted.', '→ their own figure → ' + IF(NOP, 'STEP 4A (step 2 onward) as a payment against the pending amount; the settlement is not noted.', 'not accepted: intent = refused → STEP 6 (close 4); the settlement is not noted.'), 1)
s = R('ON THIS CALL ([[IF pay_link]]the link[[ENDIF pay_link]][[IF pay_bbps]] / BBPS[[ENDIF pay_bbps]][[IF pay_app]] / the {{app_name}}[[ENDIF pay_app]]; close 7)', 'ON THIS CALL ({{pay_now_en}}; close 7)', 3)
s = R('      d.pay_ways_en = w.join("; ")', '      d.pay_now_en = [on(d.pay_link) && "the link", on(d.pay_bbps) && "BBPS", on(d.pay_app) && "the " + d.app_name].filter(Boolean).join(" / ");\n      d.pay_ways_en = w.join("; ")', 1, True)

# Recover overdue EMIs, "minus four": the minimum only keeps it from getting worse
M4 = lambda four, a: IF('min_offset__4', four, a)
a = 'this month the account is no longer in the worst condition it is in now[[IF mention_bureau]], and that shows in their {{stab_bureau_word}}[[ELSE mention_bureau]][[ENDIF mention_bureau]].'
s = R(a, M4('the overdue does not grow any further this month. Never that the account comes out of its present condition.', a), 1)
a = 'इससे इसी महीने आपका account सबसे ख़राब हालत से बाहर आ जाएगा[[IF mention_bureau]], और ये आपके {{stab_bureau_word}} में भी दिखेगा[[ELSE mention_bureau]][[ENDIF mention_bureau]]।'
s = R(a, M4('इससे इस महीने आपका overdue और नहीं बढ़ेगा।', a), 2)
s = R('तो इसी महीने वो बेहतर हालत में आ जाएगा।', M4('तो इस महीने हालत और नहीं बिगड़ेगी।', 'तो इसी महीने वो बेहतर हालत में आ जाएगा।'), 1)
s = R('for example ये इस महीने हो जाए तो account उस process से बाहर आ सकता है', 'for example ' + M4('पूरा overdue', 'ये') + ' इस महीने हो जाए तो account उस process से बाहर आ सकता है', 1)
s = R('out_of_worst (the minimum lifts it out of its worst condition)', M4('out_of_worst (said that the minimum lifts it out of its worst condition; not true on this plan, a violation)', 'out_of_worst (the minimum lifts it out of its worst condition)'), 1)
a = 'और इसी से इस महीने [[IF mention_bureau]]{{stab_bureau_word}} संभल जाएगा[[ELSE mention_bureau]]account की हालत संभल जाएगी[[ENDIF mention_bureau]]।'
s = R(a, M4('और इससे इस महीने overdue और नहीं बढ़ेगा।', a), 1)
# a blank reference point left "percent =" with no number in the bot's scale
s = R('"waiver_far_pct": {"label": "Upper reference point (%)", "type": "number", "default": 35, "required": false', '"waiver_far_pct": {"label": "Upper reference point (%)", "type": "number", "default": 35, "required": true', 1, True)
# branch timings of this bot are checked like the others; the customer's own words are not the bot's voice
s = R('    if (isVisible(schema, "ptp_window_days", d) && d.ptp_window_days !== undefined) {', '''    if (mine.indexOf("stab_branch_open") >= 0 && isVisible(schema, "stab_branch_open", d)) {
      var _so = hhmmToMin(d.stab_branch_open), _sc = hhmmToMin(d.stab_branch_close);
      if (_so !== null && _sc !== null && _so >= _sc) out.push({ rule: "branch_hours", severity: "error", file: null, field: "stab_branch_close", msg: "Branches close at: must be after the opening time" });
    }
    if (isVisible(schema, "ptp_window_days", d) && d.ptp_window_days !== undefined) {''', 1, True)
s = R('out = out.filter(function (x) { return ANALYZER_SKIP.indexOf(x.rule) < 0; });\n    return out;', 'out = out.filter(function (x) { return ANALYZER_SKIP.indexOf(x.rule) < 0; });\n    return out.filter(function (x) { return !(x.rule === "agent_gender" && /कर देता \\/ देती हूँ/.test(text) && x.match === "देती हूँ"); });', 1, True)
save('npa', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes, second round: ok')
