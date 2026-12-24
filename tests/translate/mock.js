/* a pretend service: same line in, same made-up line out. o.f = faults by chance, o.hook(rq,n,items) = one exact fault */
var MRW=' आहे तुम्ही करा';
function fake(s,g){var base=TR.LANG[g][2],n=0;var o=s.replace(/⟦[^⟧]*⟧|[\u0900-\u0D7F]+|[A-Za-z]+/g,function(w){if(w[0]==='⟦')return w;if(/^hindi$/i.test(w))return TR.LANG[g][0];if(/[A-Za-z]/.test(w)&&TR.kind(w)!=='S')return w;var c=w.normalize('NFD').replace(/[^\u0900-\u0D7FA-Za-z]/g,'').length;if(/[०-९]/.test(w))return w.replace(/[०-९]/g,function(d){return d.charCodeAt(0)-0x966});
  if(/^[\u0964\u0965]+$/.test(w))return w;if(w==='दिन')return {ta:'நாள்',te:'రోజు',kn:'ದಿನ',ml:'ദിവസം',mr:'दिवस',gu:'દિવસ',bn:'দিন',or:'ଦିନ',pa:'ਦਿਨ',as:'দিন'}[g];if(w==='परसों')return FACTS.D[g][2];var x='';for(var i=0;i<Math.max(1,Math.min(c,9));i++){var z=base+[0x15,0x1F,0x2A,0x2E][(w.charCodeAt(i%w.length)+i)%4];x+=String.fromCharCode(z)}return x+(/\u0964$/.test(w)?'।':'')});return o}
function fakeG(s,g){var n=TR.LANG[g][0];return s.replace(/\bhinglish\b/gi,n+' and English').replace(/\bhindi\b/gi,n).replace(/\bdevanagari\b/gi,TR.LANG[g][3])}
function Mock(clock,o){o=o||{};var r=rng(o.seed||1),me=this;me.calls=[];me.faults={};me.open=0;me.aborted=0;
 me.send=async function(rq,sig){var n=me.calls.length+1;me.calls.push({t:clock.now(),rq:rq});me.open++;TRG.system(rq,o.opt||{});TRG.schema(rq);
  var ab=false;if(sig)sig.addEventListener('abort',function(){ab=true;me.aborted++});try{await clock.sleep((o.ms||4000)*(.5+r()));if(ab)throw Error('AbortError');
  if(o.at){var q=o.at(n,rq);if(q){if(q==='throw')throw Error('net');if(q==='hang'){while(!ab)await clock.sleep(1000);throw Error('AbortError')}return q}}
  if(o.rpm&&me.calls.filter(function(c){return clock.now()-c.t<60000}).length>o.rpm)return o.after?{status:429,after:o.after}:{status:429};
  var hit=function(p,name){if(o.f&&r()<p*o.f){me.faults[name]=(me.faults[name]||0)+1;return true}return false};
  if(hit(.03,'429'))return {status:429,after:3};if(hit(.03,'500'))return {status:500};if(hit(.02,'net'))throw Error('net');if(hit(.02,'refused'))return {status:200,refused:true,text:''};if(hit(.02,'400'))return {status:400,msg:'x'};
  var it;if(rq.kind==='review')it=rq.items.filter(function(){return r()<(o.edits||0)}).map(function(x){return {id:x.id,why:'stiff',must:r()<.3,t:hit(.3,'bad review')?x.s:x.t}});
  else it=rq.items.map(function(x){var t=rq.kind==='rules'?fakeG(x.t,rq.lang):rq.kind==='names'?TR.spell(x.t,rq.lang):fake(x.t,rq.lang);return {id:x.id,s:x.t.slice(0,12),t:t}});
  if(rq.kind!=='review'&&rq.kind!=='names')it.forEach(function(x,i){var src=rq.items[i].t;
   if(hit(.02,'marker dropped')&&/⟦/.test(x.t))x.t=x.t.replace(/⟦[^⟧]*⟧/,'');if(hit(.02,'marker doubled'))x.t=x.t.replace(/(⟦[^⟧]*⟧)/,'$1$1');if(hit(.02,'left as is'))x.t=src;if(hit(.01,'empty'))x.t='';if(hit(.01,'line break'))x.t+='\nmore';if(hit(.01,'note'))x.t+=' (Note: "polite")';if(hit(.01,'cut'))x.t=x.t.slice(0,x.t.length/6);if(hit(.01,'extra variable'))x.t+=' @{{emi_amount}}'});
  if(it.length>1&&hit(.04,'swapped')){var a=it[0];it[0]={id:a.id,s:it[1].s,t:it[1].t};it[1]={id:it[1].id,s:a.s,t:a.t}}if(hit(.05,'missing'))it.pop();if(hit(.04,'twice')&&it.length)it.push({id:it[0].id,s:it[0].s,t:it[0].t+' x'});if(hit(.04,'unknown id'))it.push({id:999,s:'',t:'x'});
  if(o.hook)it=o.hook(rq,n,it)||it;var txt=JSON.stringify({items:it});if(hit(.1,'chatter'))txt='Here:\n```json\n'+txt+'\n```';if(hit(.05,'cut off'))return {status:200,text:txt.slice(0,txt.length*.6),cut:true};return {status:200,text:txt}}finally{me.open--}}}
function lane(clock,m,x){return new TR.Lane(Object.assign({send:m.send,now:clock.now,sleep:clock.sleep},x||{}))}
