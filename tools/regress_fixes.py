#!/usr/bin/env python3
"""Fixes from the full regression test (2026-12-23). Runs after review_fixes.py; every replacement is count-checked.
Default wording stays the same wherever the fault only showed with a changed setting."""
import json, os, re, sys
ENG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine')
esc = lambda s: json.dumps(s, ensure_ascii=False)[1:-1]
BAD = []
def load(w): return open(os.path.join(ENG, w + '.js'), encoding='utf-8').read()
def save(w, s): open(os.path.join(ENG, w + '.js'), 'w', encoding='utf-8').write(s)
def rep(s, a, b, n, who, raw=False):
    if not raw: a, b = esc(a), esc(b)
    c = s.count(a)
    if c != n: BAD.append(f'{who}: {c}x, expected {n}: {a[:110]}')
    return s.replace(a, b)
IF = lambda f, a, b='': f'[[IF {f}]]{a}[[ELSE {f}]]{b}[[ENDIF {f}]]' if b else f'[[IF {f}]]{a}[[ENDIF {f}]]'

# a heading typed in the client's own instructions must not open one of the prompt's five sections
SAFE = r""".replace(/^#{1,2}[ \t]+(?=(?:first|welcome|opening|initial)[ _-]*message|objectives?\b|response[ _-]*guidelines?|conversation[ _-]*(?:script|flow)|call[ _-]*script|faqs?\b|frequently|variables?\b)/gim,'### ')"""

# ───────────────────────── Pre Due ─────────────────────────
s = load('pdm'); R = lambda a, b, n, raw=False: rep(s, a, b, n, 'pdm', raw)
s = R("d.bot_pin=ag+'-'+ini+'-pdm-golden-v1.0';return d;}", r"""d.bot_pin=ag+'-'+ini+'-pdm-golden-v1.0';
  /* where the bot points a customer for help follows the Escalation settings */
  var eb=!!c.esc_branch,et=!!c.esc_tollfree,es=!!c.esc_supervisor&&!et,SUP='मैं supervisor का callback arrange कर देती हूँ';
  var J=function(b,t,j){return [eb&&b,et&&t].filter(Boolean).join(j||' या ')},two=eb||et;
  d.esc_short=[eb&&'branch',et&&'support',es&&'supervisor callback'].filter(Boolean).join('/');
  d.esc_lane=(two?'आप '+J('अपनी branch','हमारे customer care')+' से बात कर लीजियेगा, वो आपकी help कर देंगे':'')+(es?(two?', या ':'')+SUP+(two?'':', वो आपकी help कर देंगे'):'')+'।';
  d.esc_update=two?J('branch','customer care number')+' पे बात कर लीजियेगा':SUP;
  d.esc_dispute=(two?J('branch','हमारे customer care number')+' पे बात कीजिये, वो help कर देंगे':'')+(es?(two?', या ':'')+SUP+(two?'':', वो help कर देंगे'):'')+'।';
  d.esc_close1=et?' किसी मदद के लिए customer care number पे call कर लीजियेगा।':eb?' किसी मदद के लिए अपनी branch में बात कर लीजियेगा।':'';
  d.esc_close2=et?' किसी मदद के लिए हमारे customer care number पे बात कर सकते हैं।':eb?' किसी मदद के लिए अपनी branch में बात कर सकते हैं।':'';
  d.esc_paytail=et?', या हमारे customer care number पे बात कर सकते हैं':'';
  d.esc_medhelp=two?' और मदद चाहिए हो तो '+J('अपनी branch','हमारे customer care')+' से बात कर लीजियेगा।':'';
  d.esc_later=two?'जब चाहें '+J('branch','support')+' से करवा लीजियेगा':'जब चाहें तब करवा लीजियेगा';
  d.esc_privacy=two?'आप '+J('अपनी branch','हमारे customer care')+' से बात कर सकते हैं':SUP;
  d.esc_person=es?' If they ask for a supervisor or a manager: \"जी, '+SUP+', वो आपसे बात कर लेंगे।\"':'';
  return d;}""", 1, True)
