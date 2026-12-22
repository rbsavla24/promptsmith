#!/usr/bin/env python3
"""Quick offline check for the Recover overdue EMIs area modules (no browser needed).

    python3 tools/stabilize/check.py [--base DIR] [--set field=value ...] [--show FILE]

Builds the bot text exactly as tools/stabilize_live.py does, then renders the [[IF]] blocks
with the settings' defaults (or the --set overrides) and checks:
  - every [[IF]]/[[ELSE]]/[[ENDIF]] is balanced;
  - with defaults only, each file equals the base text in --base (the live-derived text), word for word;
  - no leftover [[ ]] markers.
{{field}} values are only substituted for the fields given with --set (others are left as {{field}}),
so the default comparison is on structure and wording, not on names.
"""
import argparse, difflib, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import stabilize_live as L  # noqa: E402

TAG = re.compile(r'\[\[(IF|ELSE|ENDIF) ([A-Za-z0-9_]+)\]\]')


def flags(over):
    fields = dict(L.NEW_FIELDS)
    for m in L.MODS:
        fields.update(m.FIELDS)
    base = {'pay_link': True, 'pay_branch': True, 'pay_field_pickup': True, 'mention_field_visit': True, 'mention_legal': True,
            'agent_gender': 'female', 'product_mode': 'variable', 'var_names': 'callee', 'call_window_start': '09:00', 'call_window_end': '19:00'}
    vals = dict(base)
    for k, f in fields.items():
        if k not in vals:
            vals[k] = f.get('default')
    vals.update(over)
    d = {}
    for k, v in vals.items():
        if isinstance(v, bool):
            d[k] = v
        else:
            d[k] = v
            d[f'{k}__{v}'] = True
    return d, vals


def resolve(t, d, where):
    out, stack, last = [], [], 0
    for m in TAG.finditer(t):
        s, e = m.span()
        ls = t.rfind('\n', 0, s) + 1
        le = t.find('\n', e)
        le = len(t) if le < 0 else le
        seg_end = s
        if not t[ls:s].strip() and not t[e:le].strip() and ls >= last:
            seg_end, e = ls, (le + 1 if le < len(t) else le)
        if all(x[1] for x in stack):
            out.append(t[last:seg_end])
        last = e
        kind, flag = m.group(1), m.group(2)
        if kind == 'IF':
            assert flag not in [x[0] for x in stack], f'{where}: {flag} nested inside itself'
            stack.append([flag, bool(d.get(flag))])
        elif kind == 'ELSE':
            assert stack and stack[-1][0] == flag, f'{where}: ELSE {flag} does not match the open IF'
            stack[-1][1] = not bool(d.get(flag))
        else:
            assert stack and stack[-1][0] == flag, f'{where}: ENDIF {flag} does not match the open IF'
            stack.pop()
    assert not stack, f'{where}: unclosed IF {[x[0] for x in stack]}'
    if all(x[1] for x in stack):
        out.append(t[last:])
    return ''.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='/private/tmp/claude-501/s/971284486350/scratchpad/stab/base')
    ap.add_argument('--set', nargs='*', default=[])
    ap.add_argument('--show')
    ap.add_argument('--only', help='apply only this area module (values/rules/pay/settle/say) on top of the base')
    a = ap.parse_args()
    if a.only:
        keep = a.only.split(',')
        L.MODS[:] = [m for m in L.MODS if m.__name__.rsplit('.', 1)[1] in keep]
    over = {}
    for kv in a.set:
        k, v = kv.split('=', 1)
        over[k] = {'true': True, 'false': False}.get(v, v)
    d, vals = flags(over)
    files = L.build_files()
    bad = 0
    for n, t in files.items():
        body = t.split('<!-- BODY-START -->\n', 1)[1]
        r = resolve(body, d, n)
        mod_fields = {k for m in L.MODS for k in m.FIELDS}
        for k in set(over) | mod_fields:
            if k in vals and not isinstance(vals[k], bool) and vals[k] is not None:
                r = r.replace('{{' + k + '}}', str(vals[k]))
        r = re.sub(r'\{\{(call_window_start|call_window_end)_en_words\}\}', lambda m: {'call_window_start': 'nine in the morning', 'call_window_end': 'seven in the evening'}[m.group(1)] if not over else m.group(0), r)
        if '[[' in r:
            print(n, 'LEFTOVER [[ marker'); bad += 1
        if a.show and a.show == n:
            print(r)
        if not over:
            b = resolve((pathlib.Path(a.base) / n).read_text(encoding='utf-8'), d, 'base ' + n)
            if r.split() != b.split():
                bad += 1
                x, y = b.split(), r.split()
                print(f'{n}: DEFAULTS DIFFER FROM BASE')
                for o in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
                    if o[0] != 'equal':
                        print('   base: ', ' '.join(x[max(0, o[1] - 6):o[2] + 6])[:300])
                        print('   built:', ' '.join(y[max(0, o[3] - 6):o[4] + 6])[:300])
            elif r != b:
                print(f'{n}: same words, line breaks differ (check)')
    print('OK' if not bad else f'{bad} problem(s)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
