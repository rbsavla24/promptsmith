"""Area: values. Simple value swaps: the live sentence stays, only the value becomes a setting."""
from .common import rep, IF, G  # noqa: F401

REC = 'यह call quality और training के लिए record हो रही है।'
BRANCH_CARE = 'the branch or customer care'


def _f(label, typ, default, section, plain='', **kw):
    d = {'label': label, 'type': typ, 'default': default, 'required': kw.pop('required', True),
         'help': '', 'group': 'Advanced', 'plain': plain, 'section': section,
         'summary_label': kw.pop('summary_label', label), 'applies_to': ['stabilize']}
    d.update(kw)
    return d


FIELDS = {
    'recording_line': _f('Recording line', 'text', REC, 'co',
                         'The sentence in the first message that says the call is recorded.',
                         placeholder='e.g. ' + REC),
    'help_target': _f('Questions the bot cannot answer go to', 'select', 'branch_care', 'care',
                      'Where the bot sends restructuring, foreclosure, charges, legal and similar questions.',
                      options=[{'value': 'branch_care', 'label': 'The branch or customer care'},
                               {'value': 'care', 'label': 'Customer care only'},
                               {'value': 'branch', 'label': 'The branch only'}]),
    'branch_timings_mode': _f('Branch timings', 'select', 'never', 'care',
                              'Whether the bot may tell branch timings when asked. It never gives an address.',
                              options=[{'value': 'never', 'label': 'Never give timings'},
                                       {'value': 'give', 'label': 'Give these timings when asked'}]),
    'stab_branch_open': _f('Branches open at', 'time', '10:00', 'care',
                           'Said only when the customer asks.', show_if={'field': 'branch_timings_mode', 'equals': 'give'},
                           derive=['en_words']),
    'stab_branch_close': _f('Branches close at', 'time', '16:00', 'care', '',
                            show_if={'field': 'branch_timings_mode', 'equals': 'give'}, derive=['en_words']),
    'stab_branch_days': _f('Branches open on', 'select', 'mon_sat', 'care', '',
                           show_if={'field': 'branch_timings_mode', 'equals': 'give'},
                           options=[{'value': 'mon_sat', 'label': 'Monday to Saturday'},
                                    {'value': 'mon_fri', 'label': 'Monday to Friday'},
                                    {'value': 'all', 'label': 'Every day'}]),
    'stab_bureau_word': _f('Credit bureau word', 'text', 'सिबिल', 'data',
                           'The only credit bureau word the bot says, written as it should be spoken.',
                           placeholder='e.g. सिबिल'),
    'stab_bureau_script': _f('Credit bureau word is written in', 'select', 'deva', 'data',
                             'Tells the bot which script the bureau word above is in, so the prompt describes it truthfully.',
                             options=[{'value': 'deva', 'label': 'Devanagari (as customers say it)'},
                                      {'value': 'other', 'label': 'Another script (e.g. CIBIL)'}]),
    'next_emi_window': _f('Mention the next EMI when due within', 'select', '10', 'hrs',
                          'The bot mentions the next EMI date only when it falls within this many days.',
                          options=[{'value': v, 'label': f'{v} days'} for v in ('5', '7', '10', '15')]),
}
OPTIONAL_KEYS = {}

HT = (f'[[IF help_target__branch_care]]{BRANCH_CARE}[[ENDIF help_target__branch_care]]'
      '[[IF help_target__care]]customer care[[ENDIF help_target__care]]'
      '[[IF help_target__branch]]the branch[[ENDIF help_target__branch]]')
HT_BARE = ('[[IF help_target__branch_care]]branch or customer care[[ENDIF help_target__branch_care]]'
           '[[IF help_target__care]]customer care[[ENDIF help_target__care]]'
           '[[IF help_target__branch]]the branch[[ENDIF help_target__branch]]')
TIMINGS = IF('branch_timings_mode__give',
             'Never an address. Asked for timings, the branch is open {{stab_branch_open_en_words}} to {{stab_branch_close_en_words}}, '
             '[[IF stab_branch_days__mon_sat]]Monday to Saturday[[ENDIF stab_branch_days__mon_sat]][[IF stab_branch_days__mon_fri]]Monday to Friday[[ENDIF stab_branch_days__mon_fri]][[IF stab_branch_days__all]]every day[[ENDIF stab_branch_days__all]].',
             'Never an address or timings.')
WINDOW = ''.join(f'[[IF next_emi_window__{v}]]{w}[[ENDIF next_emi_window__{v}]]'
                 for v, w in (('5', 'five'), ('7', 'seven'), ('10', 'ten'), ('15', 'fifteen')))

# exact counts per file of सिबिल / "the branch or customer care" in the base text
BUREAU = {'2_Objective.md': 15, '3_Response_Guidelines.md': 5, '4_Conversation_Flow.md': 6, '5_FAQs.md': 2}
HELP = {'2_Objective.md': 2, '4_Conversation_Flow.md': 4, '5_FAQs.md': 4}


def prompt(name, t):
    if name == '1_First_Message.md':
        t = rep(t, REC, '{{recording_line}}', 1, name)
    if name in HELP:
        t = rep(t, BRANCH_CARE, HT, HELP[name], name)
    if name == '4_Conversation_Flow.md':
        t = rep(t, 'Hindi or English: branch or customer care, then',
                'Hindi or English: ' + HT_BARE + ', then', 1, name)
        t = rep(t, 'the breakdown is with customer care.',
                'the breakdown is with ' + IF('help_target__branch', 'the branch', 'customer care') + '.', 1, name)
        t = rep(t, 'within nine in the morning to seven in the evening.',
                'within {{call_window_start_en_words}} to {{call_window_end_en_words}}.', 1, name)
    if name in ('4_Conversation_Flow.md', '5_FAQs.md'):
        t = rep(t, 'Never an address or timings.', TIMINGS, 1, name)
    if name == '2_Objective.md':
        t = rep(t, ', written in Devanagari so it is spoken as customers say it.',
                IF('stab_bureau_script__deva', ', written in Devanagari so it is spoken as customers say it.',
                   ', written exactly that way so it is spoken as customers say it.'), 1, name)
        t = rep(t, 'between zero and ten days from today', f'between zero and {WINDOW} days from today', 1, name)
    if name in BUREAU:
        t = rep(t, 'सिबिल', '{{stab_bureau_word}}', BUREAU[name], name)
    return t


def analyser(t):
    # The analyser's only सिबिल is in status_error (what the bot said), so it follows the setting.
    return rep(t, 'सिबिल', '{{stab_bureau_word}}', 1, '6_Analyzer.md')
