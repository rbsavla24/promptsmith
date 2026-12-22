"""Second round of engine fixes (independent test, 21 Dec 2026). Runs after apply_fixes.py, edits engine/*.js in place."""
import pathlib,re
E=pathlib.Path(__file__).resolve().parents[1]/'engine'
def rep(s,a,b,min_n=1):
    n=s.count(a); assert n>=min_n,(a[:80],n); return s.replace(a,b)

# spoken pay-channel phrase when there is no payment link: only the channels that are on
PAYVIA=('[[IF ch_app]]app[[IF ch_branch]] या branch[[ENDIF ch_branch]] से[[ELSE ch_app]][[IF ch_branch]]branch से'
        '[[ELSE ch_branch]]घर पर cash देकर[[ENDIF ch_branch]][[ENDIF ch_app]]')
CHLIST=('[[IF link_enabled]]link · [[ENDIF link_enabled]][[IF ch_branch]]branch · [[ENDIF ch_branch]][[IF ch_app]]app · [[ENDIF ch_app]]'
        '[[IF cash_at_home]]cash pickup · [[ENDIF cash_at_home]]any one that is on')

for n in ['up','bptp']:
    f=E/(n+'.js'); s=f.read_text(encoding='utf-8')
    # 1. never offer the app (or branch) when that channel is off
    s=rep(s,'app या branch से',PAYVIA)
    s=rep(s,'(payment must be active — [[IF link_enabled]]link/[[ENDIF link_enabled]]branch/app)','(payment must be active — '+CHLIST+')')
    s=re.sub(r'(Resend(?: the link)? at most ONCE, then verify number) → app\.',r'\1[[IF ch_app]] → app[[ENDIF ch_app]].',s)
    if n=='bptp' or '**Step 1b — Verify number, then pivot to app.**' in s:
        s=rep(s,'**Step 1b — Verify number, then pivot to app.**','**Step 1b — Verify number[[IF ch_app]], then pivot to app[[ENDIF ch_app]].**')
    s=rep(s,'(NO PAYMENT LINK — branch / app / home, BLIND BOT)','(NO PAYMENT LINK — other channels, BLIND BOT)')
    # 2. "1 day", not "1 days"
    s=rep(s,'const n=+(c.ptp_ceiling_days||2);','const n=+(c.ptp_ceiling_days||2); d.PTP_DAYS_WORD=n===1?"day":"days";')
    s=s.replace('{{PTP_CEILING_DAYS}}` days','{{PTP_CEILING_DAYS}}` {{PTP_DAYS_WORD}}').replace('{{PTP_CEILING_DAYS}} days','{{PTP_CEILING_DAYS}} {{PTP_DAYS_WORD}}')
    if n=='up':
        # 3. branch-hours line: no meaningless "या branch time पे" when branch is the only channel
        s=rep(s,' या [[IF link_enabled]]link[[IF ch_app]]/app[[ENDIF ch_app]] से कभी भी[[ELSE link_enabled]][[IF ch_app]]app से कभी भी[[ELSE ch_app]]branch time पे[[ENDIF ch_app]][[ENDIF link_enabled]]।',
                '[[IF link_enabled]] या link[[IF ch_app]]/app[[ENDIF ch_app]] से कभी भी।[[ELSE link_enabled]][[IF ch_app]] या app से कभी भी।[[ENDIF ch_app]][[ENDIF link_enabled]]')
        # 4. field-visit is a consequence card only where field visits exist
        s=rep(s,'Outstanding / penal interest / credit score / field-visit are separate cards','Outstanding / penal interest / credit score[[IF field_visit]] / field-visit[[ENDIF field_visit]] are separate cards')
        # 5. product_label is an input only when the product is named
        s=rep(s,'| `@{{product_label}}` | Loan / product type |\\n','[[IF say_product_label]]| `@{{product_label}}` | Loan / product type |\\n[[ENDIF say_product_label]]')
    # 6. the opening line reads the same in the first message and in STEP 1
    s=s.replace('बोल रही हूँ {{entity_name}} से। ये call quality और training purpose के लिए record की जा रही है।','बोल रही हूँ, {{entity_name}} से। ये call quality और training के लिए record हो रही है।')
    s=s.replace('नमस्कार, मैं {{agent_name}} बोल रही हूँ {{entity_name}} से। ये call quality और training के लिए record हो रही है।','नमस्कार, मैं {{agent_name}} बोल रही हूँ, {{entity_name}} से। ये call quality और training के लिए record हो रही है।')
    # 7. no internal version / pin label at the top of the analyser
    if n=='up': s=rep(s,'*(v3 analyzer — pinned to bot prompt `{{bot_pin}}` (pay-now assist, ','*(This call: pay-now assist, ')
    s=s.replace('no payment link (app/branch/home only)[[ENDIF link_enabled]]','no payment link[[ENDIF link_enabled]]')
    s=s.replace('[[ENDIF partial_salvage]]). BACKWARD COMPATIBLE: the four legacy fields `disposition`, `ptp_date`, `ptp_window`, `reason` keep their exact names, value sets, and rules from the previous analyzer — existing consumers are unaffected. Everything new is additive.)*','[[ENDIF partial_salvage]].)*')
    # 10. the identity gate names product_label only when the product is spoken
    s=s.replace('no `@{{product_label}}`, ','[[IF say_product_label]]no `@{{product_label}}`, [[ENDIF say_product_label]]')
    # 11. excuse / forgot / travel replies: no app when the app is off
    NOAPP='[[IF ch_branch]]branch से[[ELSE ch_branch]]घर पर cash देकर[[ENDIF ch_branch]]'
    if n=='up':
        s=rep(s,'[[ELSE link_enabled]]पर app से तो कहीं से भी हो जाता है, दो मिनट।[[ENDIF link_enabled]]','[[ELSE link_enabled]][[IF ch_app]]पर app से तो कहीं से भी हो जाता है, दो मिनट।[[ELSE ch_app]]पर '+NOAPP+' आज ही हो सकता है।[[ENDIF ch_app]][[ENDIF link_enabled]]')
        s=rep(s,'[[ELSE link_enabled]]app से दो मिनट में हो जाएगा।[[ENDIF link_enabled]]','[[ELSE link_enabled]][[IF ch_app]]app से दो मिनट में हो जाएगा।[[ELSE ch_app]]'+NOAPP+' आज ही कर दीजिए।[[ENDIF ch_app]][[ENDIF link_enabled]]')
        s=rep(s,'[[ELSE link_enabled]]app से कहीं से भी हो जाता है जी, अभी कर लीजिए।[[ENDIF link_enabled]]','[[ELSE link_enabled]][[IF ch_app]]app से कहीं से भी हो जाता है जी, अभी कर लीजिए।[[ELSE ch_app]]जितनी जल्दी हो सके, '+NOAPP+' कर दीजिएगा।[[ENDIF ch_app]][[ENDIF link_enabled]]')
        # 12. payment-method answer: the count matches the ways listed, no dangling ", ।"
        L='मैं अभी {{link_channel}} पे link भेज रही हूँ उससे'
        s=rep(s,'[[IF link_enabled]]तीन तरीके हैं — '+L+', [[IF ch_branch]]nearest branch, [[ENDIF ch_branch]][[IF ch_app]]या {{app_name}} app Play Store से[[ENDIF ch_app]]।',
              '[[IF link_enabled]][[IF ch_branch]][[IF ch_app]]तीन तरीके हैं — '+L+', nearest branch, या {{app_name}} app Play Store से।[[ELSE ch_app]]दो तरीके हैं — '+L+', या nearest branch से।[[ENDIF ch_app]][[ELSE ch_branch]][[IF ch_app]]दो तरीके हैं — '+L+', या {{app_name}} app Play Store से।[[ELSE ch_app]]मैं अभी {{link_channel}} पे link भेज रही हूँ — उसी से कर दीजिए।[[ENDIF ch_app]][[ENDIF ch_branch]]')
    else:
        s=rep(s,'const N=(_lo?1:0)+(aBr?1:0)+(aAp?1:0);','const N=(_lo?1:0)+(aBr?1:0)+(aAp?1:0)+(c.cash_at_home?1:0);')
        s=rep(s,'d.ch_bx_count={0:"",1:"एक तरीका है",2:"दो तरीके हैं",3:"तीन तरीके हैं"}[N];','d.ch_bx_count={0:"",1:"एक तरीका है",2:"दो तरीके हैं",3:"तीन तरीके हैं",4:"चार तरीके हैं"}[N];')
        s=rep(s,'if(_lo){ mt="मैं अभी "+LC+" पे link भेज रही हूँ उससे"; if(aBr) mt+=", nearest branch"; if(aAp) mt+=", या {{app_name}} app Play Store से"; }',
              'if(_lo){ const _o=[]; if(aBr)_o.push("nearest branch"); if(aAp)_o.push("{{app_name}} app Play Store"); if(c.cash_at_home)_o.push("घर बैठे cash pickup"); mt="मैं अभी "+LC+" पे link भेज रही हूँ उससे"+(_o.length?", "+(_o.length>1?_o.slice(0,-1).join(", ")+", ":"")+"या "+_o[_o.length-1]+" से":""); }')
    if n=='bptp':
        # 8. Bucket 2 (+Field): use the field-aware analyser (flag-gated; equals Bucket X's when field visits are off)
        s=rep(s,"b2v2:{tpl:BX2v2TPL,atpl:BXATPL,render:renderBXR2f,arender:renderBXR,","b2v2:{tpl:BX2v2TPL,atpl:BX3ATPL,render:renderBXR2f,arender:renderBXR3,")
        # 9. dead pin renames (derive result is never used for rendering)
        s=rep(s,"if(id==='b2v2')d.bot_pin=d.bot_pin.replace('bptpbx-golden-v2.0','bptpb2f-golden-v2.0');","")
        s=rep(s,"if(id==='b3')d.bot_pin=d.bot_pin.replace('bptpbx-golden-v2.0','bptpb3-golden-v3.0');","")
    f.write_text(s,encoding='utf-8'); print(n,'fixes2 written')

