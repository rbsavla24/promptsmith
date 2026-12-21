const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
const URL='file://'+require('path').resolve(__dirname,'..','dist/index.html'),SH=require('path').resolve(__dirname,'..','tests/shots/'),TMP=__dirname+'/dl/';
const ID={entity:'सुरक्षा फाइनेंस',agent:'Priya',entity_en:'Suraksha Finance',pdesc:'Personal loan',appname:'Suraksha One',sup:'18002663030'};
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1440,height:900},acceptDownloads:true});const p=await ctx.newPage();
const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push('CE '+m.text())});
await p.goto(URL);await p.waitForTimeout(600);await p.screenshot({path:SH+'home.png'});
const ids=['up4','upb2','upb3','bx','b2v2','b3','pdmNN','pdmLR','pdmHR','pdmHRP'];let fails=[];
for(const id of ids){await p.click('[data-open="'+id+'"]');await p.waitForTimeout(400);
 const missBefore=await p.$$eval('#doc .miss',x=>x.length);
 for(const k of Object.keys(ID)){if(await p.$('#f_'+k))await p.fill('#f_'+k,ID[k]);}
 await p.waitForTimeout(300);
 const r=await p.evaluate(([id,ID])=>{const d=document.getElementById('doc');const t=d.innerText;
   const cfg=Object.assign({},ID);const a=PB_ENGINE[id].assemble(cfg);
   return {left:(t.match(/(^|[^@])\{\{[^}]*\}\}/g)||[]).slice(0,5),blk:d.querySelectorAll('.blk').length,miss:d.querySelectorAll('.miss').length,stat:document.getElementById('stat').innerText,
     botLeft:(a.bot.match(/(^|[^@])\{\{[^}]*\}\}/g)||[]).length,blockers:a.blockers,asm:document.getElementById('asm').getAttribute('aria-disabled')}},[id,ID]);
 console.log(id,'missBefore',missBefore,JSON.stringify(r));
 if(r.left.length||!r.blk||r.miss||r.asm!=='false')fails.push(id);
 if(id==='up4'){await p.evaluate(()=>{scrollTo(0,0);document.getElementById('doc').scrollTop=0});await p.waitForTimeout(300);await p.screenshot({path:SH+'configure.png'});await p.click('#tab-an');await p.waitForTimeout(200);await p.click('#tab-bot');await p.waitForTimeout(100);
   await p.click('#sw_vehicle').catch(()=>{});await p.waitForTimeout(300);
   if(await p.$('#signDlg[open]'))await p.click('#sdLater');await p.waitForTimeout(300);
   console.log('last:',await p.innerText('#last'));await p.click('#sw_vehicle');await p.waitForTimeout(300);}
 if(['up4','bx','pdmNN'].includes(id)){
   await p.click('#asm');await p.waitForTimeout(500);if(id==='up4'){await p.click('details.inner summary');await p.waitForTimeout(200);await p.screenshot({path:SH+'output.png'});}
   await p.click('[data-cp="bot"]');await p.waitForTimeout(200);
   const ok=await p.evaluate(([id,ID])=>window.__pbLastCopy===PB_ENGINE[id].assemble(Object.assign({},ID)).bot,[id,ID]);
   await p.click('[data-cp="analyzer"]');await p.waitForTimeout(200);
   const okA=await p.evaluate(([id,ID])=>window.__pbLastCopy===PB_ENGINE[id].assemble(Object.assign({},ID)).analyzer,[id,ID]);
   const [dl]=await Promise.all([p.waitForEvent('download'),p.click('[data-dl="zip"]')]);
   const dir=TMP+id+'/';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});const zp=dir+dl.suggestedFilename();await dl.saveAs(zp);
   execSync('cd '+dir+' && unzip -q -o "'+zp+'" -d x');
   const files=await p.evaluate(([id,ID])=>PB_ENGINE[id].assemble(Object.assign({},ID)).files,[id,ID]);
   const got=fs.readdirSync(dir+'x').sort();let zok=JSON.stringify(got)===JSON.stringify(Object.keys(files).sort());
   for(const n of Object.keys(files))if(!fs.existsSync(dir+'x/'+n)||fs.readFileSync(dir+'x/'+n,'utf8')!==files[n])zok=false;
   const [d2]=await Promise.all([p.waitForEvent('download'),p.click('[data-dl="bot"]')]);const bp=dir+d2.suggestedFilename();await d2.saveAs(bp);
   const bok=fs.readFileSync(bp,'utf8')===await p.evaluate(([id,ID])=>PB_ENGINE[id].assemble(Object.assign({},ID)).bot,[id,ID]);
   const [d3]=await Promise.all([p.waitForEvent('download'),p.click('[data-dl="json"]')]);const jp=dir+'setup.json';await d3.saveAs(jp);
   console.log(id,'copyBot',ok,'copyAna',okA,'zip',dl.suggestedFilename(),got.length,zok,'dlBot',bok);
   if(!ok||!okA||!zok||!bok)fails.push(id+'-out');
   
   // load setup round-trip
   await p.click('#homeLink');await p.waitForTimeout(300);await p.setInputFiles('#ldFile',jp);await p.waitForTimeout(600);
   const ent=await p.inputValue('#f_entity_en');console.log('loaded',ent);if(ent!==ID.entity_en)fails.push(id+'-load');
 }
 await p.click('#homeLink');await p.waitForTimeout(300);}
console.log('FAILS',fails,'ERRS',errs);await b.close()})();
