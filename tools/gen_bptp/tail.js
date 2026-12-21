/* ---- UI adapter (new code): ref.html fresh() keys -> Bench bxcfg() shape ---- */
var VARIANTS={bx:{tpl:BXTPL,atpl:BXATPL,render:renderBXR,arender:renderBXR,derive:deriveBXR,field:false,legal:false},
  b2v2:{tpl:BX2v2TPL,atpl:BXATPL,render:renderBXR2f,arender:renderBXR,derive:deriveBXR2f,field:true,legal:false},
  b3:{tpl:BX3TPL,atpl:BX3ATPL,render:renderBXR3,arender:renderBXR3,derive:deriveBXR3,field:true,legal:true}};
function tr(x){return String(x==null?'':x).trim();}
function toBench(id,s){
  return {entity_name:tr(s.entity),agent_name:tr(s.agent),entity_name_en:tr(s.entity_en),product_desc:tr(s.pdesc),
    app_name:tr(s.appname),support_number:tr(s.sup),
    branch_open_24:+s.bo,branch_close_24:+s.bc,resend_limit_en:(String(s.resend)==='2'||s.resend==='TWICE')?'TWICE':'ONCE',
    link_channel:s.lc,vehicle:!!s.vehicle,
    accept_ptp:s.accept==='on',ptp_ceiling_days:+s.ceil,
    gateway_incall:!!s.gw,partial_salvage:s.pm!=='none',partial_any:s.pm==='any',
    esc_branch:!!s.escB,esc_tollfree:!!s.escT,esc_supervisor:!!s.escS,
    ch_branch:!!s.branch,ch_app:!!s.app,variant:id,
    field_visit:!!s.field,legal_threat:!!s.legal,cash_at_home:!!s.cash,
    payment_journey:(s.journey==='custom'?{mode:'custom',steps:parseJourneySteps(s.jsteps||'')}:{mode:'default'}),
    client_local:tr(s.clocal),say_product_label:s.spl!==false,name_var:s.namevar||'callee_name',link_enabled:s.link!==false};
}
/* NUGUARD blockers() for pane bx, evaluated on cfg instead of DOM (wording verbatim) */
function blockersOf(s){
  var B=[];
  [['entity','Client name (spoken)'],['agent','Agent name'],['entity_en','Client name (English)'],['pdesc','Product description']]
    .forEach(function(p){if(!tr(s[p[0]]))B.push(p[1]+' is empty');});
  var b=!!s.escB,t=!!s.escT,x=!!s.escS;
  if(!(b||t||x))B.push('Escalation has no destination');
  if(t&&x)B.push('Escalation: toll-free and supervisor both on');
  if(t){var n=tr(s.sup);if(!n)B.push('Toll-free on but no support number');else if(!/^\d{10,}$/.test(n))B.push('Support number needs at least 10 digits');}
  if(s.app&&!tr(s.appname))B.push('App mode on but no app name');
  if(!(s.link!==false||s.branch||s.app||s.cash))B.push('No payment channel selected — turn on at least one of link / branch / app / cash');
  if(s.journey==='custom'&&parseJourneySteps(tr(s.jsteps)).length===0)B.push('Custom journey with zero steps');
  return B;
}
var ROOT=(typeof window!=='undefined')?window:globalThis;
ROOT.PB_ENGINE=ROOT.PB_ENGINE||{};
Object.keys(VARIANTS).forEach(function(id){
  var V=VARIANTS[id];
  ROOT.PB_ENGINE[id]={
    templates:{bot:V.tpl,analyzer:V.atpl},
    defaults:{entity:"",agent:"",entity_en:"",pdesc:"",namevar:"callee_name",spl:true,link:true,branch:true,app:true,
      lc:"SMS",resend:"1",journey:"default",jsteps:"",bo:"10",bc:"14",appname:"",field:V.field,legal:V.legal,cash:false,
      accept:"on",ceil:"2",gw:true,pm:"emi",vehicle:false,escB:true,escT:true,escS:false,sup:"",clocal:""},
    toBench:function(s){return toBench(id,s);},
    assemble:function(s){
      s=Object.assign({},this.defaults,s||{});
      var c=toBench(id,s),blockers=blockersOf(s),d=null,bot="",ana="",err=null;
      try{d=V.derive(c);
        if(id==='b2v2')d.bot_pin=d.bot_pin.replace('bptpbx-golden-v2.0','bptpb2f-golden-v2.0');
        if(id==='b3')d.bot_pin=d.bot_pin.replace('bptpbx-golden-v2.0','bptpb3-golden-v3.0');
        bot=V.render(V.tpl,c);ana=V.arender(V.atpl,c);
        if(c.client_local)bot+="\n\n===== CLIENT_LOCAL SECTION (reviewed additions) =====\n"+c.client_local;
      }catch(e){err=e.message;bot="";ana="";}
      var files={};if(bot)split(bot,ana).forEach(function(f){files[f.name]=f.content;});
      var params={},flags={};if(d)Object.keys(d).forEach(function(k){var v=d[k];if(typeof v==='boolean')flags[k]=v;else params[k]=v;});
      return {bot:bot,analyzer:ana,files:files,blockers:blockers,params:params,flags:flags,error:err};
    }
  };
});
