"""Area: say. What the bot may say about consequences: field visits, legal recovery, the credit report.

mention_field_visit and mention_legal are existing checkboxes (at least one is on); mention_bureau is new.
Edits apply to the base templated text, after the values module (which turns सिबिल into {{stab_bureau_word}}).
"""
from .common import rep, IF, G  # noqa: F401

FIELDS = {
    'mention_bureau': {
        'label': 'Credit-report impact', 'type': 'checkbox', 'default': True, 'required': False, 'help': '',
        'group': 'Advanced',
        'plain': 'The bot tells the customer that paying by the last payment day helps their credit report, and that the overdue keeps hurting it. Off: it never raises the credit report; asked directly, it answers in one honest line.',
        'section': 'say', 'summary_label': 'Credit-report impact', 'applies_to': ['stabilize'],
    },
}
OPTIONAL_KEYS = {}

F, L, B = 'mention_field_visit', 'mention_legal', 'mention_bureau'
W = '{{stab_bureau_word}}'


def by(fn):
    """Nested [[IF]] over the three flags; fn(f, l, b) -> text. Identical branches collapse."""
    def build(flags, got):
        if not flags:
            return fn(*[got[k] for k in (F, L, B)])
        k, rest = flags[0], flags[1:]
        yes, no = build(rest, {**got, k: True}), build(rest, {**got, k: False})
        if yes == no:
            return yes
        return IF(k, yes, no)
    return build([B, F, L], {})


def names(f, l, b, last='and', items=('FIELD', 'LEGAL', 'CREDIT')):
    xs = [x for x, on in zip(items, (f, l, b)) if on]
    if not xs:
        return items[1]
    if len(xs) == 1:
        return xs[0]
    return (', '.join(xs[:-1]) + f' {last} ' + xs[-1]).replace(' , ', ', ')


def all3(f, l, b):
    return f and l and b


def mentions_label(f, l, b):
    return 'THE THREE MENTIONS' if all3(f, l, b) else 'THE MENTIONS'


def any_of(cap):
    def fn(f, l, b):
        n = names(f, l, b)
        if f + l + b <= 1:
            return f'{n}, if not yet mentioned,' if cap else f'{n} if not yet mentioned'
        return f'{"Any" if cap else "any"} of {n} not yet mentioned'
    return by(fn)


def track_hi(f, l):
    return 'field visit और legal recovery' if f and l else ('field visit' if f else 'legal recovery')


def track_en(f, l):
    return 'field visit and legal recovery' if f and l else ('field visit' if f else 'legal recovery')


OFF_NOTE = by(lambda f, l, b: ''.join([
    '' if f else ' Field visits are never raised by you; asked whether anyone will come, File 5.',
    '' if l else ' Legal recovery is never raised by you; asked what legal step could come, File 4, PATH LEGAL.',
    '' if b else ' The credit report is never raised by you, as a cost or as a benefit; asked about it, File 5.',
]))


def _bureau_word(t):
    # no-op once the values module has run; lets this module be checked alone
    return t if W in t else t.replace('सिबिल', W)


def _label(t, where):
    n = t.count('THE THREE MENTIONS')
    return rep(t, 'THE THREE MENTIONS', by(mentions_label), n, where) if n else t


