#!/usr/bin/env python3
"""Recover overdue EMIs (NPA stabilize) bot: rebuilt from the live "NPA - Hindi" export
from the live export in sources/stabilize_live/, as a PromptSmith template with new settings.

Decisions (user, 2026-12-22): follow the live prompt exactly; names as settings (+ English);
bot gender switch; customer always gender-neutral; variable names callee_name / customer_name;
product from the system or fixed text; care number read in Hindi or English digits; analyser
and keys from the export (disposition_reason_other_text kept, <key>_other_text dropped);
Magic Port tools: on-call send_payment_link only, Authorization "Basic <base_64>"; webhook from export.
Idempotent: always rebuilds from the source files."""
import importlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'sources' / 'stabilize_live'
ENG = ROOT / 'engine' / 'npa.js'
APP = ROOT / 'app' / 'npa_app.js'
MPJ = ROOT / 'assets' / 'magicport.js'
sys.path.insert(0, str(ROOT / 'tools'))
import stabilize as AREAS  # noqa: E402
MODS = [importlib.import_module('stabilize.' + m) for m in AREAS.ORDER]

G = lambda f, m: '[[IF agent_gender__female]]' + f + '[[ELSE agent_gender__female]]' + m + '[[ENDIF agent_gender__female]]'
PROD = '[[IF product_mode__fixed]]{{product_text}}[[ELSE product_mode__fixed]]@{{product_label}}[[ENDIF product_mode__fixed]]'


def rep(t, a, b, n, where):
    c = t.count(a)
    assert c == n, f'{where}: expected {n}x {a!r}, found {c}'
    return t.replace(a, b)