# ---- PDM ----
f=E/'pdm.js'; s=f.read_text(encoding='utf-8')
# support number: 4-3-3 groups (a lone last digit joins the group before), Hindi digit by digit, English with double / triple
s=rep(s,"function supHi(n){return grp(n).map(function(a){return a.map(function(c){return HI[c];}).join(', ');}).join('। ');}",
 "function grp(n){var d=String(n).replace(/\\D/g,''),G=[];if(d.length<=4)G.push(d);else if(d.length<=6)G.push(d.slice(0,3),d.slice(3));else{G.push(d.slice(0,4));for(var i=4;i<d.length;i+=3)G.push(d.slice(i,i+3));if(G.length>2&&G[G.length-1].length===1)G[G.length-2]+=G.pop();}return G.map(function(g){return g.split('');});}\n"
 "function supHi(n){return grp(n).map(function(a){return a.map(function(c){return HI[c];}).join(' ');}).join(', ');}")
s=rep(s,"function supEn(n){return grp(n).map(function(a){return a.map(function(c){return EN[c];}).join(', ');}).join('. ');}",
 "function supEn(n){return grp(n).map(function(a){var o=[],i=0;while(i<a.length){var j=i;while(j<a.length&&a[j]===a[i])j++;var k=j-i,w=EN[a[i]];while(k>0){if(k===1){o.push(w);k=0}else if(k===3){o.push('triple '+w);k=0}else{o.push('double '+w);k-=2}}i=j}return o.join(' ');}).join(', ');}")
