"""Area: pay. See SPEC in the build notes; edits apply to the base templated text.

Makes each way to pay switchable (pay_link, pay_branch, pay_field_pickup, all default on; at least one
on is enforced elsewhere) and templates the link's channels, methods and resends.
"""
from .common import rep, IF, G  # noqa: F401

L, B, C = 'pay_link', 'pay_branch', 'pay_field_pickup'

FIELDS = {
    'stab_link_channels': {
        'label': 'Payment link goes on', 'type': 'select', 'default': 'both', 'required': True, 'help': '', 'group': 'Advanced',
        'options': [{'value': 'both', 'label': 'WhatsApp and SMS'}, {'value': 'whatsapp', 'label': 'WhatsApp'}, {'value': 'sms', 'label': 'SMS'}],
        'plain': 'Where the payment link arrives. The bot tells the customer this when it sends the link.',
        'show_if': {'field': 'pay_link', 'equals': True},
        'section': 'npay', 'summary_label': 'Link sent on', 'applies_to': ['stabilize']},
    'link_methods': {
        'label': 'Ways to pay on the link', 'type': 'select', 'default': 'upi_card_nb', 'required': True, 'help': '', 'group': 'Advanced',
        'options': [{'value': 'upi_card_nb', 'label': 'UPI, card or net banking'}, {'value': 'upi_only', 'label': 'UPI only'},
                    {'value': 'upi_card', 'label': 'UPI or card'}, {'value': 'upi_nb', 'label': 'UPI or net banking'}],
        'plain': 'What the link accepts. The bot names these while walking the customer through the link, and only suggests these when a payment fails.',
        'show_if': {'field': 'pay_link', 'equals': True},
        'section': 'npay', 'summary_label': 'Ways to pay on the link', 'applies_to': ['stabilize']},
    'link_resends': {
        'label': 'Link resends per call', 'type': 'select', 'default': '1', 'required': True, 'help': '', 'group': 'Advanced',
        'options': [{'value': '0', 'label': 'None'}, {'value': '1', 'label': 'One'}, {'value': '2', 'label': 'Two'}],
        'plain': 'How many times the bot may send the link again when the customer says it has not arrived.',
        'show_if': {'field': 'pay_link', 'equals': True},
        'section': 'npay', 'summary_label': 'Link resends', 'applies_to': ['stabilize']},
}
OPTIONAL_KEYS = {}

# ---------- helpers ----------

CH_EN = IF('stab_link_channels__both', 'WhatsApp and SMS', IF('stab_link_channels__whatsapp', 'WhatsApp', 'SMS'))
CH_HI = IF('stab_link_channels__both', 'WhatsApp और SMS', IF('stab_link_channels__whatsapp', 'WhatsApp', 'SMS'))
CH_SL = IF('stab_link_channels__both', 'WhatsApp/SMS', IF('stab_link_channels__whatsapp', 'WhatsApp', 'SMS'))
NUM = IF('stab_link_channels__sms', 'their number', 'their WhatsApp number')


def LM(upi_card_nb, upi_only, upi_card, upi_nb):
    """Pick the text for the link_methods setting (an unknown value reads as the default)."""
    return IF('link_methods__upi_only', upi_only, IF('link_methods__upi_card', upi_card, IF('link_methods__upi_nb', upi_nb, upi_card_nb)))


def CARD(x):
    """x only when the link takes cards."""
    return sw('link_methods__upi_only', '', sw('link_methods__upi_nb', '', x))


RES = IF('link_resends__1', 'one resend', IF('link_resends__0', 'no resend', 'two resends'))


def sw(flag, a, b):
    """IF flag a ELSE b, collapsed when both sides are the same or one is empty."""
    if a == b:
        return a
    if b == '':
        return IF(flag, a)
    if a == '':
        return f'[[IF {flag}]][[ELSE {flag}]]{b}[[ENDIF {flag}]]'
    return IF(flag, a, b)


def build(fn, flags=(L, B, C), env=None):
    """Render fn(l, b, c) for every on/off mix of the given flags (flags not listed stay True)."""
    env = dict(env or {L: True, B: True, C: True})
    if not flags:
        e = dict(env)
        if not (e[L] or e[B] or e[C]):     # cannot happen (at least one way is on): reuse branch-only
            e[B] = True
        return fn(e[L], e[B], e[C])
    f, rest = flags[0], flags[1:]
    return sw(f, build(fn, rest, {**env, f: True}), build(fn, rest, {**env, f: False}))


def ways(l, b, c, link, cash, branch):
    return [x for x, on in ((link, l), (cash, c), (branch, b)) if on]


def or_list(items, oxford=False):
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f'{items[0]} or {items[1]}'
    return ', '.join(items[:-1]) + (', or ' if oxford else ' or ') + items[-1]


def hi_statement(l, b, c):
    if l:
        return 'Payment आप link से online कर सकते हैं, ये ठीक रहेगा ना?'
    if c:
        return 'Payment के लिए हमारी field team आकर cash ले लेगी, ये ठीक रहेगा ना?'
    return 'Payment आप अपनी nearest branch जाकर कर सकते हैं, ये ठीक रहेगा ना?'


def hi_question(l, b, c, hamari=True):
    ft = ('हमारी ' if hamari else '') + 'field team को cash'
    w = ways(l, b, c, 'link से online', ft, 'branch जाकर')
    if len(w) == 3:
        return f'Payment कैसे करना चाहेंगे, {w[0]}, {w[1]}, या {w[2]}?'
    if len(w) == 2:
        return f'Payment कैसे करना चाहेंगे, {w[0]} या {w[1]}?'
    return hi_statement(l, b, c)


