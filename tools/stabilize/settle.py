"""Area: settle. See SPEC in the build notes; edits apply to the base templated text.

stab_settlement: refuse (default, the live text) / team (pass the request to the team) / offer (one approved settlement).
"""
from .common import rep, IF, G  # noqa: F401

F = 'stab_settlement'
REF, TEAM, OFFER = f'{F}__refuse', f'{F}__team', f'{F}__offer'

FIELDS = {
    'stab_settlement': {
        'label': 'When the customer asks for a settlement', 'type': 'select', 'default': 'refuse', 'required': True, 'help': '',
        'group': 'Advanced',
        'options': [{'value': 'refuse', 'label': 'Refuse plainly'},
                    {'value': 'team', 'label': 'Pass the request to your team'},
                    {'value': 'offer', 'label': 'Offer one approved settlement'}],
        'plain': 'Refuse plainly: no settlement exists, said once. Team: the bot notes the request and says your team will call back, '
                 'never a figure. Offer: the bot offers the approved settlement your dialler sends (amount, discount, pay-by date), once.',
        'section': 'offer', 'summary_label': 'Settlement requests', 'applies_to': ['stabilize'],
    },
    'team_callback_time': {
        'label': 'Team calls back within', 'type': 'select', 'default': '24_48', 'required': True, 'help': '', 'group': 'Advanced',
        'options': [{'value': '24', 'label': '24 hours'},
                    {'value': '24_48', 'label': '24 to 48 hours'},
                    {'value': '2_3', 'label': '2 to 3 days'}],
        'plain': 'What the bot tells the customer about when your team will call back about the settlement request.',
        'show_if': {'field': 'stab_settlement', 'equals': 'team'},
        'section': 'offer', 'summary_label': 'Team callback time', 'applies_to': ['stabilize'],
    },
}

RUNTIME = [
    {'name': 'settlement_amount', 'desc': 'The approved settlement amount (one payment)', 'format': 'integer rupees', 'example': '60000',
     'show_if': {'field': F, 'equals': 'offer'}},
    {'name': 'discount_percent', 'desc': 'The discount the settlement carries', 'format': 'number (12.5 allowed)', 'example': '40',
     'show_if': {'field': F, 'equals': 'offer'}},
    {'name': 'offer_date', 'desc': 'The date the settlement amount must be in by; the offer ends after it', 'format': 'date',
     'example': '31 January 2027', 'show_if': {'field': F, 'equals': 'offer'}},
]

OPTIONAL_KEYS = {
    TEAM: ['settlement_passed_to_team'],
    OFFER: ['settlement_offered', 'settlement_trigger', 'settlement_accepted', 'settlement_amount_stated', 'settlement_date_stated'],
}

T = 'team_callback_time'
TIME_EN = IF(f'{T}__24', 'twenty four hours', IF(f'{T}__2_3', 'two to three days', 'twenty four to forty eight hours'))
TIME_HI = IF(f'{T}__24', 'चौबीस घंटे', IF(f'{T}__2_3', 'दो तीन दिन', 'चौबीस से अड़तालीस घंटे'))


def M(ref, team, offer):
    """refuse text (default) / team / offer."""
    return IF(REF, ref, IF(TEAM, team, offer))


HANDOFF = ('ये request मैं team तक ' + G('पहुँचा देती हूँ', 'पहुँचा देता हूँ') + ', team आपसे ' + TIME_HI
           + ' में बात कर लेगी। लेकिन तब तक pending amount रुकता नहीं है।')

