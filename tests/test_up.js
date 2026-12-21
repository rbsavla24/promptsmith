/* Parity harness: Bench UI (real panes) vs PB_ENGINE.up4/upb2/upb3.assemble(cfg), byte-for-byte.
   Run: node tests/test_up.js */
const {chromium}=require('playwright');
const fs=require('fs'),path=require('path');
const BENCH='file://'+require('path').resolve(__dirname,'..','sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html');
const OUT=require('path').resolve(__dirname,'..','tests/out');
require(path.join(__dirname,'..','engine','raw','up.js'));
const E=globalThis.PB_ENGINE;
const CARD={up4:'nu-cardUP4',upb2:'cardUPB2',upb3:'cardUPB3'};
const PFX={up4:'u4_',upb2:'upb2_',upb3:'upb3_'};
const ID={entity:'entity',agent:'agent',entity_en:'eneng',pdesc:'pdesc',namevar:'namevar',spl:'sPL',link:'linkon',branch:'chBranch',app:'chApp',
  lc:'lc',resend:'resend',journey:'jmode',jsteps:'jsteps',bo:'bo',bc:'bc',appname:'appname',cash:'cash',ceil:'ceiling',accept:'accept',gw:'gw',
  pm:'pmode',vehicle:'vehicle',field:'field',legal:'legal',sup:'supno'};
const ID0={entity:'बजाज फ़ाइनेंस',agent:'Neha',entity_en:'Bajaj Finance Ltd',pdesc:'Two Wheeler Loan',appname:'Bajaj Finserv',sup:'1800 209 4151'};
const MUT={entity:'मुथूट कैपिटल सर्विसेज',agent:'Priya',entity_en:'Muthoot Capital Services',pdesc:'Vehicle Loan',appname:'Muthoot Fincorp one',sup:'04847119400'};
function configs(v){const fl=v==='upb2'?true:false; // flipped field
  return [
  ['defaults+muthoot',Object.assign({},MUT)],
  ['identity+link off+sms+twice+custname+spl off',Object.assign({},ID0,{link:false,lc:'SMS',resend:'TWICE',namevar:'customer_name',spl:false,field:fl,legal:false})],
  ['branch/app off+cash+noPTP+ceil1+pm none+hours',Object.assign({},ID0,{branch:false,app:false,cash:true,accept:'off',ceil:'1',pm:'none',bo:'9',bc:'17'})],
  ['gw off+pm any+vehicle+ceil3+escS+BOTH',Object.assign({},ID0,{gw:false,pm:'any',vehicle:true,ceil:'3',escT:false,escS:true,lc:'BOTH',field:fl})],
  ['custom journey+escT only+field/legal flip',Object.assign({},ID0,{journey:'custom',jsteps:'1. link खोलिए — UPI app खुलेगा\n2. PIN डालकर confirm कीजिए\n3. done बोलिए',escB:false,escT:true,field:fl,legal:false})],
  ['escB only+app off+legal only',Object.assign({},ID0,{escT:false,app:false,field:false,legal:true,bo:'11',bc:'19'})],
  ['branch-only esc S+link off+cash',Object.assign({},MUT,{escB:false,escT:false,escS:true,link:false,app:false,cash:true,pm:'any'})],
 ];}
