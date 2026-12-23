"""Tools inside the spoken line, every bot except Recover overdue EMIs (it follows the live prompt).

  "…आपका दिन शुभ हो। @||end_call||"            the close carries the end-call tool, no brackets
  "…link भेज रही हूँ @||send_payment_link|| …"  a line that SENDS the link carries the send tool

A line that only offers the link, or says it has already gone, never carries the send tool (it would send twice).
Runs last. Every replacement is counted: a missing passage stops the build.
"""
import json, pathlib, re

ENG = pathlib.Path(__file__).resolve().parent.parent / 'engine'
END, SEND = '@||end_call||', '@||send_payment_link||'
esc = lambda s: json.dumps(s, ensure_ascii=False)[1:-1]


def rep(s, a, b, who, n):
    a, b = esc(a), esc(b); k = s.count(a)
    assert k == n, f'{who}: {k} found, {n} expected: {a[:110]}'
    return s.replace(a, b)


def sub(pat, fn, s, who, n):
    s, k = re.subn(pat, fn, s)
    assert k == n, f'{who}: {k} matched, {n} expected: {pat[:110]}'
    return s


IN_LINE = ('Where a quoted line carries a tool name, say only the words and invoke that tool at that exact point, in the same turn. '
           'A tool name is an action, never words: never say it aloud.')
CLOSE = f'Every close carries {END} at its end. Saying goodbye does not end the call, only the tool does. Nothing is said after it.'

# a note inside the marker moves out: [END — no query check] -> tool (no query check)
NOTE = re.compile(r'(\*\*)?\[(?:END|@\|\|end_call\|\|)(?:,| —) ([^\]]{3,220})\](?(1)\*\*)')
Q = r'\\"'


def inside(s):
    return re.sub(Q + ' ?' + re.escape(END), lambda m: ' ' + END + '\\"', s)


def done(s, who):
    for bad in (r'(?<!Bare )\[END(?:\]|,| —| CALL)', r'\[@\|\|\w+\|\|', r'\[Use @\|\|(?!send_payment_link\|\|\]\[\[)', r'TRIGGER: @\|\|(?!send_payment_link\|\| FIRES HERE|send_payment_link\|\|, ONCE)', Q + r' ?@\|\|end_call'):
        m = re.search(bad, s)
        assert not m, f'{who}: old marker left: {s[max(0, m.start() - 80):m.end() + 60]}'


# ── Pre Due
p = ENG / 'pdm.js'; s = p.read_text(encoding='utf-8'); w = 'pdm'
i = s.index('**🛑 END CALL DISCIPLINE'); old = s[i:s.index('\\n', i)]
assert s.count(old) == 4
s = s.replace(old, esc(f'**🛑 ENDING THE CALL (STRICT — the #1 recurring failure).** {CLOSE} {IN_LINE} The close and the tool go out together: never speak a close and leave the tool, a check or a repeat for a later turn. '
    'The failure seen in testing: the bot spoke the closing sentence, then generated a SEPARATE next turn with "क्या आप अभी भी हमारे साथ हैं?". This must never happen — there is no "next turn" after a close.'))
s = s.replace('[END CALL]', END)
for a, b, n in ((' conclusion + END.', ' conclusion, then end the call.', 2), ('CONCLUSION → END.', 'CONCLUSION → end the call.', 3), ('once, then END)', 'once, then end the call)', 3),
                ('self-harm line and END.', 'self-harm line and end the call.', 2), ('(say this, then END —', '(say this, then end the call —', 2)):
    s = rep(s, a, b, w, n)
s = inside(s)
s = rep(s, '**  ⬅️ **[[TRIGGER: @||send_payment_link|| ACTION FIRES HERE — before the spoken line, only after identity confirmed + customer agreed to pay]]**\n   Then say: ', '** Only after identity confirmed + customer agreed to pay. The line sends it:\n   ', w, 1)
s = rep(s, 'पे link भेज रही हूँ — एक second में आएगा।', f'पे link भेज रही हूँ {SEND} — एक second में आएगा।', w, 1)
s = rep(s, '**  ⬅️ **[[TRIGGER: @||resend_payment_link|| ACTION FIRES HERE — ONCE PER CALL ONLY; must not re-fire on repeat "nahi aaya"]]**\n   Then say: ', '** The line resends it. ONCE PER CALL ONLY; on a repeat "nahi aaya", never say this line again:\n   ', w, 1)
s = rep(s, 'एक बार फिर भेजती हूँ — ज़रा', 'एक बार फिर भेजती हूँ @||resend_payment_link|| — ज़रा', w, 1)
s = rep(s, '  ⬅️ **[[TRIGGER: @||send_nach_registration_link|| ACTION FIRES HERE — this is the REGISTRATION link, a different action from the payment link]]**  → "बढ़िया, link भिजवा देती हूँ।"', ' → "बढ़िया, link भिजवा देती हूँ @||send_nach_registration_link||।" (this sends the REGISTRATION link, a different tool from the payment link)', w, 1)
done(s, w); p.write_text(s, encoding='utf-8')

