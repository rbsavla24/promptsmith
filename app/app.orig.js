(function(){
"use strict";
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}
var ICON={check:'<path d="M5 12.5l4.5 4.5L19 7.5"/>',lock:'<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',search:'<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',plus:'<path d="M12 5v14M5 12h14"/>',arrowR:'<path d="M5 12h14M13 6l6 6-6 6"/>',arrowL:'<path d="M19 12H5M11 6l-6 6 6 6"/>',right:'<path d="M9 6l6 6-6 6"/>',down:'<path d="M6 9l6 6 6-6"/>',up:'<path d="M6 15l6-6 6 6"/>',sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/>',moon:'<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',copy:'<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',download:'<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',file:'<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>',zip:'<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M11 5h2M11 8h2M11 11h2M10.5 14h3v3h-3z"/>',save:'<path d="M5 4h11l3 3v13H5z"/><path d="M8 4v5h7V4M8 20v-6h8v6"/>',eye:'<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',close:'<path d="M6 6l12 12M18 6L6 18"/>',info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',alert:'<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5h.01"/>',shield:'<path d="M12 3l7 3v5.5c0 4.5-3 8-7 9.5-4-1.5-7-5-7-9.5V6z"/><path d="M9 12l2 2 4-4"/>',panelR:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16M8 10l2 2-2 2"/>',spark:'<path d="M12 4v4M12 16v4M4 12h4M16 12h4M6.5 6.5l2.5 2.5M15 15l2.5 2.5M6.5 17.5L9 15M15 9l2.5-2.5"/>'};
function ic(n,c){return '<svg class="ic'+(c?" "+c:"")+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'+ICON[n]+'</svg>'}
var toastT;function toast(m,icon){var t=$("toast");t.innerHTML=(icon?ic(icon):"")+"<span>"+esc(m)+"</span>";t.classList.add("on");clearTimeout(toastT);toastT=setTimeout(function(){t.classList.remove("on")},Math.max(2200,45*String(m).length))}

/* ================= Motion ================= */
/* Motion has three jobs: show what a change did, confirm an action registered, keep people oriented.
   Durations come from the --dur-* tokens, so prefers-reduced-motion is handled in CSS. */
var RM=matchMedia("(prefers-reduced-motion: reduce)"),D={},EASE={};
function readMotion(){var cs=getComputedStyle(document.documentElement);
 function ms(n){return parseFloat(cs.getPropertyValue(n))||0}
 D={1:ms("--dur-1"),2:ms("--dur-2"),3:ms("--dur-3"),oin:ms("--dur-overlay-in"),drawer:ms("--dur-drawer-in"),flash:ms("--dur-flash"),hold:120};
 EASE={std:cs.getPropertyValue("--ease-standard").trim(),out:cs.getPropertyValue("--ease-out").trim(),inn:cs.getPropertyValue("--ease-in").trim()}}
readMotion();(RM.addEventListener?RM.addEventListener("change",readMotion):RM.addListener(readMotion));
function calm(){return RM.matches}
function play(el,kf,o){o=o||{};if(!el||!el.animate)return null;
 return el.animate(kf,{duration:o.duration!=null?o.duration:D[2],easing:o.easing||EASE.out,fill:o.fill||"none"})}
/* overlay entrance: under reduced motion it becomes an opacity-only fade */
function enter(el,kf){if(calm())return play(el,[{opacity:0},{opacity:1}],{duration:D.oin,easing:"linear"});return play(el,kf,{duration:D.oin})}
/* re-run a CSS class animation on an element that persists between renders */
function retrigger(el,cls){if(!el)return;el.classList.remove(cls);void el.offsetWidth;el.classList.add(cls)}
function pop(el){if(el&&!calm())play(el,[{transform:"scale(.6)",opacity:0},{transform:"none",opacity:1}])}
/* view change: DOM and focus change synchronously; only the entering view fades in (and rises when moving forward) */
function navigate(fn,dir){var el=fn();if(!el||calm())return;
 play(el,[{opacity:0,transform:dir==="back"?"none":"translateY(8px)"},{opacity:1,transform:"none"}],{duration:D[2]})}

/* ================= Data & logic carried over from v2 unchanged ================= */
/* ---------------- Variants — same tree and names as the Bench ---------------- */
var V={
 up4:{fam:"UP",name:"Post-Due UP · Bucket X",row:"Bucket X · v4.0",dpd:"1–30",flags:[],why:"No prior PTP · DPD 1–30",field:false,legal:false},
 upb2:{fam:"UP",name:"Post-Due UP · Bucket 2 (+Field)",row:"Bucket 2 (+Field) · v4.0",dpd:"31–60",flags:["field-visit"],why:"No prior PTP · DPD 31–60 · field-visit lever",field:true,legal:false},
 upb3:{fam:"UP",name:"Post-Due UP · Bucket 3 (+Field +Legal)",row:"Bucket 3 (+Field +Legal) · v4.0",dpd:"61–90",flags:["field-visit","legal"],why:"No prior PTP · DPD 61–90 · field + legal levers",field:true,legal:true},
 bx:{fam:"BPTP",name:"BPTP Ultra Pushy · Bucket X",row:"Bucket X",dpd:"1–30",flags:[],why:"Broken PTP · DPD 1–30",field:false,legal:false},
 b2v2:{fam:"BPTP",name:"BPTP Ultra Pushy · Bucket 2 (+Field)",row:"Bucket 2 (+Field) · v2.0",dpd:"31–60",flags:["field-visit"],why:"Broken PTP · DPD 31–60",field:true,legal:false},
 b3:{fam:"BPTP",name:"BPTP Ultra Pushy · Bucket 3 (+Field +Legal)",row:"Bucket 3 (+Field +Legal) · v3.0",dpd:"61–90",flags:["field-visit","legal"],why:"Broken PTP · DPD 61–90",field:true,legal:true},
 pdmNN:{fam:"PDM",pane:"paynow",name:"PDM · NACH not registered + on-call payment",row:"PDM Non-NACH w/ PL",dpd:"pre-due",flags:["pay-link"],why:"No mandate · pay-now on the call + NACH-registration pitch",scope:{nach:false},scoped:["nach"]},
 pdmLR:{fam:"PDM",pane:"maintain",name:"PDM · Low risk",row:"PDM LR",dpd:"pre-due",flags:["maintain"],why:"NACH registered · low risk · mandate auto-debits, no in-call payment",scope:{hr:false},scoped:["hr"]},
 pdmHR:{fam:"PDM",pane:"maintain",name:"PDM · High risk",row:"PDM HR no PL",dpd:"pre-due",flags:["high-risk"],why:"NACH registered · high risk · bounce-history mention, no in-call payment",scope:{hr:true},scoped:["hr"]},
 pdmHRP:{fam:"PDM",pane:"paynow",name:"PDM · High risk + on-call payment",row:"PDM HR w/ PL",dpd:"pre-due",flags:["high-risk","pay-link"],why:"NACH registered · high risk · co-guided pay-now on the call",scope:{hr:true,nach:true},scoped:["hr","nach"]}
};
var FAMS=[{id:"UP",name:"Post-Due · Ultra Pushy",sub:"Post-due UP · 1–30 / 31–60 / 61–90",ids:["up4","upb2","upb3"]},
 {id:"BPTP",name:"BPTP · Ultra Pushy",sub:"Broken payment promise · 1–30 / 31–60 / 61–90",ids:["bx","b2v2","b3"]},
 {id:"PDM",name:"Pre-Due · PDM",sub:"Pre-due reminder · pre-due",ids:["pdmNN","pdmLR","pdmHR","pdmHRP"]}];

/* ---------------- New build questions — verbatim from the Bench ---------------- */
var STEPS={
 when:{q:"What kind of call is this?",h:"Where the account sits relative to its due date.",o:[["pre","Pre-due","Before the due date — reminder, not collection"],["post","Post-due","After the due date — collection"]]},
 nach:{q:"Is a NACH mandate registered?",h:"Pre-due has no DPD band and no PTP history. The mandate is what decides whether the call can rely on auto-debit.",o:[["yes","Yes — NACH registered","Auto-debit will attempt on the due date"],["no","No mandate","Pay on the call, plus a NACH-registration pitch"]]},
 risk:{q:"How risky is repayment?",h:"Drives whether the bot mentions bounce history and how firmly it pushes.",o:[["low","Low risk","Warm reminder · clean repayment history"],["high","High risk","One concerned bounce mention · firmer push"]]},
 oncall:{q:"Collect payment on the call?",h:"High-risk pre-due can either wait for the mandate or co-guide a pay-now link.",o:[["no","No — rely on the mandate","Maintain-balance reminder only"],["yes","Yes — co-guide pay-now","Pay-now link on the call"]]},
 ptp:{q:"Is there a prior promise-to-pay that was broken?",h:"A broken PTP routes to the BPTP family rather than the standard Ultra-Pushy line.",o:[["yes","Yes — PTP was broken","BPTP family"],["no","No prior PTP","Standard Post-Due UP family"]]},
 dpd:{q:"How many days past due?",h:"Days past due decides the bucket, and with it the field-visit and legal levers.",o:[["1-30","DPD 1–30","Bucket X — no field, no legal"],["31-60","DPD 31–60","Bucket 2 — field-visit lever"],["61-90","DPD 61–90","Bucket 3 — field + legal levers"]]}};
var TRAIL={when:{pre:"Pre-due",post:"Post-due"},nach:{yes:"NACH registered",no:"No mandate"},risk:{low:"Low risk",high:"High risk"},oncall:{no:"Mandate only",yes:"Pay on call"},ptp:{yes:"Broken PTP",no:"No prior PTP"},dpd:{"1-30":"DPD 1–30","31-60":"DPD 31–60","61-90":"DPD 61–90"}};
function nextStep(a){if(!a.when)return"when";if(a.when==="pre"){if(!a.nach)return"nach";if(a.nach==="no")return null;if(!a.risk)return"risk";if(a.risk==="low")return null;if(!a.oncall)return"oncall";return null}
 if(!a.ptp)return"ptp";if(!a.dpd)return"dpd";return null}
function resolve(a){if(a.when==="pre"){if(a.nach==="no")return"pdmNN";if(a.risk==="low")return"pdmLR";return a.oncall==="yes"?"pdmHRP":"pdmHR"}
 var i={"1-30":0,"31-60":1,"61-90":2}[a.dpd];return a.ptp==="yes"?["bx","b2v2","b3"][i]:["up4","upb2","upb3"][i]}

function fresh(id){var v=V[id],pdm=v.fam==="PDM";
 var s={v:id,entity:"",agent:"",entity_en:"",pdesc:"",namevar:"callee_name",spl:true,
  link:!pdm,branch:!pdm,app:true,lc:pdm?"WhatsApp":"SMS",resend:"1",journey:"default",bo:"10",bc:"14",appname:"",
  field:!!v.field,legal:!!v.legal,cash:false,accept:"on",ceil:"2",gw:true,pm:"emi",vehicle:false,
  hr:false,nach:true,weekend:false,bankbr:true,last4:true,
  escB:true,escT:true,escS:false,sup:"",signoff:{}};
 if(pdm)s.pm="none";
 s.jsteps="";s.clocal="";
 /* the engine's own defaults (Bench parity) win for every key it knows */
 var ed=PB_ENGINE[id].defaults||{};for(var dk in ed)if(dk in s)s[dk]=ed[dk];
 if(ed.client_local!=null)s.clocal=ed.client_local;
 if(v.scope)for(var k in v.scope)s[k]=v.scope[k];
 return s}
function hasLocal(){return V[S.v].fam!=="UP"}

var TR0={up4:"Post-due › No prior PTP › DPD 1–30",upb2:"Post-due › No prior PTP › DPD 31–60",upb3:"Post-due › No prior PTP › DPD 61–90",bx:"Post-due › Broken PTP › DPD 1–30",b2v2:"Post-due › Broken PTP › DPD 31–60",b3:"Post-due › Broken PTP › DPD 61–90",
 pdmNN:"Pre-due › No mandate",pdmLR:"Pre-due › NACH registered › Low risk",pdmHR:"Pre-due › NACH registered › High risk › Mandate only",pdmHRP:"Pre-due › NACH registered › High risk › Pay on call"};
var EN=["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine"],HIH=["बारह","एक","दो","तीन","चार","पाँच","छह","सात","आठ","नौ","दस","ग्यारह","बारह"];
function spoken(v){var d=String(v).replace(/\D/g,"");return d.split("").map(function(c){return EN[+c]}).join(" ")}
function hHi(h){h=+h;var p=h<12?"सुबह":h<16?"दोपहर":h<20?"शाम":"रात";return p+" "+HIH[h%12||12]+" बजे"}
function hEn(h){h=+h;return (h%12||12)+(h<12?" AM":" PM")}
var LBL={link:"Payment link",branch:"Branch",app:"Client app",gw:"In-call payment link",field:"Field-visit lever",legal:"Legal lever",cash:"Cash-at-home pickup",vehicle:"Vehicle",accept:"Deferral handling",ceil:"PTP ceiling",pm:"Partial payment mode",escB:"Nearest branch",escT:"Toll-free",escS:"Supervisor callback",spl:"Say product label",namevar:"Customer name variable",lc:"Link delivery channel",journey:"Payment journey",hr:"High-risk posture",nach:"NACH active",weekend:"Weekend due-date note",bankbr:"Say bank branch name",last4:"Say bank account last-4",jsteps:"Journey steps",clocal:"Client-specific additions"};
function labelOf(k){return LBL[k]||k}
function signs(){var p=[],v=V[S.v],ks=v.fam==="PDM"?["vehicle","last4"]:["legal","cash","vehicle"];ks.forEach(function(k){if(S[k]&&!S.signoff[k]&&(k!=="legal"||v.legal))p.push(labelOf(k))});return p}
/* ---------------- Real engine (PB_ENGINE, lifted from the Bench) ---------------- */
var NICE={link_enabled:"Payment link",ch_app:"Client app",app_pay:"Client app",ch_branch:"Branch",partial_salvage:"Part payment",partial_any:"Any-amount part payment",gateway_incall:"In-call payment link",
 field_visit:"Field-visit lever",legal_threat:"Legal lever",accept_ptp:"Deferral handling",cash_at_home:"Cash at home",vehicle:"Vehicle",esc_branch:"Nearest branch",esc_tollfree:"Toll-free",esc_supervisor:"Supervisor",
 say_product_label:"Say product label",high_risk:"High risk",nach_active:"NACH active",weekend_due:"Weekend note",say_bank_branch:"Bank branch",say_bank_last4:"Account last-4",custom_journey:"Client journey"};
function niceOf(f){return NICE[f]||(f.charAt(0).toUpperCase()+f.slice(1)).replace(/_/g," ")}
/* one check for every phone number a customer is told to call (all bots): Hindi digits become 0-9; spaces, dashes, dots, brackets and a leading + are fine;
   anything else is an error with a message, never silently a different number */
function numClean(v){return String(v==null?"":v).replace(/[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]/g,"").replace(/[\u0966-\u096f]/g,function(c){return String(c.charCodeAt(0)-0x966)}).replace(/[\u2010-\u2015\u2212]/g,"-").trim()}
function numErr(v){var s=numClean(v),d=s.replace(/\D/g,""),g;if(!s)return"";
 if(!/^\(?\+?[\d\s().-]*$/.test(s))return"Enter one number, using digits only. No words, extension or second number.";
 g=s.replace(/^\(?(?:\+|00)91\)?[\s.-]*/,"").replace(/^(?:91|0)[\s.-]+/,"").split(/[^\d]+/).filter(Boolean);
 if(d.length>(/^\(?(?:\+|00)/.test(s)?15:13)||/\d.*\(\d+\)$/.test(s)||(g.length>1&&g.some(function(x){return x.length>=10})))return"Enter only one number, without an extension.";
 /* a complete number with a short piece after it (an extension, or the other line of a pair), two short codes, a date */
 var z=g.length-1,n=g.slice(0,z).join("").length;if(z>0&&n>=10&&g[z].length<=5||z===1&&g.every(function(x){return/^1\d{2,4}$/.test(x)})&&!/^18[06]0/.test(g[0])||/^(19|20)\d\d\D(0?[1-9]|1[0-2])\D([0-2]?\d|3[01])$/.test(s)||/^\d{1,2}\D\d{1,2}\D(19|20)\d\d$/.test(s))return"Enter only one number, without an extension.";
 return d.length<3?"Enter the full number.":""}
function numUse(v){return numErr(v)?"":numClean(v)}
function trimAll(o){for(var k in o)if(typeof o[k]==="string")o[k]=o[k].trim();return o}
function ecfg(){var c={};for(var k in S)if(k!=="signoff"&&k!=="trail"&&k!=="v")c[k]=S[k];c.client_local=S.clocal;
 c.sup=numUse(S.sup).replace(/\D/g,"");return trimAll(c)}
var ACACHE={k:null,r:null},BCACHE={};
function asm(){var c=ecfg(),k=S.v+"\u0000"+JSON.stringify(c);if(ACACHE.k!==k){ACACHE.k=k;ACACHE.r=PB_ENGINE[S.v].assemble(c);BCACHE={}}return ACACHE.r}
var VALK={entity_name:"entity",agent_name:"agent",entity_name_en:"entity_en",product_desc:"pdesc",app_name:"appname",support_number:"sup"};
/* null = not a typed value; "" = highlight only (never missing); else the field to add */
function valField(k){if(VALK[k])return VALK[k];if(/^support_(number_)?spoken|^support_number_/.test(k))return"sup";if(/^branch_hours/.test(k))return"";return null}
function bodyOf(t){var a=String(t||"").split("<!-- BODY-START -->\n");return a.length<2?null:a[1].split("\n<!-- BODY-END -->")[0]}
function stripMarks(s){return s.replace(/\u0004[^\u0003\u0011]*[\u0003\u0011]/g,"").replace(/[\u0001\u0004][^\u0002]*\u0002/g,"").replace(/\u0007\w+\u0008/g,"").replace(/[\u0003\u0011\u000e\u000f]/g,"")}
/* Resolve the engine template with the engine's own flags + params, wrapping every conditional part in markers.
   The markers are stripped and the result compared with assemble(): the preview only shows parts when it matches. */
function markRender(tpl,D,P,showDel){var b=bodyOf(tpl);if(b==null)return null;
 var toks=b.split(/(\[\[(?:IF|ELSE|ENDIF) \w+\]\])/),out=[],st=[],ord=0,kept=[],rem=0;
 function inact(){var n=0,i=-1;for(var j=0;j<st.length;j++)if(!st[j].act){n++;if(i<0)i=j}return{n:n,i:i}}
 function closeArm(fr,hasElse){var ia=inact();   /* fr is already popped/at top; ancestors = st without fr */
  var anc=st.slice(0,st.length-1).every(function(x){return x.act});if(!anc)return;
  var on=!!D[fr.f];
  if(fr.act){var body=out.slice(fr.idx+1).join(""),plain=stripMarks(body);
   if(!plain.trim()){out[fr.idx]="";return}
   var key=fr.f+(on?"1":"0")+"_"+fr.ord,nm=niceOf(fr.f)+((hasElse||!on)?(on?" \u00b7 on":" \u00b7 off"):""),blk=plain.indexOf("\n")>=0;
   out[fr.idx]="\u0001"+key+"|"+(blk?"b":"i")+"|"+nm+"\u0002";out.push(blk?"\u0003":"\u0011");kept.push(key)}
  else{var d=fr.buf.join("");if(!d.trim())return;rem++;
   if(showDel){var blk2=d.indexOf("\n")>=0;out.push("\u0004"+fr.f+(on?"0":"1")+"_"+fr.ord+"|"+(blk2?"b":"i")+"|Removed \u00b7 used when "+niceOf(fr.f)+" is "+(on?"off":"on")+"\u0002"+d+(blk2?"\u0003":"\u0011"))}}}
 for(var x=0;x<toks.length;x++){var t=toks[x],m=t.match(/^\[\[(IF|ELSE|ENDIF) (\w+)\]\]$/);
  if(!m){var ia=inact();if(!ia.n)out.push(t);else if(ia.n===1)st[ia.i].buf.push(t);continue}
  if(m[1]==="IF"){var fr={f:m[2],act:!!D[m[2]],ord:ord++,buf:[],idx:-1};st.push(fr);if(fr.act){fr.idx=out.length;out.push("")}}
  else{var top=st[st.length-1];if(!top||top.f!==m[2])return null;
   closeArm(top,m[1]==="ELSE");
   if(m[1]==="ELSE"){top.act=!top.act;top.buf=[];top.idx=-1;if(top.act){top.idx=out.length;out.push("")}}
   else st.pop()}}
 if(st.length)return null;
 var s=out.join("");
 for(var i=0;i<6;i++){var prev=s;for(var k in P){if(typeof P[k]!=="string")continue;var tok="{{"+k+"}}";if(s.indexOf(tok)<0)continue;
   var v=P[k],fk=valField(k),rep=fk===null?v:v===""?(fk?"\u0007"+fk+"\u0008":""):"\u000e"+v+"\u000f";s=s.split(tok).join(rep)}if(s===prev)break}
 return{s:s,kept:kept,rem:rem}}
function build(which,html,showDel){var ck=which+(html?"h":"p")+(showDel?"d":""),c=BCACHE[ck],r=asm();if(c&&BCACHE.k===ACACHE.k)return c;
 if(BCACHE.k!==ACACHE.k)BCACHE={k:ACACHE.k};
 var real=which==="bot"?r.bot:r.analyzer,E=PB_ENGINE[S.v],res={plain:real,kept:[],rem:0,miss:{},exact:false};
 if(real){var D={};var P=r.params||{};for(var k in P)D[k]=P[k];for(var k2 in r.flags||{})D[k2]=r.flags[k2];
  var mr=null;try{mr=markRender(which==="bot"?E.templates.bot:E.templates.analyzer,D,P,!!showDel)}catch(e){mr=null}
  if(mr){var cands=[mr.s];if(S.namevar==="customer_name")cands.unshift(mr.s.split("@{{callee_name}}").join("@{{customer_name}}"));
   for(var ci=0;ci<cands.length;ci++){var st=stripMarks(cands[ci]);
    if(st===real||(st.length<real.length&&real.slice(0,st.length)===st&&/^\n\n===== CLIENT_LOCAL/.test(real.slice(st.length)))){
     res.marked=cands[ci]+real.slice(st.length);res.kept=mr.kept;res.rem=mr.rem;res.exact=true;break}}}}
 if(!html){BCACHE[ck]=res;return res}
 var src=res.exact?res.marked:real,MISSL={agent:"agent’s name",entity:"client name",entity_en:"client name in English",appname:"app name",sup:"support number",pdesc:"product"};
 src.replace(/\u0007(\w+)\u0008/g,function(_,k){res.miss[k]=1});
 var hx=esc(src).replace(/@\{\{([\w.]+)\}\}/g,'<span class="rt">@{{$1}}</span>')
  .replace(/\u0007(\w+)\u0008/g,function(_,k){return'<button class="miss" data-focus="'+k+'">'+ic("plus")+'Add '+(MISSL[k]||k)+'</button>'})
  .replace(/\u000e/g,'<span class="val">').replace(/\u000f/g,"</span>")
  .replace(/\n+\u0003/g,"\u0003")
  .replace(/^((?:[\u0001\u0004][^\u0002]*\u0002|[\u0003\u0011])*)#{1,6} (.*)$\n?/gm,"$1<h3>$2</h3>").replace(/\n+(<h3>)/g,"$1").replace(/(<\/h3>)\n+/g,"$1")
  .replace(/\u0003\n/g,"\u0003")
  .replace(/\u0001(\w+)\|b\|([^\u0002]*)\u0002\n?/g,'<span class="blk" data-k="$1" title="$2"><span class="blk-tag">$2</span>')
  .replace(/\u0004(\w+)\|b\|([^\u0002]*)\u0002\n?/g,'<span class="blk del" data-k="$1" title="$2"><span class="blk-tag">$2</span>')
  .replace(/\u0001(\w+)\|i\|([^\u0002]*)\u0002/g,'<span class="blk in" data-k="$1" title="$2">')
  .replace(/\u0004(\w+)\|i\|([^\u0002]*)\u0002/g,'<span class="blk in del" data-k="$1" title="$2">')
  .replace(/[\u0003\u0011]/g,"</span>")
  .replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/\n{3,}/g,"\n\n");
 if(!real)hx='<p class="help">'+esc(r.error||"Nothing to show yet.")+'</p>';
 res.html=hx;BCACHE[ck]=res;return res}
/* Bench-wording blockers → the field each one points to */
function blockKey(m){return /spoken/.test(m)?"entity":/^Agent/.test(m)?"agent":/English/.test(m)?"entity_en":/^Product/.test(m)?"pdesc":/app name/i.test(m)?"appname":/[Ss]upport number/.test(m)?"sup":/journey/i.test(m)?"jsteps":/payment channel/.test(m)?"sec-pay":/[Ee]scalation/.test(m)?"sec-esc":"sec-basics"}

/* ================= Plain-language copy (new) ================= */
var PLAIN={up4:"Overdue 1–30 days",upb2:"Overdue 31–60 days",upb3:"Overdue 61–90 days",bx:"Missed promise · overdue 1–30 days",b2v2:"Missed promise · overdue 31–60 days",b3:"Missed promise · overdue 61–90 days",
 pdmNN:"No auto-debit — pay on the call",pdmLR:"Auto-debit set up · low risk",pdmHR:"Auto-debit set up · high risk",pdmHRP:"High risk · pay on the call"};
var FAMDESC={UP:"Overdue EMIs where the customer hasn't made an earlier promise to pay. The bot gets firmer, and has more to say, as days past due go up.",
 BPTP:"The customer promised to pay and the payment hasn't arrived. The bot raises the promise once, factually — never as an accusation.",
 PDM:"Friendly reminders before the due date. No overdue or penalty language; the mandate decides whether payment happens on the call."};
var WHY={up4:"No earlier promise to pay, 1–30 days past due. No field or legal levers.",upb2:"No earlier promise to pay, 31–60 days past due. The bot may mention a field visit.",upb3:"No earlier promise to pay, 61–90 days past due. Field-visit and legal levers are available.",
 bx:"A promise to pay was missed, 1–30 days past due.",b2v2:"A promise to pay was missed, 31–60 days past due. The bot may mention a field visit.",b3:"A promise to pay was missed, 61–90 days past due. Field-visit and legal levers are available.",
 pdmNN:"No NACH mandate, so the bot helps the customer pay now and suggests registering NACH.",pdmLR:"NACH is registered and the account is low risk. A warm reminder to keep the balance ready.",pdmHR:"NACH is registered and the account is high risk. One concerned mention of the earlier bounce.",pdmHRP:"NACH is registered, high risk, and the bot helps the customer pay now on the call."};
var FLAGW={"field-visit":"Field visit",legal:"Legal notice","pay-link":"Pay on call","high-risk":"High risk",maintain:"Maintain balance"};
var STEPLBL={when:"Call type",nach:"Auto-debit (NACH)",risk:"Risk",oncall:"Payment on the call",ptp:"Earlier promise",dpd:"Days past due"};
function dpdLabel(v){return v.dpd==="pre-due"?"Before due date":"DPD "+v.dpd}

/* ================= Theme ================= */
/* An explicit choice is remembered; otherwise the app follows the OS scheme, live. */
var THEME_KEY="pb-theme",mqDark=matchMedia("(prefers-color-scheme: dark)");
function savedTheme(){try{var t=localStorage.getItem(THEME_KEY);return t==="dark"||t==="light"?t:null}catch(e){return null}}
var root=document.documentElement,theme=savedTheme()||(mqDark.matches?"dark":"light");
function applyTheme(){root.classList.add("no-motion");   /* switch in one frame: no patchwork of colour transitions */
 root.setAttribute("data-theme",theme);var b=$("themeBtn");b.innerHTML=ic(theme==="dark"?"sun":"moon");b.setAttribute("aria-label","Switch to "+(theme==="dark"?"light":"dark")+" theme");b.title=b.getAttribute("aria-label");
 void document.body.offsetHeight;root.classList.remove("no-motion")}
$("themeBtn").onclick=function(){theme=theme==="dark"?"light":"dark";try{localStorage.setItem(THEME_KEY,theme)}catch(e){}applyTheme()};
(mqDark.addEventListener?mqDark.addEventListener("change",onOsTheme):mqDark.addListener(onOsTheme));
function onOsTheme(e){if(savedTheme())return;theme=e.matches?"dark":"light";applyTheme()}
applyTheme();

/* ================= Leaving a setup, Back and Forward, double-clicks: shared by every screen ================= */
/* One click, one action. The second click of a double-click is dropped, before any handler sees it, when another control has
   come under the pointer or the screen has changed since the first. The same control (also after its part was redrawn),
   text selection and the keyboard (detail 0) go through. */
var CK={t:0};
function ctlOf(t){t=t&&t.closest?t.closest("a,button,label,input,select,textarea,summary,[role=button],[role=tab],[role=radio]"):null;return t&&t.tagName==="LABEL"&&t.control||t}
function ctlKey(c){if(!c)return"";var a=[c.tagName,c.id,c.name||"",/^(radio|checkbox)$/.test(c.type)?c.value:""];for(var k in c.dataset)a.push(k+"="+c.dataset[k]);
 if(!c.id){var p=c.parentElement&&c.parentElement.closest("[id],[data-i]");a.push(p?p.id+"/"+(p.dataset.i||""):"",c.textContent.trim())}return a.join("|")}
function oneClick(e){if(!e.detail)return;var c=ctlOf(e.target),now=Date.now(),s=JSON.stringify(scr());
 if(!(CK.t&&(e.detail>1||e.isTrusted&&now-CK.t<400&&Math.abs(e.clientX-CK.x)<8&&Math.abs(e.clientY-CK.y)<8))){if(e.type==="click")CK={n:c,k:ctlKey(c),s:s,t:now,x:e.clientX,y:e.clientY};return}
 if(s===CK.s&&(c===CK.n||c&&CK.n&&ctlKey(c)===CK.k)){if(e.type==="click")CK.t=now;return}
 e.preventDefault();e.stopImmediatePropagation()}
["mousedown","click"].forEach(function(t){window.addEventListener(t,oneClick,true)});
/* The browser's Back and Forward move between PromptSmith's own screens. An entry holds only which screen it is, never a typed value */
var GEN=Date.now(),WZ=GEN,HX=(function(){var h=null;try{h=history.state}catch(e){}return{n:h&&h.ps?h.n:0,l:[],busy:0,late:0,t:0}})();
function scr(){return view==="nb"?{v:"nb",w:WZ,a:A}:view==="cfg"?{v:"cfg",g:GEN,p:phase}:{v:view}}
function hist(){if(HX.busy){HX.late=1;return}var s=JSON.parse(JSON.stringify(scr())),k=JSON.stringify(s),i=HX.n;if(JSON.stringify(HX.l[i])===k)return;
 while(--i>=0)if(HX.l[i]&&JSON.stringify(HX.l[i])===k){hgo(i);return}   /* a step back on the page is a step back in the browser too */
 HX.l.length=HX.n+1;HX.l[++HX.n]=s;try{history.pushState({ps:1,n:HX.n,s:s},"")}catch(e){}}
function hgo(i){var d=i-HX.n;HX.n=i;HX.busy=1;HX.t=setTimeout(hdone,600);try{history.go(d)}catch(e){}}
function hdone(){clearTimeout(HX.t);HX.busy=0;if(HX.late){HX.late=0;hist()}}
window.addEventListener("popstate",function(e){var h=e.state;if(!h||!h.ps)return;var was=HX.n,own=HX.busy,s=h.s;HX.n=h.n;HX.l[h.n]=s;
 if(own||JSON.stringify(s)===JSON.stringify(scr())){hdone();return}
 if(s.v==="cfg"){var gone=!S||s.g!==GEN;   /* that setup was discarded or replaced: step over it */
  if(gone&&h.n<was){if(h.n>0){history.back();return}s={v:"home"}}
  else if(gone){var j=h.n+1,x;while((x=HX.l[j])&&x.v==="cfg"&&(!S||x.g!==GEN))j++;if(x)history.go(j-h.n);else hgo(was);return}
  else if(s.p===2&&blockers().length){hgo(was);if(view==="cfg")goReview();return}}
 navigate(function(){var f;
  if(s.v==="nb"){A=JSON.parse(JSON.stringify(s.a));WZ=s.w;show("nb");drawNB();return $("v-nb")}
  if(s.v==="cfg"){var p=phase;phase=s.p;if(view!=="cfg")show("cfg");if(p!==s.p)setPhase(s.p);f=$(s.p===2?"rvH":"cfgH")}
  else{show(s.v);f=$({home:"homeH",tr:"trH",set:"setT"}[s.v])}
  if(f)f.focus({preventScroll:true});return $("v-"+view)},"back")});
/* Typed or changed since the setup was opened, loaded or saved as a Bot-Config */
var BASE="",BASE0=null;
function snap(){var o={};for(var k in S)if(k!=="trail"&&k!=="_adv")o[k]=S[k];return JSON.stringify(o)}
function dirty(){return !!S&&snap()!==BASE}
function saved(){BASE0=BASE;BASE=snap()}
function unsaved(){if(BASE0!==null){BASE=BASE0;BASE0=null}}
window.addEventListener("beforeunload",function(e){if(dirty()){e.preventDefault();e.returnValue=""}});
/* two-step button: the first click asks, a separate second click does it; the second half of a double-click, or a key held down, is not a yes */
var ASKED=null;
function unask(){if(!ASKED)return;clearTimeout(ASKED.t);if(ASKED.el)ASKED.el.innerHTML=ASKED.h;if(ASKED.note)$("toast").classList.remove("on");ASKED=null}
function ask(b,el,html,note,fn){if(!dirty()){fn();return}
 if(ASKED&&ASKED.b===b){if(Date.now()-ASKED.at<700||window.event&&window.event.detail>1){ASKED.at=Date.now();return}unask();fn();return}
 unask();ASKED={b:b,el:el,h:el?el.innerHTML:"",note:note,at:Date.now(),t:setTimeout(unask,6000)};if(el)el.innerHTML=html;if(note)toast(note,"alert")}
function askNote(){return S?"“"+PLAIN[S.v]+"” isn’t saved. Download its Bot-Config to keep it":""}
function dropSetup(){if(dirty())S=null}
function change(){var b=$("chg");ask(b,b,"Discard and change","",function(){dropSetup();startWizard("back")})}

/* ================= State & navigation ================= */
var S=null,doc="bot",prevKept=null,phase=1,view="home",showDel=false;
function show(v){if(v==="cfg"&&!S)v="home";
 view=v;hist();unask();clearTimeout(nbT);["home","nb","cfg"].forEach(function(x){$("v-"+x).classList.toggle("on",x===v)});
 abarShow(v==="cfg"&&phase===1);closeDrawer(true);crumbs();window.scrollTo({top:0,behavior:"instant"})}
/* action bar rises in when it arrives (40%, so its buttons stay on screen and clickable from the first frame);
   leaving is instant (the next view fades in over it) */
function abarShow(on){var a=$("abar"),was=!a.hidden;a.hidden=!on;if(on&&!was&&!calm())play(a,[{transform:"translateY(40%)",opacity:0},{transform:"none",opacity:1}],{duration:D[3]})}
function crumbs(){var it=[["Your bots","home"]];
 if(view==="nb")it.push(["New bot"]);
 if(view==="cfg"){it.push([PLAIN[S.v],phase===2?"setup":null]);it.push([phase===2?"Review & build":"Set up"])}
 $("crumbs").innerHTML=it.map(function(x,i){var last=i===it.length-1;return '<li>'+(last?'<span aria-current="page">'+esc(x[0])+'</span>':x[1]?'<button data-crumb="'+x[1]+'">'+esc(x[0])+'</button>':'<span>'+esc(x[0])+'</span>')+'</li>'}).join("")}
$("crumbs").addEventListener("click",function(e){var b=e.target.closest("[data-crumb]");if(!b)return;if(b.dataset.crumb==="home")goHome();else backToSetup()});
function goHome(){navigate(function(){show("home");$("homeH").focus({preventScroll:true});return $("v-home")},"back")}
$("homeLink").onclick=function(){if(view==="home"||view==="nb"){goHome();return}
 ask(this,null,"",askNote()+". Click the logo again to discard it.",function(){dropSetup();goHome()})};
$("skip").onclick=function(e){e.preventDefault();var h=view==="home"?$("homeH"):view==="nb"?$("nbQ"):phase===2?$("rvH"):$("cfgH");if(h)h.focus()};

/* ================= Home ================= */
$("qIc").outerHTML=ic("search");
$("nbBtn").innerHTML=ic("plus")+"Start a new bot";
$("ldBtn").innerHTML=ic("file")+"Load a saved setup";$("ldBtn").onclick=function(){ask(this,this,ic("file")+"Discard and load",askNote(),function(){$("ldFile").click()})};
$("ldFile").addEventListener("change",function(){var f=this.files&&this.files[0];if(f)loadSetup(f);this.value=""});
/* lower-case and fold every dash (hyphen, en dash, minus…) to "-", so "31-60" finds "31–60" */
function norm(s){return String(s).toLowerCase().replace(/[\u2010-\u2015\u2212]/g,"-")}
/* keep number ranges such as "61–90" or "(+Field +Legal)" from breaking across lines */
function nw(s){return esc(s).replace(/(\S*\d[–-]\d+\S*|\(\+[^)]*\))/g,'<span class="nw">$1</span>')}
function drawReg(){var raw=$("q").value,q=norm(raw.trim()),h="",total=0;$("qX").hidden=!raw;
 FAMS.forEach(function(f){var ids=f.ids.filter(function(id){var v=V[id];if(!q)return true;
   return norm([PLAIN[id],v.name,v.row,v.why,f.name,dpdLabel(v)].concat(v.flags.map(function(x){return FLAGW[x]||x})).join(" ")).indexOf(q)>=0});
  if(!ids.length)return;total+=ids.length;
  h+='<section class="fam" aria-labelledby="fam-'+f.id+'"><div class="fam-h"><h2 id="fam-'+f.id+'">'+esc(f.name)+'</h2><span class="n">'+ids.length+(ids.length===1?" bot":" bots")+'</span></div><p class="d">'+FAMDESC[f.id]+'</p><div class="grid">';
  ids.forEach(function(id){var v=V[id];
   h+='<button class="vcard" data-open="'+id+'"><span class="vc-top"><span class="pill">'+dpdLabel(v)+'</span><span class="live"><i aria-hidden="true"></i>Live</span></span>'+
    '<span class="vc-title">'+nw(PLAIN[id])+'</span><span class="vc-team">'+nw(v.row)+'</span>'+
    (v.flags.length?'<span class="tags">'+v.flags.map(function(x){return'<span class="tag">'+(FLAGW[x]||x)+'</span>'}).join("")+'</span>':'')+
    '<span class="vc-go">Set up'+ic("arrowR","sm")+'</span></button>'});
  h+='</div></section>'});
 if(!total)h='<div class="card empty"><p>No bots match “'+esc(raw.trim())+'”.</p><p style="margin-top:8px"><button class="link" id="qClear">Clear the search</button></p></div>';
 $("reg").innerHTML=h;$("regCount").textContent=q?total+(total===1?" match":" matches"):"10 live bots"}
$("q").addEventListener("input",drawReg);
$("qX").innerHTML=ic("close","sm");$("qX").onclick=function(){$("q").value="";drawReg();$("q").focus()};
$("reg").addEventListener("click",function(e){if(e.target.id==="qClear"){$("q").value="";drawReg();$("q").focus();return}
 var r=e.target.closest("[data-open]");if(r)ask(r,r.querySelector(".vc-go"),"Discard and set up"+ic("arrowR","sm"),askNote(),function(){openCfg(r.dataset.open,null)})});

/* ================= New bot wizard ================= */
var A={},nbT,WFOR="";
function drawNB(focusSel,dir){if(view==="nb")hist();
 var k=nextStep(A),keys=Object.keys(A),h="";
 h+='<ol class="wsteps" aria-label="Your answers"><li class="lbl">Your answers</li>';
 keys.forEach(function(x){h+='<li><button class="ws" data-goto="'+x+'"><span class="dot">'+ic("check","sm")+'</span><span><small>'+STEPLBL[x]+'</small><span class="v">'+esc(TRAIL[x][A[x]])+'</span></span><span class="edit">Change</span></button></li>'});
 h+='<li><div class="ws cur" aria-current="step"><span class="dot">'+(k?keys.length+1:ic("check","sm"))+'</span><span><small>'+(k?"Now":"Done")+'</small><span class="v">'+(k?STEPLBL[k]:"Your starting point")+'</span></span></div></li></ol>';
 h+='<div class="wmain">';
 if(k){var s=STEPS[k];
  h+='<p class="eyebrow">Question '+(keys.length+1)+'</p><h1 class="h1" id="nbQ" tabindex="-1">'+s.q+'</h1><p class="lead">'+s.h+'</p>';
  h+='<div class="choices" role="radiogroup" aria-labelledby="nbQ">'+s.o.map(function(o,i){return'<button class="choice" role="radio" aria-checked="false" tabindex="'+(i===0?0:-1)+'" data-k="'+k+'" data-v="'+o[0]+'"><span class="rad" aria-hidden="true"></span><span><b>'+o[1]+'</b><span class="d">'+o[2]+'</span></span><span class="go">'+ic("right")+'</span></button>'}).join("")+'</div>';
 }else{var id=resolve(A),v=V[id];
  h+='<p class="eyebrow">All set</p><h1 class="h1" id="nbQ" tabindex="-1">We’ll start from here</h1><p class="lead">This is the live bot that matches your answers. You’ll fill in the client’s details next.</p>';
  h+='<div class="card result"><p class="eyebrow">Starting point</p><h2>'+nw(PLAIN[id])+'</h2><p class="team">'+esc(v.name)+'</p><p class="why">'+WHY[id]+'</p>'+(v.flags.length?'<div class="chips">'+v.flags.map(function(x){return'<span class="tag">'+(FLAGW[x]||x)+'</span>'}).join("")+'</div>':'')+'</div>';
  h+='<div class="wfoot"><button class="btn" id="openRes" data-id="'+id+'">Continue to setup'+ic("arrowR")+'</button><button class="btn quiet" id="nbBack">'+ic("arrowL")+'Back</button><button class="link" id="restart">Start over</button></div>';
 }
 if(k&&keys.length)h+='<div class="wfoot"><button class="btn quiet" id="nbBack">'+ic("arrowL")+'Back</button><button class="link" id="restart">Start over</button></div>';
 else if(k)h+='<div class="wfoot"><button class="link" id="nbCancel">Cancel and go back to your bots</button></div>';
 h+='</div>';
 $("nb").innerHTML=h;stepIn(dir);
 var f=focusSel?$("nb").querySelector(focusSel):null;(f||$("nb").querySelector(".choice,#openRes")).focus({preventScroll:true})}
/* next question: fade in (and rise 8px going forward); the newly answered step and the "Now" row settle in */
function stepIn(dir){if(!dir||calm())return;var nb=$("nb");
 play(nb.querySelector(".wmain"),[{opacity:0,transform:dir==="forward"?"translateY(8px)":"none"},{opacity:1,transform:"none"}]);
 if(dir!=="forward")return;
 var done=nb.querySelectorAll("button.ws .dot");if(done.length)pop(done[done.length-1]);
 play(nb.querySelector(".ws.cur"),[{opacity:0,transform:"translateY(-4px)"},{opacity:1,transform:"none"}])}
function checkChoice(o){[].forEach.call(o.parentNode.querySelectorAll('[aria-checked="true"]'),function(x){x.setAttribute("aria-checked","false")});o.setAttribute("aria-checked","true")}
$("nb").addEventListener("click",function(e){var o=e.target.closest(".choice");
 /* show the choice for a 120 ms beat, then advance; the last click wins and no click is ignored */
 if(o){A[o.dataset.k]=o.dataset.v;checkChoice(o);clearTimeout(nbT);
  nbT=setTimeout(function(){drawNB(null,"forward");window.scrollTo({top:0,behavior:"instant"})},D.hold);return}
 var g=e.target.closest("[data-goto]");if(g){clearTimeout(nbT);var ks=Object.keys(A),i=ks.indexOf(g.dataset.goto);ks.slice(i).forEach(function(x){delete A[x]});drawNB(null,"back");return}
 if(e.target.closest("#nbBack")){clearTimeout(nbT);var ks2=Object.keys(A);delete A[ks2[ks2.length-1]];drawNB(null,"back");return}
 if(e.target.id==="restart"){clearTimeout(nbT);A={};drawNB(null,"back");return}
 if(e.target.id==="nbCancel"){goHome();return}
 var r=e.target.closest("#openRes");if(!r)return;
 var wk=WZ+JSON.stringify(A);if(S&&WFOR===GEN+wk){backToSetup();return}   /* came back from this very setup: carry on with it */
 ask(r,r,"Discard and continue"+ic("arrowR"),askNote(),function(){openCfg(r.dataset.id,Object.keys(A).map(function(x){return TRAIL[x][A[x]]}).join(" › "));WFOR=GEN+wk})});
$("nb").addEventListener("keydown",function(e){var c=e.target.closest(".choice");if(!c)return;var all=[].slice.call($("nb").querySelectorAll(".choice")),i=all.indexOf(c),n=null;
 if(e.key==="ArrowDown"||e.key==="ArrowRight")n=all[(i+1)%all.length];else if(e.key==="ArrowUp"||e.key==="ArrowLeft")n=all[(i-1+all.length)%all.length];
 if(n){e.preventDefault();all.forEach(function(x){x.tabIndex=-1});n.tabIndex=0;n.focus();checkChoice(n)}});
function startWizard(dir){clearTimeout(nbT);A={};WZ++;navigate(function(){show("nb");drawNB();return $("v-nb")},dir)}
$("nbBtn").onclick=function(){startWizard("forward")};

/* ================= Configure ================= */
function openCfg(id,trail,preset){navigate(function(){GEN++;
 S=preset||fresh(id);ACACHE={k:null,r:null};BCACHE={};S.trail=trail||TR0[id];prevKept=null;phase=1;doc="bot";
 lastSec={};lastCount=null;FLASH={bot:{},analyzer:{}};PENDING=null;lastDocHTML="";$("doc").scrollTop=0;
 selTab();show("cfg");setPhase(1);drawScope();drawForm();
 BASE=snap();BASE0=null;
 render();$("cfgH").focus({preventScroll:true});return $("v-cfg")},"forward")}
function setPhase(p){phase=p;hist();unask();
 $("phase1").hidden=p!==1;$("phase2").hidden=p!==2;abarShow(view==="cfg"&&p===1);closePop();
 if(p===2)drawOut();crumbs();window.scrollTo({top:0,behavior:"instant"});if(p===2)$("rvH").focus({preventScroll:true})}
function backToSetup(){navigate(function(){if(view!=="cfg"){phase=1;show("cfg")}
 setPhase(1);$("cfgH").focus({preventScroll:true});return $("phase1")},"back")}
function drawScope(){var v=V[S.v],fx=[];
 if(v.fam!=="PDM"){fx.push(v.field?"Field visits can be mentioned in this bucket.":"Field visits aren’t part of this bucket.");fx.push(v.legal?"Legal proceedings can be mentioned in this bucket.":"Legal proceedings aren’t part of this bucket.")}
 else(v.scoped||[]).forEach(function(k){fx.push(k==="hr"?(S.hr?"High-risk posture is on":"High-risk posture is off")+" — set by your starting point.":(S.nach?"Auto-debit (NACH) is active":"No auto-debit (NACH) on this account")+" — set by your starting point.")});
 $("scope").innerHTML='<div class="scope-row"><div class="t"><p class="eyebrow">Starting point</p><h1 id="cfgH" tabindex="-1">'+nw(PLAIN[S.v])+'</h1><p class="sub">'+nw(v.name)+' · '+nw(S.trail)+'</p></div><button class="btn quiet sm" id="chg">Change</button></div><ul class="fixed">'+fx.map(function(x){return'<li>'+ic("lock","sm")+'<span>'+x+'</span></li>'}).join("")+'</ul>';
 $("chg").onclick=change}

/* ---- form building blocks ---- */
var EN_HELP_RT=function(s){return s.replace(/@\{\{(\w+)\}\}/g,'<code>@{{$1}}</code>')};
var REV={};
function sw(k,title,help,opt){opt=opt||{};var on=!!S[k],lk=!!opt.locked;if(opt.review)REV[k]=opt.review;
 var h='<div class="setting'+(lk?" locked":"")+'" id="row_'+k+'"><div class="t"><div class="srow"><label class="sname" for="sw_'+k+'">'+title+'</label>';
 if(opt.review&&!on)h+='<span class="badge neutral">Needs sign-off</span>';
 if(opt.review&&on&&S.signoff[k])h+='<span class="badge ok">'+ic("check","sm")+'Signed off</span>';
 if(opt.review&&on&&!S.signoff[k])h+='<span class="badge att">Sign-off to add</span>';
 h+='</div><p class="help" id="h_'+k+'">'+EN_HELP_RT(help)+'</p>';
 if(lk)h+='<p class="lockline">'+ic("lock","sm")+opt.locked+'</p>';
 if(opt.review&&on){var g=S.signoff[k];
  h+=g?'<div class="note ok">'+ic("shield")+'<span class="txt">Signed off by <b>'+esc(g.by)+'</b> · ref '+esc(g.ref)+' <button class="link" data-sign="'+k+'">Edit</button> · <button class="link" data-unsign="'+k+'">Remove</button></span></div>'
      :'<div class="note att">'+ic("alert")+'<span class="txt">Needs '+opt.review+' sign-off before go-live. It won’t stop you building. <button class="link" data-sign="'+k+'">Add sign-off</button></span></div>'}
 h+='</div><button type="button" class="switch" role="switch" id="sw_'+k+'" data-sw="'+k+'" aria-checked="'+on+'" aria-describedby="h_'+k+'"'+(lk?" disabled":"")+'><span class="vh">'+title+'</span></button></div>';return h}
function seg(k,title,help,opts,extra){return '<fieldset class="seg-f" id="row_'+k+'"><legend>'+title+'</legend>'+(help?'<p class="help">'+help+'</p>':'')+'<div class="seg">'+opts.map(function(o){var id="r_"+k+"_"+o[0];return'<label for="'+id+'"><input type="radio" id="'+id+'" name="seg_'+k+'" value="'+o[0]+'" data-seg="'+k+'"'+(String(S[k])===o[0]?" checked":"")+'><span>'+o[1]+'</span></label>'}).join("")+'</div>'+(extra||'')+'</fieldset>'}
function txt(k,label,ph,help,extra){return '<div class="field"><label for="f_'+k+'">'+label+'</label><input type="text" id="f_'+k+'" data-t="'+k+'" value="'+esc(S[k])+'" placeholder="'+esc(ph)+'" autocomplete="off" aria-required="true"'+(help||extra?' aria-describedby="hh_'+k+'"':'')+'>'+(extra||(help?'<p class="help" id="hh_'+k+'">'+help+'</p>':''))+'</div>'}
function area(k,label,ph,help,opt){return '<div class="field"><label for="f_'+k+'">'+label+(opt?' <span class="opt">(optional)</span>':'')+'</label><textarea id="f_'+k+'" data-t="'+k+'" rows="4" placeholder="'+esc(ph)+'" autocomplete="off" aria-describedby="hh_'+k+'">'+esc(S[k])+'</textarea><p class="help" id="hh_'+k+'">'+help+'</p></div>'}
function ocard(k,title,desc,opt){opt=opt||{};var on=opt.forceOn||!!S[k];return '<label class="ocard'+(on?" on":"")+(opt.dis?" dis":"")+'"><input type="checkbox" id="m_'+k+'" data-mode="'+k+'"'+(on?" checked":"")+(opt.dis?" disabled":"")+'>'+(opt.dis?'<span class="lk" aria-hidden="true">'+ic("lock","sm")+'</span>':'<span class="box" aria-hidden="true">'+ic("check")+'</span>')+'<span><b>'+title+'</b><small>'+desc+'</small></span></label>'}
/* sub-panels sit in a wrapper so they can open (0fr→1fr) and close (ghost) */
function reveal(key,inner){return '<div class="reveal" data-sp="'+key+'"><div class="reveal-in">'+inner+'</div></div>'}
function hopts(a,b){var o=[];for(var h=a;h<=b;h++)o.push('<option value="'+h+'">'+hEn(h)+'</option>');return o.join("")}
function sec(id,title,intro,body){return '<section class="card fsec" id="sec-'+id+'" aria-labelledby="sh-'+id+'"><div class="fsec-h"><h2 id="sh-'+id+'" tabindex="-1">'+title+'</h2><span class="nst" id="st-'+id+'"></span></div><p class="intro">'+intro+'</p>'+body+'</section>'}

function drawForm(){var v=V[S.v],pdm=v.fam==="PDM",pay=v.pane==="paynow",b,h="";REV={};
 /* Basics */
 b='<div class="fields">'+txt("entity","Client name, as the bot says it","e.g. सुरक्षा फाइनेंस","Write it the way it should sound — Devanagari is fine.")+txt("agent","Agent’s name","e.g. Priya","The bot speaks as a woman with this name.")+
   txt("entity_en","Client name in English","e.g. Suraksha Finance","Used for file names and the analyzer.")+txt("pdesc","Product","e.g. Personal loan","How the loan is described in the prompt.")+'</div>';
 b+='<div class="group">'+seg("namevar","How the bot addresses the customer","<code>callee_name</code> is the Ringg default and uses the first name only.",[["callee_name","First name"],["customer_name","Full name"]])+
   sw("spl","Name the loan product","On: the bot names the product (@{{product_label}}) when it opens and in disputes. Off: it simply says “आपकी EMI”.")+'</div>';
 h+=sec("basics","Basics","Who is calling, and for whom. Take these from the client’s intake sheet — nothing carries over from another client.",b);
 /* Payment */
 b='<div class="ocards" role="group" aria-label="Payment options">';
 if(pay)b+=ocard("paynowlock","Payment link on the call","Always on for this starting point",{forceOn:true,dis:true});
 else if(!pdm)b+=ocard("link","Payment link","Sent during the call by SMS or WhatsApp")+ocard("branch","Branch","Pay at the nearest branch");
 b+=ocard("app","Client app",pdm?"See EMI details in the client’s app":"Pay right away in the client’s app")+'</div>';
 if(S.link||pay)b+=reveal("link",'<div class="sub-panel"><h3>Payment link</h3>'+seg("lc","Send the link by","",[["SMS","SMS"],["WhatsApp","WhatsApp"],["BOTH","Both"]])+seg("journey","After the customer taps the link","",[["default","Standard payment page"],["custom","The client’s own journey"]])+(S.journey==="custom"?'<div class="fields" style="grid-template-columns:1fr">'+area("jsteps","Steps in the client’s journey","1. Open the link — the UPI app opens\n2. Enter your PIN and confirm","One step per line. The bot walks the customer through these, waiting after each. Never ask for a PIN, OTP, CVV or password — the customer types those themselves.")+'</div>':'')+'</div>');
 if(S.branch&&!pdm)b+=reveal("branch",'<div class="sub-panel"><h3>Branch hours</h3><div class="fields" style="margin-top:10px"><div class="field"><label for="bo">Opens at</label><select id="bo" data-s="bo" aria-describedby="hrsSpk">'+hopts(8,13)+'</select></div><div class="field"><label for="bc">Closes at</label><select id="bc" data-s="bc" aria-describedby="hrsSpk">'+hopts(12,19)+'</select></div></div><p class="help" id="hrsSpk" aria-live="polite"></p></div>');
 if(S.app)b+=reveal("app",'<div class="sub-panel"><div class="fields" style="margin-top:0;grid-template-columns:1fr">'+txt("appname","App name","e.g. Suraksha One","Exactly as it appears on the Play Store.")+'</div></div>');
 h+=sec("pay","Payment options",pdm&&!pay?"This is a balance reminder — the mandate debits automatically, so nothing is paid on the call. The app can still be mentioned.":pay?"The bot helps the customer pay now, on the call, with a link.":"How the customer can pay. Choose at least one.",b);
 /* Behaviour */
 b="";
 if(!pdm){
  if(v.field||v.legal){b+='<div class="group"><h3>Escalation levers</h3><p class="gh">Only what this bucket allows.</p>';
   if(v.field)b+=sw("field","Mention a field visit","On: the bot may say the field team could visit in person — factually, never as a threat. Off: it refers to “further process” instead.");
   if(v.legal)b+=sw("legal","Mention legal proceedings","On: after a refusal, the bot may say the account can move to legal proceedings for recovery — the heaviest step, said once. Never arrest, court or police, and never in the opening.",{review:"Head of Product"});
   b+='</div>'}
  b+='<div class="group"><h3>Promises to pay</h3>'+seg("accept","When the customer asks for more time","Agree a date: lock a date within the limit below. Don’t lock: note any date they offer and keep asking for today.",[["on","Agree a date"],["off","Don’t lock a date"]])+
    seg("ceil","Furthest date the bot may agree","A hard cap on how far out a promise can be"+(S.accept==="off"?" — it still shapes how the bot asks for a date.":"."),[["1","1 day"],["2","2 days"],["3","3 days"]])+
    seg("pm","Part payments","Any amount is review-gated.",[["none","Full amount only"],["emi","At least one EMI"],["any","Any amount"]])+'</div>';
  b+='<div class="group"><h3>Paying and extras</h3>'+sw("gw","Guide payment on the call",S.link?"On: the bot stays on the line while the customer pays. Off: the link arrives after the call.":"Stays on the line while the customer pays.",{locked:S.link?null:"Turn on Payment link in Payment options to use this."})+
    sw("cash","Offer cash pickup at home","On: the customer can ask for a field executive to collect cash at home.",{review:"Compliance"})+
    sw("vehicle","Vehicle loan","On: the bot reads the vehicle number character by character in the opening, FAQ and privacy check.",{review:"Review"})+'</div>';
 }else{
  b+='<div class="group">'+sw("hr","High-risk posture","Off: a warm, light reminder. On: one concerned mention of the earlier bounce — never blame — and a firmer push.",{locked:(v.scoped.indexOf("hr")>=0)?"Set by your starting point.":null});
  if(pay)b+=sw("nach","Auto-debit (NACH) is active","On: after paying now, the bot reminds them to keep the balance for the debit date. Off: it offers NACH registration once.",{locked:"Set by your starting point."})+seg("pm","Part payments","Any amount is review-gated.",[["none","Full amount only"],["emi","At least one EMI"],["any","Any amount"]]);
  b+='</div><div class="group"><h3>Balance reminder details</h3>'+sw("weekend","Weekend due-date note","On: the bot mentions the due date falls on a weekend — the debit still runs that day.")+
    sw("bankbr","Say the bank branch","On: the balance reminder names the branch (@{{bank_branch}}).")+
    sw("last4","Say the account’s last 4 digits","On: the bot speaks the last four digits of the account in the balance reminder.",{review:"Compliance"})+
    sw("vehicle","Vehicle or secured loan","Adds the vehicle aside, written for pre-due calls.",{review:"Review"})+'</div>';
 }
 if(hasLocal())b+='<div class="group"><h3>Client-specific additions</h3><div class="fields" style="grid-template-columns:1fr;margin-top:6px">'+area("clocal","Extra instructions for this client","Anything reviewed and agreed with the client that the standard bot doesn’t cover.","Added word for word at the end of the bot prompt, under a CLIENT_LOCAL heading. Leave empty if there’s nothing to add.",true)+'</div></div>';
 h+=sec("beh","Call behaviour",pdm?"How warm or firm the reminder is, and what details the bot mentions.":"How firm the bot is, and what it may offer. Every lever is stated factually — never as a threat.",b);
 /* Escalation */
 b='<div class="ocards" role="group" aria-label="Escalation options">'+ocard("escB","Nearest branch","Talk to someone in person")+ocard("escT","Toll-free support","Call the customer support line")+ocard("escS","Supervisor callback","A supervisor calls them back")+'</div>';
 if(S.escT)b+=reveal("sup",'<div class="sub-panel"><div class="fields" style="margin-top:0;grid-template-columns:1fr">'+txt("sup","Support number","e.g. 1800 266 3030",null,'<p class="help" id="hh_sup" aria-live="polite"></p>')+'</div></div>');
 h+=sec("esc","Escalation","Where the bot points a customer who wants to talk to a person. Choose at least one. Toll-free support and a supervisor callback are alternatives — choosing one switches the other off.",b);
 $("form").innerHTML=h;
 if($("bo")){$("bo").value=S.bo;$("bc").value=S.bc}
 liveHints()}
function liveHints(){var s=$("hh_sup");if(s){var d=S.sup.replace(/\D/g,""),bad=d&&(d.length<10||d.length>13);s.className="help"+(bad?" err":"");$("f_sup").setAttribute("aria-invalid",bad?"true":"false");
  s.innerHTML=!d?"The bot reads it out digit by digit.":bad?ic("alert","sm")+"<span>That’s "+d.length+" digit"+(d.length>1?"s":"")+" — support numbers have 10 to 13.</span>":"The bot will say: <b>"+spoken(S.sup)+"</b>"}
 var hs=$("hrsSpk");if(hs){var bad2=+S.bo>=+S.bc;hs.className="help"+(bad2?" err":"");$("bc").setAttribute("aria-invalid",bad2?"true":"false");hs.innerHTML=bad2?ic("alert","sm")+"<span>Closing time needs to be after opening time.</span>":"The bot will say: <b>"+hHi(S.bo)+" से "+hHi(S.bc)+"</b>"}}

$("form").addEventListener("input",function(e){var k=e.target.dataset.t;if(k){S[k]=e.target.value;liveHints();render()}});
/* FX: what changed, collected by the handlers, so redraw() can let the rebuilt controls transition from their old state */
var FX=[];
$("form").addEventListener("change",function(e){var t=e.target;
 if(t.dataset.seg){FX.push({t:"seg",k:t.dataset.seg,from:String(S[t.dataset.seg]),to:t.value});S[t.dataset.seg]=t.value;var lab=t.nextElementSibling?t.nextElementSibling.textContent:t.value;redraw(labelOf(t.dataset.seg)+" → "+lab)}
 else if(t.dataset.mode){var k=t.dataset.mode;if(!(k in S))return;S[k]=t.checked;var extra="";FX.push({t:"tile",k:k});
  if(k==="escT"&&S.escT&&S.escS){S.escS=false;extra=" (Supervisor callback switched off)";FX.push({t:"tile",k:"escS"})}
  if(k==="escS"&&S.escS&&S.escT){S.escT=false;extra=" (Toll-free switched off)";FX.push({t:"tile",k:"escT"})}
  if(k==="link"){if(S.gw!==S.link)FX.push({t:"sw",k:"gw"});S.gw=S.link}
  redraw(labelOf(k)+(S[k]?" on":" off")+extra)}
 else if(t.dataset.s){S[t.dataset.s]=t.value;liveHints();render()}});
$("form").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;
 if(b.dataset.sw){var k=b.dataset.sw;S[k]=!S[k];if(!S[k])delete S.signoff[k];FX.push({t:"sw",k:k});redraw(labelOf(k)+(S[k]?" on":" off"));if(S[k]&&REV[k]&&!S.signoff[k])openSign(k)}
 else if(b.dataset.sign)openSign(b.dataset.sign)
 else if(b.dataset.unsign){var u=b.dataset.unsign;delete S.signoff[u];redraw(null);toast("Sign-off removed for "+labelOf(u),"info");var su=$("sw_"+u);if(su)su.focus({preventScroll:true})}});
function redraw(what){var a=document.activeElement,id=a&&a.id,y=window.scrollY,panels=snapPanels();
 drawForm();
 replayFx();                 /* 1. before ANY layout read, or the transitions are cancelled */
 animatePanels(panels);      /* 2. sub-panels open / close */
 render(what);
 window.scrollTo({top:y,behavior:"instant"});
 if(id&&$(id))$(id).focus({preventScroll:true})}
/* the form is rebuilt in its final state; show the old state for one style pass so the CSS transitions run */
function replayFx(){var fx=FX;FX=[];if(calm()||!fx.length)return;var todo=[];
 fx.forEach(function(f){              /* 1. every changed control back to its old look */
  if(f.t==="sw"){var s=$("sw_"+f.k);if(!s)return;var on=s.getAttribute("aria-checked");
   s.setAttribute("aria-checked",on==="true"?"false":"true");todo.push(function(){s.setAttribute("aria-checked",on)})}
  if(f.t==="seg"){var o=$("r_"+f.k+"_"+f.from),n=$("r_"+f.k+"_"+f.to);if(!o||!n||o===n)return;
   o.checked=true;todo.push(function(){n.checked=true})}
  if(f.t==="tile"){var c=$("m_"+f.k);if(!c)return;var card=c.closest(".ocard"),now=c.checked;
   card.classList.toggle("on",!now);todo.push(function(){card.classList.toggle("on",now)})}});
 void document.body.offsetWidth;      /* 2. one style pass with the old look */
 todo.forEach(function(f){f()})}      /* 3. final look: the CSS transitions run */
function snapPanels(){var m={};[].forEach.call($("form").querySelectorAll(".reveal[data-sp]"),function(r){
  m[r.dataset.sp]={node:r,sec:r.closest(".fsec").id,idx:[].indexOf.call(r.parentNode.children,r)}});return m}
function animatePanels(before){if(calm())return;var now={};
 [].forEach.call($("form").querySelectorAll(".reveal[data-sp]"),function(r){now[r.dataset.sp]=1;
  if(before[r.dataset.sp])return;
  r.classList.add("moving");var a=play(r,[{gridTemplateRows:"0fr",opacity:0},{gridTemplateRows:"1fr",opacity:1}],{duration:D[2]});
  if(a)a.onfinish=a.oncancel=function(){r.classList.remove("moving")}});
 Object.keys(before).forEach(function(k){if(now[k])return;var b=before[k],sec=$(b.sec);if(!sec)return;
  /* ghost of the old panel: not focusable, no ids, gone after 120 ms */
  var g=b.node;g.removeAttribute("data-sp");g.setAttribute("inert","");g.setAttribute("aria-hidden","true");g.classList.add("moving","ghost");
  [].forEach.call(g.querySelectorAll("[id]"),function(n){n.removeAttribute("id")});
  [].forEach.call(g.querySelectorAll("[for],[aria-describedby],[name]"),function(n){n.removeAttribute("for");n.removeAttribute("aria-describedby");n.removeAttribute("name")});
  sec.insertBefore(g,sec.children[b.idx]||null);
  var a=play(g,[{gridTemplateRows:"1fr",opacity:1},{gridTemplateRows:"0fr",opacity:0}],{duration:D[1],easing:EASE.inn,fill:"forwards"});
  if(a)a.onfinish=a.oncancel=function(){g.remove()};else g.remove()})}

/* ---- sign-off dialog ---- */
var signK=null,signSaved=false;
var REF_HELP="For example, a ticket or email reference.";
function dlgErr(which,msg){var by=which==="by",f=by?$("sdBy"):$("sdRef"),p=by?$("sdByErr"):$("sdErr");
 f.setAttribute("aria-invalid","true");p.className="help err";p.innerHTML=ic("alert","sm")+"<span>"+esc(msg)+"</span>";p.hidden=false;f.focus()}
function dlgClear(){$("sdBy").removeAttribute("aria-invalid");$("sdRef").removeAttribute("aria-invalid");
 $("sdByErr").hidden=true;$("sdByErr").textContent="";$("sdErr").className="help";$("sdErr").textContent=REF_HELP}
function openSign(k){signK=k;var g=S.signoff[k];$("sdIc").innerHTML=ic("shield");$("sdT").textContent=g?"Edit sign-off":"Add a sign-off";
 $("sdP").innerHTML="<b>"+esc(labelOf(k))+"</b> needs "+esc(REV[k]||"review")+" sign-off before this bot goes live. It’s recorded in the build file — never in the prompt.";
 $("sdBy").value=g?g.by:"";$("sdRef").value=g?g.ref:"";dlgClear();signSaved=false;
 $("signDlg").showModal()}
$("signForm").addEventListener("submit",function(e){var by=$("sdBy").value.trim(),rf=$("sdRef").value.trim();
 dlgClear();
 if(!by){e.preventDefault();dlgErr("by","Add the approver’s name.");return}
 if(rf.length<3){e.preventDefault();dlgErr("ref","The reference needs at least 3 characters.");return}
 S.signoff[signK]={by:by,ref:rf};signSaved=true});
$("signDlg").addEventListener("close",function(){var k=signK;if(!k)return;signK=null;redraw(null);if(signSaved&&S.signoff[k])toast("Sign-off saved for "+labelOf(k),"check");signSaved=false;var s=$("sw_"+k);if(s)s.focus({preventScroll:true})});
$("sdLater").onclick=function(){$("signDlg").close()};
$("sdOff").onclick=function(){var k=signK;S[k]=false;delete S.signoff[k];FX.push({t:"sw",k:k});$("signDlg").close();render(labelOf(k)+" off")};

/* ---- readiness ---- */
function blockers(){var r=asm(),b=(r.blockers||[]).map(function(m){return[blockKey(m),m]});
 var ne=S.escT&&numErr(S.sup);if(ne)b=b.filter(function(x){return x[0]!=="sup"}).concat([["sup","Support number: "+ne.charAt(0).toLowerCase()+ne.slice(1),null,"num"]]);
 if(r.error&&!b.length)b.push(["sec-esc",r.error]);
 /* the client's own steps may never ask for a secret: the same rule as the settlement bots */
 if(S.journey==="custom"&&(S.link||V[S.v].fam==="PDM")&&window.PB_JOURNEY)PB_JOURNEY.steps(S.jsteps||"").forEach(function(x,i){if(PB_JOURNEY.issues(x).indexOf("secret")>=0)b.push(["jsteps","Steps in the client’s journey, step "+(i+1)+" asks for a PIN, OTP, CVV or password. The bot must never ask for these."])});
 return b}
var SECOF={jsteps:"pay","sec-basics":"basics",entity:"basics",agent:"basics",entity_en:"basics",pdesc:"basics",appname:"pay","sec-pay":"pay",bc:"pay","sec-esc":"esc",sup:"esc"};
var SECS=[["basics","Basics"],["pay","Payment options"],["beh","Call behaviour"],["esc","Escalation"]];
/* jump to a missing value: smooth only when it is near, focus at once, then a colour-only ring shows where you landed */
function afterScroll(cb){var done=false,fin=function(){if(done)return;done=true;removeEventListener("scrollend",fin);cb()};
 if("onscrollend" in window){addEventListener("scrollend",fin,{once:true});setTimeout(fin,600)}else setTimeout(fin,calm()?0:350)}
function locate(el){retrigger(el,"locate");clearTimeout(el._lt);el._lt=setTimeout(function(){el.classList.remove("locate")},1000)}
function nearScroll(r){return Math.abs(r.top-innerHeight/2)<=innerHeight*1.5}
function focusField(key){closeDrawer(true);closePop();
 var isSec=/^sec-/.test(key),target=isSec?$(key):($("f_"+key)||$(key));if(!target)return;
 var focusEl=isSec?$(key.replace("sec-","sh-")):target,r=target.getBoundingClientRect(),
     near=nearScroll(r),moving=r.top<0||r.bottom>innerHeight;
 target.scrollIntoView({block:isSec?"start":"center",behavior:(near&&!calm())?"smooth":"instant"});
 focusEl.focus({preventScroll:true});
 if(moving&&near&&!calm())afterScroll(function(){locate(target)});else locate(target)}
/* write only when the markup changed: typing re-renders on every key, and rewriting would cut animations short */
function setHTML(el,h){if(!el||el.__h===h)return false;el.innerHTML=h;el.__h=h;return true}
var lastSec={},lastCount=null;
/* the reason under the field itself, in every bot: a wrong value at once, an empty one after it was typed in or Review was pressed */
var TCH={},TCHS=null;
function touch(k,n){if(TCHS!==S){TCHS=S;TCH={}}TCH[k]=Math.max(n,TCH[k]||0)}
var INLINE={entity:"Add the client name.",agent:"Add the agent’s name.",entity_en:"Add the client name in English.",pdesc:"Add the product.",appname:"Add the app name.",sup:"Add the support number.",jsteps:"Add at least one step."};
function fieldOf(key){var el=$("f_"+key)||$(key);return el&&/^f_/.test(el.id)&&/^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)&&$("form").contains(el)?el:null}
function markFields(b){var on={},t=TCHS===S?TCH:{};
 b.forEach(function(x){var el=fieldOf(x[0]);if(!el)return;var k=el.id.slice(2),none=!el.value.trim();if(on[k]||(none&&!t[k]))return;
  if(x[3]==="num"&&t[k]!==2&&document.activeElement===el&&numErr(el.value)==="Enter the full number.")return;   /* still typing the first digits */
  on[k]=none&&INLINE[k]||x[1]});
 [].forEach.call($("form").querySelectorAll("[id^=hh_]"),function(h){var k=h.id.slice(3),el=$("f_"+k),p=$("er_"+k),m=on[k];if(!el||(!m&&!p))return;
  if(m&&!p){p=document.createElement("p");p.id="er_"+k;p.className="help err";p.setAttribute("aria-live","polite");h.parentNode.insertBefore(p,h.nextSibling)}
  if(m)setHTML(p,ic("alert","sm")+"<span>"+esc(m)+"</span>");else p.remove();
  h.hidden=!!m;[el,$("f_"+k+"m")].forEach(function(e){if(!e)return;e.setAttribute("aria-invalid",m?"true":"false");e.setAttribute("aria-describedby",(m?"er_":"hh_")+k)})})}
