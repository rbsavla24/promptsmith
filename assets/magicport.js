window.mpSchema=function(a){a=String(a||"");var i=a.indexOf("```json"),s=null;if(i>-1)s=a.slice(a.indexOf("{",i));else{var j=a.search(/\n\{\s*\n\s*"/);if(j>-1)s=a.slice(j+1)}if(!s)return[];var d=0,inS=false,out=[],st=-1;for(var p=0;p<s.length;p++){var c=s[p];if(inS){if(c==="\\"){p++;continue}if(c==='"'){inS=false;if(d===1){var m=s.slice(p+1,p+12).match(/^\s*:\s*/);if(m)out.push({name:s.slice(st+1,p),raw:s.slice(p+1+m[0].length,p+1+m[0].length+80)})}}continue}if(c==='"'){inS=true;st=p;continue}if(c==="{"||c==="[")d++;else if(c==="}"||c==="]"){d--;if(d===0)break}}var seen={};return out.filter(function(k){if(seen[k.name]||!/^[A-Za-z_]\w*$/.test(k.name))return false;seen[k.name]=1;return true})};
window.mpType=function(raw){var r=String(raw||"").trim();if(/^\[/.test(r))return"Array";if(/^\{/.test(r))return"String";if(/^"/.test(r))return"String";if(/^(true|false)\b|^<\s*(bool|boolean|true\s*\|\s*false)\b|^true\/false/i.test(r))return"Boolean";if(/^-?\d|^<\s*(int|integer|number|float|decimal)\b/i.test(r))return"Number";return"String"};
window.mpKeys=function(a){return mpSchema(a).map(function(k){return k.name})};
window.mpBuild=function(R,botName,L){R=R||{};var F=R.files||{},names,out,now=new Date().toISOString();if(!R.templateId&&typeof S!=="undefined"&&S&&S.v)R.templateId=S.v;
 if(L&&L.length){names=L.map(function(f){return f.name});out=L.map(function(f){return{name:f.name,content:String(f.text==null?"":f.text).trim()+"\n"}})}
 else{names=Object.keys(F).filter(function(n){return /^[1-5]_[^\/]+\.md$/.test(n)}).sort();out=names.map(function(n){return{name:n,content:String(F[n]==null?"":F[n]).trim()+"\n"}})}
 if(R.error||names.length<5)return null;
 var ok=function(n){return typeof n==="string"&&/^[A-Za-z_]\w*$/.test(n)&&!/^tokens?$/.test(n)},vn=[],seen={},add=function(n){if(ok(n)&&!seen[n]){seen[n]=1;vn.push(n)}};
 if(R.runtime_vars&&R.runtime_vars.length)R.runtime_vars.forEach(function(v){if(v&&(v.used!==false||v.name==="client_loan_id"))add(v.name)});
 else{var m,re=/\{\{\s*([A-Za-z_]\w*)\s*\}\}/g,b=String(R.bot||"");while((m=re.exec(b)))add(m[1])}
 add("client_loan_id");
 var vars=vn.map(function(n){return{name:n,type:"String"}});
 var schema={};mpSchema(R.analyzer).forEach(function(k){schema[k.name]=mpType(k.raw)});
 var norm=function(t){t=String(t||"String");return /^date/i.test(t)?"String":/^(array|list)/i.test(t)?"Array":/^(number|int|integer|float)/i.test(t)?"Number":/^bool/i.test(t)?"Boolean":"String"};
 var keys=[],pk=F["post-call-analysis-keys.json"];
 if(pk){try{var ks={};(JSON.parse(pk).keys||[]).forEach(function(k){if(k&&ok(k.name)&&!ks[k.name]){ks[k.name]=1;var t=norm(k.type);if(t==="String"&&schema[k.name])t=schema[k.name];keys.push({name:k.name,type:t.toLowerCase(),required:k.required!==false,default:k.default==null?"":String(k.default)})}})}catch(e){keys=[]}}
 if(!keys.length)keys=Object.keys(schema).map(function(n){return{name:n,type:schema[n].toLowerCase(),required:true,default:""}});
 var cfg={magicport:{format:1,pluginVersion:"5.9.2"},source:{platform:"dash5",botId:"",botName:String(botName||""),url:"",exportedAt:now,generator:"PromptSmith",build:"__PS_BUILD__",template:String(R.templateId||"")},containsCredentials:false,
  data:{promptFiles:names,variables:vars,variableCount:vars.length,languageVoice:{primaryLanguage:"hi-IN",secondaryLanguage:"en-IN"},customAnalysis:{prompt:String(R.analyzer||"").trim(),keys:keys},tools:{pre_call:[],on_call:[],post_call:[]},events:[]},
  notes:[],notPortable:{nonApiTools:[]}};
 out.push({name:"magicport.json",content:JSON.stringify(cfg,null,2)});
 out.unshift({name:"README-magicport.txt",content:"PromptSmith — Magic Port export\nBot: "+String(botName||"")+"  [5-field dashboard]\nBuilt with PromptSmith (build __PS_BUILD__)"+(R.templateId?", template "+R.templateId:"")+"\nExported: "+now+"\n\nNo credentials are stored in this file.\n\nThis archive holds the full bot config (magicport.json) plus the prompt\nbuckets as .md. Import it with PromptPort on the destination bot.\n"});return out};
window.mpName=function(base){var b=String(base||"Bot").replace(/\.zip$/i,"").replace(/[\\\/:*?"<>|]+/g," ").replace(/\s+/g," ").trim();if(b.length>110)b=b.slice(0,110).trim();return (b||"Bot")+" (Magic Port).zip"};