s = R('इसके लिए आप अपनी branch या हमारे customer care से बात कर लीजियेगा, वो आपकी help कर देंगे।', 'इसके लिए {{esc_lane}}', 2)
s = R('acknowledge and route to branch/customer care.', 'acknowledge and route to {{esc_short}}.', 2)
s = R('ठीक है, समझ गयी। किसी मदद के लिए customer care number पे call कर लीजियेगा।', 'ठीक है, समझ गयी।{{esc_close1}}', 1)
s = R('ठीक है, समझ गयी। किसी मदद के लिए हमारे customer care number पे बात कर सकते हैं।', 'ठीक है, समझ गयी।{{esc_close2}}', 1)
s = R('update के लिए branch या customer care number पे बात कर लीजियेगा।', 'update के लिए {{esc_update}}।', 4)
s = R('तो please death certificate के साथ अपनी nearest {{entity_name}} branch चले जाइयेगा, वहाँ आगे की process में आपकी मदद कर दी जाएगी।',
      IF('esc_branch', 'तो please death certificate के साथ अपनी nearest {{entity_name}} branch चले जाइयेगा, वहाँ आगे की process में आपकी मदद कर दी जाएगी।',
         IF('esc_tollfree', 'तो please death certificate के लिए हमारे customer care number पे बात कर लीजियेगा, वहाँ आगे की process में आपकी मदद कर दी जाएगी।',
            'तो please death certificate तैयार रखियेगा, हमारे supervisor आपको call करके आगे की process में मदद कर देंगे।')), 2)
s = R(' और मदद के लिए branch या support।', '{{esc_medhelp}}', 3)
s = R('तो branch या हमारे customer care number पे बात कीजिये, वो help कर देंगे।', 'तो {{esc_dispute}}', 2)
s = R('acknowledge + branch/support redirect → CONCLUSION.', 'acknowledge + {{esc_short}} redirect → CONCLUSION.{{esc_person}}', 2)
s = R('privacy request के लिए support number …', 'privacy request के लिए {{esc_privacy}}।', 2)
s = R('जब चाहें branch या support से।', '{{esc_later}}।', 1)
s = R('[[IF app_pay]]{{app_name}} or [[ENDIF app_pay]]support.', '[[IF app_pay]]{{app_name}} or [[ENDIF app_pay]]' + IF('esc_tollfree', 'support', '{{esc_short}}') + '.', 1)
s = re.sub(r'(?<![\w/])branch/support(?![\w/])', '{{esc_short}}', s)
# the branch as a place to pay or register also goes when the branch is switched off
s = R('जब हो सके link या branch से कर दीजियेगा, या हमारे customer care number पे बात कर सकते हैं।', 'जब हो सके link' + IF('esc_branch', ' या branch') + ' से कर दीजियेगा{{esc_paytail}}।', 2)
s = R('say "branch से" in place of "link या branch से")', IF('esc_branch', 'say "branch से" in place of "link या branch से"', 'leave "link से" out') + ')', 2)
s = R('मैं एक link भिजवा दूँ, या branch से भी करवा सकते हैं?', 'मैं एक link भिजवा दूँ' + IF('esc_branch', ', या branch से भी करवा सकते हैं') + '?', 1)
s = R('मैं registration link भिजवा सकती हूँ, या branch से करवा सकते हैं; register होते ही next EMI अपने-आप कट जाएगी।', 'मैं registration link भिजवा सकती हूँ' + IF('esc_branch', ', या branch से करवा सकते हैं') + '; register हो जाने के बाद EMI auto-debit से होती है।', 1)
s = R('offer a link or the branch, never promise', 'offer a link' + IF('esc_branch', ' or the branch') + ', never promise', 1)
s = R('and [[IF app_pay]]App/[[ENDIF app_pay]]branch instead.', 'and ' + IF('app_pay', 'App' + IF('esc_branch', '/branch'), '{{esc_short}}') + ' instead.', 1)
s = R('[[IF app_pay]]App or [[ENDIF app_pay]]branch alternative.', IF('app_pay', 'App' + IF('esc_branch', ' or branch'), '{{esc_short}}') + ' alternative.', 1)
s = R('**SUPPORT NUMBER — SPOKEN ONLY HERE, ONLY WHEN ASKED.** Do NOT narrate the number in any other FAQ or redirect — say only "हमारे customer care number पे contact कर सकते हैं". Speak the digits ONLY if the customer explicitly asks for the number:',
      IF('esc_tollfree', '**SUPPORT NUMBER — SPOKEN ONLY HERE, ONLY WHEN ASKED.** Do NOT narrate the number in any other FAQ or redirect — say only "हमारे customer care number पे contact कर सकते हैं". Speak the digits ONLY if the customer explicitly asks for the number:'), 2)
