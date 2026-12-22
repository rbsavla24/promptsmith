"""Area: rules. See SPEC in the build notes; edits apply to the base templated text.

Core collection rules: the last payment day, the minimum table, the floor and step up,
the half rounding, and the per-call limits. Every select's default renders the live text.
Worked examples assume a thirty day month (the analyser's call date is 17 Nov 2026).
"""
from .common import rep, IF, G  # noqa: F401
from . import common as _common


def rep(t, a, b, n, where):  # noqa: F811  (rules writes the day chain itself)
    return _common.rep(t, a, b, n, where, day=False)



def _f(label, default, options, plain, summary=None):
    return {'label': label, 'type': 'select', 'default': default, 'required': True, 'help': '',
            'group': 'Advanced', 'options': [{'value': v, 'label': l} for v, l in options],
            'plain': plain, 'section': 'rules', 'summary_label': summary or label,
            'applies_to': ['stabilize']}


FIELDS = {
    'last_day_rule': _f('Last payment day', 'before1', [
        ('before1', "The day before the month's last day (the 30th in a 31-day month, the 29th in a 30-day month)"),
        ('monthend', "The month's last day"),
        ('before2', "Two days before the month's last day"),
        ('before3', "Three days before the month's last day")],
        'The latest day in the month a payment counts. Earlier days leave time for the payment to show in the account.'),
    'min_offset': _f('Minimum ask', '3', [
        ('2', 'EMIs pending minus two'), ('3', 'EMIs pending minus three'), ('4', 'EMIs pending minus four')],
        'The least the bot asks for this month, as a count of EMIs. It is never below one EMI.'),
    'floor_emis': _f('Smallest amount the bot will take', '1', [
        ('1', 'One EMI'), ('2', 'Two EMIs')],
        "Below the minimum the bot only takes the customer's own figure, and only if it is at least this much."),
    'stepup_emis': _f('Step up adds', '1', [('1', 'One EMI'), ('2', 'Two EMIs')],
                      'When the customer names their own figure, the bot asks once for this much more.'),
    'half_round': _f('Rounding of half', '100', [
        ('100', 'Up to the next hundred'), ('500', 'Up to the next five hundred'), ('1000', 'Up to the next thousand')],
        'When the customer offers half of the overdue, how the figure is rounded.'),
    'lim_charges': _f('Charges talk per call', '2', [('1', 'Once'), ('2', 'Twice'), ('3', 'Three times')],
                      'How often the bot may bring up interest and charges, or answer about them.'),
    'lim_hardno': _f('Firm refusals before the last step', '2', [('1', 'One'), ('2', 'Two'), ('3', 'Three')],
                     "After this many firm refusals of the minimum the bot goes to the customer's own figure, or closes."),
    'lim_deflect': _f('Deflections per call', '2', [('1', 'One'), ('2', 'Two'), ('3', 'Three')],
                      'How many times the bot may steer away from a question it cannot answer.'),
    'lim_name': _f("Customer's name per call", '4', [('3', 'Three times'), ('4', 'Four times'), ('5', 'Five times')],
                   "The most times the bot says the customer's name in a call."),
    'lim_identity': _f('Identity refusals before closing', '2', [('1', 'One'), ('2', 'Two'), ('3', 'Three')],
                       'How many times the person may refuse to confirm who they are before the bot closes.'),
    'lim_offtopic': _f('Off-topic strikes before closing', '3', [('2', 'Two'), ('3', 'Three'), ('4', 'Four')],
                       'The bot closes the call at this off-topic turn.'),
    'close_words': _f('Length of a close', '40', [('30', 'Thirty words'), ('40', 'Forty words'), ('50', 'Fifty words')],
                      'The most words in the closing turn.'),
    'turn_words': _f('Length of an ordinary turn', '20', [('15', 'About fifteen words'), ('20', 'About twenty words'), ('25', 'About twenty five words')],
                     'How long an ordinary turn is.'),
}
OPTIONAL_KEYS = {}