def hi_on(l, b, c):
    w = ways(l, b, c, 'link से online', 'हमारी field team को cash देकर', 'branch जाकर')
    if len(w) == 2:
        return f'आप {w[0]} या {w[1]} कर सकते हैं, कौन सा ठीक रहेगा?'
    if l:
        return 'आप link से online कर सकते हैं।'
    if c:
        return 'हमारी field team आकर cash ले लेगी।'
    return 'आप अपनी nearest branch जाकर कर सकते हैं।'


HI_OFF = {'link': ('the link', 'Link वाला option इस call पे नहीं है।'),
          'cash': ('cash collection', 'Cash collection इस call पे नहीं हो पाएगा।'),
          'branch': ('the branch', 'Branch वाला option इस call पे नहीं है।')}


def off_lines(l, b, c):
    n = l + b + c
    if n == 3:
        return ''
    s = (' If they ask for a way that is not offered on this call: one line that it is not available on this call, then the '
         + ('way that is' if n == 1 else 'ways that are') + ', and you go on.')
    for k, on in (('link', l), ('cash', c), ('branch', b)):
        if not on:
            name, line = HI_OFF[k]
            s += f' Asked for {name}, it sounds like: {line} {hi_on(l, b, c)}'
    return s


# ---------- prompt ----------

def obj_method(l, b, c):
    w = ways(l, b, c, 'a link to pay online', 'cash collected by the field team', 'the branch')
    n = len(w)
    if n == 3:
        s = 'One question offering all three ways, ' + or_list(w, True) + '. Go with what they choose (File 4, STEP 5).'
    elif n == 2:
        s = f'One question offering both ways, {w[0]} or {w[1]}. Go with what they choose (File 4, STEP 5).'
    else:
        s = f'Only one way is offered on this call, {w[0]}: no choice to ask, one sentence telling them how they will pay, ending in ये ठीक रहेगा ना?; a yes goes on (File 4, STEP 5).'
    if l:
        s += ' If they want to pay right now, the link goes now.'
    raised = (['cash'] if c else []) + (['the branch'] if b else []) + (['a day for collection'] if c else [])
    s += (f' If they raise {or_list(raised) if raised else "how they will pay"} before THE AGREEMENT LINE, answer in a few words, keep it, '
          'and take it up here; it never skips THE MONTH END TURN or the pushes.')
    if n < 3:
        s += (' If they ask for a way that is not offered on this call: one line that it is not available on this call, and the '
              + ('way that is' if n == 1 else 'ways that are') + ' (File 4, STEP 5).')
    return s + ' For a split, the method is for the first part.'


def flow_method(l, b, c):
    n = l + b + c
    if n == 1:
        return ('Only one way is offered on this call, so there is no choice to ask: one sentence telling them how they will pay, ending in a confirm tag; a yes goes to its step below. '
                'If only the minimum, or the first part of a split, is due first, it is for that payment. It sounds like: '
                + hi_statement(l, b, c) + off_lines(l, b, c))
    short = 'link, cash या branch' if n == 3 else ' या '.join(ways(l, b, c, 'link', 'cash', 'branch'))
    return (('One question offering all three ways' if n == 3 else 'One question offering both ways')
            + ', and you go with their choice. If they name a way while you are still asking, or talk over it, that is their choice: '
            'take it, never ask the whole question again. If they cut in before choosing, ask only the short form: ' + short
            + '? If only the minimum, or the first part of a split, is due first, the method is for that payment. It sounds like: '
            + hi_question(l, b, c) + off_lines(l, b, c))


def other_ways(l, b, c, both, cash, branch, none):
    if b and c:
        return both
    if c:
        return cash
    if b:
        return branch
    return none


def locked(l, b, c):
    if l and b:
        return 'offer the link and the branch only.'
    if l:
        return 'offer the link only.'
    if b:
        return 'offer the branch only.'
    return ('no other way is offered on this call: lock their amount and day as a dated commitment, '
            'tell them customer care can help with how to pay, then CLOSE_PTP.')


def path_e(l, b, c):
    if l:
        return 'Only if they themselves insist on paying before you close may you send the link at the amount they name, with no push.'
    cash = 'through cash collection by the field team'
    x = ways(l, b, c, '', cash, 'at their nearest {{bank_name}} branch')
    if c:
        x[-1] += (' (if field_card_locked is TRUE, the branch only)' if b
                  else ' (if field_card_locked is TRUE, instead that customer care can help with how)')
    return ('Only if they themselves insist on paying before you close may you tell them in one line that they can pay the amount they name '
            + or_list(x) + ', with no push.')


def receipt(l, b, c):
    p = ['online, the success screen shows a reference'] if l else []
    x = ' or '.join(y for y, on in (('at the branch', b), ('from the field team', c)) if on)
    if x:
        p.append(x + ', they get a receipt there')
    return 'Receipt: ' + '; '.join(p) + '.'