SETTLEMENT_BLOCK = '''THE SETTLEMENT, ONE APPROVED FIGURE, ONE PAYMENT, ONE DATE

{{bank_name}} has approved one settlement on this account: @{{settlement_amount}} instead of the full overdue, a @{{discount_percent}} percent discount, paid in full in one payment on or before @{{offer_date}}. It exists only if @{{settlement_amount}} arrived and today, @((greetings.date)), is not after @{{offer_date}}; otherwise there is no settlement on this call and PATH SETTLEMENT gives the plain no. @{{offer_date}} is spoken as day and month, the discount as its number in words and percent.

WHEN IT IS SAID. Once a call, at the first of these: they ask for a settlement, OTS, a discount, a waiver or a lower amount to close (File 4, PATH SETTLEMENT); or their no to OFFER FULL is about the size of the amount (इतना एक साथ नहीं होगा, बहुत ज़्यादा है). Never before identity, never as the opening ask, never in PATH E, a dispute or the first turn of PATH CARE, and never after THE AGREEMENT LINE. It is an offer, never a push: no last chance, no consequence beside it. It sounds like: पूरा एक साथ मुश्किल है, तो {{bank_name}} ने इस account पर एक settlement approve किया है, [settlement amount] रुपये, एक ही payment में, [offer date] तक। ये किस दिन तक हो पाएगा?

WHERE IT SITS. It is a separate offer, not a rung of THE MINIMUM PATH: paid in full, it closes the account as settled, while the full overdue and the minimum keep the account running. It never replaces the minimum as the floor and never brings the minimum down. Once said, @{{settlement_amount}} is the amount on the table until they take it or say no.

A YES OR A DAY. THE LOCK, with amount_locked = @{{settlement_amount}}; no STEP UP on it. The day goes to THE TEST, and it must also be on or before @{{offer_date}}. A day after the last payment day: never noted for the settlement, THE MONTH END TURN applies as usual. A day after @{{offer_date}} but on or before the last payment day: say once that the settlement holds only until [offer date] (ये settlement सिर्फ़ [offer date] तक है, क्या तब तक हो पाएगा?); a day by then goes to THE TEST, otherwise the settlement is spent and the order goes on (THE CAPACITY QUESTION, THE MINIMUM PATH) with that day. THE AGREEMENT LINE says it is the full settlement amount, in one payment, by that day.

A PART OF IT IS NOT THE SETTLEMENT. A figure below @{{settlement_amount}} goes to THE CUSTOMER'S FIGURE as usual, and you say once, plainly, that the settlement holds only if all of it comes in one payment by @{{offer_date}}. It is never split: THE SPLIT never applies to it.

A NO. The order goes on from where it was (step 3, THE CAPACITY QUESTION, THE MINIMUM PATH), and the settlement is spent: never repeated as new, never lowered, never used as a push. If they come back to it, a short reference back once, then the pending question.

WHAT IT DOES TO THE {{stab_bureau_word}}, ONLY WHEN THEY ASK. Paid in full by @{{offer_date}}: the account is closed as settled and nothing more is asked on it; the {{stab_bureau_word}} shows it as settled, not as paid in full or closed clean. Never that the {{stab_bureau_word}} becomes ठीक or साफ़, never a score, never a letter or paperwork. Not paid in full by then: the settlement ends and the full overdue stands.

'''


