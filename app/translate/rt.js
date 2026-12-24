/* the paste box: formats as you type, like the panels' editors. Output stays Markdown. */
var RT=(function(){
 var bar=$("rtBar"),TOK=/@(?:\{\{[^{}\n]+\}\}|\(\([^()\n]+\)\)|\|\|[^|\n]+\|\|)/g;
 function box(){return $("trPaste")}
 function cmd(c,v){document.execCommand(c,false,v)}
 function blank(b){return !b.textContent.trim()&&!b.querySelector("li,table,hr,h1,h2,h3,h4,h5,h6,pre,blockquote")}
 /* chips are one piece: they can be removed or moved, never half-edited */
 function dress(b){b.querySelectorAll("[data-type=mention]").forEach(function(c){c.contentEditable="false"});b.querySelectorAll("[style]").forEach(function(c){c.removeAttribute("style")});if(!b.firstChild||blank(b)&&!b.querySelector("p"))b.innerHTML="<p><br></p>";b.classList.toggle("blank",blank(b))}
 var BL=/^(P|DIV|UL|OL|H[1-6]|TABLE|PRE|BLOCKQUOTE|HR)$/;
 /* Chrome leaves loose text or lists inside a paragraph: put every line in a block of its own, caret kept */
 function tidy(b){var s=getSelection(),k=s.rangeCount&&b.contains(s.anchorNode)?[[s.anchorNode,s.anchorOffset],[s.focusNode,s.focusOffset]]:null,done=false,p;
  if(k)k=k.map(function(x){var c=x[0];if(c===b||c.nodeName==="P"){var y=c.childNodes[x[1]];if(y)return [y,0];y=c.lastChild;return y?[y,y.nodeType===3?y.length:y.childNodes.length]:x}return x});
  while((p=[].find.call(b.querySelectorAll("p"),function(x){return [].some.call(x.children,function(c){return BL.test(c.nodeName)})}))){done=true;var run=null;[].slice.call(p.childNodes).forEach(function(n){if(BL.test(n.nodeName)){run=null;p.before(n)}else{if(!run){run=document.createElement("p");p.before(run)}run.appendChild(n)}});p.remove()}
  var r=null;[].slice.call(b.childNodes).forEach(function(n){if(BL.test(n.nodeName)){r=null;return}if(n.nodeType===3&&!n.data.trim()&&!r)return;done=true;if(!r){r=document.createElement("p");n.before(r)}r.appendChild(n)});
  if(done&&k)try{s.setBaseAndExtent(k[0][0],k[0][1],k[1][0],k[1][1])}catch(e){}}
 /* own undo: a deleted variable must always come back */
 var H=[],hi=-1,ht=0;
 function off(b,n,o){var r=document.createRange();r.selectNodeContents(b);try{r.setEnd(n,o)}catch(e){return 0}return r.toString().length}
 function snap(b,typing){var h=b.innerHTML,s=getSelection(),c=s.rangeCount&&b.contains(s.focusNode)?off(b,s.focusNode,s.focusOffset):0,now=Date.now();if(H[hi]&&H[hi].h===h){H[hi].c=c;return}
  if(typing&&hi>0&&hi===H.length-1&&H[hi].t&&now-ht<600)H[hi]={h:h,c:c,t:1};else{H=H.slice(0,hi+1);H.push({h:h,c:c,t:typing?1:0});if(H.length>80)H.shift();hi=H.length-1}ht=now}
 function mark(b){var s=getSelection();if(H[hi]&&s.rangeCount&&b.contains(s.focusNode))H[hi].c=off(b,s.focusNode,s.focusOffset)}
 function step(b,d){if(!H[hi+d])return;hi+=d;ht=0;var y=b.scrollTop;b.innerHTML=H[hi].h;dress(b);b.scrollTop=y;st.dirty=true;b.focus({preventScroll:true});moveTo(b,H[hi].c)}
 function set(b,md){b.innerHTML=md?RICH(md):"";dress(b);snap(b)}
 function block(n){n=n&&n.nodeType===3?n.parentNode:n;return n&&n.closest?n.closest("p,div:not(#trPaste),li,h1,h2,h3,h4,h5,h6,td,th,pre,code"):null}
 function caret(){var s=getSelection();if(!s.rangeCount||!s.isCollapsed||!box()||!box().contains(s.anchorNode))return null;return s}
 function before(s){var k=block(s.anchorNode);if(!k)return null;var r=document.createRange();r.selectNodeContents(k);r.setEnd(s.anchorNode,s.anchorOffset);return {k:k,t:r.toString(),r:r}}
 function at(k,o){var w=document.createTreeWalker(k,4),n,l=null;while((n=w.nextNode())){l=n;if(o<=n.length){var c=n.parentNode.closest("[data-type=mention]");if(c&&(o===n.length||o>0))return {after:c};if(c)return {beforeN:c};return {n:n,o:o}}o-=n.length}return l?{n:l,o:l.length}:{n:k,o:0}}
 function edge(r,p,start){var f=start?"setStart":"setEnd";if(p.after)r[f+"After"](p.after);else if(p.beforeN)r[f+"Before"](p.beforeN);else r[f](p.n,p.o)}
 function pick(k,a,b){var r=document.createRange(),s=getSelection();edge(r,at(k,a),true);edge(r,at(k,b),false);s.removeAllRanges();s.addRange(r)}
 function moveTo(k,o){pick(k,o,o)}
 /* Runs on what was just typed, dictated or composed (Hindi keyboards send whole words), never on older text. */
 function type(data){if(!data)return;var s=caret();if(!s)return;var x=before(s);if(!x||x.k.closest("code,pre"))return;var L=data.length,tail=x.k.textContent.length-x.t.length;
  var m=/^P$|^DIV$/.test(x.k.tagName)&&/^(?:([-*+])|(\d{1,3})\.|(#{1,6}))[ \u00a0]/.exec(x.t);
  if(m&&x.t.length-L<m[0].length){pick(x.k,0,m[0].length);cmd("delete");
   if(m[3])cmd("formatBlock","H"+m[3].length);else{cmd(m[1]?"insertUnorderedList":"insertOrderedList");if(m[2]&&+m[2]!==1){var l=getSelection().anchorNode;l=(l.nodeType===3?l.parentNode:l).closest("ol");if(l&&l.children.length===1)l.start=+m[2]}}
   var k=block(getSelection().anchorNode);if(!k)return;moveTo(k,k.textContent.length-tail);x=before(getSelection())}
  if(!x)return;
  var R=[[/@(?:\{\{[^{}\n]+\}\}|\(\([^()\n]+\)\)|\|\|[^|\n]+\|\|)/g,"tok"],[/(^|[^*])(\*\*([^*\s](?:[^*\n]*[^*\s])?)\*\*)(?!\*)/g,"strong"],[/(^|[\s(“"])(\*([^*\s](?:[^*\n]*[^*\s])?)\*)(?!\*)/g,"em"]],from=x.t.length-L;
  R.forEach(function(q){for(var g=0;g<60;g++){var K=block(getSelection().anchorNode);if(!K)return;var w=document.createTreeWalker(K,4),n,base=0,hit=null;
    while((n=w.nextNode())&&!hit){if(!n.parentNode.closest("code,[data-type=mention]")){q[0].lastIndex=0;var y;while((y=q[0].exec(n.data))){var a=base+y.index+(q[1]==="tok"?0:y[1].length),z=base+y.index+y[0].length;if(z>from&&z<=K.textContent.length-tail){hit={a:a,z:z,t:q[1]==="tok"?y[0]:y[3]};break}}}base+=n.length}
    if(!hit)return;pick(K,hit.a,hit.z);
    if(q[1]==="tok"){/* Chrome drops a chip that ends a paragraph, unless a character follows it: add one, then take it away */cmd("insertHTML",'<cite data-type="mention" data-id="'+esc(hit.t.slice(1))+'">'+esc(hit.t)+"</cite>x");cmd("delete")}else cmd("insertHTML","<"+q[1]+">"+esc(hit.t)+"</"+q[1]+">");
    if(q[1]!=="tok")from=Math.max(0,from-(hit.z-hit.a-hit.t.length));
    K=block(getSelection().anchorNode);if(!K)return;K.querySelectorAll("[data-type=mention]").forEach(function(c){c.contentEditable="false"});moveTo(K,K.textContent.length-tail);
    if(q[1]==="strong"&&document.queryCommandState("bold")&&getSelection().anchorNode.parentNode.closest("strong,b"))cmd("bold");if(q[1]==="em"&&document.queryCommandState("italic"))cmd("italic")}})}
 var composing=false;
 function onInput(e){if(/^insert(Text|ReplacementText|FromComposition)$/.test(e.inputType)&&!composing)type(e.data)}
 function onCompose(e){composing=e.type!=="compositionend";if(!composing)type(e.data)}
 function place(td){var r=document.createRange();r.selectNodeContents(td);r.collapse(true);var s=getSelection();s.removeAllRanges();s.addRange(r)}
 function onKey(e){var z=e.key.toLowerCase(),mod=e.metaKey||e.ctrlKey;if(mod&&!e.altKey&&(z==="z"||z==="y"&&e.ctrlKey)){e.preventDefault();step(box(),z==="y"||e.shiftKey?1:-1);return}
if(e.key!=="Tab"||e.metaKey||e.ctrlKey||e.altKey)return;var s=getSelection(),n=s.anchorNode;n=n&&(n.nodeType===3?n.parentNode:n);if(!n)return;var c=n.closest("td,th"),li=n.closest("li");
  if(c){e.preventDefault();var T=c.closest("table"),A=[].slice.call(T.querySelectorAll("th,td")),i=A.indexOf(c)+(e.shiftKey?-1:1);if(i<0)return;
   if(i>=A.length){var tr=c.closest("tr"),nr=document.createElement("tr");for(var k=0;k<tr.children.length;k++){var d=document.createElement("td");d.innerHTML="<br>";nr.appendChild(d)}(T.tBodies[0]||T).appendChild(nr);st.dirty=true;place(nr.firstChild)}else place(A[i])}
  else if(li){e.preventDefault();if(e.shiftKey?li.parentNode.closest("li")||li.parentNode.parentNode.matches("ul,ol"):li.previousElementSibling)cmd(e.shiftKey?"outdent":"indent")}}
 /* back to Markdown. Chrome puts an indented list beside its item, not inside it: move it in first. */
 function md(b,src){var c=b.cloneNode(true);c.querySelectorAll("ul>ul,ul>ol,ol>ul,ol>ol").forEach(function(l){var p=l.previousElementSibling;if(p&&p.tagName==="LI")p.appendChild(l)});
  c.querySelectorAll("[contenteditable]").forEach(function(x){x.removeAttribute("contenteditable")});var m=plain(MD.fromBox(c.innerHTML)),same=src&&MD.weave(m,src,function(h){return plain(MD.fromBox(h))});if(same)return same;
  return keep(m,src)}
 /* a line nobody edited goes back exactly as it was pasted */
 function keep(m,src){if(!src)return m;var P=/^(\s*(?:(?:[-*+]|\d+\.)\s+)?)(.*?)\s*$/,K=function(x){return x.replace(/\\([!-\/:-@\[-`{-~])/g,"$1")},M={};src.split("\n").forEach(function(l){var x=P.exec(l)[2];if(x)(M[K(x)]=M[K(x)]||[]).push(x)});
  return m.split("\n").map(function(l){var x=P.exec(l),o=x[2]&&M[K(x[2])],y=o&&(o.length>1?o.shift():o[0]);return y&&y!==x[2]&&RICH(y)===RICH(x[2])?x[1]+y:l}).join("\n")}
 /* the converter writes 5\*3: drop every backslash that changes nothing on screen */
 function plain(m){return m.split("\n").map(function(l){if(!/\\[!-\/:-@\[-`{-~]/.test(l))return l;var want=RICH(l),k=l.replace(/\\([!-\/:-@\[-`{-~])/g,"$1");if(RICH(k)===want)return k;for(var i=l.length-2;i>=0;i--)if(l[i]==="\\"){k=l.slice(0,i)+l.slice(i+1);if(RICH(k)===want)l=k}return l}).join("\n")}
 /* an emptied box starts again as normal text, not as the heading or list that was there */
 function reset(b){if(!b.textContent.trim()&&b.children.length<2&&!b.querySelector("table")){b.innerHTML="<p><br></p>";place(b.firstChild)}}
 function toks(t){return (String(t).match(TOK)||[]).sort().join("\n")}
 /* nothing may be lost: every word, variable and tool in the box must be in the Markdown */
 function safe(b,m){var d=document.createElement("div");d.innerHTML=RICH(m);var z=function(x){return x.replace(/[\s\u200b\ufeff]+/g,"")};return z(d.textContent)===z(b.textContent)&&toks(d.textContent)===toks(b.textContent)}
 function hide(){bar.hidden=true}
 function show(){var s=getSelection(),b=box();if(!b||!s.rangeCount||s.isCollapsed||!b.contains(s.anchorNode)||!b.contains(s.focusNode)||!s.toString().trim())return hide();
  var r=s.getRangeAt(0).getBoundingClientRect(),v=b.getBoundingClientRect();bar.hidden=false;var w=bar.offsetWidth,h=bar.offsetHeight,top=Math.max(r.top,v.top)-h-8;if(top<64)top=Math.min(r.bottom,v.bottom)+8;
  bar.style.left=Math.max(8,Math.min(innerWidth-w-8,r.left+r.width/2-w/2))+"px";bar.style.top=top+"px";
  var k=String(document.queryCommandValue("formatBlock")).toLowerCase();bar.querySelectorAll("button").forEach(function(x){var c=x.dataset.c,on=/^h/.test(c)?k===c:c==="table"?false:document.queryCommandState(c);x.setAttribute("aria-pressed",!!on)})}
 bar.addEventListener("mousedown",function(e){e.preventDefault()});
 bar.addEventListener("click",function(e){var x=e.target.closest("[data-c]");if(!x)return;var c=x.dataset.c,on=x.getAttribute("aria-pressed")==="true",s=getSelection();
  if((tidy(box()),/^h/.test(c)))cmd("formatBlock",on?"P":c.toUpperCase());
  else if(c==="table"){var n=s.getRangeAt(0).endContainer,b=box();while(n.parentNode!==b)n=n.parentNode;var t=document.createElement("table");t.innerHTML="<thead><tr><th><br></th><th><br></th></tr></thead><tbody><tr><td><br></td><td><br></td></tr></tbody>";n.after(t);if(!t.nextElementSibling)t.insertAdjacentHTML("afterend","<p><br></p>");place(t.querySelector("th"))}
  else cmd(c);var B=box();tidy(B);dress(B);snap(B);st.dirty=true;show()});
 document.addEventListener("selectionchange",show);window.addEventListener("scroll",hide,true);window.addEventListener("resize",hide);
 document.addEventListener("keydown",function(e){if(e.key==="Escape")hide()});
 try{document.execCommand("defaultParagraphSeparator",false,"p");document.execCommand("styleWithCSS",false,false)}catch(e){}
 return {mark:mark,tidy:tidy,snap:snap,step:step,reset:reset,set:set,dress:dress,md:md,safe:safe,onCompose:onCompose,onInput:onInput,onKey:onKey,blank:blank,hide:hide}})();
