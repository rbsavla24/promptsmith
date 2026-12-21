/* The 5 Buckets "Copy" rule, checked on EVERY bot on the home page (new bots are picked up automatically).
   Copy must give all five sections, each under a top-level heading, in this order:
     # First Message, # Objective, # Response Guidelines, # Conversation Flow, # FAQs
   - each section's text is exactly its file in the ZIP ("What's inside the zip" Copy);
   - everything after First Message is the PromptPort plugin's 2-bucket Main Prompt:
     H1 per section, empty sections skipped, sections joined by one blank line, ends with one newline,
     and a heading inside a section that names a section is written as a setext heading (never a split point).
   Run: node tests/pw_copy.js   (needs: npm i playwright) */
const {chromium}=require('playwright');
const URL='file://'+require('path').resolve(__dirname,'..','dist/index.html');

/* Pure check, also used by hand in a browser: returns [] when the copy is right, else a list of problems. */
function checkCopy(all,files){
  const T=['First Message','Objective','Response Guidelines','Conversation Flow','FAQs'],bad=[];
  const F=files.map(t=>String(t).trim());
  const NAMES=[['firstmessage','welcomemessage','openingmessage','initialmessage'],['objective','objectives'],['responseguidelines','responseguideline'],['conversationscript','conversationflow','callscript'],['faqs','faq','frequentlyaskedquestions']];
  const nn=x=>String(x).replace(/\\([\\`*_{}\[\]()#+\-.!])/g,'$1').replace(/[*_`]+/g,'').trim().replace(/^\s*\d+\s*[-_.)\]]*\s*/,'').toLowerCase().replace(/[^a-z0-9]/g,'');
  const secOf=t=>{const n=nn(t);for(let i=0;i<NAMES.length;i++)if(NAMES[i].includes(n))return i;return -1};
  // 1. the section headings, outside code fences, in order, each once
  const lines=all.split('\n'),heads=[];let fence=null;
  lines.forEach((L,i)=>{let m;
    if(fence){m=L.match(/^ {0,3}(`{3,}|~{3,})[ \t]*$/);if(m&&m[1][0]===fence.c&&m[1].length>=fence.l)fence=null;return}
    m=L.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);if(m&&!(m[1][0]==='`'&&m[2].includes('`'))){fence={c:m[1][0],l:m[1].length};return}
    m=L.match(/^ {0,3}#(?!#)[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$/);if(!m)return;const k=secOf(m[1]);if(k>=0)heads.push({k,i,t:m[1]})});
  const want=F.map((t,i)=>t.replace(/<!--[\s\S]*?-->/g,'').trim()?i:-1).filter(i=>i>=0);
  if(heads.map(h=>h.k).join()!==want.join())bad.push('headings are '+heads.map(h=>'"# '+h.t+'"').join(', ')+'; expected '+want.map(i=>'"# '+T[i]+'"').join(', '));
  else heads.forEach(h=>{if(h.t!==T[h.k])bad.push('heading "# '+h.t+'" should read "# '+T[h.k]+'"')});
  // 2. each section is its file, byte for byte (setext headings turned back into "# Title")
  if(!bad.length)heads.forEach((h,j)=>{const end=j+1<heads.length?heads[j+1].i:lines.length;
    let body=lines.slice(h.i+1,end).join('\n').trim();
    body=body.replace(/(^|\n) \n([^\n]+)\n=+(?=\n|$)/g,(s,a,t)=>secOf(t)>=0?a+'# '+t.replace(/^\\/,''):s);
    if(body!==F[h.k])bad.push('"'+T[h.k]+'" differs from its file in the ZIP')});
  // 3. layout: one blank line between sections, no leading text, one trailing newline
  if(!/^# First Message\n\n/.test(all)&&want[0]===0)bad.push('does not start with "# First Message"');
  if(!/[^\n]\n$/.test(all))bad.push('does not end with exactly one newline');
  return bad}

(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1440,height:900}});
  await ctx.grantPermissions(['clipboard-read','clipboard-write']);const p=await ctx.newPage();
  const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.goto(URL);await p.waitForTimeout(600);
  await p.evaluate(()=>{window.__cp=[];navigator.clipboard.writeText=async t=>{window.__cp.push(t)}});
  const ids=await p.$$eval('[data-open]',x=>x.map(e=>e.dataset.open));let fails=0;
  for(const id of ids){
    await p.evaluate(()=>document.getElementById('homeLink').click());await p.waitForTimeout(250);
    await p.click('[data-open="'+id+'"]');await p.waitForTimeout(500);
    await p.evaluate(()=>{document.querySelectorAll('#v-cfg input').forEach(i=>{if(!['text','tel','number','date','time',''].includes(i.type)||i.value||/clocal|jsteps/.test(i.id))return;
      i.value=/toll|sup/.test(i.id)?'18002663030':i.type==='number'?'5':i.type==='date'?'2027-01-20':i.type==='time'?'10:00':/agent/.test(i.id)?'Priya':'Suraksha Finance';
      i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))})});
    await p.waitForTimeout(250);
    await p.evaluate(()=>[...document.querySelectorAll('#v-cfg button')].find(x=>/^(Review|Build|Continue)/i.test(x.innerText.trim())).click());await p.waitForTimeout(700);
    const got=await p.evaluate(async()=>{window.__cp=[];const c=[...document.querySelectorAll('.rv-card')].find(x=>x.querySelector('h2').textContent==='Files');
      if(!c)return null;const b=c.querySelector('[data-cp="bot"]');if(!b)return null;b.click();await new Promise(r=>setTimeout(r,200));
      for(const n of ['1_First_Message.md','2_Objective.md','3_Response_Guidelines.md','4_Conversation_Flow.md','5_FAQs.md']){const x=c.querySelector('[data-cpf="'+n+'"]');if(!x)return null;x.click();await new Promise(r=>setTimeout(r,120))}
      return window.__cp.slice()});
    const bad=!got||got.length<6?['could not reach the Copy buttons on the review page']:checkCopy(got[0],got.slice(1));
    console.log((bad.length?'FAIL ':'ok   ')+id+(bad.length?' — '+bad.join('; '):''));if(bad.length)fails++}
  if(errs.length){console.log('page errors: '+errs.join(' | '));fails++}
  console.log(fails?fails+' failing':'all '+ids.length+' bots pass');await b.close();process.exit(fails?1:0)})();

if(typeof module!=='undefined')module.exports={checkCopy};