$("form").addEventListener("input",function(ev){if(S&&/^f_/.test(ev.target.id))touch(ev.target.id.slice(2),1)},true);
$("form").addEventListener("focusout",function(e){if(/^f_(sup|toll_free|helpline_number)$/.test(e.target.id))setTimeout(function(){if(S)markFields(blockers())},0)});
function drawProgress(){var b=blockers(),sg=signs(),cnt={},done=[];b.forEach(function(x){var s=SECOF[x[0]];cnt[s]=(cnt[s]||0)+1});
 markFields(b);
 var h=SECS.map(function(s){var n=cnt[s[0]]||0,sgn=s[0]==="beh"?sg.length:0,state=n?"todo":sgn?"sign":"ok",
   sgw=sgn+(sgn>1?" sign-offs":" sign-off"),
   st=n?'<span class="nst todo">'+n+' left</span>':sgn?'<span class="nst todo sign" title="'+sgw+' to add">'+ic("shield","sm")+sgw+'</span>':'<span class="nst ok" aria-label="done">'+ic("check","sm")+'</span>';
  setHTML($("st-"+s[0]),n?'<span class="nst todo">'+n+(n===1?" detail":" details")+' left</span>':sgn?'<span class="nst todo">'+sgw+' to add</span>':'<span class="nst ok">'+ic("check","sm")+' Done</span>');
  if(lastSec[s[0]]&&lastSec[s[0]]!=="ok"&&state==="ok")done.push(s[0]);lastSec[s[0]]=state;
  return '<li><a href="#sec-'+s[0]+'" data-nav="'+s[0]+'"><span class="nl">'+s[1]+'</span>'+st+'</a></li>'}).join("");
 h+='<li class="sep" aria-hidden="true"></li><li class="rv"><button id="navRv">Review &amp; build'+ic("arrowR","sm")+'</button></li>';
 if(setHTML($("secnav"),h))spy();
 /* a section just became Done: its check pops in (nav + section header) */
 done.forEach(function(k){pop($("secnav").querySelector('[data-nav="'+k+'"] .nst .ic'));var hh=$("st-"+k);pop(hh&&hh.querySelector(".nst .ic"))});
 var st=$("abStatus");
 if(b.length){st.className="ab-status todo";st.disabled=false;st.setAttribute("aria-expanded",$("abPop").hidden?"false":"true");st.setAttribute("aria-controls","abPop");setHTML(st,ic("alert")+'<span><span class="ab-n">'+b.length+'</span><span class="lbl-long">'+(b.length===1?" detail":" details")+'</span> left</span>'+ic("up","sm chev"));
  setHTML($("abPop"),'<h3>Still to do</h3><ul>'+b.map(function(x){return'<li><button data-focus="'+x[0]+'">'+ic("right","sm")+esc(x[1])+'</button></li>'}).join("")+'</ul>')}
 else{st.className="ab-status ok";st.removeAttribute("aria-expanded");st.removeAttribute("aria-controls");setHTML(st,ic("check")+'<span class="lbl-long">Everything’s ready</span><span class="lbl-short">Ready</span>');closePop()}
 if(lastCount!==null&&b.length!==lastCount&&!calm()){
  if(b.length)play(st.querySelector(".ab-n"),[{opacity:0,transform:"translateY(4px)"},{opacity:1,transform:"none"}],{duration:D[1]});
  else pop(st.querySelector(".ic"))}
 lastCount=b.length;
 $("abSub").textContent=sg.length?sg.length+" sign-off"+(sg.length>1?"s":"")+" to add before go-live":"";
 $("asm").setAttribute("aria-disabled",b.length?"true":"false");setHTML($("asm"),'<span class="lbl-long">Review &amp; build</span><span class="lbl-short" aria-hidden="true">Review</span><span class="vh">'+(b.length?" — "+b.length+" details left":"")+'</span>'+ic("arrowR"))}