async function benchRun(page,v,s){
  await page.goto(BENCH,{waitUntil:'load'});await page.waitForTimeout(500);
  const ex=page.locator('button:visible',{hasText:'Expand all'});if(await ex.count())await ex.first().click();
  await page.click('#'+CARD[v]);await page.waitForTimeout(200);
  const p=PFX[v];
  // order: falsy esc before truthy (auto-exclusion on B2/B3), journey mode before steps
  const keys=Object.keys(ID).filter(k=>k in s&&!(v==='up4'&&(k==='field'||k==='legal'))&&!(v==='upb2'&&k==='legal'));
  const esc=['escB','escT','escS'].sort((a,b)=>(s[a]?1:0)-(s[b]?1:0));
  await page.evaluate(({p,keys,esc,s,ID})=>{
    const set=(id,val)=>{const e=document.getElementById(p+id);if(!e)throw new Error('missing '+p+id);
      if(e.type==='checkbox'){if(e.checked!==!!val){e.checked=!!val;}}else e.value=String(val);
      e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));};
    keys.forEach(k=>set(ID[k],s[k]));esc.forEach(k=>set(k,s[k]));},{p,keys,esc,s,ID});
  const blk=await page.evaluate(pn=>[...document.querySelectorAll('#'+pn+' .nu-blk li')].map(l=>l.textContent.replace(/^!\s*/,'').trim()),'p-'+v.replace('u4','up4'));
  const adv=page.locator('.nu-r3-advance:visible');
  if(await adv.first().isDisabled())return {blocked:true,blk};
  await adv.first().click();await page.waitForTimeout(300);
  const r=await page.evaluate(p=>{const q=id=>document.getElementById(p+id);const pre=q('preview');q('vBot').click();const bot=pre.textContent;q('vAna').click();const ana=pre.textContent;q('vBot').click();return {bot,ana};},p);
  const [dl]=await Promise.all([page.waitForEvent('download'),page.click('#'+p+'rzip',{force:true})]);
  const zp=path.join(OUT,v+'.zip');await dl.saveAs(zp);r.zipName=dl.suggestedFilename();r.files=unzipStored(fs.readFileSync(zp));r.blk=blk;return r;}
function unzipStored(buf){const f={};let o=0;while(buf.readUInt32LE(o)===0x04034b50){const sz=buf.readUInt32LE(o+18),nl=buf.readUInt16LE(o+26),xl=buf.readUInt16LE(o+28);
  const name=buf.slice(o+30,o+30+nl).toString('utf8');const d=o+30+nl+xl;f[name]=buf.slice(d,d+sz).toString('utf8');o=d+sz;}return f;}
function firstDiff(a,b){let i=0;while(i<a.length&&a[i]===b[i])i++;return i>=a.length&&i>=b.length?-1:i;}
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({acceptDownloads:true});const page=await ctx.newPage();
  const errs=[];page.on('pageerror',e=>errs.push(e.message));page.on('dialog',d=>{errs.push('DIALOG '+d.message());d.dismiss().catch(()=>{});});
  const table={};let fails=0;
  for(const v of ['up4','upb2','upb3']){table[v]={pass:0,total:0};
    for(const [name,over] of configs(v)){const s=Object.assign({},E[v].defaults,over);table[v].total++;
      const br=await benchRun(page,v,s);const en=E[v].assemble(s);const probs=[];
      if(br.blocked){probs.push('bench blocked: '+br.blk.join('; '));}
      else{
        if(br.bot!==en.bot)probs.push('bot diff @'+firstDiff(br.bot,en.bot)+' ('+br.bot.length+' vs '+en.bot.length+')');
        if(br.ana!==en.analyzer)probs.push('analyzer diff @'+firstDiff(br.ana,en.analyzer));
        const bk=Object.keys(br.files),ek=Object.keys(en.files);
        if(bk.join()!==ek.join())probs.push('file set '+bk+' vs '+ek);
        bk.forEach(k=>{if(br.files[k]!==en.files[k])probs.push('file '+k+' diff @'+firstDiff(br.files[k]||'',en.files[k]||''));});
      }
      if(JSON.stringify(br.blk)!==JSON.stringify(en.blockers))probs.push('blockers bench='+JSON.stringify(br.blk)+' engine='+JSON.stringify(en.blockers));
      if(probs.length){fails++;console.log('FAIL',v,name,'\n   '+probs.join('\n   '));}else{table[v].pass++;console.log('PASS',v,name,'bot',en.bot.length,'ana',en.analyzer.length,'files',Object.keys(en.files).length,'zip',br.zipName);}
    }}
  console.log('\nPARITY',JSON.stringify(table));if(errs.length)console.log('page errors:',errs.slice(0,5));
  await b.close();process.exit(fails?1:0);})();
