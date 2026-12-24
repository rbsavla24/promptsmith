import pathlib as _pl
REPO=_pl.Path(__file__).resolve().parents[1]
import pathlib
R=str(REPO/'design/approved_design.html')
L=pathlib.Path(R).read_text(encoding='utf-8').split('\n')
head='\n'.join(L[:636])  # through line 636 (before <script>)
def rep(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
head=rep(head,'    <span class="pill" title="Prompt text in this build is sample text, not the stored goldens">Sample text</span>\n','')
head=rep(head,'    <button class="btn" id="nbBtn"></button>','    <div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn quiet" id="ldBtn"></button><button class="btn" id="nbBtn"></button></div>\n    <input type="file" id="ldFile" accept=".json,application/json" hidden>')
head=rep(head,'<title>','<meta name="claude:search" content="A prompt builder for Hindi-English collections voice bots. Pick a pre-due, post-due or NPA (written-off and long-overdue: settlement, EMI recovery, legal-notice follow-up) bot, fill in client details and settings, watch the live prompt preview update, then copy the bot prompt, analyzer and Ringg files or download the ZIP. Calm green-accented form layout with a three-column set-up screen.">\n<title>')
css='''/* real-engine additions: inline conditional parts, textareas */
.blk.in{display:inline;padding:1px 3px;margin:0;border-radius:5px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.field textarea{display:block;width:100%;min-height:104px;padding:10px 12px;border:1.5px solid var(--line-strong);border-radius:var(--radius-md);background:var(--surface);color:var(--ink);font:400 15px/22px var(--font-sans);resize:vertical}
.field textarea::placeholder{color:var(--ink-3)}
.field textarea:focus{border-color:var(--brand)}
.field label .opt{font-weight:400;color:var(--ink-3)}
.sname .opt,.seg-f legend .opt{font-weight:400;color:var(--ink-3)}
.fsec details.inner{margin:14px 0 0}
/* preview: five folding sections, each its own card */
.doc.sectioned{border:0;padding:0;background:transparent}
.doc details.psec{white-space:normal;border:1px solid var(--line);border-radius:10px;background:var(--surface);margin:0 0 12px;overflow:hidden}
.doc details.psec:last-child{margin-bottom:0}
.doc details.psec>summary{list-style:none;display:flex;align-items:center;gap:8px;padding:10px 10px 10px 14px;cursor:pointer;font:600 15.5px/24px var(--font-sans);color:var(--ink);background:var(--surface-sunken)}
.doc details.psec[open]>summary{border-bottom:1px solid var(--line)}
.doc details.psec>summary::-webkit-details-marker{display:none}
.doc details.psec>summary:hover .psec-t{color:var(--brand)}
.doc details.psec>summary:focus-visible{outline:2px solid var(--brand);outline-offset:-2px}
.doc .psec-chev{width:16px;height:16px;transform:rotate(90deg);transition:transform .15s;color:var(--ink-3)}
.doc details.psec[open]>summary .psec-chev{transform:rotate(-90deg)}
.doc .psec-cp,.doc .psec-dl{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border:1px solid transparent;border-radius:8px;background:transparent;color:var(--ink-2);cursor:pointer}
.doc .psec-cp:hover,.doc .psec-dl:hover{background:var(--surface);border-color:var(--line)}
.doc .psec-cp:focus-visible,.doc .psec-dl:focus-visible{outline:2px solid var(--brand);outline-offset:1px}
.doc .psec-cp.ok{color:var(--brand)}
.doc .psec-cp .ic,.doc .psec-dl .ic{width:17px;height:17px}
.doc .psec-cp{margin-left:auto}
.doc .psec-dl{margin-left:2px}
@media (max-width:480px){.doc .psec-bar .btn{margin-right:2px}}
.doc .psec-b{white-space:pre-wrap;padding:12px 14px 14px}
.doc .psec-none{margin:0;color:var(--ink-3)}
.doc .psec-bar{white-space:normal;display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 10px;color:var(--ink-3);font:500 13px/20px var(--font-sans)}
.doc .psec-bar .btn{min-height:34px;padding:4px 12px;font-size:13.5px}
@media (prefers-reduced-motion:reduce){.doc .psec-chev{transition:none}}
</style>'''
i=head.rindex('</style>');head=head[:i]+css+head[i+8:]
js=''
for f in ['up','bptp','pdm','npa']:
    js+='<script>\n'+pathlib.Path(str(REPO/'engine')+'/%s.js'%f).read_text(encoding='utf-8').replace('</script','<\\/script')+'\n</script>\n'
# own payment steps (all bots): one step per line, a number is removed only at the start of a line ("1. EMI or 2. Full due" stays whole)
for a,b in [
 ('    if((l.match(/(?:^|\\s)\\d+[.)]\\s+\\S/g)||[]).length>=2){out=out.concat(l.split(/(?:^|\\s)\\d+[.)]\\s+/));return;}\n',''),
 ('    var q=l.match(/["“”][^"“”]+["“”]/g)||[];\n',''),
 ('    if(q.length>=2&&!/[^\\s,;.।|\\/>→–—-]/.test(l.replace(/["“”][^"“”]+["“”]/g,""))){out=out.concat(q);return;}\n',''),
 ('    if(one&&(l.match(/।/g)||[]).length>=2){out=out.concat(l.split("।").map(function(s){return s.trim();}).filter(Boolean).map(function(s){return s+"।";}));return;}\n',''),
 ('s=(s||"").trim().replace(/^\\d+[.)]\\s*/,"").trim();','s=(s||"").trim().replace(/^[\\d०-९]+[.)](?![\\d०-९])\\s*/,"").trim();'),
]:
    assert js.count(a)==4,(a,js.count(a)); js=js.replace(a,b)
app=pathlib.Path(str(REPO/'app/app.js')).read_text(encoding='utf-8')
npa=pathlib.Path(str(REPO/'app/npa_app.js')).read_text(encoding='utf-8')
app=rep(app,'\ndrawReg();\n})();','\n'+npa+'\ndrawReg();\n})();')
LOGO=open(str(REPO/'assets/logo.svg'),encoding='utf-8').read().strip()
out=head+'\n'+js+'<script>\n'+app+'\n</script>\n</body>\n</html>\n'
out=out.replace('<title>Rezolv · Prompt builder</title>','<title>PromptSmith</title>').replace('<b>Rezolv</b> <span>Prompt builder</span>',LOGO.replace('<svg ','<svg class="ps-logo" aria-hidden="true" width="28" height="28" ',1)+'<b>PromptSmith</b>').replace('<title>PromptSmith</title>','<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,'+__import__('urllib.parse').parse.quote(LOGO)+'">\n<title>PromptSmith</title>')
out=out.replace('</style>','button.wordmark#homeLink{align-items:center}.frow code{font-family:inherit;font-weight:600;font-size:15px}@media(min-width:481px){.frow .t small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}@media(max-width:480px){details.inner li{flex-wrap:wrap;justify-content:space-between}details.inner li>span{order:3;flex:1 0 100%!important}}@media(min-width:981px){.rv-grid>div:last-child{position:sticky;top:76px;max-height:calc(100vh - 216px);overflow-y:auto;overscroll-behavior:contain}}@media(max-width:480px){div.frow{flex-wrap:wrap}div.frow>div.t{flex:1 0 calc(100% - 48px)}.frow>:not(.fi):not(.t){margin-left:48px}}.sup-pv{display:grid;grid-template-columns:max-content 1fr;gap:4px 14px;margin-top:2px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-md);padding:10px 12px;color:var(--ink)}.sup-h{grid-column:1/-1;font-size:12px;color:var(--ink-2)}.sup-k{color:var(--ink-2)}.sup-v{font-weight:600;overflow-wrap:anywhere}@media(max-width:480px){.sup-pv{grid-template-columns:1fr;gap:2px}.sup-v{margin-bottom:6px}}select:not([multiple]):not(#_){-webkit-appearance:none;appearance:none;padding-right:38px;background-image:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'12\' height=\'12\' viewBox=\'0 0 12 12\'%3E%3Cpath d=\'M2.5 4.5 6 8l3.5-3.5\' fill=\'none\' stroke=\'%23454e4a\' stroke-width=\'1.6\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 14px center;background-size:12px}[data-theme=dark] select:not([multiple]):not(#_){background-image:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'12\' height=\'12\' viewBox=\'0 0 12 12\'%3E%3Cpath d=\'M2.5 4.5 6 8l3.5-3.5\' fill=\'none\' stroke=\'%23c3cbc6\' stroke-width=\'1.6\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E")}.hm{display:flex;gap:8px}.hm select{flex:1;min-width:0}.hm{align-items:stretch}.hm .hm-ap{flex:none;margin:0;height:42px;box-sizing:border-box;padding:4px;gap:2px;align-items:stretch;flex-wrap:nowrap}.hm .hm-ap label{display:flex;margin:0}.hm .hm-ap span{display:flex;align-items:center;justify-content:center;padding:0 12px;height:auto;min-height:0;flex:1;border-radius:6px}@media(max-width:480px){.hm .hm-ap.seg{display:flex;grid-template-columns:none;width:auto}.hm .hm-ap span{justify-content:center;padding:0 10px}}.wordmark .ps-logo{display:block;flex:none}</style>',1)
# file-row names (Review & build)
for a,b,n in [
 ('frow("zip","5 buckets ZIP",','frow("zip","5 Buckets ZIP",',1),
 ('anN="Bucket 6.md";','anN="Post Call Analyser.md";',1),
 ('frow("file",anN,"The analyzer prompt",','frow("file","Post Call Analyser",anN,',1),
 ('function zipName(){return((S.entity_en.trim()||S.entity.trim()||S.v)).replace(/\\s+/g,"_")+"_ringg.zip"}','function zipName(){return mpName(mpBase())}',1),
 ('frow("zip",zipName(),fnames.length+" files, ready to load into Ringg",','frow("zip","Magic Port ZIP",zipName(),',1),
 ('frow("zip",R.zipName,fn.length+" files in one folder, ready to load into Ringg",','frow("zip","Magic Port ZIP",R.zipName,',1),
 ('esc(FD[f]||"Ringg")','esc(FD[f]||"Bot file")',1),
 ('esc(FDESC[f]||"Ringg")','esc(FDESC[f]||"Bot file")',1),
 ('frow("save",c+"_"+S.v+"_setup.json","Your settings, to reload this build later",','frow("save","PromptSmith Bot-Config",c+"_"+S.v+" · PromptSmith Bot-Config.json",',2),
 ('c+"_"+S.v+"_setup.json");toast("Settings saved"','c+"_"+S.v+" · PromptSmith Bot-Config.json");toast("Settings saved"',2),
]:
    assert out.count(a)==n,(a,out.count(a)); out=out.replace(a,b)
out=out.replace('Ready to build','Ready to download')
# Magic Port ZIP = plugin format (5 prompt files + magicport.json)
MPJS=open(str(REPO/'assets/magicport.js'),encoding='utf-8').read()
import datetime as _dt
MPJS=MPJS.replace('__PS_BUILD__',_dt.date.today().isoformat())
for a,b,n in [
 ('function saveBlob(blob,name){',MPJS+'\nfunction mpBase(){var v=V[S.v]||{},c=String(S.entity_en||S.entity||S.bank_name||"").trim();return [c,(typeof PLAIN!=="undefined"&&PLAIN[S.v])||v.name].filter(Boolean).join(" · ")}\nfunction mpGo(R2){var L=mpBuild(R2,mpBase());if(!L){toast("Fix the setup first — the prompt couldn’t be built.");return}saveBlob(makeZip(L),mpName(mpBase()));toast("Downloaded "+mpName(mpBase()),"check")}\nfunction saveBlob(blob,name){',1),
 ('saveBlob(makeZip(Object.keys(R2.files).map(function(n){return{name:n,content:R2.files[n]}})),zipName());toast("Downloaded "+zipName(),"check")','mpGo(R2)',1),
 ('saveBlob(new Blob([R2.zip()],{type:"application/zip"}),R2.zipName);toast("Downloaded "+R2.zipName,"check")','mpGo(R2)',1),
 ('frow("zip","Magic Port ZIP",R.zipName,','frow("zip","Magic Port ZIP",mpName(mpBase()),',1),
 ('R=asm(),FL=R.files||{},fnames=Object.keys(FL);','R=asm(),FL=R.files||{},fnames=Object.keys(FL).filter(function(n){return /^[1-5]_/.test(n)});',1),
]:
    assert out.count(a)==n,(a[:60],out.count(a)); out=out.replace(a,b)
a='aria-label="Copy \'+esc(f)+\'">Copy</button></li>\'}).join("")+\'</ul></details>\''
assert out.count(a)==1,out.count(a)
out=out.replace(a,'aria-label="Copy \'+esc(f)+\'">Copy</button></li>\'}).join("")+\'<li style="align-items:center"><code>magicport.json</code><span style="flex:1">Variables, post-call analysis prompt and keys, language</span></li></ul></details>\'')
out=out.replace('"Ringg · ','"')
# variable renames requested by the team
for a,b,n in [
 ('@{{get_loan_4_digits.result}}','@{{masked_client_loan_id}}',None),
 ('@{{get_loan_4_digits}}','@{{masked_client_loan_id}}',None),
 ('`get_loan_4_digits`[[IF vehicle]]','`masked_client_loan_id`[[IF vehicle]]',None),
 ('`emi_amount` (Hindi words), `emi_amount_en` (English words)','`emi_amount` (any language — the backend translates it)',None),
]:
    assert out.count(a)>0,a; out=out.replace(a,b)
assert 'emi_amount_en' not in out
# no "Ringg" anywhere: screens first, then prompt/engine text
for a,b in [
 ('<code>callee_name</code> is the Ringg default','<code>callee_name</code> is the platform default'),
 (' to Ringg.":""',' to the custom variables.":""'),
 ('</b> Ringg variable"','</b> custom variable"'),
 ('amounts come from Ringg variables','amounts come from custom variables'),
 ('"Ringg variables"','"Custom variables"'),
 ('RINGG_VARIABLES','CUSTOM_VARIABLES'),
 ('ringgMd','varsMd'),
 ('dashboard: "ringg"','dashboard: "platform"'),
 ('Ringg files','platform files'),
 ('the Ringg list','the custom variables list'),
 ('Ringg pre-feeds','the platform pre-feeds'),
 ('Ringg inputs','platform inputs'),
 ('Ringg runtime','platform runtime'),
 ('Ringg call-time','platform call-time'),
 ('not by Ringg at','not by the platform at'),
 ('Ringg zip splitter','platform zip splitter'),
 ('Ringg split','platform split'),
]:
    out=out.replace(a,b)
out=out.replace('Ringg','platform').replace('RINGG','PLATFORM').replace('ringg','platform')
# NPA review: only the 5 prompt files as single rows; zip contents list; consistent descriptions
for a,b in [('"3_Response_Guidelines.md":"Prompt"','"3_Response_Guidelines.md":"Prompt — Response Guidelines"'),('"4_Conversation_Flow.md":"Prompt"','"4_Conversation_Flow.md":"Prompt — Conversation Flow"'),('"5_FAQs.md":"Prompt"','"5_FAQs.md":"Prompt — FAQs"')]:
    assert out.count(a)==2,(a,out.count(a)); out=out.replace(a,b)
a='fn.map(function(f){return frow("file",f,'
assert out.count(a)==1; out=out.replace(a,'fn.filter(function(f){return /^[1-5]_/.test(f)}).map(function(f){return frow("file",f,')
a="""frow("zip","Magic Port ZIP",mpName(mpBase()),'<button class="btn sm" data-dl="zip">'+ic("download","sm")+'Download</button>')+"""
assert out.count(a)==1
out=out.replace(a,a[:-1]+"""+'<details class="inner"><summary>'+ic("right","sm")+'What’s inside the zip</summary><ul>'+fn.filter(function(f){return /^[1-5]_/.test(f)}).map(function(f){return'<li style="align-items:center"><code>'+esc(f)+'</code><span style="flex:1">'+esc(FD[f]||"Bot file")+'</span></li>'}).join("")+'<li style="align-items:center"><code>magicport.json</code><span style="flex:1">Variables, post-call analysis prompt and keys, language</span></li></ul></details>'+""")
# NPA Files panel = same 4 rows as the other bots; one naming pattern (Client · Bot)
for a,b in [
 ('frow("file",botN,"The full bot prompt, all parts in one",two("bot",botN))+\n  fn.filter(function(f){return /^[1-5]_/.test(f)}).map(function(f){return frow("file",f,esc(FD[f]||"Bot file"),two(f,f,"cpf"))}).join("")+\n',
  'frow("zip","5 Buckets ZIP",psZipName(),two("bot",psZipName()))+\n  frow("file","Post Call Analyser","Post Call Analyser.md",two("analyzer","Post Call Analyser.md"))+\n'),
 ('if(bt.dataset.cp==="bot")copied(R2.bot,"the bot prompt");\n  if(bt.dataset.dl==="bot"){saveBlob(new Blob([R2.bot],{type:"text/markdown;charset=utf-8"}),botN);toast("Downloaded "+botN,"check")}',
  'if(bt.dataset.cp==="bot")copied(R2.bot,"the bot prompt");\n  if(bt.dataset.cp==="analyzer")copied(R2.analyzer,"the analyzer prompt");\n  if(bt.dataset.dl==="bot"){var zn=psZipName();saveBlob(psZip(PSEC.map(function(p){return psFile(p[0])})),zn);toast("Downloaded "+zn,"check")}\n  if(bt.dataset.dl==="analyzer"){saveBlob(new Blob([R2.analyzer],{type:"text/markdown;charset=utf-8"}),"Post Call Analyser.md");toast("Downloaded Post Call Analyser.md","check")}'),
]:
    assert out.count(a)==1,(a[:70],out.count(a)); out=out.replace(a,b)
import re
a='function psZipName(){var v=V[S.v]||{};return psBase([S.entity_en,v.name].filter(function(x){return String(x||"").trim()}).join(" "))+".zip"}'
assert out.count(a)==1; out=out.replace(a,'function psZipName(){return psBase(mpBase())+".zip"}')
a="'</code><small>'+desc+'</small></div>'"
assert out.count(a)==1,out.count(a)
out=out.replace(a,"'</code><small title=\"'+String(desc).replace(/<[^>]*>/g,'').replace(/\"/g,'&quot;')+'\">'+desc+'</small></div>'")
# ===== independent-test fixes (21 Dec 2026) =====
def R1(a,b,n=1):
    global out
    c=out.count(a); assert c==n,(a[:90],c); out=out.replace(a,b)
# one plain name per bot, one heading style per group, plain question flow
NAMES=r"""
(function(){var ROW={up4:"Overdue · Bucket X",upb2:"Overdue · Bucket 2 · field visit",upb3:"Overdue · Bucket 3 · field visit + legal",
 bx:"Missed promise · Bucket X",b2v2:"Missed promise · Bucket 2 · field visit",b3:"Missed promise · Bucket 3 · field visit + legal",
 pdmNN:"Before due date · no auto-debit",pdmLR:"Before due date · auto-debit, low risk",pdmHR:"Before due date · auto-debit, high risk",pdmHRP:"Before due date · high risk, pay on call",
 npa_settlement:"NPA · settlement",npa_waiver:"NPA · settlement with negotiation",npa_stabilize:"NPA · EMI recovery",npa_legal:"NPA · legal notices"};
 for(var id in ROW)if(V[id]){V[id].row=ROW[id];V[id].name=ROW[id]}
 var FN={UP:["Overdue","No earlier promise · 1–30 / 31–60 / 61–90 days"],BPTP:["Missed promise","A payment promise was missed · 1–30 / 31–60 / 61–90 days"],PDM:["Before the due date","Reminder before the EMI is due"],NPA:["Written-off and long-overdue loans",""]};
 FAMS.forEach(function(f){if(FN[f.id]){f.name=FN[f.id][0];f.sub=FN[f.id][1];delete f.tag}});
 STEPS.nach={q:"Is auto-debit set up for this loan?",h:"Before the due date there is no overdue count yet. Auto-debit decides whether the bot can rely on the EMI being taken automatically.",o:[["yes","Yes — auto-debit is set up","The EMI is taken automatically on the due date"],["no","No auto-debit","Pay on the call, and ask them to set up auto-debit"]]};
 STEPS.risk={q:"How risky is repayment?",h:"Decides whether the bot mentions an earlier bounced payment and how firmly it asks.",o:[["low","Low risk","Warm reminder · clean repayment history"],["high","High risk","Mentions an earlier bounce once · firmer ask"]]};
 STEPS.oncall={q:"Collect payment on the call?",h:"For a high-risk customer the bot can either rely on auto-debit or help them pay now.",o:[["no","No — rely on auto-debit","Keep-balance reminder only"],["yes","Yes — help them pay now","Payment link on the call"]]};
 STEPS.ptp={q:"Did the customer miss a payment they promised?",h:"A missed promise uses the Missed promise bots; otherwise the Overdue bots.",o:[["yes","Yes — a promise was missed","Missed promise bots"],["no","No earlier promise","Overdue bots"]]};
 STEPS.dpd={q:"How many days overdue?",h:"Days overdue decide the bucket, and with it whether field visits and legal steps can be mentioned.",o:[["1-30","1–30 days","Bucket X — no field visit, no legal"],["31-60","31–60 days","Bucket 2 — field visit"],["61-90","61–90 days","Bucket 3 — field visit + legal"]]};
 TRAIL.nach={yes:"Auto-debit set up",no:"No auto-debit"};TRAIL.oncall={no:"Rely on auto-debit",yes:"Pay on call"};TRAIL.ptp={yes:"Missed promise",no:"No earlier promise"};TRAIL.dpd={"1-30":"1–30 days","31-60":"31–60 days","61-90":"61–90 days"};
})();
"""
R1('window.__pbCfg=function(){return isN()?npaCfg():ecfg()};\n\ndrawReg();','window.__pbCfg=function(){return isN()?npaCfg():ecfg()};\n'+NAMES+'\ndrawReg();')
# setup header: the bot's one name, no repeated "NPA" or internal path
R1("'+nw(v.name)+' · '+nw(S.trail)+'","'+nw(v.row)+'",2)
# preview copy / download only when every detail is filled in
R1('$("doc").addEventListener("click",function(e){var b=e.target.closest(".psec-cp,.psec-dl,.psec-all");if(!b)return;e.preventDefault();e.stopPropagation();',
   '$("doc").addEventListener("click",function(e){var b=e.target.closest(".psec-cp,.psec-dl,.psec-all");if(!b)return;e.preventDefault();e.stopPropagation();\n if(blockers().length){goReview();return}')
R1('(b.length?" — "+b.length+" details left":"")','(b.length?" — "+b.length+" detail"+(b.length>1?"s":"")+" left":"")')
# names typed by the user can't carry template markers into the prompt
R1('function blockers(){if(isN())return npaBlockers();','function blockers(){var bb=blockers0(),TL={entity:"client name",agent:"agent’s name",entity_en:"client name in English",pdesc:"product",appname:"app name",sup:"support number"};\n for(var k in S)if(typeof S[k]==="string"&&/\\{\\{|\\}\\}|\\[\\[|\\]\\]|@\\(\\(|@\\|\\|/.test(S[k])&&(isN()?!/journey|steps|local|alias/.test(k):(k in TL)))bb.unshift([k,"Remove {{ }} or [[ ]] from the "+(isN()?nlabel(k).toLowerCase():TL[k])]);\n return bb}\nfunction blockers0(){if(isN())return npaBlockers();')
# Magic Port and every per-file Copy use exactly the 5 Buckets files
R1('function mpGo(R2){var L=mpBuild(R2,mpBase());','function mpGo(R2){if(blockers().length){goReview();return}var L=mpBuild(R2,mpBase(),PSEC.map(function(p){return psFile(p[0])}));')
R1('if(bt.dataset.cpf)copied(R2.files[bt.dataset.cpf],bt.dataset.cpf);','if(bt.dataset.cpf)copied(psByName(bt.dataset.cpf),bt.dataset.cpf);',2)
R1('function mpBase(){','function psByName(n){var p=PSEC.filter(function(x){return psName(x[0])===n})[0];return p?psFile(p[0]).text:""}\nfunction mpBase(){')
# NPA "What's inside the zip": Copy on each file, like the other bots
R1("""return'<li style="align-items:center"><code>'+esc(f)+'</code><span style="flex:1">'+esc(FD[f]||"Bot file")+'</span></li>'}""",
   """return'<li style="align-items:center"><code>'+esc(f)+'</code><span style="flex:1">'+esc(FD[f]||"Bot file")+'</span><button class="link" data-cpf="'+esc(f)+'" aria-label="Copy '+esc(f)+'">Copy</button></li>'}""")
# section card name = file name
R1('["conversation script","Conversation Script","Conversation_Flow"]','["conversation script","Conversation Flow","Conversation_Flow"]')
# sign-off check tells the truth
R1("""ic("check","ok")+'<span>Sign-offs recorded</span>')""","""ic("check","ok")+'<span>'+(Object.keys(S.signoff||{}).filter(function(k){return S.signoff[k]}).length?"Sign-offs recorded":"No sign-offs needed")+'</span>')""")
# load: own keys only; NPA toast names the client
R1('if(!j||!j.settings||!V[j.variant]||!PB_ENGINE[j.variant])','if(!j||typeof j!=="object"||!j.settings||typeof j.variant!=="string"||!Object.prototype.hasOwnProperty.call(V,j.variant)||!Object.prototype.hasOwnProperty.call(PB_ENGINE,j.variant))')
R1('toast("Loaded the setup for "+(base.entity_en||PLAIN[j.variant]),"check")','toast("Loaded the setup for "+(base.entity_en||base.bank_name||PLAIN[j.variant]),"check")',1)
# NPA: no internal team names after labels; time hint only for a real time
R1("""function team(k){return NTEAM[k]?' <span class="opt">· '+esc(NTEAM[k])+'</span>':""}""","function team(k){return\"\"}")
R1('m=v.match(/^(\\d{1,2}):(\\d{2})$/);if(!m)return esc(nhelp(k));','m=v.match(/^(\\d{1,2}):(\\d{2})$/);if(!m||+m[1]>23||+m[2]>59)return esc(nhelp(k));')
# one spelling: analyser
R1('data-d="analyzer" tabindex="-1">Analyzer</button>','data-d="analyzer" tabindex="-1">Analyser</button>')
out=out.replace('missing details in the bot or the analyzer','missing details in the bot or the analyser').replace('Bot and analyzer are built from the same settings','Bot and analyser are built from the same settings').replace('"the analyzer prompt"','"the analyser prompt"').replace('"the "+(bt.dataset.cp==="bot"?"bot":"analyzer")+" prompt"','"the "+(bt.dataset.cp==="bot"?"bot":"analyser")+" prompt"')
# toast uses the full phone width; section nav shows that it scrolls
out=out.replace('button.wordmark#homeLink{align-items:center}','button.wordmark#homeLink{align-items:center}.toast{width:max-content;max-width:calc(100vw - 32px)}@media(max-width:640px){.secnav,.sec-nav{-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent)}}',1)
# NPA sections use the same names as the other bots where they mean the same thing
for a,b in [('About your company','Basics'),('How customers pay','Payment options'),('What the bot may say','Call behaviour')]:
    out=out.replace('","'+a+'"','","'+b+'"')
# support-number preview: also match the lowercase English reading; short entries wait for the full number
R1('["Bot says (English)",g.map(function(x){return R(x,en)}).join(", ")],','["Bot says (English)",g.map(function(x){return R(x,en)}).join(", ")],["Bot says (English)",g.map(function(x){return R(x,lo)}).join(", ")],')
R1('var C=[["Bot says (Hindi)"','if(d.length<3)return"Keep typing — you’ll see exactly how the bot says the full number.";\n var C=[["Bot says (Hindi)"')
R1('That file isn’t a saved Prompt Builder setup','That file isn’t a saved PromptSmith setup')
# ===== re-test round 2 =====
R1('pdmNN:"No NACH mandate, so the bot helps the customer pay now and suggests registering NACH.",pdmLR:"NACH is registered and the account is low risk. A warm reminder to keep the balance ready.",pdmHR:"NACH is registered and the account is high risk. One concerned mention of the earlier bounce.",pdmHRP:"NACH is registered, high risk, and the bot helps the customer pay now on the call."',
   'pdmNN:"No auto-debit is set up, so the bot helps the customer pay now and suggests setting up auto-debit.",pdmLR:"Auto-debit is set up and the account is low risk. A warm reminder to keep the balance ready.",pdmHR:"Auto-debit is set up and the account is high risk. One concerned mention of the earlier bounce.",pdmHRP:"Auto-debit is set up, the account is high risk, and the bot helps the customer pay now on the call."')
R1('"Auto-debit (NACH)"','"Auto-debit"')
R1('what changed in the bot and the analyzer','what changed in the bot and the analyser')
R1('Used for file names and the analyzer','Used for file names and the analyser')
R1('saved in config.json and APPROVALS.md — never in the prompt.','saved in the PromptSmith Bot-Config file — never in the prompt.')
R1('b[0][1].toLowerCase()','(b[0][1].charAt(0).toLowerCase()+b[0][1].slice(1))')
R1('c+"_"+S.v+" · PromptSmith Bot-Config.json"','mpBase()+" · PromptSmith Bot-Config.json"',4)
# short support numbers: only a reading the prompt quotes counts as a match
R1('C.forEach(function(c){if(!seen[c[0]]&&bot.indexOf(c[1])>-1){seen[c[0]]=1;r.push(c)}});','C.forEach(function(c){var at=bot.indexOf(c[1]);if(!seen[c[0]]&&at>-1&&(d.length>=3||/["“]/.test(bot.charAt(at-1)))){seen[c[0]]=1;r.push(c)}});')
R1('if(d.length<3)return"Keep typing — you’ll see exactly how the bot says the full number.";\n','')
# an app name that already ends in "app" is not said twice; __pbCfg is safe on the home screen
APPFIX=r"""
(function(){Object.keys(PB_ENGINE).forEach(function(id){var E=PB_ENGINE[id],f=E.assemble;if(!f||f._w)return;
 E.assemble=function(c){var R=f.apply(this,arguments),n=String((c&&(c.app_name||c.appname))||"").trim();
  if(R&&n&&/app$/i.test(n)){var rx=new RegExp(n.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+" app\\b","g"),fx=function(t){return typeof t==="string"?t.replace(rx,n):t};
   R.bot=fx(R.bot);R.analyzer=fx(R.analyzer);if(R.files)for(var k in R.files)R.files[k]=fx(R.files[k])}
  return R};E.assemble._w=1})})();
"""
R1('window.__pbCfg=function(){return isN()?npaCfg():ecfg()};','window.__pbCfg=function(){if(!S)return null;return isN()?npaCfg():ecfg()};'+APPFIX)
# long names wrap on the review page; an off-screen drawer never widens the page
out=out.replace('button.wordmark#homeLink{align-items:center}','button.wordmark#homeLink{align-items:center}.frow .t,.frow .t small,.rv-head,.rv-card dd{overflow-wrap:anywhere;min-width:0}html,body{overflow-x:clip}',1)
# ===== re-test round 3 =====
for a,b in [('No prior PTP','No earlier promise'),('Broken PTP','Missed promise'),('› DPD ','› '),('Pre-due › NACH registered','Before due date › Auto-debit set up'),('Pre-due › No mandate','Before due date › No auto-debit'),('Mandate only','Rely on auto-debit')]:
    out=out.replace(a,b)
out=out.replace('Saved in config.json and APPROVALS.md; never written into the prompt','Saved in the PromptSmith Bot-Config file; never written into the prompt')
R1('(b[0][1].charAt(0).toLowerCase()+b[0][1].slice(1))','b[0][1]')
R1('var at=bot.indexOf(c[1]);if(!seen[c[0]]&&at>-1&&(d.length>=3||/["“]/.test(bot.charAt(at-1))))','if(!seen[c[0]]&&(d.length>=3?bot.indexOf(c[1])>-1:(bot.indexOf(\'"\'+c[1])>-1||bot.indexOf("“"+c[1])>-1)))')
out=out.replace('.kv>div{display:grid;grid-template-columns:minmax(140px,40%) 1fr;','.kv>div{display:grid;grid-template-columns:minmax(min(140px,40%),40%) minmax(0,1fr);')
R1('.rv-grid{grid-template-columns:1fr}','.rv-grid{grid-template-columns:minmax(0,1fr)}')
# NPA setup header: no "Set for this call type" lock list
R1("""<ul class="fixed">'+fx.map(function(x){return'<li>'+ic("lock","sm")+'<span>Set for this call type — '+esc(x.charAt(0).toLowerCase()+x.slice(1))+'</span></li>'}).join("")+'</ul>';""","';")
# no lock list on any bot's Starting point card
R1("""<ul class="fixed">'+fx.map(function(x){return'<li>'+ic("lock","sm")+'<span>'+x+'</span></li>'}).join("")+'</ul>';""","';")
# ===== naming: group · label · title · pills (approved 21 Dec 2026) =====
NAMES2=r"""
(function(){
 var T={up4:["Bucket X","1–30 days overdue",["nolever"]],upb2:["Bucket 2","31–60 days overdue",["field-visit"]],upb3:["Bucket 3","61–90 days overdue",["field-visit","legal"]],
  bx:["Bucket X","1–30 days overdue",["nolever"]],b2v2:["Bucket 2","31–60 days overdue",["field-visit"]],b3:["Bucket 3","61–90 days overdue",["field-visit","legal"]],
  pdmLR:["Auto-debit set up","Low risk · keep balance ready",["remind"]],pdmHR:["Auto-debit set up","High risk · keep balance ready",["bounce"]],
  pdmHRP:["Auto-debit set up","High risk · pay now on the call",["pay-link"]],pdmNN:["No auto-debit","Any risk · pay now on the call",["pay-link","nach-pitch"]],
  npa_settlement:["Fixed offer","Settle in one or two payments",["credit"]],npa_waiver:["Negotiable offer","Settle, with one extra discount",["counter"]],
  npa_stabilize:["No offer","Recover overdue EMIs",["field-visit","legal"]],npa_legal:["Notices sent","Follow up on legal notices",["branchpay","legal"]]};
 var G={UP:["Post Due","The EMI is overdue, and the customer never promised a payment date."],BPTP:["Post Due – Broken Promise to Pay","The EMI is overdue, and the customer missed a date they promised."],PDM:["Pre Due","The EMI isn’t due yet. A reminder before the due date."],NPA:["NPA / Settlements","Long-overdue or written-off loans: recover the overdue EMIs, follow up on legal notices, or settle."]};
 var od=dpdLabel;dpdLabel=function(v){return v.eb2||od(v)};
 FAMS.forEach(function(f){if(!G[f.id])return;f.name=G[f.id][0];f.sub=G[f.id][1];FAMDESC[f.id]=G[f.id][1];
  f.ids.forEach(function(id){if(!T[id])return;var v=V[id];v.eb2=T[id][0];PLAIN[id]=T[id][1];v.flags=T[id][2];v.row=f.name;v.name=f.name+" · "+T[id][1]})});
 FAMS.filter(function(f){return f.id==="PDM"})[0].ids=["pdmLR","pdmHR","pdmHRP","pdmNN"];
 FAMS.filter(function(f){return f.id==="NPA"})[0].ids=["npa_stabilize","npa_legal","npa_settlement","npa_waiver"];
 (function(){function fgrp(){var c=[].filter.call(document.querySelectorAll(".rv-card"),function(x){var h=x.querySelector("h2");return h&&h.textContent==="Files"})[0];
  if(!c||c.querySelector(".fgroup"))return;var rows=[].slice.call(c.children).filter(function(r){return r.classList.contains("frow")}),det=[].filter.call(c.children,function(x){return x.tagName==="DETAILS"})[0];
  function f(t){return rows.filter(function(r){var k=r.querySelector("code");return k&&k.textContent===t})[0]}
  var mp=f("Magic Port ZIP"),b5=f("5 Buckets ZIP"),an=f("Post Call Analyser"),cf=f("PromptSmith Bot-Config");if(!mp||!b5||!an)return;
  var g=document.createElement("div");g.className="fgroup";g.setAttribute("role","group");g.setAttribute("aria-label","Files also inside the Magic Port ZIP");
  g.innerHTML='<p class="glbl">These files are also inside the Magic Port ZIP. You can copy or download each one separately.</p>';g.appendChild(b5);g.appendChild(an);
  c.appendChild(mp);if(det)c.appendChild(det);c.appendChild(g);if(cf)c.appendChild(cf)}
  var d0=drawOut;drawOut=function(){var r=d0.apply(this,arguments);fgrp();return r};
  var n0=npaOut;npaOut=function(){var r=n0.apply(this,arguments);fgrp();return r}})();
 /* Markdown tidy for every section of every bot (formatting only, never a word):
    headings start at "##" inside a section (so "# First Message", "# Objective"... wrappers never collide),
    no skipped levels at the top, ALL-CAPS label paragraphs become "##" headings (words kept as they are),
    a blank line around every heading, one blank line between blocks, no trailing spaces. Code fences are left alone. */
 window.psFmt=function(md){var L=String(md).replace(/\r\n?/g,"\n").split("\n"),o=[],fence=null,i,x,m;
   var isCaps=function(s,prev,next){if(prev!==""||next!=="")return false;s=s.trim();if(s.length<4||s.length>110)return false;
     if(!/^[A-Z0-9]/.test(s)||/^\d+[.)]\s/.test(s)||/[,;]$/.test(s))return false;
     var out=s.replace(/\([^()]*\)/g,"");if(/[\u0900-\u0DFF]/.test(out)||/[a-z]/.test(out))return false;
     var lt=out.replace(/[^A-Z]/g,"");return lt.length>=4&&/[A-Z]{3,}/.test(out)};
   for(i=0;i<L.length;i++){x=L[i];
     if(fence){o.push(x);m=x.match(/^ {0,3}(`{3,}|~{3,})[ \t]*$/);if(m&&m[1].charAt(0)===fence)fence=null;continue}
     if(/^ {0,3}(`{3,}|~{3,})/.test(x)){fence=x.trim().charAt(0);o.push(x.replace(/[ \t]+$/,""));continue}
     x=x.replace(/[ \t]+$/,"");
     /* "·" fake bullets -> real "-" bullets; a bare <Word> would be eaten as an HTML tag -> escape it; a stray "." after a table row's last pipe */
     x=x.replace(/^( *)\u00B7 /,"$1- ").replace(/(^|[^\\`])<([A-Za-z][\w-]*)>/g,"$1\\<$2\\>").replace(/^(\|.*\|)[ \t]*\.$/,"$1");
     if(isCaps(x,i?L[i-1].trim():"",i+1<L.length?L[i+1].trim():""))x="\u0000"+x.trim();
     o.push(x)}
   /* shift ATX heading levels so the shallowest is 2 */
   var min=7;fence=null;o.forEach(function(x){if(/^ {0,3}(`{3,}|~{3,})/.test(x)){fence=!fence;return}if(fence)return;var h=x.match(/^(#{1,6})[ \t]/);if(h)min=Math.min(min,h[1].length)});
   if(min===7)min=2;o=o.map(function(x){return x.charAt(0)==="\u0000"?new Array(min+1).join("#")+" "+x.slice(1):x});
   var first=0;fence=null;o.forEach(function(x){if(/^ {0,3}(`{3,}|~{3,})/.test(x)){fence=!fence;return}if(fence||first)return;var h=x.match(/^(#{1,6})[ \t]/);if(h)first=h[1].length});
   var d=first?2-first:0;fence=null;
   o=o.map(function(x){if(/^ {0,3}(`{3,}|~{3,})/.test(x)){fence=!fence;return x}if(fence)return x;var h=x.match(/^(#{1,6})([ \t].*)$/);if(!h)return x;return new Array(Math.max(2,Math.min(6,h[1].length+d))+1).join("#")+h[2]});
   /* a blank line before a top-level "- " list that follows a paragraph line, and after an indented "- " group that a plain indented line follows */
   (function(){var r=[],fz=null;o.forEach(function(x,k){var fl=/^ {0,3}(`{3,}|~{3,})/.test(x),inF=fz;if(fl)fz=!fz;var pv=r.length?r[r.length-1]:"";
     if(!inF&&!fl&&/^(- |\d+[.)] )/.test(x)&&pv!==""&&!/^\s*([-*+]|\d+[.)])\s/.test(pv)&&!/^#{1,6}\s/.test(pv)&&!/^\s/.test(pv))r.push("");
     if(!inF&&!fl&&/^ {1,3}\S/.test(x)&&!/^ {1,3}([-*+]|\d+[.)])\s/.test(x)&&/^ {1,3}- /.test(pv))r.push("");
     r.push(x)});o=r})();
   /* blank line around headings, at most one blank line in a row */
   var r=[];fence=null;o.forEach(function(x,k){var fl=/^ {0,3}(`{3,}|~{3,})/.test(x),inF=fence;if(fl)fence=!fence;
     var h=!inF&&!fl&&/^#{1,6}[ \t]/.test(x);if(h&&r.length&&r[r.length-1]!=="")r.push("");
     if(!inF&&!fl&&x===""&&r.length&&r[r.length-1]==="")return;
     if(!inF&&!fl&&x!==""&&r.length&&/^#{1,6}[ \t]/.test(r[r.length-1])&&!r.__f)r.push("");r.push(x)});
   return r.join("\n").trim()};
 (function(){var p0=psPlain;psPlain=function(k){return psFmt(p0(k))}})();
 /* Copy on the 5 Buckets row: all five sections, each under a top-level "# Heading" (the PromptPort plugin's 2-bucket rules, plus First Message on top) */
 window.psAll=function(){var T=["First Message","Objective","Response Guidelines","Conversation Flow","FAQs"],
   CN=[["firstmessage","welcomemessage","openingmessage","initialmessage"],["objective","objectives"],["responseguidelines","responseguideline"],["conversationscript","conversationflow","callscript"],["faqs","faq","frequentlyaskedquestions"]],
   nn=function(x){return String(x).replace(/\\([\\`*_{}\[\]()#+\-.!])/g,"$1").replace(/[*_`]+/g,"").trim().replace(/^\s*\d+\s*[-_.)\]]*\s*/,"").toLowerCase().replace(/[^a-z0-9]/g,"")},
   isSec=function(t){var n=nn(t);return !!n&&CN.some(function(a){return a.indexOf(n)>=0})},
   inner=function(md){var L=String(md).split("\n"),open=null;for(var i=0;i<L.length;i++){var x=L[i],m;
     if(open){m=x.match(/^ {0,3}(`{3,}|~{3,})[ \t]*$/);if(m&&m[1].charAt(0)===open.c&&m[1].length>=open.l)open=null;continue}
     m=x.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);if(m&&!(m[1].charAt(0)==="`"&&m[2].indexOf("`")!==-1)){open={c:m[1].charAt(0),l:m[1].length};continue}
     m=x.match(/^ {0,3}#(?!#)[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$/);if(!m||!isSec(m[1]))continue;var t=m[1];
     if(/^\\*([-*+>#=]|`{3}|~{3})/.test(t))t="\\"+t;else if(/^\d+\\*[.)]/.test(t))t=t.replace(/^(\d+)/,"$1\\");
     var gap=i>0&&(/\S/.test(L[i-1])||L[i-1]===" ");L[i]=(gap?" \n":"")+t+"\n"+new Array(Math.max(3,Math.min(t.length,80))+1).join("=")}return L.join("\n")},
   out=[];
  PSEC.forEach(function(p,i){var t=String(psFile(p[0]).text||"");if(t.replace(/<!--[\s\S]*?-->/g,"").trim()==="")return;out.push("# "+T[i]+"\n\n"+inner(t.trim()))});
  return out.join("\n\n")+"\n"};
 (function(){var q=document.getElementById("q"),c=document.getElementById("regCount"),x=document.getElementById("qX");
   function fit(){q.style.paddingRight=(c.offsetWidth+(x.hidden?24:52))+"px"}
   q.addEventListener("input",function(){setTimeout(fit,0)});new MutationObserver(fit).observe(c,{childList:true,characterData:true,subtree:true});window.addEventListener("resize",fit);setTimeout(fit,0)})();
 var ORD=["PDM","UP","BPTP","NPA"];FAMS.sort(function(x,y){return ORD.indexOf(x.id)-ORD.indexOf(y.id)});
 STEPS.when.o.forEach(function(o){if(o[0]==="pre"){o[1]="Pre Due"}if(o[0]==="post"){o[1]="Post Due"}if(o[0]==="npa"){o[1]="NPA / Settlements"}});
 TRAIL.when.pre="Pre Due";TRAIL.when.post="Post Due";TRAIL.when.npa="NPA / Settlements";
 STEPS.ptp.h="A missed promise uses the Post Due – Broken Promise to Pay bots; otherwise the Post Due bots.";
 STEPS.ptp.o=[["yes","Yes, a promise was missed","Broken Promise to Pay bots"],["no","No earlier promise","Post Due bots"]];
 TRAIL.ptp={yes:"Broken promise",no:"No earlier promise"};
 TR0={up4:"Post Due › No earlier promise › 1–30 days",upb2:"Post Due › No earlier promise › 31–60 days",upb3:"Post Due › No earlier promise › 61–90 days",bx:"Post Due › Broken promise › 1–30 days",b2v2:"Post Due › Broken promise › 31–60 days",b3:"Post Due › Broken promise › 61–90 days",
  pdmNN:"Pre Due › No auto-debit",pdmLR:"Pre Due › Auto-debit set up › Low risk",pdmHR:"Pre Due › Auto-debit set up › High risk › Rely on auto-debit",pdmHRP:"Pre Due › Auto-debit set up › High risk › Pay on call",
  npa_settlement:"NPA / Settlements › Fixed offer",npa_waiver:"NPA / Settlements › Negotiable offer",npa_stabilize:"NPA / Settlements › No offer › No notices",npa_legal:"NPA / Settlements › No offer › Notices sent"};
 TRAIL.npa_offer={fixed:"Fixed offer",nego:"Negotiable offer",none:"No offer"};TRAIL.npa_legal={yes:"Notices sent",no:"No notices"};
 FLAGW.nolever="No field visit or legal";FLAGW.remind="Reminder only";FLAGW.bounce="Mentions earlier bounce";FLAGW["pay-link"]="Payment link";FLAGW["nach-pitch"]="Auto-debit sign-up";FLAGW.credit="Credit-report option";FLAGW.counter="Counter-offers to your team";FLAGW.branchpay="Branch payment";FLAGW["field-visit"]="Field visit";FLAGW.legal="Legal notice";
})();
"""
i=out.rindex('\ndrawReg();\n})();'); out=out[:i]+'\n'+NAMES2+out[i:]
R1("""<span class="vc-team">'+nw(v.row)+'</span>""","")
R1('return [c,(typeof PLAIN!=="undefined"&&PLAIN[S.v])||v.name].filter(Boolean).join(" · ")','return [c,String(v.name||"").replace(/\\s*\\/\\s*/g," – ")].filter(Boolean).join(" · ")')
R1("""<p class="lead" style="margin-top:4px">'+nw(PLAIN[S.v])+' for ""","""<p class="lead" style="margin-top:4px">'+nw(V[S.v].name)+' for """,2)
# ===== align: last settings card ends level with the preview =====
out=out.replace('</style>','#form > .fsec:last-child{margin-bottom:0}\n.kv dt,.kv dd{min-width:0;overflow-wrap:anywhere}\n.fgroup{margin:4px 0 8px 22px;padding-left:18px;border-left:2px solid var(--line)}.fgroup .glbl{font-size:12px;color:var(--ink-3);margin:10px 0 2px}.rv-card>details.inner+.fgroup{margin-top:10px}.fgroup>.frow:last-of-type{border-bottom:0}@media(max-width:480px){.fgroup{margin-left:8px;padding-left:12px}}\n@media(min-width:981px){.rv-grid>div:last-child{align-self:start;position:sticky;top:76px;bottom:auto;max-height:none;overflow:visible}}\n</style>',1)
# ===== Bot-Config: same "Download" action as the other files =====
R1("""data-dl="json">'+ic("download","sm")+'Save</button>""","""data-dl="json" aria-label="Download PromptSmith Bot-Config">'+ic("download","sm")+'Download</button>""",2)
R1('PromptSmith Bot-Config.json");toast("Settings saved","check")','PromptSmith Bot-Config.json");toast("Downloaded "+mpBase()+" · PromptSmith Bot-Config.json","check")',2)
# ===== 5 Buckets Copy: all five sections under # headings =====
R1('if(bt.dataset.cp)copied(bt.dataset.cp==="bot"?R2.bot:R2.analyzer,"the "+(bt.dataset.cp==="bot"?"bot":"analyser")+" prompt");','if(bt.dataset.cp)copied(bt.dataset.cp==="bot"?psAll():R2.analyzer,bt.dataset.cp==="bot"?"all 5 sections, with headings":"the analyser prompt");')
R1('if(bt.dataset.cp==="bot")copied(R2.bot,"the bot prompt");','if(bt.dataset.cp==="bot")copied(psAll(),"all 5 sections, with headings");')
# ===== no lone "Your bots" crumb on the home page =====
R1('$("crumbs").innerHTML=it.map(','$("crumbs").innerHTML=!it.length?"":it.map(')
R1('var it=[["Your bots","home"]];','var it=[];')
# ===== GUARD: the 5 Buckets Copy must give all five sections under # headings (plugin 2-bucket rules + First Message on top).
# Every bot, including bots added later, goes through psAll(). The build stops if any Copy path copies the raw bot text again.
import re as _re
assert out.count('window.psAll=function')==1, 'psAll() must be defined exactly once'
assert out.count('window.psFmt=function')==1 and 'psPlain=function(k){return psFmt(p0(k))}' in out, 'every section must go through psFmt() (Markdown tidy)'
assert not _re.search(r'copied\([^;]{0,80}R2\.bot', out), 'a Copy button copies the raw bot text (R2.bot); route it through psAll()'
assert len(_re.findall(r'dataset\.cp', out))>=1 and out.count('psAll()')>=2, 'the 5 Buckets Copy is not wired to psAll()'
# Home: no visible "Your voice bots" title or intro line (a hidden heading stays for screen readers and the skip link); no "Live" tag on bot cards
R1('<h1 class="h1" id="homeH" tabindex="-1">Your voice bots</h1>\n      <p class="lead">Every live bot, grouped by the kind of call it makes. Open one to set it up for a client, or answer a few questions to find the right starting point.</p>','<h1 class="h1 vh" id="homeH" tabindex="-1">Voice bots</h1>')
R1('<span class="live"><i aria-hidden="true"></i>Live</span>','')
R1('Object.keys(V).length+" live bots"','Object.keys(V).length+" bots"')
# Home: one row — search and count on the left, Load / Start a new bot on the right, same height
R1('<div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn quiet" id="ldBtn"></button><button class="btn" id="nbBtn"></button></div>','')
# the bot count sits inside the search box, left of the clear button; typed text stops before it
R1('aria-label="Clear the search" hidden></button></div>','aria-label="Clear the search" hidden></button><span class="count q-count" id="regCount" aria-live="polite"></span></div>')
R1('<span class="count" id="regCount" aria-live="polite"></span>','<div class="tb-actions"><button class="btn quiet" id="ldBtn"></button><button class="btn" id="nbBtn"></button></div>')
R1('This is the live bot that matches your answers.','This is the bot that matches your answers.')
out=out.replace('.home-head .t{flex:1;min-width:280px}','.home-head .t{flex:1;min-width:280px}\n#v-home .home-head .t{display:contents}',1)
out=out.replace('#v-home .home-head .t{display:contents}','#v-home .home-head .t{display:contents}\n#v-home .home-head{margin:0}\n.tb-actions{display:flex;gap:10px;flex-wrap:wrap;margin-left:auto}.tb-actions .btn{height:42px}\n@media(max-width:760px){.tb-actions{margin-left:0;width:100%}.tb-actions .btn{flex:1 1 160px;justify-content:center}}',1)
assert '.tb-actions{' in out
out=out.replace('.search .q-clear .ic{position:static}','.search .q-clear .ic{position:static}\n.search .q-count{position:absolute;right:14px;top:0;height:42px;display:flex;align-items:center;font-size:13px;color:var(--ink-3);pointer-events:none;white-space:nowrap}\n.search:has(#qX:not([hidden])) .q-count{right:42px}',1)
assert '.q-count{' in out
out=out.replace('.live{display:inline-flex;align-items:center;gap:6px;color:var(--ink-3);font-size:13px}\n.live i{width:8px;height:8px;border-radius:50%;background:var(--success)}\n','',1)
# Magic Port: list the README the zip now carries
_li='<code>magicport.json</code><span style="flex:1">Variables, post-call analysis prompt and keys, language</span></li>'
assert out.count(_li)>=1
out=out.replace(_li,_li+'<li style="align-items:center"><code>README-magicport.txt</code><span style="flex:1">What the file is and how to import it</span></li>')
# Review page: analyser word count, counted exactly as the voice panel counts it
# (text.trim().split(/\s+/).filter(Boolean).length; the panel limit is 5000 words).
_WC='window.psWC=function(t){return String(t==null?"":t).trim().split(/\\s+/).filter(Boolean).length};\nwindow.psWCspan=function(t){var n=psWC(t);return \'<span class="wc\'+(n>5000?" over":"")+\'">\'+n.toLocaleString("en-IN")+" words</span>"};\nwindow.psWCchk=function(t){return psWC(t)>5000?\'<li class="wcwarn">\'+ic("alert","att")+\'<span>Post Call Analyser is over the 5,000-word analysis limit on the voice panel. Shorten it before pasting.</span></li>\':""};\n'
_a='window.psFmt=function'
assert out.count(_a)==1
out=out.replace(_a,_WC+_a,1)
for _f in ['frow("file","Post Call Analyser",anN,two("analyzer",anN))','frow("file","Post Call Analyser","Post Call Analyser.md",two("analyzer","Post Call Analyser.md"))']:
    assert out.count(_f)==1,_f
    out=out.replace(_f,_f+'.replace("<code>Post Call Analyser</code>",\'<span class="anhead"><code>Post Call Analyser</code>\'+psWCspan(R.analyzer)+"</span>")',1)
assert out.count('<ul class="checks">')==2
out=out.replace('<ul class="checks">','<ul class="checks">\'+psWCchk(R.analyzer)+\'')
_c='#v-home .home-head .t{display:contents}'
assert out.count(_c)==1
out=out.replace(_c,_c+'\n.anhead{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}.anhead .wc{font-size:13px;color:var(--ink-3);white-space:nowrap}.anhead .wc.over{color:var(--danger);font-weight:600}.checks li.wcwarn,.checks li.wcwarn svg{color:var(--danger)}',1)
assert out.count('psWCspan(R.analyzer)')==2 and out.count('psWCchk(R.analyzer)')==2
# ===== live preview header: one row, Bot/Analyser toggle left, "N custom variables · N tools" right (all bots) =====
R1('$("stat").innerHTML=isN()?npaStat(r):"<b>"+r.kept.length+"</b> part"+(r.kept.length===1?"":"s")+" included · <b>"+r.rem+"</b> left out"','$("stat").innerHTML=pvStat()')
R1('function npaStat(r){','function pvStat(){var dd=document.getElementById("pvDl");if(dd&&!dd.dataset.i){dd.insertAdjacentHTML("afterbegin",ic("download"));dd.dataset.i="1"}var cc=document.getElementById("pvCp");if(cc&&!cc.dataset.i){cc.insertAdjacentHTML("afterbegin",ic("copy"));cc.dataset.i="1"}if(doc!=="bot"){var w=0;try{w=psWC(asm().analyzer)}catch(e){}return "<b>"+w.toLocaleString("en-IN")+"</b> Words"}var R={},t="";try{R=asm()||{};t=R.bot||""}catch(e){}var nv=isN()?(R.runtime_vars||[]).length:(t.match(/@\\{\\{[a-z_.]+\\}\\}/g)||[]).filter(function(x,i,a){return a.indexOf(x)===i}).length,nt=(t.match(/@\\|\\|[a-z_]+\\|\\|/g)||[]).filter(function(x,i,a){return a.indexOf(x)===i}).length;return "<b>"+nv+"</b> Variable"+(nv===1?"":"s")+" · <b>"+nt+"</b> Tool"+(nt===1?"":"s")}\nfunction npaStat(r){')
out=out.replace('</style>','#pv #pvH,#pv #pvHide,#pv #last,#pv .psec-bar>span{display:none}\n#pv .pv-h{justify-content:space-between;margin-bottom:8px}#pv #pvDl{margin-left:auto;flex:none}@media(max-width:520px){#pv .zipx{display:none}#pv .pv-h{gap:8px}}#pv .pv-h .pv-close{margin-left:8px}\n#pv .pv-cap{margin:0 0 12px;font-size:13px;line-height:20px;color:var(--ink-3)}#pv .pv-cap b{color:var(--ink-2)}\n#pv .pv-bar{display:none}#pv #doc .psec-bar{display:none}\n#pv #pvCp{display:none;margin-left:auto;flex:none}#pv:has(#tab-an[aria-selected=\"true\"]) #pvDl{display:none}#pv:has(#tab-an[aria-selected=\"true\"]) #pvCp{display:inline-flex}\n</style>',1)
R1('<div class="pv-bar"><span class="stat" id="stat"></span>','<div class="pv-cap"><span class="stat" id="stat"></span></div><div class="pv-bar">')
R1('<button class="icon-btn pv-hide" id="pvHide"','<button type="button" class="btn quiet" id="pvCp" title="Copy the Post Call Analyser"><span>Copy</span></button><button type="button" class="btn quiet" id="pvDl" title="Download all five sections as Markdown files in one ZIP" onclick="var b=document.querySelector(&quot;#doc .psec-all&quot;);if(b)b.click()"><span>Download all<span class="zipx"> (.zip)</span></span></button><button class="icon-btn pv-hide" id="pvHide"')
# ===== Analyser tab matches the Bot tab: one card with copy/download, header Copy button, word-count caption =====
R1('function sectionize(){var d=$("doc");d.classList.remove("sectioned");if(doc!=="bot")return;',
 'function anCard(d){var kids=[].slice.call(d.childNodes);if(!kids.length)return;d.textContent="";d.classList.add("sectioned");'
 'var det=document.createElement("details"),sm=document.createElement("summary"),b=document.createElement("div");det.className="psec psec-an";det.open=true;'
 'sm.innerHTML=\'<span class="psec-t">Post Call Analyser</span>\'+ic("right","psec-chev")+\'<button type="button" class="psec-cp" data-anc="1" aria-label="Copy Post Call Analyser" title="Copy Post Call Analyser">\'+ic("copy")+\'</button><button type="button" class="psec-dl" data-and="1" aria-label="Download Post Call Analyser as Markdown" title="Download Post Call Analyser.md">\'+ic("download")+\'</button>\';'
 'b.className="psec-b";kids.forEach(function(n){b.appendChild(n)});det.appendChild(sm);det.appendChild(b);d.appendChild(det)}\n'
 'function anCopy(){if(blockers().length){goReview();return}var t=asm().analyzer||"";var ok=function(){toast("Copied the analyser prompt","check")};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,function(){var a=document.createElement("textarea");a.value=t;document.body.appendChild(a);a.select();document.execCommand("copy");a.remove();ok()});else{var a=document.createElement("textarea");a.value=t;document.body.appendChild(a);a.select();document.execCommand("copy");a.remove();ok()}}\n'
 'function anSave(){if(blockers().length){goReview();return}saveBlob(new Blob([asm().analyzer||""],{type:"text/markdown;charset=utf-8"}),"Post Call Analyser.md");toast("Downloaded Post Call Analyser.md","check")}\n'
 'document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest("[data-anc],[data-and],#pvCp");if(!b)return;e.preventDefault();e.stopPropagation();if(b.dataset.and)anSave();else anCopy()},true);\n'
 'function sectionize(){var d=$("doc");d.classList.remove("sectioned");if(doc!=="bot"){anCard(d);return}')
# ===== Review > Files: "Analyser Variables" row (post-call analysis keys, PromptPort keys-export format) =====
R1('g.appendChild(b5);g.appendChild(an);',
 'g.appendChild(b5);g.appendChild(an);try{var pkn=pkKeys(asm()).length;if(pkn){var pr=document.createElement("div");pr.innerHTML=frow("file","Analyser Variables","post-call-analysis-keys.json",\'<span style="display:flex;gap:8px;flex:none"><button class="btn quiet sm" data-pkc="1" aria-label="Copy post-call-analysis-keys.json">\'+ic("copy","sm")+\'Copy</button><button class="btn quiet sm" data-pkd="1" aria-label="Download the analyser variables as a ZIP">\'+ic("download","sm")+\'Download</button></span>\').replace("<code>Analyser Variables</code>",\'<span class="anhead"><code>Analyser Variables</code><span class="wc">\'+pkn+" keys</span></span>");g.appendChild(pr.firstChild)}}catch(e){}')
R1('window.psWC=function(t){',
 'window.pkKeys=function(R){R=R||{};var F=R.files||{},pk=F["post-call-analysis-keys.json"],out=[],seen={},schema={};'
 'mpSchema(R.analyzer).forEach(function(k){schema[k.name]=mpType(k.raw)});'
 'var ok=function(n){return typeof n==="string"&&/^[A-Za-z_]\\w*$/.test(n)&&!/^tokens?$/.test(n)};'
 'var norm=function(t){t=String(t||"String");return /^date/i.test(t)?"String":/^(array|list)/i.test(t)?"Array":/^(number|int|integer|float)/i.test(t)?"Number":/^bool/i.test(t)?"Boolean":"String"};'
 'if(pk){try{(JSON.parse(pk).keys||[]).forEach(function(k){if(k&&ok(k.name)&&!seen[k.name]){seen[k.name]=1;var t=norm(k.type);if(t==="String"&&schema[k.name])t=schema[k.name];var o={name:k.name,type:t,required:k.required!==false};if(k.default!=null&&String(k.default)!=="")o.default=String(k.default);out.push(o)}})}catch(e){out=[]}}'
 'if(!out.length)Object.keys(schema).forEach(function(n){out.push({name:n,type:schema[n],required:true})});return out};\n'
 'window.pkJSON=function(R){return JSON.stringify({format:"promptport/post-call-analysis-keys",version:1,exportedAt:new Date().toISOString(),source:{dashboard:"promptsmith",bot:String(mpBase()||"")},keys:pkKeys(R)},null,2)+"\\n"};\n'
 'document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest("[data-pkc],[data-pkd]");if(!b)return;e.preventDefault();e.stopPropagation();if(blockers().length){goReview();return}var R=asm(),t=pkJSON(R);'
 'if(b.dataset.pkd){var zn=psBase(mpBase())+" - post-call analysis keys.zip";saveBlob(psZip([{name:"post-call-analysis-keys.json",text:t}]),zn);toast("Downloaded "+zn,"check");return}'
 'var ok=function(){toast("Copied the analyser variables","check")};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,ok);else ok()},true);\n'
 'window.psWC=function(t){')
# ===== Sign-off removed from the Pre-due / Post-due / Broken Promise bots (it never touched the prompt) =====
R1('function signs(){if(isN())return[];','function signs(){return[];')
R1("if(opt.review&&on&&S.signoff[k])h+=","if(false)h+=")
R1("if(opt.review&&on&&!S.signoff[k])h+=","if(false)h+=")
R1("if(opt.review&&on){var g=S.signoff[k];","if(false){var g=S.signoff[k];")
R1('function openSign(k){','function openSign(k){return;')
R1('if(sg==="signoff")h+=!on?','if(false)h+=!on?')
R1('if(sg==="signoff"&&on)h+=g?','if(false)h+=g?')
R1('Optional extras for this call type. Sign-off add-ons stay out of the build until you add the compliance approval reference; review add-ons work at once, but have the wording read before go-live.','Optional extras for this call type. Each works as soon as it is on; for those marked Needs review, have the wording read before go-live.')
# every time picker stacks "from" above "until": two side by side leave the hour boxes too narrow to read
out=out.replace('</style>','.fields:has([data-ntp]),.fields:has([data-hm]){grid-template-columns:minmax(0,1fr)}\n</style>',1)
R1("if(opt.review&&!on)h+='<span class=\"badge neutral\">Needs sign-off</span>';","")
# ===== Full regression test, 2026-12-23 =====
# the client name is text, never page code, and never breaks a file name
R1('"PromptSmith Bot-Config",mpBase()+" · PromptSmith Bot-Config.json"','"PromptSmith Bot-Config",esc(psBase(mpBase()))+" · PromptSmith Bot-Config.json"',2)
R1('mpBase()+" · PromptSmith Bot-Config.json");toast("Downloaded "+mpBase()+"','psBase(mpBase())+" · PromptSmith Bot-Config.json");toast("Downloaded "+psBase(mpBase())+"',2)
# the pre-due bot without auto-debit has no balance reminder, so its four switches changed nothing
R1('b+=\'<div class="group">\'+((v.scoped.indexOf("hr")>=0)?"":sw("hr"','var nob=S.nach===false;b+=\'<div class="group">\'+((nob||v.scoped.indexOf("hr")>=0)?"":sw("hr"')
R1('<h3>Balance reminder details</h3>\'+sw("weekend"','<h3>\'+(nob?"More details":"Balance reminder details")+\'</h3>\'+(nob?"":sw("weekend"')
R1('{review:"Compliance"})+\n    sw("vehicle","Vehicle or secured loan"','{review:"Compliance"}))+\n    sw("vehicle","Vehicle or secured loan"')
R1('pb.push(["Weekend note",onoff(S.weekend)],["Bank branch / last 4 digits",onoff(S.bankbr)+" / "+onoff(S.last4)],','if(S.nach!==false)pb.push(["Weekend note",onoff(S.weekend)],["Bank branch / last 4 digits",onoff(S.bankbr)+" / "+onoff(S.last4)]);pb.push(')
# the number preview shows the words that are in this bot's prompt
R1('try{hi=D.spoken_digits_hi_groups(v);en=D.spoken_digits_en_groups(v)}catch(e){}','try{hi=D.spoken_digits_hi_groups(v);en=D.spoken_digits_en_groups(v);if(narch()!=="stabilize"){var t0=v.trim();if(/^\\d{7,}$/.test(t0)){var g0=[t0.slice(0,4)],i0=4;for(;i0<t0.length;i0+=3)g0.push(t0.slice(i0,i0+3));if(g0[g0.length-1].length===1){var z0=g0.pop();g0[g0.length-1]+=z0}t0=g0.join(" ")}hi=t0.split(/[\\s\\-\\/,.]+/).map(function(x){return D.spoken_digits_hi_groups(x).replace(/[,।]/g,"")}).filter(Boolean).join(", ");en=v.trim().split(/[\\s\\-\\/,.]+/).map(function(x){return x.replace(/\\D/g,"").split("").map(function(c){return ["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine"][+c]}).join(" ")}).filter(Boolean).join(", ")}}catch(e){}')
R1('  case"call_window":return','  case"phone":return(f==="helpline_number"?"Helpline":"Customer-care")+" number: enter the full number, using digits only.";\n  case"percent":return lab+": enter a percentage from 1 to 100.";\n  case"call_order":return"Calls allowed until: pick a time after the start time.";\n  case"call_window":return')
# ----- second round (independent recheck)
R1('return (b||"Bot")+" (Magic Port).zip"','b=b.replace(/[\\u0000-\\u001f\\u007f]/g," ").replace(/^[.\\s]+/,"");return (b||"Bot")+" (Magic Port).zip"')
R1('On: the bot reads the vehicle number character by character in the opening, FAQ and privacy check.','On: if the customer asks which vehicle, the bot reads the vehicle number character by character, only after identity is confirmed.')
R1('var pb=[["High risk",onoff(S.hr)]];','var pb=S.nach===false?[]:[["High risk",onoff(S.hr)]];')
R1(' NSECS.forEach(function(s){var rows=[];',' (narch()==="stabilize"?NSECS_STAB:NSECS).forEach(function(s){var rows=[];')
R1('function nvis(k){if(/_approval$/.test(k))return false;','function nvis(k){if(/_approval$/.test(k)||(k==="loan_digits_source"&&narch()==="legal"))return false;')
out=out.replace('</style>','.fields>.field:has(#f_toll_free),.fields>.field:has(#f_helpline_number){grid-column:1/-1}\n</style>',1)
# the end time says so under its own box when it is not after the start time
R1('return "The bot will say: <b>"+hHi(v)+"</b> · "+esc(en)}','var st={call_window_end:"call_window_start",branch_close:"branch_open",stab_branch_close:"stab_branch_open"}[k];if(st&&tMin(v)<=tMin(String(S[st]||ndef(st).default||"")))return \'<span style="color:var(--danger)">Pick a time after the start time.</span>\';return "The bot will say: <b>"+hHi(v)+"</b> · "+esc(en)}')
R1('var hp=$(nhid(k));if(hp)hp.innerHTML=nTimeHelp(k)}','["call_window_end","branch_close","stab_branch_close",k].forEach(function(q){var hp=$(nhid(q));if(hp&&$("f_"+q+"m"))hp.innerHTML=nTimeHelp(q)})}')
# a hand-edited setup file with a choice this form does not have falls back to the default
R1('  if(V[j.variant].scope)for(var s2 in','  var OKV={pm:V[j.variant].fam==="PDM"?["none","any"]:["none","emi","any"],lc:["SMS","WhatsApp","BOTH"]};for(var k3 in OKV)if(k3 in base&&OKV[k3].indexOf(base[k3])<0)base[k3]=fresh(j.variant)[k3];if("ceil" in base&&!/^[1-3]$/.test(String(base.ceil)))base.ceil=fresh(j.variant).ceil;if(V[j.variant].fam==="NPA")for(var k4 in base){var d4=NSCH.fields[k4];if(d4&&d4.type==="select"&&d4.options&&!d4.options.some(function(o){return String(o.value)===String(base[k4])}))base[k4]=fresh(j.variant)[k4]}\n  if(V[j.variant].scope)for(var s2 in')
# third round: a Pre Due amount is one EMI, so "At least one EMI" is the full amount; the client's own headings never open a section on screen
R1('if(pay)b+=seg("pm","Part payments","Any amount is review-gated.",[["none","Full amount only"],["emi","At least one EMI"],["any","Any amount"]]);','if(pay)b+=seg("pm","Part payments","Any amount is review-gated.",[["none","Full amount only"],["any","Any amount"]]);')
R1('function psKey(h){return psKeyText(h.textContent)}','function psKey(h){return h.querySelector("i.sub")?null:psKeyText(h.textContent)}')
R1('#{1,6} (.*)$\\n?/gm,"$1<h3>$2</h3>")','(#{1,6}) (.*)$\\n?/gm,function(_,p,h,t){return p+"<h3>"+(h.length>2?\'<i class="sub"></i>\':"")+t+"</h3>"})')
R1('.replace(/^#{1,6} (.*)$\\n?/gm,"<h3>$1</h3>")','.replace(/^(#{1,6}) (.*)$\\n?/gm,function(_,h,t){return"<h3>"+(h.length>2?\'<i class="sub"></i>\':"")+t+"</h3>"})')
# fourth round: a damaged setup file says so, and every choice in it is checked; no review step exists for "Any amount"
R1('||!j.settings||typeof j.variant','||!j.settings||typeof j.settings!=="object"||Array.isArray(j.settings)||typeof j.variant')
R1('lc:["SMS","WhatsApp","BOTH"]};','lc:["SMS","WhatsApp","BOTH"],accept:["on","off"],journey:["default","custom"],namevar:["callee_name","customer_name"]};')
out=out.replace('seg("pm","Part payments","Any amount is review-gated.",','seg("pm","Part payments","",')
# ===== Translate and Settings (app/translate): two more pages inside the same app function =====
TRD=REPO/'app/translate'; trf=lambda n:(TRD/n).read_text(encoding='utf-8')
assert '</script' not in ''.join(trf('vendor/'+n) for n in ('turndown.js','turndown-plugin-gfm.js','extract.js','unzip.js','marked.min.js')).lower()
i=out.rindex('</style>\n</head>'); out=out[:i]+trf('tr.css')+out[i:]
R1('</main>\n\n<div class="scrim"',trf('tr.html')+'</main>\n\n<div class="scrim"')
R1('    <button class="icon-btn" id="themeBtn" aria-label="Switch theme"></button>\n','')
R1('var b=$("themeBtn");b.innerHTML=ic(theme==="dark"?"sun":"moon");b.setAttribute("aria-label","Switch to "+(theme==="dark"?"light":"dark")+" theme");b.title=b.getAttribute("aria-label");','')
R1('$("themeBtn").onclick=function(){theme=theme==="dark"?"light":"dark";try{localStorage.setItem(THEME_KEY,theme)}catch(e){}applyTheme()};','function setTheme(t){theme=t==="dark"?"dark":"light";try{localStorage.setItem(THEME_KEY,theme)}catch(e){}applyTheme()}\nvar trShow=null;')
R1('["home","nb","cfg"].forEach(function(x){$("v-"+x)','["home","nb","cfg","tr","set"].forEach(function(x){$("v-"+x)')
R1('closeDrawer(true);crumbs();window.scrollTo({top:0,behavior:"instant"})}','closeDrawer(true);crumbs();if(trShow)trShow(v);window.scrollTo({top:0,behavior:"instant"})}')
R1('var it=[];\n if(view==="nb")','var it=[];\n if(view==="tr")it.push(["Translate"]);if(view==="set")it.push(["Settings"]);\n if(view==="nb")')
R1('var h=view==="home"?$("homeH"):','var h=view==="tr"?$("trH"):view==="set"?$("setT"):view==="home"?$("homeH"):')
_vend='\n'.join('<script>\n'+trf('vendor/'+n)+'\n</script>' for n in ('turndown.js','turndown-plugin-gfm.js','extract.js','unzip.js','marked.min.js'))
_app='\n'.join(trf(n) for n in ('lexicon.js','lang-data.js','facts.js','engine.js','guide.js','api.js','rich.js','md.js'))+'\n'+trf('page.js').replace('/*RT*/',trf('rt.js'))
i=out.rindex('\ndrawReg();\n})();'); j=out.rindex('<script>',0,i)
out=out[:j]+_vend+'\n'+out[j:i]+'\n'+_app+out[i:]
# lender names in the source builders' internal notes stay out of the public page
for _a,_b in (("First Wave Bank","another lender"),("Muthoot MREF","sample setup")): out=out.replace(_a,_b)
assert not re.search(r"Muthoot|First Wave",out),"a lender name is still in the page"
assert not re.search("ri"+"ngg",out,re.I),"a dialler name is in the page"
pathlib.Path(str(REPO/'dist/index.html')).write_text(out,encoding='utf-8')
print(len(out))