# product name off means the product is never demanded
s = R(' · fail to name the loan product from @{{product_label}}', IF('say_product_label', ' · fail to name the loan product from @{{product_label}}'), 4)
s = R('- ALWAYS name the loan product from @{{product_label}} — "आपके @{{product_label}} की EMI". (Mandatory field; call fails if blank, so always present.)',
      '- ' + IF('say_product_label', 'ALWAYS name the loan product from @{{product_label}} — "आपके @{{product_label}} की EMI". (Mandatory field; call fails if blank, so always present.)', 'Do NOT name any loan product; say only "आपकी EMI" (product label suppressed by config).'), 1)
a = '`product_label` (MANDATORY — spoken in the opening & asks; call fails to initiate if blank), '
s = R(a, IF('say_product_label', a), 3)
s = R('# Priya — Variant', '# {{agent_name}} — Variant', 4)
# custom payment steps: 1, 2, 3, 4, 5 (was 1, 2, 5, 6, 7)
N = lambda std, own: IF('custom_journey', own, std)
s = R('ONE retry, with the line in step 6: that is the one resend, so step 6 is then used up.', f'ONE retry, with the line in step {N("6","4")}: that is the one resend, so step {N("6","4")} is then used up.', 1)
s = R('5. **On stated completion', N('5', '3') + '. **On stated completion', 2)
s = R("6. **Link didn't arrive (resend ONCE only)", N('6', '4') + ". **Link didn't arrive (resend ONCE only)", 1)
s = R("7. **Won't / can't do it now →**", N('7', '5') + ". **Won't / can't do it now →**", 1)
# its own rule: never promise that a debit will happen
s = R('फिर next EMI अपने-आप कट जाएगी और ये call भी नहीं आएँगे।', 'register हो जाए तो EMI auto-debit से होती है, हर बार अलग से नहीं करनी पड़ती।', 1)
s = R('आगे के लिए auto-debit register भी हो सकता है, फिर अपने-आप कट जाया करेगा।', 'आगे के लिए auto-debit register भी हो सकता है।', 1)
s = R("=====\\n'+c.client_local;", "=====\\n'+c.client_local" + SAFE + ";", 1, True)
save('pdm', s)