def prompt_file(name, t):
    w = name
    # plugin-export artefacts (not wording): escaped trigger brackets, space before punctuation after a chip
    t = t.replace('\\[[TRIGGER:', '⟦TRIGGER:').replace(']\\]', '⟧')
    if 'समझ ही नहीं रहा also' in t:   # the customer is talking about the bot here, so it follows the bot's gender
        t = rep(t, 'समझ ही नहीं रहा also', 'समझ ही नहीं ' + G('रही', 'रहा') + ' also', 1, w)
    t = re.sub(r'(@\|\|[a-z_]+\|\||@\{\{[a-z_]+\}\}|@\(\([a-z_.0-9]+\)\)) ([.,;:])', r'\1\2', t)
    t = re.sub(r'[ \t]+$', '', t, flags=re.M)
    # ---- customer quotes → gender-neutral (both forms), exact phrases
    cust = {
        '2_Objective.md': [('चार EMI दे दूँगा)', 'चार EMI दे दूँगा / दूँगी)', 1),
                           ('ट्राय करूँगा, कोशिश करूँगा, देखता हूँ or commitment नहीं दे सकता', 'ट्राय करूँगा / करूँगी, कोशिश करूँगा / करूँगी, देखता / देखती हूँ or commitment नहीं दे सकता / सकती', 1),
                           ('(अभी कर देता हूँ,', '(अभी कर देता / देती हूँ,', 1)],
        '3_Response_Guidelines.md': [('(मैं समझ नहीं पा रहा,', '(मैं समझ नहीं पा रहा / रही,', 1)],
        '4_Conversation_Flow.md': [('हर बार यही बोलता हूँ.', 'हर बार यही बोलता / बोलती हूँ.', 1),
                                   ('PATH WAVER. ट्राय करूँगा, कोशिश करूँगा, commitment नहीं दे सकता,', 'PATH WAVER. ट्राय करूँगा / करूँगी, कोशिश करूँगा / करूँगी, commitment नहीं दे सकता / सकती,', 1),
                                   ('मरना चाहता हूँ, जीना नहीं चाहता, ख़त्म कर दूँगा अपने आप को, छत पे खड़ा हूँ, ज़हर खा लूँगा,', 'मरना चाहता / चाहती हूँ, जीना नहीं चाहता / चाहती, ख़त्म कर दूँगा / दूँगी अपने आप को, छत पे खड़ा / खड़ी हूँ, ज़हर खा लूँगा / लूँगी,', 1)],
        '5_FAQs.md': [('December में कर दूँगा,', 'December में कर दूँगा / दूँगी,', 1),
                      ('अभी कर देता हूँ, अभी डाल देता हूँ:', 'अभी कर देता / देती हूँ, अभी डाल देता / देती हूँ:', 1),
                      ('तो भर दूँगा:', 'तो भर दूँगा / दूँगी:', 1),
                      ('complaint करूँगा:', 'complaint करूँगा / करूँगी:', 1)],
    }
    for a, b, n in cust.get(name, []):
        t = rep(t, a, b, n, w)
    # ---- the bot's own words → follow the bot-gender setting (exact bot phrases only)
    bot = [('बोल रही हूँ', 'बोल रहा हूँ'), ('कर रही हूँ', 'कर रहा हूँ'), ('समझ रही हूँ', 'समझ रहा हूँ'), ('भेज रही हूँ', 'भेज रहा हूँ'),
           ('डाल रही हूँ', 'डाल रहा हूँ'), ('सुन रही हूँ', 'सुन रहा हूँ'), ('समझ गई', 'समझ गया'), ('ले लेती हूँ', 'ले लेता हूँ'),
           ('रख पाऊँगी', 'रख पाऊँगा'), ('समझ नहीं पाई', 'समझ नहीं पाया'), ('मानती हूँ', 'मानता हूँ'), ('सकती हूँ, करूँगी', 'सकता हूँ, करूँगा'),
           ('always feminine', 'always masculine'), ('feminine verbs', 'masculine verbs')]
    for f, m in bot:
        t = t.replace(f, G(f, m))
    # ---- names
    t = t.replace('चोला फाइनेंस', '{{bank_name}}').replace('नेहा', '{{agent_name}}')
    # ---- product: from the system, or fixed text
    if name == '2_Objective.md':
        t = rep(t, '3. No repossession. @{{product_label}} is a variable and you cannot tell whether anything is secured.',
                '3. No repossession. [[IF product_mode__fixed]]You cannot tell whether anything on this {{product_text}} is secured.[[ELSE product_mode__fixed]]@{{product__keep}} is a variable and you cannot tell whether anything is secured.[[ENDIF product_mode__fixed]]', 1, w)
        t = rep(t, ' @{{product_label}}, the loan product as spoken.', '[[IF product_mode__variable]] @{{product__keep}}, the loan product as spoken.[[ENDIF product_mode__variable]]', 1, w)
        # care number: read in Hindi or English digits; care days and hours from the setting
        t = rep(t, 'spoken digit by digit as: एक, आठ। शून्य, शून्य, एक। शून्य, दो। चार, पाँच, छह। पाँच।',
                'spoken digit by digit in the language of the call. In Hindi: {{toll_free_spoken_digits_hi_groups}} In English: {{toll_free_spoken_digits_en_groups}}. Say double and triple exactly as written, never expand them.', 1, w)
        t = rep(t, 'that it works Monday to Saturday in office hours.', 'that it works {{care_hours}}.', 1, w)
    if name == '5_FAQs.md':
        t = rep(t, 'with the word number, Monday to Saturday in office hours,', 'with the word number, {{care_hours}},', 1, w)
    if name == '3_Response_Guidelines.md':
        t = rep(t, 'LANGUAGE. Default Hindi. English only on an explicit request, and back to Hindi only on an explicit request.',
                'LANGUAGE. Default Hindi. English only on an explicit request, and back to Hindi only on an explicit request. In English, your name is {{agent_name_en}} and you are calling from {{bank_name_en}}.', 1, w)
    t = t.replace('@{{product_label}}', PROD).replace('@{{product__keep}}', '@{{product_label}}')
    return t


