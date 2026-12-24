/* ================= NPA family (engine: npa.js, parity-proven vs the NPA team's builder) ================= */
var NM=window.PB_ENGINE_NPA_META,NE=NM.engine,NSCH=NM.data.schema,NIDS=["npa_settlement","npa_waiver","npa_stabilize","npa_legal"];
function isN(){return !!(S&&V[S.v]&&V[S.v].fam==="NPA")}
function narch(){return PB_ENGINE[S.v].archetype}
function nmeta(id){var a=PB_ENGINE[id].archetype;return NM.archetypes.filter(function(x){return x.id===a})[0]||{}}
var NBEST={settlement:"Overdue loans with a pre-approved settlement amount and deadline.",waiver:"Overdue loans where some negotiation on the discount is allowed.",stabilize:"Overdue loans with several EMIs pending and no settlement on offer.",legal:"Accounts where legal notices have already been sent."};
V.npa_settlement={fam:"NPA",eb:"Settlement",name:"NPA · Settlement offer",row:"NPA Settlement · Letter / 2-Shot",dpd:"npa",flags:["settle","credit"],why:"NPA · settlement approved · one or two payments"};
V.npa_waiver={fam:"NPA",eb:"Settlement",name:"NPA · Settlement with negotiation",row:"NPA Waiver · negotiation",dpd:"npa",flags:["settle","counter"],why:"NPA · negotiable settlement · counter-offers go to your team"};
V.npa_stabilize={fam:"NPA",eb:"No settlement",name:"NPA · EMI recovery",row:"NPA Stabilize · EMI recovery",dpd:"npa",flags:["field-visit","legal"],why:"NPA · no settlement · no notices"};
V.npa_legal={fam:"NPA",eb:"Legal notice",name:"NPA · Legal-notice follow-up",row:"NPA Legal · 2 notices sent",dpd:"npa",flags:["legal","branchpay"],why:"NPA · no settlement · legal notices sent"};
NIDS.forEach(function(id){var a=PB_ENGINE[id].archetype;V[id].best=NBEST[a];V[id].desc=nmeta(id).description||""});
FAMS.push({id:"NPA",name:"Written-off and long-overdue loans",tag:"NPA · Settlement & recovery",ids:NIDS.slice()});
FAMDESC.NPA="Loans that are far behind or written off. The bot offers an approved settlement, recovers overdue EMIs, or follows up on legal notices — always calmly, never as a threat.";
PLAIN.npa_settlement="Settle in one or two payments";PLAIN.npa_waiver="Settle, with one extra discount";PLAIN.npa_stabilize="Recover overdue EMIs";PLAIN.npa_legal="Follow up on unanswered legal notices";
NIDS.forEach(function(id){WHY[id]=nmeta(id).description});
FLAGW.settle="Settlement";FLAGW.credit="Credit-report option";FLAGW.counter="Counter-offers to team";FLAGW.branchpay="Branch payment";
TR0.npa_settlement="NPA › Settlement";TR0.npa_waiver="NPA › Negotiable";TR0.npa_stabilize="NPA › No settlement › No notices";TR0.npa_legal="NPA › No settlement › Notices sent";
/* wizard: NPA is the third answer to the first question */
STEPS.when.o.push(["npa","Written off or long overdue","Over 90 days or written off — settlement, EMI recovery or legal follow-up"]);
STEPS.npa_offer={q:"Is a settlement approved for this account?",h:"A settlement is a one-time reduced amount your team has signed off.",o:[["fixed","Yes, a fixed amount","Customer pays it in one or two parts"],["nego","Yes, with room to negotiate","One extra discount, bigger asks go to your team"],["none","No settlement","Recover the overdue instead"]]};
STEPS.npa_legal={q:"Have legal notices already been sent?",h:"If two notices went unanswered, the call follows them up.",o:[["yes","Yes, notices sent","Firm follow-up on the notices"],["no","No","Focus on paying overdue EMIs"]]};
TRAIL.when.npa="NPA";TRAIL.npa_offer={fixed:"Settlement",nego:"Negotiable",none:"No settlement"};TRAIL.npa_legal={yes:"Notices sent",no:"No notices"};
STEPLBL.npa_offer="Settlement";STEPLBL.npa_legal="Legal notices";
function npaNext(a){if(!a.npa_offer)return"npa_offer";if(a.npa_offer==="none"&&!a.npa_legal)return"npa_legal";return null}
function npaResolve(a){return a.npa_offer==="fixed"?"npa_settlement":a.npa_offer==="nego"?"npa_waiver":a.npa_legal==="yes"?"npa_legal":"npa_stabilize"}

/* ---- state: S holds every field value of the archetype (engine defaults, then the archetype's first preset) ---- */
function ndef(k){var s=PB_ENGINE[S.v].schema;for(var i=0;i<s.length;i++)if(s[i].key===k)return s[i];return null}
function npaFresh(id){var E=PB_ENGINE[id],s={v:id,signoff:{}},d=JSON.parse(JSON.stringify(E.defaults||{})),p=(E.presets[0]||{}).values||{};
 for(var k in d)s[k]=d[k];for(var k2 in p)if(k2 in s)s[k2]=JSON.parse(JSON.stringify(p[k2]));
 E.schema.forEach(function(f){if(f.type==="journey")s["_j_"+f.key]=((s[f.key]||{}).steps||[]).join("\n")});
 return s}
var NAPPR={trigger_mode:"cibil_lanes_approval"};
function nmods(){return PB_ENGINE[S.v].modules||[]}
function nApprovalOf(k){if(NAPPR[k])return NAPPR[k];var m=nmods().filter(function(x){return x.field===k})[0];return m&&m.approval_field||null}
function npaPreset(){if(narch()!=="settlement")return 0;return S.trigger_mode==="per_call"?2:S.payment_structure==="two_shot"?1:0}
var NNUM=["toll_free","helpline_number"];
function npaCfg(){var c={_preset:npaPreset()},d=PB_ENGINE[S.v].defaults;
 for(var k in d)c[k]=S[k];
 for(var kj in d)if((ndef(kj)||{}).type==="journey")c[kj]=njval(kj);
 nmods().forEach(function(m){if(m.approval_field)c[m.approval_field]=S.signoff[m.field]?S.signoff[m.field].ref:""});
 if("cibil_lanes_approval" in d)c.cibil_lanes_approval=S.signoff.trigger_mode?S.signoff.trigger_mode.ref:"";
 if(window.__pbNow)c._now=window.__pbNow;
 trimAll(c);NNUM.forEach(function(k){if(k in c)c[k]=numUse(S[k])});
 return c}
/* the client’s own steps: typed numbers come off, as in every other bot */
function njval(k){var j=S[k];return j&&j.mode==="custom"?{mode:"custom",steps:PB_JOURNEY.steps(S["_j_"+k]||(j.steps||[]).join("\n"))}:j}
function nvals(){var o={};for(var k in S)o[k]=S[k];var fx=NE.fixedFor(NSCH,narch());for(var f in fx)o[f]=fx[f];return o}
function nvis(k){if(/_approval$/.test(k))return false;return !!ndef(k)&&NE.isVisible(NSCH,k,nvals())}
function non(k){return k==="trigger_mode"?S[k]==="per_call":!!S[k]}