# ───────────────────────── Post Due, Broken Promise ─────────────────────────
for w in ('up', 'bptp'):
    s = load(w); R = lambda a, b, n=3, raw=False: rep(s, a, b, n, w, raw)
    T = 'toll-free number' if w == 'up' else 'customer support number'
    go = 'जाइये' if w == 'up' else 'जाइएगा'
    end = 'आगे की process complete हो सके।' if w == 'up' else 'आगे की process पूरी हो सके।'
    a = f'please death certificate के साथ nearest branch {go} ताकि {end}'
    s = R(a, IF('esc_branch', a, IF('esc_tollfree', f'please death certificate के लिए हमारे {T} {{{{support_number_spoken_hi}}}} पे call कर लीजिएगा ताकि {end}',
          'please death certificate तैयार रखिएगा, हमारे supervisor आपको call करके आगे की process में मदद कर देंगे।')))
    a = 'please nearest branch में जाइये — वहाँ details verify हो जाएँगी।'
    s = R(a, IF('esc_branch', a, IF('esc_tollfree', f'please हमारे {T} {{{{support_number_spoken_hi}}}} पे call कर लीजिए — वहाँ details verify हो जाएँगी।', 'हमारे supervisor आपको call करके details verify कर लेंगे।')))
    # "any amount": no promise that a small part protects the record or stops the calls
    a = 'इतने से आपका record बच जाएगा, penalty आगे नहीं बढ़ेगी, calls भी रुक जाएँगी। बाकी बाद में आराम से। करें?' if w == 'up' else 'इतने से record बच जाएगा, penalty आगे नहीं बढ़ेगी और calls भी रुक जाएँगी। बाकी बाद में। क्या करें?'
    s = R(a, IF('partial_any', 'जितना आज हो जाएगा, overdue उतना कम हो जाएगा। बाकी बाद में आराम से। करें?', a))
    # a three-day limit is asked for as a date, never read out as a window
    s = R('"अगले दो-तीन दिन में हो पाएगा?","दो-तीन दिन के अंदर की date बताइए।"', '"जल्दी से जल्दी किस तारीख तक हो पाएगा?","जल्दी की कोई पक्की date बताइए।"', 1, True)
    if w == 'bptp': s = R('=====\\n"+c.client_local', '=====\\n"+c.client_local' + SAFE, 1, True)
    if w == 'up':
        s = R('if(s.journey==="custom"&&parse', 'if(s.link&&s.journey==="custom"&&parse', 1, True)
        s = R('[[IF link_enabled]]link / [[ENDIF link_enabled]]branch / app. Out of scope', '{{ch_scope_on}}. Out of scope')
        s = R('  const cnt=1+(b?1:0)+(a?1:0),word', '  d.ch_scope_on=[d.link_enabled!==false&&"link",b&&"branch",a&&"app",c.cash_at_home&&!b&&!a&&"cash at home"].filter(Boolean).join(" / ")||"the escalation channel";\n  const cnt=1+(b?1:0)+(a?1:0),word', 1, True)
        i = s.index('Bucket 2 · DPD 61–90 band'); s = s[:i] + 'Bucket 2 · DPD 31–60 band' + s[i + len('Bucket 2 · DPD 61–90 band'):]
        s = R('Bucket 2 · DPD 61–90 band', 'Bucket 3 · DPD 61–90 band', 1)
        s = R('### PARTIAL / EMI-ONLY SALVAGE\n[[IF partial_salvage]]EMI-only', '[[IF partial_salvage]]### PARTIAL / EMI-ONLY SALVAGE\nEMI-only')
    else:
        s = R("if(s.journey==='custom'&&parse", "if(s.link!==false&&s.journey==='custom'&&parse", 1, True)
        a = 'exact details के लिए nearest branch visit कर सकते हैं।'
        s = R(a, IF('esc_branch', a, IF('esc_tollfree', 'exact details के लिए customer support number {{support_number_spoken_hi}} पे call कर सकते हैं।', 'exact details के लिए मैं supervisor का callback arrange कर देती हूँ।')))
        s = R('फिर भी doubt हो तो[[IF ch_app]] {{app_name}} app[[ENDIF ch_app]][[IF ch_branch]][[IF ch_app]] या[[ENDIF ch_app]] nearest branch[[ENDIF ch_branch]] से कर सकते हैं — पर',
              '[[IF ch_app]]फिर भी doubt हो तो {{app_name}} app[[IF ch_branch]] या nearest branch[[ENDIF ch_branch]] से कर सकते हैं — [[ELSE ch_app]][[IF ch_branch]]फिर भी doubt हो तो nearest branch से कर सकते हैं — [[ENDIF ch_branch]][[ENDIF ch_app]]पर')
        s = R('एक बार कर दीजिए।[[IF ch_branch]] या branch[[ENDIF ch_branch]][[IF ch_app]] या app[[ENDIF ch_app]] से।[[ELSE link_enabled]]',
              'एक बार कर दीजिए।[[IF ch_branch]] या branch[[IF ch_app]] या app[[ENDIF ch_app]] से।[[ELSE ch_branch]][[IF ch_app]] या app से।[[ENDIF ch_app]][[ENDIF ch_branch]][[ELSE link_enabled]]')
        s = R('only AFTER the field-visit consequence has already landed', 'only AFTER ' + IF('field_visit', 'the field-visit consequence has', 'the other consequences have') + ' already landed', 1)
    save(w, s)