def analyzer(t):
    w = '6_Analyzer.md'
    t = re.sub(r'[ \t]+$', '', t, flags=re.M)
    t = rep(t, 'Chola Finance (चोला फाइनेंस)', '{{bank_name_en}} ({{bank_name}})', 1, w)
    t = rep(t, '# Chola Finance NPA Collection Call', '# {{bank_name_en}} NPA Collection Call', 1, w)
    t = rep(t, 'agent "Neha" / नेहा', 'agent "{{agent_name_en}}" / {{agent_name}}', 1, w)
    t = rep(t, 'Bot / Neha / नेहा', 'Bot / {{agent_name_en}} / {{agent_name}}', 1, w)
    t = rep(t, 'Neha asks', '{{agent_name_en}} asks', 1, w)
    t = rep(t, '## 8. Chola workflow', '## 8. {{bank_name_en}} workflow', 1, w)
    t = rep(t, '**Chola keys', '**{{bank_name_en}} keys', 1, w)
    assert not re.search(r'(?i)chola|neha|नेहा|चोला', t), 'analyser: a client/agent name is left'
    # the panel's own analysis variables, kept exactly as the live analyser writes them (no @); restored after render
    t = rep(t, '{{call_datetime_ist}}', '⦃call_datetime_ist⦄', 1, w)
    t = rep(t, '{{transcript}}', '⦃transcript⦄', 1, w)
    # customer quotes → both forms
    for a, b in [('"ट्राय करूँगा"', '"ट्राय करूँगा / करूँगी"'), ('"देखता हूँ"', '"देखता / देखती हूँ"'), ('"मरना चाहता हूँ"', '"मरना चाहता / चाहती हूँ"'),
                 ('"नहीं दूँगा" vs "नहीं दे सकता"', '"नहीं दूँगा / दूँगी" vs "नहीं दे सकता / सकती"'), ('"कम करो तो देखता हूँ"', '"कम करो तो देखता / देखती हूँ"'),
                 ('"अभी कर देता हूँ"', '"अभी कर देता / देती हूँ"'), ('"हाँ बोल रहा हूँ"', '"हाँ बोल रहा / रही हूँ"'), ('"दस हज़ार कर दूँगा,', '"दस हज़ार कर दूँगा / दूँगी,')]:
        assert a in t, (w, a)
        t = t.replace(a, b)
    # the customer: he / his / him → they / their / them (verb agreement fixed where needed)
    for a, b in [('he wants another', 'they want another'), ('he was offered', 'they were offered'), ('he finds a', 'they find a'), ('the loan as his.', 'the loan as theirs.'), ('a pay time HE volunteered', 'a pay time THEY volunteered'), ('(his, at or above', '(theirs, at or above'), ('(his plus one EMI', '(theirs plus one EMI'), ('(his, below the minimum', '(theirs, below the minimum')]:
        t = rep(t, a, b, 1, w)
    t = re.sub(r'\bhimself\b', 'themselves', t)
    t = re.sub(r'\bHis\b', 'Their', t)
    t = re.sub(r'\bhis\b', 'their', t)
    t = re.sub(r'\bhim\b', 'them', t)
    t = re.sub(r'\bhe\b', 'they', t)
    # the agent (the bot): she / her follow the bot-gender setting
    t = re.sub(r'\bherself\b', G('herself', 'himself'), t)
    t = re.sub(r'\bShe\b', G('She', 'He'), t)
    t = re.sub(r'\bshe\b', G('she', 'he'), t)
    t = re.sub(r'\bher\b', G('her', 'his'), t)
    return t