/* ---- copy: plain words first; the NPA team's label stays as the team name where it differs ---- */
var NLBL={payment_structure:"Payment plan",waiver_step_pct:"Extra discount the bot may offer once (%)",waiver_capture_max_pct:"Highest request passed to your team (%)",waiver_far_pct:"Upper reference point (%) — never said",
 ptp_window_days:"Latest promise date (days from today)",bureau_word:"Word for the credit record",settlement_request_reply:"If the customer asks for a settlement",trigger_mode:"Tailor the call to the credit report",
 style_pack_r2r4:"Extra conversation polish",mod_vehicle_surrender:"Vehicle surrender as a last option",mod_settlement_track_wording:"Softer wording for visits and legal",mod_settlement_notice_ladder:"Mention the legal notices near the end",
 mod_stab_settlement_offer:"Offer a settlement if asked",mod_legal_settlement_offer:"Offer a settlement at the end",pay_link:"Payment link",pay_bbps:"Bill Payments (BBPS)",pay_app:"Your own app",pay_field_pickup:"Field cash pickup",
 link_journey:"Steps on your payment page",app_journey:"Steps to pay in the app",runtime_aliases:"Variable names used by your dialler"};
var NHELP={toll_free:"Write it in groups, the way the bot should read it out.",operating_model:"No branches? The bot sends every request — number change, disputes, documents — to customer care.",
 waiver_capture_max_pct:"Counter-offers up to this go to your team for review. The bot never promises them.",mention_legal:"Only ever as a possibility — no threat, no date.",
 payment_page:"Pick what your real page shows, so the bot describes it correctly.",loan_digits_source:"Leave as is unless your technical team asks.",ptp_window_days:"Never said to the customer.",
 style_pack_r2r4:"Adds more response patterns, natural fillers and ways of hearing a “no”. Test on sample calls first.",waiver_far_pct:"Used only for internal comparison; never said.",
 call_window_start:"",call_window_end:""};
var NTEAM={bank_name:"Bank name",payment_structure:"Letter / 2-Shot",trigger_mode:"Credit-report trigger · CIBIL lanes",style_pack_r2r4:"Style pack R2–R4",mod_vehicle_surrender:"vehicle_surrender",mod_settlement_track_wording:"settlement_track_wording",
 mod_settlement_notice_ladder:"settlement_notice_ladder",mod_stab_settlement_offer:"stab_settlement_offer",mod_legal_settlement_offer:"legal_settlement_offer"};
function nlabel(k){var d=ndef(k);return NLBL[k]||(d&&d.label)||k}
function nhelp(k){var d=ndef(k);return k in NHELP?NHELP[k]:(d&&(d.plain||d.help))||""}
function npaLabel(k){return ndef(k)||NLBL[k]?nlabel(k).replace(/\?$/,""):k}
function team(k){return NTEAM[k]?' <span class="opt">· '+esc(NTEAM[k])+'</span>':""}

/* ---- form building blocks (same components and classes as the other families; NPA data attributes) ---- */
function nhid(k){return "hh_"+k}
/* helpline: same box as the customer-care number; the words below are the engine's own spoken_digits_hi / _en */
function nHelplineHelp(){var v=numUse(S.helpline_number),base=esc(nhelp("helpline_number")),HI=["शून्य","एक","दो","तीन","चार","पाँच","छह","सात","आठ","नौ"],EN=["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine"];
 if(v.replace(/\D/g,"").length<3||/[^\d\s\-\/,.+()]/.test(v))return base;
 var say=function(x,W){return x.split(/[\s\-\/,.]+/).map(function(g){return g.replace(/\D/g,"").split("").map(function(c){return W[+c]}).join(" ")}).filter(Boolean).join(", ")},h=v;
 if(/^\d{7,}$/.test(h)){var G=[h.slice(0,4)];for(var i=4;i<h.length;i+=3)G.push(h.slice(i,i+3));if(G[G.length-1].length===1){var z=G.pop();G[G.length-1]+=z}h=G.join(" ")}
 return base+'<span class="sup-pv"><span class="sup-h">In the prompt</span><span class="sup-k">Number</span><b class="sup-v">'+esc(v)+'</b><span class="sup-k">Bot says (Hindi)</span><b class="sup-v">'+esc(say(h,HI))+'</b><span class="sup-k">Bot says (English)</span><b class="sup-v">'+esc(say(v,EN))+'</b></span>'}
function nSupHelp(){var v=numUse(S.toll_free),D={spoken_digits_en_groups:function(v){var EN=["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine"];return String(v).trim().split(/[\s\-\/,.]+/).map(function(x){var g=x.replace(/\D/g,""),o=[],i=0;while(i<g.length){var j=i;while(j<g.length&&g[j]===g[i])j++;var n=j-i,w=EN[+g[i]];while(n>0){if(n===1){o.push(w);n=0}else if(n===3){o.push("triple "+w);n=0}else{o.push("double "+w);n-=2}}i=j}return o.join(" ")}).filter(Boolean).join(", ")},spoken_digits_hi_groups:function(v){var HI=["शून्य","एक","दो","तीन","चार","पाँच","छह","सात","आठ","नौ"],g=String(v).trim().split(/[\s\-\/,.]+/).map(function(x){return x.replace(/\D/g,"").split("").map(function(c){return HI[+c]}).join(", ")}).filter(Boolean);return g.length?g.join("। ")+"।":""}},/* same rules as the engine's derivers */base=esc(nhelp("toll_free"));if(v.replace(/\D/g,"").length<3)return base;var hi="",en="";try{hi=D.spoken_digits_hi_groups(v);en=D.spoken_digits_en_groups(v)}catch(e){}if(!hi&&!en)return base;return base+'<span class="sup-pv"><span class="sup-h">In the prompt</span><span class="sup-k">Number</span><b class="sup-v">'+esc(v)+'</b><span class="sup-k">Bot says (Hindi)</span><b class="sup-v">'+esc(hi)+'</b><span class="sup-k">Bot says (English)</span><b class="sup-v">'+esc(en)+'</b></span>'}
function ntp(k,lab){var v=String(S[k]||ndef(k).default||"10:00").match(/^(\d{1,2}):(\d{2})$/)||[0,10,0],H=+v[1],M=+v[2],h12=H%12||12,ap=H<12?"AM":"PM",id="f_"+k;
 var ho="";for(var i=1;i<=12;i++)ho+='<option value="'+i+'"'+(i===h12?' selected':'')+'>'+i+'</option>';
 var mo=[0,15,30,45].map(function(m){return '<option value="'+m+'"'+(m===M?' selected':'')+'>:'+(m<10?"0":"")+m+'</option>'}).join("");
 return '<div class="field"><label for="'+id+'">'+esc(lab||nlabel(k))+'</label><div class="hm"><select id="'+id+'" data-ntp="'+k+'" data-part="h" aria-describedby="'+nhid(k)+'">'+ho+'</select><select id="'+id+'m" data-ntp="'+k+'" data-part="m" aria-label="'+esc(lab||nlabel(k))+', minutes" aria-describedby="'+nhid(k)+'">'+mo+'</select><div class="seg hm-ap" role="radiogroup" aria-label="'+esc(lab||nlabel(k))+', AM or PM">'+["AM","PM"].map(function(x){return '<label for="'+id+'ap_'+x+'"><input type="radio" id="'+id+'ap_'+x+'" name="'+id+'ap" value="'+x+'" data-ntp="'+k+'" data-part="ap"'+(x===ap?' checked':'')+'><span>'+x+'</span></label>'}).join("")+'</div></div><p class="help" id="'+nhid(k)+'" aria-live="polite">'+nTimeHelp(k)+'</p></div>'}