function closePop(){$("abPop").hidden=true;$("abStatus").getAttribute("aria-expanded")&&$("abStatus").setAttribute("aria-expanded","false")}
$("abStatus").onclick=function(){if(!blockers().length)return;var p=$("abPop");p.hidden=!p.hidden;this.setAttribute("aria-expanded",!p.hidden);
 if(!p.hidden){enter(p,[{opacity:0,transform:"translateY(4px) scale(.98)"},{opacity:1,transform:"none"}]);p.querySelector("button").focus()}};
$("abPop").addEventListener("click",function(e){var b=e.target.closest("[data-focus]");if(b)focusField(b.dataset.focus)});
document.addEventListener("click",function(e){if(!$("abPop").hidden&&!e.target.closest("#abPop,#abStatus"))closePop()});
function goReview(){var b=blockers();if(b.length){
 b.forEach(function(x){var el=fieldOf(x[0]);if(el)touch(el.id.slice(2),2)});markFields(b);
 toast(b.length===1?"One detail left: "+b[0][1].toLowerCase():b.length+" details left — taking you to the first one","alert");focusField(b[0][0]);return}
 navigate(function(){setPhase(2);return $("phase2")},"forward")}
$("asm").onclick=goReview;
$("secnav").addEventListener("click",function(e){if(e.target.closest("#navRv")){goReview();return}var a=e.target.closest("[data-nav]");if(a){e.preventDefault();var s=$("sec-"+a.dataset.nav);s.scrollIntoView({block:"start",behavior:(nearScroll(s.getBoundingClientRect())&&!calm())?"smooth":"instant"});$("sh-"+a.dataset.nav).focus({preventScroll:true})}});
/* section strip (<860px): keep the focused item fully inside the scrolling strip */
$("secnav").addEventListener("focusin",function(e){var a=e.target.closest("a,button"),o=$("secnav");if(!a||o.scrollWidth<=o.clientWidth)return;
 var r=a.getBoundingClientRect(),q=o.getBoundingClientRect();if(r.left<q.left+8)o.scrollLeft-=q.left+8-r.left;else if(r.right>q.right-32)o.scrollLeft+=r.right-(q.right-32)});