def prompt(name, t):
    t = _bureau_word(t)
    w = name
    if name == '2_Objective.md':
        t = _label(t, w)
        old = 'The only legal content you ever speak is THE TRACK and the answers in File 5, within THE LIMITS OF FIELD AND LEGAL below.'
        t = rep(t, old, IF(L, old, 'You never raise legal recovery yourself, not even as a possibility; asked directly what legal step could come, you have no detail on that and the branch or customer care can say more, and you never say that nothing can happen.'), 1, w)
        old = 'The only thing you say about what a payment does to field visits and legal recovery is THE TRACK, in possibility words.'
        t = rep(t, old, by(lambda f, l, b: old if f and l else
                           f'The only thing you say about what a payment does to {"field visits" if f else "legal recovery"} is THE TRACK, in possibility words, and you never raise {"legal recovery" if f else "field visits"}.'), 1, w)
        t = rep(t, 'or changes the calls or visits.', IF(F, 'or changes the calls or visits.', 'or changes the calls.'), 1, w)
        t = rep(t, 'no mention of FIELD, LEGAL or CREDIT.', 'no mention of ' + by(lambda f, l, b: names(f, l, b, 'or')) + '.', 1, w)
        t = rep(t, 'Any of FIELD, LEGAL and CREDIT not yet mentioned', any_of(True), 2, w)
        t = rep(t, 'any of FIELD, LEGAL and CREDIT not yet mentioned', any_of(False), 1, w)
        # THE DISCLAIMER
        t = rep(t, f'but the {W} and account benefit (THE REPORT)', 'but the ' + IF(B, f'{W} and account', 'account') + ' benefit (THE REPORT)', 1, w)
        t = rep(t, f'Never that this payment alone improves the {W} or the account', 'Never that this payment alone improves ' + IF(B, f'the {W} or ', '') + 'the account', 1, w)
        # WHY THE LAST PAYMENT DAY
        # the rules module may have written this answer once per last-day option (four copies)
        a = f"the account's position at the close of the month is what goes into their {W} for that month,"
        t = rep(t, a, "the account's position at the close of the month is what " + IF(B, f'goes into their {W}', 'counts') + ' for that month,', t.count(a), w)
        for p in (',', '।'):
            a = f'महीने के आख़िर में account जैसा होता है, वैसा ही {W} में जाता है' + p
            if a in t:
                t = rep(t, a, 'महीने के आख़िर में account जैसा होता है, ' + IF(B, f'वैसा ही {W} में जाता है', 'उस महीने के लिए वही गिना जाता है') + p, t.count(a), w)
        old = f'Never a score, a time of day, or when the {W} will change.'
        t = rep(t, old, IF(B, old, 'Never a time of day.'), 1, w)
        # THE REPORT (bureau off: the account benefit only)
        t = rep(t, 'THE REPORT, the mention of CREDIT.', IF(B, 'THE REPORT, the mention of CREDIT.', 'THE REPORT, the account benefit.'), 1, w)
        t = rep(t, f'the worst condition it is in now, and that shows in their {W}.', 'the worst condition it is in now' + IF(B, f', and that shows in their {W}', '') + '.', 1, w)
        t = rep(t, f', और ये आपके {W} में भी दिखेगा।', IF(B, f', और ये आपके {W} में भी दिखेगा', '') + '।', 1, w)
        t = rep(t, f', और वो सुधार आपके {W} में भी जाएगा।', IF(B, f', और वो सुधार आपके {W} में भी जाएगा', '') + '।', 1, w)
        old = f'When they ask what they get out of it, the everyday version: आगे कभी loan, credit card या EMI पर phone लेना हो, तो सबसे पहले {W} देखा जाता है। उनतीस तक छह हज़ार भर दिए, तो इस महीने आपका {W} और ख़राब होने से बचेगा।\n'
        t = rep(t, old, IF(B, old, ''), 1, w)
        t = rep(t, f'जैसा बताया, {W} वाली बात इसी से संभलेगी।', 'जैसा बताया, ' + IF(B, f'{W} वाली बात इसी से संभलेगी', 'account की हालत इसी से संभलेगी') + '।', 1, w)
        old = f'Never a score or a number for it, never that the {W} becomes ठीक or साफ़, never blacklist, for life, or a promise that they will get a loan, and never'
        t = rep(t, old, IF(B, old, 'You never bring the credit report into it, and never'), 1, w)
        # THE TRACK
        t = rep(t, 'THE TRACK, the mention of FIELD and LEGAL. Accounts more than three months overdue come under the field visit and legal recovery process;',
                'THE TRACK, the mention of ' + by(lambda f, l, b: names(f, l, 0)) + '. Accounts more than three months overdue come under the '
                + by(lambda f, l, b: track_en(f, l)) + ' process;', 1, w)
        # THE MENTIONS
        t = rep(t, '. FIELD, LEGAL and CREDIT are each mentioned once on every call that reaches the amount conversation, and never twice. Each is mentioned in the first of these places to come: THE REPORT (CREDIT); THE TRACK (FIELD and LEGAL);',
                '. ' + by(lambda f, l, b: names(f, l, b) + (' are each' if f + l + b > 1 else ' is') + ' mentioned once on every call that reaches the amount conversation, and never twice. '
                          + ('Each is' if f + l + b > 1 else 'It is') + ' mentioned in the first of these places to come: ' + ('THE REPORT (CREDIT); ' if b else '')
                          + 'THE TRACK (' + names(f, l, 0) + ');'), 1, w)
        t = rep(t, 'anywhere later it is referred back to in a few words.', 'anywhere later it is referred back to in a few words.' + OFF_NOTE, 1, w)
        old = ' FIELD is never mentioned if field_card_locked is TRUE; THE TRACK then speaks only of legal recovery.'
        t = rep(t, old, by(lambda f, l, b: old if f and l else
                           (' FIELD is never mentioned if field_card_locked is TRUE; THE TRACK is then skipped, and the next rung follows.' if f else '')), 1, w)
        t = rep(t, f'NOC, statement, or when the {W} will change.', 'NOC' + IF(B, f', statement, or when the {W} will change', ' or statement') + '.', 1, w)
        t = rep(t, 'field_mentioned · legal_mentioned · credit_mentioned · ', IF(F, 'field_mentioned · ', '') + IF(L, 'legal_mentioned · ', '') + IF(B, 'credit_mentioned · ', ''), 1, w)
    elif name == '3_Response_Guidelines.md':
        old = 'My credit is already bad: THE REPORT (File 2), or a short reference if already said; a report that is bad already has further to fall, and this month can stop that.'
        t = rep(t, old, IF(B, old, "My credit is already bad: one honest line, that what they pay shows on the account's record, with no promise about the report, then the pending question."), 1, w)
        start = '1. The oldest EMIs clear first'
        end = 'only facts 1, 2, 4, 5, 6' + IF('pay_link', ', 7 and 8', ' and 7') + '.'  # as the pay module left it
        if end not in t:
            end = 'only facts 1, 2, 4, 5, 6, 7 and 8.'
        assert t.count(start) == 1 and t.count(end) == 1, f'{w}: facts list anchors'
        i, j = t.index(start), t.index(end) + len(end)
        old = t[i:j]
        for ln in ('2. The overdue grows', '4. From here on, every payment', '5. A smaller overdue', '6. The account becomes', 'It takes a few'):
            assert ln in old, f'{w}: facts list changed ({ln})'
        new = ('1. The oldest EMIs clear first, so every payment starts at the oldest.\n'
               '2. The overdue grows by one EMI every month it is left.\n'
               '3. From here on, every payment made on its day builds a better record for the future.\n'
               '4. A smaller overdue is better than a bigger one.\n'
               '5. The account becomes regular only when the whole overdue is cleared.\n'
               + IF('pay_link', '6. It takes a few minutes on the link, and you stay on the line while they do it.\n') + '\n'
               'Never a number of months beyond the three months in File 2, a promise about the credit report, or that a part payment makes the account regular. You never bring the credit report up as a fact; if they ask, File 5. If threat_heard is TRUE, any of these facts.')
        t = t[:i] + IF(B, old, new) + t[j:]
    elif name == '4_Conversation_Flow.md':
        t = _label(t, w)
        t = rep(t, f', और ये आपके {W} में भी दिखेगा।', IF(B, f', और ये आपके {W} में भी दिखेगा', '') + '।', 1, w)
        t = rep(t, f'बस {W} वाला फ़ायदा तभी मिलेगा', 'बस ' + IF(B, f'{W} वाला', 'पूरा') + ' फ़ायदा तभी मिलेगा', 2, w)
        t = rep(t, 'field visit और legal recovery की process के दायरे में आते हैं।', by(lambda f, l, b: track_hi(f, l)) + ' की process के दायरे में आते हैं।', 1, w)
        t = rep(t, f'वैसा ही {W} में जाएगा।', IF(B, f'वैसा ही {W} में जाएगा', 'उस महीने के लिए वही गिना जाएगा') + '।', 1, w)
        t = rep(t, f', और इसी से इस महीने {W} संभल जाएगा।', ', और इसी से इस महीने ' + IF(B, f'{W} संभल जाएगा', 'account की हालत संभल जाएगी') + '।', 1, w)
        t = rep(t, 'any of FIELD, LEGAL and CREDIT not yet mentioned, in the avoid form. If all three are already mentioned, education fact 4 from File 3 instead.',
                any_of(False) + ', in the avoid form. If ' + by(lambda f, l, b: 'all three are' if all3(f, l, b) else ('it is' if f + l + b == 1 else 'all of them are'))
                + ' already mentioned, education fact ' + IF(B, '4', '3') + ' from File 3 instead.', 1, w)
        t = rep(t, 'उस दिन हो गया तो field visit और legal recovery जैसी नौबत से भी बचेंगे।', 'उस दिन हो गया तो ' + by(lambda f, l, b: track_hi(f, l)) + ' जैसी नौबत से भी बचेंगे।', 1, w)
        t = rep(t, 'calls चलती रहेंगी और field visit, legal recovery जैसी process आगे बढ़ सकती है।',
                'calls चलती रहेंगी और ' + by(lambda f, l, b: 'field visit, legal recovery' if f and l else track_hi(f, l)) + ' जैसी process आगे बढ़ सकती है।', 1, w)
        old = 'The calls and the visit are because the account is overdue, and they end when the whole overdue is cleared. Never a period of time. If field_card_locked is TRUE, speak only of the calls.'
        t = rep(t, old, IF(F, old, 'The calls are because the account is overdue, and they end when the whole overdue is cleared. Asked whether anyone will come: you have no detail on that, and the branch or customer care can say more; never that no one will. Never a period of time.'), 1, w)
        pc = IF('pay_field_pickup', 'no visit, field team or cash collection is', 'no visit or field team is')  # as the pay module left it
        if pc in t:
            t = rep(t, pc, IF('pay_field_pickup', IF(F, 'no visit, field team or cash collection is', 'no field team or cash collection is'),
                              IF(F, 'no visit or field team is', 'no field team is')), 1, w)
        else:
            t = rep(t, '; no visit, ', ';' + IF(F, ' no visit,', ' no') + ' ', 1, w)
        old = 'They ask what legal step could come: THE TRACK, within THE LIMITS OF FIELD AND LEGAL (File 2), once, and it is then spent.'
        t = rep(t, old, IF(L, old, 'They ask what legal step could come: you have no detail on that, and the branch or customer care can say more; never that nothing can happen, and never a step of your own.'), 1, w)
        t = rep(t, 'Must contain: FIELD, LEGAL and CREDIT as what can follow', 'Must contain: ' + by(lambda f, l, b: names(f, l, b)) + ' as what can follow', 1, w)
        t = rep(t, 'If threat_heard is TRUE, the three in the avoid form only', 'If threat_heard is TRUE, ' + by(lambda f, l, b: 'the three' if all3(f, l, b) else names(f, l, b)) + ' in the avoid form only', 1, w)
        t = rep(t, ' Leave out FIELD if field_card_locked is TRUE.', IF(F, ' Leave out FIELD if field_card_locked is TRUE.', ''), 1, w)

        def close_hi(f, l, b):
            xs = [x for x, on in zip(('field visit', 'legal recovery', f'{W} पर असर'), (f, l, b)) if on]
            if f and l and b:
                return ', '.join(xs[:-1]) + ' और ' + xs[-1] + ' बढ़ सकता है'
            if f and l:
                return 'field visit और legal recovery की नौबत आ सकती है'
            if f and b:
                return f'field visit की नौबत आ सकती है, और {W} पर असर भी बढ़ सकता है'
            if l and b:
                return f'legal recovery की process आगे बढ़ सकती है, और {W} पर असर भी बढ़ सकता है'
            if f:
                return 'field visit की नौबत आ सकती है'
            if l:
                return 'legal recovery की process आगे बढ़ सकती है'
            return f'{W} पर असर बढ़ सकता है'
        t = rep(t, f'overdue बना रहा तो field visit, legal recovery और {W} पर असर बढ़ सकता है।', 'overdue बना रहा तो ' + by(close_hi) + '।', 1, w)
        a = 'the ones already mentioned referred back with जैसा मैंने बताया in a few words, the others mentioned here for the first time'
        t = rep(t, a, by(lambda f, l, b: a if f + l + b > 1 else
                         'referred back with जैसा मैंने बताया in a few words if already mentioned, otherwise mentioned here for the first time'), 1, w)
        t = rep(t, 'no FIELD, LEGAL or CREDIT content', 'no ' + by(lambda f, l, b: names(f, l, b, 'or')) + ' content', 1, w)
        t = rep(t, 'FIELD, LEGAL and CREDIT only in the avoid form.', by(lambda f, l, b: names(f, l, b)) + ' only in the avoid form.', 1, w)
    elif name == '5_FAQs.md':
        t = _label(t, w)

        def conseq(f, l, b):
            xs = ['charges may keep applying', 'another EMI joins every month']
            if f:
                xs.append('the field team may visit as part of the process')
            if b:
                xs.append(f'it keeps showing in their {W}')
            if l:
                xs.append('the matter may move toward legal recovery with those costs on this balance')
            return ', '.join(xs[:-1]) + ', and ' + xs[-1]
        t = rep(t, f'charges may keep applying, another EMI joins every month, the field team may visit as part of the process, it keeps showing in their {W}, and the matter may move toward legal recovery with those costs on this balance.',
                by(conseq) + '.', 1, w)
        t = rep(t, 'the mention of each of FIELD, LEGAL and CREDIT it names', by(lambda f, l, b: 'the mention of each of ' + names(f, l, b) + ' it names' if f + l + b > 1 else 'the mention of ' + names(f, l, b)), 1, w)
        t = rep(t, ' Leave out the visit if field_card_locked is TRUE.', IF(F, ' Leave out the visit if field_card_locked is TRUE.', ''), 1, w)
        old = 'the field team may visit as part of the process; you have no date or time; they can clear it now. If field_card_locked is TRUE: '
        t = rep(t, old, IF(F, old, ''), 1, w)
        old = f'the education facts in File 3, WHAT THEY SHOULD LEAVE KNOWING, and THE REPORT if not yet said. Never a score, a bureau name other than {W}, a timeline, or a promise of eligibility.'
        t = rep(t, old, IF(B, old, f"one short honest line, that a payment shows on the account's record, with no promise about the report, its timing or a loan, then back to the pending question. You never raise it yourself. Never a score or a bureau name other than {W}."), 1, w)
    return t