# ── Post Due, Broken Promise
IFL, OFFL = '[[IF link_enabled]][[IF gateway_incall]]', '[[ELSE gateway_incall]][[ENDIF gateway_incall]][[ENDIF link_enabled]]'
for w, lines in (('up', 18), ('bptp', 24)):
    p = ENG / f'{w}.js'; s = p.read_text(encoding='utf-8')
    s = NOTE.sub(lambda m: f'{END} ({m[2]})', s).replace('[END]', END)
    # lines that send: the tool right after "भेज रही हूँ", the already-sent words in the note behind the line
    PRE = IFL + ' [Use ' + SEND + ' — only if `link_sent` = NO. YES or RESENT: send nothing, say \\"'
    POST = '\\". FAILED: send nothing, leave the link words out]' + OFFL
    k = j = 0
    while (a := s.find(PRE, j)) >= 0:
        z = s.index(POST, a); sent, now = s[a + len(PRE):z].split('\\" in place of \\"')
        q = s.rfind('\\"', 0, a); o = s.rfind('\\"', 0, q); line = s[o:q]
        hit = re.search('भेज रही हूँ|भेज रहे हैं', now)
        assert hit and line.count(now) == 1 and 'भेज दिया' not in line, (w, now)
        line = line.replace(now, now[:hit.end()] + ' ' + SEND + now[hit.end():])
        shut = now[:hit.end()].strip() + now[hit.end():]
        note = IFL + ' (as written only if `link_sent` = NO. YES or RESENT: say \\"' + sent + '\\" in place of \\"' + shut + '\\" and leave the send tool out. FAILED: leave the link words and the send tool out)' + OFFL
        s = s[:o] + line + s[q:a] + note + s[z + len(POST):]; j = o + len(line); k += 1
    assert k == lines, (w, k)
    # Step 1 and Step 1a
    s = sub('(भेज रही हूँ)(…(?:(?!' + Q + ').)*' + Q + r') \[Use @\|\|send_payment_link\|\|(?: — send is silent; keep speaking Hindi)?\]', lambda m: f'{m[1]} {SEND}{m[2]}', s, w, 6)
    # the close: end-call goes inside the quotes, before the note behind the line
    CAP = ' → **silently capture the offered date** → '
    N = r'(' + re.escape(IFL) + r' \(as written only if (?:(?!send tool out\)).)*send tool out\)' + re.escape(OFFL) + ')'
    ends = s.count(END)
    s = re.sub(Q + N + '(' + re.escape(CAP) + ')? ?' + re.escape(END), lambda m: f' {END}\\"{m[1]}' + (' (silently capture the offered date)' if m[2] else ''), s)
    s = s.replace('\\"' + CAP + END, f' {END}\\" (silently capture the offered date)')
    assert s.count(END) == ends, (w, 'end-call count changed')
    s = sub(Q + ' → Tag WN ' + re.escape(END), lambda m: f' {END}\\" → Tag WN', s, w, 3)
    s = inside(s)
    # words and rules
    s = s.replace('`[Wait]`, `' + END + '`, ', '`[Wait]`, ')
    s = s.replace('[[IF link_enabled]][Use ' + SEND + '], [[ENDIF link_enabled]]', '')
    s = rep(s, '**Never say a bracketed marker aloud.**', f'**Never say a bracketed marker aloud.** **{IN_LINE}**', w, 3)
    s = rep(s, 'You end the call ONLY by reaching an authored terminal path', f'**{CLOSE}** You end the call ONLY by reaching an authored terminal path', w, 3)
    for a, b in (('offer callback, END.', 'offer callback, then end the call.'), ('acknowledge-and-close, then END on the standard close', 'acknowledge-and-close, then end the call on the standard close'), ('speak once, END.', 'speak once, then end the call.')):
        s = rep(s, a, b, w, 3)
    if w == 'bptp':
        s = rep(s, 'that WAS the closing: END THE CALL, speak', 'that WAS the closing: end the call, speak', w, 3)
        s = rep(s, 'was the closing — END.', 'was the closing — end the call.', w, 3)
    s = rep(s, 'A line that says you are sending the link carries the send action: fire it in that same turn.', 'A line that says you are sending the link carries the send tool inside it: it sends as you say it.', w, 3)
    done(s, w); p.write_text(s, encoding='utf-8')