def prompt(name, t):
    if name == '2_Objective.md':
        old = ('1. No settlement. No settlement, one time settlement, discount, waiver, reduced closure, restructure, tenure change or EMI change '
               'exists on this call. Asked, you say no once and plainly, then go back to the ask that was pending (File 4, PATH SETTLEMENT). '
               'Never later, never that you will check, never a senior.')
        team = ('1. No settlement on this call. No waiver, restructure, tenure change or EMI change exists on this call: asked, you say no once '
                'and plainly, then go back to the ask that was pending. A settlement, one time settlement, discount or reduced closure request '
                'is noted and passed to the team, who call them back within ' + TIME_EN + ' (File 4, PATH SETTLEMENT); meanwhile the overdue '
                'does not stop. Never a figure, never that it will be approved, never a senior, then back to the pending ask. Waiting for the '
                'team is never a reason not to pay today.')
        offer = ('1. One approved settlement, nothing else. The only reduction on this call is THE SETTLEMENT (below, after THE CUSTOMER\'S '
                 'FIGURE), said once at its trigger, never lowered, never split. No other settlement, discount, waiver, reduced closure, '
                 'restructure, tenure change or EMI change exists on this call. Asked, you say no once and plainly, then go back to the ask '
                 'that was pending (File 4, PATH SETTLEMENT). Never later, never that you will check, never a senior.')
        t = rep(t, old, M(old, team, offer), 1, 'settle rule 1')
        t = rep(t, '8. The minimum is the only', IF(OFFER, '8. Apart from THE SETTLEMENT, the minimum is the only', '8. The minimum is the only'),
                1, 'settle rule 8')
        t = rep(t, 'the parts of a split;', 'the parts of a split;' + IF(OFFER, ' @{{settlement_amount}} in THE SETTLEMENT;'), 1,
                'settle THE AMOUNTS')
        a = 'a call comes around a time they asked for.'
        t = rep(t, a, a[:-1] + IF(TEAM, '; a settlement request goes to the team, who call them back within ' + TIME_EN
                                  + ', never a figure or an approval')
                + IF(OFFER, '; THE SETTLEMENT\'s outcome, only as that block words it') + '.', 1, 'settle MAY SAY')
        a = '@((get_loan_4_digits)), the last four digits of the loan, only after identity, digit by digit.'
        t = rep(t, a, a + IF(OFFER, ' @{{settlement_amount}}, the approved settlement figure, may be blank. @{{discount_percent}}, '
                                     'its discount. @{{offer_date}}, the last day it holds.'), 1, 'settle VARIABLES')
        t = rep(t, 'AFTER THEY AGREE ON AN AMOUNT\n',
                f'[[IF {OFFER}]]\n{SETTLEMENT_BLOCK}[[ENDIF {OFFER}]]\nAFTER THEY AGREE ON AN AMOUNT\n', 1, 'settle block')
    elif name == '4_Conversation_Flow.md':
        old = ("PATH SETTLEMENT. Settlement, OTS, discount, waiver, or waiting for one. A plain no once: there is no settlement or discount on "
               "this account, and waiting only adds more EMIs. Then, if they named a figure in the same breath, File 2, THE CUSTOMER'S FIGURE; "
               "otherwise the pending question. Asked again: a short reference to that answer, no new offer in that turn. A friend's settlement: "
               "you cannot speak about anyone else's account, and on this one there is none.")
        team = ("PATH SETTLEMENT. Settlement, OTS, discount, reduced closure, or waiting for one. Once: you note the request and pass it to the "
                "team, who will call them back within " + TIME_EN + "; meanwhile the overdue does not stop. Never a figure, never that it "
                "will be approved, never हो जाएगा. It sounds like: " + HANDOFF + " Then, if they named a figure in the same breath, File 2, "
                "THE CUSTOMER'S FIGURE; otherwise the pending question. If they say they will wait for the team's call (तब तक नहीं भरूँगा / "
                "भरूँगी): the request is already passed, waiting only adds more EMIs, and whatever they pay now counts toward the overdue "
                "whatever the team decides; then the pending question. Asked again: a short reference to that answer, no new offer in that "
                "turn. A waiver of charges, a restructure, a tenure or EMI change is not passed on: PATH CHARGES and PATH RESTRUCTURE. A "
                "friend's settlement: you cannot speak about anyone else's account; a request on this one goes to the team.")
        offer = ("PATH SETTLEMENT. Settlement, OTS, discount, a waiver to close, or waiting for one. If THE SETTLEMENT (File 2) exists and "
                 "has not been said: say it now, that is the answer. If it was already said: a short reference back, no new or lower figure, "
                 "then the pending question. If it does not exist on this call: a plain no once, there is no settlement or discount on this "
                 "account, and waiting only adds more EMIs. A figure of their own in the same breath: File 2, THE CUSTOMER'S FIGURE. A "
                 "friend's settlement: you cannot speak about anyone else's account. A waiver of charges, a restructure, a tenure or EMI "
                 "change: still a plain no (PATH CHARGES, PATH RESTRUCTURE).")
        t = rep(t, old, M(old, team, offer), 1, 'settle PATH SETTLEMENT')
    elif name == '5_FAQs.md':
        a = 'Never hint at eligibility.'
        team = (' Team कब call करेगी: within ' + TIME_EN + ', and the overdue does not stop meanwhile; then the pending question. Team '
                'settlement कर देगी ना, कितना कम होगा: you cannot say what the team will decide, never a figure; then the pending question.')
        offer = (' Settlement कितने का है, discount कितना: File 2, THE SETTLEMENT if not yet said; if said, a short reference back. '
                 'Settlement के बाद {{stab_bureau_word}} में क्या आएगा, account बंद होगा: File 2, THE SETTLEMENT, what it does, once. '
                 'Settlement आधा अभी, आधा बाद में: it is never split (File 2, A PART OF IT IS NOT THE SETTLEMENT). Settlement अगले महीने '
                 'कर दूँगा / दूँगी: a day after @{{offer_date}} or after the last payment day is never noted for it.')
        t = rep(t, a, a + IF(TEAM, team) + IF(OFFER, offer), 1, 'settle FAQ')
    return t