function ntpSet(k){var h=+$("f_"+k).value,m=+$("f_"+k+"m").value,pm=$("f_"+k+"ap_PM").checked,H=(h%12)+(pm?12:0);S[k]=(H<10?"0":"")+H+":"+(m<10?"0":"")+m;var hp=$(nhid(k));if(hp)hp.innerHTML=nTimeHelp(k)}
function ntxt(k,extraHelp,opt){var d=ndef(k),h=nhelp(k),v=S[k]==null?"":S[k];
 return '<div class="field"><label for="f_'+k+'">'+esc(nlabel(k))+team(k)+(opt?' <span class="opt">(optional)</span>':'')+'</label><input type="text" id="f_'+k+'" data-nt="'+k+'" value="'+esc(v)+'" placeholder="'+esc(d.placeholder||"")+'" autocomplete="off"'+(d.type==="number"?' inputmode="decimal"':'')+(d.required?' aria-required="true"':'')+' aria-describedby="'+nhid(k)+'"><p class="help" id="'+nhid(k)+'" aria-live="polite">'+(extraHelp!=null?extraHelp:k==="toll_free"?nSupHelp():k==="helpline_number"?nHelplineHelp():esc(h))+'</p></div>'}
function nshort(d){return d.options&&d.options.length<=3&&d.options.every(function(o){return String(o.label).length<=26})}
function noptLabel(k,o){if(k==="payment_structure")return o.value==="two_shot"?"Full amount, or two parts":"One payment";if(k==="trigger_mode")return o.value==="off"?"No":"Yes";return o.label}
function nseg(k,help){var d=ndef(k);return '<fieldset class="seg-f" id="row_'+k+'"><legend>'+esc(nlabel(k))+team(k)+'</legend>'+((help||nhelp(k))?'<p class="help">'+esc(help||nhelp(k))+'</p>':'')+'<div class="seg">'+d.options.map(function(o,i){var id="r_"+k+"_"+i;return'<label for="'+id+'"><input type="radio" id="'+id+'" name="seg_'+k+'" value="'+esc(o.value)+'" data-nseg="'+k+'"'+(String(S[k])===String(o.value)?" checked":"")+'><span>'+esc(noptLabel(k,o))+'</span></label>'}).join("")+'</div></fieldset>'}
function nsel(k){var d=ndef(k);return '<div class="field"><label for="f_'+k+'">'+esc(nlabel(k))+team(k)+'</label><select id="f_'+k+'" data-ns="'+k+'" aria-describedby="'+nhid(k)+'">'+d.options.map(function(o){return'<option value="'+esc(o.value)+'"'+(String(S[k])===String(o.value)?" selected":"")+'>'+esc(noptLabel(k,o))+'</option>'}).join("")+'</select><p class="help" id="'+nhid(k)+'">'+esc(nhelp(k))+'</p></div>'}
function nchoice(k){var d=ndef(k);return nshort(d)?nseg(k):'<div class="fields" style="grid-template-columns:1fr">'+nsel(k)+'</div>'}
/* Switch row; sign: "signoff" | "review" | null; dep: amber dependency lines */
function nsw(k,opt){opt=opt||{};var on=non(k),sg=opt.sign,g=S.signoff[k],title=nlabel(k).replace(/\?$/,"");
 var h='<div class="setting" id="row_'+k+'"><div class="t"><div class="srow"><label class="sname" for="sw_'+k+'">'+esc(title)+team(k)+'</label>';
 if(sg==="signoff")h+=!on?'<span class="badge neutral">Needs sign-off</span>':g?'<span class="badge ok">'+ic("check","sm")+'Approved</span>':'<span class="badge att">Waiting for approval reference</span>';
 if(sg==="review")h+='<span class="badge neutral">Needs review</span>';
 h+='</div><p class="help" id="h_'+k+'">'+esc(opt.help!=null?opt.help:nhelp(k))+'</p>';
 (opt.dep||[]).forEach(function(x){h+='<p class="lockline">'+ic("alert","sm")+esc(x)+'</p>'});
 if(sg==="signoff"&&on)h+=g?'<div class="note ok">'+ic("shield")+'<span class="txt">Approved by <b>'+esc(g.by)+'</b> · ref '+esc(g.ref)+' <button class="link" data-sign="'+k+'">Edit</button> · <button class="link" data-unsign="'+k+'">Remove</button></span></div>'
   :'<div class="note att">'+ic("alert")+'<span class="txt">Stays out of the build until you add the compliance approval reference. <button class="link" data-sign="'+k+'">Add approval reference</button></span></div>';
 if(sg==="review"&&on)h+='<div class="note att">'+ic("alert")+'<span class="txt">Works straight away — have your compliance team read the wording before go-live.'+(opt.note?" "+esc(opt.note):"")+'</span></div>';
 if(opt.inner&&on)h+=reveal("in_"+k,opt.inner);
 h+='</div><button type="button" class="switch" role="switch" id="sw_'+k+'" data-nsw="'+k+'" aria-checked="'+on+'" aria-describedby="h_'+k+'"><span class="vh">'+esc(title)+'</span></button></div>';return h}
function ntile(k,desc){var on=!!S[k];return '<label class="ocard'+(on?" on":"")+'"><input type="checkbox" id="m_'+k+'" data-nm="'+k+'"'+(on?" checked":"")+'><span class="box" aria-hidden="true">'+ic("check")+'</span><span><b>'+esc(nlabel(k))+'</b><small>'+esc(desc||nhelp(k))+'</small></span></label>'}
function njourney(k){var d=ndef(k),j=S[k]||{mode:"standard",steps:[]},pv=d.standard_preview||{},std=(k==="link_journey"&&S.payment_page==="amount_box"&&pv[narch()+"__amount_box"])||pv[narch()]||[];
 var h='<fieldset class="seg-f" id="row_'+k+'"><legend>'+esc(nlabel(k))+'</legend><p class="help">'+(std.length?"Standard: "+esc(std.join(" → ")):esc(nhelp(k)))+'</p><div class="seg">'+
  [["standard","Standard steps"],["custom","Write my own"]].map(function(o){var id="r_"+k+"_"+o[0];return'<label for="'+id+'"><input type="radio" id="'+id+'" name="seg_'+k+'" value="'+o[0]+'" data-nj="'+k+'"'+(j.mode===o[0]?" checked":"")+'><span>'+o[1]+'</span></label>'}).join("")+'</div></fieldset>';
 if(j.mode==="custom")h+='<div class="fields" style="grid-template-columns:1fr"><div class="field"><label for="f_'+k+'">Your steps</label><textarea id="f_'+k+'" data-njt="'+k+'" rows="4" placeholder="1. Open the link we sent&#10;2. Enter the amount and pay" aria-describedby="'+nhid(k)+'">'+esc(S["_j_"+k]||"")+'</textarea><p class="help" id="'+nhid(k)+'">One short step per line. Never ask for a PIN, OTP, CVV or password — the customer types those themselves.</p></div></div>';
 return h}
function naliases(){var k="runtime_aliases",alt=S[k]&&Object.keys(S[k]).length>0,d=ndef(k),p=(NSCH.fields[k].presets||[])[0]||{map:{}};
 return '<fieldset class="seg-f" id="row_'+k+'"><legend>'+esc(nlabel(k))+'</legend><p class="help">'+esc(nhelp(k))+(alt?' Mapped: '+esc(Object.keys(S[k]).map(function(x){return x+" → "+S[k][x]}).join(", ")):'')+'</p><div class="seg">'+
  [["std","Our names"],["alt","Alternate dialler names"]].map(function(o){var id="r_"+k+"_"+o[0];return'<label for="'+id+'"><input type="radio" id="'+id+'" name="seg_'+k+'" value="'+o[0]+'" data-nal="1"'+((o[0]==="alt")===alt?" checked":"")+'><span>'+o[1]+'</span></label>'}).join("")+'</div></fieldset>'}
var NALT=function(){return JSON.parse(JSON.stringify(((NSCH.fields.runtime_aliases.presets||[])[0]||{}).map||{}))};
/* spoken previews for times */
function nTimeHelp(k){var v=String(S[k]||""),m=v.match(/^(\d{1,2}):(\d{2})$/);if(!m)return esc(nhelp(k));var h=+m[1],mi=+m[2];
 var en=(h%12||12)+(mi?":"+m[2]:"")+(h<12?" AM":" PM");return "The bot will say: <b>"+hHi(v)+"</b> · "+esc(en)}