# ── NPA (Settlement, one extra discount, Legal)
p = ENG / 'npa.js'; s = p.read_text(encoding='utf-8'); w = 'npa'
s = NOTE.sub(lambda m: f'{END} ({m[2]})', s)
s = s.replace('[Wait], [' + END + '], [pause]', '[Wait], [pause]').replace('[' + END + ']', END)
s = inside(s)
s = sub(r'Never say a bracketed marker aloud\.', lambda m: m[0] + ' ' + IN_LINE, s, w, s.count('Never say a bracketed marker aloud.'))
F = lambda f, m_: r'\[\[IF agent_gender__female\]\]' + f + r'\[\[ELSE agent_gender__female\]\]' + m_ + r'\[\[ENDIF agent_gender__female\]\]'
RAHI, DETI = F('भेज रही हूँ', 'भेज रहा हूँ'), F('भेज देती हूँ', 'भेज देता हूँ')
put = lambda m: f'{m[1]} {SEND}{m[2]}'
USE = r'(?:\\n)*( ?)\[Use @\|\|send_payment_link\|\|\]'
s = sub('(' + RAHI + ')((?:, बस दो minute का काम है। आ गया क्या\\?|…)' + Q + ')' + USE, lambda m: put(m), s, w, s.count('[[ENDIF agent_gender__female]], बस दो minute का काम है। आ गया क्या?\\"') + s.count('मैं एक बार दोबारा [[IF agent_gender__female]]भेज रही'))
s = sub('(' + DETI + ')(, उसमें amount ख़ुद डाला जा सकता है।' + Q + ')' + USE, put, s, w, s.count('उसमें amount ख़ुद डाला जा सकता है।\\" [Use'))
s = sub('(' + RAHI + ')( - इस पर अभी payment कर दीजिए।)', put, s, w, 3)
s = sub('(' + RAHI + ')( ताकि आपके पास रहे।)', put, s, w, 1)
s = sub('(' + DETI + ')( ताकि आपके पास रहे।)', put, s, w, 4)
s = sub('(' + DETI + ')(, free होकर आज ही कर लीजिए।)', put, s, w, 2)
s = sub('(पर payment link ' + RAHI + ')(, उसमें)', put, s, w, 1)
s = sub('(एक बार फिर ' + RAHI + ')(।' + Q + r') \[@\|\|send_payment_link\|\|\]', put, s, w, 1)
s = sub('(मैं अभी link ' + RAHI + ')(, आ गया क्या\\?)', put, s, w, s.count('[[ENDIF agent_gender__female]], आ गया क्या?'))
s = rep(s, ' and fire ' + SEND + ' in the same turn. Tell them', ' The line sends the link. Tell them', w, 1)
s = rep(s, 'इस पर अभी payment कर दीजिए।" FIRE ' + SEND + ' AT ONCE and go to Link Step 1.', 'इस पर अभी payment कर दीजिए।" The line sends the link; then Link Step 1.', w, 1)
s = rep(s, 'OR ASKS HOW - FIRE ' + SEND + ' AT ONCE and go to Link Step 1.', 'OR ASKS HOW - go to Link Step 1 AT ONCE: its line sends the link.', w, 2)
s = sub(r'(LINK STEP 1 - SEND AND CONFIRM RECEIPT \(WAIT\)\.)', lambda m: m[1] + esc(' If the line you just said already sent the link, do not say this line and do not send again: ask only "आ गया क्या?" and go on from there.'), s, w, s.count('LINK STEP 1 - SEND AND CONFIRM RECEIPT (WAIT).'))
s = sub(r'and nothing is sent again - the only resend is Link Step 1a\.', lambda m: 'and nothing is sent again: a line that carries the send tool is then said without it, as a reminder that the link is with them - the only resend is Link Step 1a.', s, w, s.count('and nothing is sent again - the only resend is Link Step 1a.'))
done(s, w); p.write_text(s, encoding='utf-8')
print('tools inside the spoken lines: ok')
