import sys,re,difflib
live,ours,out=sys.argv[1:4];two=len(sys.argv)>4
VM=[('callee_name','customer_name'),('phone_last_4','mobile_last4')]
VM+= [('installment_1}}','installment_1_amount}}'),('installment_2}}','installment_2_amount}}'),('emi2_duedate','installment_2_date'),('emi1_duedate','offer_date')] if two else [('emi1_duedate','offer_date')]
DROP=set('he him his himself she her hers herself they them their theirs themselves is are has have was were does do a an the hi i ha doe it'.split())
def norm(p):
    for a,b in VM: p=p.replace(a,b)
    w=re.findall(r'\S+',p.lower())
    w=[re.sub(r'[^\w@{}\u0900-\u097f]','',x) for x in w]
    NUM={'two':'2','one':'1','three':'3','four':'4','five':'5'};w=[NUM.get(x,x) for x in w]
    w=[x[:-1] if re.fullmatch(r'[a-z]+s',x) else x for x in w]
    return ' '.join(x for x in w if x and x not in DROP)
def paras(t): return [p for p in re.split(r'\n',t) if p.strip()]
L=paras(open(live).read());O=paras(open(ours).read())
nl=[norm(p) for p in L];no=[norm(p) for p in O]
sm=difflib.SequenceMatcher(None,nl,no,autojunk=False)
res=[];n=0
for t,i1,i2,j1,j2 in sm.get_opcodes():
    if t=='equal': continue
    # within replace, pair similar paras and show word diff
    a=L[i1:i2];b=O[j1:j2]
    for k in range(max(len(a),len(b))):
        x=a[k] if k<len(a) else '';y=b[k] if k<len(b) else ''
        if norm(x)==norm(y): continue
        n+=1
        xw=norm(x).split();yw=norm(y).split()
        ws=difflib.SequenceMatcher(None,xw,yw,autojunk=False)
        d=[]
        for tt,a1,a2,b1,b2 in ws.get_opcodes():
            if tt!='equal': d.append('LIVE[' +' '.join(xw[a1:a2])[:300]+'] OURS['+' '.join(yw[b1:b2])[:300]+']')
        res.append(f'#{n} ({t}) ratio {ws.ratio():.2f}\nLIVE: {x[:200]}\nOURS: {y[:200]}\n  '+'\n  '.join(d[:8])+'\n')
open(out,'w').write('\n'.join(res));print(live.split('/')[-2:],'real differing paragraphs:',n)