def C(field, alts, default):
    """Select chain: alts = [(value, text), ...] tried in order; the default (live) text is the final ELSE."""
    out = default
    for v, txt in reversed(alts):
        out = IF(f'{field}__{v}', txt, out)
    return out


def LD(monthend, before2, before3, before1):
    return C('last_day_rule', [('monthend', monthend), ('before2', before2), ('before3', before3)], before1)


ME = 'last_day_rule__monthend'
# The last payment day in a thirty day month, spoken and as a number; and the day after it (not monthend).
D = LD('तीस', 'अट्ठाईस', 'सत्ताईस', 'उनतीस')
DN = LD('30', '28', '27', '29')
D_NM = C('last_day_rule', [('before2', 'अट्ठाईस'), ('before3', 'सत्ताईस')], 'उनतीस')
DN_NM = C('last_day_rule', [('before2', '28'), ('before3', '27')], '29')
P = C('last_day_rule', [('before2', 'उनतीस'), ('before3', 'अट्ठाईस')], 'तीस')
POST_SP = C('last_day_rule', [('before2', 'पैसा account में दिखने में दो दिन तक लग जाते हैं'),
                              ('before3', 'पैसा account में दिखने में तीन दिन तक लग जाते हैं')],
            'पैसा account में दिखने में एक दिन लगता है')


def F1(one, two):
    return C('floor_emis', [('2', two)], one)


def S1(one, two):
    return C('stepup_emis', [('2', two)], one)


def MO(two, four, three):
    return C('min_offset', [('2', two), ('4', four)], three)


AT_LEAST = F1('at least one EMI', 'at least two EMIs')
BELOW = F1('below one EMI', 'below two EMIs')
_common.FOLLOW[:] = [('29 Nov', DN + ' Nov', 'last_day_rule__'), ('2026-11-29', '2026-11-' + DN, 'last_day_rule__'), ('उनतीस', D, 'last_day_rule__'), ('at least one EMI', AT_LEAST, 'floor_emis__'),
                     ('below one EMI', BELOW, 'floor_emis__')]


def emi_table(off):
    rows = []
    for i, p in enumerate(range(4, 15)):
        lo, hi = 91 + 30 * i, 120 + 30 * i
        rows.append(f'days overdue {lo} to {hi}: pending {p}, minimum {max(1, p - off)}')
    return '\n'.join(rows)


WHY_OLD = ('The answer whenever they ask why that day, why not the last day of the month, or offer a day just after it. Two facts: the account\'s position at the close of the month is what goes into their सिबिल for that month, and a payment takes a day to show in the account, so it has to come a day before the month ends. It sounds like: महीने के आख़िर में account जैसा होता है, वैसा ही सिबिल में जाता है, और पैसा account में दिखने में एक दिन लगता है। इसलिए उनतीस तक।')


def _why(n_word, n_days_en, sp_days, day):
    return ('The answer whenever they ask why that day, why not the last day of the month, or offer a day just after it. Two facts: the account\'s position at the close of the month is what goes into their सिबिल for that month, and a payment can take up to '
            + n_days_en + ' days to show in the account, so it has to come ' + n_days_en + ' days before the month ends. It sounds like: महीने के आख़िर में account जैसा होता है, वैसा ही सिबिल में जाता है, और पैसा account में दिखने में '
            + sp_days + ' दिन तक लग जाते हैं। इसलिए ' + day + ' तक।')


ODE_2 = 'THE ONE DAY EARLIER, once a call, when their day is after the last payment day but still in this month. Their plan is welcomed in a few words: they have agreed the amount, and only the day is off. WHY THE LAST PAYMENT DAY in one sentence. Then a tag question on the same amount, on the last payment day. A yes: the last payment day replaces their day, then THE STEP UP if still owed, otherwise THE AGREEMENT LINE. A no: THE MONTH END TURN. Their later day is never noted, never said back as agreed, and never agreed with.'
ODE_4 = 'THE ONE DAY EARLIER (File 2), once a call, when their day is after the last payment day but still this month. It sounds like: तीस को पूरे सात हज़ार, मतलब बात आप मान रहे हैं, बस एक दिन का फ़र्क है। पैसा account में दिखने में एक दिन लगता है, इसलिए उनतीस को कर दीजिए, ताकि ये इसी महीने में गिना जाए। उनतीस पक्का रखें? Never agree to their day, never note it, never say they are right about the month\'s last day.'