# ───────────────────────── NPA ─────────────────────────
s = load('npa'); R = lambda a, b, n, raw=False: rep(s, a, b, n, 'npa', raw)
FM = lambda f, m: f'[[IF agent_gender__female]]{f}[[ELSE agent_gender__female]]{m}[[ENDIF agent_gender__female]]'
# calling hours: every fixed clock word follows the setting (default 9 AM to 7 PM reads as before)
s = R("    d.archetype = arch.id;\n", r"""    // clock words that depend on the calling hours
    (function () {
      var a = hhmmToMin(d.call_window_start), b = hhmmToMin(d.call_window_end); if (a === null || b === null || a >= b) { a = 540; b = 1140; }
      var last = Math.max(a, b - 60), at = function (t) { return Math.min(Math.max(t, a), last); }, hm = function (t) { return Math.floor(t / 60) + ":" + (t % 60 < 10 ? "0" : "") + t % 60; };
      var en = function (t) { return DERIVERS.en_words(hm(t)); }, n = Math.min(Math.max(600, a), b), hi = hoursHi(hm(n)), ne = en(n).replace(/ in the (\w+)$/, " the next $1");
      d.cw_changed = a !== 540 || b !== 1140;
      d.cw_end_word = en(b).replace(/ in the \w+$/, ""); d.cw_end_up = en(b).toUpperCase();
      d.cw_next_hi = hi; d.cw_next_en = ne;
      d.cw_noon = at(780) === 780 ? "एक बजे" : hoursHi(hm(at(780))); d.cw_eve = at(1020) === 1020 ? "पाँच बजे" : hoursHi(hm(at(1020))); d.cw_none = at(1080) === 1080 ? "छह बजे शाम" : hoursHi(hm(at(1080)));
    })();
    (function () {
      var on = function (v) { return v === true || v === "true"; }, w = [];
      if (on(d.pay_cash_partner)) w.push("the nearest " + d.cash_partner); if (on(d.pay_branch)) w.push("the nearest branch");
      if (on(d.pay_bbps)) w.push("BBPS in a UPI app"); if (on(d.pay_app)) w.push("the " + d.app_name);
      d.pay_ways_en = w.join("; ") || "the " + d.bank_name + " app";
    })();
    d.archetype = arch.id;
""", 1, True)
s = R('is the resolved time inside 8 AM to 7 PM?', 'is the resolved time inside ' + IF('cw_changed', '{{call_window_start_hours_en}} to {{call_window_end_hours_en}}', '8 AM to 7 PM') + '?', 2)
s = R('दोपहर becomes एक बजे, शाम becomes पाँच बजे, a specific time becomes a little before it, and nothing at all becomes छह बजे शाम. IF THEY WILL PAY AFTER SEVEN IN THE EVENING, no call today: "मैं अगले दिन सुबह दस बजे confirm',
      'दोपहर becomes {{cw_noon}}, शाम becomes {{cw_eve}}, a specific time becomes a little before it, and nothing at all becomes {{cw_none}}. IF THEY WILL PAY AFTER {{cw_end_up}}, no call today: "मैं अगले दिन {{cw_next_hi}} confirm', 6)
s = R('the next morning when they will pay after seven in the evening', 'the next morning when they will pay after {{call_window_end_en_words}}', 3)
s = R('(they pay after seven: ten the next morning)', '(they pay after {{cw_end_word}}: {{cw_next_en}})', 3)
s = R('(the next morning when they will pay after 7 PM)', '(the next morning when they will pay after {{call_window_end_hours_en}})', 2)
s = R('for the next morning when they pay after seven (HH:MM', 'for the next morning when they pay after {{cw_end_word}} (HH:MM', 2)
s = R('between nine in the morning and seven in the evening, then CLOSE_LATER', 'between {{call_window_start_en_words}} and {{call_window_end_en_words}}, then CLOSE_LATER', 1)
# "as soon as the customer speaks English": the LANGUAGE section says the same as the first rule
a0 = 'SWITCH FULLY TO ENGLISH ONLY WHEN THEY ASK YOU TO - "English में बात करो"'
z0 = 'Until they ask, every turn is in Hindi.'
i = s.find(esc(a0)); j = s.find(esc(z0), i) + len(esc(z0))
if s.count(esc(a0)) != 1 or j < i: BAD.append('npa: language block')
s = s[:i] + '[[IF language_switch__auto_detect]]' + esc('SWITCH TO ENGLISH when they speak three or four English words in a row, or ask for English; switch back to Hindi when they ask for Hindi or go back to speaking Hindi (CALL LANGUAGE, top of this prompt). Never switch for single English words: Hinglish is how these calls sound. NEVER ANNOUNCE THE SWITCH. If they ask for a language other than Hindi or English, the unsupported-language line below. The call language never changes because of their accent or the topic.') + '[[ELSE language_switch__auto_detect]]' + s[i:j] + '[[ENDIF language_switch__auto_detect]]' + s[j:]

