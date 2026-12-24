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
 /* A copied page or document, down to what a person sees: no code, no comments. Bold and italic that are only a style become real ones; a list directly inside a list goes into the line above it. */
 function plain(h){var b=new DOMParser().parseFromString(h,"text/html").body,all=function(q){return [].slice.call(b.querySelectorAll(q))},up=function(n){while(n.firstChild)n.parentNode.insertBefore(n.firstChild,n);n.parentNode.removeChild(n)},css=function(n,k){var m=new RegExp("(?:^|;)\\s*"+k+"\\s*:\\s*([^;]+)","i").exec(n.getAttribute("style")||"");return m?m[1].trim().toLowerCase():""},HEAVY=/^(bold|bolder|[6-9]\d\d)/,LEAN=/^(italic|oblique)/;
  (function bare(n){[].slice.call(n.childNodes).forEach(function(c){if(c.nodeType===8||c.nodeType===1&&(/^(style|script|noscript|template|title|meta|link|base|xml|iframe|object|embed|svg)$|^[ovm]:/i.test(c.nodeName)||/mso-element\s*:\s*comment/i.test(c.getAttribute("style")||"")))n.removeChild(c);else if(c.nodeType===1)bare(c)})})(b);
  /* Google Docs wraps everything in one <b> that is not bold */
  all("b,strong").forEach(function(n){var w=css(n,"font-weight");if(/^docs-internal-guid/.test(n.id||n.getAttribute("id")||"")||w&&!HEAVY.test(w))up(n)});all("i,em").forEach(function(n){if(css(n,"font-style")==="normal")up(n)});
  all("span").forEach(function(n){if(n.hasAttribute("data-type")||n.hasAttribute("data-id")||!/\S/.test(n.textContent))return;var w=HEAVY.test(css(n,"font-weight"))&&!n.closest("b,strong,h1,h2,h3,h4,h5,h6"),i=LEAN.test(css(n,"font-style"))&&!n.closest("i,em"),o=n;if(!w&&!i)return;
   [w?"strong":"",i?"em":""].forEach(function(t){if(!t)return;var x=b.ownerDocument.createElement(t);if(o===n)n.parentNode.insertBefore(x,n);else o.appendChild(x);o=x});while(n.firstChild)o.appendChild(n.firstChild);n.parentNode.removeChild(n)});
  /* one bold phrase is often several pieces */
  all("strong,em").forEach(function(n){var x;if(n.parentNode)while((x=n.nextSibling)&&x.nodeName===n.nodeName){while(x.firstChild)n.appendChild(x.firstChild);x.parentNode.removeChild(x)}});
  all("ul,ol").forEach(function(n){if(!/^[UO]L$/.test(n.parentNode.nodeName))return;var x=n.previousSibling;while(x&&x.nodeType!==1)x=x.previousSibling;if(x&&x.nodeName==="LI")x.appendChild(n);else up(n)});
  return b.innerHTML}
 function fromClip(h,t){if(!h||isMd(t)||!/<(h[1-6]|ul|ol|li|table|strong|b|em|p|br|div)\b/i.test(h))return t;try{return window.PPExtract.toMarkdown(plain(h),{html:true})||t}catch(e){return t}}
 function fromBox(h){return window.PPExtract.toMarkdown(h,{html:true})}
 return {fromBox:fromBox,F:F,T:T,split:split,which:which,fromClip:fromClip}})();