def build_files():
    files = {}
    for n in ['1_First_Message.md', '2_Objective.md', '3_Response_Guidelines.md', '4_Conversation_Flow.md', '5_FAQs.md']:
        files[n] = '<!-- BODY-START -->\n' + prompt_file(n, (SRC / n).read_text(encoding='utf-8'))
    files['6_Analyzer.md'] = '<!-- BODY-START -->\n' + analyzer((SRC / '6_Analyzer.md').read_text(encoding='utf-8'))
    # area modules (values, rules, pay, settle, say), in order
    for m in MODS:
        for n in list(files):
            body = files[n][len('<!-- BODY-START -->\n'):]
            body = m.analyser(body) if n == '6_Analyzer.md' else m.prompt(n, body)
            files[n] = '<!-- BODY-START -->\n' + body
    for n, t in files.items():
        assert '[[TRIGGER' not in t and '\\[' not in t, n
        assert not re.search(r'(?i)chola|neha|नेहा|चोला', t), n + ': a client/agent name is left'
    return files


KEEP = ['bank_name', 'bank_name_en', 'agent_name', 'agent_name_en', 'agent_gender', 'toll_free', 'care_hours', 'var_names', 'product_mode', 'product_text']
REUSED = ['call_window_start', 'call_window_end', 'pay_link', 'pay_branch', 'pay_field_pickup', 'mention_field_visit', 'mention_legal']
NEW_FIELDS = {
    'bank_name_en': {'label': 'Company name in English', 'type': 'text', 'default': '', 'required': True, 'help': '', 'group': 'Client',
                     'plain': 'Used once the call switches to English, and in the analyser.', 'step': 'details', 'section': 'Company',
                     'placeholder': 'e.g. Sample Finance', 'summary_label': 'Company name (English)', 'applies_to': ['stabilize']},
    'agent_name_en': {'label': "Bot's name in English", 'type': 'text', 'default': '', 'required': True, 'help': '', 'group': 'Agent',
                      'plain': 'Used once the call switches to English, and in the analyser.', 'step': 'details', 'section': 'The bot',
                      'placeholder': 'e.g. Asha', 'summary_label': "Bot's name (English)", 'applies_to': ['stabilize']},
    'var_names': {'label': "Customer's name variable", 'type': 'select', 'default': 'callee', 'required': True, 'help': '', 'group': 'Advanced',
                  'options': [{'value': 'callee', 'label': 'callee_name'},
                              {'value': 'customer', 'label': 'customer_name'}],
                  'alias_map': {'callee_name': 'customer_name'},
                  'plain': '', 'step': 'details', 'section': 'Customer data',
                  'summary_label': "Customer's name variable", 'applies_to': ['stabilize']},
    'product_mode': {'label': 'Loan product', 'type': 'select', 'default': 'variable', 'required': True, 'help': '', 'group': 'Client',
                     'options': [{'value': 'variable', 'label': 'Sent by your system on each call'}, {'value': 'fixed', 'label': 'The same for every call'}],
                     'plain': 'Sent by your system: the bot says what arrives on the call. The same for every call: type it below.',
                     'step': 'details', 'section': 'Customer data', 'summary_label': 'Loan product', 'applies_to': ['stabilize']},
    'product_text': {'label': 'Loan product, as the bot should say it', 'type': 'text', 'default': '', 'required': True, 'help': '', 'group': 'Client',
                     'plain': 'Said as it is, e.g. personal loan.', 'show_if': {'field': 'product_mode', 'equals': 'fixed'},
                     'step': 'details', 'section': 'Customer data', 'placeholder': 'e.g. personal loan', 'summary_label': 'Loan product (fixed)',
                     'applies_to': ['stabilize']},
}
FIXED = {'settlement_request_reply': 'plain_no', 'keys_include_other_text': True, 'runtime_aliases': {}, 'link_channels': 'WhatsApp and SMS'}
DEFAULTS_STAB = {'pay_branch': True}
RUNTIME = [
    {'name': 'callee_name', 'desc': 'Customer name as it should be spoken (always followed by जी)', 'format': 'text', 'example': 'Customer'},
    {'name': 'product_label', 'desc': 'Loan product as spoken', 'format': 'text', 'example': 'personal loan', 'show_if': {'field': 'product_mode', 'equals': 'variable'}},
    {'name': 'total_due', 'desc': 'Full overdue including charges', 'format': 'integer rupees', 'example': '88000'},
    {'name': 'emi_amount', 'desc': 'One EMI', 'format': 'integer rupees', 'example': '10000'},
    {'name': 'current_dpd', 'desc': 'Days past due today (drives the EMI count; never spoken)', 'format': 'integer', 'example': '211'},
    {'name': 'next_emi_due_date', 'desc': 'Next EMI due date (may be blank)', 'format': 'date', 'example': '13 January 2027'},
    {'name': 'client_loan_id', 'desc': 'used by get_loan_4_digits and the payment link; never spoken', 'format': 'text (the client\'s loan id)',
     'example': 'LN0012345678', 'custom_variable': True},
]


