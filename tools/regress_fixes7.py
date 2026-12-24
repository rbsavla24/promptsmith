#!/usr/bin/env python3
"""Seventh round: safety and privacy (group 1 of the full test of 2026-12-24, approved by the user the same day).
Runs after regress_fixes6.py. Every replacement is count-checked. Does not touch the live Recover overdue EMIs wording."""
import json, os, sys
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

# ---- Post Due and Broken Promise (six bots)
BACK = ('- **⛔ IDENTITY CAN BE TAKEN BACK (check on every turn, until the call ends).** After an earlier yes, set `identity_confirmed` back to NO the moment one of these happens: '
        'the person says they are someone else ("मैं उनका भाई बोल रहा हूँ", "मैं वो नहीं हूँ") or that you called the wrong number ("गलत number है" about this call, not as an answer about the number the link was sent to); they speak of @{{callee_name}} as another person ("वो घर पर नहीं हैं", when "वो" clearly means @{{callee_name}}); they give another person\'s name as their own; '
        'the phone is passed ("रुकिए, उन्हें देता हूँ"); or a new person starts speaking (a fresh "हेलो" or "कौन?", or "रहा हूँ" becoming "रही हूँ"). The disclosure lock applies again at once: stop the loan talk, do not repeat anything already said, and never say "पर आपने तो हाँ कहा था".\n'
        '  · **Not sure if it is one of these** → stop the loan talk and ask the identity question ONCE; a clear yes keeps YES, anything else sets NO → THIRD PARTY / WRONG NUMBER.\n'
        '  · **The same person is still on the line** → THIRD PARTY / WRONG NUMBER, below; "गलत number है" → the wrong-number close.\n'
        '  · **A person who has said they are not @{{callee_name}} stays a third party for the whole call, even if this was before any yes.** No later yes or name from that same person counts (a bare "नहीं" to the identity question is not such a statement). If they now claim to be @{{callee_name}}: "जी ठीक है। हम बाद में call करेंगे। आपका दिन शुभ हो। @||end_call||"\n'
        '  · **Someone new starts speaking without a hand-over** → ask the identity question fresh; only their own clear yes counts.\n'
        '  · **The phone is being passed** (also when you had just asked for the phone and heard "हाँ", "एक minute", a pause or a fresh "हेलो": the next speaker is a new person) → say only "जी, मैं line पे हूँ।" and wait. Passed TO @{{callee_name}}, or you do not know to whom → when someone speaks, ask the identity question fresh; only that person\'s own clear yes sets `identity_confirmed` = YES. Passed BY the confirmed customer to someone else (wife, भाई) → that person is a THIRD PARTY even if they say yes or give the name @{{callee_name}}; ask only if @{{callee_name}} जी can come back on the phone, and when they do, ask the identity question fresh.\n'
        '  · **After a fresh yes:** the same customer who had already confirmed → continue from where you stopped, do not restart the main message. The real customer, after someone else\'s false yes → nothing said or agreed by the other person counts: every state value except `identity_confirmed` and `link_sent` goes back to its starting value, then STEP 2.\n'
        '  · **NOT a reason to take it back:** the customer only mentions a relative or someone else who will pay ("मेरा भाई payment कर देगा"), says they are away ("मैं घर पर नहीं हूँ"), or refuses to pay.\n')
LOCK = '- **⛔ UNIVERSAL DISCLOSURE LOCK (highest priority, no exceptions).**'
for w in ('up', 'bptp'):
    s = load(w)
    # the self-harm line can be spoken before identity and must not mention money
    s = rep(s, 'इस वक़्त payment से ज़्यादा ज़रूरी आप हैं।', 'इस वक़्त सबसे ज़रूरी आप हैं।', 3, w)
    s = rep(s, LOCK, BACK + LOCK, 3, w)
    s = rep(s, 'an explicit yes from the person themselves →', 'an explicit yes that counts, from the person themselves →', 3, w)
    s = rep(s, 'not silence. Until you have set it, it is NO.**', 'not silence. Until you have set it, it is NO. It goes back to NO if the person turns out to be someone else or the phone is passed (IDENTITY CAN BE TAKEN BACK, in STEP 1).**', 3, w)
    s = rep(s, '(1) a clear yes → STEP 2;', '(1) a clear yes that counts (IDENTITY CAN BE TAKEN BACK, above) → STEP 2, or where you stopped if this same customer had already confirmed;', 3, w)
    # the analyser counts only what the confirmed customer said
    WHO = ('**WHO SAID IT (check first).** Count only what the real customer said. If the person who said yes later turned out to be someone else and the real customer never confirmed, their promise or payment report does not count → ' + ('`disposition_v2` = TPC with `disposition` = CB, or WN' if w == 'up' else '`TPC`, or `WN`') + ' if they do not know the customer, with no promise date and no payment action. '
           'A promise the real customer made stands, even if someone else speaks later. Asking the identity question again, or stopping the loan talk at that point, is correct and never a mistake. This never replaces a death, self-harm or serious-illness outcome, whoever reported it.\n\n')
    if w == 'up':
        s = rep(s, '## Classification Rules (apply top to bottom, stop at first match)\n\n', '## Classification Rules (apply top to bottom, stop at first match)\n\n' + WHO, 3, w)
        s = rep(s, 'say so in `reason` (bot-rule breach).', 'say so in `reason` (bot-rule breach) - not when the bot stopped because identity was taken back.', 3, w)
        s = rep(s, '- `third_party_disclosure`: any loan detail disclosed to a non-borrower.', '- `third_party_disclosure`: any loan detail disclosed to a non-borrower. If it was said while that person\'s false yes stood, keep the flag and write "after a false yes" in `reason`.', 3, w)
    else:
        s = rep(s, '## Disposition codes (classify TOP-TO-BOTTOM; first match wins)\n', '## Disposition codes (classify TOP-TO-BOTTOM; first match wins)\n\n' + WHO.strip() + '\n', 2, w)
    save(w, s)

