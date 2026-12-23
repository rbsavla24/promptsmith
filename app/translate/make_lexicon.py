#!/usr/bin/env python3
"""data/<lang>.json (words typed in English letters, English words typed in each script) -> lexicon.js. Run after changing the data."""
import json,re,pathlib
D=pathlib.Path(__file__).parent
def norm(w):   # keep in step with norm() in engine.js
    w=w.lower()
    for a,b in ((r'aa+','a'),(r'ee+','i'),(r'oo+','u'),('w','v'),('ph','f'),('q','k'),(r'(.)\1+',r'\1'),(r'([aeiou])h$',r'\1')): w=re.sub(a,b,w)
    return w
# ordinary English words (and words Indian English uses) that also look like an Indian-language word: never proof on their own
ENGLISH=set((D/'data'/'english.txt').read_text().split())
# common English words (from English manuals and our own prompts): tells an unknown word from an English one
VOCAB=set((D/'data'/'english_vocab.txt').read_text().split())
out={'strong':{},'weak':{},'loan':{},'english':' '.join(sorted(ENGLISH)),'vocab':' '.join(sorted(VOCAB-ENGLISH))}
for c in 'hi mr gu pa bn as or ta te kn ml'.split():
    d=json.loads((D/'data'/(c+'.json')).read_text(encoding='utf-8'))
    n=lambda k:{norm(w) for w in d[k] if re.fullmatch('[A-Za-z]+',w) and len(w)>1}
    s,w=n('strong'),n('weak')
    out['strong'][c]=' '.join(sorted(s-w)); out['weak'][c]=' '.join(sorted(w))
    out['loan'][c]='|'.join(k+'='+v for k,v in sorted(d['loan'].items()))
(D/'lexicon.js').write_text('/* made by make_lexicon.py from data/ */\nvar LEX='+json.dumps(out,ensure_ascii=False)+';\n',encoding='utf-8')
print('lexicon.js',(D/'lexicon.js').stat().st_size)
