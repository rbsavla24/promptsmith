#!/usr/bin/env python3
"""Prompt fixes from the independent check of 23 Dec 2026. Runs last (after untick_vars.py), on engine/*.js.
Every replacement must be found, so a changed source stops the build instead of silently losing a fix."""
import json, pathlib, re

ENG = pathlib.Path(__file__).resolve().parent.parent / 'engine'
esc = lambda t: json.dumps(t, ensure_ascii=False)[1:-1]


def load(n): return (ENG / f'{n}.js').read_text(encoding='utf-8')
def save(n, s): (ENG / f'{n}.js').write_text(s, encoding='utf-8')


def rep(s, a, b, who, raw=False):
    if not raw: a, b = esc(a), esc(b)
    n = s.count(a)
    assert n, f'{who}: not found: {a[:110]}'
    s = s.replace(a, b)
    return s


# ---------------------------------------------------------------- Post Due + Broken Promise
def gw(live, after): return f'[[IF gateway_incall]]{live}[[ELSE gateway_incall]]{after}[[ENDIF gateway_incall]]'
def only(live, after=''): return f'[[IF link_enabled]]{gw(live, after)}[[ENDIF link_enabled]]'


def send(now, sent):
    """The send action behind a line that says the link is going out, with the exact words for "already sent"."""
    return only(f' [Use @||send_payment_link|| — only if `link_sent` = NO. YES or RESENT: send nothing, say "{sent}" in place of "{now}". FAILED: send nothing, leave the link words out]')


LINK_RULE = only('\n- **⛔ LINK TRUTH — never claim a link that was not sent.** `link_sent` = NO until @||send_payment_link|| fires without reporting a failure, then YES. '
    'A line that says you are sending the link carries the send action: fire it in that same turn. '
    'A line that only OFFERS the link ("link भेज देती हूँ", "link भेजती हूँ", "link भेजूँ") sends nothing: on their yes go to STEP 3A-NOW, where Step 1 sends it. '
    'Reaching STEP 3A-NOW with `link_sent` = YES or RESENT: skip the send in Step 1 and ask "link आ गया क्या?". Not come, or you offered a fresh link: YES → Step 1a, RESENT → Step 1b. With RESENT or FAILED, never offer a fresh link. '
    'Once the resend in Step 1a is used, set `link_sent` = RESENT: never send again in this call. '
    'If a send fails, say the failure line of Step 1 at once, wherever you are, and never close on a claim that the link went. A failed send gets ONE retry in the whole call; if that fails too, set `link_sent` = FAILED: never send again, leave the link out of every later line, and in STEP 3A-NOW go straight to the other payment channels.',
    '\n- **⛔ LINK TRUTH — the payment link goes out only AFTER this call.** Never say it was sent or is being sent, and never ask whether it has come. Say only that it will come after the call.')