def patch_engine():
    s = ENG.read_text(encoding='utf-8')
    i = s.index('var DATA = ') + len('var DATA = ')
    d, end = json.JSONDecoder().raw_decode(s[i:])
    sc = d['schema']
    files = build_files()
    d['arch']['stabilize'] = files
    F = sc['fields']
    fields = dict(NEW_FIELDS)
    for m in MODS:
        fields.update(m.FIELDS)
    for k, v in fields.items():
        F[k] = v
    keep = KEEP + REUSED + [k for m in MODS for k in m.FIELDS if k not in KEEP]
    for k in REUSED:
        F[k].setdefault('applies_to', None)
        (F[k].get('fixed') or {}).pop('stabilize', None)
    for k, v in DEFAULTS_STAB.items():   # live values where the shared field's default differs
        F[k].setdefault('default_by_archetype', {})['stabilize'] = v
    for cw in ('call_window_start', 'call_window_end'):
        dv = F[cw].get('derive') if isinstance(F[cw].get('derive'), list) else [F[cw].get('derive')]
        F[cw]['derive'] = [x for x in dv if x] + ([] if 'en_words' in dv else ['en_words'])
    for m in MODS:
        for flag, names in getattr(m, 'OPTIONAL_KEYS', {}).items():
            d['keys']['optional'].setdefault(flag, [])
            d['keys']['optional'][flag] += [n for n in names if n not in d['keys']['optional'][flag]]
    a = [x for x in sc['archetypes'] if x['id'] == 'stabilize'][0]
    a['fields'] = [k for k in keep if k not in sc['common_fields']]
    a['common_fields_exclude'] = [k for k in sc['common_fields'] if k not in keep]
    a['runtime_vars'] = RUNTIME + [v for m in MODS for v in getattr(m, 'RUNTIME', [])]
    a['rules'] = [r for r in a.get('rules', []) if r.get('type') in ('hours_within', 'at_least_one_of')]
    for r in a['rules']:
        if r['type'] == 'at_least_one_of' and 'pay_link' in r['fields']:
            r['fields'] = ['pay_link', 'pay_branch', 'pay_field_pickup']
    a['presets'] = [{'label': 'Standard', 'values': {'care_hours': 'Monday to Saturday in office hours'}, 'description': a['presets'][0].get('description', '')}]
    for k, v in FIXED.items():
        F[k].setdefault('fixed', {})['stabilize'] = v
    # everything else that names stabilize in applies_to, and is not kept, is hidden at its default
    for k, f in F.items():
        if k in keep or k in FIXED:
            continue
        if isinstance(f.get('applies_to'), list) and 'stabilize' in f['applies_to']:
            fx = f.setdefault('fixed', {})
            if 'stabilize' not in fx:
                fx['stabilize'] = False if f.get('type') == 'checkbox' else f.get('default', '')
    # modules written for the old template have no place in the live prompt: not offered on this bot
    for m in d.get('modules', []):
        if 'stabilize' in (m.get('hosts') or []):
            m['hosts'] = [h for h in m['hosts'] if h != 'stabilize'] or ['__none__']   # an empty list means every bot
    s = s[:i] + json.dumps(d, ensure_ascii=False) + s[i + end:]
    # engine: Hindi digit groups as the live prompt reads them; variable-name choice applied as aliases
    if 'spoken_digits_hi_groups: function' not in s:
        s = rep(s, '    spoken_digits_hi: function (v) { return spokenDigits(v, HI_DIGITS); },',
                '    spoken_digits_hi: function (v) { return spokenDigits(v, HI_DIGITS); },\n'
                '    en_words: function (v) { var t = parseHHMM(v); if (!t) return ""; var W = ["twelve","one","two","three","four","five","six","seven","eight","nine","ten","eleven"], h = t.h, w = W[h % 12] + (t.m === 30 ? " thirty" : t.m === 15 ? " fifteen" : t.m === 45 ? " forty five" : t.m ? " " + t.m : ""); return w + (h < 12 ? " in the morning" : h < 16 ? " in the afternoon" : " in the evening"); },\n'
                '    spoken_digits_en_groups: function (v) { return str(v).trim().split(/[\\s\\-\\/,.]+/).map(function (x) { var g = x.replace(/\\D/g, ""), o = [], i = 0; while (i < g.length) { var j = i; while (j < g.length && g[j] === g[i]) j++; var n = j - i, w = EN_DIGITS[+g[i]]; while (n > 0) { if (n === 1) { o.push(w); n = 0; } else if (n === 3) { o.push("triple " + w); n = 0; } else { o.push("double " + w); n -= 2; } } i = j; } return o.join(" "); }).filter(Boolean).join(", "); },\n'
                '    spoken_digits_hi_groups: function (v) { var g = str(v).trim().split(/[\\s\\-\\/,.]+/).map(function (x) { return x.replace(/\\D/g, "").split("").map(function (ch) { return HI_DIGITS[+ch]; }).join(", "); }).filter(Boolean); return g.length ? g.join("। ") + "।" : ""; },', 1, 'engine')
        # payment sub-steps keep their order with no gap: link 5A, cash 5B, branch 5C, renumbered over the ways that are on
        s = rep(s, '        t = tidy(fill(t, d));',
                '        t = tidy(fill(t, d));\n'
                '        if (archId === "stabilize") { var on5 = [["A", d.pay_link !== false], ["B", d.pay_field_pickup !== false], ["C", d.pay_branch !== false]], map5 = {}, nx5 = 0; on5.forEach(function (p) { if (p[1]) map5[p[0]] = "ABC"[nx5++]; }); t = t.replace(/\\b5([ABC])\\b/g, function (m, l) { return map5[l] ? "5" + map5[l] : m; }); }', 1, 'engine')
        s = rep(s, '      var txt = applyAliases(files[n], aliases);',
                '      var txt = applyAliases(files[n], aliases).replace(/\u2983(call_datetime_ist|transcript)\u2984/g, "{{$1}}");', 1, 'engine')
        s = rep(s, '    var aliases = d.runtime_aliases && typeof d.runtime_aliases === "object" ? d.runtime_aliases : {};',
                '    var aliases = d.runtime_aliases && typeof d.runtime_aliases === "object" ? d.runtime_aliases : {};\n'
                '    if (d.var_names__customer && schema.fields.var_names && schema.fields.var_names.alias_map) { var am = schema.fields.var_names.alias_map, a2 = {}; Object.keys(aliases).forEach(function (k) { a2[k] = aliases[k]; }); Object.keys(am).forEach(function (k) { a2[k] = am[k]; }); aliases = a2; }', 1, 'engine')
    tf = F['toll_free']
    der = tf.get('derive') if isinstance(tf.get('derive'), list) else [tf.get('derive')]
    if 'spoken_digits_en_groups' not in der:
        tf['derive'] = [x for x in der if x] + [x for x in ['spoken_digits_hi_groups', 'spoken_digits_en_groups'] if x not in der]
        s2i = s.index('var DATA = ') + len('var DATA = ')
        d2, e2 = json.JSONDecoder().raw_decode(s[s2i:])
        d2['schema']['fields']['toll_free']['derive'] = tf['derive']
        s = s[:s2i] + json.dumps(d2, ensure_ascii=False) + s[s2i + e2:]
    ENG.write_text(s, encoding='utf-8')