function nf(k,o){if(!nvis(k))return"";var d=ndef(k);o=o||{};
 if(d.type==="checkbox")return nsw(k,o);if(d.type==="select")return nchoice(k);if(d.type==="journey")return njourney(k);if(d.type==="aliases")return naliases();
 return '<div class="fields" style="grid-template-columns:1fr">'+ntxt(k,d.type==="time"?nTimeHelp(k):null)+'</div>'}
function nfs(ks,opt){var h="";ks.forEach(function(k){if(!nvis(k))return;var d=ndef(k);h+=d.type==="time"?ntp(k):d.type==="select"?nsel(k):ntxt(k,null,opt&&opt[k]==="opt")});return h?'<div class="fields">'+h+'</div>':""}
function ngroup(t,inner,badge){return inner?'<div class="group">'+(t?'<h3>'+esc(t)+(badge?' <span class="badge neutral" style="vertical-align:2px;margin-left:6px">'+badge+'</span>':'')+'</h3>':'')+inner+'</div>':""}
function nmodName(f){return NLBL[f]||(nmods().filter(function(m){return m.field===f})[0]||{}).title||f}
/* module dependency lines, in plain words */
function ndeps(m){var o=[];(m.requires||[]).forEach(function(r){var f=r.field||r;if(!non(f))o.push("Needs: "+npaLabel(f)+" switched on")});
 (m.conflicts||[]).forEach(function(c){var f=c.field||c,hit=c.equals!==undefined?String(S[f])===String(c.equals):non(f);if(hit)o.push("Can’t be used with: "+(f==="settlement_request_reply"?"passing settlement requests to your team":f==="trigger_mode"?"Tailor the call to the credit report":npaLabel(f)))});return o}
var NSECS=[["co","About your company"],["hrs","Calling hours"],["offer","The offer"],["npay","How customers pay"],["say","What the bot may say"],["add","Add-ons"]];
var NSECOF={};
function nsec(id,title,intro,body){if(!body)return"";return sec(id,title,intro,body)}
var NSECS_STAB=[["co","Company and bot"],["care","Customer care"],["data","Customer data"],["hrs","Calling hours"],["offer","Settlement"],["npay","Ways to pay"],["say","What the bot may say"],["rules","Collection rules"]];
/* Recover overdue EMIs (the live prompt): its own eight sections */
function stabForm(){var h="",b;REV={};NSECOF={};
 function own(sid,ks){ks.forEach(function(k){NSECOF[k]=sid})}
 function f(ks){return ks.map(function(k){return nvis(k)?(ndef(k).type==="text"||ndef(k).type==="time"?nfs([k]):nf(k)):""}).join("")}
 /* 1 */ b=nfs(["bank_name","bank_name_en","agent_name"])+ngroup("",nf("agent_gender"))+nfs(["recording_line"]);
 h+=nsec("co","Company and bot","Who is calling. Take these from the client’s intake sheet.",b);own("co",["bank_name","bank_name_en","agent_name","agent_gender","recording_line"]);
 /* 2 */ b=nfs(["toll_free","care_hours"])+f(["help_target","branch_timings_mode"])+(nvis("stab_branch_open")?reveal("brt",'<div class="sub-panel">'+'<div class="fields" style="margin-top:0">'+ntp("stab_branch_open","Opens at")+ntp("stab_branch_close","Closes at")+'</div>'+f(["stab_branch_days"])+'</div>'):"");
 h+=nsec("care","Customer care","Where customers get help with what the bot can’t answer.",b);own("care",["toll_free","care_hours","help_target","branch_timings_mode","stab_branch_open","stab_branch_close","stab_branch_days"]);
 /* 3 */ b=f(["var_names","product_mode"])+(nvis("product_text")?nfs(["product_text"]):"")+nfs(["stab_bureau_word"])+f(["stab_bureau_script"]);
 h+=nsec("data","Customer data","What your system sends on each call, and the words the bot uses for it.",b);own("data",["var_names","product_mode","product_text","stab_bureau_word","stab_bureau_script"]);
 /* 4 */ b=nfs(["call_window_start","call_window_end"])+f(["next_emi_window"]);
 h+=nsec("hrs","Calling hours","The bot only offers call-backs inside these hours. Allowed: 8 AM to 7 PM.",b);own("hrs",["call_window_start","call_window_end","next_emi_window"]);
 /* 5 */ b=f(["stab_settlement","team_callback_time"]);
 h+=nsec("offer","Settlement","What the bot does when the customer asks for a settlement or a discount.",b);own("offer",["stab_settlement","team_callback_time"]);
 /* 6 */ var tiles=["pay_link","pay_branch","pay_field_pickup"].filter(nvis);
 b='<div class="ocards" role="group" aria-label="Ways to pay">'+tiles.map(function(k){return ntile(k)}).join("")+'</div>';
 if(S.pay_link&&nvis("pay_link"))b+=reveal("link",'<div class="sub-panel"><h3>Payment link</h3>'+f(["stab_link_channels"])+f(["link_methods"])+f(["link_resends"])+'</div>');
 h+=nsec("npay","Ways to pay","Turn on every way your customers can pay. The bot only offers what’s on.",b);own("npay",tiles.concat(["stab_link_channels","link_methods","link_resends"]));
 /* 7 */ b=ngroup("Consequences it may mention",f(["mention_field_visit","mention_legal","mention_bureau"]));
 h+=nsec("say","What the bot may say","Every consequence is said as a possibility, never as a threat and never with a date.",b);own("say",["mention_field_visit","mention_legal","mention_bureau"]);
 /* 8 */ var rk=["last_day_rule","min_offset","floor_emis","stepup_emis","half_round"],lk=["lim_charges","lim_hardno","lim_deflect","lim_name","lim_identity","lim_offtopic","close_words","turn_words"];
 b=ngroup("Amounts and the last payment day",f(rk))+ngroup("Limits in a call",f(lk));
 h+=nsec("rules","Collection rules","How the bot negotiates. The defaults are the live bot’s rules; change them only with your collections team.",b);own("rules",rk.concat(lk));
 $("form").innerHTML=h}