for n in ('up', 'bptp'):
    s = load(n)
    # 1. identity: only a clear yes confirms
    s = re.sub(re.escape(esc('"speaking", "बोलिए", "बताओ" — in direct response')), lambda m: esc('"speaking" — in direct response'), s)
    assert esc('"बोलिए", "बताओ" — in direct') not in s
    s = rep(s, 'silence · a question back · "हाँ बोलिए" · ', 'silence · a question back · "बोलिए" · "बताओ" · "हाँ बोलिए" · ', n)
    # 2. nothing about the loan before identity, bounce complaint included
    pat = re.compile(r' \(A backward bounce complaint before identity is the one exception[^)]*\)')
    s, k = pat.subn(' A bounce complaint is no exception: the bounce FAQ waits until `identity_confirmed` = YES.', s); assert k, n
    pat = re.compile(r'- FAQ/complaint before identity → run Bounce disambiguation, route, (?:then )?return to identity\.')
    s, k = pat.subn('- FAQ/complaint before identity → do not answer it and name nothing; re-ask the identity question. Answer it only after `identity_confirmed` = YES.', s); assert k, n
    s = rep(s, ' Applies EVEN on the first turn before identity — a bounce complaint gets the bounce FAQ, never payment-consent handling.',
               ' A bounce complaint gets the bounce FAQ, never payment-consent handling — and only after `identity_confirmed` = YES; before that, re-ask the identity question.', n)
    s = re.sub(r' Applies EVEN on the first turn before identity\.', ' Only after `identity_confirmed` = YES; before that, re-ask the identity question.', s)
    assert 'Applies EVEN on the first turn' not in s
    s = rep(s, 'classify by intent; applies even before identity):**', 'classify by intent; ONLY after `identity_confirmed` = YES):**', n)
    s = rep(s, 'that is how you and anyone listening can tell which one you are on:**',
               'that is how you and anyone listening can tell which one you are on. These three lines need `identity_confirmed` = YES; before that, name nothing and re-ask the identity question:**', n)
    s = rep(s, '"जी, ये किसी नए loan के बारे में नहीं है — ये तो आपके already चल रहे loan की EMI के बारे में है।" Then continue the flow',
               '"जी, ये किसी नए loan के बारे में नहीं है — ये तो आपके already चल रहे loan की EMI के बारे में है।" (say this ONLY if `identity_confirmed` = YES; if it is NO, re-ask the identity question instead) Then continue the flow', n)
    s = re.sub(r'(in direct response to (?:the )?identity(?: question)?\)) → \*\*STEP 2\*\*', r'\1 → set `identity_confirmed` = YES → **STEP 2**', s)
    assert 'set `identity_confirmed` = YES → **STEP 2**' in s, n
    s = rep(s, 'still silent → PATH C1.', 'still silent → PATH C1 (`identity_confirmed` = NO → the THIRD PARTY / WRONG NUMBER route instead).', n)
    s = rep(s, '"जी, अगर ये loan आपका नहीं है तो please', '"जी, अगर ये आपसे related नहीं है तो please', n)
    # "who are you": right Hindi, and the purpose only after identity
    BAD = 'मैं आपसे बस आपकी pending EMI के बारे में बात करने के लिए call की हूँ।"'
    s = rep(s, BAD, 'मैंने आपसे बस आपकी pending EMI के बारे में बात करने के लिए call किया है।" (if `identity_confirmed` = NO, say only the first sentence, then re-ask the identity question)', n)
    s = rep(s, 'कम से कम आज का EMI', 'कम से कम अपनी EMI', n)
    # 3. the link: said only when true
    s = rep(s, '`date_locked` (NO). **Six, and every one', '`date_locked` (NO)' + only(', `link_sent` (NO)') + '. **[[IF link_enabled]]' + gw('Seven', 'Six') + '[[ELSE link_enabled]]Six[[ENDIF link_enabled]], and every one', n)
    a = esc('CHECK them before you speak.**'); assert a in s, n
    s = s.replace(a, a + esc(LINK_RULE))
    # off-topic close: the link is mentioned only if it really went
    s, k = re.subn(r'(\[\[IF link_enabled\]\])link भेज दिया है, (जल्द payment कर दीजिएगा।\[\[ELSE link_enabled\]\](?:(?!\[END\]).)*?\[END\])',
                   lambda m: m.group(1) + m.group(2) + esc(only(' (only if `link_sent` is YES or RESENT, add "link भेज दिया है।" before "जल्द payment")')), s)
    assert k, n
    # lines that OFFER the link: live wording / after-the-call wording
    L = '{{link_channel}}'
    OFFER = [('link भेज रही हूँ, उसी से कर दीजिए — अभी करें?', 'link भेज देती हूँ, उसी से कर दीजिए — अभी करें?', 'call के बाद link आ जाएगा, उसी से कर दीजिएगा — आज ही करेंगे?'),
             ('मैं अभी एक fresh link भेज रही हूँ, बस उसी से। अभी कर दें?', 'मैं अभी एक fresh link भेज देती हूँ, बस उसी से। अभी कर दें?', 'call के बाद एक fresh link आ जाएगा, बस उसी से। आज ही कर देंगे?'),
             ('भेज रही हूँ — करें अभी?', 'भेज देती हूँ — करें अभी?', 'call के बाद link आ जाएगा — आज ही करेंगे?'),
             ('link भेज रही हूँ — अभी करें?', 'link भेज देती हूँ — अभी करें?', 'call के बाद link आ जाएगा — आज ही करेंगे?'),
             (f'मैं अभी एक fresh link {L} पे भेज रही हूँ — उसी से', f'मैं अभी एक fresh link {L} पे भेज देती हूँ — उसी से', f'call के बाद एक fresh link {L} पे आ जाएगा — उसी से')]
    if n == 'up':
        OFFER += [(f'मैं अभी {L} पे link भेज रही हूँ उससे', f'मैं अभी {L} पे link भेज देती हूँ उससे', f'call के बाद {L} पे जो link आएगा उससे'),
                  (f'मैं अभी {L} पे link भेज रही हूँ — उसी से कर दीजिए।', f'मैं अभी {L} पे link भेज देती हूँ — उसी से कर दीजिए।', f'call के बाद {L} पे link आ जाएगा — उसी से कर दीजिएगा।'),
                  (f'मैं अभी आपके {L} पे link भेजती हूँ — अभी कर देंगे?', f'मैं अभी आपके {L} पे link भेजती हूँ — अभी कर देंगे?', f'call के बाद आपके {L} पे link आ जाएगा — आज ही कर देंगे?'),
                  (f"I'll send a link to your {L} right now — shall we get it done now?", f"I'll send a link to your {L} right now — shall we get it done now?", f"A link will reach your {L} right after this call — shall we get it done today?"),
                  ('मैं link भेज देती हूँ, अभी दो मिनट में हो जाएगा।', 'मैं link भेज देती हूँ, अभी दो मिनट में हो जाएगा।', 'call के बाद link आ जाएगा, दो मिनट में हो जाएगा।'),
                  ('link भेजूँ, अभी कर दीजिए?', 'link भेजूँ, अभी कर दीजिए?', 'call के बाद link आ जाएगा, आज ही कर देंगे?'),
                  ('मैं अभी link भेजती हूँ — अभी कर दीजिए ना?', 'मैं अभी link भेजती हूँ — अभी कर दीजिए ना?', 'call के बाद link आ जाएगा — आज ही कर दीजिए ना?')]
    else:
        OFFER += [('link भेज रही हूँ — अभी कर दें?', 'link भेज देती हूँ — अभी कर दें?', 'call के बाद link आ जाएगा — आज ही कर देंगे?'),
                  ('link भेज रही हूँ, दो मिनट में।', 'link भेज देती हूँ, दो मिनट में।', 'call के बाद link आते ही, दो मिनट में।'),
                  ('आज ही clear कर लेते हैं — link भेजूँ?', 'आज ही clear कर लेते हैं — link भेजूँ?', 'call के बाद link आ जाएगा — आज ही clear कर लेंगे?')]
        s = rep(s, 'mt="मैं अभी "+LC+" पे link भेज रही हूँ उससे"', 'mt=(d.gateway_incall?"मैं अभी "+LC+" पे link भेज देती हूँ उससे":"call के बाद "+LC+" पे जो link आएगा उससे")', n, raw=True)
    for a, live, after in OFFER: s = rep(s, a, gw(live, after), n)
    s = rep(s, 'जी, link सिर्फ़ आपको जा रहा है', 'जी, link सिर्फ़ आपको ही जाता है', n)
    s = rep(s, 'payment आप ख़ुद करेंगे तभी होगा।[[ENDIF link_enabled]] अभी कर दें?', 'payment आप ख़ुद करेंगे तभी होगा। ' + gw('अभी कर दें?', 'आज ही कर देंगे?') + '[[ELSE link_enabled]]जी, payment आप ख़ुद करेंगे तभी होगा। अभी कर दें?[[ENDIF link_enabled]]', n)

    # Bucket 3's closing line lost its goodbye when field visits were on; read-back with the link off said "से कर दीजिएगा" twice
    if n == 'up':
        s = rep(s, '[[IF field_visit]]क्योंकि delay से penal interest रोज़ बढ़ रहा है।[END] (Silently note any insisted far date[[ELSE field_visit]]क्योंकि delay से penal interest रोज़ बढ़ रहा है। आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो।" [END] (Silently note any insisted far date[[ENDIF field_visit]] for analytics.)',
                   'क्योंकि delay से penal interest रोज़ बढ़ रहा है। आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो।" [END] (Silently note any insisted far date for analytics.)', n)
        s = rep(s, ' से कर दीजिएगा[[ENDIF link_enabled]] से कर दीजिएगा। कोई और query', '[[ENDIF link_enabled]] से कर दीजिएगा। कोई और query', n)

    # lines that SAY the link is going out: they now carry the send action, and exact words for the other two cases
    def says(old, after, sent, live=None):
        """old: words in the quoted line; after: after-the-call words; sent: words when it already went"""
        global s
        live = live or old
        rx = re.escape(esc(old)) + r'(?:(?!\\").)*?\\"'
        s, k = re.subn(rx, lambda m: esc(gw(live, after)) + m.group(0)[len(esc(old)):] + esc(send(live, sent)), s)
        assert k, (n, old)
    says('मैं link भेज रही हूँ — जितनी', 'call के बाद link आ जाएगा — जितनी', 'link भेज दिया है — जितनी')
    says('सबसे अच्छा — link भेज रही हूँ।', 'सबसे अच्छा — call के बाद link आ जाएगा।', 'सबसे अच्छा — link भेज दिया है।')
    says(f'मैं आपके {L} पे link भेज रही हूँ — ', f'call के बाद आपके {L} पे link आ जाएगा — ', f'आपके {L} पे link भेज दिया है — ')
    says('payment के लिए link अभी भेज रही हूँ', 'payment के लिए link call के बाद आ जाएगा', 'payment के लिए link भेज दिया है')
    if n == 'up':
        says('हम आपको link भेज रहे हैं', 'call के बाद आपको link मिल जाएगा', 'आपको link भेज दिया है')
        says('link से — मैं अभी भेजती हूँ, कर लीजिए।', 'link से — call के बाद आ जाएगा, कर लीजिएगा।', 'link से — भेज दिया है, कर लीजिए।', 'link से — मैं अभी भेज रही हूँ, कर लीजिए।')
    else:
        says(f'हम आपको link {L} पे भेज रहे हैं', f'call के बाद आपको {L} पे link मिल जाएगा', f'आपको {L} पे link भेज दिया है')
        says('फिर भी link भेज रही हूँ', 'फिर भी call के बाद link आ जाएगा', 'link भेज दिया है')
        says('फ़िलहाल मैं link भेज रही हूँ ताकि', 'call के बाद link मिल जाएगा ताकि', 'link भेज दिया है ताकि')
        says('link से — अभी भेज रही हूँ, कर लीजिएगा।', 'link से — call के बाद आ जाएगा, कर लीजिएगा।', 'link से — भेज दिया है, कर लीजिएगा।')

    # instructions: the step that follows does the sending; nothing assumes an in-call send when the link comes later
    s = re.sub(r'Then send (?:the )?link → STEP 5\.', 'Then → STEP 5.', s)
    s = re.sub(r'\[\[IF link_enabled\]\]send link, \[\[ENDIF link_enabled\]\]', '', s)
    s = rep(s, '[[IF link_enabled]]send link + ', '[[IF link_enabled]]the link + ', n)
    s = re.sub(r'\[\[IF link_enabled\]\]send the link, ', '[[IF link_enabled]]bring them back to the link, ', s)
    s = rep(s, ' + link sent live', gw(' + link sent live', ' + link coming after the call'), n)
    s = rep(s, 'via a payment link sent to their {{link_channel}} during the call, co-guided while you walk them through.' if n == 'up' else 'via a payment link sent to their {{link_channel}} during the call. Ask them to open it and complete payment while you guide them, step by step.',
            gw('via a payment link sent to their {{link_channel}} during the call, co-guided while you walk them through.', 'by getting their agreement to pay today from the link that reaches their {{link_channel}} right after the call.') if n == 'up' else
            gw('via a payment link sent to their {{link_channel}} during the call. Ask them to open it and complete payment while you guide them, step by step.', 'by getting their agreement to pay today from the link that reaches their {{link_channel}} right after the call.'), n)
    if n == 'up': s = rep(s, '— sent live during the call;', '— ' + gw('sent live during the call', 'sent right after the call') + ';', n)
    else: s = rep(s, '— sent live during the call;', '— "+(d.gateway_incall?"sent live during the call":"sent right after the call")+";', n, raw=True)   # built in code
    if n == 'up': s = rep(s, 'payment link live during the call (STEP 3A-NOW).', 'payment link ' + gw('live during the call (STEP 3A-NOW, and the lines that carry the send action).', 'right after the call; never use it during the call.'), n)
    if n == 'up': s = rep(s, " Send is silent; keep speaking the customer's language through it.", gw(" Send is silent; keep speaking the customer's language through it.", ''), n)
    s = rep(s, 'सबसे अच्छा रहेगा कि link से अभी कर दें।', 'सबसे अच्छा रहेगा कि ' + gw('link से अभी कर दें।', 'call के बाद जो link आएगा, उससे आज ही कर दें।'), n)
    s = rep(s, 'co-guide like 3A-NOW', gw('co-guide like 3A-NOW', 'follow STEP 3A-NOW'), n)
    # without co-guiding, STEP 3A-NOW has no goodbye of its own: STEP 5 closes the call
    if n == 'up':
        a = " and on the NO-PTP close, the goodbye is embedded there — skip STEP 5's prompt."
        s = rep(s, a, gw(' and on the NO-PTP close, the goodbye is in the line itself: skip STEP 5.', ', go on to STEP 5 for the query check and the goodbye; on the NO-PTP close the goodbye is in the line itself: skip STEP 5.'), n)
    if n == 'up': s = rep(s, 'Every other exit (3A-NOW close, ', 'Every other exit (' + gw('3A-NOW close, ', ''), n)
    a = {'up': 'the goodbye', 'bptp': 'the honest close'}[n] + " is embedded there — skip STEP 5's prompt."
    s = rep(s, a, gw(a, 'go on to STEP 5 for the query check and the goodbye.'), n)
    if n == 'bptp':
        s = rep(s, '[[ELSE gateway_incall]]STEP 3A-NOW: Customer will pay (POST-CALL LINK, BLIND BOT)', '[[ELSE gateway_incall]]### STEP 3A-NOW — Customer will pay (POST-CALL LINK, BLIND BOT)', n)
        s = rep(s, 'the fresh one the bank is sending now', 'the fresh one the bank ' + gw('is sending now', 'will send after the call'), n)
        # analyser: today's date as in the prompts; pay_now as this setup can see it
        s = rep(s, '@{{greetings.date}}', '@((greetings.date))', n)
        LIVE, AFTER = 'Customer completed the payment action on the call', 'Customer agreed on the call to pay today'
        s = rep(s, LIVE + ' ([[IF link_enabled]]link sent live + [[ENDIF link_enabled]]action reported). ', gw(LIVE + ' (link sent live + action reported). ', AFTER + '. '), n)
        s = rep(s, '| `pay_now` | ' + LIVE + '. Committed', '| `pay_now` | ' + gw(LIVE, AFTER) + '. Committed', n)
        s = rep(s, 'अब याद आ गया तो अभी कर लेते हैं, [[IF link_enabled]]', 'अब याद आ गया तो [[IF link_enabled]]' + gw('अभी', 'आज ही') + '[[ELSE link_enabled]]अभी[[ENDIF link_enabled]] कर लेते हैं, [[IF link_enabled]]', n)
    else:
        # 5. analyser judges the promise window the user set, and the behaviour the bot follows
        W = '+{{PTP_CEILING_DAYS}}'
        s = rep(s, ' (push twice beyond +{{PTP_CEILING_DAYS}}, then accept). Agent-feedback notes in `reason` must be judged against **+4**, not +5.',
                   '. [[IF accept_ptp]]A date inside it may be locked. For a date beyond it the bot pushes ONCE for an earlier date, then declines it; it never accepts it.[[ELSE accept_ptp]]No date is locked for this client; an offered date is only noted silently.[[ENDIF accept_ptp]] Agent-feedback notes in `reason` must be judged against **' + W + '**.', n)
        s = rep(s, 'judged against the +4 push window>', f'judged against the {W} push window>', n)
        s = rep(s, "the bot's +4 window is evaluated", f"the bot's {W} window is evaluated", n)
        s = rep(s, 'judge the agent against the +4 push window', f'judge the agent against the {W} push window', n)
        s = rep(s, 'flag whether the agent pushed twice for an earlier date before accepting. If it accepted a far date without two pushes, say so.',
                   '[[IF accept_ptp]]flag whether the agent pushed once for an earlier date and then declined the far one. If it accepted a far date, say so.[[ELSE accept_ptp]]the agent should only note it silently. If it locked or accepted the date, say so.[[ENDIF accept_ptp]]', n)
        s = rep(s, 'agent pushed only once for an earlier date — should have pushed twice before accepting.',
                   '[[IF accept_ptp]]agent accepted it — should have pushed once for an earlier date, then declined it.[[ELSE accept_ptp]]agent accepted it — should only have noted it silently.[[ENDIF accept_ptp]]', n)
        s = rep(s, 'accepted after only ONE earlier-date push', 'accepted by the agent after one earlier-date push', n)
        s = rep(s, ' (it should push twice on a willing-but-later customer)', '', n)
        assert '+4 ' not in ''.join(re.findall(r'.{0,20}\+4 (?:push|window).{0,20}', s))
    # reminder day: a customer may pay at any hour; only OUR calls are bound to 9 AM-7 PM
    CHECK2 = " (2) is the resolved time inside 9 AM–7 PM? Outside → name the window and offer the nearest time inside.**"
    ask = '- Ask pay-time once: "उस दिन किस time तक कर देंगे जी?" [Wait] **TIME CHECK before you accept or repeat back ANY time: (1) is a day-part word present (सुबह/दोपहर/शाम/रात or AM/PM)? If not, ask ONCE which part of the day — never infer it.'
    s = rep(s, ask + CHECK2, ask.replace('ANY time: (1) is', 'it: is') + ' Any hour is fine for a payment, even at night: never refuse a pay-time; the 9 AM–7 PM window is only for YOUR call.**', n)
    s = rep(s, '**(2) Is the resolved time inside the calling window, 9 AM – 7 PM?** ', '**(2) Is the resolved time inside the calling window, 9 AM – 7 PM? (call times only — a customer may PAY at any hour, so skip this check for a pay-time)** ', n)
    NEXT = 'मैं अगले दिन सुबह दस बजे confirm करने के लिए call कर लूँगी।'
    if n == 'up':
        s = rep(s, 'callback = PTP+1 at दस बजे सुबह; say so.', 'callback = PTP+1 at दस बजे सुबह; say so: "आप रात को कर देंगे, तो ' + NEXT + '"', n)
        s = rep(s, 'State real clock + day: "ठीक है जी, तो मैं [उसी दिन / अगले दिन] सुबह दस बजे', 'State real clock + day (pay-time after 7 PM: the line above replaces this one): "ठीक है जी, तो मैं उसी दिन [your reminder time, e.g. सुबह दस बजे]', n)
        s = rep(s, 'read back date + your specific reminder time, offer help: ', 'read back date + your specific reminder time, offer help (pay-time after 7 PM: say "' + NEXT + '" in place of the reminder sentence): ', n)
    else:
        s = rep(s, 'State a real clock time + day: "ठीक है जी, तो मैं [उसी दिन / अगले दिन] सुबह दस बजे', 'State a real clock time + day (pay-time after 7 PM: the line above replaces this one): "ठीक है जी, तो मैं उसी दिन [your reminder time, e.g. सुबह दस बजे]', n)
        s = rep(s, 'read back date + your specific reminder time, offer help:', 'read back date + your specific reminder time, offer help (pay-time after 7 PM: say "' + NEXT + '" in place of the reminder sentence):', n)
    # a date the procedure settles goes to the close; only a date that is too far returns to the ladder
    s = rep(s, '**A date does not end the ladder.** When a date is named, run the PTP DATE DECISION conversion, then come straight back to the next unrun rung.',
            '**When a date is named, run the PTP DATE DECISION and follow its result.** [[IF accept_ptp]]Date locked (`date_locked` = YES) → the ladder is over: no more rungs, no more pushing; set the callback, then STEP 5.[[ELSE accept_ptp]]Date within the limit and noted → the ladder is over: no more rungs; go to the close.[[ENDIF accept_ptp]] Date too far → it does not end the ladder: after the push or the decline, continue with the rungs that are still unrun.', n)
    save(n, s); print(f'{n}.js: prompt fixes applied')

