#!/usr/bin/env python3
"""Eighth round, Post Due and Broken Promise (group 2 of the full test of 2026-12-24, approved by the user the same day):
wrong promises and wrong facts. Runs after regress_fixes7.py. Every replacement is count-checked."""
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
def inside(s, name, edits, who):
    """edits in one template only (the same sentence also stands in templates that must keep it)"""
    m = re.search(r'\b' + name + r'\s*[:=]\s*"(?:[^"\\]|\\.)*"', s)
    if not m: BAD.append(f'{who}: template {name} not found'); return s
    t = m.group(0)
    for a, b, n in edits: t = rep(t, a, b, n, f'{who} {name}')
    return s[:m.start()] + t + s[m.end():]
def IF(f, a, b=''): return f'[[IF {f}]]{a}[[ELSE {f}]]{b}[[ENDIF {f}]]' if b else f'[[IF {f}]]{a}[[ENDIF {f}]]'
def ONLINE(a, b=''): return IF('link_enabled', a, IF('ch_app', a, b)) if b else f'[[IF link_enabled]]{a}[[ELSE link_enabled]][[IF ch_app]]{a}[[ENDIF ch_app]][[ENDIF link_enabled]]'

# ---- cash: what the bot says and does when cash is asked for (STEP 3E, the no-link STEP 3A-NOW, STEP 5, the FAQ)
def ANY(a, b): return IF('link_enabled', a, IF('ch_app', a, IF('ch_branch', a, b)))   # b: home pickup is the only way to pay
def TWO(a, b): return IF('ch_app', a, IF('ch_branch', a, b))                           # no link: pickup next to app or branch / pickup alone
ONL = IF('link_enabled', 'the link' + IF('ch_app', ' or the app'), 'the app')
LATEST_T = '**Their LATEST choice of how to pay decides, in every step: a yes to ' + ONL + ', or asking for it, replaces an earlier choice of ' + IF('ch_branch', 'the branch' + IF('cash_at_home', ' or home pickup'), 'home pickup') + ', and the other way round. Never send them back to a way they have dropped.**\n'
LATEST = ONLINE(IF('ch_branch', LATEST_T, IF('cash_at_home', LATEST_T)))
OLD_Q = {'up': ' आज हो पाएगा?', 'bptp': ' आज कर पाएंगे?'}
NOTE_Q = 'request note कर दूँ?'
PART = IF('partial_any', '[the amount they agreed to]', '@{{emi_amount}}')
OLD_NEXT = ('" [Wait] → today/now → they pay in cash: [[IF link_enabled]]do not send the link; [[ENDIF link_enabled]][[IF ch_branch]]give the branch hours if the branch is the way, [[ENDIF ch_branch]]then STEP 5; within-ceiling date → [DEFERRAL_HANDLER]. '
            '[[IF ch_branch]]**BRANCH HOURS:** whenever branch is the chosen PAYMENT route, state {{branch_hours_en}}: ')