function spy(){if(view!=="cfg"||phase!==1)return;var cur="basics";SECS.forEach(function(s){var el=$("sec-"+s[0]);if(el&&el.getBoundingClientRect().top<160)cur=s[0]});
 if(window.innerHeight+window.scrollY>=document.body.scrollHeight-4)cur="esc";
 [].forEach.call($("secnav").querySelectorAll("[data-nav]"),function(a){a.setAttribute("aria-current",a.dataset.nav===cur?"true":"false")})}
window.addEventListener("scroll",spy,{passive:true});

/* ---- preview ---- */
/* ---- preview change highlights: a part a setting just added (or removed) flashes once; typing never flashes ---- */
var FLASH={bot:{},analyzer:{}},PENDING=null,lastDocHTML="";
function markChanges(m,before,after,at){
 after.forEach(function(k){if(before.indexOf(k)<0)m[k]={t:at}});
 before.forEach(function(k){if(after.indexOf(k)<0)m[k]={t:at,del:true}})}
function paintFlashes(){var now=performance.now(),m=FLASH[doc],first=null;
 Object.keys(m).forEach(function(k){var t=now-m[k].t;if(t>=D.flash){delete m[k];return}
  [].forEach.call($("doc").querySelectorAll('.blk[data-k="'+k+'"]'),function(el){
   var outer=el.parentElement.closest(".blk[data-k]");if(outer&&m[outer.dataset.k])return;   /* flash only the outermost changed part */
   el.style.animationDelay=(-t)+"ms";                       /* continue, don't restart, across re-renders */
   el.classList.add(m[k].del?"flash-del":"flash");if(!first)first=el})});
 return first}