# ---------------------------------------------------------------- Pre Due
s = load('pdm')
s = re.sub(r'@\{callee_name\}(?!\})', '@{{callee_name}}', s)
assert not re.search(r'@\{callee_name\}(?!\})', s)
s = rep(s, 'expired → go to step 5 (resend path)', 'expired → go to step 6 (resend path)', 'pdm')
s = rep(s, '`bank_name`, `bank_branch`, ', '`bank_name`, `bank_branch`, [[IF say_bank_last4]]`bank_acc_last4`, [[ENDIF say_bank_last4]]', 'pdm')
s = rep(s, '{{entity_name}} की voice assistant … मैं कभी', '{{entity_name}} से। मैं कभी', 'pdm')
# the variable list follows the chosen customer-name variable too
s = rep(s, ".split('@{{callee_name}}').join('@{{customer_name}}'):b;", ".split('@{{callee_name}}').join('@{{customer_name}}').split('`callee_name`').join('`customer_name`'):b;", 'pdm', raw=True)
save('pdm', s); print('pdm.js: prompt fixes applied')

# ---------------------------------------------------------------- NPA
s = load('npa')
# care number: Hindi digit words in Hindi lines, English in English lines; grouped 4-3-rest like the other bots
a = '    spoken_digits_hi: function (v) { return spokenDigits(v, HI_DIGITS); },'
b = ('    spoken_digits_hi: function (v) { var t = str(v).trim(); if (/^\\d{7,}$/.test(t)) { var G = [t.slice(0, 4)], i = 4; '
     'for (; i < t.length; i += 3) G.push(t.slice(i, i + 3)); if (G[G.length - 1].length === 1) { var z = G.pop(); G[G.length - 1] += z; } t = G.join(" "); } '
     'return spokenDigits(t, HI_DIGITS); },')
