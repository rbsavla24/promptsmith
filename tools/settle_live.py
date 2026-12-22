"""Settle in one or two payments (npa_settlement): bring the core wording in line with the live
Magic Port exports "NPA 1 shot / NPA 2shots - New(Hindi) - PL" (Dec 2026).

Decisions (user, 2026-12-22): live wording is the core; PromptSmith settings keep working;
the customer stays gender-neutral ("they"); our variable names and @||end_call|| stay;
the objection cards are numbered CARD 1-4 as in live.

Only the settlement templates change. A shared core block is copied into the settlement
templates (in place of its [[INCLUDE core/x]]) only when an edit has to touch it, so the
other NPA bots keep the shared text unchanged."""
import json, pathlib, re

E = pathlib.Path(__file__).resolve().parents[1] / 'engine'
P = E / 'npa.js'
s = P.read_text(encoding='utf-8')
dec = json.JSONDecoder()
cpos = s.find('"core": {') + len('"core": ')
CORE, cend = dec.raw_decode(s, cpos)
apos = s.find('"settlement": {', s.find('"arch": {')) + len('"settlement": ')
A, aend = dec.raw_decode(s, apos)
FILES = [f for f in A if f[0] in '123456']


def inline(name):
    tag = '[[INCLUDE core/' + name + ']]'
    n = 0
    for f in FILES:
        if tag in A[f]:
            n += A[f].count(tag)
            body = CORE[name]
            if '<!-- BODY-START -->' in body:   # the include renderer drops the block's header comments
                body = body.split('<!-- BODY-START -->', 1)[1].lstrip('\n')
            A[f] = A[f].replace(tag, body)
    assert n, 'not included: ' + name


def R(old, new, min_n=1, files=None):
    """Replace in the settlement templates; inline a shared block when the text lives there."""
    n = sum(A[f].count(old) for f in (files or FILES))
    if not n:
        for k, v in CORE.items():
            if old in v and any('[[INCLUDE core/' + k + ']]' in A[f] for f in FILES):
                inline(k)
        n = sum(A[f].count(old) for f in (files or FILES))
    assert n >= min_n, (old, n)
    for f in (files or FILES):
        A[f] = A[f].replace(old, new)
    return n


# 1. Objection cards are numbered as in live: CARD 1 (cost), 2 (credit), 3 (address), 4 (legal)
for a, b in [("THE COST CARD's", "CARD 1's"), ("THE COST CARD'S", "CARD 1'S"),
             ('THE COST CARD', 'CARD 1'), ('THE CREDIT CARD', 'CARD 2'),
             ('THE ADDRESS CARD', 'CARD 3'), ('THE LEGAL CARD', 'CARD 4'),
             ("{{bank_name}}'s CREDIT CARD line", "{{bank_name}}'s CARD 2 line")]:
    R(a, b)
R('CARDS GO IN ORDER - CARD 1, then CARD 2, then CARD 3, then CARD 4: the order is the softening, so a card never comes before the cards ahead of it are spent.',
  'CARDS GO IN ORDER - 1, then 2, then 3, then 4: the order is the softening, so Card 3 never comes before Cards 1 and 2 are spent, and Card 4 always comes after Card 3.')

for f in FILES:   # labels that named a card twice after the rename ("CARD 3 (THE ADDRESS CARD)")
    A[f] = re.sub(r'CARD ([1-4]) \(CARD \1\)', r'CARD \1', A[f])
    A[f] = re.sub(r'\(CARD ([1-4]), CARD \1\)', r'(CARD \1)', A[f])

# 2. Changed Hindi lines (live wording; pairs found by comparing live with our default output)
PAIRS = [
    ('आज settle हो जाए तो इस account का overdue', 'आज settle कर देंगे तो इस account का overdue'),
    ('"आपकी बात सही है, offer @{{offer_date}} तक है', '"आप सही कह रहे हैं, offer @{{offer_date}} तक है'),
    ('"जी, आपकी बात सही है, offer @{{offer_date}} तक है', '"जी, आप सही कह रहे हैं, offer @{{offer_date}} तक है'),
    ('और link में registered mobile number से भी login हो जाता है,', 'और link में आप अपने registered mobile number से भी login कर सकते हैं,'),
    ('क्या उनसे बात हो सकती है?', 'क्या आप उनसे बात करवा सकते हैं?'),
    ('तो पक्का कर लेते हैं, [the date, in words] तक [the amount, in words] रुपये का payment हो जाएगा, सही है?',
     'तो पक्का कर लेते हैं, आप [the date, in words] तक [the amount, in words] रुपये pay कर देंगे, सही है?'),
    ('आपके बताए दिन से थोड़ा जल्दी', 'आप जो दिन बता रहे हैं, उससे थोड़ा जल्दी'),
    ('आपका पूरा हक़ है, वो {{bank_name}} customer care पर हो सकती है।', 'आपका पूरा हक़ है, आप {{bank_name}} customer care पर कर सकते हैं।'),
    ('क्या आपका मतलब है कि वो अभी उपलब्ध नहीं हैं', 'क्या आप कह रहे हैं कि वो अभी उपलब्ध नहीं हैं'),
    ('सब ठीक है? क्या अभी बात हो सकती है?', 'सब ठीक है? क्या आप अभी बात कर सकते हैं?'),
    ('last four digits हैं @{{mobile_last4}}।', 'last four digits हैं @{{mobile_last4}} [individually]।'),
    ('तो ये आसानी से दो installments में भी हो सकता है।', 'तो आप इसे आसानी से दो installments में भी दे सकते हैं।'),
]
for a, b in PAIRS:
    R(a, b)