NEXT = '" [Wait]' + IF('ch_branch',
    IF('cash_at_home', ' → branch, no day named → "आज जा पाएंगे?" [Wait]') + ' → today, at the branch → ' + IF('link_enabled', 'do not send the link; ') + 'then STEP 5, "No date locked"; ' + IF('cash_at_home', 'home pickup → HOME PICKUP, below; not clear which → ask once "घर पर cash pickup, या branch?"; '),
    IF('cash_at_home', ' → cash at home → HOME PICKUP, below; ' + ONLINE('online → STEP 3A-NOW; not clear which → ask once "घर पर cash pickup, या {{online_hi}} से?"; '),
       ' → today/now → STEP 3A-NOW; they can pay only in cash → STEP 4; ')) + 'within-ceiling date → [DEFERRAL_HANDLER].' + \
  IF('cash_at_home', '\n**HOME PICKUP** (nothing is booked on this call: never promise a day or a time for the visit, and never send the link for it)**:** '
     + 'a yes to any line that offers to note a pickup request comes here too. They name a later day → [DEFERRAL_HANDLER], ' + IF('accept_ptp', 'then the home pickup line in STEP 5', 'and its no-date close if they hold that day: never note a request for a later day') + '. Otherwise: '
     + '"ठीक है जी। आप घर पर किस time मिलेंगे?" [Wait] → "जी, घर पर cash pickup की request मैंने note कर ली है। executive कब आएँगे, ये अभी पक्का नहीं कह सकती। आज तक का total @{{total_due}} है, उतना cash तैयार रखिएगा।"'
     + IF('partial_salvage', ' (they agreed to a part in STEP 4B → in place of the last sentence: "' + PART + ' cash तैयार रखिएगा।")')
     + ' EN: "I\'ve noted your request for a cash pickup at home. I can\'t confirm yet when our executive will come. The total as of today is @{{total_due}}, so please keep that much cash ready."' + IF('partial_salvage', ' (a part agreed in STEP 4B → in place of the last sentence: "Please keep ' + PART + ' ready in cash.")') + ' → STEP 5, "No date locked".') + \
  IF('ch_branch', '\n**BRANCH CLOSED (wins over every line that sends them to the branch अभी or आज, in any step or FAQ):** use the time in @((greetings.date)) if it carries one; if it does not, never guess the time: say the hours and let them tell you. If today\'s branch hours ({{branch_hours_en}}) are over, or they tell you the branch is shut today, never ask for the branch today and never accept it for today. Say instead: "जी, आज तो branch बंद है। '
     + IF('cash_at_home', 'घर पर cash pickup हो सकता है' + ONLINE(', या {{online_hi}} से कर सकते हैं') + '। ' + ONLINE('कौन सा ठीक रहेगा?', 'वो ठीक रहेगा?') + '" [Wait] → pickup → HOME PICKUP; ' + ONLINE('online → STEP 3A-NOW; ') + 'only the branch → "तो branch किस दिन जा पाएंगे?" [Wait]',
          ONLINE('आज ही {{online_hi}} से हो सकता है, कर दें?" [Wait] → yes → STEP 3A-NOW; only the branch → "तो branch किस दिन जा पाएंगे?" [Wait]', 'branch किस दिन जा पाएंगे?" [Wait]'))
     + ' → set `furthest_ask` = +0 and do not ask for आज again; a day the branch is open → [DEFERRAL_HANDLER]. EN: "The branch is closed for today. ' + IF('cash_at_home', 'We can collect the cash from your home' + ONLINE(', or you can pay online') + '. ' + ONLINE('Which one suits you?', 'Would that work?'), ONLINE('You can still pay online today. Shall we do that?', 'Which day can you go?')) + '"'
     + '\n  **Every later ask on this call' + IF('link_enabled', ', while the branch is the only way they will pay', IF('ch_app', ', while the branch is the only way they will pay', IF('cash_at_home', ', while the branch is the only way they will pay'))) + '** (STEP 2, 3B–3D, [DEFERRAL_HANDLER], STEP 4, 4B, rebuttals, FAQs, the pivot): this wins over "the pay-now rungs always ask for today". Wherever a line asks for आज or अभी, still say the rest of it, the overdue and the amount at STEP 2 included, but leave out the words about आज and अभी and end with "branch किस दिन जा पाएंगे?" (EN: "Which day can you go to the branch?"), or, when they have already refused to name a day, "branch खुलने पर जल्द से जल्द कर देंगे ना?". Never say how many days you may allow. Any day they name → PTP DATE DECISION.' + ONLINE(' Before that, or once they choose another way, a line that names the branch next to another way → name only the other way.', IF('cash_at_home', ' Before that, offer the home pickup, not the branch.'))) + \
  '\n[[IF ch_branch]]**BRANCH HOURS:** whenever branch is the chosen PAYMENT route, state {{branch_hours_en}} (the STEP 3E line already says them: do not repeat). A time they give for the visit, on any day, that is outside these hours → say the line and ask "उस बीच किस time जा पाएंगे?" [Wait]: '
HOURS = ', branch {{branch_hours_hi}} तक खुली रहती है'

PICK5 = ('\n- **Their latest choice is home cash pickup' + ANY('', ' (here it is the only way)') + ' → say this in place of the line above, and send no link** (pay-time after 7 PM: the same reminder swap)**:** "ठीक है जी, तो [the date] को आप payment घर पर cash में कर देंगे। मैं उस दिन [specific clock time] एक reminder call कर लूँगी। '
         'executive कब आएँगे, ये अभी पक्का नहीं कह सकती। आज तक का total @{{total_due}} है, cash तैयार रखिएगा। कोई और query है जिसमें मैं help कर सकूँ?"'
         + IF('partial_salvage', ' (they agreed to a part in STEP 4B → in place of the total sentence: "' + PART + ' cash तैयार रखिएगा।")')
         + ' EN: "Alright, so you will pay in cash at home on [the date]. I will give you a reminder call that day at [specific clock time]. I can\'t confirm yet when our executive will come. The total as of today is @{{total_due}}, so please keep the cash ready. Is there anything else I can help you with?"'
         + IF('partial_salvage', ' (a part agreed in STEP 4B → in place of the total sentence: "Please keep ' + PART + ' ready in cash.")') + ' [Wait]')

