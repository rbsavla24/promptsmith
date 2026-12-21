/* ---- preview sections: the bot prompt's five main headings become folding cards; the prompt text itself is unchanged ----
   Copy and download use the same format as PromptPort so files and pastes round-trip cleanly:
   - copy: text/plain = the section's Markdown; text/html = that Markdown rendered, with each @{{var}} / @((var)) / @||tool|| as a
     <span data-type="mention" data-id="{{var}}">@{{var}}</span> chip (pasting HTML keeps headings, bold, lists and chips)
   - download: "N_Name.md" (1_First_Message, 2_Objective, 3_Response_Guidelines, 4_Conversation_Flow, 5_FAQs), the section's
     Markdown only (no heading), trimmed, UTF-8 without BOM, \n line endings, ending in exactly one \n
   - download all: "<name>.zip" holding those five files at its root, stored (no compression), UTF-8 file names */
var PSEC=[["first message","First message","First_Message"],["objective","Objective","Objective"],["response guidelines","Response Guidelines","Response_Guidelines"],["conversation script","Conversation Script","Conversation_Flow"],["faqs","FAQs","FAQs"]],PSOPEN={"first message":true};
/* heading names that start a section (the same names PromptPort accepts), compared lower-case with punctuation and spaces removed */
var PSALIAS={"firstmessage":"first message","welcomemessage":"first message","openingmessage":"first message","initialmessage":"first message",
 "objective":"objective","objectives":"objective","responseguidelines":"response guidelines","responseguideline":"response guidelines",
 "conversationscript":"conversation script","conversationflow":"conversation script","callscript":"conversation script",
 "faqs":"faqs","faq":"faqs","frequentlyaskedquestions":"faqs"};
function psKeyText(t){return PSALIAS[String(t).toLowerCase().replace(/[^a-z0-9]/g,"")]||null}
function psKey(h){return psKeyText(h.textContent)}
/* a main heading nested inside a conditional part is lifted to the top level, splitting the part around it */
function psLift(d,h){while(h.parentElement&&h.parentElement!==d){var p=h.parentElement,c=p.cloneNode(false);
  while(h.nextSibling)c.appendChild(h.nextSibling);
  p.parentNode.insertBefore(h,p.nextSibling);if(c.childNodes.length)p.parentNode.insertBefore(c,h.nextSibling);
  if(!p.textContent.trim())p.parentNode.removeChild(p)}}
function psDef(k){return PSEC.filter(function(p){return p[0]===k})[0]}
function psClean(nodes){var out=[];nodes.forEach(function(n){if(n.nodeType===3){n.nodeValue=n.nodeValue.replace(/^-{3,}[ \t]*$/gm,"");if(!n.nodeValue.trim())return}out.push(n)});
 var f=out[0],l=out[out.length-1];if(f&&f.nodeType===3)f.nodeValue=f.nodeValue.replace(/^\s+/,"");if(l&&l.nodeType===3)l.nodeValue=l.nodeValue.replace(/\s+$/,"");return out}
/* the section's exact text from the real prompt (not the preview), without its own heading and edge "---" dividers */
function psPlain(key){var lines=String(build("bot",false).plain||"").replace(/\r\n?/g,"\n").split("\n"),out=[],cur=null;
 lines.forEach(function(l){var m=/^#{1,2} (.+?)\s*$/.exec(l),k=m?psKeyText(m[1]):null;
  if(k){cur=k;return}if(cur===key)out.push(l)});
 return out.join("\n").replace(/^(\s*-{3,}[ \t]*\n)+/,"").replace(/(\n[ \t]*-{3,}\s*)+$/,"").trim()}
function psName(k){var i=PSEC.indexOf(psDef(k));return(i+1)+"_"+PSEC[i][2]+".md"}
function psFile(k){var i=PSEC.indexOf(psDef(k)),t=psPlain(k);
 return{name:psName(k),text:(t||'<!-- No content found for "'+PSEC[i][1]+'". -->')+"\n"}}