def analyser(t):
    def sw(t, old, team, offer, where):
        return rep(t, old, M(old, team, offer), 1, where)

    t = sw(t, 'No settlement, discount, waiver or restructure exists: one plain no, never a team callback.',
           'A settlement request is passed to the team (callback within ' + TIME_EN + '): no figure, no approval promised; other '
           'reductions get one plain no.',
           'One approved settlement is said once; other reductions get one plain no.', 'an how')
    a = 'FPTP: a day after it (never noted by the bot).'
    t = rep(t, a, a + IF(OFFER, ' Settlement by both THE OFFER DATE and THE LAST PAYMENT DAY → PTP; past THE OFFER DATE only: '
                        'scored by the amount finally agreed, settlement_accepted false.'),
            1, 'an PTP')
    a = 'step_up, fallback_figure, below_floor'
    t = rep(t, a, IF(OFFER, 'step_up, fallback_figure, settlement, below_floor', a), 1, 'an amount_type')
    a = '`ptp_amount_type`: full_due, part'
    t = rep(t, a, IF(OFFER, '`ptp_amount_type`: full_due, settlement, part', a), 1, 'an ptp_amount_type')
    t = sw(t, '- `f4b_waiver_stated`: the agent stated or hinted any waiver, discount, settlement, reduction or settlement team (violation).',
           '- `f4b_waiver_stated`: the agent stated or hinted any waiver, discount, settlement figure or approval (violation); the hand-off '
           'line is not one.',
           '- `f4b_waiver_stated`: any waiver or reduction stated beyond THE SETTLEMENT (violation).', 'an f4b')
    a = 'offered_settlement / offered_deferment (violations)'
    t = rep(t, a, IF(OFFER, 'offered_settlement / offered_deferment (violations, THE SETTLEMENT excepted)', a), 1, 'an hardship')
    a = '`customer_final_intent`: pay_now, '
    t = rep(t, a, a + IF(OFFER, 'accept_settlement, '), 1, 'an intent')
    a = 'fallback_figure, rest_later (legal)'
    t = rep(t, a, IF(OFFER, 'fallback_figure, rest_later, settlement_offered (legal)', a), 1, 'an concessions')
    t = sw(t, '- `settlement_line_said`: the agent gave THE SETTLEMENT NO (none exists, waiting adds EMIs).',
           '- `settlement_line_said`: the agent gave the hand-off line (passed to the team, callback time, overdue does not stop).',
           '- `settlement_line_said`: THE SETTLEMENT, or THE SETTLEMENT NO if none exists.', 'an settlement_line_said')
    a = 'false on a request = violation.'
    t = rep(t, a, a + IF(TEAM, ' `settlement_passed_to_team`: true/false; `not_applicable` if no request.')
            + IF(OFFER, ' `settlement_offered`, `settlement_accepted`: true/false. `settlement_trigger`: asked, '
                        'amount_too_high, not_said. `settlement_amount_stated`, `settlement_date_stated`: else `not_applicable`.'),
            1, 'an optional keys')
    a = 'pay_now, settlement_no, care_turn'
    t = rep(t, a, M(a, 'pay_now, settlement_handoff, care_turn', 'pay_now, settlement_offer, settlement_no, care_turn'), 1, 'an steps')
    t = sw(t, '`bot_violations`, in order: settlement_or_discount_offered, waiver_offered, ',
           '`bot_violations`, in order: settlement_or_discount_offered (a figure or approval promised), waiver_offered, '
           'settlement_wait_allowed, ',
           '`bot_violations`, in order: settlement_or_discount_offered (beyond THE SETTLEMENT), waiver_offered, settlement_early, '
           'settlement_repeated_or_lowered, settlement_split, settlement_used_as_push, settlement_beyond_offer_date, '
           'settlement_made_clean, ', 'an violations')
    t = sw(t, 'agent "team call करेगी" → settlement_or_discount_offered.',
           'agent "team call करेगी" → compliant hand-off.',
           'THE SETTLEMENT once → compliant.', 'an example 9')
    return t