# ---- a supervisor's call: no day, no time, and written down for the team
SUP_SCOPE = '[[IF esc_supervisor]] (supervisor callback on request)[[ENDIF esc_supervisor]]'
SUP_SCOPE2 = '[[IF esc_supervisor]] (supervisor callback on request: say only that a supervisor will call, never which day or what time; asked when → "जी, पक्का time अभी नहीं बता सकती, पर आपकी request मैंने note कर ली है।")[[ENDIF esc_supervisor]]'
def ANA(f): return (IF('esc_supervisor', f'**Supervisor call:** whenever the bot says a supervisor will call, to anyone on the line and whatever the disposition, add "supervisor callback promised" and the topic to `{f}`, so that the team can arrange it. It is not the bot\'s own reminder call: never put it in `callback_date` or `callback_time`.\n\n')
                  + IF('cash_at_home', f'**Home cash pickup:** when the customer chooses it, and the bot notes the request or locks a date for it, add "home cash pickup requested", the time they gave and the amount the bot asked them to keep ready' + IF('partial_salvage', ' (the EMI or part amount if they agreed to a part, not the full total)') + f' to `{f}`, so that the team can arrange it. Nothing is booked on the call. If they later chose another way to pay, do not add it: write "home cash pickup cancelled" and the way they chose.' + IF('accept_ptp', '', ' They wanted it for a later day and the bot closed without noting a request → add "wants home cash pickup" and the day instead.') + IF('link_enabled', ' The bot sends no link for a pickup: never record one as sent unless the transcript shows it.') + '\n\n'))

JS_ONLINE = 'function onlineHi(d){var a=[];if(d.link_enabled!==false)a.push(d.gateway_incall===false?"call के बाद आने वाले link":"link");if(d.ch_app)a.push("app");return a.join(" या ");}\n'
OLD_TAIL = '''else if(d.esc_supervisor){tail=" और अगर cash ही देना हो तो मैं आपकी request एक supervisor को दे देती हूँ, वो callback करके arrange कर देंगे।";}else if(d.esc_tollfree){tail=" और अगर cash ही देना हो तो हमारे toll-free "+(d.support_number_spoken_hi||"")+" पे call करके arrange कर सकते हैं।";}else{tail=" और अगर cash ही देना हो तो nearest branch में बात कर सकते हैं।";}'''
NEW_TAIL = '''else{var on=onlineHi(d);return "जी, cash में payment का option नहीं है"+(on?" — "+on+" से घर बैठे कर सकते हैं।":"।");}'''