# Waiver: a yes to the extra offer
s = R('\n\n4 - HOLD {{waiver_step_pct_number_hi}} - REBUTTALS, NOT NEW NUMBERS.', '\n\nIF THEY SAY YES to {{waiver_step_pct_number_hi}} percent - it still needs the central team\'s approval, so never say it is done: go straight to THE CAPTURE (6) with {{waiver_step_pct_number_hi}} as their number. Not 4, not 5.\n\n4 - HOLD {{waiver_step_pct_number_hi}} - REBUTTALS, NOT NEW NUMBERS.', 1)
i = s.find(esc(' NOTHING BELOW IN THIS PARAGRAPH IS USED.')); z = esc('whatever they then pay today is taken.'); j = s.find(z, i)
if i < 0 or not 0 < j - i < 1200: BAD.append('npa: leftover paragraph')
s = s[:i] + s[j + len(z):]
s = R('and no figure is ever said after "बाकी": \n\n', 'and no figure is ever said after "बाकी".\n\n', 1)
s = R('Bank ने तो इस पर छूट दे दी', '{{bank_name}} ने तो इस पर छूट दे दी', 2)
s = R('The settlement amount is too much - their number at once (File 4, 4.N), then rebuttals carrying the cards.', 'The settlement amount is too much - THE HAGGLE (File 4, 4.N): the problem question, one or two rebuttals carrying the cards, then the one extra offer; never their number first.', 1)
i = s.rfind(esc('NOTHING ELSE - no team call, no senior')); h, t = s[:i], s[i:]
t = t.replace(esc('NOTHING ELSE - no team call'), esc('Apart from THE CAPTURE line in File 4, 4.N (6) - the central team, and "हमारी team आपसे contact कर लेगी", exactly as written there - NOTHING ELSE: no team call'), 1)
t = t.replace(esc('WITH ONE EXCEPTION: when they say'), esc('WITH ONE EXCEPTION besides THE CAPTURE line: when they say'), 1); s = h + t

# Settlement
s = R('and THE OFFER DATE it must be paid by (spoken in full with the year), the letter on SMS', IF('payment_structure__two_shot', 'with NO date (THE OFFER DATE comes later, when they ask how long the offer runs, spoken in full with the year)', 'and THE OFFER DATE it must be paid by (spoken in full with the year)') + ', the letter on SMS', 1)
s = R('after both holds[[IF payment_structure__two_shot]] and the split[[ENDIF payment_structure__two_shot]] the agent makes', IF('payment_structure__two_shot', 'after the split', 'after both holds') + ' the agent makes', 1)
s = R('parts_ask (allowed, after both holds)', 'parts_ask (allowed, ' + IF('payment_structure__two_shot', 'after the split', 'after both holds') + ')', 1)
s = R('THE PARTS ASK before both holds[[IF payment_structure__two_shot]] and the split[[ENDIF payment_structure__two_shot]]', 'THE PARTS ASK before ' + IF('payment_structure__two_shot', 'the split', 'both holds'), 1)
s = R('आप सही कह रहे हैं, offer', 'आपकी बात सही है, offer', 6)
s = R('क्या आप कह रहे हैं कि वो अभी उपलब्ध नहीं हैं, या कुछ और हुआ है?" Then route', 'क्या इसका मतलब है कि वो अभी उपलब्ध नहीं हैं, या कुछ और हुआ है?" Then route', 1)
a = 'हम आपको कुछ समय बाद call करते हैं। आपका दिन शुभ हो।'
s = R(a, IF('callback_offer', 'हम आपको कुछ समय बाद call करते हैं। ') + 'आपका दिन शुभ हो।', 2)
s = R('ठीक है, बस इतना कर दीजिए - आज ही, free होकर। आज कितने बजे तक हो जाएगा?', 'ठीक है, free होकर आज ही कर दीजिए। आज कितने बजे तक हो जाएगा?', 2)
s = R('They want to pay in cash - File 5, CASH.', 'They want to pay in cash - ' + IF('pay_cash_partner', 'File 5, CASH.', IF('pay_branch', 'the nearest {{bank_name}} branch, in branch hours, then the ask.', 'cash is not taken on this call; the ways to pay are in STEP 5, then the ask.')), 3)
s = R('yes - the page takes any amount - but', 'yes' + IF('pay_link', ' - the page takes any amount') + ' - but', 2)

