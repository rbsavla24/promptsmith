const fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');
function tpl(id){const m=html.match(new RegExp('<script id="'+id+'" type="application/json">([\\s\\S]*?)</script>'));JSON.parse(m[1]);return m[1];}
const T={M:tpl('pdmMaintainTpl'),MA:tpl('pdmMaintainAtpl'),P:tpl('pdmPayNowTpl'),PA:tpl('pdmPayNowAtpl')};
const out=`/* PDM family engine — lifted verbatim from Bench v9.68 (PDM v1.0 engine, resolveBlocks, nameSwap,
   parseJourneySteps, Ringg split, NUGUARD blockers). Variants: pdmNN, pdmLR, pdmHR, pdmHRP. No deps. */
(function(){
"use strict";
window.PB_ENGINE = window.PB_ENGINE || {};
var TPL_M=${T.M};
var ATPL_M=${T.MA};
var TPL_P=${T.P};
var ATPL_P=${T.PA};

/* ---- Bench globals (verbatim) ---- */
function parseJourneySteps(raw){raw=(raw||"").replace(/\\r/g,"").trim();if(!raw)return [];var steps;if((raw.match(/(?:^|\\s)\\d+[.)]\\s+\\S/g)||[]).length>=2){steps=raw.split(/(?:^|\\s)\\d+[.)]\\s+/);}else if((raw.match(/["“”][^"“”]+["“”]/g)||[]).length>=2){steps=raw.match(/["“”][^"“”]+["“”]/g);}else{steps=raw.split(/\\n/);if(steps.length===1&&(steps[0].match(/।/g)||[]).length>=2){steps=steps[0].split("।").map(function(s){return s.trim();}).filter(Boolean).map(function(s){return s+"।";});}}return steps.map(function(s){s=(s||"").trim().replace(/^\\d+[.)]\\s*/,"");s=s.replace(/^["“”\\x27]+/,"").replace(/["“”\\x27]+$/,"");return s.trim();}).filter(Boolean);}
function resolveBlocks(text,d){
  var toks=text.split(/(\\[\\[(?:IF|ELSE|ENDIF) \\w+\\]\\])/);
  var out=[],stack=[];
  for(var i=0;i<toks.length;i++){var t=toks[i];
    var m=t.match(/^\\[\\[(IF|ELSE|ENDIF) (\\w+)\\]\\]$/);
    if(!m){ if(stack.every(function(s){return s[1];})) out.push(t); continue; }
    var k=m[1],f=m[2],pf;
    if(k==="IF") stack.push([f,!!d[f]]);
    else if(k==="ELSE"){pf=stack.pop()[0]; if(pf!==f)throw new Error("ELSE mismatch "+pf+"/"+f); stack.push([f,!d[f]]);}
    else {pf=stack.pop()[0]; if(pf!==f)throw new Error("ENDIF mismatch "+pf+"/"+f);}
  }
  if(stack.length)throw new Error("unclosed blocks");
  return out.join("");
}
function nameSwap(b,c){return (c&&c.name_var==='customer_name')?b.split('@{{callee_name}}').join('@{{customer_name}}'):b;}

/* ---- PDM v1.0 engine (verbatim) ---- */
var HI={'0':'शून्य','1':'एक','2':'दो','3':'तीन','4':'चार','5':'पाँच','6':'छह','7':'सात','8':'आठ','9':'नौ'};
var EN={'0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','8':'eight','9':'nine'};
function grp(n){var d=String(n).split('').filter(function(c){return /\\d/.test(c);});var g=[];var i=0,pi=0,p=[2,3,2,3];while(i<d.length){var k=p[pi%4];g.push(d.slice(i,i+k));i+=k;pi++;}return g;}
function supHi(n){return grp(n).map(function(a){return a.map(function(c){return HI[c];}).join(', ');}).join('। ');}
function supEn(n){return grp(n).map(function(a){return a.map(function(c){return EN[c];}).join(', ');}).join('. ');}
function derivePDM(c){var d=Object.assign({},c);
  d.support_spoken_hi=(c.esc_tollfree&&c.support_number)?supHi(c.support_number):'';
  d.support_spoken_en=(c.esc_tollfree&&c.support_number)?supEn(c.support_number):'';
  d.link_channel_out=(c.link_channel==='BOTH')?'WhatsApp और SMS':(c.link_channel||'WhatsApp');
  var ini=(c.entity_name_en||'client').split(/\\s+/).map(function(w){return w[0];}).join('').toLowerCase()||'client';
  var ag=(c.agent_name||'bot').toLowerCase().replace(/[^a-z0-9]/g,'')||'bot';
  if(c.journey&&c.journey.mode==='custom'&&c.journey.steps&&c.journey.steps.length){d.custom_journey=true;d.journey_steps=c.journey.steps.map(function(s){return '   - "'+s+'" [Wait]';}).join('\\n');}else{d.custom_journey=false;d.journey_steps='';}
  d.bot_pin=ag+'-'+ini+'-pdm-golden-v1.0';return d;}
function renderPDM(tpl,cfg){var d=derivePDM(cfg);
  var body=tpl.split('<!-- BODY-START -->\\n')[1].split('\\n<!-- BODY-END -->')[0];
  body=resolveBlocks(body,d);
  for(var i=0;i<4;i++){var prev=body;for(var k in d){if(typeof d[k]==='string')body=body.split('{{'+k+'}}').join(d[k]);}if(body===prev)break;}
  return nameSwap(body,cfg);}
function leftover(o){return (o.match(/(^|[^@])(\\{\\{[a-zA-Z_.]+\\}\\})/g)||[]).length+(o.match(/\\[\\[(?:IF|ELSE|ENDIF) /g)||[]).length;}

/* ---- Ringg split (verbatim) ---- */
var SEC=[['## First Message','1_First_Message.md','FIRST MESSAGE'],['## Objective','2_Objective.md','OBJECTIVE'],['## Response Guidelines','3_Response_Guidelines.md','RESPONSE GUIDELINES'],['## Conversation Script','4_Conversation_Flow.md','CONVERSATION FLOW'],['## FAQs','5_FAQs.md','FAQs'],['## Variables','6_Variables.md','VARIABLES']];
function split(bot,ana){var files=[];var pos=SEC.map(function(s){return bot.indexOf(s[0]);});
  for(var i=0;i<SEC.length;i++){if(pos[i]<0)continue;var end=bot.length;for(var j=i+1;j<SEC.length;j++){if(pos[j]>=0){end=pos[j];break;}}
    var chunk=bot.slice(pos[i],end).replace(/^## [^\\n]*\\n/,'').replace(/^\\s+/,'').replace(/\\s+$/,'');
    files.push({name:SEC[i][1],content:'# '+SEC[i][2]+'\\n\\n'+chunk});}
  files.push({name:'7_Analytics_Prompt.md',content:'# ANALYTICS / DISPOSITION PROMPT\\n\\n'+(ana||'').replace(/\\s+$/,'')});
  return files;}

/* ---- UI cfg -> Bench cfgFrom() object. pane 'M' = pdmMaintain, 'P' = pdmPayNow ---- */
function s(v){return String(v==null?'':v).trim();}
function benchCfg(pane,u){
  var c={entity_name:s(u.entity),agent_name:s(u.agent),entity_name_en:s(u.entity_en),product_desc:s(u.pdesc),
    support_number:s(u.sup),high_risk:!!u.hr,vehicle:!!u.vehicle,weekend_due:!!u.weekend,
    say_bank_branch:u.bankbr!==false,say_bank_last4:u.last4!==false,say_product_label:u.spl!==false,
    name_var:u.namevar||'callee_name',esc_branch:!!u.escB,esc_tollfree:!!u.escT,esc_supervisor:!!u.escS,
    client_local:s(u.client_local)};
  c.app_name=s(u.appname);
  c.app_pay=u.app!==false;
  if(pane==='P'){
    c.journey=(u.journey==='custom')?{mode:'custom',steps:parseJourneySteps(s(u.jsteps))}:{mode:'default'};
    c.link_channel=u.lc||'WhatsApp';
    c.resend_limit_en=(String(u.resend)==='2'||u.resend==='TWICE')?'TWICE':'ONCE';
    c.nach_active=!!u.nach;
    var pm=u.pm||'none';c.partial_salvage=pm!=='none';c.partial_any=pm==='any';
  } else {c.partial_salvage=false;c.partial_any=false;c.nach_active=false;}
  return c;}

/* ---- NUGUARD blockers() wording, plus the engine's own esOK early-return ---- */
function blockersFor(pane,u){var B=[];
  [['entity','Client name (spoken)'],['agent','Agent name'],['entity_en','Client name (English)'],['pdesc','Product description']].forEach(function(p){if(!s(u[p[0]]))B.push(p[1]+' is empty');});
  var b=!!u.escB,t=!!u.escT,sv=!!u.escS;
  if(!(b||t||sv))B.push('Escalation has no destination');
  if(t&&sv)B.push('Escalation: toll-free and supervisor both on');
  if(t&&!s(u.sup))B.push('Toll-free on but no support number');
  if(u.app!==false&&!s(u.appname))B.push('App mode on but no app name');
  if(pane==='P'&&u.journey==='custom'&&parseJourneySteps(s(u.jsteps)).length===0)B.push('Custom journey with zero steps');
  return B;}

function make(id,pane,scope){
  var TPL=pane==='M'?TPL_M:TPL_P, ATPL=pane==='M'?ATPL_M:ATPL_P;
  var defaults={entity:"",agent:"",entity_en:"",pdesc:"",namevar:"callee_name",spl:true,app:true,appname:"",
    lc:"WhatsApp",resend:"1",journey:"default",jsteps:"",pm:"none",vehicle:false,hr:false,nach:true,weekend:false,
    bankbr:true,last4:true,escB:true,escT:true,escS:false,sup:"",client_local:""};
  for(var k in scope)defaults[k]=scope[k];
  PB_ENGINE[id]={pane:pane==='M'?'pdmMaintain':'pdmPayNow',templates:{bot:TPL,analyzer:ATPL},defaults:defaults,scope:scope,
    assemble:function(u){u=Object.assign({},defaults,u||{});for(var k in scope)u[k]=scope[k];
      var c=benchCfg(pane,u),blockers=blockersFor(pane,u),d=derivePDM(c);
      var flags={};for(var k2 in d)if(typeof d[k2]==='boolean')flags[k2]=d[k2];
      var params={};for(var k3 in d)if(typeof d[k3]==='string')params[k3]=d[k3];
      var esOK=(c.esc_branch||c.esc_tollfree||c.esc_supervisor)&&!(c.esc_tollfree&&c.esc_supervisor);
      if(!esOK)return {bot:'',analyzer:'',files:{},blockers:blockers,params:params,flags:flags,leftover:0,
        error:'Escalation SOP invalid — pick at least one; toll-free and supervisor cannot both be on.'};
      var bot=renderPDM(TPL,c),ana=renderPDM(ATPL,c);
      if(c.client_local)bot+='\\n\\n===== CLIENT_LOCAL SECTION (reviewed additions) =====\\n'+c.client_local;
      var files={};split(bot,ana).forEach(function(f){files[f.name]=f.content;});
      return {bot:bot,analyzer:ana,files:files,blockers:blockers,params:params,flags:flags,leftover:leftover(bot)+leftover(ana)};}};
}
make('pdmNN','P',{nach:false});
make('pdmLR','M',{hr:false});
make('pdmHR','M',{hr:true});
make('pdmHRP','P',{hr:true,nach:true});
})();
`;
fs.writeFileSync(process.argv[3],out);
