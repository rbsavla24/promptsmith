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
  lists(b,all,css);breaks(b);
  /* Google Docs wraps everything in one <b> that is not bold */
  all("b,strong").forEach(function(n){var w=css(n,"font-weight");if(/^docs-internal-guid/.test(n.id||n.getAttribute("id")||"")||w&&!HEAVY.test(w))up(n)});all("i,em").forEach(function(n){if(css(n,"font-style")==="normal")up(n)});
  all("span").forEach(function(n){if(n.hasAttribute("data-type")||n.hasAttribute("data-id")||!/\S/.test(n.textContent))return;var w=HEAVY.test(css(n,"font-weight"))&&!n.closest("b,strong,h1,h2,h3,h4,h5,h6"),i=LEAN.test(css(n,"font-style"))&&!n.closest("i,em"),o=n;if(!w&&!i)return;
   [w?"strong":"",i?"em":""].forEach(function(t){if(!t)return;var x=b.ownerDocument.createElement(t);if(o===n)n.parentNode.insertBefore(x,n);else o.appendChild(x);o=x});while(n.firstChild)o.appendChild(n.firstChild);n.parentNode.removeChild(n)});
  /* one bold phrase is often several pieces */
  all("strong,em").forEach(function(n){var x;if(n.parentNode)while((x=n.nextSibling)&&x.nodeName===n.nodeName){while(x.firstChild)n.appendChild(x.firstChild);x.parentNode.removeChild(x)}});
  all("ul,ol").forEach(function(n){if(!/^[UO]L$/.test(n.parentNode.nodeName))return;var x=n.previousSibling;while(x&&x.nodeType!==1)x=x.previousSibling;if(x&&x.nodeName==="LI")x.appendChild(n);else up(n)});
  return b.innerHTML}
 /* Word writes a list as plain paragraphs: the level is in the style, the bullet or number is typed text */
 function lists(b,all,css){var at=[],last=null,D=b.ownerDocument;
  all("p,div").forEach(function(n){var m=/^l(\d+)\s+level(\d+)/.exec(css(n,"mso-list"));if(!m||n.closest("li")||n.querySelector("p,div,table"))return;
   var g=[].slice.call(n.querySelectorAll("span")).filter(function(x){return /^ignore/.test(css(x,"mso-list"))})[0];if(!g)return;
   var k=g.textContent.replace(/[\s\u00a0]+/g,""),num=/^\(?(?:\d+|[a-z]{1,5})[.)]$/i.test(k)||/^(?:\d+\.)+\d+\.?$/.test(k),v=/^\d+[.)]$/.test(k)?+k.slice(0,-1):1,lv=+m[2],x=n.previousSibling;g.parentNode.removeChild(g);
   while(x&&x.nodeType!==1&&!/\S/.test(x.nodeValue||""))x=x.previousSibling;if(!last||x!==last)at=[];
   while(at.length&&at[at.length-1].lv>lv)at.pop();var e=at[at.length-1],T=num?"OL":"UL";
   if(e&&e.lv===lv&&(e.l.nodeName!==T||num&&/^\d/.test(k)&&v===1&&e.id!==m[1])){at.pop();e=at[at.length-1];if(e&&e.lv===lv)e=null}
   if(!e||e.lv<lv){var l=D.createElement(T.toLowerCase());if(num&&v!==1)l.setAttribute("start",v);if(e)e.l.lastChild.appendChild(l);else{n.parentNode.insertBefore(l,n);last=l}e={l:l,lv:lv,id:m[1]};at.push(e)}
   var li=D.createElement("li");while(n.firstChild)li.appendChild(n.firstChild);var f=li.firstChild;while(f&&f.nodeType===3&&!/[^\s\u00a0]/.test(f.nodeValue)){li.removeChild(f);f=li.firstChild}
   e.l.appendChild(li);n.parentNode.removeChild(n)})}
 /* does the copied page show the spaces and line breaks of this text? 1 = line breaks, 2 = spaces too */
 function shown(n){for(n=n.nodeType===1?n:n.parentNode;n&&n.nodeType===1;n=n.parentNode){if(n.nodeName==="PRE")return 0;var m=/(?:^|;)\s*white-space(?:-collapse)?\s*:\s*([a-z-]+)(?![^]*;\s*white-space(?:-collapse)?\s*:)/i.exec(n.getAttribute("style")||"");if(m){var v=m[1].toLowerCase();if(!/^(inherit|unset|revert)/.test(v))return /^(pre|pre-wrap|break-spaces|preserve|preserve-spaces)$/.test(v)?2:/^(pre-line|preserve-breaks)$/.test(v)?1:0}}return 0}
 var BLK=/^(P|DIV|UL|OL|LI|TABLE|T[RDH]|THEAD|TBODY|H[1-6]|BLOCKQUOTE|PRE|HR|SECTION|ARTICLE)$/;
 function texts(n,o){[].slice.call(n.childNodes).forEach(function(c){if(c.nodeType===3)o.push(c);else if(c.nodeType===1)texts(c,o)});return o}
 function breaks(b){texts(b,[]).forEach(function(n){var t=n.nodeValue,p=n.previousSibling,x=n.nextSibling,P=n.parentNode;if(!/[\n\t]| {2}|^ /.test(t))return;var w=shown(n);if(!w||!/\S/.test(t)&&(!p&&!x||p&&BLK.test(p.nodeName)||x&&BLK.test(x.nodeName)))return;
  t=t.replace(/\r\n?/g,"\n");if(!x&&BLK.test(P.nodeName))t=t.replace(/\n$/,"");
  var first=!p&&BLK.test(P.nodeName)||p&&p.nodeName==="BR";t.split("\n").forEach(function(l,i){if(i)P.insertBefore(b.ownerDocument.createElement("br"),n);if(w===2&&(i||first))l=l.replace(/^[ \t]+/,function(s){return s.replace(/\t/g,"    ").replace(/ /g,"\u00a0")});if(l)P.insertBefore(b.ownerDocument.createTextNode(l),n)});P.removeChild(n)})}
 /* a code editor or a page that keeps typed lines: the plain text on the clipboard already is what the person saw */
 function typed(h,t){if(!t||!/\S/.test(t)||!/white-space/i.test(h)||/docs-internal-guid/.test(h))return false;var b=new DOMParser().parseFromString(h,"text/html").body,q=function(s){return s.replace(/[\s\u00a0\u200b]+/g,"")},o=[];
  [].slice.call(b.querySelectorAll("style,script,title,meta,link")).forEach(function(x){x.parentNode.removeChild(x)});o=texts(b,[]).filter(function(x){return /[^\s\u00a0]/.test(x.nodeValue)});
  if(!o.length||b.querySelector("h1,h2,h3,h4,h5,h6,ul,ol,table,pre,blockquote,hr,strong,b,em,i,a,[data-type]")||!o.every(function(x){return shown(x)===2}))return false;
  var mono=/font-family\s*:[^;"]*(?:mono|menlo|consolas|courier|fira code)/i.test(h.replace(/&quot;|'/g,""));if(!mono&&/font-weight\s*:\s*(?:bold|[6-9]\d\d)|font-style\s*:\s*(?:italic|oblique)/i.test(h))return false;
  return q(o.map(function(x){return x.nodeValue}).join(""))===q(t)}
 /* After an edit: "m" is the box as Markdown, "src" what was pasted, conv = box HTML to Markdown. Lines the person did not touch come back
    exactly as pasted, with the checkboxes, images and comments the box does not show. null = not sure, nothing is changed. */
 var HID=/(^ {0,3}(`{3,}|~{3,})[^\n]*\n[^]*?(?:\n {0,3}\2[ \t]*$|$(?![^]))|`[^`\n]+`)|<!--[^]*?-->|!\[[^\]\n]*\]\([^)\n]*\)|<img\b[^>]*>/gm,BOX=/^(\s*(?:>\s*)*(?:[-*+]|\d+[.)])\s+)(\[[ xX]\]\s+)/,PRE=/^(\s*(?:>\s*)*)([-*+]|\d+\.)?(\s*)/;
 function pairs(a,b){var o=[],i=0,x=a.length,y=b.length;while(i<x&&i<y&&a[i]===b[i]){o.push([i,i]);i++}var e=[];while(x>i&&y>i&&a[x-1]===b[y-1]){x--;y--;e.unshift([x,y])}
  var n=x-i,k=y-i,s=i,T,r,c;if(n&&k&&n*k<9e6){T=new Uint16Array((n+1)*(k+1));for(r=n-1;r>=0;r--)for(c=k-1;c>=0;c--)T[r*(k+1)+c]=a[s+r]===b[s+c]?T[(r+1)*(k+1)+c+1]+1:Math.max(T[(r+1)*(k+1)+c],T[r*(k+1)+c+1]);
   for(r=c=0;r<n&&c<k;)if(a[s+r]===b[s+c]){o.push([s+r,s+c]);r++;c++}else if(T[(r+1)*(k+1)+c]>=T[r*(k+1)+c+1])r++;else c++}
  return o.concat(e)}
 function weave(m,src,conv){if(!/\S/.test(src))return null;var base=conv(RICH(src)),z=function(x){return x.replace(/[ \t]+$/gm,"").trim()};if(z(base)===z(m))return src;
  var full=function(a){var o=[];a.forEach(function(l,i){if(/\S/.test(l)&&(a===S||l.trim()!=="<!-- -->"))o.push(i)});return o},B=base.split("\n"),M=m.split("\n"),S=src.split("\n"),V=src.replace(HID,function(x,c){return c?x:x.replace(/[^\n]/g,"\u0003")}).split("\n");
  var key=function(l){var x=l.replace(/\u0003/g,"").replace(BOX,"$1").replace(/^[\s>]*(?:(?:[-*+]|\d+\.)\s+)*(?:#{1,6}\s+)?/,"").replace(/<\/?[a-z][^>]*>/gi,"").replace(/[\s\\*_~`>#+=-]/g,"");return x&&!/^[|:]+$/.test(x)?x:/^\s*[`~]{3}/.test(l)?"f":/\|/.test(l)?"t":"h"};
  /* pasted text and box text, side by side: g = pieces that belong together, b0-b1 in the box, s0-s1 as pasted */
  var fb=full(B),fs=full(S).filter(function(i){return /[^\s\u0003]/.test(V[i])}),g=[],pb=0,ps=0,put=function(b0,b1,s0,s1){var q=[];for(var i=s0;i<s1;i++)if(/\S/.test(S[i]))q.push(i);var w=fb.filter(function(i){return i>=b0&&i<b1});if(!q.length&&!w.length)return;if(!w.length){q.forEach(function(i){g.push({b:[],s0:i,s1:i+1})});return}g.push({b:w,s0:q.length?q[0]:-1,s1:q.length?q[q.length-1]+1:-1})};
  pairs(fb.map(function(i){return key(B[i])}),fs.map(function(i){return key(V[i])})).forEach(function(p){var i=fb[p[0]],j=fs[p[1]];put(pb,i,ps,j);g.push({b:[i],s0:j,s1:j+1});pb=i+1;ps=j+1});put(pb,B.length,ps,S.length);
  /* which lines of the box are still there? A part that was moved is found in a later round. */
  var N=function(l){return l.replace(/\s+$/,"").replace(/^(\s*(?:>\s*)*)\d+\. /,"$1#. ")},fm=full(M),of={},is={},l1=fm,l2=fb;for(var r=0;r<6;r++){var got=pairs(l1.map(function(i){return N(M[i])}),l2.map(function(i){return N(B[i])}));if(!got.length)break;got.forEach(function(p){of[l1[p[0]]]=l2[p[1]];is[l2[p[1]]]=l1[p[0]]});l1=l1.filter(function(i){return !(i in of)});l2=l2.filter(function(i){return !(i in is)})}
  var ord={};fm.forEach(function(x,i){ord[x]=i});var first={};g.forEach(function(x,i){x.i=i;x.ok=x.s0>=0&&x.b.length>0&&x.b.every(function(b,j){return b in is&&(!j||ord[is[b]]===ord[is[x.b[j-1]]]+1)});if(x.ok)first[is[x.b[0]]]=x});
  var out=[],free=[],i;for(i=0;i<fm.length;i++){var x=first[fm[i]];if(x){out.push({g:x,a:fm[i],z:fm[i+x.b.length-1]});i+=x.b.length-1}else out.push({a:fm[i],z:fm[i]})}
  /* one changed line for one pasted line: its checkbox and pictures stay with it */
  for(i=0;i<out.length;i++)if(!out[i].g){var j=i;while(j<out.length&&!out[j].g)j++;var p0=i?out[i-1].g.i:-1,q0=j<out.length?out[j].g.i:g.length,mid=g.slice(p0+1,Math.max(p0+1,q0)).filter(function(x){return x.b.length});if(q0>p0&&mid.length===j-i)mid.forEach(function(x,n){if(x.b.length===1&&x.s1-x.s0===1){out[i+n].o=x;out[i+n].n=near(B[x.b[0]],M[out[i+n].a])}});i=j}
  /* lines the box does not show go with the line before them, or the one after */
  var res=[],has={};out.forEach(function(x){var y=x.g||x.o;if(y)has[y.i]=1});
  out.forEach(function(x){var y=x.g||x.o,h,k;if(y){h=[];for(k=y.i-1;k>=0&&!g[k].b.length;k--)h.unshift(g[k]);if(k<0||!has[k])h.forEach(function(v){res.push({h:v})})}res.push(x);if(y)for(k=y.i+1;k<g.length&&!g[k].b.length;k++)res.push({h:g[k]})});
  var T=[],R=[],prev=null,gap=function(L,a,z){return L.slice(a,z)},real=null;
  res.forEach(function(x){var y=x.g||x.o||x.h,add=[];if(!prev){if(y&&!y.i)add=gap(S,0,y.s0)}else{var q=prev.g||prev.o||prev.h,by=y&&q&&y.i===q.i+1&&y.s0>=q.s1&&q.s1>0;
     if(!x.h&&real&&(!by||!prev.h&&y.b[0]-q.b[q.b.length-1]!==x.a-real.z))add=gap(M,real.z+1,x.a);else if(by)add=gap(S,q.s1,y.s0)}
   R=R.concat(add);if(x.h)R=R.concat(S.slice(x.h.s0,x.h.s1));else for(var k=x.a;k<=x.z;k++){if(x.g&&k>x.a)continue;var l=M[k],p=PRE.exec(l),d=p[1].length,mark=p[2]&&p[3]?p[2]:"",e;
     if(!d&&!mark)T=[];while(T.length&&(T[T.length-1].m>d||T[T.length-1].m===d&&!mark))T.pop();e=T[T.length-1];
     if(x.g){var c=S.slice(y.s0,y.s1),f=PRE.exec(c[0]);if(y.b.length===1&&mark&&/^\d/.test(mark)&&PRE.exec(B[y.b[0]])[2]!==mark)c[0]=c[0].replace(/^(\s*(?:>\s*)*)\d+/,"$1"+parseInt(mark,10));
      if(mark){if(e&&e.m===d)T.pop();T.push({m:d,s:f[1],k:f[2]})}R=R.concat(c)}
     else{if(e){var s=e.m===d?e.s:e.s+" ".repeat(d-e.m);l=s+(mark&&e.m===d&&/^[-*+]$/.test(mark)&&/^[-*+]$/.test(e.k||"")?e.k:mark)+l.slice(d+mark.length);p=PRE.exec(l)}
      if(mark&&!(e&&e.m===d))T.push({m:d,s:p[1],k:mark});if(y&&!/  $/.test(S[y.s0]))l=l.replace(/ {2}$/,"");R.push(x.n?back(l,S[y.s0],V[y.s0]):l)}}
   prev=x;if(!x.h)real=x});
  var la=prev&&(prev.g||prev.o||prev.h);if(la&&la.i===g.length-1)R=R.concat(S.slice(la.s1));
  var t=R.join("\n"),v=function(x){return RICH(x).replace(/<\/?p>|<br>/g," ").replace(/<(\/?)(b|i|s|strike)>/g,function(_,a,b){return "<"+a+{b:"strong",i:"em",s:"del",strike:"del"}[b]+">"}).replace(/\s+/g," ").replace(/ ?(<[^>]*>) ?/g,"$1").trim()};return v(t)===v(m)?t:null}
 function near(a,b){var n=Math.min(a.length,b.length),i=0,j=0;while(i<n&&a[i]===b[i])i++;while(j<n-i&&a[a.length-1-j]===b[b.length-1-j])j++;return (i+j)*2>=n}
 /* l = the changed line, s = the line as pasted, v = the same with hidden parts blanked out */
 function back(l,s,v){var m=BOX.exec(s),n=/^(\s*(?:>\s*)*(?:[-*+]|\d+[.)])\s+)/.exec(l),re=/\u0003+/g,x,q=function(t){return t.replace(/\u0003/g,"").replace(/[\s\\]+/g,"")},at=function(t,k){for(var i=0,c=0;i<t.length;i++){if(c===k)return i;if(!/[\s\\]/.test(t[i]))c++}return t.length};
  if(m&&n&&!BOX.test(l)){l=n[0]+m[2]+l.slice(n[0].length);v=v.replace(BOX,function(_,a,b){return a+b})}
  while((x=re.exec(v))){var pic=s.slice(x.index,x.index+x[0].length),L=q(v.slice(0,x.index)),Z=q(v.slice(x.index)),w=q(l),i=!L?(n?n[0].length+(m?m[2].length:0):0):Z&&w.slice(-Z.length)===Z?at(l,w.length-Z.length):w.indexOf(L)===0?at(l,L.length):l.length;
   var sp=/\s$/.test(v.slice(0,x.index)),se=/^\s/.test(v.slice(x.index+x[0].length)),a=l.slice(0,i),z=l.slice(i);l=a+(sp&&!/\s$/.test(a)?" ":"")+pic+(se&&z&&!/^\s/.test(z)?" ":"")+z;v=v.slice(0,x.index)+pic.replace(/\u0003/g,"")+v.slice(x.index+x[0].length);re.lastIndex=x.index+pic.length}
  return l}
 function fromClip(h,t){if(h&&!isMd(t)&&typed(h,t))return t;
  return clip(h,t)}
 function clip(h,t){var x=clip0(h,t);if(x!==t&&/white-space/i.test(h)&&!/^ {0,3}(`{3}|~{3})/m.test(x))x=x.replace(/([^\s]) {2}\n/g,"$1\n");return x.replace(/(^|[^\n]\n)(\u00a0+)/g,function(_,a,b){return a+b.replace(/\u00a0/g," ")})}
 function clip0(h,t){if(!h||isMd(t)||!/<(h[1-6]|ul|ol|li|table|strong|b|em|p|br|div)\b/i.test(h))return t;try{return window.PPExtract.toMarkdown(plain(h),{html:true})||t}catch(e){return t}}
 function fromBox(h){return window.PPExtract.toMarkdown(h,{html:true})}
 return {weave:weave,
  fromBox:fromBox,F:F,T:T,split:split,which:which,fromClip:fromClip}})();
