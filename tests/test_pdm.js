// Parity harness: drives the real Bench (v9.68) PDM panes and compares byte-for-byte with engine/pdm.js.
// usage: node test_pdm.js [path/to/bench.html]
const path=require('path'),fs=require('fs');const {chromium}=require('playwright');
const BENCH=process.argv[2]||require('path').resolve(__dirname,'..','sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html');
global.window=global;require(path.join(__dirname,'..','engine','raw','pdm.js'));
const CARD={pdmNN:'cardPdmNN',pdmLR:'cardPdmLR',pdmHR:'cardPdmHRnoPL',pdmHRP:'cardPdmHRwPL'};
const client={entity:'सनराइज़ फाइनेंस',agent:'नेहा',entity_en:'Sunrise Finance Ltd',pdesc:'Two Wheeler Loan',sup:'18002091234',appname:'Sunrise App'};
const FW={entity:'First Wave Bank',agent:'प्रिया',entity_en:'First Wave Bank',pdesc:'Personal Loan',sup:'8888888888',appname:'First Wave App'};
function configs(v){const P=v==='pdmNN'||v==='pdmHRP';const L=[
  ['FW defaults',{...FW}],
  ['client identity',{...client}],
  ['toggles A',{...client,vehicle:true,weekend:true,bankbr:false,last4:false,spl:false,namevar:'customer_name',app:false,appname:''}],
  ['esc S only',{...FW,escB:false,escT:false,escS:true,vehicle:true}],
  ['esc B only + local',{...client,escT:false,client_local:'Local note: speak slowly.'}],
  ['hr flip',{...client,hr:true,weekend:true}],
  ['esc invalid',{...FW,escT:true,escS:true}]];
  if(P)L.push(['P: SMS/TWICE/emi',{...client,lc:'SMS',resend:'2',pm:'emi'}],
    ['P: BOTH/any/custom',{...client,lc:'BOTH',pm:'any',journey:'custom',jsteps:'1. App खोलिए\n2. Pay पर tap कीजिए\n3. UPI PIN डालिए'}],
    ['P: nach off + vehicle',{...FW,nach:false,vehicle:true,hr:false}]);
  return L;}
(async()=>{
  const br=await chromium.launch();let fail=0;const tbl={};
  for(const v of Object.keys(CARD)){const E=PB_ENGINE[v];const pfx=E.pane==='pdmMaintain'?'pdmM':'pdmP';tbl[v]=[0,0];
    for(const [name,c0] of configs(v)){
      const u={...E.defaults,...c0};
      const page=await br.newPage();await page.goto('file://'+BENCH);await page.waitForFunction(()=>window.__pdmPanes);
      const bench=await page.evaluate(({card,pfx,u})=>{const $=id=>document.getElementById(id);
        $(card).click();
        const set=(id,val)=>{const e=$(id);if(!e)return;if(e.type==='checkbox')e.checked=!!val;else e.value=val;};
        set(pfx+'_entity',u.entity);set(pfx+'_agent',u.agent);set(pfx+'_eneng',u.entity_en);set(pfx+'_pdesc',u.pdesc);
        set(pfx+'_namevar',u.namevar);set(pfx+'_sPL',u.spl);set(pfx+'_mApp',u.app);set(pfx+'_appname',u.appname);
        if(!$(pfx+'_hr').disabled)set(pfx+'_hr',u.hr);if($(pfx+'_nach')&&!$(pfx+'_nach').disabled)set(pfx+'_nach',u.nach);
        set(pfx+'_vehicle',u.vehicle);set(pfx+'_weekend',u.weekend);set(pfx+'_bankbr',u.bankbr);set(pfx+'_banklast4',u.last4);
        set(pfx+'_escB',u.escB);set(pfx+'_escT',u.escT);set(pfx+'_escS',u.escS);set(pfx+'_supno',u.sup);set(pfx+'_clocal',u.client_local);
        set(pfx+'_lc',u.lc);set(pfx+'_resend',u.resend==='2'?'TWICE':'ONCE');set(pfx+'_jmode',u.journey);set(pfx+'_jsteps',u.jsteps);
        if($(pfx+'_pmode')){set(pfx+'_pmode',u.pm);set(pfx+'_ps',u.pm!=='none');}
        $(pfx+'_entity').dispatchEvent(new Event('input',{bubbles:true}));
        const pv=$(pfx+'_preview');
        if($(pfx+'_verdict').textContent==='fix esc')return {bot:'',ana:'',files:{},invalid:true};
        $(pfx+'_vBot').click();const bot=pv.textContent;$(pfx+'_vAna').click();const ana=pv.textContent;$(pfx+'_vBot').click();
        const files={};window.__ringg.split(bot,ana).forEach(f=>files[f.name]=f.content);
        return {bot,ana,files,hr:$(pfx+'_hr').checked,nach:$(pfx+'_nach')?$(pfx+'_nach').checked:null};},{card:CARD[v],pfx,u});
      await page.close();
      const r=E.assemble(c0);const diffs=[];
      if(r.bot!==bench.bot)diffs.push('bot');if(r.analyzer!==bench.ana)diffs.push('analyzer');
      if(JSON.stringify(r.files)!==JSON.stringify(bench.files))diffs.push('files');
      if(!!bench.invalid!==!!r.error)diffs.push('esc-invalid');
      if(!bench.invalid&&r.leftover!==0)diffs.push('leftover');
      tbl[v][1]++;if(diffs.length){fail++;console.log('FAIL',v,name,diffs.join(','));
        fs.writeFileSync(path.join(require('path').resolve(__dirname,'..','tests/out'),v+'_'+name.replace(/\W+/g,'_')+'.bench.md'),bench.bot);}
      else{tbl[v][0]++;console.log('PASS',v,name,r.bot.length,r.analyzer.length,r.blockers.length?r.blockers:'');}
    }}
  await br.close();console.log(JSON.stringify(tbl));process.exit(fail?1:0);
})();
