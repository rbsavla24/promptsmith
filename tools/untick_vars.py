#!/usr/bin/env python3
"""Variables are written plainly in every prompt: `@{{emi_amount}}` -> @{{emi_amount}}.
Runs last over the engine files, so it covers every bot, including ones added later.
Only backticks directly around a variable, a tool value or a [Use @||tool||] action are removed;
backticks around ordinary text ([Wait], key names) stay."""
import pathlib, re

ENG = pathlib.Path(__file__).resolve().parent.parent / 'engine'
TOK = re.compile(r'`(@\{\{[\w.]+\}\}|@\(\([\w.]+\)\)|\[Use @\|\|\w+\|\|\])`')
for p in sorted(ENG.glob('*.js')):
    s = p.read_text(encoding='utf-8')
    t, n = TOK.subn(r'\1', s)
    assert not TOK.search(t), p.name
    assert t.replace('`', '') == s.replace('`', '') and s.count('`') - t.count('`') == 2 * n, p.name
    if n:
        p.write_text(t, encoding='utf-8')
    print(f'{p.name}: {n} variables without backticks')
