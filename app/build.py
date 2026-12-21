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
app=pathlib.Path(str(REPO/'app/app.js')).read_text(encoding='utf-8')
npa=pathlib.Path(str(REPO/'app/npa_app.js')).read_text(encoding='utf-8')
app=rep(app,'\ndrawReg();\n})();','\n'+npa+'\ndrawReg();\n})();')
LOGO=open(str(REPO/'assets/logo.svg'),encoding='utf-8').read().strip()
out=head+'\n'+js+'<script>\n'+app+'\n</script>\n</body>\n</html>\n'
out=out.replace('<title>Rezolv · Prompt builder</title>','<title>PromptSmith</title>').replace('<b>Rezolv</b> <span>Prompt builder</span>',LOGO.replace('<svg ','<svg class="ps-logo" aria-hidden="true" width="28" height="28" ',1)+'<b>PromptSmith</b>').replace('<title>PromptSmith</title>','<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,'+__import__('urllib.parse').parse.quote(LOGO)+'">\n<title>PromptSmith</title>')
out=out.replace('</style>','button.wordmark#homeLink{align-items:center}.frow code{font-family:inherit;font-weight:600;font-size:15px}@media(min-width:981px){.rv-grid>div:last-child{position:sticky;top:76px;max-height:calc(100vh - 92px);overflow-y:auto;overscroll-behavior:contain}}@media(max-width:480px){div.frow{flex-wrap:wrap}div.frow>div.t{flex:1 0 calc(100% - 48px)}.frow>:not(.fi):not(.t){margin-left:48px}}.sup-pv{display:grid;grid-template-columns:max-content 1fr;gap:4px 14px;margin-top:2px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-md);padding:10px 12px;color:var(--ink)}.sup-h{grid-column:1/-1;font-size:12px;color:var(--ink-2)}.sup-k{color:var(--ink-2)}.sup-v{font-weight:600;overflow-wrap:anywhere}@media(max-width:480px){.sup-pv{grid-template-columns:1fr;gap:2px}.sup-v{margin-bottom:6px}}select:not([multiple]):not(#_){-webkit-appearance:none;appearance:none;padding-right:38px;background-image:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'12\' height=\'12\' viewBox=\'0 0 12 12\'%3E%3Cpath d=\'M2.5 4.5 6 8l3.5-3.5\' fill=\'none\' stroke=\'%23454e4a\' stroke-width=\'1.6\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 14px center;background-size:12px}[data-theme=dark] select:not([multiple]):not(#_){background-image:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'12\' height=\'12\' viewBox=\'0 0 12 12\'%3E%3Cpath d=\'M2.5 4.5 6 8l3.5-3.5\' fill=\'none\' stroke=\'%23c3cbc6\' stroke-width=\'1.6\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E")}.hm{display:flex;gap:8px}.hm select{flex:1;min-width:0}.hm{align-items:stretch}.hm .hm-ap{flex:none;margin:0;height:42px;box-sizing:border-box;padding:4px;gap:2px;align-items:stretch;flex-wrap:nowrap}.hm .hm-ap label{display:flex;margin:0}.hm .hm-ap span{display:flex;align-items:center;justify-content:center;padding:0 12px;height:auto;min-height:0;flex:1;border-radius:6px}@media(max-width:480px){.hm .hm-ap.seg{display:flex;grid-template-columns:none;width:auto}.hm .hm-ap span{justify-content:center;padding:0 10px}}.wordmark .ps-logo{display:block;flex:none}</style>',1)
# file-row names (Review & build)
for a,b,n in [
 ('frow("zip","5 buckets ZIP",','frow("zip","5 Buckets ZIP",',1),
 ('anN="Bucket 6.md";','anN="Post Call Analyser.md";',1),
 ('frow("file",anN,"The analyzer prompt",','frow("file","Post Call Analyser",anN,',1),
 ('.replace(/\\s+/g,"_")+"_ringg.zip"}','.replace(/\\s+/g," ")+" · Magic Port.zip"}',1),
 ('frow("zip",zipName(),fnames.length+" files, ready to load into Ringg",','frow("zip","Magic Port ZIP",zipName(),',1),
 ('frow("zip",R.zipName,fn.length+" files in one folder, ready to load into Ringg",','frow("zip","Magic Port ZIP",R.zipName,',1),
 ('esc(FD[f]||"Ringg")','esc(FD[f]||"Bot file")',1),
 ('esc(FDESC[f]||"Ringg")','esc(FDESC[f]||"Bot file")',1),
 ('frow("save",c+"_"+S.v+"_setup.json","Your settings, to reload this build later",','frow("save","PromptSmith Bot-Config",c+"_"+S.v+" · PromptSmith Bot-Config.json",',2),
 ('c+"_"+S.v+"_setup.json");toast("Settings saved"','c+"_"+S.v+" · PromptSmith Bot-Config.json");toast("Settings saved"',2),
]:
    assert out.count(a)==n,(a,out.count(a)); out=out.replace(a,b)
out=out.replace('Ready to build','Ready to download')
pathlib.Path(str(REPO/'dist/index.html')).write_text(out,encoding='utf-8')
print(len(out))