def prompt(name, t):
    w = name
    if name == '2_Objective.md':
        # the last payment day
        t = rep(t, "The last payment day is the day before the month's last day: the thirtieth in a thirty one day month, the twenty ninth in a thirty day month, the twenty seventh or twenty eighth in February.",
                'The last payment day is ' + LD(
                    "the month's last day: the thirty first in a thirty one day month, the thirtieth in a thirty day month, the twenty eighth or twenty ninth in February.",
                    "two days before the month's last day: the twenty ninth in a thirty one day month, the twenty eighth in a thirty day month, the twenty sixth or twenty seventh in February.",
                    "three days before the month's last day: the twenty eighth in a thirty one day month, the twenty seventh in a thirty day month, the twenty fifth or twenty sixth in February.",
                    "the day before the month's last day: the thirtieth in a thirty one day month, the twenty ninth in a thirty day month, the twenty seventh or twenty eighth in February."), 1, w)
        old = 'If they say the month has thirty or thirty one days, or ask why not the last day, you never agree and never note a later day;'
        t = rep(t, old, IF(ME, 'If they ask for a day in a later month, you never agree and never note it;', old), 1, w)
        # the EMI table and its worked example
        t = rep(t, emi_table(3), MO(emi_table(2), emi_table(4), emi_table(3)), 1, w)
        t = rep(t, 'which sits in the 121 to 150 row, so min_emi_count is 2.',
                'which sits in the 121 to 150 row, so min_emi_count is ' + MO('3', '1', '2') + '.', 1, w)
        # the half
        t = rep(t, 'rounded up to the next hundred,',
                'rounded up to the next ' + C('half_round', [('500', 'five hundred'), ('1000', 'thousand')], 'hundred') + ',', 1, w)
        # the step up
        t = rep(t, 'the only amount spoken is their figure plus one EMI, in rupees',
                'the only amount spoken is their figure plus ' + S1('one EMI', 'two EMIs') + ', in rupees', 1, w)
        t = rep(t, 'If their figure plus one EMI would reach', 'If their figure plus ' + S1('one EMI', 'two EMIs') + ' would reach', 1, w)
        t = rep(t, "THE STEP UP's figure plus one EMI)", "THE STEP UP's figure plus " + S1('one EMI', 'two EMIs') + ')', 1, w)
        t = rep(t, 'THE STEP UP to fifteen thousand, they hold', 'THE STEP UP to ' + S1('fifteen thousand', 'twenty thousand') + ', they hold', 1, w)
        t = rep(t, 'THE STEP UP to twenty five thousand.', 'THE STEP UP to ' + S1('twenty five thousand', 'thirty thousand') + '.', 1, w)
        # the floor
        t = rep(t, 'of at least one EMI, @{{emi_amount}}, on or before',
                'of ' + F1('at least\x01 one EMI, @{{emi_amount}},', 'at least two EMIs, twice @{{emi_amount}},') + ' on or before', 1, w)
        t = rep(t, 'reaches one EMI, THE TOP CHECK', 'reaches ' + F1('one EMI', 'two EMIs') + ', THE TOP CHECK', 1, w)
        t = rep(t, 'at least one EMI', AT_LEAST, 5, w)
        t = rep(t, 'below one EMI', BELOW, 2, w)
        t = rep(t, 'Below one EMI:', F1('Below one EMI:', 'Below two EMIs:'), 1, w)
        # the test and the one day earlier
        old = 'Above, but still within this month: THE ONE DAY EARLIER, if not yet said. Above, in a later month, or THE ONE DAY EARLIER already said: THE MONTH END TURN.'
        t = rep(t, old, IF(ME, 'Above: THE MONTH END TURN.', old), 1, w)
        ODE_2N = C('last_day_rule', [('before2', ODE_2 + ' Their day can be one or two days after the last payment day; never call it a one day gap.'),
                                 ('before3', ODE_2 + ' Their day can be one to three days after the last payment day; never call it a one day gap.')], ODE_2)
        t = rep(t, ODE_2, IF(ME, "THE ONE DAY EARLIER never comes up: the last payment day is the month's last day, so no day in this month is after it. A day in a later month goes to THE MONTH END TURN.", ODE_2N), 1, w)
        old = '(THE ONE DAY EARLIER or THE MONTH END TURN)'
        t = rep(t, old, IF(ME, '(THE MONTH END TURN)', old), 1, w)
        # why the last payment day (before the spoken-day swap: it holds उनतीस)
        t = rep(t, WHY_OLD, LD(
            "The answer whenever they ask why that day, or ask for a day in the next month. One fact: the account's position at the close of the month is what goes into their सिबिल for that month, so the payment has to come by the month's last day. It sounds like: महीने के आख़िर में account जैसा होता है, वैसा ही सिबिल में जाता है। इसलिए तीस तक।",
            _why('two', 'two', 'दो', 'अट्ठाईस'), _why('three', 'three', 'तीन', 'सत्ताईस'), WHY_OLD.replace('उनतीस', 'उन\x01तीस')), 1, w)
        # the spoken day in the examples (a thirty day month)
        t = rep(t, ' उनतीस ', ' ' + D + ' ', 5, w)
        t = rep(t, 'और उनतीस,', 'और ' + D + ',', 1, w)
        t = rep(t, '\nउनतीस तक', '\n' + D + ' तक', 1, w)
        # limits
        t = rep(t, 'CHARGES, THE METER, at most twice a call', 'CHARGES, THE METER, at most ' + C('lim_charges', [('1', 'once'), ('3', 'three times')], 'twice') + ' a call', 1, w)
        t = rep(t, 'charges_used (cap 2)', 'charges_used (cap ' + C('lim_charges', [('1', '1'), ('3', '3')], '2') + ')', 1, w)
        t = rep(t, 'When it reaches two, or when', 'When it reaches ' + C('lim_hardno', [('1', 'one'), ('3', 'three')], 'two') + ', or when', 1, w)
        t = rep(t, 'off_topic_count (third closes) · frustration_used (cap 2) · name_used (cap 4).',
                'off_topic_count (' + C('lim_offtopic', [('2', 'second'), ('4', 'fourth')], 'third') + ' closes) · frustration_used (cap 2) · name_used (cap '
                + C('lim_name', [('3', '3'), ('5', '5')], '4') + ').', 1, w)
        t = rep(t, 'the third off topic strike', 'the ' + C('lim_offtopic', [('2', 'second'), ('4', 'fourth')], 'third') + ' off topic strike', 1, w)
    elif name == '3_Response_Guidelines.md':
        t = rep(t, 'तो वही उनतीस तक', 'तो वही ' + D + ' तक', 1, w)
        t = rep(t, 'रुपये उनतीस तक', 'रुपये ' + D + ' तक', 1, w)
        t = rep(t, 'A figure of at least one EMI then', 'A figure of ' + AT_LEAST + ' then', 1, w)
        t = rep(t, 'A figure below one EMI is never asked', 'A figure ' + BELOW + ' is never asked', 1, w)
        t = rep(t, 'about twenty words.', 'about ' + C('turn_words', [('15', 'fifteen'), ('25', 'twenty five')], 'twenty') + ' words.', 1, w)
        t = rep(t, 'A close: forty words at most.', 'A close: ' + C('close_words', [('30', 'thirty'), ('50', 'fifty')], 'forty') + ' words at most.', 1, w)
        t = rep(t, 'Deflections are capped at two, each worded differently.',
                C('lim_deflect', [('1', 'One deflection at most a call.'), ('3', 'Deflections are capped at three, each worded differently.')],
                  'Deflections are capped at two, each worded differently.'), 1, w)
        t = rep(t, '@{{callee_name}} at most four times a call', '@{{callee_name}} at most ' + C('lim_name', [('3', 'three'), ('5', 'five')], 'four') + ' times a call', 1, w)
        t = rep(t, 'and the third time you close (CLOSE_HUMAN)', 'and the ' + C('lim_offtopic', [('2', 'second'), ('4', 'fourth')], 'third') + ' time you close (CLOSE_HUMAN)', 1, w)
    elif name == '4_Conversation_Flow.md':
        new = ('THE ONE DAY EARLIER (File 2), once a call, when their day is after the last payment day but still this month. It sounds like: '
               + P + ' को पूरे सात हज़ार, मतलब बात आप मान रहे हैं, बस ' + C('last_day_rule', [('before2', 'दिन थोड़ा आगे है'), ('before3', 'दिन थोड़ा आगे है')], 'एक दिन का फ़र्क है') + '। ' + POST_SP + ', इसलिए ' + D_NM + ' को कर दीजिए, ताकि ये इसी महीने में गिना जाए। '
               + D_NM + " पक्का रखें? Never agree to their day, never note it, never say they are right about the month's last day.")
        t = rep(t, ODE_4, IF(ME, "THE ONE DAY EARLIER (File 2) never comes up: the last payment day is the month's last day, so a later day is always in a later month, which is THE MONTH END TURN.", new), 1, w)
        t = rep(t, ' उनतीस ', ' ' + D + ' ', 10, w)
        t = rep(t, 'whenever they offer to pay at least one EMI right now', 'whenever they offer to pay ' + AT_LEAST + ' right now', 1, w)
        t = rep(t, 'and one EMI is four thousand:', 'and ' + F1('one EMI is', 'two EMIs are') + ' four thousand:', 1, w)
        t = rep(t, 'figure below one EMI and held', 'figure ' + BELOW + ' and held', 1, w)
        t = rep(t, 'their figure plus one EMI as the only amount', 'their figure plus ' + S1('one EMI', 'two EMIs') + ' as the only amount', 1, w)
        t = rep(t, 'उसमें बस एक EMI और जोड़ दें तो [their figure plus one EMI] रुपये',
                'उसमें बस ' + S1('एक EMI', 'दो EMI') + ' और जोड़ दें तो [their figure plus ' + S1('one EMI', 'two EMIs') + '] रुपये', 1, w)
        t = rep(t, 'No waiver exists on this call. At most twice,', 'No waiver exists on this call. At most ' + C('lim_charges', [('1', 'once'), ('3', 'three times')], 'twice') + ',', 1, w)
        t = rep(t, 'Two refusals: CLOSE_NOCONFIRM.', C('lim_identity', [('1', 'One refusal'), ('3', 'Three refusals')], 'Two refusals') + ': CLOSE_NOCONFIRM.', 1, w)
        t = rep(t, 'Forty words at most, your own words', C('close_words', [('30', 'Thirty'), ('50', 'Fifty')], 'Forty') + ' words at most, your own words', 1, w)
    elif name == '5_FAQs.md':
        old = 'क्यों उनतीस, तीस को क्यों नहीं, महीना तो तीस का है:'
        t = rep(t, old, LD('महीने के आख़िर तक ही क्यों, अगले महीने क्यों नहीं:',
                           'क्यों अट्ठाईस, तीस को क्यों नहीं, महीना तो तीस का है:',
                           'क्यों सत्ताईस, तीस को क्यों नहीं, महीना तो तीस का है:', old), 1, w)
    return t.replace('\x01', '')