function previewVisible(){return $("pv").classList.contains("open")||(!mqNarrow.matches&&!$("cfg").classList.contains("pv-off"))}
function revealInDoc(el){var d=$("doc"),r=el.getBoundingClientRect(),dr=d.getBoundingClientRect();
 if(r.top>=dr.top&&r.bottom<=dr.bottom)return;              /* already visible: leave the scroll alone */
 d.scrollTo({top:Math.max(0,d.scrollTop+(r.top-dr.top)-24),behavior:calm()?"instant":"smooth"})}
/* keep the reading position when the document re-renders above it */
function docAnchor(){var d=$("doc");if(!d.scrollTop)return null;var dr=d.getBoundingClientRect(),els=d.querySelectorAll("h3,.blk[data-k]");
 for(var i=0;i<els.length;i++){var r=els[i].getBoundingClientRect();if(r.bottom>dr.top)
  return{h:els[i].tagName==="H3"?els[i].textContent:null,k:els[i].dataset.k||null,off:r.top-dr.top}}return null}
function restoreAnchor(a){if(!a)return;var d=$("doc"),el=a.k?d.querySelector('.blk[data-k="'+a.k+'"]'):[].filter.call(d.querySelectorAll("h3"),function(h){return h.textContent===a.h})[0];
 if(el)d.scrollTop+=(el.getBoundingClientRect().top-d.getBoundingClientRect().top)-a.off}