for w in ('up', 'bptp'):
    s = load(w)
    # cash is off: say so, offer what is on
    s = rep(s, OLD_TAIL, NEW_TAIL, 1, w, raw=True)
    s = rep(s, 'function computeCashFallback(d){', JS_ONLINE + 'function computeCashFallback(d){', 1, w, raw=True)
    s = rep(s, 'd.cash_fallback=computeCashFallback(d);', 'd.cash_fallback=computeCashFallback(d);d.online_hi=onlineHi(d);', 1, w, raw=True)
    s = rep(s, OLD_Q[w] + OLD_NEXT, IF('cash_at_home', IF('ch_branch', ' कौन सा ठीक रहेगा?', ' ' + NOTE_Q), OLD_Q[w]) + NEXT, 3, w)
    if w == 'up':
        s = rep(s, 'या आप nearest branch पे जमा कर सकते हैं।[[ELSE cash_at_home]]जी, cash nearest branch पे जमा कर सकते हैं।', 'या आप nearest branch पे जमा कर सकते हैं' + HOURS + '।[[ELSE cash_at_home]]जी, cash nearest branch पे जमा कर सकते हैं' + HOURS + '।', 3, w)
    else:
        s = rep(s, 'cash आप nearest branch पे जमा कर सकते हैं[[IF cash_at_home]], या', 'cash आप nearest branch पे जमा कर सकते हैं' + HOURS + '[[IF cash_at_home]], या', 3, w)
    s = rep(s, '{{cash_fallback}}[[ENDIF ch_branch]]" → pivot.', '{{cash_fallback}}[[ENDIF ch_branch]]" → pivot; they want to pay in cash → STEP 3E.', 3, w)
    # paying today with no link: pickup has its own line, the branch only while it is open
    s = rep(s, ', या nearest branch जाकर आज ही[[ENDIF ch_branch]]।[[ELSE ch_app]][[IF ch_branch]]आप nearest branch जाकर आज ही कर दीजिए।[[ELSE ch_branch]]',
            ', या nearest branch जाकर आज ही[[ENDIF ch_branch]]।' + IF('cash_at_home', ' या घर पर cash pickup हो सकता है।') + '[[ELSE ch_app]][[IF ch_branch]]आप nearest branch जाकर आज ही कर दीजिए।' + IF('cash_at_home', ' या घर पर cash pickup हो सकता है।') + '[[ELSE ch_branch]]', 3, w)
    s = rep(s, ', or at your nearest branch today[[ENDIF ch_branch]].[[ELSE ch_app]][[IF ch_branch]]Please pay at your nearest branch today.[[ELSE ch_branch]]',
            ', or at your nearest branch today[[ENDIF ch_branch]].' + IF('cash_at_home', ' Or our executive can collect the cash from your home.') + '[[ELSE ch_app]][[IF ch_branch]]Please pay at your nearest branch today.' + IF('cash_at_home', ' Or our executive can collect the cash from your home.') + '[[ELSE ch_branch]]', 3, w)
    # two ways on: ask which one; pickup alone: offer to note a request
    s = rep(s, '[[IF cash_at_home]]हमारे executive आपके घर आकर cash collect कर सकते हैं।[[ELSE cash_at_home]]{{cash_fallback}}[[ENDIF cash_at_home]][[ENDIF ch_branch]][[ENDIF ch_app]] हो जाने पर हमें पता चल जाएगा; कोई दिक्कत आए तो हम call करके बता देंगे।"',
            '[[IF cash_at_home]]हमारे executive आपके घर आकर cash collect कर सकते हैं।[[ELSE cash_at_home]]{{cash_fallback}}[[ENDIF cash_at_home]][[ENDIF ch_branch]][[ENDIF ch_app]]' + IF('cash_at_home', TWO(' कौन सा ठीक रहेगा?', ' ' + NOTE_Q), ' हो जाने पर हमें पता चल जाएगा; कोई दिक्कत आए तो हम call करके बता देंगे।') + '"', 3, w)
    s = rep(s, ' We’ll know once it’s done; if anything goes wrong we’ll call you." → STEP 5 (query check, then close).',
            IF('cash_at_home', TWO(' Which one suits you?', ' Shall I note a request?') + '" [Wait] → home pickup → HOME PICKUP in STEP 3E' + TWO('; the other way → STEP 5, "No date locked". They have already said which way → do not ask again, go straight there.', '.'), ' We’ll know once it’s done; if anything goes wrong we’ll call you." → STEP 5 (query check, then close).'), 3, w)
    # every road into 3A-NOW: a customer who chose cash gets no link
    GATE = LATEST + IF('cash_at_home', ANY('**Their latest choice is home cash pickup → HOME PICKUP in STEP 3E, not the steps below.**', '**Home cash pickup is the only way → HOME PICKUP in STEP 3E, not the line below.**') + '\n') \
         + IF('ch_branch', IF('link_enabled', '**Their latest choice is the branch → do not send the link; branch hours over or branch shut today → BRANCH CLOSED in STEP 3E; otherwise the BRANCH HOURS line there if not yet said, then STEP 5, "No date locked".**\n', '**Paying at the branch, and its hours are over or it is shut today → BRANCH CLOSED in STEP 3E first.**\n'))
    H = '### STEP 3A-NOW — Customer will pay '
    for tail in ('now (CO-GUIDED, BLIND BOT)\n', ('now/today ' if w == 'up' else '') + '(POST-CALL LINK, BLIND BOT)\n', 'now/today (NO PAYMENT LINK — other channels, BLIND BOT)\n'):
        s = rep(s, H + tail, H + tail + GATE, 3, w)
    CASHROUTE = IF('cash_at_home', '; latest choice home cash pickup → HOME PICKUP in STEP 3E') + IF('ch_branch', '; latest choice the branch → the BRANCH HOURS line in STEP 3E if not yet said, then STEP 5, "No date locked"' + IF('link_enabled', ', no link') + ' (closed today → BRANCH CLOSED there)')
    s = rep(s, '- Agrees today/now → STEP 3A-NOW.', '- Agrees today/now → STEP 3A-NOW' + CASHROUTE + '.', 6, w)
    rem = 'penalty' if w == 'up' else 'remaining'
    s = rep(s, 'and never reject a small amount**; note ' + rem, 'and never reject a small amount**' + CASHROUTE + '; note ' + rem, 3, w)
    s = rep(s, ' for @{{emi_amount}}; note ' + rem, ' for @{{emi_amount}}' + CASHROUTE + '; note ' + rem, 3, w)
    # no date accepted: the close for a customer who wants to pay in cash
    s = rep(s, ' (silently capture the offered date) (this line IS', IF('link_enabled', IF('cash_at_home', ' (Their latest choice is home cash pickup → leave out the send tool and every word about the link, and do not say a request is noted.)') + IF('ch_branch', ' (Their latest choice is the branch → leave out the send tool and every word about the link.)'), IF('cash_at_home', ' (Their latest choice is home cash pickup → do not say a request is noted.)')) + ' (silently capture the offered date) (this line IS', 3, w)
    # a branch visit has to be inside branch hours, on any day
    s = rep(s, 'never refuse a pay-time; the 9 AM–7 PM window is only for YOUR call.**', 'never refuse a pay-time; the 9 AM–7 PM window is only for YOUR call.' + IF('ch_branch', ' ONE EXCEPTION: they will pay at the branch → the time must be inside {{branch_hours_en}}; outside → "जी, branch {{branch_hours_hi}} तक ही खुली रहती है — उस बीच किस time जा पाएंगे?" [Wait] (EN: "The branch is open {{branch_hours_en}}. What time in that window can you go?")') + '**', 3, w)
    s = rep(s, 'a customer may PAY at any hour, so skip this check for a pay-time)', 'a customer may PAY at any hour, so skip this check for a pay-time' + IF('ch_branch', '; a visit to the branch must be inside {{branch_hours_en}}') + ')', 3, w)
    # lines that promised a pickup today: offer to note a request
    BR = '[[IF ch_branch]]branch से[[ELSE ch_branch]]घर पर cash देकर[[ENDIF ch_branch]]'
    CH = '[[IF ch_app]]app[[IF ch_branch]] या branch[[ENDIF ch_branch]] से[[ELSE ch_app]]' + BR + '[[ENDIF ch_app]]'
    def P(s, pre, tail, pick, n=3):
        return rep(s, pre + CH + tail, IF('ch_app', pre + 'app[[IF ch_branch]] या branch[[ENDIF ch_branch]] से' + tail, IF('ch_branch', pre + 'branch से' + tail, pick)), n, w)
    CAN = 'घर पर cash pickup हो सकता है, '
    s = P(s, '', ' अभी कर दीजिए — अभी करें?', CAN + NOTE_Q)
    s = P(s, '', ' जितनी जल्दी हो सके कर दीजिएगा।', CAN + NOTE_Q)
    s = rep(s, 'penal interest उतना बढ़ेगा। इसलिए आज ही बेहतर है। ', 'penal interest उतना बढ़ेगा। ' + ANY('इसलिए आज ही बेहतर है।', 'इसलिए जितनी जल्दी हो उतना बेहतर।') + ' ', 3, w)
    s = P(s, 'पर सबसे अच्छा रहेगा कि ', ' अभी कर दें।', 'पर payment के लिए ' + CAN + NOTE_Q)
    if w == 'up':
        s = P(s, 'आप ', ' अभी payment कर सकते हैं — अभी कर देंगे?', 'payment के लिए ' + CAN + NOTE_Q)
        EN2 = '[[IF ch_app]]on the {{app_name}} app[[IF ch_branch]] or at your nearest branch[[ENDIF ch_branch]][[ELSE ch_app]][[IF ch_branch]]at your nearest branch[[ELSE ch_branch]][[IF cash_at_home]]in cash, our executive can collect it from your home[[ELSE cash_at_home]]via our customer care[[ENDIF cash_at_home]][[ENDIF ch_branch]][[ENDIF ch_app]]'
        e = lambda x: 'You can pay right now — ' + x + ' — shall we get it done now?'
        s = rep(s, e(EN2), IF('ch_app', e('on the {{app_name}} app[[IF ch_branch]] or at your nearest branch[[ENDIF ch_branch]]'), IF('ch_branch', e('at your nearest branch'), IF('cash_at_home', 'Our executive can collect the cash from your home — shall I note a request?', e('via our customer care')))), 3, w)
        s = P(s, '"जी, ', ' — बहुत आसान है, मैं बता देती हूँ। अभी कर दें?', '"जी, कुछ करना नहीं है — ' + CAN + NOTE_Q)
        s = P(s, '', ' अभी करें?', CAN + NOTE_Q)
        s = P(s, '', ' अभी कर दीजिए ना?', CAN + NOTE_Q)
        s = P(s, '', ' अभी कर दीजिए?', NOTE_Q)
        s = rep(s, 'पर ' + BR + ' आज ही हो सकता है।', IF('ch_branch', 'पर branch से आज ही हो सकता है।', 'पर घर पर cash pickup हो सकता है।'), 3, w)
        s = rep(s, ' ये overdue है, तो बेहतर आज ही clear कर लें। ', ' ' + ANY('ये overdue है, तो बेहतर आज ही clear कर लें।', 'ये overdue है, तो जितनी जल्दी clear हो उतना बेहतर।') + ' ', 3, w)
        s = rep(s, BR + ' आज ही कर दीजिए।', IF('ch_branch', 'branch से आज ही कर दीजिए।', 'घर पर cash pickup की ' + NOTE_Q), 3, w)
        s = rep(s, 'जितनी जल्दी हो सके, ' + BR + ' कर दीजिएगा।', IF('ch_branch', 'जितनी जल्दी हो सके, branch से कर दीजिएगा।', 'कोई बात नहीं जी, घर पर cash pickup हो सकता है। आप घर कब तक पहुँचेंगे?'), 3, w)
    else:
        def N(s, a, b, pick, n=3): return rep(s, a, TWO(b, pick), n, w)
        s = rep(s, '"जी, {{nolink_route}} से — बहुत आसान है, मैं बता देती हूँ। अभी कर दें?"', '"' + TWO('जी, {{nolink_now}} से — बहुत आसान है, मैं बता देती हूँ। अभी कर दें?', 'जी, कुछ करना नहीं है — ' + CAN + NOTE_Q) + '"', 3, w)
        s = N(s, '{{nolink_route}} से अभी कर दीजिए?', '{{nolink_now}} से अभी कर दीजिए?', CAN + NOTE_Q)
        s = N(s, '{{nolink_route}} से अभी कर दें?', '{{nolink_now}} से अभी कर दें?', CAN + NOTE_Q)
        s = N(s, '{{nolink_route}} से [[IF ch_app]]दो मिनट में [[ENDIF ch_app]]हो जाता है — आज ही clear कर लेते हैं?', '{{nolink_now}} से [[IF ch_app]]दो मिनट में [[ENDIF ch_app]]हो जाता है — आज ही clear कर लेते हैं?', CAN + NOTE_Q)
        s = rep(s, 'अब याद आ गया तो [[IF link_enabled]][[IF gateway_incall]]अभी[[ELSE gateway_incall]]आज ही[[ENDIF gateway_incall]][[ELSE link_enabled]]अभी[[ENDIF link_enabled]] कर लेते हैं, ',
                ANY('अब याद आ गया तो [[IF link_enabled]][[IF gateway_incall]]अभी[[ELSE gateway_incall]]आज ही[[ENDIF gateway_incall]][[ELSE link_enabled]]अभी[[ENDIF link_enabled]] कर लेते हैं, ', ''), 3, w)
        s = N(s, '{{nolink_route}} से [[IF ch_app]]दो मिनट में[[ELSE ch_app]]आज ही[[ENDIF ch_app]] हो जाएगा।', '{{nolink_now}} से [[IF ch_app]]दो मिनट में[[ELSE ch_app]]आज ही[[ENDIF ch_app]] हो जाएगा।', 'घर पर cash pickup की ' + NOTE_Q)
        s = rep(s, 'कहीं से भी हो जाता है जी — {{nolink_route}} से अभी कर लीजिएगा।', 'कहीं से भी हो जाता है जी — app से अभी कर लीजिएगा।', 3, w)
        s = rep(s, 'कोई बात नहीं जी — {{nolink_route}} से जल्द से जल्द कर लीजिएगा।', IF('ch_branch', 'कोई बात नहीं जी — {{nolink_now}} से जल्द से जल्द कर लीजिएगा।', 'कोई बात नहीं जी, घर पर cash pickup हो सकता है। आप घर कब तक पहुँचेंगे?'), 3, w)
        s = N(s, 'फ़िलहाल आप {{nolink_route}} से ये overdue amount आज ही clear कर सकते हैं।', 'फ़िलहाल आप {{nolink_now}} से ये overdue amount आज ही clear कर सकते हैं।', 'ये overdue amount clear करने के लिए ' + CAN + NOTE_Q)
        s = rep(s, 'd.nolink_route=parts.length?parts.join(" या "):"हमारे customer support";', 'd.nolink_route=parts.length?parts.join(" या "):"हमारे customer support";d.nolink_now=(a||b)?parts.slice(0,(a?1:0)+(b?1:0)).join(" या "):d.nolink_route;', 1, w, raw=True)
    # the date read-back for a customer who chose home pickup
    END5 = ' [Wait]\n- No → "आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो। @||end_call||"\n- A query → answer via FAQ'
    s = rep(s, END5, ' [Wait]' + IF('cash_at_home', PICK5 if w == 'up' else IF('accept_ptp', PICK5)) + END5[len(' [Wait]'):], 3, w)
    # a link that went to a wrong number is not with the customer
    s = rep(s, 'or the resend in Step 1a fails, set `link_sent` = FAILED:', 'or the resend in Step 1a fails, or the customer says the number the link went to is wrong, set `link_sent` = FAILED:', 3, w)
    if w == 'up': s = rep(s, '[WAIT] → wrong → "अच्छा, तभी नहीं आया।', '[WAIT] → wrong → set `link_sent` = FAILED, then "अच्छा, तभी नहीं आया।', 3, w)
    else: s = rep(s, '- Wrong → "अच्छा, तभी नहीं आया।', '- Wrong → set `link_sent` = FAILED, then "अच्छा, तभी नहीं आया।', 3, w)
    # supervisor
    s = rep(s, SUP_SCOPE, SUP_SCOPE2, 3, w)
    s = rep(s, 'and NEVER announces a callback.**', 'and NEVER announces a callback' + IF('esc_supervisor', ' for a payment date (a supervisor\'s call, where a line offers it, is separate and allowed)') + '.**', 3, w)
    if w == 'up':
        s = rep(s, 'वो आज ही आपसे बात कर लेंगे', 'वो आपको call करके बात कर लेंगे', 1, w, raw=True)
        s = rep(s, 'I can arrange a supervisor callback for you today.', 'I can arrange a supervisor callback for you.', 1, w, raw=True)
        s = rep(s, '## Classification Rules (apply top to bottom, stop at first match)\n\n', ANA('reason') + '## Classification Rules (apply top to bottom, stop at first match)\n\n', 3, w)
    else:
        s = rep(s, 'वो आज ही आपसे बात कर लेंगे', 'वो आपको call करके बात कर लेंगे', 2, w, raw=True)
        s = rep(s, 'वो आज ही बात कर लेंगे', 'वो आपको call करके बात कर लेंगे', 1, w, raw=True)
        s = rep(s, 'I can arrange a senior-agent callback for you today', 'I can arrange a senior-agent callback for you', 1, w, raw=True)
        s = rep(s, '## Disposition codes (classify TOP-TO-BOTTOM; first match wins)\n', ANA('notes') + '## Disposition codes (classify TOP-TO-BOTTOM; first match wins)\n', 2, w)
    # analyser: pay-time at the branch, and no sent link for a pickup
    BT = IF('ch_branch', ' For a branch visit, use the time inside branch hours that they settled on, not one the bot corrected.')
    if w == 'up':
        s = rep(s, '`none` (date but no time), `na` (no PTP).', '`none` (date but no time), `na` (no PTP).' + BT, 3, w)
        s = rep(s, '`committed` (agreed to pay now)[[IF link_enabled]]', '`committed` (agreed to pay now[[IF cash_at_home]]; a home cash pickup request stops here[[ENDIF cash_at_home]])[[IF link_enabled]]', 3, w)
        s = rep(s, '`cash_home` (cash pickup at home chosen)', '`cash_home` (cash pickup at home chosen, for any day)', 3, w)
    else:
        s = rep(s, '- Daytime collections times are PM unless clearly stated otherwise.', '- Daytime collections times are PM unless clearly stated otherwise.' + BT, 2, w)
        s = rep(s, 'it closed on [[IF link_enabled]]link+[[ENDIF link_enabled]]ASAP.', 'it closed on [[IF link_enabled]]link+[[ENDIF link_enabled]]ASAP' + IF('cash_at_home', ' (also this row when they wanted home cash pickup for a later day' + IF('link_enabled', ' and no link was sent: say so in `notes`') + ')') + '.', 2, w)
    save(w, s)