# 3. Identity question as in live: "क्या मैं ... जी से बात कर रहा/रही हूँ?" (first message and re-ask)
G = 'बात कर [[IF agent_gender__female]]रही[[ELSE agent_gender__female]]रहा[[ENDIF agent_gender__female]] हूँ?'
R('क्या मेरी बात @{{customer_name}} जी से हो रही है?', 'क्या मैं @{{customer_name}} जी से ' + G, 2)
R('"Am I speaking with @{{customer_name}}?"', '"Am I speaking with @{{customer_name}} जी?"')

# 4. Hospital (customer or family): the comfort question before resuming, as in live
R('[[ELSE path_e_hospital__end_call]][Wait] → YES → resume',
  '[[ELSE path_e_hospital__end_call]]→ "क्या आप अभी बात करने में comfortable हैं?" [Wait] → YES → resume', 2)

# 5. Path names as in live
R('If they insist on a person - the human-request path in File 4.', 'If they insist on a person - PATH HUMAN.')
R('nothing more than the identity step in File 4 allows.', 'nothing more than STEP 1 and PATH G in File 4 allow.')
R('the third-party close (File 4, identity step)', 'the third-party close (File 1)')

# 6. Total due is refreshed every morning
R('already net of anything they have paid - spoken in the opener', 'already net of anything they have paid, refreshed every morning - spoken in the opener', 2)

# 6b. Small live details
R('[[ENDIF loan_digits_source__variable]] हैं।"[[IF loan_digits_source__function]] If it arrives empty', '[[ENDIF loan_digits_source__variable]] हैं।" [individually][[IF loan_digits_source__function]] If it arrives empty')
R('| The full amount they owe today, already reduced by their payments. Spoken',
  '| The full amount they owe today, already reduced by their payments - refreshed every morning. Spoken')
R('the third-party close (File 1)', 'the third-party close (STEP 1)')
R('Speaking a goodbye does NOT mean end the call;', 'Speaking a goodbye does NOT end the call;')
R('"{{loan_id_label}} बताकर nearest {{cash_partner}} पर [the exact amount, in words] रुपये cash में भी जमा हो सकते हैं, ठीक है?"',
  '"आप अपने {{loan_id_label}} के साथ nearest {{cash_partner}} पर [the exact amount, in words] रुपये cash में भी जमा कर सकते हैं, ठीक है?"')

# 6c. Times are spoken in words in the instructions, as in live ("eight in the morning")
for k in ['call_window_start', 'call_window_end', 'branch_open', 'branch_close']:
    R('{{' + k + '_hours_en}}', '{{' + k + '_en_words}}')

# 6d. One payment: the R2-R4 style pack samples must not offer two installments
TW = lambda two, one: '[[IF payment_structure__two_shot]]' + two + '[[ELSE payment_structure__two_shot]]' + one + '[[ENDIF payment_structure__two_shot]]'
R('मतलब.. ये दो installments में भी हो सकता है, पहली @{{installment_1_amount}} रुपये की, @{{offer_date}} तक। ',
  TW('मतलब.. ये दो installments में भी हो सकता है, पहली @{{installment_1_amount}} रुपये की, @{{offer_date}} तक। ', 'मतलब.. offer @{{offer_date}} तक है। '))
R('(the split, then the parts ask)', TW('(the split, then the parts ask)', '(the parts ask)'))
R('हाँ, एक साथ मुश्किल हो तो ये दो installments में हो सकता है, पहली वाली किस दिन तक हो जाएगी?"',
  TW('हाँ, एक साथ मुश्किल हो तो ये दो installments में हो सकता है, पहली वाली किस दिन तक हो जाएगी?"', 'हाँ, आज पूरा मुश्किल हो तो आज कितना हो जाएगा, बाकी किस दिन तक?"'))