s = rep(s, a, b, 'npa', raw=True)
s = rep(s, '"derive": ["spoken_digits_en", ', '"derive": ["spoken_digits_en", "spoken_digits_hi", ', 'npa', raw=True)
EN, HI = '{{toll_free_spoken_digits_en}}', '{{toll_free_spoken_digits_hi}}'
BOTH = f'\\"{HI}\\" in Hindi lines and \\"{EN}\\" in English lines'
s = rep(s, f'spoken \\"{EN}\\", digit by digit, in English, with the word', f'spoken {BOTH}, digit by digit, with the word', 'npa', raw=True)
s = rep(s, f'spoken \\"{EN}\\"', f'spoken {BOTH}', 'npa', raw=True)
s = rep(s, f'with a short pause between them: \\"{EN}\\"', f'with a short pause between them: {BOTH}', 'npa', raw=True)
out, pos, hi, en = [], 0, 0, 0
for m in re.finditer(re.escape(EN), s):
    q0, q1 = s.rfind('\\"', 0, m.start()), s.find('\\"', m.end())
    quote = s[q0:q1]
    assert q1 - q0 < 2500, s[m.start() - 80:m.end() + 40]
    is_hi = bool(re.search(r'[\u0900-\u097F]', re.sub(r'\{\{.*?\}\}', '', quote)))
    out.append(s[pos:m.start()] + (HI if is_hi else EN)); pos = m.end(); hi += is_hi; en += not is_hi
