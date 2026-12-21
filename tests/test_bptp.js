// Parity harness: Bench UI (p-buildbptp) vs PB_ENGINE.{bx,b2v2,b3}.assemble — byte-for-byte.
// usage: node engine/test_bptp.js [bench.html]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const BENCH=process.argv[2]||require('path').resolve(__dirname,'..','sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html');
require(path.join(__dirname,'..','engine','raw','bptp.js'));const E=globalThis.PB_ENGINE;
const ID={entity:'मुथूट कैपिटल सर्विसेज',agent:'Priya',entity_en:'Muthoot Capital Services',pdesc:'Vehicle Loan',appname:'Muthoot Fincorp one',sup:'04847119400'};
const CFGS={
 A_defaults_identity:{},
 B_nolink_noptp:{link:false,lc:'WhatsApp',gw:false,accept:'off',ceil:'1',pm:'none',namevar:'customer_name',spl:false},
 C_cash_sup_vehicle:{branch:false,app:false,appname:'',cash:true,escT:false,escS:true,vehicle:true,ceil:'3',pm:'any',lc:'BOTH',resend:'2',bo:'9',bc:'18'},
 D_journey_local:{journey:'custom',jsteps:'1. link खोलिए — UPI app खुलेगा\n2. PIN डालकर confirm कीजिए',clocal:'Client note: Sunday collections paused.',field:false,legal:false,escB:false},
 E_escB_only_applink:{escT:false,escS:false,link:false,cash:true,branch:false,sup:''},
 F_english_id_flip:{entity:'First Wave Bank',entity_en:'First Wave Bank',agent:'Ananya',pdesc:'Loan',appname:'First Wave',sup:'9898789878',field:true,legal:true,gw:false,lc:'WhatsApp',accept:'on',ceil:'3',pm:'any',vehicle:true}
};
function readZip(buf){const out={};let i=0;while(buf.readUInt32LE(i)===0x04034b50){const sz=buf.readUInt32LE(i+18),nl=buf.readUInt16LE(i+26),xl=buf.readUInt16LE(i+28);
  const name=buf.slice(i+30,i+30+nl).toString('utf8');out[name]=buf.slice(i+30+nl+xl,i+30+nl+xl+sz).toString('utf8');i+=30+nl+xl+sz;}return out;}