function npaForm(){var a=narch(),h="",b;REV={};NSECOF={};
 if(a==="stabilize")return stabForm();
 function own(sid,ks){ks.forEach(function(k){NSECOF[k]=sid})}
 /* 1. About your company */
 b=nfs(["bank_name","bank_name_en","agent_name","toll_free","care_hours"]);
 b+=ngroup("",nf("agent_gender")+nf("operating_model"));
 if(nvis("var_names"))b+=ngroup("Customer data from your system",nseg("var_names")+nseg("product_mode")+(nvis("product_text")?nfs(["product_text"]):""));
 if(nvis("branch_open"))b+=reveal("branchhrs",'<div class="sub-panel"><h3>Branch hours</h3>'+nfs(["branch_open","branch_close"])+'</div>');
 h+=nsec("co","About your company","Who is calling, and how customers reach you. Take these from the client’s intake sheet.",b);
 own("co",["bank_name","bank_name_en","agent_name","agent_gender","toll_free","care_hours","var_names","product_mode","product_text","operating_model","branch_open","branch_close"]);
 /* 2. Calling hours */
 h+=nsec("hrs","Calling hours","The bot only promises call-backs inside these hours. Allowed: 8 AM to 7 PM.",nfs(["call_window_start","call_window_end"]));own("hrs",["call_window_start","call_window_end"]);
 /* 3. The offer */
 b="";
 if(nvis("payment_structure"))b+=nseg("payment_structure","With two parts, the bot first asks for the full amount and offers the split only if the customer needs it.");
 if(nvis("waiver_step_pct")){
  b+=ngroup("Discount limits",'<p class="gh">The bot works within these. They are money terms, so have them reviewed.</p>'+nfs(["waiver_step_pct","waiver_capture_max_pct","waiver_far_pct"])+'<div id="nOrd" aria-live="polite">'+nOrd()+'</div>',"Needs review")}
 b+=nf("part_payment")+(nvis("ptp_window_days")?nfs(["ptp_window_days"]):"")+(nvis("settlement_request_reply")?nchoice("settlement_request_reply"):"");
 h+=nsec("offer","The offer",{settlement:"How the approved settlement can be paid, and how far out a promise may go.",waiver:"How far the bot may move on the discount. Bigger asks go to your team — never promised on the call.",stabilize:"What the bot says if the customer asks for a settlement.",legal:"What the bot accepts on a legal-notice follow-up."}[a]||"",b);
 own("offer",["payment_structure","waiver_step_pct","waiver_capture_max_pct","waiver_far_pct","part_payment","ptp_window_days","settlement_request_reply"]);
 /* 4. How customers pay */
 var tiles=["pay_link","pay_cash_partner","pay_branch","pay_field_pickup","pay_bbps","pay_app"].filter(nvis);
 b='<div class="ocards" role="group" aria-label="Ways to pay">'+tiles.map(function(k){return ntile(k)}).join("")+'</div>';
 if(S.pay_link&&nvis("pay_link"))b+=reveal("link",'<div class="sub-panel"><h3>Payment link</h3>'+nfs(["link_channels","loan_id_label"])+(nvis("payment_page")?nchoice("payment_page"):"")+nf("link_journey")+'</div>');
 else if(nvis("loan_id_label"))b+=nfs(["loan_id_label"]);
 if(S.pay_cash_partner&&nvis("cash_partner"))b+=reveal("partner",'<div class="sub-panel"><h3>Partner store</h3>'+nfs(["cash_partner"])+'</div>');
 if(S.pay_bbps&&nvis("bbps_biller_name"))b+=reveal("bbps",'<div class="sub-panel"><h3>Bill Payments (BBPS)</h3>'+nfs(["bbps_biller_name","bbps_biller_alt","bbps_number_label","bbps_apps"],{bbps_biller_alt:"opt"})+'</div>');
 if(S.pay_app&&nvis("app_name"))b+=reveal("app",'<div class="sub-panel"><h3>Your own app</h3>'+nfs(["app_name"])+nf("app_journey")+'</div>');
 if(tiles.length)h+=nsec("npay","How customers pay","Turn on every way your customers can pay. The bot only offers what’s on.",b);
 own("npay",tiles.concat(["link_channels","loan_id_label","payment_page","link_journey","cash_partner","bbps_biller_name","bbps_biller_alt","bbps_number_label","bbps_apps","app_name","app_journey"]));
 /* 5. What the bot may say */
 b=ngroup("Consequences it may mention",nf("mention_credit")+nf("mention_field_visit")+nf("mention_legal"));
 b+=ngroup("Call handling",nf("language_switch")+nf("callback_offer")+nf("bureau_word"));
 b+=ngroup("Sensitive moments",nf("path_e_death_cert")+nf("path_e_hospital")+nf("path_e_helpline")+(nvis("helpline_number")?reveal("helpline",'<div class="sub-panel">'+nfs(["helpline_number"])+'</div>'):""),(nvis("path_e_death_cert")||nvis("path_e_helpline"))?"Needs review":"");
 h+=nsec("say","What the bot may say","Every consequence is said as a possibility — never as a threat, never with a date.",b);
 own("say",["mention_credit","mention_field_visit","mention_legal","language_switch","callback_offer","bureau_word","path_e_death_cert","path_e_hospital","path_e_helpline","helpline_number"]);
 /* 6. Add-ons */
 b="";
 if(nvis("trigger_mode")){REV.trigger_mode="compliance";
  var lanes=["lane_repaying","lane_stress","lane_newcredit_applied","lane_newcredit_taken"].filter(function(k){return ndef(k)});
  b+=nsw("trigger_mode",{sign:"signoff",help:"Your dialler tells the bot which situation applies on each call (TRG_REPAYING, TRG_STRESS, TRG_NEWCREDIT or TRG_NONE). Needs the two-part plan and the credit-record mention.",
   inner:'<div class="sub-panel"><h3>Situations to tailor for</h3>'+lanes.map(function(k){return nsw(k)}).join("")+'</div>'})}
 if(nvis("style_pack_r2r4"))b+=nsw("style_pack_r2r4");
 nmods().forEach(function(m){if(!ndef(m.field))return;var sg=m.compliance==="signoff"?"signoff":m.compliance==="review"?"review":null;if(sg==="signoff")REV[m.field]="compliance";
  var rv=(m.runtime_vars||[]).map(function(x){return x.name});
  b+=nsw(m.field,{sign:sg,help:m.plain.replace(/\s*(Needs approval[^.]*|Have it reviewed before use)\.\s*$/,""),dep:ndeps(m),note:rv.length?"Adds "+rv.join(", ")+" to Ringg.":""})});
 var adv=["loan_digits_source","keys_include_other_text","runtime_aliases"].filter(nvis);
 if(adv.length)b+='<details class="inner" id="advBox"'+(S._adv?" open":"")+'><summary>'+ic("right","sm")+'Advanced — for your technical team · '+adv.length+' settings, usually left as they are</summary><div style="padding:4px 0 0">'+adv.map(function(k){return nf(k)}).join("")+'</div></details>';
 h+=nsec("add","Add-ons","Optional extras for this call type. Sign-off add-ons stay out of the build until you add the compliance approval reference; review add-ons work at once, but have the wording read before go-live.",b);
 own("add",["trigger_mode","lane_repaying","lane_stress","lane_newcredit_applied","lane_newcredit_taken","cibil_lanes_approval","style_pack_r2r4","loan_digits_source","keys_include_other_text","runtime_aliases"].concat(nmods().map(function(m){return m.field}),nmods().map(function(m){return m.approval_field}).filter(Boolean)));
 $("form").innerHTML=h;
 var ab=$("advBox");if(ab)ab.addEventListener("toggle",function(){S._adv=ab.open})}
function nOrd(){return""}   /* the order problem now shows under the field itself (markFields) */
function npaSet(k,v,what){S[k]=v;redraw(what)}
$("form").addEventListener("input",function(e){if(!isN())return;var t=e.target;
  if(/^f_waiver_(step|capture_max|far)_pct$/.test(t.id))NORD=t.id.slice(2);
 if(t.dataset.nt){var k=t.dataset.nt,d=ndef(k),v=t.value;if(d&&d.type==="number"&&/^\s*\d+(\.\d+)?\s*$/.test(v))v=+v;S[k]=v;
  var hp=$(nhid(k));if(hp&&d&&d.type==="time")hp.innerHTML=nTimeHelp(k);if(hp&&k==="toll_free")hp.innerHTML=nSupHelp();if(hp&&k==="helpline_number")hp.innerHTML=nHelplineHelp();if($("nOrd")&&/^waiver_/.test(k))$("nOrd").innerHTML=nOrd();render()}
 else if(t.dataset.njt){var j=t.dataset.njt;S["_j_"+j]=t.value;S[j]={mode:"custom",steps:PB_JOURNEY.steps(t.value)};render()}});