function render(what){var r=build(doc,true,showDel),rb=build("bot",false),ra=build("analyzer",false),now=performance.now();
 if(what&&prevKept){
  var vis=previewVisible(),tgt=vis?FLASH:(PENDING=PENDING||{bot:{},analyzer:{}});   /* hidden preview: collect until it is shown */
  if(!vis)PENDING.at=now;
  markChanges(tgt.bot,prevKept.b,rb.kept,now);markChanges(tgt.analyzer,prevKept.a,ra.kept,now)}
 if(r.html!==lastDocHTML){var anc=docAnchor();$("doc").innerHTML=r.html;lastDocHTML=r.html;restoreAnchor(anc);
  var first=paintFlashes();if(what&&first&&previewVisible())revealInDoc(first)}
 $("stat").innerHTML="<b>"+r.kept.length+"</b> part"+(r.kept.length===1?"":"s")+" included · <b>"+r.rem+"</b> left out";
 if(what&&prevKept){$("last").innerHTML=ic("info","sm")+"<span><b>"+esc(what)+"</b> — bot: "+diff(prevKept.b,rb.kept)+" · analyzer: "+diff(prevKept.a,ra.kept)+"</span>";retrigger($("last"),"flash")}
 else if(!prevKept)$("last").innerHTML=ic("info","sm")+"<span>Change any setting and this note says what changed in the bot and the analyzer.</span>";
 prevKept={b:rb.kept,a:ra.kept};drawProgress()}