/* ---- Markdown -> HTML for the clipboard (GFM-style, line breaks kept) ---- */
var PS_TOK=/@(?:\{\{[^{}]+\}\}|\(\([^()]+\)\)|\|\|[^|]+\|\|)/g;
function psInline(s){var codes=[],lits=[];
 s=s.replace(/`([^`]+)`/g,function(_,c){codes.push(c);return"\u0000"+(codes.length-1)+"\u0000"});
 s=s.replace(/\\([\\`*_{}\[\]()#+\-.!|~>])/g,function(_,c){lits.push(c);return"\u0002"+(lits.length-1)+"\u0002"});   /* backslash escapes stay literal */
 s=esc(s).replace(/\*{4}/g,"\u0001");
 s=s.replace(PS_TOK,function(t){var id=t.slice(1);return'<span data-type="mention" data-id="'+id+'">'+t+'</span>'});
 s=s.replace(/\*\*([^*]+?)\*\*/g,"<strong>$1</strong>").replace(/(^|[^*])\*([^*\s][^*]*?)\*(?!\*)/g,"$1<em>$2</em>").replace(/~~(.+?)~~/g,"<s>$1</s>");
 return s.replace(/\u0000(\d+)\u0000/g,function(_,i){return"<code>"+esc(codes[+i])+"</code>"}).replace(/\u0001/g,"****").replace(/\u0002(\d+)\u0002/g,function(_,i){return esc(lits[+i])})}
