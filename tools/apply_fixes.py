"""Rezolv fixes applied on top of the generated engines (re-run after any engine regeneration).
1. Bucket X (up4): repair the corrupted 'XXNOMATCHXX' close line.
2. Link actions use the @||name|| format: send_payment_link, resend_payment_link, send_nach_registration_link."""
import re,pathlib
E=pathlib.Path(__file__).resolve().parents[1]/'engine'
import shutil
for n in ['up','bptp','pdm','npa']:
    f=E/(n+'.js');s=(E/'raw'/(n+'.js')).read_text(encoding='utf-8');o=None
    if n=='npa': shutil.copy(E/'raw'/'npa.js',f); print(n,'copied (already emits @||..||)'); continue
    s=s.replace('XXNOMATCHXXredit score गिरता रहेगा।','पर इतना ध्यान रखिए — आपका outstanding @{{total_due}} बढ़ता रहेगा और credit score गिरता रहेगा।')
    for v in ['send_payment_link','resend_payment_link','send_nach_registration_link']:
        s=re.sub(r'(?<![A-Za-z_|])`?'+v+r'`?(?!\|)','@||'+v+'||',s)
    # branch hours: accept "H" or "HH:MM" (15-minute steps) and speak साढ़े / सवा / पौने
    if n in ('up','bptp'):
        T=r"""const tP=v=>{const m=String(v).match(/^(\d{1,2})(?::(\d{2}))?$/);return m?{h:+m[1],m:+(m[2]||0)}:{h:+v||0,m:0}};
const HWN=["बारह","एक","दो","तीन","चार","पाँच","छह","सात","आठ","नौ","दस","ग्यारह"];
const tPer=h=>h<4?"रात":h<12?"सुबह":h<16?"दोपहर":h<20?"शाम":"रात";
const tHi=v=>{const{h,m}=tP(v),p=tPer(h),w=HWN[h%12],nx=HWN[(h+1)%12];
 if(m===30)return p+" "+(h%12===1?"डेढ़":h%12===2?"ढाई":"साढ़े "+w);if(m===15)return p+" सवा "+w;if(m===45)return p+" पौने "+nx;
 if(m)return p+" "+w+" बजकर "+m+" मिनट";return p+" "+w};
const tEn=v=>{const{h,m}=tP(v);return (h%12||12)+(m?":"+String(m).padStart(2,"0"):"")+" "+(h<12?"AM":"PM")};
const tSh=v=>{const{h,m}=tP(v);return (h%12||12)+(m?":"+String(m).padStart(2,"0"):"")};
"""
        a='const o=+c.branch_open_24'
        i=s.index(a);j=s.index('d.branch_hours_short=',i);j=s.index('\n',j)
        s=s[:i]+'const o=c.branch_open_24,cl=c.branch_close_24;\n  d.branch_hours_en=`${tEn(o)}–${tEn(cl)}`;\n  d.branch_hours_hi=`${tHi(o)} से ${tHi(cl)} बजे`;\n  d.branch_hours_short=`${tSh(o)}–${tSh(cl)}`;'+s[j:]
        s=s.replace('branch_open_24:+s.bo,branch_close_24:+s.bc','branch_open_24:s.bo,branch_close_24:s.bc',1)
        s=s.replace('const h12=',T+'const h12=',1)
        # support number inside Hindi lines: Hindi digits, grouped 4-3-rest ("एक आठ ज़ीरो ज़ीरो, दो छह छह, …"); English lines unchanged
        HIN='const SNHI=n=>{const d=String(n).replace(/\\D/g,""),H={"0":"शून्य","1":"एक","2":"दो","3":"तीन","4":"चार","5":"पाँच","6":"छह","7":"सात","8":"आठ","9":"नौ"};const G=[];if(d.length<=4)G.push(d);else if(d.length<=6)G.push(d.slice(0,3),d.slice(3));else{G.push(d.slice(0,4));for(let i=4;i<d.length;i+=3)G.push(d.slice(i,i+3));if(G.length>2&&G[G.length-1].length===1)G[G.length-2]+=G.pop();}return G.map(g=>g.split("").map(x=>H[x]).join(" ")).join(", ")};\n'
        HIN=HIN+'const SNEN=n=>{const d=String(n).replace(/\\D/g,"");const G=[];if(d.length<=4)G.push(d);else if(d.length<=6)G.push(d.slice(0,3),d.slice(3));else{G.push(d.slice(0,4));for(let i=4;i<d.length;i+=3)G.push(d.slice(i,i+3));if(G.length>2&&G[G.length-1].length===1)G[G.length-2]+=G.pop();}const R=(g,W)=>{const o=[];let i=0;while(i<g.length){let j=i;while(j<g.length&&g[j]===g[i])j++;let n=j-i;const w=W(g[i]);while(n>0){if(n===1){o.push(w);n=0}else if(n===3){o.push("triple "+w);n=0}else{o.push("double "+w);n-=2}}i=j}return o.join(" ")};return G.map(g=>R(g,x=>DW[x])).join(", ")};\n'
        s=s.replace('const h12=',HIN+'const h12=',1)
        s=s.replace('→ \\"{{support_number_spoken_en}}\\", digit by digit.','→ in Hindi lines \\"{{support_number_spoken_hi}}\\", in English lines \\"{{support_number_spoken_en}}\\". Hindi: digit by digit. English: say \\"double\\" and \\"triple\\" exactly as written, never expand them. A short pause at each comma.')
        s=s.replace('Toll-free — **{{support_number}}** → \\"{{support_number_spoken_en}}\\".','Toll-free — **{{support_number}}** → Hindi \\"{{support_number_spoken_hi}}\\" / English \\"{{support_number_spoken_en}}\\".')
        s=s.replace('toll-free "+(d.support_number_spoken_en||"")+" पे call करके','toll-free "+(d.support_number_spoken_hi||"")+" पे call करके')
        s=s.replace("d.support_number_spoken_hi = grp.map(g=>g.split('').map(x=>DW_HI[x]).join(' ')).join(', ');","d.support_number_spoken_hi = SNHI(c.support_number);")
        for a in ['{{support_number_spoken_en}} पे call','{{support_number_spoken_en}} पर call','toll-free number है {{support_number_spoken_en}}।']:
            s=s.replace(a,a.replace('spoken_en','spoken_hi'))
        if n=='up':
            a="d.support_number_spoken_en=String(c.support_number).split('').filter(x=>/\\d/.test(x)).map(x=>DW[x]).join(' ');"
            assert a in s; s=s.replace(a,a+"\n  d.support_number_spoken_hi=SNHI(c.support_number);\n  d.support_number_spoken_en=SNEN(c.support_number);",1)
        else:
            a="d.support_number_spoken_hi=d.support_number_spoken_en;"
            assert a in s; s=s.replace(a,"d.support_number_spoken_hi=SNHI(c.support_number);",1)
            a="d.support_number_spoken_en=speak(c.support_number);"; assert a in s; s=s.replace(a,"d.support_number_spoken_en=SNEN(c.support_number);",1)
            a="d.support_number_spoken_en = grp.map(g=>g.split('').map(x=>DW_EN[x]).join(' ')).join(', ');"; assert a in s; s=s.replace(a,"d.support_number_spoken_en = SNEN(c.support_number);",1)
        _hm="(v=>{const m=String(v||'').match(/^(\\d{1,2})(?::(\\d{2}))?$/);return m?+m[1]*60+(+(m[2]||0)):NaN})"
        s=s.replace('if(s.app&&t(s.appname))b.push("App mode on but no app name");','if(s.app&&t(s.appname))b.push("App mode on but no app name");\n  if(s.branch&&!('+_hm+'(s.bo)<'+_hm+'(s.bc)))b.push("Branch closing time is not after opening time");',1)
        s=s.replace("else if(!/^\\d{10,}$/.test(n))B.push('Support number needs at least 10 digits');","",1)
        s=s.replace("if(s.app&&!tr(s.appname))B.push('App mode on but no app name');","if(s.app&&!tr(s.appname))B.push('App mode on but no app name');\n  if(s.branch&&!("+_hm+"(s.bo)<"+_hm+"(s.bc)))B.push('Branch closing time is not after opening time');",1)
    f.write_text(s,encoding='utf-8'); print(n,'written')