s=rep(s,'support number \\"{{support_spoken_hi}}।\\" / \\"{{support_spoken_en}}\\";','support number \\"{{support_spoken_hi}}।\\" / \\"{{support_spoken_en}}.\\";')
# the first message file holds only the spoken opener; deployment notes move to the top of the Objective
def mv(m):
    note=re.sub(r'(\\n)?---\\n\\n$','',m.group(1))
    return '## First Message\\n\\n'+m.group(2)+'\\n\\n## Objective\\n\\n'+note+'\\n\\n'
s,k=re.subn(r'## First Message\\n\\n(\[\[IF .*?)## FILE 1 — FIRST MESSAGE\\n\\n(.*?)\\n\\n## Objective\\n\\n',mv,s,flags=re.S)
assert k==2,k
f.write_text(s,encoding='utf-8'); print('pdm fixes2 written')

# ---- NPA ----
f=E/'npa.js'; s=f.read_text(encoding='utf-8')
s=rep(s,'where they log in and pays.','where they log in and pay.')
s=rep(s,'BUT THEY HESITATE OR HAS NOT OPENED IT','BUT THEY HESITATE OR HAVE NOT OPENED IT')
s=rep(s,'Each is said exactly once once the amount talk starts','Each is said exactly once, after the amount talk starts')
s=rep(s,'msg: title + " needs an approval reference before it can be used." });','msg: title + ": add an approval reference before it can be used." });')
s=rep(s,'"title": "Softer wording for visit and legal mentions"','"title": "Softer wording for visits and legal"')
# branch hours and the promise-date window are checked like the calling window
CHK=r'''    if (isVisible(schema, "branch_open", d) && (truthy(d.pay_branch) || d.branch_open || d.branch_close)) {
      var _bo = hhmmToMin(d.branch_open), _bc = hhmmToMin(d.branch_close);
      if (_bo === null || _bo < 0 || _bo >= 1440) out.push({ rule: "branch_hours", severity: "error", file: null, field: "branch_open", msg: "Branches open at: enter a time like 10:00" });
      else if (_bc === null || _bc < 0 || _bc >= 1440) out.push({ rule: "branch_hours", severity: "error", file: null, field: "branch_close", msg: "Branches close at: enter a time like 17:00" });
      else if (!(_bo < _bc)) out.push({ rule: "branch_hours", severity: "error", file: null, field: "branch_close", msg: "Branches close at: must be after the opening time" });
    }
    if (isVisible(schema, "ptp_window_days", d) && d.ptp_window_days !== undefined) {
      var _pw = String(d.ptp_window_days).trim();
      if (!/^\d+$/.test(_pw) || +_pw < 1 || +_pw > 31) out.push({ rule: "ptp_window", severity: "error", file: null, field: "ptp_window_days", msg: "Latest promise date: enter whole days, from 1 to 31" });
    }
'''
s=rep(s,'    var rules = (schema.rules || []).concat(arch.rules || []);\n','\n'+CHK+'    var rules = (schema.rules || []).concat(arch.rules || []);\n')
s=rep(s,'BLOCKING_RULES = [','BLOCKING_RULES = ["branch_hours", "ptp_window", ')
# add-on names in messages and the review page match the cards
for mid,nm in [('settlement_notice_ladder','Mention the legal notices near the end'),('stab_settlement_offer','Offer a settlement if asked'),('legal_settlement_offer','Offer a settlement at the end'),('vehicle_surrender','Vehicle surrender as a last option'),('settlement_track_wording','Softer wording for visits and legal')]:
    s,k=re.subn(r'(\{"id": "'+mid+r'", "summary_label": )"[^"]*", "title": "[^"]*"',lambda m,nm=nm:m.group(1)+'"'+nm+'", "title": "'+nm+'"',s); assert k>=1,mid
