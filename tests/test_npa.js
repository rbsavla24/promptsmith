// Parity harness: drives the real NPA Voice_Bot_Prompt_Builder (vbpb.html) and compares its exported ZIP
// byte-for-byte with engine/npa.js assemble(cfg).  usage: node test_npa.js [path/to/vbpb.html]
const path=require('path'),fs=require('fs'),zlib=require('zlib');const {chromium}=require('playwright');
const VB=process.argv[2]||require('path').resolve(__dirname,'..','sources/Voice_Bot_Prompt_Builder.html');
global.window=global;require(path.join(__dirname,'..','engine','raw','npa.js'));
const NOW='2026-12-21T10:30:00.000Z';
function unzip(buf){const out={};let p=0;while(buf.readUInt32LE(p)===0x04034b50){const m=buf.readUInt16LE(p+8),cs=buf.readUInt32LE(p+18),nl=buf.readUInt16LE(p+26),xl=buf.readUInt16LE(p+28);
  const name=buf.slice(p+30,p+30+nl).toString('utf8'),d=buf.slice(p+30+nl+xl,p+30+nl+xl+cs);out[name]=(m===8?zlib.inflateRawSync(d):d).toString('utf8');p+=30+nl+xl+cs;}return out;}
const ID={bank_name:'Sunrise Finance',agent_name:'Neha',toll_free:'1800 209 1234',helpline_number:'1800 300 4000',cash_partner:'PayPoint stores',
  app_name:'Sunrise app',bbps_biller_name:'Sunrise Finance Loans',bbps_biller_alt:'Sunrise Fin',cibil_lanes_approval:'CMP-1',care_hours:'Monday to Friday, 9 to 6'};
function configs(arch){
  const E=PB_ENGINE['npa_'+arch],sch=E.schema,flip={},flipA={},flipB={},sel3={};
  const toggles=sch.filter(f=>f.type==='checkbox'&&!/^mod_/.test(f.key)),selects=sch.filter(f=>f.type==='select');
  toggles.forEach((f,i)=>{flip[f.key]=!f.default;(i%2?flipB:flipA)[f.key]=!f.default;});
  selects.forEach((f,i)=>{const o=f.options.map(x=>x.value),alt=o.find(v=>v!==f.default);flip[f.key]=alt;(i%2?flipA:flipB)[f.key]=alt;if(o.length>2)sel3[f.key]=o[2];});
  const mods={};E.modules.forEach(m=>{mods[m.field]=true;if(m.approval_field)mods[m.approval_field]='CMP-2026-'+m.id.length;});
  const L=[['defaults',{}],['preset0+identity',{_preset:0,...ID}],['identity, all flipped',{...ID,...flip}],
    ['identity+all modules',{_preset:0,...ID,...mods}],['flipA+male',{...ID,...flipA,agent_gender:'male',agent_name:'Arjun'}],
    ['flipB+journeys+aliases',{...ID,...flipB,...sel3,pay_app:true,pay_link:true,app_journey:{mode:'custom',steps:['Open the app','Tap Pay','Enter UPI PIN']},
      link_journey:{mode:'custom',steps:['Open the link','Pay']},runtime_aliases:{loan_amount:'amt_due'}}],
    ['modules+flipped',{...ID,...flip,...mods}]];
  E.modules.forEach(m=>{const c={_preset:0,...ID,[m.field]:true};if(m.approval_field)c[m.approval_field]='CMP-77';L.push(['module '+m.id,c]);});
  (E.presets||[]).forEach((p,i)=>{if(i)L.push(['preset '+p.label,{_preset:i,...ID}]);});
  return L;}
(async()=>{
  const br=await chromium.launch();let fail=0;const tbl={};
  for(const A of PB_ENGINE_NPA_META.archetypes){const arch=A.id,E=PB_ENGINE[A.engine];tbl[arch]={zip:0,render:0,fail:0};
    for(const [name,cfg] of configs(arch)){
      const ctxB=await br.newContext({acceptDownloads:true});const page=await ctxB.newPage();
      await page.clock.setFixedTime(new Date(NOW));
      await page.goto('file://'+VB+'#new');await page.waitForFunction(()=>window.__VB);
      const ui=await page.evaluate(({arch,cfg})=>{const V=window.__VB;V.pick(arch,cfg._preset===undefined?null:cfg._preset);V.startBuilder();
        for(const k in cfg)if(k[0]!=='_')V.setVal(k,JSON.parse(JSON.stringify(cfg[k])));V.generate();
        const r=V.realResult();return {blocked:(r.blocked||[]).map(x=>x.msg),files:r.files};},{arch,cfg});
      const mine=E.assemble({...cfg,_now:NOW});const diffs=[];
      const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
      if(!same(ui.blocked,mine.blockers))diffs.push('blockers '+JSON.stringify(ui.blocked)+' vs '+JSON.stringify(mine.blockers));
      let mode='render';
      if(!ui.blocked.length){mode='zip';
        const [dl]=await Promise.all([page.waitForEvent('download'),page.evaluate(()=>document.getElementById('btnZip').click())]);
        const buf=fs.readFileSync(await dl.path()),z=unzip(buf);
        if(dl.suggestedFilename()!==mine.zipName)diffs.push('zipname '+dl.suggestedFilename()+' vs '+mine.zipName);
        const zk=Object.keys(z).map(k=>k.slice(mine.zipDir.length));if(!same(zk,Object.keys(mine.files)))diffs.push('names '+zk+' | '+Object.keys(mine.files));
        for(const k in z){const n=k.slice(mine.zipDir.length);if(z[k]!==mine.files[n])diffs.push('file '+n);}
        if(!Buffer.from(mine.zip()).equals(buf))diffs.push('zip bytes differ');
      }else{for(const n in ui.files)if(ui.files[n]!==mine.files[n])diffs.push('file '+n);}
      tbl[arch][mode]++;if(diffs.length){tbl[arch].fail++;fail++;console.log('FAIL',arch,name,diffs.slice(0,5).join('; '));}
      else console.log('ok  ',arch.padEnd(10),mode.padEnd(6),name);
      await ctxB.close();}}
  await br.close();console.table(tbl);console.log(fail?fail+' FAILED':'ALL PARITY');process.exit(fail?1:0);})();