R('तो आज शाम तक पहली installment, @{{installment_1_amount}} रुपये।',
  TW('तो आज शाम तक पहली installment, @{{installment_1_amount}} रुपये।', 'तो आज शाम तक पूरा settlement, @{{settlement_amount}} रुपये।'), 2)
# the store is mentioned only when cash at the partner store is on
R('what to enter on the link or pay at the store', 'what to enter on the link[[IF pay_cash_partner]] or pay at the store[[ENDIF pay_cash_partner]]', 2)
R('and the page or the store rejects them again', 'and the page[[IF pay_cash_partner]] or the store[[ENDIF pay_cash_partner]] rejects them again')

# 6e. Review fixes (Dec 2026)
# the link-channel setting reaches the Hindi and English lines that named the channels
R('link अभी आपके WhatsApp और SMS पे', 'link अभी आपके {{link_channels_hi_and}} पे')
R('सही WhatsApp और SMS number', 'सही {{link_channels_hi_and}} number', 2)
R('"SMS या WhatsApp पर {{bank_name}} से जो link आया है', '"{{link_channels_hi_and}} पर {{bank_name}} से जो link आया है')
R('received from {{bank_name}} on SMS or WhatsApp.', 'received from {{bank_name}} on {{link_channels}}.')
# the trigger-lane sentence only when the trigger is on
R(" THIS CALL'S TRIGGER LANE CHANGES THIS ORDER AND NOTHING ELSE: on NEWCREDIT TAKEN, CARD 2 comes first (File 4, the lane's row in 4.3).",
  "[[IF trigger_mode__per_call]] THIS CALL'S TRIGGER LANE CHANGES THIS ORDER AND NOTHING ELSE: on NEWCREDIT TAKEN, CARD 2 comes first (File 4, the lane's row in 4.3).[[ENDIF trigger_mode__per_call]]", 2)
# the bot's own words follow its gender
R('उस पर मैं कुछ नहीं कह रहा।', 'उस पर मैं कुछ नहीं [[IF agent_gender__female]]कह रही[[ELSE agent_gender__female]]कह रहा[[ENDIF agent_gender__female]]।', 2)
# one payment: no split lines
R('BEFORE THE SPLIT - "link अभी आपके पास है, इसी call पर कर देते हैं?"; AFTER THE SPLIT - "पहली installment में जितना हो सके, link से शुरू कर देते हैं, कितना रखें?";',
  TW('BEFORE THE SPLIT - "link अभी आपके पास है, इसी call पर कर देते हैं?"; AFTER THE SPLIT - "पहली installment में जितना हो सके, link से शुरू कर देते हैं, कितना रखें?";',
     '"link अभी आपके पास है, इसी call पर कर देते हैं?"; ONCE A PART IS ON THE TABLE - "आज जितना हो सके, link से शुरू कर देते हैं, कितना रखें?";'))
R('"settlement offer", "पहली installment", "आपकी credit report"', '"settlement offer", ' + TW('"पहली installment", ', '') + '"आपकी credit report"')

R('BEFORE THE SPLIT - "आज ही', TW('BEFORE THE SPLIT - ', '') + '"आज ही')
R('; AFTER THE SPLIT - "पहली installment में जितना हो सके, आज ', TW('; AFTER THE SPLIT - "पहली installment में जितना हो सके, आज ', '; ONCE A PART IS ON THE TABLE - "जितना हो सके, आज '))
R('which way (the store, or another way this call has?)', '[[IF pay_cash_partner]]which way (the store, or another way this call has?)[[ELSE pay_cash_partner]]which way[[ENDIF pay_cash_partner]]')

R('option asks for.[[ELSE pay_link]][[ENDIF pay_link]]No variable holds it', 'option asks for. [[ELSE pay_link]][[ENDIF pay_link]]No variable holds it')

# 7. Fix: the 2-shot figures list named the first installment twice
R('@{{installment_1_amount}}, @{{installment_1_amount}}, and a figure', '@{{installment_1_amount}}, @{{installment_2_amount}}, and a figure')

s = s[:apos] + json.dumps(A, ensure_ascii=False) + s[aend:]
# branch hours can be spoken in words too (en_words derive, already used by the call window)
for k in ['branch_open', 'branch_close']:
    a = '"' + k + '": {'
    i = s.index(a, s.index('"fields": {')); _, fend = dec.raw_decode(s, i + len(a) - 1)
    j = s.index('"derive": [', i); e = s.index(']', j)
    assert j < fend, k
    if '"en_words"' not in s[j:e]:
        s = s[:e] + ', "en_words"' + s[e:]