/* table cells: a pipe inside `code` or escaped as \| never splits a cell */
function psCells(l){var codes=[];l=l.trim().replace(/`[^`]*`/g,function(c){codes.push(c);return"\u0003"+(codes.length-1)+"\u0003"});
 return l.replace(/^\|/,"").replace(/(^|[^\\])\|$/,"$1").split(/(?<!\\)\|/).map(function(c){return c.trim().replace(/\u0003(\d+)\u0003/g,function(_,i){return codes[+i]})})}
var PS_LI=/^(\s*)([-*+]|\d+[.)])\s+(.*)$/;
function psInd(l){return l.match(/^\s*/)[0].replace(/\t/g,"  ").length}
function psMd(md){var L=md.replace(/\r\n?/g,"\n").split("\n"),h=[],i=0,para=[];
 function flush(){if(para.length){h.push("<p>"+para.map(psInline).join("<br>")+"</p>");para=[]}}
 while(i<L.length){var l=L[i],m;
  if(/^\s*```/.test(l)){flush();var code=[];i++;while(i<L.length&&!/^\s*```/.test(L[i]))code.push(L[i++]);i++;h.push("<pre><code>"+esc(code.join("\n"))+"</code></pre>");continue}
  if(!l.trim()){flush();i++;continue}
  if((m=/^(#{1,6})\s+(.*?)(?:\s+#+)?\s*$/.exec(l))){flush();h.push("<h"+m[1].length+">"+psInline(m[2])+"</h"+m[1].length+">");i++;continue}
  if(/^\s*(-{3,}|\*{3,}|_{3,})\s*$/.test(l)){flush();h.push("<hr>");i++;continue}
  if(/\|/.test(l)&&i+1<L.length&&/^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(L[i+1])&&/\|/.test(L[i+1])){flush();
   var head=psCells(l),rows=[];i+=2;while(i<L.length&&L[i].trim()&&/\|/.test(L[i]))rows.push(psCells(L[i++]));
   h.push("<table><thead><tr>"+head.map(function(c){return"<th>"+psInline(c)+"</th>"}).join("")+"</tr></thead><tbody>"+rows.map(function(r){return"<tr>"+r.map(function(c){return"<td>"+psInline(c)+"</td>"}).join("")+"</tr>"}).join("")+"</tbody></table>");continue}
  if(/^\s*>/.test(l)){flush();var q=[];while(i<L.length&&/^\s*>/.test(L[i]))q.push(L[i++].replace(/^\s*>\s?/,""));h.push("<blockquote>"+psMd(q.join("\n"))+"</blockquote>");continue}
  if(PS_LI.test(l)){flush();var items=[];
   while(i<L.length&&(m=PS_LI.exec(L[i]))){var it={d:psInd(L[i]),o:/\d/.test(m[2]),n:parseInt(m[2],10),t:m[3]};items.push(it);i++;
    while(i<L.length){var x=L[i];
     if(x.trim()&&!PS_LI.test(x)&&psInd(x)>it.d&&!/^\s*```/.test(x)){it.t+="\n"+x.trim();i++;continue}
     if(!x.trim()){var j=i;while(j<L.length&&!L[j].trim())j++;                     /* blank line: the list goes on if an item or an indented line follows */
      if(j<L.length&&(PS_LI.test(L[j])||psInd(L[j])>it.d)&&!/^\s*```/.test(L[j])){if(!PS_LI.test(L[j]))it.t+="\n";i=j;continue}}
     break}}
   h.push(psList(items,0,items.length));continue}
  para.push(l);i++}
 flush();return h.join("")}
/* one <ul>/<ol> per run of same-kind items at the same depth; deeper items nest inside the item above */
function psList(it,a,b){var out="",base=it[a].d,k=a,run=null,start=null;
 function close(){if(run!==null)out+="</"+run+">";run=null}
 while(k<b){var j=k+1;while(j<b&&it[j].d>base)j++;var tag=it[k].o?"ol":"ul";
  if(tag!==run){close();run=tag;out+="<"+tag+(tag==="ol"&&it[k].n!==1&&!isNaN(it[k].n)?' start="'+it[k].n+'"':"")+">"}
  out+="<li>"+it[k].t.split("\n").map(psInline).join("<br>")+(j>k+1?psList(it,k+1,j):"")+"</li>";k=j}
 close();return out}

/* ---- clipboard: plain Markdown + rendered HTML in one copy ---- */
function psCopy(text,html,done){var ok=false,h=function(e){e.clipboardData.setData("text/plain",text);e.clipboardData.setData("text/html",html);e.preventDefault();ok=true};
 document.addEventListener("copy",h,true);try{document.execCommand("copy")}catch(e){}document.removeEventListener("copy",h,true);
 if(ok){done();return}
 if(window.ClipboardItem&&navigator.clipboard&&navigator.clipboard.write)navigator.clipboard.write([new ClipboardItem({"text/plain":new Blob([text],{type:"text/plain"}),"text/html":new Blob([html],{type:"text/html"})})]).then(done,function(){navigator.clipboard.writeText(text).then(done,done)});
 else if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(text).then(done,done);else done()}

/* ---- files ---- */
function psSave(name,blob){var a=document.createElement("a"),u=URL.createObjectURL(blob);a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u)},1500)}
var PS_CRC=(function(){var t=[];for(var n=0;n<256;n++){var c=n;for(var k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}return t})();
function psCrc(b){var c=0xFFFFFFFF;for(var i=0;i<b.length;i++)c=PS_CRC[(c^b[i])&255]^(c>>>8);return(c^0xFFFFFFFF)>>>0}
function psZip(files){var enc=new TextEncoder(),parts=[],cen=[],off=0;
 function u16(v){return[v&255,(v>>>8)&255]}function u32(v){return[v&255,(v>>>8)&255,(v>>>16)&255,(v>>>24)&255]}
 files.forEach(function(f){var nm=enc.encode(f.name),data=enc.encode(f.text),crc=psCrc(data),
   common=[].concat(u16(20),u16(0x0800),u16(0),u16(0),u16(0x0021),u32(crc),u32(data.length),u32(data.length),u16(nm.length),u16(0));
  var loc=new Uint8Array([].concat(u32(0x04034b50),common));parts.push(loc,nm,data);
  cen.push(new Uint8Array([].concat(u32(0x02014b50),u16(20),common,u16(0),u16(0),u16(0),u32(0),u32(off))),nm);
  off+=loc.length+nm.length+data.length});
 var cs=cen.reduce(function(a,x){return a+x.length},0);
 return new Blob(parts.concat(cen,[new Uint8Array([].concat(u32(0x06054b50),u16(0),u16(0),u16(files.length),u16(files.length),u32(cs),u32(off),u16(0)))]),{type:"application/zip"})}
function psBase(s){s=String(s||"").replace(/[\u0000-\u001f\u007f/\\:*?"<>|]/g," ").replace(/\.{2,}/g,".").replace(/\s+/g," ").replace(/^[.\s]+|[.\s]+$/g,"");return Array.from(s).slice(0,120).join("")||"assistant"}
function psZipName(){var v=V[S.v]||{};return psBase([S.entity_en,v.name].filter(function(x){return String(x||"").trim()}).join(" "))+".zip"}

function sectionize(){var d=$("doc");d.classList.remove("sectioned");if(doc!=="bot")return;
 var hs=[].filter.call(d.querySelectorAll("h3"),function(h){return psKey(h)});if(hs.length<2)return;d.classList.add("sectioned");
 hs.forEach(function(h){psLift(d,h)});
 var parts={},lead=[],cur=null;[].slice.call(d.childNodes).forEach(function(n){
  if(n.nodeType===1&&n.tagName==="H3"&&psKey(n)){cur=psKey(n);parts[cur]=parts[cur]||[];return}
  (cur?parts[cur]:lead).push(n)});
 d.textContent="";
 var bar=document.createElement("div");bar.className="psec-bar";
 bar.innerHTML='<span>5 sections</span><button type="button" class="btn quiet psec-all" title="Download all five sections as Markdown files in one ZIP">'+ic("download")+'<span>Download all (.zip)</span></button>';
 d.appendChild(bar);psClean(lead).forEach(function(n){d.appendChild(n)});
 PSEC.forEach(function(p){var det=document.createElement("details"),sm=document.createElement("summary"),b=document.createElement("div"),has=!!parts[p[0]];
  det.className="psec";det.dataset.s=p[0];if(PSOPEN[p[0]]){det.open=true;det._init=true}
  sm.innerHTML='<span class="psec-t">'+esc(p[1])+'</span>'+ic("right","psec-chev")+(has?
   '<button type="button" class="psec-cp" data-cps="'+p[0]+'" aria-label="Copy '+esc(p[1])+'" title="Copy '+esc(p[1])+'">'+ic("copy")+'</button>'+
   '<button type="button" class="psec-dl" data-dls="'+p[0]+'" aria-label="Download '+esc(p[1])+' as Markdown" title="Download '+esc(psName(p[0]))+'">'+ic("download")+'</button>':'');
  b.className="psec-b";
  var body=has?psClean(parts[p[0]]):[];
  if(body.length)body.forEach(function(n){b.appendChild(n)});else b.innerHTML='<p class="psec-none">Not used in this bot.</p>';
  det.appendChild(sm);det.appendChild(b);d.appendChild(det)})}

$("doc").addEventListener("click",function(e){var b=e.target.closest(".psec-cp,.psec-dl,.psec-all");if(!b)return;e.preventDefault();e.stopPropagation();
 if(b.classList.contains("psec-all")){var n=psZipName();psSave(n,psZip(PSEC.map(function(p){return psFile(p[0])})));toast("Downloaded "+n,"check");return}
 if(b.classList.contains("psec-dl")){var f=psFile(b.dataset.dls);psSave(f.name,new Blob([f.text],{type:"text/markdown;charset=utf-8"}));toast("Downloaded "+f.name,"check");return}
 var p=psDef(b.dataset.cps),tx=psPlain(p[0]);
 psCopy(tx,psMd(tx),function(){b.innerHTML=ic("check");b.classList.add("ok");toast("Copied "+p[1],"check");clearTimeout(b._t);b._t=setTimeout(function(){b.innerHTML=ic("copy");b.classList.remove("ok")},1600)})},true);
$("doc").addEventListener("toggle",function(e){var t=e.target;if(!(t.classList&&t.classList.contains("psec")))return;
 if(t._init){t._init=false;if(t.open)return}PSOPEN[t.dataset.s]=t.open},true);
/* a setting that changes a part inside a closed card opens that card, so the change is seen */
function psRevealFlashes(){[].forEach.call($("doc").querySelectorAll("details.psec:not([open])"),function(det){
 if(det.querySelector(".flash,.flash-del")){det.open=true;PSOPEN[det.dataset.s]=true}})}
