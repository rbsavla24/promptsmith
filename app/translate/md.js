/* paste box: .md in, the plugin's own HTML-to-Markdown converter for formatted text, and its section names */
var MD=(function(){
 var F=["1_First_Message.md","2_Objective.md","3_Response_Guidelines.md","4_Conversation_Flow.md","5_FAQs.md"];
 var N=[["first message","welcome message","opening message","initial message"],["objective","objectives"],["response guidelines","response guideline"],["conversation script","conversation flow","call script"],["faqs","faq","frequently asked questions"]];
 var T=["First Message","Objective","Response Guidelines","Conversation Flow","FAQs"];
 function norm(s){return String(s).toLowerCase().replace(/[^a-z0-9]/g,"")}
 function which(t){var n=norm(t.replace(/\\/g,"").replace(/^\s*\d+\s*[-_.)\]]*\s*/,""));for(var i=0;i<5;i++)if(N[i].some(function(x){return norm(x)===n}))return i;return -1}
 function split(md){var L=String(md).replace(/\r\n?/g,"\n").split("\n"),fence=null,cur=-1,p=[null,null,null,null,null],pre=[],rep="";
  L.forEach(function(l){var f=/^ {0,3}(`{3,}|~{3,})/.exec(l);
   if(fence){if(f&&f[1][0]===fence[0]&&f[1].length>=fence.length)fence=null}else if(f)fence=f[1];
   else{var m=/^ {0,3}#(?!#)[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$/.exec(l),k=m?which(m[1].replace(/[*_`]+/g,"")):-1;if(k>=0){if(p[k])rep=rep||T[k];cur=k;p[k]=p[k]||[];return}}
   (cur<0?pre:p[cur]).push(l)});
  return {parts:p.map(function(x){return x?x.join("\n").trim():null}),pre:pre.join("\n").trim(),rep:rep}}
 function isMd(t){return /^ {0,3}#{1,6}[ \t]+\S/m.test(t)||/\*\*[^*\n]+\*\*/.test(t)||/^\s*\|.+\|\s*$/m.test(t)&&/^\s*\|[\s:|-]+\|\s*$/m.test(t)}
 function fromClip(h,t){if(!h||isMd(t)||!/<(h[1-6]|ul|ol|li|table|strong|b|em|p|br|div)\b/i.test(h))return t;try{return window.PPExtract.toMarkdown(h,{html:true})||t}catch(e){return t}}
 function fromBox(h){return window.PPExtract.toMarkdown(h,{html:true})}
 return {fromBox:fromBox,F:F,T:T,split:split,which:which,fromClip:fromClip}})();
