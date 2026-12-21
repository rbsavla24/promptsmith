const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
const URL='file://'+require('path').resolve(__dirname,'..','dist/index.html'),SH=require('path').resolve(__dirname,'..','tests/shots/'),TMP=__dirname+'/dl/npa/';
const PATHS={settlement:['npa','fixed'],waiver:['npa','nego'],legal:['npa','none','yes'],stabilize:['npa','none','no']};
const TS=s=>s.replace(/\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?Z/g,'<TS>');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1440,height:900},acceptDownloads:true});const p=await ctx.newPage();
const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.clock.setFixedTime(new Date('2026-12-21T10:00:00Z'));await p.goto(URL);await p.waitForTimeout(500);
await p.evaluate(()=>document.getElementById('fam-NPA').scrollIntoView({block:'start'}));await p.waitForTimeout(200);await p.screenshot({path:SH+'npa_home.png'});
await p.fill('#q','legal notice');await p.waitForTimeout(200);console.log('search:',await p.innerText('#regCount'));await p.fill('#q','');
let fails=[];
for(const a of Object.keys(PATHS)){const id='npa_'+a;
 await p.click('#homeLink');await p.waitForTimeout(200);await p.click('#nbBtn');await p.waitForTimeout(300);
 const keys=['when','npa_offer','npa_legal'];
 for(let i=0;i<PATHS[a].length;i++){if(a==='settlement'&&i===0){await p.screenshot({path:SH+'npa_wizard_q1.png'})}
   await p.click(`.choice[data-k="${keys[i]}"][data-v="${PATHS[a][i]}"]`);await p.waitForTimeout(350);}
 if(a==='legal')await p.screenshot({path:SH+'npa_wizard_result.png'});
 const rid=await p.getAttribute('#openRes','data-id');if(rid!==id)fails.push(a+'-wizard '+rid);
 await p.click('#openRes');await p.waitForTimeout(500);
 const blBefore=await p.innerText('#abStatus');
 await p.fill('#f_bank_name','Sample Finance');await p.fill('#f_toll_free','1800 000 0000');await p.waitForTimeout(300);
 if(a==='settlement'){ // credit-report option with approval, two-part plan
   await p.check('#r_payment_structure_1',{force:true});await p.waitForTimeout(300);
   await p.click('#sw_trigger_mode');await p.waitForTimeout(300);
   if(await p.$('#signDlg[open]')){await p.fill('#sdBy','Compliance Lead');await p.fill('#sdRef','CMP-2291');await p.click('#signForm button[type=submit], #signForm [value=save]').catch(async()=>{await p.press('#sdRef','Enter')});await p.waitForTimeout(400)}
   await p.click('#sw_lane_repaying');await p.waitForTimeout(300);
   await p.evaluate(()=>document.getElementById('sec-add').scrollIntoView({block:'start'}));await p.waitForTimeout(200);await p.screenshot({path:SH+'npa_settlement_addons.png'});
 }
 if(a==='waiver'){await p.fill('#f_waiver_step_pct','40');await p.waitForTimeout(300);console.log('waiver bad order:',await p.innerText('#abStatus'));
   await p.evaluate(()=>document.getElementById('sec-offer').scrollIntoView({block:'start'}));await p.waitForTimeout(200);await p.screenshot({path:SH+'npa_waiver_blocker.png'});
   await p.click('#abStatus');await p.waitForTimeout(200);await p.screenshot({path:SH+'npa_waiver_pop.png'});await p.keyboard.press('Escape');
   await p.fill('#f_waiver_step_pct','25');await p.waitForTimeout(300);}
 if(a==='stabilize'){await p.click('#sw_mention_field_visit');await p.waitForTimeout(200);await p.click('#sw_mention_legal');await p.waitForTimeout(300);
   const t=await p.innerText('#abStatus');console.log('stab:',t);await p.click('#sw_mention_legal');await p.waitForTimeout(200);await p.click('#sw_mention_field_visit');await p.waitForTimeout(300);}
 const st=await p.evaluate(()=>({ab:document.getElementById('abStatus').innerText,asm:document.getElementById('asm').getAttribute('aria-disabled'),last:document.getElementById('last').innerText,stat:document.getElementById('stat').innerText,doc:document.getElementById('doc').innerText.length,vals:document.querySelectorAll('#doc .val').length}));
 console.log(a,'before',JSON.stringify(blBefore),JSON.stringify(st));if(st.asm!=='false')fails.push(a+'-blocked');
 await p.evaluate(()=>{scrollTo(0,0);document.getElementById('doc').scrollTop=0});await p.waitForTimeout(200);await p.screenshot({path:SH+'npa_'+a+'_setup.png'});
 await p.click('#tab-an');await p.waitForTimeout(200);const an=await p.evaluate(()=>document.getElementById('doc').innerText.length);await p.click('#tab-bot');
 await p.click('#asm');await p.waitForTimeout(500);await p.screenshot({path:SH+'npa_'+a+'_review.png',fullPage:false});
 const cfg=await p.evaluate(()=>window.__pbCfg());
 await p.click('[data-cp="bot"]');await p.waitForTimeout(200);
 const okBot=await p.evaluate(([id,c])=>window.__pbLastCopy===PB_ENGINE[id].assemble(c).bot,[id,cfg]);
 const minimal={_preset:0,bank_name:'Sample Finance',toll_free:'1800 000 0000'};
 const okMin=a==='settlement'?'n/a':await p.evaluate(([id,c])=>window.__pbLastCopy===PB_ENGINE[id].assemble(c).bot,[id,minimal]);
 await p.click('[data-cpf="6_Analyzer.md"]');await p.waitForTimeout(150);
 const okAn=await p.evaluate(([id,c])=>window.__pbLastCopy===PB_ENGINE[id].assemble(c).analyzer,[id,cfg]);
 const [dl]=await Promise.all([p.waitForEvent('download'),p.click('[data-dl="zip"]')]);
 const dir=TMP+a+'/';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});const zp=dir+dl.suggestedFilename();await dl.saveAs(zp);
 execSync('cd '+dir+' && unzip -q -o "'+zp+'" -d x');
 const ref=await p.evaluate(([id,c])=>{const r=PB_ENGINE[id].assemble(c);return {files:r.files,zipName:r.zipName,zipDir:r.zipDir,len:r.zip().length,b64:(function(u){var t='';for(var i=0;i<u.length;i+=8192)t+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(t)})(r.zip())}},[id,cfg]);
 const sub=dir+'x/'+ref.zipDir;const got=fs.readdirSync(sub).sort();let zok=JSON.stringify(got)===JSON.stringify(Object.keys(ref.files).sort())&&dl.suggestedFilename()===ref.zipName;
 for(const n of Object.keys(ref.files)){const g=fs.existsSync(sub+n)?fs.readFileSync(sub+n,'utf8'):null;if(g===null||TS(g)!==TS(ref.files[n])){zok=false;console.log('  diff',n)}}
 const zsize=fs.statSync(zp).size;const bytesEq=fs.readFileSync(zp).equals(Buffer.from(ref.b64,'base64'));
 // per-file download
 const [d2]=await Promise.all([p.waitForEvent('download'),p.click('[data-dlf="RINGG_VARIABLES.md"]')]);const fp=dir+'rv.md';await d2.saveAs(fp);const fok=fs.readFileSync(fp,'utf8')===ref.files['RINGG_VARIABLES.md'];
 const [d3]=await Promise.all([p.waitForEvent('download'),p.click('[data-dl="json"]')]);const jp=dir+'setup.json';await d3.saveAs(jp);
 console.log(a,'copyBot',okBot,'minimalCfgBot',okMin,'copyAn',okAn,'an',an,'zip',dl.suggestedFilename(),got.length,'files',zok,'size',zsize,ref.len,'BYTES_EQUAL',bytesEq,'fileDl',fok,'approvals',got.includes('APPROVALS.md'));
 if(!okBot||okMin===false||!okAn||!zok||zsize!==ref.len||!bytesEq||!fok)fails.push(a+'-out');
 await p.click('#homeLink');await p.waitForTimeout(300);await p.setInputFiles('#ldFile',jp);await p.waitForTimeout(700);
 const cfg2=await p.evaluate(()=>window.__pbCfg());if(JSON.stringify(cfg2)!==JSON.stringify(cfg)){fails.push(a+'-load');console.log(JSON.stringify(cfg2).slice(0,300))}
}
console.log('FAILS',fails,'ERRS',errs);await b.close()})();