def prompt(name, t):
    w = 'pay/' + name
    if name == '2_Objective.md':
        t = rep(t, 'in two places: PAY NOW and THE FALLBACK, each with THE DISCLAIMER.',
                IF(L, 'in two places: PAY NOW and THE FALLBACK, each with THE DISCLAIMER.', 'in one place: THE FALLBACK, with THE DISCLAIMER.'), 1, w)
        t = rep(t, 'except at the lock and on the link.', 'except at the lock' + IF(L, ' and on the link') + '.', 1, w)
        t = rep(t, 'except at the lock and when telling them what to enter on the link.',
                'except at the lock' + IF(L, ' and when telling them what to enter on the link') + '.', 1, w)
        t = rep(t, 'fallback_amount in THE FALLBACK; paid_now_amount in PAY NOW; and',
                'fallback_amount in THE FALLBACK; ' + IF(L, 'paid_now_amount in PAY NOW; ') + 'and', 1, w)
        # PAY NOW
        t = rep(t, 'take it before anything else. At or above the minimum, it is THE LOCK with today as the day. ',
                IF(L, 'take it before anything else. At or above the minimum, it is THE LOCK with today as the day. ',
                   'handle it before anything else. No payment is taken on this call. At or above the minimum, it is THE LOCK with today as the day, then THE PAYMENT METHOD for today. '), 1, w)
        bm = 'Below the minimum: paid_now_amount = their figure. One short turn welcomes it and offers the link (मैं अभी link भेज दूँ?); a yes fires the link and STEP 5A guides the payment. '
        t = rep(t, bm, IF(L, bm, "Below the minimum: it is THE CUSTOMER'S FIGURE like any other offer below the minimum, welcomed without fixing it, today kept as their day for THE TEST, and the minimum stays the ask. "), 1, w)
        dn = (' When they say the payment is done: the thanks and checks of STEP 5A, then THE DISCLAIMER with one question asking which day by the last payment day '
              'the rest can come. A day by then: THE TEST, then THE AGREEMENT LINE for the rest. Anything else: CLOSE_PAID. After PAY NOW, no cost and no rung is said again on this call.')
        t = rep(t, dn, IF(L, dn), 1, w)
        t = rep(t, 'never the next rung and never a cost, except PAY NOW, which comes first.',
                'never the next rung and never a cost' + IF(L, ', except PAY NOW, which comes first.',
                                                            ', and that includes PAY NOW below the minimum, since nothing is paid on this call.'), 1, w)
        t = rep(t, 'THE PAYMENT METHOD. Its question ends THE AGREEMENT LINE,',
                'THE PAYMENT METHOD. Its ' + build(lambda l, b, c: 'question' if l + b + c > 1 else 'line') + ' ends THE AGREEMENT LINE,', 1, w)
        # THE PAYMENT METHOD
        t = rep(t, obj_method(True, True, True), build(obj_method), 1, w)
        t = rep(t, ' off topic strike, a link that fails twice.', ' off topic strike' + IF(L, ', a link that fails twice') + '.', 1, w)
        t = rep(t, 'the link arrives on WhatsApp and SMS; ', IF(L, 'the link arrives on ' + CH_EN + '; '), 1, w)
        t = rep(t, 'a cash collection request goes to the team, who contact them on this number; ',
                IF(C, 'a cash collection request goes to the team, who contact them on this number; '), 1, w)
        t = rep(t, ' · paid_now_amount', IF(L, ' · paid_now_amount'), 1, w)
        t = rep(t, ' · link_sent (one resend)', IF(L, ' · link_sent (' + RES + ')'), 1, w)
        tool = ('@||send_payment_link|| sends the payment link on WhatsApp and SMS. It fires only after identity is confirmed and the customer has chosen the link, '
                'before the sentence that announces it, and only in four places: an amount is agreed; PAY NOW; THE FALLBACK once its amount and day are agreed; '
                'PATH E, when they themselves insist on paying. One resend per call. The customer can edit the amount on the link, so always tell them which amount to enter.\n\n')
        new = (tool.replace('on WhatsApp and SMS', 'on ' + CH_EN)
               .replace('One resend per call.', IF('link_resends__1', 'One resend per call.',
                                                   IF('link_resends__0', 'No resend: a link that has not arrived is not sent again.', 'At most two resends per call.'))))
        t = rep(t, tool, IF(L, new), 1, w)
        t = rep(t, 'A callback and a cash collection are things you note in words.',
                'A callback ' + IF(C, 'and a cash collection are things', 'is a thing') + ' you note in words.', 1, w)

    elif name == '3_Response_Guidelines.md':
        t = rep(t, ' · link मिल गया क्या?', IF(L, ' · link मिल गया क्या?'), 1, w)

        def ya(l, b, c):
            n = l + b + c
            if n == 1:
                return 'allowed in only one question, THE CHECK'
            return ('allowed in only two questions, the payment method question, where '
                    + ('all three ways are' if n == 3 else 'both ways are') + ' offered, and THE CHECK')
        t = rep(t, ya(True, True, True), build(ya), 1, w)
        t = rep(t, 'Natural English words: payment, link, account,', 'Natural English words: payment, ' + IF(L, 'link, ') + 'account,', 1, w)
        t = rep(t, '7. It takes a few minutes on the link, and you stay on the line while they do it.\n8. ',
                IF(L, '7. It takes a few minutes on the link, and you stay on the line while they do it.\n8. ', '7. '), 1, w)
        t = rep(t, 'only facts 1, 2, 4, 5, 6, 7 and 8.', 'only facts 1, 2, 4, 5, 6' + IF(L, ', 7 and 8', ' and 7') + '.', 1, w)
        cw = ' Before a card payment, warn first that the details go on their own screen and are never spoken aloud.'
        t = rep(t, cw, IF(L, CARD(cw)), 1, w)

    elif name == '4_Conversation_Flow.md':
        pn = ('It sounds like: अभी कर रहे हैं, ये बहुत अच्छी बात है। मैं अभी link भेज दूँ? After STEP 5A and their done, THE DISCLAIMER with the question for the rest. '
              'It sounds like: बहुत अच्छा किया, इससे overdue कम हुआ है। बस सिबिल वाला फ़ायदा तभी मिलेगा जब बाकी [rest] रुपये भी उनतीस तक आ जाएँ। बाकी किस दिन तक हो पाएगा?')
        t = rep(t, pn, IF(L, pn, "Nothing is paid on this call: at or above the minimum it is THE LOCK with today as the day, then THE AGREEMENT LINE and the payment method; "
                                 'It sounds like: आज ही कर देंगे, ये बहुत अच्छी बात है। तो [amount] रुपये आज के लिए पक्का रखते हैं। '
                                 "Below the minimum it is their figure (File 2, THE CUSTOMER'S FIGURE), welcomed without fixing it, then File 2, AFTER AN OFFER. "
                                 'It sounds like: आज ही कुछ करना चाहते हैं, ये अच्छी बात है।'), 1, w)
        t = rep(t, ' · PAYMENT_CLAIMED_UNVERIFIED · ', IF(L, ' · PAYMENT_CLAIMED_UNVERIFIED') + ' · ', 1, w)
        ml = build(lambda l, b, c: 'question' if l + b + c > 1 else 'line')
        t = rep(t, 'otherwise it may end with the payment method question.', 'otherwise it may end with the payment method ' + ml + '.', 1, w)
        t = rep(t, 'Then the payment method question as its own turn.', 'Then the payment method ' + ml + ' as its own turn.', 1, w)
        t = rep(t, 'Payment कैसे करना चाहेंगे, link से online, field team को cash, या branch जाकर?',
                build(lambda l, b, c: hi_question(l, b, c, hamari=False)), 1, w)
        t = rep(t, flow_method(True, True, True), build(flow_method), 1, w)
        # 5A (link only): edits inside first; no pay_link flag may appear inside its block
        t = rep(t, 'One sentence that it is going on WhatsApp and SMS,', 'One sentence that it is going on ' + CH_EN + ',', 1, w)
        t = rep(t, 'Link अभी WhatsApp और SMS पे', 'Link अभी ' + CH_HI + ' पे', 1, w)
        t = rep(t, 'offer cash collection or the branch once; if neither, check their WhatsApp number is right',
                build(lambda l, b, c: other_ways(l, b, c, 'offer cash collection or the branch once; if neither, ',
                                                 'offer cash collection once; if not, ', 'offer the branch once; if not, ', ''), (B, C))
                + 'check ' + NUM + ' is right', 1, w)
        t = rep(t, 'choose UPI, card or net banking;', 'choose ' + LM('UPI, card or net banking', 'UPI', 'UPI or card', 'UPI or net banking') + ';', 1, w)
        t = rep(t, ' Before a card payment, the warning in File 3, CREDENTIALS.', CARD(' Before a card payment, the warning in File 3, CREDENTIALS.'), 1, w)
        nw = ('in process or try another method, wait, then another method; declined or a limit, another UPI app, card or net banking, never suggest splitting; '
              'UPI PIN rejected, re enter once, then another method;')
        t = rep(t, nw, LM(nw, nw.replace('another method', 'another UPI app').replace(', card or net banking', ''),
                          nw.replace(', card or net banking', ' or card'), nw.replace(', card or net banking', ' or net banking')), 1, w)
        t = rep(t, 'Link not received: resend once a call ⬅️ ⟦TRIGGER: resend @||send_payment_link||, ONCE ONLY⟧ and ask them to check.',
                'Link not received: ' + IF('link_resends__1', 'resend once a call ⬅️ ⟦TRIGGER: resend @||send_payment_link||, ONCE ONLY⟧ and ask them to check.',
                                           IF('link_resends__0', 'no resend on this call; check the number is right and ask them to check once more.',
                                              'resend up to twice a call ⬅️ ⟦TRIGGER: resend @||send_payment_link||, TWICE AT MOST⟧ and ask them to check each time.')), 1, w)
        t = rep(t, 'Still nothing and they want to pay: offer cash collection or the branch.',
                'Still nothing and they want to pay: ' + build(lambda l, b, c: other_ways(
                    l, b, c, 'offer cash collection or the branch.', 'offer cash collection.', 'offer the branch.', 'take a dated commitment.'), (B, C)), 1, w)
        t = rep(t, 'After two failed methods, offer cash collection or the branch, or take a dated commitment.',
                'After two failed ' + LM('methods', 'UPI apps', 'methods', 'methods') + ', ' + build(lambda l, b, c: other_ways(
                    l, b, c, 'offer cash collection or the branch, or take', 'offer cash collection, or take', 'offer the branch, or take', 'take'), (B, C))
                + ' a dated commitment.', 1, w)
        t = rep(t, 'If they ask which is easiest: the link, because it takes a few minutes and you stay on the line.\n\n5A. THE LINK.',
                '[[IF pay_link]]' + build(lambda l, b, c: 'If they ask which is easiest: the link, because it takes a few minutes and you stay on the line.\n\n'
                                          if (b or c) else '', (B, C)) + '5A. THE LINK.', 1, w)
        t = rep(t, "continue only with the customer's own consent.\n\n5B. CASH COLLECTION.",
                "continue only with the customer's own consent.\n\n[[ENDIF pay_link]][[IF pay_field_pickup]]5B. CASH COLLECTION.", 1, w)
        t = rep(t, 'cash collection is not offered; offer the link and the branch only.',
                'cash collection is not offered; ' + build(locked, (L, B)), 1, w)
        t = rep(t, 'ये ठीक रहेगा ना?\n\n5C. THE BRANCH.', 'ये ठीक रहेगा ना?\n\n[[ENDIF pay_field_pickup]][[IF pay_branch]]5C. THE BRANCH.', 1, w)
        t = rep(t, '\n\nPATHS', '\n\n[[ENDIF pay_branch]]PATHS', 1, w)  # 5C ends with the timings line (values may switch it)
        t = rep(t, 'no visit, field team or cash collection is mentioned again',
                IF(C, 'no visit, field team or cash collection is', 'no visit or field team is') + ' mentioned again', 1, w)
        t = rep(t, path_e(True, True, True), build(path_e), 1, w)
        t = rep(t, ' If a link was sent, pay on the link.', IF(L, ' If a link was sent, pay on the link.'), 1, w)
        cp = ('CLOSE_PAID: a short good wish only, since the thanks was already said; after PAY NOW below the minimum with no day for the rest, '
              'one sentence of THE DISCLAIMER first. PAYMENT_CLAIMED_UNVERIFIED, or PART_PAID_ON_CALL after PAY NOW below the minimum. ')
        t = rep(t, cp, IF(L, cp), 1, w)
        t = rep(t, 'the reminder call, the link if sent, THE COMMITMENT REMINDER', 'the reminder call,' + IF(L, ' the link if sent,') + ' THE COMMITMENT REMINDER', 1, w)
        lf = 'they can pay the agreed amount at their nearest {{bank_name}} branch as soon as possible'
        ls = ('CLOSE_LINKSENT: the link is with them, the amount to enter, as soon as possible, a good wish. PAYMENT_LINK_SENT. '
              'CLOSE_LINKFAIL: the link is not going through right now, ' + lf + ', a good wish. LINK_FAILED. ')
        t = rep(t, ls, IF(L, ls.replace(lf, sw(B, lf, 'they can pay the agreed amount as soon as possible, and customer care can help with how'))), 1, w)
        ck = ('CLOSE_CASHPICKUP: the request is sent, the team will contact them on this number, take a receipt, THE COMMITMENT REMINDER, a good wish. '
              'No day, time or person. CASH_PICKUP_REQUESTED. ')
        t = rep(t, ck, IF(C, ck), 1, w)
        br = 'CLOSE_BRANCH: go by the agreed day, take a receipt, THE COMMITMENT REMINDER, a good wish. BRANCH_PAYMENT_CHOSEN. '
        t = rep(t, br, IF(B, br), 1, w)
        t = rep(t, ' · PART_PAID_ON_CALL', IF(L, ' · PART_PAID_ON_CALL'), 1, w)
        t = rep(t, ' · CASH_PICKUP_REQUESTED', IF(C, ' · CASH_PICKUP_REQUESTED'), 1, w)
        t = rep(t, ' · BRANCH_PAYMENT_CHOSEN', IF(B, ' · BRANCH_PAYMENT_CHOSEN'), 1, w)
        t = rep(t, ' · PAYMENT_LINK_SENT · LINK_FAILED', IF(L, ' · PAYMENT_LINK_SENT · LINK_FAILED'), 1, w)
        pp = ' PART_PAID_ON_CALL wins over PTP_BELOW_MIN when a payment below the minimum was made on the call; a day noted for the rest is recorded beside it.'
        t = rep(t, pp, IF(L, pp), 1, w)
        t = rep(t, 'amount_locked, paid_now_amount, fallback_amount', 'amount_locked, ' + IF(L, 'paid_now_amount, ') + 'fallback_amount', 1, w)

    elif name == '5_FAQs.md':
        lk = 'Link भेजो: the amount first; once agreed, File 4, STEP 5. Link पे कितना डालूँ: amount_locked, or ptp_amount if that is what is due now.'
        t = rep(t, lk, IF(L, lk, 'Link भेजो: the link is not offered on this call; File 4, STEP 5.'), 1, w)
        t = rep(t, 'Cash, collection, branch: File 4, STEP 5.',
                'Cash, collection, branch: File 4, STEP 5' + build(lambda l, b, c: '' if (b and c) else ', which also covers a way not offered on this call', (B, C)) + '.', 1, w)
        t = rep(t, receipt(True, True, True), build(receipt), 1, w)
    return t