$("form").addEventListener("change",function(e){if(!isN())return;var t=e.target;if(t.dataset&&t.dataset.ntp){ntpSet(t.dataset.ntp);render();return}
 if(t.dataset.nseg){var k=t.dataset.nseg,d=ndef(k),o=d.options.filter(function(x){return String(x.value)===t.value})[0];npaSet(k,o?o.value:t.value,nlabel(k)+" → "+(o?noptLabel(k,o):t.value))}
 else if(t.dataset.ns){var k2=t.dataset.ns,d2=ndef(k2),o2=d2.options.filter(function(x){return String(x.value)===t.value})[0];npaSet(k2,o2?o2.value:t.value,nlabel(k2)+" → "+(o2?noptLabel(k2,o2):t.value))}
 else if(t.dataset.nm){FX.push({t:"tile",k:t.dataset.nm});npaSet(t.dataset.nm,t.checked,nlabel(t.dataset.nm)+(t.checked?" on":" off"))}
 else if(t.dataset.nj){var j=t.dataset.nj;S[j]={mode:t.value,steps:t.value==="custom"?PB_JOURNEY.steps(S["_j_"+j]||""):[]};redraw(nlabel(j)+" → "+(t.value==="custom"?"your own steps":"standard steps"))}
 else if(t.dataset.nal){S.runtime_aliases=t.value==="alt"?NALT():{};redraw(nlabel("runtime_aliases")+" → "+(t.value==="alt"?"alternate dialler names":"our names"))}});
$("form").addEventListener("click",function(e){if(!isN())return;var b=e.target.closest("button[data-nsw]");if(!b)return;var k=b.dataset.nsw,on=!non(k);
 if(k==="trigger_mode")S[k]=on?"per_call":"off";else S[k]=on;if(!on)delete S.signoff[k];FX.push({t:"sw",k:k});
 redraw(npaLabel(k)+(on?" on":" off"));if(on&&REV[k]&&!S.signoff[k])openSign(k)});

/* ---- scope card: what this call type fixes ---- */
function npaScope(){var v=V[S.v],a=narch(),fx=[];
 Object.keys(NSCH.fields).forEach(function(id){var f=NSCH.fields[id];if(NE.isFixed(f,a)&&f.fixed_note&&f.fixed_note[a])fx.push(f.fixed_note[a]+".")});
 $("scope").innerHTML='<div class="scope-row"><div class="t"><p class="eyebrow">Starting point</p><h1 id="cfgH" tabindex="-1">'+nw(PLAIN[S.v])+'</h1><p class="sub">'+nw(v.name)+' · '+nw(S.trail)+'</p></div><button class="btn quiet sm" id="chg">Change</button></div><ul class="fixed">'+fx.map(function(x){return'<li>'+ic("lock","sm")+'<span>Set for this call type — '+esc(x.charAt(0).toLowerCase()+x.slice(1))+'</span></li>'}).join("")+'</ul>';
 $("chg").onclick=change}