def analyser(t):
    w = '6_Analyzer.md'
    old = "The day before the call month's last day (31-day month → 30th; 30-day → 29th; February → 27th, 28th in 2028/2032)"
    t = rep(t, old, LD("The call month's last day (31-day month → 31st; 30-day → 30th; February → 28th, 29th in 2028/2032)",
                       "Two days before the call month's last day (31-day month → 29th; 30-day → 28th; February → 26th, 27th in 2028/2032)",
                       "Three days before the call month's last day (31-day month → 28th; 30-day → 27th; February → 25th, 26th in 2028/2032)",
                       old), 1, w)
    old = '"तीस को" in a 30-day month → FPTP unless they accepted THE ONE DAY EARLIER.'
    t = rep(t, old, IF(ME, '"तीस को" in a 30-day month → PTP (the limit itself); any day of the next month → FPTP.',
                       '"' + C('last_day_rule', [('before2', 'उनतीस या तीस'), ('before3', 'अट्ठाईस से तीस')], 'तीस') + ' को" in a 30-day month → FPTP unless they accepted THE ONE DAY EARLIER.'), 1, w)
    old = '5. "तीस को सात हज़ार" → ONE DAY EARLIER; yes → PTP 2026-11-29; no → FPTP 2026-11-30.'
    t = rep(t, old, IF(ME, '5. "दिसंबर एक को सात हज़ार" → MONTH END TURN (no ONE DAY EARLIER: no day this month is past the limit); a day by 30 Nov (e.g. पच्चीस) → PTP on that day (2026-11-25); no → FPTP 2026-12-01.',
                       '5. "' + P + ' को सात हज़ार" → ONE DAY EARLIER; yes → PTP 2026-11-' + DN_NM + '; no → FPTP 2026-11-'
                       + C('last_day_rule', [('before2', '29'), ('before3', '28')], '30') + '.'), 1, w)
    t = rep(t, '2026-11-29', '2026-11-' + DN, 5, w)
    t = rep(t, '29 Nov', DN + ' Nov', 3, w)
    t = rep(t, '"उनतीस से पहले', '"' + D + ' से पहले', 2, w)
    # the floor
    t = rep(t, 'at least one EMI', AT_LEAST, 3, w)
    t = rep(t, 'below one EMI', BELOW, 5, w)
    old = '2. PAY NOW ₹8,300 (one EMI; minimum two), "बाकी पच्चीस को" → PARTIAL_PAID, pp_paid_amount 8300,'
    t = rep(t, old, F1(old, '2. PAY NOW ₹16,600 (two EMIs; minimum three), "बाकी पच्चीस को" → PARTIAL_PAID, pp_paid_amount 16600,'), 1, w)
    t = rep(t, '8. FALLBACK on their ₹4,000 (EMI 3,500)', '8. FALLBACK on their ' + F1('₹4,000', '₹7,500') + ' (EMI 3,500)', 1, w)
    # the step up (first record: EMI 7,150)
    t = rep(t, 'Step-up (theirs plus one EMI)', 'Step-up (theirs plus ' + S1('one EMI', 'two EMIs') + ')', 1, w)
    t = rep(t, '17,150', S1('17,150', '24,300'), 2, w)
    t = rep(t, '"step_up_amount":17150', '"step_up_amount":' + S1('17150', '24300'), 1, w)
    # the minimum offset (second record: five EMI of 8,300 pending)
    t = rep(t, 'OFFER MINIMUM, two EMI, ₹16,600, THE REPORT', 'OFFER MINIMUM, ' + MO('three EMI, ₹24,900', 'one EMI, ₹8,300', 'two EMI, ₹16,600') + ', THE REPORT', 1, w)
    t = rep(t, 'refused the ₹16,600 minimum', 'refused the ' + MO('₹24,900', '₹8,300', '₹16,600') + ' minimum', 1, w)
    t = rep(t, '"min_emi_count_stated":2,"min_amount_stated":16600', '"min_emi_count_stated":' + MO('3', '1', '2') + ',"min_amount_stated":' + MO('24900', '8300', '16600'), 1, w)
    t = rep(t, 'true if the close was ≤40 words,', 'true if the close was ≤' + C('close_words', [('30', '30'), ('50', '50')], '40') + ' words,', 1, w)
    return t