s = R('is आठ, ज़ीरो, नौ, ज़ीरो in Hindi', 'is आठ, शून्य, नौ, शून्य in Hindi', 1)
s = R('"तो पक्का कर लेते हैं, आप [the date, in words] तक [the amount, in words] रुपये pay कर देंगे, सही है?"', '"तो पक्का कर लेते हैं, [the date, in words] तक [the amount, in words] रुपये जमा हो जाएँगे, सही है?"', 1)

s = R('4. After both holds, THE PARTS ASK;', '4. After ' + IF('payment_structure__two_shot', 'the split', 'both holds') + ', THE PARTS ASK;', 1)
s = R('5. "आज पाँच हज़ार कर देते हैं" before any hold → taken', '5. "आज पाँच हज़ार कर देते हैं" before any ' + IF('payment_structure__two_shot', 'split', 'hold') + ' → taken', 1)
s = R('twice, both holds, no commitment → SETTLEMENT_REQUEST', 'twice, ' + IF('payment_structure__two_shot', 'the split made', 'both holds') + ', no commitment → SETTLEMENT_REQUEST', 1)
for w0 in ('how to pay it (', 'where to pay ('):
    i = s.find(esc(w0) + '[[IF pay_cash_partner]]'); j = s.find(' ) with', i)
    if i < 0 or not 0 < j - i < 900: BAD.append('npa: ' + w0); continue
    s = s[:i] + esc(w0) + '{{pay_ways_en}})' + s[j + 2:]
s = R('the next row: CARD 2 with THE PARTS ASK (4.A)', 'the next row: the next card with THE PARTS ASK (4.A)', 1)

# Legal
s = R('- A date on or before @{{offer_date}} and inside the PAYMENT DATE CEILING →', '- A date on or before @{{offer_date}} (the PAYMENT DATE CEILING does not apply here) →', 1)
s = R('- A date after @{{offer_date}} or past the ceiling → once:', '- A date after @{{offer_date}} → once:', 1)
s = R('A date on or before THE OFFER DATE and inside THE WINDOW →', 'A date on or before THE OFFER DATE (THE WINDOW does not apply) →', 1)
s = R('for a date on or before THE OFFER DATE and inside THE WINDOW (`amount_type` settlement)', 'for a date on or before THE OFFER DATE, even beyond THE WINDOW (`amount_type` settlement)', 1)
s = R('"पच्चीस तारीख तक कर देंगे" (inside THE WINDOW) → PTP', '"पच्चीस तारीख तक कर देंगे" (by THE OFFER DATE) → PTP', 1)
FULL = 'पूरे @{{pending_amount}} रुपये एक साथ जमा करने हैं।'
s = R('- Less than the pending amount → "और बाकी कब तक clear हो जाएगा?" [Wait] Take whatever they say. Ask once.',
      '- Less than the pending amount → ' + IF('part_payment', '"और बाकी कब तक clear हो जाएगा?" [Wait] Take whatever they say. Ask once.', f'once: "{FULL} किस तारीख तक हो जाएगा?" [Wait] → the full amount → full → still less → never accept it: intent = refused → STEP 4B.'), 1)
s = R('the amount isn\'t clear → "उस दिन कितना amount जमा होगा?" [Wait] Repeat the figure once in words to confirm. Never accept, reject or negotiate it.',
      'the amount isn\'t clear → ' + IF('part_payment', '"उस दिन कितना amount जमा होगा?" [Wait] Repeat the figure once in words to confirm. Never accept, reject or negotiate it.', '"पूरे @{{pending_amount}}, सही?" [Wait]'), 1)
