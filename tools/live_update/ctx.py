import json,sys
s=open(''+str(__import__("pathlib").Path(__file__).resolve().parents[2]/"engine"/"npa.js")+'').read()
j=s.find('"settlement": {',s.find('"arch": {'))+len('"settlement": ')
a,end=json.JSONDecoder().raw_decode(s,j)
for n in sys.argv[1:]:
    tot=sum(t.count(n) for t in a.values());print('####',repr(n),tot)
    seen=set()
    for f,t in a.items():
        k=t.find(n)
        while k>=0:
            x=t[max(0,k-150):k+len(n)+150]
            if x not in seen and len(seen)<3: seen.add(x);print(' ',f,'|',repr(x))
            k=t.find(n,k+1)