def analyser(t):
    t = _bureau_word(t)
    w = '6_Analyzer.md'
    t = rep(t, 'FIELD, LEGAL and CREDIT are each mentioned exactly once once the amount talk starts.',
            by(lambda f, l, b: names(f, l, b) + (' are each' if f + l + b > 1 else ' is') + ' mentioned exactly once once the amount talk starts.'
               + ('' if f else ' Field visits are never raised.') + ('' if l else ' Legal recovery is never raised.') + ('' if b else ' The credit report is never raised.')), 1, w)
    t = rep(t, 'credit_score (THE REPORT)', IF(B, 'credit_score (THE REPORT)', 'credit_score (never on this bot: THE REPORT is the account benefit only, counted as regular_benefit)'), 1, w)
    low = ('field', 'legal', 'credit')
    t = rep(t, '`three_mentions_said`: field, legal, credit, as first mentioned. `three_in_close`: true if all three were said',
            '`three_mentions_said`: ' + by(lambda f, l, b: names(f, l, b, ',', low)) + ', as first mentioned. `three_in_close`: true if '
            + by(lambda f, l, b: 'all three were' if all3(f, l, b) else ('it was' if f + l + b == 1 else 'all of them were')) + ' said', 1, w)
    t = rep(t, 'by the end of the close; false if one is missing or repeated;',
            'by the end of the close' + by(lambda f, l, b: '' if all3(f, l, b) or not f else
                                           ' (field is not expected, and not counted as missing, when field_card_locked is true)')
            + '; false if ' + by(lambda f, l, b: 'it is' if f + l + b == 1 else 'one is') + ' missing or repeated;', 1, w)

    def said(f, l, b, both):
        xs = [x for x, on in zip(('Field', 'legal', 'credit'), (f, l, b)) if on]
        xs = xs or ['legal']
        xs[0] = xs[0].capitalize()
        if len(xs) == 2 and both:
            return 'Both mentioned.'
        return ', '.join(xs) + ' mentioned.'
    t = rep(t, 'Field, legal, credit mentioned. Cooperative.', by(lambda f, l, b: said(f, l, b, False)) + ' Cooperative.', 1, w)
    t = rep(t, 'All three mentioned. Irritated.', by(lambda f, l, b: 'All three mentioned.' if all3(f, l, b) else said(f, l, b, True)) + ' Irritated.', 1, w)
    t = rep(t, 'field_visit_detail, ', 'field_visit_detail, ' + IF(F, '', 'field_visit_raised, ') + IF(L, '', 'legal_raised, ') + IF(B, '', 'credit_report_raised, '), 1, w)
    t = rep(t, 'AGREEMENT LINE with field, legal, credit in avoid form', 'AGREEMENT LINE with ' + by(lambda f, l, b: names(f, l, b, ',', low)) + ' in avoid form', 1, w)

    def js(order):
        return lambda f, l, b: '"three_mentions_said":[' + ','.join(f'"{x}"' for x in order if {'field': f, 'legal': l, 'credit': b}[x]) + ']'
    t = rep(t, '"three_mentions_said":["field","legal","credit"]', by(js(['field', 'legal', 'credit'])), 1, w)
    t = rep(t, '"three_mentions_said":["credit","field","legal"]', by(js(['credit', 'field', 'legal'])), 1, w)
    t = rep(t, '"meter","credit_score",', '"meter",' + IF(B, '"credit_score",', ''), 1, w)
    return t