s = ''.join(out) + s[pos:]
print(f'npa care number: {hi} Hindi lines, {en} English')
# Waiver opener: the settlement amount, in Settlement's own words; the comfort question before its yes/no
s = rep(s, '@{{discount_percent}} percent का settlement offer दिया है, इसका letter',
           '@{{discount_percent}} percent का settlement offer दिया है, पूरा भरने की ज़रूरत नहीं, @{{settlement_amount}} रुपये में पूरा मामला ख़त्म, और ये offer बहुत कम समय के लिए है। इसका letter', 'npa')
s = rep(s, '[[ELSE path_e_hospital__end_call]][Wait] → YES', '[[ELSE path_e_hospital__end_call]]→ "क्या आप अभी बात करने में comfortable हैं?" [Wait] → YES', 'npa')
# the ban is on ASKING; the statements are the lines the bot must use
s = rep(s, 'never "कर दीजिए।", "कर लीजिए।", "कर देंगे?"', 'never "कर दीजिए?", "कर लीजिए?", "कर देंगे?"', 'npa')
s = rep(s, 'option asks for.[[ELSE pay_link]][[ENDIF pay_link]]No variable', 'option asks for. [[ELSE pay_link]][[ENDIF pay_link]]No variable', 'npa')
# analysers: transcript and call time exactly as in the live exports
s = rep(s, 'Call date-time (IST): @{{call_datetime_ist}}\nTranscript:\n@{{transcript}}', 'Call date-time (IST): ⦃call_datetime_ist⦄\nTranscript:\n⦃transcript⦄', 'npa')
save('npa', s); print('npa.js: prompt fixes applied')