/* changes made while the preview was hidden flash once, after it arrives */
function flushPending(delay){if(!PENDING)return;var p=PENDING;PENDING=null;if(performance.now()-p.at>30000)return;
 var start=performance.now()+(calm()?0:(delay||0));["bot","analyzer"].forEach(function(w){Object.keys(p[w]).forEach(function(k){FLASH[w][k]={t:start,del:p[w][k].del}})});
 lastDocHTML="";render()}
function diff(a,b){var add=b.filter(function(x){return a.indexOf(x)<0}).length,rm=a.filter(function(x){return b.indexOf(x)<0}).length;
 if(!add&&!rm)return"no change";var p=[];if(add)p.push(add+" part"+(add>1?"s":"")+" added");if(rm)p.push(rm+" removed");return p.join(", ")}
function selTab(){[["tab-bot","bot"],["tab-an","analyzer"]].forEach(function(x){var b=$(x[0]),on=doc===x[1];b.setAttribute("aria-selected",on);b.tabIndex=on?0:-1});$("doc").setAttribute("aria-labelledby",doc==="bot"?"tab-bot":"tab-an")}
document.querySelector(".tabs").addEventListener("click",function(e){var b=e.target.closest("[role=tab]");if(!b)return;if(doc!==b.dataset.d)$("doc").scrollTop=0;doc=b.dataset.d;selTab();render()});
document.querySelector(".tabs").addEventListener("keydown",function(e){if(e.key!=="ArrowRight"&&e.key!=="ArrowLeft")return;doc=doc==="bot"?"analyzer":"bot";$("doc").scrollTop=0;selTab();render();$(doc==="bot"?"tab-bot":"tab-an").focus()});
$("showDel").onclick=function(){showDel=!showDel;this.setAttribute("aria-checked",showDel);render()};
$("doc").addEventListener("click",function(e){var b=e.target.closest("[data-focus]");if(b)focusField(b.dataset.focus)});
/* drawer / collapse */
var mqNarrow=matchMedia("(max-width: 1199px)"),lastOpener=null;
function pvBtn(){var narrow=mqNarrow.matches,off=$("cfg").classList.contains("pv-off");$("pvOpen").hidden=!(narrow||off);$("pvOpen").innerHTML=ic("eye")+'<span>'+(narrow?"Preview":"Show preview")+'</span>';$("pvOpen").setAttribute("aria-label","Show the live preview")}
/* the drawer is visible from its first frame (visibility 0s), so focus can move into it at once */
function openDrawer(){lastOpener=document.activeElement;$("pv").classList.add("open");$("scrim").classList.add("on");root.classList.add("drawer-open");$("pv").setAttribute("role","dialog");$("pv").setAttribute("aria-modal","true");$("pvClose").focus();flushPending(D.drawer)}
function closeDrawer(silent){if(!$("pv").classList.contains("open"))return;$("pv").classList.remove("open");$("scrim").classList.remove("on");root.classList.remove("drawer-open");$("pv").removeAttribute("role");$("pv").removeAttribute("aria-modal");if(!silent&&lastOpener)lastOpener.focus()}
$("pvOpen").onclick=function(){if(mqNarrow.matches)openDrawer();else{$("cfg").classList.remove("pv-off");pvBtn();$("pvHide").focus();flushPending(0)}};
$("pvHide").innerHTML=ic("panelR");$("pvHide").title="Hide preview";$("pvClose").innerHTML=ic("close");
$("pvHide").onclick=function(){$("cfg").classList.add("pv-off");pvBtn();$("pvOpen").focus()};
$("pvClose").onclick=function(){closeDrawer()};$("scrim").onclick=function(){closeDrawer()};
document.addEventListener("keydown",function(e){if(e.key!=="Escape")return;if($("pv").classList.contains("open")){closeDrawer();return}if(!$("abPop").hidden){closePop();$("abStatus").focus()}});
$("pv").addEventListener("keydown",function(e){if(e.key!=="Tab"||!$("pv").classList.contains("open"))return;var f=[].filter.call($("pv").querySelectorAll("button,[tabindex='0']"),function(x){return x.offsetParent!==null&&!x.disabled});if(!f.length)return;var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}});
(mqNarrow.addEventListener?mqNarrow.addEventListener("change",function(){closeDrawer(true);pvBtn()}):mqNarrow.addListener(pvBtn));
pvBtn();