# ---------- analyser ----------

def an_channels(l, b, c):
    items = []
    if l:
        items.append('[[IF agent_gender__female]]her[[ELSE agent_gender__female]]his[[ENDIF agent_gender__female]] ' + CH_SL
                     + ' link (after identity and an agreed amount; ' + RES + ') walked live (5A)')
    if c:
        items.append('field-team cash collection (5B)')
    if b:
        items.append('branch (5C)')
    s = 'Channels: ' + ', '.join(items) + '.'
    off = [x for x, on in (('the link', l), ('cash collection', c), ('the branch', b)) if not on]
    if off:
        s += ' Not offered on this bot: ' + ' and '.join(off) + '.'
    return s


def an_bc(l, b, c):
    if b and c:
        return ('- BRANCH_PAYMENT / CASH_PICKUP: chose the branch (5C) / field-team cash collection (5B) with amount and day on or before THE LAST PAYMENT DAY. '
                'SCHEDULED_VISIT and NACH_REP do not exist: never emit.')
    if b:
        return ('- BRANCH_PAYMENT: chose the branch (5C) with amount and day on or before THE LAST PAYMENT DAY. '
                'CASH_PICKUP, SCHEDULED_VISIT and NACH_REP do not exist: never emit; a dated cash plan is PTP or FPTP by its day.')
    if c:
        return ('- CASH_PICKUP: chose field-team cash collection (5B) with amount and day on or before THE LAST PAYMENT DAY. '
                'BRANCH_PAYMENT, SCHEDULED_VISIT and NACH_REP do not exist: never emit; a dated branch plan is PTP or FPTP by its day.')
    return '- BRANCH_PAYMENT, CASH_PICKUP, SCHEDULED_VISIT and NACH_REP do not exist: never emit; a dated branch or cash plan is PTP or FPTP by its day.'