def patch_app():
    h = ROOT / 'app' / 'hook.py'
    hs = h.read_text(encoding='utf-8')
    assert 'NSECS_STAB' in hs, 'hook.py: the Recover overdue EMIs sections are missing'
    s = APP.read_text(encoding='utf-8')
    if 'if(tiles.length)h+=nsec("npay"' not in s:
        s = rep(s, ' h+=nsec("npay",', ' if(tiles.length)h+=nsec("npay",', 1, 'app')
        APP.write_text(s, encoding='utf-8')
    if 'bank_name_en' in s:
        return
    s = rep(s, ' b=nfs(["bank_name","agent_name","toll_free","care_hours"]);\n b+=ngroup("",nf("agent_gender")+nf("operating_model"));',
            ' b=nfs(["bank_name","bank_name_en","agent_name","agent_name_en","toll_free","care_hours"]);\n'
            ' b+=ngroup("",nf("agent_gender")+nf("operating_model"));\n'
            ' if(nvis("var_names"))b+=ngroup("Customer data from your system",nseg("var_names")+nseg("product_mode")+(nvis("product_text")?nfs(["product_text"]):""));', 1, 'app')
    s = rep(s, ' own("co",["bank_name","agent_name","agent_gender","toll_free","care_hours","operating_model","branch_open","branch_close"]);',
            ' own("co",["bank_name","bank_name_en","agent_name","agent_name_en","agent_gender","toll_free","care_hours","var_names","product_mode","product_text","operating_model","branch_open","branch_close"]);', 1, 'app')
    APP.write_text(s, encoding='utf-8')