function firstDiff(a,b){let i=0;while(i<a.length&&a[i]===b[i])i++;return i+': bench «'+a.slice(i,i+80)+'» engine «'+b.slice(i,i+80)+'»';}
(async()=>{
 const br=await chromium.launch();const ctx=await br.newContext();const pg=await ctx.newPage();
 const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('dialog',d=>{errs.push('dialog:'+d.message());d.dismiss();});
 await pg.goto('file://'+BENCH);await pg.waitForTimeout(800);
 let pass=0,fail=0;const table={};
 for(const v of ['bx','b2v2','b3'])for(const [name,over] of Object.entries(CFGS)){
  const cfg=Object.assign({},E[v].defaults,ID,over);
  const bench=await pg.evaluate(({v,s})=>{const $=id=>document.getElementById(id);
   const val=(id,x)=>{$(id).value=x;},chk=(id,x)=>{$(id).checked=!!x;};
   val('bx_variant',v);val('bx_entity',s.entity);val('bx_agent',s.agent);val('bx_eneng',s.entity_en);val('bx_pdesc',s.pdesc);
   val('bx_namevar',s.namevar);chk('bx_sPL',s.spl);chk('bx_linkon',s.link);chk('bx_chBranch',s.branch);chk('bx_chApp',s.app);
   val('bx_lc',s.lc);val('bx_resend',s.resend==='2'?'TWICE':'ONCE');val('bx_jmode',s.journey);val('bx_jsteps',s.jsteps||'');
   val('bx_bo',s.bo);val('bx_bc',s.bc);val('bx_appname',s.appname);chk('bx_fieldvisit',s.field);chk('bx_legal',s.legal);chk('bx_cashhome',s.cash);
   val('bx_accept',s.accept);val('bx_ceiling',s.ceil);chk('bx_gw',s.gw);val('bx_pmode',s.pm);chk('bx_ps',s.pm!=='none');chk('bx_vehicle',s.vehicle);
   chk('bx_escB',s.escB);chk('bx_escT',s.escT);chk('bx_escS',s.escS);val('bx_supno',s.sup);val('bx_clocal',s.clocal||'');
   window.linkSync('bx');['bx_variant','bx_entity','bx_supno'].forEach(id=>$(id).dispatchEvent(new Event('input',{bubbles:true})));
   if($('bx_gen').disabled)return {disabled:true};
   $('bx_gen').click();const p=$('bx_preview');$('bx_vBot').click();const bot=p.textContent;$('bx_vAna').click();const ana=p.textContent;$('bx_vBot').click();
   return {bot,ana};},{v,s:cfg});
  const eng=E[v].assemble(cfg);const key=v+'/'+name;const issues=[];
  if(bench.disabled){issues.push('bench Generate disabled; engine blockers='+JSON.stringify(eng.blockers));}
  else{
   const b64=await pg.evaluate(()=>new Promise(res=>{const oc=HTMLAnchorElement.prototype.click;
     HTMLAnchorElement.prototype.click=function(){HTMLAnchorElement.prototype.click=oc;fetch(this.href).then(r=>r.arrayBuffer()).then(b=>{let s='';new Uint8Array(b).forEach(x=>s+=String.fromCharCode(x));res(btoa(s));});};
     document.getElementById('bx_rzip').click();}));   // Bench's own makeZip blob, captured instead of downloaded
   const files=readZip(Buffer.from(b64,'base64'));
   if(bench.bot!==eng.bot)issues.push('bot '+firstDiff(bench.bot,eng.bot));
   if(bench.ana!==eng.analyzer)issues.push('analyzer '+firstDiff(bench.ana,eng.analyzer));
   const names=Object.keys(files);if(JSON.stringify(names)!==JSON.stringify(Object.keys(eng.files)))issues.push('file list '+names+' vs '+Object.keys(eng.files));
   names.forEach(n=>{if(files[n]!==eng.files[n])issues.push('file '+n);});
   if(eng.blockers.length)issues.push('engine blockers but bench generated: '+eng.blockers);
  }
  if(issues.length){fail++;console.log('FAIL',key,issues.join(' | '));}else{pass++;console.log('PASS',key,eng.bot.length+'B bot,',Object.keys(eng.files).length,'files');}
  table[v]=(table[v]||0)+(issues.length?0:1);
 }
 // blocker wording vs Bench NUGUARD readiness rail
 const BCF=[{},{escB:false,escT:false,escS:false,app:true,appname:''},{escT:true,escS:true,sup:'123',journey:'custom',jsteps:'1.'},{link:false,branch:false,app:false,cash:false,escT:true,sup:''}];
 for(const [i,o] of BCF.entries()){const cfg=Object.assign({},E.bx.defaults,o);
  const rail=await pg.evaluate(s=>{const $=id=>document.getElementById(id);const val=(id,x)=>{$(id).value=x;},chk=(id,x)=>{$(id).checked=!!x;};
   val('bx_variant','bx');['entity','agent','pdesc'].forEach(k=>val('bx_'+k,s[k]));val('bx_eneng',s.entity_en);val('bx_appname',s.appname);val('bx_supno',s.sup);
   chk('bx_linkon',s.link);chk('bx_chBranch',s.branch);chk('bx_chApp',s.app);chk('bx_cashhome',s.cash);chk('bx_escB',s.escB);chk('bx_escT',s.escT);chk('bx_escS',s.escS);
   val('bx_jmode',s.journey);val('bx_jsteps',s.jsteps||'');$('bx_entity').dispatchEvent(new Event('input',{bubbles:true}));
   return [...document.querySelectorAll('#p-buildbptp .nu-rail [data-nu=list] li')].map(li=>li.textContent.trim().replace(/^!/,''));},cfg);
  const eb=E.bx.assemble(cfg).blockers;const ok=JSON.stringify(rail)===JSON.stringify(eb);ok?pass++:fail++;
  console.log(ok?'PASS':'FAIL','blockers#'+i,ok?eb.length+' blockers':'bench '+JSON.stringify(rail)+' engine '+JSON.stringify(eb));}
 console.log('parity:',JSON.stringify(table),'pass',pass,'fail',fail,errs.length?'pageerrors:'+errs.slice(0,3):'');
 await br.close();process.exit(fail?1:0);
})();