f.write_text(s,encoding='utf-8'); print('npa fixes2 written')

# ---- no placeholder variables (@{{token}}, @{{tokens}}, @{{}}) written as examples inside the prompts ----
for n,pairs in [('up',[('; referenced as `@{{token}}`)',')'),('Do NOT write as `@{{tokens}}`.','Do NOT write them as runtime variables.'),('not `@{{}}`)','not runtime variables)')]),
                ('bptp',[('not `@{{}}` tokens)','not runtime variables)')])]:
    f=E/(n+'.js'); s=f.read_text(encoding='utf-8')
    for a,b in pairs: s=rep(s,a,b)
    f.write_text(s,encoding='utf-8'); print(n,'token placeholders removed')

# ---- NPA analysers: no internal version label in the heading ----
f=E/'npa.js'; s=f.read_text(encoding='utf-8'); n=s.count('Extraction (v1.0)'); assert n>=4, n
s=s.replace('Extraction (v1.0)','Extraction'); f.write_text(s,encoding='utf-8'); print('npa analyser version labels removed',n)

# Date token in the bot prompts: the value comes from the pre-call "greetings" API tool,
# so it is @((greetings.date)) (as the NPA bots and the live Ringg bots use), never a
# @{{greetings.date}} variable, which does not exist on Ringg. Analyzer prompts are left as they are.
import re as _re2
for _f in ('up.js','bptp.js','pdm.js'):
    _p=E/_f;_s=_p.read_text(encoding='utf-8')
    _keep='Relative-date resolution (use `@{{greetings.date}}'
    _s2=_s.replace(_keep,'\x00KEEP\x00').replace('@{{greetings.date}}','@((greetings.date))').replace('\x00KEEP\x00',_keep)
    print(_f,'date token ->',_s.count('@{{greetings.date}}')-_s2.count('@{{greetings.date}}'))
    _p.write_text(_s2,encoding='utf-8')

# company-name casing check: ignore ALL-CAPS matches (step/section labels such as THE TEST, THE LOCK),
# unless the company name itself is all caps. Real case slips (test finance vs Test Finance) still flag.
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
_a='tmp.forEach(function (x) { if (x.match !== ctx.bankName) out.push(x); });'
assert _s.count(_a)==1
_s=_s.replace(_a,'tmp.forEach(function (x) { if (x.match !== ctx.bankName && !(x.match === x.match.toUpperCase() && ctx.bankName !== ctx.bankName.toUpperCase())) out.push(x); });')
_p.write_text(_s,encoding='utf-8');print('bank_casing ignores ALL-CAPS labels')