def patch_magicport():
    s = MPJ.read_text(encoding='utf-8')
    extra = {'npa_stabilize': {'tools': json.loads((SRC / 'tools.json').read_text(encoding='utf-8')),
                               'events': json.loads((SRC / 'events.json').read_text(encoding='utf-8'))}}
    blob = ('window.MP_EXTRA=' + json.dumps(extra, ensure_ascii=False) + ';\n'
            # the payment-link tool goes only when the bot may send the link
            'window.mpExtraTools=function(R){var x=((window.MP_EXTRA||{})[R.templateId]||{}).tools;if(!x)return {pre_call:[],on_call:[],post_call:[]};'
            'var c=JSON.parse(JSON.stringify(x));if(R.templateId==="npa_stabilize"&&typeof S!=="undefined"&&S&&S.pay_link===false)'
            'c.on_call=c.on_call.filter(function(t){return t.name!=="send_payment_link"});return c};\n')
    s = re.sub(r'^window\.(MP_EXTRA|mpExtraTools)=.*;\n', '', s, flags=re.M)
    s = blob + s
    old = 'tools:((window.MP_EXTRA||{})[R.templateId]||{}).tools||{pre_call:[],on_call:[],post_call:[]},'
    if old in s:
        s = s.replace(old, 'tools:mpExtraTools(R),', 1)
    a = 'tools:{pre_call:[],on_call:[],post_call:[]},events:[]}'
    if a in s:
        s = s.replace(a, 'tools:mpExtraTools(R),events:((window.MP_EXTRA||{})[R.templateId]||{}).events||[]}', 1)
    assert 'tools:mpExtraTools(R),' in s or 'MP_EXTRA||{})[R.templateId]||{}).tools' in s
    MPJ.write_text(s, encoding='utf-8')


if __name__ == '__main__':
    patch_engine()
    patch_app()
    patch_magicport()
    print('Recover overdue EMIs (live prompt): templates, settings, engine, form and Magic Port patched')
