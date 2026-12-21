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
out=out.replace('<title>Rezolv · Prompt builder</title>','<title>Promptsmith</title>').replace('<b>Rezolv</b> <span>Prompt builder</span>',LOGO.replace('<svg ','<svg class="ps-logo" aria-hidden="true" width="28" height="28" ',1)+'<b>Promptsmith</b>').replace('<title>Promptsmith</title>','<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,'+__import__('urllib.parse').parse.quote(LOGO)+'">\n<title>Promptsmith</title>')
out=out.replace('</style>','button.wordmark#homeLink{align-items:center}.wordmark .ps-logo{display:block;flex:none}</style>',1)
pathlib.Path(str(REPO/'dist/index.html')).write_text(out,encoding='utf-8')
print(len(out))