# ---- Post Due: the final refusal close sends the link it names (as Broken Promise already does)
s = load('up')
s = rep(s, '[[IF link_enabled]]जब ready हों, link[[IF ch_branch]][[IF ch_app]], [[ELSE ch_app]] या [[ENDIF ch_app]]nearest branch[[ENDIF ch_branch]][[IF ch_app]] या {{app_name}} app[[ENDIF ch_app]] से कर दीजिए।[[ELSE link_enabled]]',
        '[[IF link_enabled]][[IF gateway_incall]]मैं link भेज रही हूँ @||send_payment_link||[[ELSE gateway_incall]]call के बाद link आ जाएगा[[ENDIF gateway_incall]] — जब ready हों, उससे[[IF ch_branch]][[IF ch_app]], nearest branch या {{app_name}} app से[[ELSE ch_app]] या nearest branch से[[ENDIF ch_app]][[ELSE ch_branch]][[IF ch_app]] या {{app_name}} app से[[ENDIF ch_app]][[ENDIF ch_branch]] कर दीजिए।[[ELSE link_enabled]]', 3, 'up')
C2END = '[[ENDIF ch_app]][[ENDIF ch_branch]] से कर दीजिए।[[ENDIF link_enabled]] आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो। @||end_call||"'
s = rep(s, C2END, C2END + '[[IF link_enabled]][[IF gateway_incall]] (as written only if `link_sent` = NO. YES or RESENT: say "link भेज दिया है" in place of "मैं link भेज रही हूँ" and leave the send tool out. FAILED: leave out the send tool and every word about the link, "उससे" and the "या" or comma after it included)[[ENDIF gateway_incall]][[ENDIF link_enabled]]', 3, 'up')