def an_f6b(l, b, c):
    it = ['none']
    if l:
        it += ['link_walk (5A walked)', 'link_sent (not walked)']
    if c:
        it.append('cash_pickup')
    if b:
        it.append('branch_directed')
    if l + b + c > 1:
        it.append('multiple')
    if l:
        it.append('link_sent_early (before identity or an agreed amount, or '
                  + IF('link_resends__1', 'resent twice', IF('link_resends__0', 'resent at all', 'resent three times')) + ': violation)')
    return '- `f6b_method`: ' + ', '.join(it) + '.'


RSN = IF('link_resends__0', 'Link not received (no resend on this bot)', 'Link not received, resent')
SIS = IF('link_resends__0', '[not_received]', '[not_received, resend_requested]')


def an_ex12(l, b, c):
    if l and c:
        return f'12. {RSN}, then cash ₹16,600 on 22 Nov → CASH_PICKUP, sms_issues {SIS}, multiple, cash_collection_team; bot PTP_MINIMUM.'
    if l and b:
        return f'12. {RSN}, then branch ₹16,600 on 22 Nov → BRANCH_PAYMENT, sms_issues {SIS}, multiple; bot PTP_MINIMUM.'
    if l:
        return f'12. {RSN}, then "बाईस को कर दूँगा / दूँगी" (₹16,600) → PTP, ptp_date 2026-11-22, sms_issues {SIS}, link_sent; bot PTP_MINIMUM.'
    if c:
        return '12. "Link भेज दो": not offered on this bot, then cash ₹16,600 on 22 Nov → CASH_PICKUP, cash_pickup, cash_collection_team; bot PTP_MINIMUM.'
    return '12. "Link भेज दो": not offered on this bot, then branch ₹16,600 on 22 Nov → BRANCH_PAYMENT, branch_directed; bot PTP_MINIMUM.'


