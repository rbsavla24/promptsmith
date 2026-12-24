/* a small DOM for the paste tests: this shell has none. Follows the HTML parser where pasted text depends on it: <head> content stays out of <body>, <style> and <script> hold raw text, <![if ...]> is a comment, a <p> ends at the next block. */
var DOM=(function(){
 var VOID=/^(AREA|BASE|BR|COL|EMBED|HR|IMG|INPUT|LINK|META|PARAM|SOURCE|TRACK|WBR)$/,RAW=/^(STYLE|SCRIPT|TITLE|NOSCRIPT|IFRAME|TEXTAREA)$/,HEAD=/^(STYLE|SCRIPT|TITLE|META|LINK|BASE|NOSCRIPT|TEMPLATE)$/,BLOCK=/^(P|DIV|UL|OL|TABLE|H[1-6]|PRE|BLOCKQUOTE|HR|SECTION|ARTICLE)$/;
 var ENT={amp:'&',lt:'<',gt:'>',quot:'"',nbsp:'\u00a0',middot:'\u00b7',apos:"'"};
 function dec(s){return s.replace(/&(#x[0-9a-f]+|#\d+|\w+);/gi,function(m,e){return e[0]==='#'?String.fromCodePoint(/x/i.test(e[1])?parseInt(e.slice(2),16):+e.slice(1)):ENT[e]||m})}
 function esc(s){return s.replace(/&/g,'&amp;').replace(/\u00a0/g,'&nbsp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
 function N(type,name,doc){this.nodeType=type;this.nodeName=name;this.childNodes=[];this.parentNode=null;this.attributes=[];this.ownerDocument=doc;this.nodeValue=null}
 var P=N.prototype,get=function(k,f,s){Object.defineProperty(P,k,{get:f,set:s,configurable:true})};
 get('data',function(){return this.nodeValue},function(v){this.nodeValue=v});get('tagName',function(){return this.nodeName});get('localName',function(){return this.nodeName.toLowerCase()});
 get('firstChild',function(){return this.childNodes[0]||null});get('lastChild',function(){return this.childNodes[this.childNodes.length-1]||null});
 var sib=function(d){return function(){if(!this.parentNode)return null;var a=this.parentNode.childNodes;return a[a.indexOf(this)+d]||null}};get('nextSibling',sib(1));get('previousSibling',sib(-1));
 get('children',function(){return this.childNodes.filter(function(c){return c.nodeType===1})});get('lastElementChild',function(){var c=this.children;return c[c.length-1]||null});get('firstElementChild',function(){return this.children[0]||null});
 get('id',function(){return this.getAttribute('id')||''});get('className',function(){return this.getAttribute('class')||''});get('rows',function(){return this.nodeName==='TABLE'?this.getElementsByTagName('tr'):undefined});
 get('textContent',function(){return this.nodeType===3?this.nodeValue:this.nodeType===8?'':this.childNodes.map(function(c){return c.textContent}).join('')});
 function open(n){return '<'+n.localName+n.attributes.map(function(a){return ' '+a.name+'="'+a.value.replace(/&/g,'&amp;').replace(/"/g,'&quot;')+'"'}).join('')+'>'}
 get('outerHTML',function(){return this.nodeType===3?(this.parentNode&&RAW.test(this.parentNode.nodeName)?this.nodeValue:esc(this.nodeValue)):this.nodeType===8?'<!--'+this.nodeValue+'-->':open(this)+(VOID.test(this.nodeName)?'':this.innerHTML+'</'+this.localName+'>')});
 get('innerHTML',function(){return this.childNodes.map(function(c){return c.outerHTML}).join('')});
 P.hasAttribute=function(k){return this.attributes.some(function(a){return a.name===k})};P.getAttribute=function(k){var a=this.attributes.filter(function(a){return a.name===k})[0];return a?a.value:null};P.setAttribute=function(k,v){var a=this.attributes.filter(function(a){return a.name===k})[0];if(a)a.value=String(v);else this.attributes.push({name:k,value:String(v)})};
 P.removeChild=function(c){this.childNodes.splice(this.childNodes.indexOf(c),1);c.parentNode=null;return c};P.insertBefore=function(c,r){if(c.parentNode)c.parentNode.removeChild(c);this.childNodes.splice(r?this.childNodes.indexOf(r):this.childNodes.length,0,c);c.parentNode=this;return c};P.appendChild=function(c){return this.insertBefore(c,null)};
 P.cloneNode=function(deep){var n=new N(this.nodeType,this.nodeName,this.ownerDocument);n.nodeValue=this.nodeValue;n.attributes=this.attributes.map(function(a){return {name:a.name,value:a.value}});if(deep)this.childNodes.forEach(function(c){n.appendChild(c.cloneNode(true))});return n};
 P.getElementsByTagName=function(t){var o=[];(function w(n){n.childNodes.forEach(function(c){if(c.nodeType===1){if(c.localName===t)o.push(c);w(c)}})})(this);return o};
 function is(n,q){return q.split(',').some(function(s){var m=/^\s*([a-z0-9]*)((?:\[[a-z-]+\])*)\s*$/.exec(s);if(!m)throw Error('selector '+s);return (!m[1]||n.localName===m[1])&&(m[2].match(/[a-z-]+/g)||[]).every(function(a){return n.hasAttribute(a)})})}
 P.querySelectorAll=function(q){var o=[];(function w(n){n.childNodes.forEach(function(c){if(c.nodeType===1){if(is(c,q))o.push(c);w(c)}})})(this);return o};P.querySelector=function(q){return this.querySelectorAll(q)[0]||null};
 P.closest=function(q){for(var n=this;n&&n.nodeType===1;n=n.parentNode)if(is(n,q))return n;return null};
 function parse(h){var d=new N(9,'#document');d.createElement=function(t){return new N(1,t.toUpperCase(),d)};d.createTextNode=function(t){var n=new N(3,'#text',d);n.nodeValue=t;return n};
  d.head=d.createElement('head');d.body=d.createElement('body');d.appendChild(d.head);d.appendChild(d.body);d.getElementById=function(i){return d.body.querySelectorAll('[id]').filter(function(n){return n.id===i})[0]||null};
  var cur=d.body,inBody=false,i=0,add=function(n){(cur===d.body&&!inBody?d.head:cur).appendChild(n);return n};
  while(i<h.length){var r=h.slice(i),m;
   if((m=/^<!--([^]*?)(?:-->|$)/.exec(r))){var c=new N(8,'#comment',d);c.nodeValue=m[1];add(c);i+=m[0].length;continue}
   if((m=/^<!doctype[^>]*>/i.exec(r))){i+=m[0].length;continue}
   if((m=/^<([!?][^>]*)>/.exec(r))){var g=new N(8,'#comment',d);g.nodeValue=m[1];add(g);i+=m[0].length;continue}
   if((m=/^<\/([a-z][^\s>]*)[^>]*>/i.exec(r))){i+=m[0].length;var t=m[1].toUpperCase();if(/^(HTML|HEAD|BODY)$/.test(t))continue;for(var n=cur;n!==d.body;n=n.parentNode)if(n.nodeName===t){cur=n.parentNode;break}continue}
   if((m=/^<([a-z][^\s\/>]*)((?:\s+[^\s=>\/]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'>]+))?|\s|\/)*)>/i.exec(r))){i+=m[0].length;var T=m[1].toUpperCase();if(/^(HTML|HEAD)$/.test(T))continue;if(T==='BODY'){inBody=true;continue}if(!inBody&&!HEAD.test(T))inBody=true;
    if(BLOCK.test(T))for(var p=cur;p!==d.body;p=p.parentNode){if(p.nodeName==='P'){cur=p.parentNode;break}if(BLOCK.test(p.nodeName)||/^(LI|TD|TH)$/.test(p.nodeName))break}
    if(T==='LI')for(p=cur;p!==d.body&&!/^[UO]L$/.test(p.nodeName);p=p.parentNode)if(p.nodeName==='LI'){cur=p.parentNode;break}
    var e=add(d.createElement(T));m[2].replace(/([^\s=>\/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+)))?/g,function(_,k,a,b,c){e.setAttribute(k.toLowerCase(),dec(a!==undefined?a:b!==undefined?b:c||''))});
    if(RAW.test(T)){var z=h.slice(i).search(new RegExp('</'+T+'\\s*>','i')),x=h.slice(i,z<0?h.length:i+z);if(x)e.appendChild(d.createTextNode(x));i=z<0?h.length:i+z+h.slice(i+z).indexOf('>')+1}else if(!VOID.test(T))cur=e;continue}
   m=/^(?:<|[^<]+)[^<]*/.exec(r);i+=m[0].length;if(!inBody&&!m[0].trim())continue;inBody=true;add(d.createTextNode(dec(m[0])))}
  return d}
 function Parser(){}Parser.prototype.parseFromString=function(h){return parse(String(h))};return {Parser:Parser,parse:parse}})();
