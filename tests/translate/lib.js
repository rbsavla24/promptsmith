/* shared by the Translate tests: the 14 bots with made-up settings, a pretend clock and a pretend service. Run from this folder. */
var ROOT='../../';
if(typeof AbortController==='undefined'){AbortController=function(){var s=this.signal={aborted:false,f:[],addEventListener:function(_,g){s.f.push(g)}};this.abort=function(){if(!s.aborted){s.aborted=true;s.f.forEach(function(g){g()})}}}}
['lexicon','lang-data','facts','engine','guide','api'].forEach(function(n){load(ROOT+'app/translate/'+n+'.js')});
var IDS=['pdmLR','pdmHR','pdmHRP','pdmNN','up4','upb2','upb3','bx','b2v2','b3','npa_stabilize','npa_legal','npa_settlement','npa_waiver'],_c={};
function EN(id){var k=/^npa/.test(id)?'npa':/^pdm/.test(id)?'pdm':/^up/.test(id)?'up':'bptp';if(!_c[k]){var g=createGlobalObject();g.window=g;g.self=g;g.loadString(readFile(ROOT+'engine/'+k+'.js'));_c[k]=g.PB_ENGINE}return _c[k][id]}
var BANK='सुरक्षा फाइनेंस',AGENT='नेहा';
function BOT(id){var E=EN(id),s=JSON.parse(JSON.stringify(E.defaults||{}));if(/^npa/.test(id)){var p=(E.presets&&E.presets[0]||{}).values||{};for(var k in p)if(k in s)s[k]=p[k];Object.assign(s,{bank_name:BANK,bank_name_en:'Suraksha Finance',agent_name:AGENT})}
 else Object.assign(s,{entity:BANK,entity_en:'Suraksha Finance',agent:AGENT,pdesc:'Personal loan',sup:'18000000000',appname:'Suraksha One'});
 var r=E.assemble(s);return r.bot||Object.keys(r.files||{}).filter(function(k){return /^[1-5]_/.test(k)}).sort().map(function(k){return r.files[k].content||r.files[k]}).join('\n')}
var AL={firstmessage:0,welcomemessage:0,openingmessage:0,initialmessage:0,objective:1,objectives:1,responseguidelines:2,conversationscript:3,conversationflow:3,callscript:3,faqs:4,faq:4,frequentlyaskedquestions:4},NM=['1_First_Message.md','2_Objective.md','3_Response_Guidelines.md','4_Conversation_Flow.md','5_FAQs.md'];
function FIVE(bot){var o=[[],[],[],[],[]],c=-1;bot.replace(/\r\n?/g,'\n').split('\n').forEach(function(l){var m=/^#{1,2} (.+?)\s*$/.exec(l),k=m?AL[m[1].toLowerCase().replace(/[^a-z0-9]/g,'')]:undefined;if(k!==undefined){c=k;return}if(c>=0)o[c].push(l)});return o.map(function(x,i){return {name:NM[i],text:x.join('\n').trim()+'\n'}})}
function ORIG(R){var D={};R.order.forEach(function(k){D[k]=R.U[k].raw});return D}
function same(a,b){return a.length===b.length&&a.every(function(f,i){return f.name===b[i].name&&f.text===b[i].text})}
var PASS=0,FAIL=0;function ok(c,n,x){if(c)PASS++;else{FAIL++;print('FAIL',n,x===undefined?'':String(x).slice(0,300))}}
function done(n){print((FAIL?'FAILED ':'ok ')+n+': '+PASS+' passed, '+FAIL+' failed')}
/* the clock jumps to the next event once nothing else is left to do */
function Clock(){var t=0,Q=[],on=false;this.now=function(){return t};this.sleep=function(ms){return new Promise(function(r){Q.push([t+ms,Q.length,r]);kick()})};
 function kick(){if(!on){on=true;setTimeout(go,0)}}function go(){on=false;if(!Q.length)return;var b=0;for(var i=1;i<Q.length;i++)if(Q[i][0]<Q[b][0])b=i;var x=Q.splice(b,1)[0];t=Math.max(t,x[0]);x[2]();kick()}}
function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;var t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