def analyser(t):
    w = 'pay/6_Analyzer.md'
    t = rep(t, 'in PAY NOW or THE FALLBACK, each with THE DISCLAIMER.', IF(L, 'in PAY NOW or THE FALLBACK, each with THE DISCLAIMER.', 'in THE FALLBACK, with THE DISCLAIMER.'), 1, w)
    t = rep(t, 'Channels: [[IF agent_gender__female]]her[[ELSE agent_gender__female]]his[[ENDIF agent_gender__female]] WhatsApp/SMS link (after identity and an agreed amount; one resend) walked live (5A), field-team cash collection (5B), branch (5C).', build(an_channels), 1, w)
    pd = ('PAID: paid ON THIS CALL at or above the minimum and reports it done, or paid the whole overdue earlier with details (when, how, reference). '
          'PARTIAL_PAID: same, below the minimum (PAY NOW of at least one EMI) or a part paid earlier with details.')
    t = rep(t, pd, IF(L, pd, 'PAID: paid the whole overdue before the call, with details (when, how, reference); no payment is taken on this call. '
                             'PARTIAL_PAID: a part paid before the call, with details.'), 1, w)
    t = rep(t, an_bc(True, True, True), build(an_bc, (B, C)), 1, w)
    t = rep(t, '**Commitment calls** = PTP, FPTP, BRANCH_PAYMENT, CASH_PICKUP.', '**Commitment calls** = PTP, FPTP' + IF(B, ', BRANCH_PAYMENT') + IF(C, ', CASH_PICKUP') + '.', 1, w)
    t = rep(t, 'Overrides PTP, FPTP, RTP, CB, CBF, BRANCH_PAYMENT, CASH_PICKUP;', 'Overrides PTP, FPTP, RTP, CB, CBF' + IF(B, ', BRANCH_PAYMENT') + IF(C, ', CASH_PICKUP') + ';', 1, w)
    t = rep(t, '; dated branch → BRANCH_PAYMENT; dated cash collection → CASH_PICKUP.', IF(B, '; dated branch → BRANCH_PAYMENT') + IF(C, '; dated cash collection → CASH_PICKUP') + '.', 1, w)
    fl = ' A failed link turned into "आज किसी दूसरे account से" → PTP today.'
    t = rep(t, fl, IF(L, fl), 1, w)
    t = rep(t, 'UTP (other) > CASH_PICKUP > BRANCH_PAYMENT > PTP', 'UTP (other) > ' + IF(C, 'CASH_PICKUP > ') + IF(B, 'BRANCH_PAYMENT > ') + 'PTP', 1, w)
    t = rep(t, ' A mid-walk drop with no done report is never PAID.', IF(L, ' A mid-walk drop with no done report is never PAID.'), 1, w)
    t = rep(t, ' Paid-now.', IF(L, ' Paid-now.'), 1, w)
    t = rep(t, 'balance (the rest after PAY NOW), ', IF(L, 'balance (the rest after PAY NOW), '), 1, w)
    t = rep(t, '`positive_channel_affinity`: sms_link, upi_app, bank_app, branch, cash, cash_pickup, nach,',
            '`positive_channel_affinity`: ' + IF(L, 'sms_link, ') + 'upi_app, bank_app, ' + IF(B, 'branch, ') + 'cash, ' + IF(C, 'cash_pickup, ') + 'nach,', 1, w)
    t = rep(t, 'payment_failed, link_not_received, link_send_failed, number_not_registered', 'payment_failed, ' + IF(L, 'link_not_received, link_send_failed, ') + 'number_not_registered', 1, w)
    t = rep(t, ", or the cash collection team's contact (no time → `unclear`).", IF(C, ", or the cash collection team's contact (no time → `unclear`)") + '.', 1, w)
    t = rep(t, '- `f6b_method`: none, link_walk (5A walked), link_sent (not walked), cash_pickup, branch_directed, multiple, link_sent_early (before identity or an agreed amount, or resent twice: violation).', build(an_f6b), 1, w)
    t = rep(t, 'scam_fear; sms_link_issue; want_human;', 'scam_fear; ' + IF(L, 'sms_link_issue; ') + 'want_human;', 1, w)
    t = rep(t, 'how_to_pay, sms_link, branch_location, cash_pickup_time, credit_score_impact',
            'how_to_pay, ' + IF(L, 'sms_link, ') + IF(B, 'branch_location, ') + IF(C, 'cash_pickup_time, ') + 'credit_score_impact', 1, w)
    t = rep(t, 'PART_PAID_ON_CALL, PTP_BELOW_MIN (THE FALLBACK), CASH_PICKUP_REQUESTED, BRANCH_PAYMENT_CHOSEN, PAYMENT_LINK_SENT, LINK_FAILED, ',
            IF(L, 'PART_PAID_ON_CALL, ') + 'PTP_BELOW_MIN (THE FALLBACK), ' + IF(C, 'CASH_PICKUP_REQUESTED, ') + IF(B, 'BRANCH_PAYMENT_CHOSEN, ')
            + IF(L, 'PAYMENT_LINK_SENT, LINK_FAILED, '), 1, w)
    t = rep(t, '`payment_channel_used`: sms_link, upi_app, branch, none.', '`payment_channel_used`: ' + IF(L, 'sms_link, upi_app, ' + IF(B, 'branch, ') + 'none.',
            'none on every call: no payment is taken on this bot.'), 1, w)
    po = 'success_reported, deducted_pending, failed_committed_today, failed_committed_day, failed_no_commitment, abandoned_mid_walk, not_attempted.'
    t = rep(t, '`payment_attempt_outcome`: ' + po, '`payment_attempt_outcome`: ' + IF(L, po, 'not_attempted on every call: no payment is taken on this bot.'), 1, w)
    t = rep(t, ' PAID/PARTIAL_PAID on the call ↔ `amount_paid_on_call` filled and outcome success_reported or deducted_pending.',
            IF(L, ' PAID/PARTIAL_PAID on the call ↔ `amount_paid_on_call` filled and outcome success_reported or deducted_pending.'), 1, w)
    t = rep(t, ' PAYMENT_CLAIMED_UNVERIFIED (paid on this call),', IF(L, ' PAYMENT_CLAIMED_UNVERIFIED (paid on this call),'), 1, w)
    NA = '`not_applicable` on every call: no link is offered on this bot.'
    for k, v in (('`walk_furthest_step`: ', 'none, link_sent, link_received, link_opened, amount_entered, amount_checked, pay_now, method_chosen, pin_otp, success_screen.'),
                 ('`sms_issues`: ', 'not_received, send_failed, link_not_opening, distrust, resend_requested, number_mismatch, otp_not_received, upi_pin_rejected, payment_declined, app_not_opening.'),
                 ('`pending_dues_issue` (link amount screen): ', 'none, typed_less, amount_looks_wrong, wrong_entry; `not_applicable` if the link was not opened.')):
        t = rep(t, '- ' + k + v, '- ' + k + IF(L, v, NA), 1, w)
    t = rep(t, 'customer_requested, third_party, medical, cash_collection_team, none.', 'customer_requested, third_party, medical, ' + IF(C, 'cash_collection_team, ') + 'none.', 1, w)
    t = rep(t, 'payment_method, link_walk, cash_collection, branch, close.', 'payment_method, ' + IF(L, 'link_walk, ') + IF(C, 'cash_collection, ') + IF(B, 'branch, ') + 'close.', 1, w)
    t = rep(t, 'CLOSE_PTP, CLOSE_PAID, CLOSE_CASHPICKUP, CLOSE_BRANCH, CLOSE_LINKSENT, CLOSE_LINKFAIL, CLOSE_NOCOMMIT',
            'CLOSE_PTP, ' + IF(L, 'CLOSE_PAID, ') + IF(C, 'CLOSE_CASHPICKUP, ') + IF(B, 'CLOSE_BRANCH, ') + IF(L, 'CLOSE_LINKSENT, CLOSE_LINKFAIL, ') + 'CLOSE_NOCOMMIT', 1, w)
    t = rep(t, 'payment_confirmed_by_bot, link_sent_claim, link_sent_early, otp_pin_asked', 'payment_confirmed_by_bot, ' + IF(L, 'link_sent_claim, link_sent_early, ') + 'otp_pin_asked', 1, w)
    t = rep(t, 'PTP_BELOW_MIN or PART_PAID_ON_CALL without THE DISCLAIMER', 'PTP_BELOW_MIN' + IF(L, ' or PART_PAID_ON_CALL') + ' without THE DISCLAIMER', 1, w)
    t = rep(t, 'objections, hardship, link issues, callback', 'objections, hardship, ' + IF(L, 'link issues, ') + 'callback', 1, w)
    t = rep(t, '"हो गया" mid-walk = not yet paid; ', IF(L, '"हो गया" mid-walk = not yet paid; '), 1, w)
    # section 11: with the link off, the first record's customer picks the way that is on (cash first, else the branch)
    def way(cash, branch):
        return IF(C, cash, branch)
    t = rep(t, '"हाँ ठीक है, link भेज दो" (14); link sent, received? (15); "हाँ आ गया" (16); CLOSE_PTP: amount to enter, reminder call, COMMITMENT REMINDER, end (17).',
            IF(L, '"हाँ ठीक है, link भेज दो" (14); link sent, received? (15); "हाँ आ गया" (16); CLOSE_PTP: amount to enter, reminder call, COMMITMENT REMINDER, end (17).',
               way('"हाँ, cash दे दूँगा / दूँगी" (14); THE CASH COLLECTION request, ये ठीक रहेगा ना? (15); "हाँ" (16); CLOSE_CASHPICKUP: request sent, team will contact, receipt, COMMITMENT REMINDER, end (17).',
                   '"हाँ, branch जाकर कर दूँगा / दूँगी" (14); THE BRANCH by 20 Nov, ये ठीक रहेगा ना? (15); "हाँ" (16); CLOSE_BRANCH: agreed day, receipt, COMMITMENT REMINDER, end (17).')), 1, w)
    t = rep(t, '"disposition":"PTP","disposition_turn":12', '"disposition":"' + IF(L, 'PTP', way('CASH_PICKUP', 'BRANCH_PAYMENT')) + '","disposition_turn":12', 1, w)
    t = rep(t, '"ptp_date":"2026-11-20","ptp_window":"by_last_payment_day"',
            IF(L, '"ptp_date":"2026-11-20","ptp_window":"by_last_payment_day"', '"ptp_date":"not_applicable","ptp_window":"not_applicable"'), 1, w)
    t = rep(t, '"ptp_amount":10000,"ptp_amount_type":"part","positive_channel_affinity":"sms_link"',
            IF(L, '"ptp_amount":10000,"ptp_amount_type":"part","positive_channel_affinity":"sms_link"',
               '"ptp_amount":"not_applicable","ptp_amount_type":"not_applicable","positive_channel_affinity":"not_applicable"'), 1, w)
    t = rep(t, '"f6b_method":"link_sent"', '"f6b_method":"' + IF(L, 'link_sent', way('cash_pickup', 'branch_directed')) + '"', 1, w)
    t = rep(t, '"walk_furthest_step":"link_received"', '"walk_furthest_step":"' + IF(L, 'link_received', 'not_applicable') + '"', 1, w)
    t = rep(t, '"walk_furthest_step":"none"', '"walk_furthest_step":"' + IF(L, 'none', 'not_applicable') + '"', 1, w)
    t = rep(t, '"close_type":"CLOSE_PTP","goodbye_check_done":true,"bot_violations":[],"next_call_context":"PTP_CUSTOMER_FIGURE',
            '"close_type":"' + IF(L, 'CLOSE_PTP', way('CLOSE_CASHPICKUP', 'CLOSE_BRANCH')) + '","goodbye_check_done":true,"bot_violations":[],"next_call_context":"PTP_CUSTOMER_FIGURE', 1, w)
    t = rep(t, ' Link sent and received; reminder call due.',
            IF(L, ' Link sent and received; reminder call due.', way(' Cash collection requested; the team will contact them.', ' Paying at the branch; reminder call due.')), 1, w)
    e1 = '1. PAY NOW full ₹41,500, success screen → PAID, PAYMENT_CLAIMED_UNVERIFIED, success_reported, CLOSE_PAID.'
    t = rep(t, e1, IF(L, e1, '1. "अभी पूरा कर देता / देती हूँ" (₹41,500): nothing is paid on this call, THE LOCK with today → PTP, ptp_date 2026-11-17, PTP_FULL_OVERDUE.'), 1, w)
    e2 = '2. PAY NOW ₹8,300 (one EMI; minimum two), "बाकी पच्चीस को" → PARTIAL_PAID, pp_paid_amount 8300, balance_date 2026-11-25, PART_PAID_ON_CALL.'
    e2x = ('2. "अभी एक EMI डाल देता / देती हूँ" (₹8,300; minimum two): their figure, not a payment; below_min_offer 8300, the minimum stays the ask; '
           'THE FALLBACK on 8300 for today → PTP, ptp_date 2026-11-17, PTP_BELOW_MIN.')
    e2f = '2. PAY NOW ₹16,600 (two EMIs; minimum three), "बाकी पच्चीस को" → PARTIAL_PAID, pp_paid_amount 16600,'
    if e2f in t:  # the rules module made this example follow floor_emis
        pre = '2. PAY NOW ₹8,300 (one EMI; minimum two), "बाकी पच्चीस को" → PARTIAL_PAID, pp_paid_amount 8300,'
        e2xf = ('2. "अभी दो EMI डाल देता / देती हूँ" (₹16,600; minimum three): their figure, not a payment; below_min_offer 16600, the minimum stays the ask; '
                'THE FALLBACK on 16600 for today → PTP, ptp_date 2026-11-17, PTP_BELOW_MIN.')
        old2 = IF('floor_emis__2', e2f, pre) + e2[len(pre):]
        t = rep(t, old2, IF(L, old2, IF('floor_emis__2', e2xf, e2x)), 1, w)
    else:
        t = rep(t, e2, IF(L, e2, e2x), 1, w)
    t = rep(t, '12. Link not received, resent, then cash ₹16,600 on 22 Nov → CASH_PICKUP, sms_issues [not_received, resend_requested], multiple, cash_collection_team; bot PTP_MINIMUM.', build(an_ex12), 1, w)
    e13 = '13. "Branch पे, सोमवार" (23 Nov) → BRANCH_PAYMENT, ptp_date not_applicable, CLOSE_BRANCH.'
    def e13x(l, b, c):
        h = '13. "Branch पे, सोमवार" (23 Nov): this bot does not offer the branch, so it offers '
        if l and c:
            return h + 'the link or cash collection; a dated link plan → PTP, ptp_date 2026-11-23; dated cash → CASH_PICKUP.'
        if l:
            return h + 'the link; a dated plan on it → PTP, ptp_date 2026-11-23.'
        return h + 'cash collection; a dated cash plan → CASH_PICKUP.'
    t = rep(t, e13, IF(B, e13, build(e13x, (L, C), {L: True, B: False, C: True})), 1, w)
    return t