s = R('"पूरे @{{pending_amount}}, सही?" [Wait] → yes → full → no → ask the amount as above.', '"पूरे @{{pending_amount}}, सही?" [Wait] → yes → full → no → ' + IF('part_payment', 'ask the amount as above.', 'the line above for less than the pending amount.'), 1)
s = R('payment कीजिए। कितना जमा होगा?', IF('part_payment', 'payment कीजिए। कितना जमा होगा?', 'पूरा payment कीजिए। कितने बजे तक?'), 2)
s = R('आज payment कीजिए, कितना जमा होगा?', IF('part_payment', 'आज payment कीजिए, कितना जमा होगा?', 'आज पूरा payment कीजिए, कितने बजे तक?'), 2)
s = R('"कितने बजे तक?", "कितना जमा होगा?", "कौन सी तारीख?"', '"कितने बजे तक?", ' + IF('part_payment', '"कितना जमा होगा?", ') + '"कौन सी तारीख?"', 1)
s = R('"कोई बात नहीं जी। उनसे बात करने के लिए कौन सा time सही रहेगा?" [[IF callback_offer]][Wait] → PATH D (identity not confirmed).[[ELSE callback_offer]]→ STEP 6 (close 2), without asking for a time.[[ENDIF callback_offer]]',
      '"कोई बात नहीं जी।' + IF('callback_offer', ' उनसे बात करने के लिए कौन सा time सही रहेगा?" [Wait] → PATH D (identity not confirmed).', '" → STEP 6 (close 2), without asking for a time.'), 1)

# Recover overdue EMIs: "minus four" leaves four EMIs unpaid
s = R('the minimum by the last payment day brings the overdue back under three months,', IF('min_offset__4', 'the minimum by the last payment day only stops the overdue from growing,', 'the minimum by the last payment day brings the overdue back under three months,'), 1)

s = R('if the minimum comes in this month, their account can come out of it.', 'if ' + IF('min_offset__4', 'the full overdue', 'the minimum') + ' comes in this month, their account can come out of it.', 1)
s = R('ये इस महीने आ गया तो आपका account उस दायरे से बाहर आ सकता है।', IF('min_offset__4', 'पूरा overdue', 'ये') + ' इस महीने आ गया तो आपका account उस दायरे से बाहर आ सकता है।', 1)

# values that can never be right are stopped on the form
s = R('    var rules = (schema.rules || []).concat(arch.rules || []);\n', r"""    if (mine.indexOf("toll_free") >= 0 && isVisible(schema, "toll_free", d) && truthy(d.toll_free)) {
      var _tf = str(d.toll_free);
      if (/[^\d\s\-\/,.+()]/.test(_tf) || _tf.replace(/\D/g, "").length < 3) out.push({ rule: "phone", severity: "error", file: null, field: "toll_free", msg: "Customer-care number: enter the full number, using digits only" });
    }
    ["waiver_step_pct", "waiver_capture_max_pct", "waiver_far_pct"].forEach(function (id) {
      if (mine.indexOf(id) < 0 || !isVisible(schema, id, d) || !truthy(d[id])) return;
      var p = str(d[id]).trim(); if (!/^\d+(\.\d+)?$/.test(p) || +p <= 0 || +p > 100) out.push({ rule: "percent", severity: "error", file: null, field: id, msg: (fields[id].label || id) + ": enter a percentage from 1 to 100" });
    });
    if (mine.indexOf("call_window_end") >= 0) {
      var _ca = hhmmToMin(d.call_window_start), _cb = hhmmToMin(d.call_window_end);
      if (_ca !== null && _cb !== null && _ca >= _cb) out.push({ rule: "call_order", severity: "error", file: null, field: "call_window_end", msg: "Calls allowed until: must be after the start time" });
    }
    var rules = (schema.rules || []).concat(arch.rules || []);
""", 1, True)
s = R('var BLOCKING_RULES = ["branch_hours",', 'var BLOCKING_RULES = ["phone", "percent", "call_order", "branch_hours",', 1, True)
# "5A. THE LINK" is a step
s = R('    while ((m = reSecDef.exec(all)))', '    var reSubDef = /^[ \\t>*#-]*(\\d+[A-Z])\\.[ \\t]/gm; while ((m = reSubDef.exec(all))) defs.step[m[1]] = 1;\n    while ((m = reSecDef.exec(all)))', 1, True)
save('npa', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes: ok')