# Add-ons: rename the cards in the settlement copy of each add-on (Waiver keeps its own wording)
mpos = s.find('"modules": [') + len('"modules": ')
MODS, mend = dec.raw_decode(s, mpos)
CARD_NAMES = [("THE COST CARD's", "CARD 1's"), ("THE COST CARD'S", "CARD 1'S"), ('THE COST CARD', 'CARD 1'),
              ('THE CREDIT CARD', 'CARD 2'), ('THE ADDRESS CARD', 'CARD 3'), ('THE LEGAL CARD', 'CARD 4')]
def ren(x):
    if isinstance(x, str):
        for a_, b_ in CARD_NAMES: x = x.replace(a_, b_)
        return x
    if isinstance(x, list): return [ren(v) for v in x]
    if isinstance(x, dict): return {k: ren(v) for k, v in x.items()}
    return x
nmod = 0
for m in MODS:
    hosts = m.get('hosts') or []
    if 'settlement' not in hosts: continue
    if hosts == ['settlement']:
        m2 = ren(m)
    else:   # shared add-on: settlement gets its own renamed copy of every snippet it uses
        m2 = json.loads(json.dumps(m))
        for mapname in ('contributions', 'analyzer'):
            mp = m2.get(mapname) or {}
            if 'settlement' not in mp: continue
            for slot, fns in list(mp['settlement'].items()):
                lst = fns if isinstance(fns, list) else [fns]; new = []
                for fn in lst:
                    txt = m2['snippets'][fn]
                    if ren(txt) != txt:
                        m2['snippets'][fn + '__settle'] = ren(txt); fn = fn + '__settle'
                    new.append(fn)
                mp['settlement'][slot] = new if isinstance(fns, list) else new[0]
    if m2 != m: nmod += 1
    m.clear(); m.update(m2)
assert nmod >= 2, nmod
s = s[:mpos] + json.dumps(MODS, ensure_ascii=False) + s[mend:]

P.write_text(s, encoding='utf-8')
print('settlement: live core applied')

# Magic Port: Settlement uses the same payment-link tool and webhook as the live exports
# ("NPA 1 shot / 2shots - New(Hindi) - PL"), identical to Recover overdue EMIs'. The pre-call
# tools in those exports point at the dialler's own host and are not embedded (no-dialler-name rule).
MPJ = pathlib.Path(__file__).resolve().parents[1] / 'assets' / 'magicport.js'
m = MPJ.read_text(encoding='utf-8')
line = re.search(r'^window\.MP_EXTRA=(.*);\n', m, re.M)
extra = json.loads(line.group(1))
extra['npa_settlement'] = json.loads(json.dumps(extra['npa_stabilize']))
m = m[:line.start()] + 'window.MP_EXTRA=' + json.dumps(extra, ensure_ascii=False) + ';\n' + m[line.end():]
a = 'R.templateId==="npa_stabilize"&&typeof S'
assert m.count(a) == 1
m = m.replace(a, '(R.templateId==="npa_stabilize"||R.templateId==="npa_settlement")&&typeof S')
MPJ.write_text(m, encoding='utf-8')
print('settlement: Magic Port tools and webhook')
# the payment-link tool goes only when the prompt can send the link (the page's S is not visible here)
m = MPJ.read_text(encoding='utf-8')
a = '&&typeof S!=="undefined"&&S&&S.pay_link===false)'
assert m.count(a) == 1
m = m.replace(a, '&&!Object.keys(R.files||{}).some(function(k){return /^[1-5]_/.test(k)&&String(R.files[k]).indexOf("send_payment_link")>=0}))')
MPJ.write_text(m, encoding='utf-8')

# Analysis keys: the three keys the live exports have and ours lacked, in the live positions
s = P.read_text(encoding='utf-8')
kpos = s.find('"keys": {"universal"') + len('"keys": ')
K, kend = dec.raw_decode(s, kpos)
K.setdefault('optional', {})['arch__settlement'] = ['ptp_time', 'disposition_v2']   # disposition_reason_other_text comes with the free-text switch, on by default here
K.setdefault('after', {}).update({'ptp_time': 'ptp_date', 'disposition_v2': 'sentiment_end',
                                  'disposition_reason_other_text': 'customer_offered_instalments'})
s = s[:kpos] + json.dumps(K, ensure_ascii=False) + s[kend:]
fpos = s.index('"keys_include_other_text": {', s.index('"fields": {')) + len('"keys_include_other_text": ')
F, fend = dec.raw_decode(s, fpos)
F.setdefault('default_by_archetype', {})['settlement'] = True
s = s[:fpos] + json.dumps(F, ensure_ascii=False) + s[fend:]
P.write_text(s, encoding='utf-8')
print('settlement: live analysis keys')