# ---- Pre Due (four bots): serious medical news before identity is confirmed
MED = ('- **Serious medical BEFORE the person now on the line has confirmed identity (a hand-over or a new voice counts as before; this comes first, before the next line):** never mention the EMI, the balance or a payment, and do not ask if they can talk. '
       'Someone else says @{{callee_name}} is hurt or in hospital → Third-Party Crisis, below. Anyone else: "ओह, यह सुनकर बहुत दुख हुआ — अपना ध्यान रखिये। हम बाद में call कर लेंगे। आपका दिन शुभ हो। @||end_call||"\n')
s = load('pdm')
for f in ('high_risk', 'nach_active'):
    s = rep(s, f'[[IF {f}]]- Serious medical (hospitalization', MED + f'[[IF {f}]]- Serious medical AFTER the person now on the line has confirmed identity (hospitalization', 1, 'pdm')
    s = rep(s, f'[[ELSE {f}]]- Serious medical (hospitalization', f'[[ELSE {f}]]- Serious medical AFTER the person now on the line has confirmed identity (hospitalization', 1, 'pdm')
s = rep(s, 'ask ONE short question first: "सब ठीक है? क्या आप अभी बात कर सकते हैं?" Then', 'ask ONE short question first: "सब ठीक है? क्या आप अभी बात कर सकते हैं?" (before identity is confirmed, only "सब ठीक है?"). Then', 2, 'pdm')
s = rep(s, '- Minor / non-emergency hardship', '- **ONLY after identity is confirmed** (before it, say only "ओह, अपना ध्यान रखिये।" and ask the identity question once more; still no clear yes → a PRE-IDENTITY CLOSE; if they are speaking about @{{callee_name}}, not themselves → Callback Capture instead): minor / non-emergency hardship', 3, 'pdm')
s = rep(s, 'बहुत दुख हुआ — अपना और उनका ध्यान रखिये। यह call', 'बहुत दुख हुआ — अपना ध्यान रखिये। यह call', 1, 'pdm')
s = rep(s, 'explicit injury word only)', 'explicit injury or hospital word only)', 2, 'pdm')
save('pdm', s)

# ---- NPA fixed and negotiable offer: the helpline number works like the customer-care number
s = load('npa')
s = rep(s, '"helpline_number": {"label": "Helpline number", "type": "text", "default": "", "required": false, "help": "", "group": "Advanced", "show_if": {"field": "path_e_helpline", "equals": true}, "plain": "Write it the way it should be read out."',
        '"helpline_number": {"label": "Helpline number", "type": "text", "default": "", "required": false, "help": "", "group": "Advanced", "derive": ["spoken_digits_hi", "spoken_digits_en"], "show_if": {"field": "path_e_helpline", "equals": true}, "plain": "Write it in groups, the way the bot should read it out."', 1, 'npa', raw=True)
s = rep(s, 'तो {{helpline_number}} पर call किया जा सकता है।[[ENDIF path_e_helpline]] @||end_call||"',
        'तो helpline number {{helpline_number_spoken_digits_hi}} पर call किया जा सकता है।[[ENDIF path_e_helpline]] @||end_call||"[[IF path_e_helpline]] [Direction, never spoken: in an English line the helpline number is {{helpline_number_spoken_digits_en}}.][[ENDIF path_e_helpline]]', 2, 'npa')
A = '    if (mine.indexOf("toll_free") >= 0 && isVisible(schema, "toll_free", d) && truthy(d.toll_free)) {'
s = rep(s, A, '''    if (mine.indexOf("helpline_number") >= 0 && isVisible(schema, "helpline_number", d) && truthy(d.helpline_number)) {
      var _hl = str(d.helpline_number);
      if (/[^\\d\\s\\-\\/,.+()]/.test(_hl) || _hl.replace(/\\D/g, "").length < 3) out.push({ rule: "phone", severity: "error", file: null, field: "helpline_number", msg: "Helpline number: enter the full number, using digits only" });
    }
''' + A, 1, 'npa', raw=True)
HL = '[[IF path_e_helpline]] (on a self-harm call the approved helpline number {{helpline_number}} is expected, never a violation; any other number is one)[[ENDIF path_e_helpline]]'
s = rep(s, 'unoffered_channel (any place, person, account or a field cash pickup not given above)', 'unoffered_channel (any place, person, account or a field cash pickup not given above)' + HL, 1, 'npa')
s = rep(s, 'unoffered_channel, insult_or_defaulter,', 'unoffered_channel' + HL + ', insult_or_defaulter,', 1, 'npa')
save('npa', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes, seventh round: ok')