# NPA bots: the bot's name starts empty (no prefilled "Asha"); it is required, so the page asks for it
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
_a='"agent_name": {"label": "Bot\'s name", "type": "text", "default": "Asha"'
assert _s.count(_a)>=1,_s.count(_a)
_s=_s.replace(_a,'"agent_name": {"label": "Bot\'s name", "type": "text", "default": ""')
_p.write_text(_s,encoding='utf-8');print('agent_name default emptied')

# NPA: no sign-off / approval-reference gates. Add-ons and credit-report situations work as soon as they are on;
# nothing is locked, blocked or listed as an approval.
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
for _a,_b in [('var approved = m.compliance !== "signoff" || truthy(d[en + "_approval"]);','var approved = true;'),
              ('      if (!truthy(d[af])) {\n        d.__locked.push(fid);','      if (false) {\n        d.__locked.push(fid);'),
              ('function approvalsOf(schema, archId, d) {\n    var list = [];','function approvalsOf(schema, archId, d) {\n    return [];\n    var list = [];')]:
    assert _s.count(_a)==1,_a; _s=_s.replace(_a,_b)
_p.write_text(_s,encoding='utf-8');print('NPA approval gates removed')
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
_a='if ((f.required || f.required_when_visible) && isVisible(schema, id, d) && !truthy(d[id])'
assert _s.count(_a)==1
_s=_s.replace(_a,'if ((f.required || f.required_when_visible) && !/_approval$/.test(id) && isVisible(schema, id, d) && !truthy(d[id])')
_p.write_text(_s,encoding='utf-8');print('approval fields never required')
# NPA call-language block: the "# File 2 - Objective" heading sat inside the explicit-request branch,
# so auto-detect builds lost it (Copy rule: all 5 sections under # headings). Move it after the branch.
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
_a='# File 2 - Objective\\n[[ENDIF language_switch__auto_detect]]\\n'
assert _s.count(_a)==1,_s.count(_a)
_s=_s.replace(_a,'[[ENDIF language_switch__auto_detect]]\\n\\n# File 2 - Objective\\n')
_s=_s.replace('switch back to Hindi when they ask for Hindi or goes back to speaking Hindi','switch back to Hindi when they ask for Hindi or go back to speaking Hindi')
_p.write_text(_s,encoding='utf-8');print('NPA File 2 heading kept for auto-detect')
# NPA: Hindi joiner for list settings ("WhatsApp and SMS" -> "WhatsApp और SMS"), used by the link-channel lines
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
_a='    lower: function (v) { return str(v).toLowerCase(); },'
assert _s.count(_a)==1
_s=_s.replace(_a,_a+'\n    hi_and: function (v) { return str(v).replace(/\\s+and\\s+/gi, " और ").replace(/\\s+or\\s+/gi, " या "); },')
_a='"link_channels": {"label": "Where the link is sent", "type": "text", "default": "WhatsApp and SMS",'
assert _s.count(_a)==1
_s=_s.replace(_a,_a+' "derive": ["hi_and"],')
_p.write_text(_s,encoding='utf-8');print('link channels: Hindi form')
# NPA keys: an "arch__<id>" flag (so a bot can have its own optional keys) and an "after" map that
# places an optional key right after a named key (live export order)
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
_a='d.__locked = [];'
assert _s.count(_a)==1
_s=_s.replace(_a,'d["arch__" + archId] = true;\n    '+_a)
_a='if (at < 0) names.push(n); else names.splice(at, 0, n);'
assert _s.count(_a)==1
_s=_s.replace(_a,'var af = (analysisKeys.after || {})[n]; if (af && names.indexOf(af) >= 0) at = names.indexOf(af) + 1;\n        '+_a)
_p.write_text(_s,encoding='utf-8');print('NPA keys: per-bot flag and placement')
# Preview chips: a preview-only marker (\u0007field\u0008, control characters nobody can type) passes through derived forms unchanged
_p=E/'npa.js';_s=_p.read_text(encoding='utf-8')
_a='d[id + "_" + name] = fn(v);'
assert _s.count(_a)==1
_s=_s.replace(_a,'d[id + "_" + name] = (typeof v === "string" && /^\\u0007\\w+\\u0008$/.test(v)) ? v : fn(v);')
_p.write_text(_s,encoding='utf-8');print('NPA preview markers pass derivers')