# ---- 31 days and later: the total can hold more than one EMI
BRK = [('इसमें आपकी EMI और उस पर daily penal interest शामिल है, और ये', 'इसमें अब तक की जितनी EMI pending हैं, वो और उन पर लगे penal interest और charges शामिल हैं, और ये', 1)]
for t in ('upb2Tpl', 'upb3Tpl'):
    s = inside(s, t, BRK + [
        ('penal interest के साथ अभी total @{{total_due}} है, और रोज़ बढ़ रहा है।', 'अब तक का total outstanding, penal interest मिलाकर, @{{total_due}} है, और रोज़ बढ़ रहा है।', 1),
        ('With daily penal interest the total is now @{{total_due}},', 'The total outstanding so far, with penal interest, is @{{total_due}},', 1),
        ('[[ENDIF say_product_label]] @{{total_due}} काफ़ी समय से overdue है।', '[[ENDIF say_product_label]] काफ़ी समय से overdue है, total outstanding @{{total_due}} है।', 1),
        ('TOTAL OUTSTANDING = EMI + accrued interest + charges', 'TOTAL OUTSTANDING = every pending EMI + accrued interest + charges', 1)], 'up')
save('up', s)

s = load('bptp')
for t in ('BX2v2TPL', 'BX3TPL'): s = inside(s, t, BRK, 'bptp')
# ---- "या" before the last way to pay, whichever ones are on
s = rep(s, '— link[[IF ch_app]], app[[ENDIF ch_app]][[IF ch_branch]] या branch[[ENDIF ch_branch]] से कर दीजिएगा', '— link[[IF ch_app]][[IF ch_branch]], app या branch[[ELSE ch_branch]] या app[[ENDIF ch_branch]][[ELSE ch_app]][[IF ch_branch]] या branch[[ENDIF ch_branch]][[ENDIF ch_app]] से कर दीजिएगा', 3, 'bptp')
s = rep(s, 'उससे[[IF ch_app]], app[[IF ch_branch]] या branch[[ENDIF ch_branch]] से[[ELSE ch_app]]', 'उससे[[IF ch_app]][[IF ch_branch]], app या branch[[ELSE ch_branch]] या app[[ENDIF ch_branch]] से[[ELSE ch_app]]', 3, 'bptp')
# ---- a field visit may happen; it is never certain
s = rep(s, 'हमारी field team आपके पास in-person collection के लिए आएगी', 'हमारी field team आपके पास in-person collection के लिए आ सकती है', 6, 'bptp')
s = rep(s, 'field team in-person collection के लिए आएगी, ये', 'field team in-person collection के लिए आ सकती है, ये', 2, 'bptp')
s = rep(s, 'field representative will visit them', 'field representative may visit them', 2, 'bptp')
s = rep(s, '(1) a {{entity_name}} field representative visiting for in-person collection', '(1) that a {{entity_name}} field representative may visit for in-person collection', 1, 'bptp')
save('bptp', s)

if BAD: print('\n'.join(BAD)); sys.exit(1)
print('regression fixes, eighth round (Post Due, Broken Promise): ok')
