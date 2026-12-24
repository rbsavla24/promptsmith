/* The two services. Keys go only to the service they belong to. */
var TRA=(function(){
 var URLS={sarvam:"https://api.sarvam.ai/v2/chat/completions",claude:"https://api.anthropic.com/v1/messages"},MODEL={sarvam:"sarvam-105b",claude:"claude-opus-5-6"};
 function after(r){var h=r.headers.get("retry-after"),n=parseFloat(h);return n>0?Math.min(n,120):0}
 async function post(svc,key,body,signal){if(/[^\x21-\x7e]/.test(key))return {status:401,msg:"",code:""};var H={"content-type":"application/json"};if(svc==="sarvam")H["api-subscription-key"]=key;else{H["x-api-key"]=key;H["anthropic-version"]="2026-10-21";H["anthropic-dangerous-direct-browser-access"]="true";H["anthropic-beta"]="server-side-fallback-2026-07-01"}
  var r=await fetch(URLS[svc],{method:"POST",headers:H,body:JSON.stringify(body),signal:signal,redirect:"error",credentials:"omit",referrerPolicy:"no-referrer",cache:"no-store"}),j=null;try{j=await r.json()}catch(e){}
  var er=j&&j.error||{},msg=String(er.message||"").split(key).join("[key]").replace(/\b(sk|key)[-_][\w*.-]{6,}/gi,"[key]").slice(0,300),code=String(er.code||er.type||"");return {status:r.status,j:j,msg:msg,code:code,sub:String(er.details&&er.details.error_code||""),after:after(r)}}
 var noThink="none";
 function sarvam(key,opt){return async function(rq,signal){for(var n=0;n<2;n++){var th=noThink,r=await post("sarvam",key,{model:MODEL.sarvam,messages:[{role:"system",content:TRG.system(rq,opt)},{role:"user",content:TRG.user(rq)}],reasoning_effort:th,temperature:rq.kind==="review"?0.2:0.4,max_tokens:4096,response_format:{type:"json_schema",json_schema:{name:"lines",strict:true,schema:TRG.schema(rq)}}},signal);
   if(r.status===400&&/reasoning/i.test(r.msg)&&th!==null){noThink=null;continue}break}
  if(r.status===429&&/quota|credit/i.test(r.code))return {status:402,msg:r.msg};if(r.status!==200)return {status:r.status===404?404:r.status,msg:r.msg,after:r.after};
  var c=r.j&&r.j.choices&&r.j.choices[0]||{},f=c.finish_reason;return {status:200,text:c.message&&c.message.content||"",cut:f==="length",refused:f==="content_filter"}}}
 function claude(key,opt){return async function(rq,signal){var r=await post("claude",key,{model:MODEL.claude,max_tokens:16000,fallbacks:"default",output_config:{effort:"medium",format:{type:"json_schema",schema:TRG.schema(rq)}},system:[{type:"text",text:TRG.system(rq,opt),cache_control:{type:"ephemeral"}}],messages:[{role:"user",content:TRG.user(rq)}]},signal);
  if(r.status!==200&&(r.code==="billing_error"||r.sub==="enforced_spend_limit_reached"||/credit balance|specified (?:\w+ )*usage limits?/i.test(r.msg)))return {status:402,msg:r.msg};if(r.status===529)return {status:503};if(r.status!==200)return {status:r.status,msg:r.msg,after:r.after};
  var s=r.j&&r.j.stop_reason,t=(r.j&&r.j.content||[]).filter(function(x){return x.type==="text"}).map(function(x){return x.text}).join("");return {status:200,text:t,cut:s==="max_tokens"||s==="schema_enforcement_failed",refused:s==="refusal"}}}
 /* Test key: one small real request with the model we use. ok only when a usable answer comes back. */
 async function test(svc,key){var rq={kind:"lines",lang:"ta",items:[{id:1,t:"नमस्ते, आप कैसे हैं?"}]},ac=new AbortController(),tm=setTimeout(function(){ac.abort()},45000),r;
  try{r=await (svc==="sarvam"?sarvam:claude)(key,{})(rq,ac.signal)}catch(e){return {ok:false,why:navigator.onLine===false?"offline":ac.signal.aborted?"slow":"net"}}finally{clearTimeout(tm)}
  if(r.status===200){var it=TR.parse(r.text)||[];return it.length&&/[\u0B80-\u0BFF]/.test(String(it[0].t))?{ok:true}:{ok:false,why:"answer"}}
  return {ok:false,why:r.status===401||r.status===403?"key":r.status===402?"credit":r.status===429?"busy":r.status>=500?"down":"request",msg:r.msg}}
 return {sarvam:sarvam,claude:claude,test:test,URLS:URLS}})();