/* ---- preview: the engine's real text, typed values highlighted ---- */
var NVALK=["bank_name","agent_name","toll_free","care_hours","cash_partner","link_channels","bbps_biller_name","bbps_biller_alt","app_name","helpline_number"];
function npaBuild(which,html){var ck="n"+which+(html?"h":"p"),r=asm();if(BCACHE.k!==ACACHE.k)BCACHE={k:ACACHE.k};if(BCACHE[ck])return BCACHE[ck];
 var real=which==="bot"?r.bot:r.analyzer,res={plain:real,kept:[],rem:0,miss:{},exact:false,lines:String(real||"").split("\n")};
 if(!html){BCACHE[ck]=res;return res}
 var s=String(real||""),NMISSL={bank_name:"company name",bank_name_en:"company name in English",agent_name:"bot’s name",toll_free:"customer-care number",helpline_number:"helpline number",cash_partner:"partner store",bbps_biller_name:"Bill Payments name",bbps_biller_alt:"other Bill Payments name",app_name:"app name",product_text:"loan product"};
 /* empty settings: build a preview copy where each empty text field holds a marker, then show the marker as an "Add …" chip */
 if(real){try{var mc=ecfg(),me=0;(PB_ENGINE[S.v].schema||[]).forEach(function(f){if(f.type==="text"&&!/_approval$/.test(f.key)&&!String(mc[f.key]==null?"":mc[f.key]).trim()){mc[f.key]="\u0007"+f.key+"\u0008";me++}});
  if(me){var mr=PB_ENGINE[S.v].assemble(mc),mt=which==="bot"?mr.bot:mr.analyzer;if(mt&&/\u0007\w+\u0008/.test(mt))s=String(mt)}}catch(e){}}
 s.replace(/\u0007(\w+)\u0008/g,function(_,k){res.miss[k]=1});
 var vs=NVALK.map(function(k){return String(S[k]||"").trim()}).filter(function(x,i,a){return x.length>=2&&a.indexOf(x)===i}).sort(function(a,b){return b.length-a.length});
 vs.forEach(function(x){s=s.split(x).join("\u000e"+x+"\u000f")});
 var hx=esc(s).replace(/@\{\{([\w.]+)\}\}/g,'<span class="rt">@{{$1}}</span>').replace(/\u000e/g,'<span class="val">').replace(/\u000f/g,"</span>")
  .replace(/\u0007(\w+)\u0008/g,function(_,k){return'<button class="miss" data-focus="'+k+'">'+ic("plus")+'Add '+esc(NMISSL[k]||npaLabel(k).toLowerCase())+'</button>'})
  .replace(/^#{1,6} (.*)$\n?/gm,"<h3>$1</h3>").replace(/\n+(<h3>)/g,"$1").replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/\n{3,}/g,"\n\n");
 if(!real)hx='<p class="help">'+esc(r.error||"Nothing to show yet.")+'</p>';
 res.html=hx;BCACHE[ck]=res;return res}
function ldiff(a,b){var m={},add=0,rm=0;a.forEach(function(x){m[x]=(m[x]||0)+1});b.forEach(function(x){if(m[x])m[x]--;else add++});for(var k in m)rm+=m[k];
 if(!add&&!rm)return"no change";var p=[];if(add)p.push(add+" line"+(add>1?"s":"")+" added");if(rm)p.push(rm+" removed");return p.join(", ")}
function npaStat(r){var R=asm(),n=(R.runtime_vars||[]).length;return "<b>"+r.lines.length+"</b> lines · <b>"+n+"</b> Ringg variable"+(n===1?"":"s")}

/* ---- blockers: the engine's export blockers, in calm words, pointing at the field ---- */
var NOPT={bbps_biller_alt:1},NEMPTY={bbps_apps:"Add the apps the bot may name",care_hours:"Add the customer-care days and hours",ptp_window_days:"Add the latest promise date"};
function npaAddOn(f){return f==="trigger_mode"||f==="cibil_lanes_approval"?"Tailor the call to the credit report":nmodName(f.replace(/_approval$/,""))}
function npaCalm(x){var f=x.field||"",m=x.msg||"",lab=f?npaLabel(f):"";
 switch(x.rule){
  case"required":return({bank_name:"Add the company name",agent_name:"Add the bot’s name",toll_free:"Add the customer-care number",cash_partner:"Add the partner store name",bbps_biller_name:"Add the name shown under Bill Payments",app_name:"Add the app name",cibil_lanes_approval:"Add the approval reference for the credit-report option",link_channels:"Add where the link is sent"})[f]||(/_approval$/.test(f)?"Add the approval reference for "+npaAddOn(f):"Add "+lab.charAt(0).toLowerCase()+lab.slice(1));
  case"required_if":return f==="helpline_number"?"Add the helpline number, or turn off sharing a helpline.":"Add "+lab.toLowerCase();
  case"call_window":return /not a time/.test(m)?lab+": that isn’t a time — use HH:MM.":"Calls can only be from 8 AM to 7 PM. Change ‘"+lab+"’.";
  case"order":return"Discount limits must go up: extra discount < highest request < reference point.";
  case"at_least_one_of":return /pay/.test(m)?"Turn on at least one way to pay.":"Let the bot mention at least one: a follow-up visit or possible legal action.";
  case"forbid_combo":return /two-part payments: switch/.test(m)?"The credit-report option needs the ‘Full amount, or two parts’ plan.":/Pick at least one/.test(m)?"Pick at least one credit-report situation, or turn the option off.":/amount box/.test(m)?"A page that opens straight to an amount box only works with two parts.":/credit record/.test(m)?"The credit-report option needs ‘The effect on the credit record’ switched on.":m;
  case"journey_empty":return lab+": add a step, or go back to the standard steps.";
  case"journey_secret_ask":var n=(m.match(/step (\d+)/i)||[])[1];return lab+(n?", step "+n:"")+" asks for a PIN, OTP, CVV or password. The bot must never ask for these.";
  case"module_locked":case"locked":return npaAddOn(f)+" is waiting for an approval reference.";
  case"module_requires":var q=(m.match(/needs “?"?([^"”]+)"?”? on/)||[])[1];return npaAddOn(f)+" needs "+(q?q.charAt(0).toLowerCase()+q.slice(1):"another setting")+" switched on.";
  case"module_conflict":return npaAddOn(f)+" can’t be on with "+(/credit report/.test(m)?"the credit-report option":/settlement/.test(m)&&/team/.test(m)?"passing settlement requests to your team":"another setting")+". Turn one off.";
 }return m}
/* the discount field changed last: a wrong order is shown there */
var NORD="";
function npaKey(x){var f=x.field||"";if(x.rule==="order"&&NORD&&TCHS===S)f=NORD;if(f==="cibil_lanes_approval")return"sw_trigger_mode";if(/_approval$/.test(f))return"sw_"+f.replace(/_approval$/,"");
 if(x.rule==="at_least_one_of")return /pay/.test(x.msg)?"sec-npay":"sec-say";if(x.rule==="forbid_combo"||x.rule==="module_requires"||x.rule==="module_conflict"||x.rule==="locked")return $("sw_"+f)?"sw_"+f:"f_"+f;
 var d=f&&ndef(f);if(d&&d.type==="checkbox")return"sw_"+f;if(d&&(d.type==="journey"))return $("f_"+f)?f:"row_"+f;return f||"sec-co"}
function npaBlockers(){var r=asm(),b=(r.blocked||[]).map(function(x){return[npaKey(x),npaCalm(x),x.rule==="order"&&TCHS===S&&NORD||x.field]});
 /* a shown text field that the bot's lines use may not be empty (NOPT: really optional); a number that isn't one number is named, not dropped */
 PB_ENGINE[S.v].schema.forEach(function(f){var k=f.key;if(!/^(text|number)$/.test(f.type)||NOPT[k]||!nvis(k)||String(S[k]==null?"":S[k]).trim()||b.some(function(x){return x[2]===k}))return;
  var x={rule:"required",field:k,msg:""};b.push([npaKey(x),NEMPTY[k]||npaCalm(x),k])});
 NNUM.forEach(function(k){var e=nvis(k)&&numErr(S[k]);if(e)b=b.filter(function(x){return x[2]!==k}).concat([[k,(k==="toll_free"?"Customer-care number: ":"Helpline number: ")+e.charAt(0).toLowerCase()+e.slice(1),k,"num"]])});
 if(r.error&&!b.length)b.push(["sec-co",r.error]);return b}
function npaSecOf(key,field){var f=field||String(key).replace(/^(sw_|f_|row_|m_)/,"");if(/^sec-/.test(key))return key.slice(4);return NSECOF[f]||NSECOF[f.replace(/_approval$/,"")]||"co"}
function npaLint(){var r=asm();return(r.lint||[]).filter(function(l){return l.severity!=="error"||l.file})}
function npaLintWords(l){switch(l.rule){case"journey_no_amount":return"None of your steps mention the amount. The bot says it anyway — consider adding one.";
 case"journey_step_long":return"A step is long. One short instruction per step works best.";case"journey_raw_amount":return"A step has a typed amount — amounts come from Ringg variables.";}
 return (l.severity==="error"?"Built prompt has a problem: ":"Wording check: ")+(l.file||"setup")+(l.line?" line "+l.line:"")}

/* ---- review & build ---- */
function nshow(k){var d=ndef(k),v=S[k];if(!d)return"";if(d.type==="checkbox")return onoff(v);if(k==="trigger_mode")return v==="per_call"?"On":"Off";
 if(d.type==="select"){var o=(d.options||[]).filter(function(x){return String(x.value)===String(v)})[0];return o?noptLabel(k,o):String(v)}
 if(d.type==="journey")return v&&v.mode==="custom"?"Your own steps ("+(v.steps||[]).length+")":"Standard steps";
 if(d.type==="aliases")return v&&Object.keys(v).length?"Alternate dialler names":"Our names";return String(v==null?"":v)}
function npaOut(){var v=V[S.v],R=asm(),FL=R.files||{},fn=Object.keys(FL),c=slug(S.bank_name),a=narch(),G=[];
 G.push(["Starting point",[["Bot",v.name],["Path",S.trail]]]);
 NSECS.forEach(function(s){var rows=[];Object.keys(NSECOF).forEach(function(k){if(NSECOF[k]!==s[0]||!ndef(k)||!nvis(k)||/_approval$/.test(k))return;rows.push([(ndef(k).summary_label||npaLabel(k)),nshow(k)])});if(rows.length)G.push([s[1],rows])});
 var ap=R.approvals||[];
 G.push(["Ringg variables",(R.runtime_vars||[]).map(function(x){return["@{{"+x.name+"}}",(x.custom_variable?"custom variable · never spoken":x.desc||"")]})]);
 var botN=c+"_"+a+"_bot.md";
 var two=function(k,fn2,attr){attr=attr||"cp";return'<span style="display:flex;gap:8px;flex:none"><button class="btn quiet sm" data-'+attr+'="'+esc(k)+'" aria-label="Copy '+esc(fn2)+'">'+ic("copy","sm")+'Copy</button><button class="btn quiet sm" data-'+(attr==="cp"?"dl":"dlf")+'="'+esc(k)+'" aria-label="Download '+esc(fn2)+'">'+ic("download","sm")+'Download</button></span>'};
 var FD={"1_First_Message.md":"Ringg · First message","2_Objective.md":"Ringg · Prompt — Objective","3_Response_Guidelines.md":"Ringg · Prompt","4_Conversation_Flow.md":"Ringg · Prompt","5_FAQs.md":"Ringg · Prompt","6_Analyzer.md":"Ringg · Post-call analysis","post-call-analysis-keys.json":"Ringg · Post-call analysis keys","RINGG_VARIABLES.md":"Ringg · Variables to send each call","APPROVALS.md":"Compliance approvals — never in the prompt","config.json":"Your settings, as the NPA builder records them"};
 var lint=npaLint();
 var h='<div class="card rv-head"><span class="rv-icon">'+ic("check")+'</span><div class="t"><p class="eyebrow">Review &amp; build</p><h1 class="h1" id="rvH" tabindex="-1">Ready to build</h1><p class="lead" style="margin-top:4px">'+nw(PLAIN[S.v])+' for '+esc(S.bank_name)+', spoken by '+esc(S.agent_name)+'.</p>'+
  (ap.length?'<div class="chips" style="margin-top:10px">'+ap.map(function(x){return'<span class="pill" title="Saved in config.json and APPROVALS.md; never written into the prompt">'+ic("shield","sm")+esc(x.what)+' · ref '+esc(x.ref)+'</span>'}).join("")+'</div>':'')+
  '</div><button class="btn quiet sm" id="backEdit">'+ic("arrowL","sm")+'Back to setup</button></div>';
 h+='<div class="rv-grid"><section class="card rv-card" aria-labelledby="rvS"><h2 id="rvS">Your settings</h2>'+G.map(function(g){return'<div class="kvg"><h3>'+g[0]+'</h3><dl class="kv">'+g[1].map(function(r){return'<div><dt>'+(g[0]==="Ringg variables"?'<code>'+esc(r[0])+'</code>':esc(r[0]))+'</dt><dd'+(r[1]?"":' class="none"')+'>'+esc(r[1]||"—")+'</dd></div>'}).join("")+'</dl></div>'}).join("")+'</section>';
 h+='<div><section class="card rv-card" aria-labelledby="rvF"><h2 id="rvF">Files</h2>'+
  frow("file",botN,"The full bot prompt, all parts in one",two("bot",botN))+
  fn.map(function(f){return frow("file",f,esc(FD[f]||"Ringg"),two(f,f,"cpf"))}).join("")+
  frow("zip",R.zipName,fn.length+" files in one folder, ready to load into Ringg",'<button class="btn sm" data-dl="zip">'+ic("download","sm")+'Download</button>')+
  frow("save",c+"_"+S.v+"_setup.json","Your settings, to reload this build later",'<button class="btn quiet sm" data-dl="json">'+ic("download","sm")+'Save</button>')+'</section>';
 var errs=lint.filter(function(l){return l.severity==="error"}),warns=lint.filter(function(l){return l.severity!=="error"});
 h+='<section class="card rv-card" aria-labelledby="rvC"><h2 id="rvC">Checks</h2><ul class="checks"><li>'+ic("check","ok")+'<span>Nothing blocks the build</span></li><li>'+ic("check","ok")+'<span>Bot and analyzer are built from the same settings</span></li>'+
  '<li>'+ic("check","ok")+'<span>'+(ap.length?ap.length+" approval reference"+(ap.length>1?"s":"")+" recorded — kept out of the prompt":"No add-ons that need an approval")+'</span></li>'+
  (errs.length?'<li>'+ic("alert","att")+'<span>Built prompt has a problem — '+errs.length+' item'+(errs.length>1?"s":"")+'. Tell the builder team.</span></li>':'')+
  (warns.length?'<li>'+ic("alert","att")+'<span>Worth a look — '+warns.length+' wording check'+(warns.length>1?"s":"")+'</span></li>':'<li>'+ic("check","ok")+'<span>Wording checks passed</span></li>')+'</ul>'+
  (lint.length?'<details class="inner"><summary>'+ic("right","sm")+'What to look at</summary><ul>'+lint.slice(0,12).map(function(l){return'<li title="'+esc(l.msg||"")+'"><span style="flex:1">'+esc(npaLintWords(l))+'<br><small class="muted">'+esc(l.msg||"")+'</small></span></li>'}).join("")+(lint.length>12?'<li><span class="muted">and '+(lint.length-12)+' more</span></li>':'')+'</ul></details>':'')+
  '</section></div></div>';
 $("phase2").innerHTML=h;$("backEdit").onclick=backToSetup;
 $("phase2").onclick=function(e){var bt=e.target.closest("button");if(!bt)return;var R2=asm();
  if(bt.dataset.dl==="json")saved();
  function copied(tx,what){var done=function(){if(bt._t)clearTimeout(bt._t);else{bt._o=bt.innerHTML;bt.style.minWidth=bt.offsetWidth+"px"}
    bt.innerHTML=ic("check","sm")+"Copied";pop(bt.querySelector(".ic"));toast("Copied "+what,"check");bt._t=setTimeout(function(){bt.innerHTML=bt._o;bt.style.minWidth="";bt._t=null},1600)};
   window.__pbLastCopy=tx;if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(tx).then(done,done);else done()}
  function typ(n){return /\.json$/.test(n)?"application/json":"text/markdown;charset=utf-8"}
  if(bt.dataset.cp==="bot")copied(R2.bot,"the bot prompt");
  if(bt.dataset.dl==="bot"){saveBlob(new Blob([R2.bot],{type:"text/markdown;charset=utf-8"}),botN);toast("Downloaded "+botN,"check")}
  if(bt.dataset.cpf)copied(R2.files[bt.dataset.cpf],bt.dataset.cpf);
  if(bt.dataset.dlf){var n=bt.dataset.dlf;saveBlob(new Blob([R2.files[n]],{type:typ(n)}),n);toast("Downloaded "+n,"check")}
  if(bt.dataset.dl==="json"){var st={};for(var k in S)if(k!=="trail")st[k]=S[k];
   trimAll(st);
   saveBlob(new Blob([JSON.stringify({pb_setup:1,variant:S.v,scope:S.trail,settings:st,built:new Date().toISOString()},null,2)],{type:"application/json"}),c+"_"+S.v+"_setup.json");toast("Settings saved","check")}
  if(bt.dataset.dl==="zip"){saveBlob(new Blob([R2.zip()],{type:"application/zip"}),R2.zipName);toast("Downloaded "+R2.zipName,"check")}}}
/* after a saved setup is read: own steps lose their typed numbers, and a "Recover overdue EMIs" file from before its rebuild keeps
   every choice whose meaning is clear. Returns the names of the choices that have no place in the bot any more. */
function npaLoaded(id,b,o){var left=[];PB_ENGINE[id].schema.forEach(function(f){var k=f.key,j=b[k];if(f.type==="journey"&&j&&j.mode==="custom"){if(!b["_j_"+k])b["_j_"+k]=(j.steps||[]).join("\n");j.steps=PB_JOURNEY.steps(b["_j_"+k])}});
 if(id!=="npa_stabilize"||"stab_settlement" in o)return left;
 var tm=function(v){var m=String(v||"").match(/^(\d{1,2}):(\d{2})$/);return m&&+m[1]<24&&+m[2]<60&&+m[2]%15===0?(m[1].length<2?"0":"")+m[1]+":"+m[2]:""},no=function(c,n){if(c)left.push(n)},has=function(k){return typeof o[k]==="string"&&!!o[k].trim()};
 if(has("link_channels")){var w=/whats\s*app/i.test(o.link_channels),s=/sms|text message/i.test(o.link_channels),x=o.link_channels.replace(/whats\s*app|sms|text message|\b(only|and|or|both)\b|[\s,&+\/.]/gi,"");if((w||s)&&!x)b.stab_link_channels=w&&s?"both":w?"whatsapp":"sms";else no(true,"where the link is sent")}
 if(o.bureau_word==="CIBIL"){b.stab_bureau_word="CIBIL";b.stab_bureau_script="other"}else no(has("bureau_word")&&o.bureau_word!=="सिबिल","word for the credit record");
 if(o.mod_stab_settlement_offer===true)b.stab_settlement="offer";else if(o.settlement_request_reply==="team_callback"){b.stab_settlement="team";b.team_callback_time="24_48"}
 if(o.operating_model==="branchless"){b.pay_branch=false;b.help_target="care"}
 else if(has("branch_open")||has("branch_close")){var a=tm(o.branch_open),z=tm(o.branch_close);if(a&&z&&a<z){b.stab_branch_open=a;b.stab_branch_close=z}}   /* that bot never said its branch timings: kept for when someone turns them on */
 no(o.pay_bbps===true,"Bill Payments");no(o.pay_app===true,"your own app");no(o.link_journey&&o.link_journey.mode==="custom","your payment-page steps");
 no(o.language_switch==="auto_detect","switching to English on its own");no(o.path_e_death_cert===false,"death certificate choice");no(o.loan_digits_source==="variable","loan digits sent by the dialler");
 no(o.keys_include_other_text===true,"free-text reason field");no(o.runtime_aliases&&Object.keys(o.runtime_aliases).length,"dialler variable names");return left}
window.__pbCfg=function(){return isN()?npaCfg():ecfg()};
