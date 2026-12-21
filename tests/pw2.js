const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900}});const e=[];p.on('pageerror',x=>e.push(x.message));p.on('console',m=>{if(m.type()==='error')e.push(m.text())});
await p.goto('file://'+require('path').resolve(__dirname,'..','dist/index.html'));await p.click('[data-open="bx"]');await p.waitForTimeout(400);
await p.check('#r_journey_custom',{force:true});await p.waitForTimeout(400);
await p.fill('#f_jsteps','1. Open the link\n2. Enter PIN');await p.click('#showDel');await p.waitForTimeout(300);
await p.evaluate(()=>{document.getElementById('f_jsteps').scrollIntoView({block:'center'});const d=document.getElementById('doc');const x=d.querySelector('.blk:not(.in)');d.scrollTop=x.offsetTop-d.offsetTop-20});
await p.waitForTimeout(300);await p.screenshot({path:require('path').resolve(__dirname,'..','tests/shots/')+'configure_journey.png'});
await p.evaluate(()=>document.getElementById('f_clocal').scrollIntoView({block:'center'}));await p.waitForTimeout(200);await p.screenshot({path:__dirname+'/c2.png'});
console.log(e);await b.close()})();
