import pathlib as _pl
REPO=_pl.Path(__file__).resolve().parents[2]
import re,json,sys
SRC=str(REPO/'sources/Voice_Bot_Prompt_Builder.html')
s=open(SRC,encoding='utf-8').read()
blocks=[]
for m in re.finditer(r'<script([^>]*)>',s):
    e=s.find('</script>',m.end()); blocks.append((m.group(1),s[m.end():e]))
def attr(a,n):
    x=re.search(n+r'="([^"]*)"',a); return x and x.group(1)
data={'core':{},'arch':{}}; js=[]
for a,t in blocks:
    if 'application/json' in a:
        json.loads(t)  # validate
        i=attr(a,'id'); k=attr(a,'data-kind')
        if i: data[i]=t
        elif k=='core': data['core'][attr(a,'data-name')]=t
        else: data['arch'].setdefault(attr(a,'data-arch'),{})[attr(a,'data-file')]=t
    else: js.append(t)
s1,s2=js
L=s2.split('\n')
def grab(name):
    for i,l in enumerate(L):
        if l.startswith('  function '+name+'('):
            out=[l]; j=i+1
            while j<len(L) and not re.match(r'  (function |//|var |/\*|\$\(|document\.|if \()',L[j]): out.append(L[j]); j+=1
            return '\n'.join(out).rstrip()
    raise SystemExit('missing '+name)
names=['placeOf','parentOf','archObj','archIds','currentValues','sumLabel','presetObj','presetChanged','botLabel','keysBotLabel','keysObj','analyzerName','ringgMd','approvalsMd','stamp','baseName','configObj','botFiles']
helpers='\n'.join([l for l in L if re.match(r'  var (BASIC_GROUPS|BASIC_RE|STEP_PLACE|SWITCH_GROUPS) =',l)]+[grab(n) for n in names])
# btnZip body (verbatim), turned into a function returning entries
zi=s2.index('$("#btnZip").onclick = function () {'); ze=s2.index('download(baseName() + ".zip"',zi)
zipbody=s2[s2.index('var r = real',zi):ze].rstrip()
def obj(d): return '{'+','.join(json.dumps(k)+':'+(v if isinstance(v,str) else obj(v)) for k,v in d.items())+'}'
D='{'+','.join([
 '"info":'+data['vb-build'],'"schema":'+data['vb-schema'],'"modules":'+data['vb-modules'],'"keys":'+data['vb-keys'],
 '"core":'+obj(data['core']),'"arch":'+obj(data['arch'])])+'}'
out=open(str(REPO/'tools/gen_npa/tail.js')).read()
out=out.replace('/*@@DATA@@*/',D).replace('/*@@ENGINE@@*/',s1).replace('/*@@HELPERS@@*/',helpers).replace('/*@@ZIP@@*/',zipbody)
open(str(REPO/'engine/raw/npa.js'),'w',encoding='utf-8').write(out)
print(len(out))