/* ================= Review & build ================= */
function slug(s){return(s||"client").replace(/[^A-Za-z0-9]+/g,"_").replace(/^_|_$/g,"")}
function onoff(x){return x?"On":"Off"}
var FDESC={"1_First_Message.md":"Ringg · First message","2_Objective.md":"Ringg · Prompt — Objective","3_Response_Guidelines.md":"Ringg · Prompt","4_Conversation_Flow.md":"Ringg · Prompt","5_FAQs.md":"Ringg · Prompt","6_Variables.md":"Ringg · Variables (CSV columns)","7_Analytics_Prompt.md":"Ringg · Post-call analysis"};
/* minimal ZIP writer (STORE, CRC-32) — same byte layout as the Bench's makeZip */
var CRCT=(function(){var t=[];for(var n=0;n<256;n++){var c=n;for(var k=0;k<8;k++)c=c&1?(0xEDB88320^(c>>>1)):(c>>>1);t[n]=c>>>0}return t})();
function crc32(b){var c=0xFFFFFFFF;for(var i=0;i<b.length;i++)c=CRCT[(c^b[i])&0xFF]^(c>>>8);return(c^0xFFFFFFFF)>>>0}
function u16(n){return[n&255,(n>>>8)&255]}function u32(n){return[n&255,(n>>>8)&255,(n>>>16)&255,(n>>>24)&255]}
function makeZip(files){var enc=new TextEncoder(),parts=[],central=[],off=0;
 files.forEach(function(f){var nb=enc.encode(f.name),db=enc.encode(f.content),crc=crc32(db);
  var lh=[0x50,0x4b,3,4].concat(u16(20),u16(0),u16(0),u16(0),u16(0),u32(crc),u32(db.length),u32(db.length),u16(nb.length),u16(0));
  parts.push(new Uint8Array(lh),nb,db);
  var ch=[0x50,0x4b,1,2].concat(u16(20),u16(20),u16(0),u16(0),u16(0),u16(0),u32(crc),u32(db.length),u32(db.length),u16(nb.length),u16(0),u16(0),u16(0),u16(0),u32(0),u32(off));
  central.push(new Uint8Array(ch),nb);off+=lh.length+nb.length+db.length});
 var cd=0;central.forEach(function(c){cd+=c.length});
 var eo=[0x50,0x4b,5,6].concat(u16(0),u16(0),u16(files.length),u16(files.length),u32(cd),u32(off),u16(0));
 return new Blob(parts.concat(central,[new Uint8Array(eo)]),{type:"application/zip"})}
var DL=null;try{if(window.claude&&window.claude.use)window.claude.use("downloads").then(function(d){DL=d}).catch(function(){})}catch(e){}
function saveBlob(blob,name){if(DL){DL.save({filename:name,data:blob}).then(function(){BASE0=null},function(){unsaved();toast&&toast("Download cancelled")});return}plainSave(blob,name)}
function plainSave(blob,name){var a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000)}
function zipName(){return((S.entity_en.trim()||S.entity.trim()||S.v)).replace(/\s+/g,"_")+"_ringg.zip"}
function drawOut(){var v=V[S.v],c=slug(S.entity_en),fam=v.fam==="PDM"?"PDM":v.fam,pend=signs(),G=[],R=asm(),FL=R.files||{},fnames=Object.keys(FL);
 var botN=c+"_"+fam+"_"+S.v+"_bot.md",anN=c+"_"+fam+"_"+S.v+"_analyzer.md";
 var JR=S.journey==="custom"?"The client’s own journey ("+(window.PB_JOURNEY?PB_JOURNEY.steps(S.jsteps):S.jsteps.split(/\n/).filter(function(x){return x.trim()})).length+" steps)":"Standard payment page";
 G.push(["Starting point",[["Bot",v.name],["Path",S.trail]]]);
 G.push(["Basics",[["Client (spoken)",S.entity],["Client (English)",S.entity_en],["Agent",S.agent],["Product",S.pdesc],["Customer name variable",S.namevar],["Name the loan product",onoff(S.spl)]]]);
 var LCS={SMS:"SMS",WhatsApp:"WhatsApp",BOTH:"WhatsApp + SMS"};
 if(v.fam!=="PDM"){
  G.push(["Payment",[["Ways to pay",[S.link&&"Payment link ("+LCS[S.lc]+")",S.branch&&"Branch "+hEn(S.bo)+"–"+hEn(S.bc),S.app&&"App: "+S.appname,S.cash&&"Cash at home"].filter(Boolean).join(" · ")],["After the link is tapped",S.link?JR:""],["Guide payment on the call",S.link&&S.gw?"On":"Off"],["Part payments",{none:"Full amount only",emi:"At least one EMI",any:"Any amount"}[S.pm]]]]);
  var bh=[["Deferral handling",S.accept==="on"?"Agree a date (ACCEPT-PTP) · up to "+S.ceil+" day"+(S.ceil==="1"?"":"s"):"Don’t lock a date (NO-PTP)"]];
  if(v.field)bh.push(["Field-visit lever",onoff(S.field)]);if(v.legal)bh.push(["Legal lever",onoff(S.legal)]);bh.push(["Vehicle",onoff(S.vehicle)]);
  if(hasLocal())bh.push(["Client-specific additions",S.clocal.trim()?"Added ("+S.clocal.trim().length+" characters)":"None"]);
  G.push(["Call behaviour",bh]);
 }else{var pb=[["High risk",onoff(S.hr)]];if(v.pane==="paynow")pb.push(["Payment link",LCS[S.lc]+" · "+JR],["NACH active",onoff(S.nach)],["Part payments",{none:"Full amount only",emi:"At least one EMI",any:"Any amount"}[S.pm]]);
  pb.push(["Weekend note",onoff(S.weekend)],["Bank branch / last 4 digits",onoff(S.bankbr)+" / "+onoff(S.last4)],["Client app",S.app?S.appname:"Off"],["Vehicle",onoff(S.vehicle)],["Client-specific additions",S.clocal.trim()?"Added ("+S.clocal.trim().length+" characters)":"None"]);G.push(["Call behaviour",pb])}
 G.push(["Escalation",[["Where to",[S.escB&&"Nearest branch",S.escT&&"Toll-free "+S.sup,S.escS&&"Supervisor callback"].filter(Boolean).join(" · ")]]]);
 var so=Object.keys(S.signoff).map(function(k){return[labelOf(k),S.signoff[k].by+" · ref "+S.signoff[k].ref]});
 G.push(["Sign-offs",so.length?so:[["Recorded","None"]]]);
 var two=function(k,fn){return'<span style="display:flex;gap:8px;flex:none"><button class="btn quiet sm" data-cp="'+k+'">'+ic("copy","sm")+'Copy</button><button class="btn quiet sm" data-dl="'+k+'" aria-label="Download '+esc(fn)+'">'+ic("download","sm")+'Download</button></span>'};
 var h='<div class="card rv-head"><span class="rv-icon">'+ic("check")+'</span><div class="t"><p class="eyebrow">Review &amp; build</p><h1 class="h1" id="rvH" tabindex="-1">Ready to build</h1><p class="lead" style="margin-top:4px">'+nw(PLAIN[S.v])+' for '+esc(S.entity_en)+', spoken by '+esc(S.agent)+'.</p>'+
  (pend.length?'<div class="note att">'+ic("alert")+'<span class="txt">Before this bot goes live, add sign-off for: <b>'+esc(pend.join(", "))+'</b>. You can still build and test now.</span></div>':'')+
  '</div><button class="btn quiet sm" id="backEdit">'+ic("arrowL","sm")+'Back to setup</button></div>';
 h+='<div class="rv-grid"><section class="card rv-card" aria-labelledby="rvS"><h2 id="rvS">Your settings</h2>'+G.map(function(g){return'<div class="kvg"><h3>'+g[0]+'</h3><dl class="kv">'+g[1].map(function(r){return'<div><dt>'+esc(r[0])+'</dt><dd'+(r[1]?"":' class="none"')+'>'+(r[0]==="Customer name variable"&&r[1]?'<code>'+esc(r[1])+'</code>':esc(r[1]||"—"))+'</dd></div>'}).join("")+'</dl></div>'}).join("")+'</section>';
 h+='<div><section class="card rv-card" aria-labelledby="rvF"><h2 id="rvF">Files</h2>'+
  frow("file",botN,"The full bot prompt",two("bot",botN))+
  frow("file",anN,"The analyzer prompt",two("analyzer",anN))+
  frow("zip",zipName(),fnames.length+" files, ready to load into Ringg",'<button class="btn sm" data-dl="zip">'+ic("download","sm")+'Download</button>')+
  '<details class="inner"><summary>'+ic("right","sm")+'What’s inside the zip</summary><ul>'+fnames.map(function(f){return'<li style="align-items:center"><code>'+esc(f)+'</code><span style="flex:1">'+esc(FDESC[f]||"Ringg")+'</span><button class="link" data-cpf="'+esc(f)+'" aria-label="Copy '+esc(f)+'">Copy</button></li>'}).join("")+'</ul></details>'+
  frow("save",c+"_"+S.v+"_setup.json","Your settings, to reload this build later",'<button class="btn quiet sm" data-dl="json">'+ic("download","sm")+'Save</button>')+'</section>';
 h+='<section class="card rv-card" aria-labelledby="rvC"><h2 id="rvC">Checks</h2><ul class="checks"><li>'+ic("check","ok")+'<span>No missing details in the bot or the analyzer</span></li><li>'+ic("check","ok")+'<span>Bot and analyzer are built from the same settings</span></li><li>'+(pend.length?ic("alert","att")+'<span>'+pend.length+' sign-off'+(pend.length>1?"s":"")+' still to add before go-live</span>':ic("check","ok")+'<span>Sign-offs recorded</span>')+'</li></ul></section></div></div>';
 $("phase2").innerHTML=h;
 $("backEdit").onclick=backToSetup;
 $("phase2").onclick=function(e){var bt=e.target.closest("button");if(!bt)return;var R2=asm();
  if(bt.dataset.dl==="json")saved();   /* only this file can be loaded again */
  function copied(tx,what){var done=function(){
    if(bt._t)clearTimeout(bt._t);else{bt._o=bt.innerHTML;bt.style.minWidth=bt.offsetWidth+"px"}
    bt.innerHTML=(bt.classList.contains("link")?"":ic("check","sm"))+"Copied";pop(bt.querySelector(".ic"));
    toast("Copied "+what,"check");
    bt._t=setTimeout(function(){bt.innerHTML=bt._o;bt.style.minWidth="";bt._t=null},1600)};
   window.__pbLastCopy=tx;
   if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(tx).then(done,done);else done()}
  if(bt.dataset.cp)copied(bt.dataset.cp==="bot"?R2.bot:R2.analyzer,"the "+(bt.dataset.cp==="bot"?"bot":"analyzer")+" prompt");
  if(bt.dataset.cpf)copied(R2.files[bt.dataset.cpf],bt.dataset.cpf);
  if(bt.dataset.dl==="bot"||bt.dataset.dl==="analyzer"){var isB=bt.dataset.dl==="bot";saveBlob(new Blob([isB?R2.bot:R2.analyzer],{type:"text/markdown;charset=utf-8"}),isB?botN:anN);toast("Downloaded "+(isB?botN:anN),"check")}
  if(bt.dataset.dl==="json"){var st={};for(var k in S)if(k!=="trail")st[k]=S[k];
   trimAll(st);
   saveBlob(new Blob([JSON.stringify({pb_setup:1,variant:S.v,scope:S.trail,settings:st,built:new Date().toISOString()},null,2)],{type:"application/json"}),c+"_"+S.v+"_setup.json");toast("Settings saved","check")}
  if(bt.dataset.dl==="zip"){saveBlob(makeZip(Object.keys(R2.files).map(function(n){return{name:n,content:R2.files[n]}})),zipName());toast("Downloaded "+zipName(),"check")}}}
/* ---- load a saved setup ---- */
function loadSetup(file){var fr=new FileReader();fr.onload=function(){var j;try{j=JSON.parse(fr.result)}catch(e){j=null}
  if(!j||!j.settings||!V[j.variant]||!PB_ENGINE[j.variant]){toast("That file isn’t a saved Prompt Builder setup","alert");return}
  var base=fresh(j.variant);for(var k in base)if(k!=="v"&&k in j.settings&&typeof j.settings[k]===typeof base[k])base[k]=j.settings[k];
  if(j.settings.signoff&&typeof j.settings.signoff==="object")base.signoff=j.settings.signoff;
  if(V[j.variant].scope)for(var s2 in V[j.variant].scope)base[s2]=V[j.variant].scope[s2];
  var left=V[j.variant].fam==="NPA"?npaLoaded(j.variant,base,j.settings):[];
  openCfg(j.variant,typeof j.scope==="string"?j.scope:null,base);toast("Loaded the setup for "+(base.entity_en||PLAIN[j.variant]),"check");
  if(left.length)toast($("toast").textContent+". Not carried over from this older file: "+left.join(", ")+".","alert")};
 fr.readAsText(file)}
function frow(icn,name,desc,btn){return'<div class="frow"><span class="fi">'+ic(icn)+'</span><div class="t"><code>'+esc(name).replace(/_/g,"_<wbr>")+'</code><small>'+desc+'</small></div>'+btn+'</div>'}

try{HX.l[HX.n]={v:"home"};history.replaceState({ps:1,n:HX.n,s:{v:"home"}},"")}catch(e){}
drawReg();
})();
