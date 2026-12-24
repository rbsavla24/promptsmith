/* Translate: finds every Indian-language piece in a prompt, has it translated, checks each reply and puts it back in place.
   Only those pieces (and rules that name Hindi) are ever sent for change; everything else is copied from the original.
   No network here: a lane gets send(request, signal), so the same code runs in the tests. LEX = word lists (lexicon.js). */
var TR=(function(){
 var IND="\\u0900-\\u0963\\u0966-\\u0D7F",IN=new RegExp("["+IND+"]"),INW=new RegExp("["+IND+"\\u200c\\u200d]+","g");
 var TOKS="@(?:\\{\\{[^{}\\n]+\\}\\}|\\(\\([^()\\n]+\\)\\)|\\|\\|[^|\\n]+\\|\\|)";
 var NAMESH="[Hh]indi|HINDI|[Hh]inglish|HINGLISH|[Dd]evanagari|DEVANAGARI";
 /* everything that must come back untouched */
 var LOCK=[TOKS,"[\\u27E6\\u27E7]","https?:\\/\\/[^\\s)\""+IND+"]+","\\bwww\\.[^\\s)\""+IND+"]+","`[^`\\n"+IND+"]+`","\\[(?![^\\]\\n]*(?:"+NAMESH+"))[^\\]\\n"+IND+"\"]*\\]","\\{\\{[^{}\\n]+\\}\\}","<\\/?[a-zA-Z][^>\\n]*>","\\b[a-z]+(?:_[a-z0-9]+)+\\b","\\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\\b"].join("|");
 var LK=function(){return new RegExp(LOCK,"g")},TK=function(){return new RegExp(TOKS,"g")};
 /* name, label, first code point of the script, script name */
 var LANG={bn:["Bengali","BN",0x980,"Bengali script"],gu:["Gujarati","GU",0xA80,"Gujarati script"],kn:["Kannada","KN",0xC80,"Kannada script"],ml:["Malayalam","ML",0xD00,"Malayalam script"],mr:["Marathi","MR",0x900,"Devanagari script"],or:["Odia","OR",0xB00,"Odia script"],pa:["Punjabi","PA",0xA00,"Gurmukhi script"],ta:["Tamil","TA",0xB80,"Tamil script"],te:["Telugu","TE",0xC00,"Telugu script"],as:["Assamese","AS",0x980,"Assamese script"]};
 var FN={};"a an the and or but if then else when while is are was were be been am do does did not no never only to of for in on at by with from as it its this that these those they them their he she his her you your we our i my me will would can could should must may might has have had so than too very just any all each every one once per into about after before until unless without because which who whom what where why how here there also other same such more most less least up down out over again say says said ask asks tell use uses give go get let make keep".split(" ").forEach(function(w){FN[w]=1});
 function count(s,re){return (s.match(re)||[]).length}
 function bag(a){return a.slice().sort().join("\u0001")}
 function digits(s){return s.replace(/[\u0966-\u096F\u09E6-\u09EF\u0A66-\u0A6F\u0AE6-\u0AEF\u0B66-\u0B6F\u0BE6-\u0BEF\u0C66-\u0C6F\u0CE6-\u0CEF\u0D66-\u0D6F]/g,function(c){return String((c.charCodeAt(0)-0x966)%0x80%10)})}
 function lines(t){var o=[],re=/([^\r\n]*)(\r\n|\n|\r|$)/g,m;while((m=re.exec(t))){o.push({s:m[1],e:m[2]});if(!m[2])break}return o}

 /* ---------- words typed in the "wrong" letters ---------- */
 function norm(w){return w.toLowerCase().replace(/aa+/g,"a").replace(/ee+/g,"i").replace(/oo+/g,"u").replace(/w/g,"v").replace(/ph/g,"f").replace(/q/g,"k").replace(/(.)\1+/g,"$1").replace(/([aeiou])h$/,"$1")}
 var ST=new Map(),WK=new Map(),CODES=Object.keys(LEX.strong);
 CODES.forEach(function(c,i){var b=1<<i;LEX.strong[c].split(" ").forEach(function(w){if(w)ST.set(w,(ST.get(w)||0)|b)});LEX.weak[c].split(" ").forEach(function(w){if(w)WK.set(w,(WK.get(w)||0)|b)})});
 var ENG={},VOC={};LEX.english.split(" ").forEach(function(w){ENG[w]=VOC[w]=1});LEX.vocab.split(" ").forEach(function(w){VOC[w]=1});
 /* an English word, also with its usual endings, or one that only English could spell */
 function english(l){if(VOC[l]||ENG[l]||FN[l]||l.length<3)return true;if(/(tion|sion|ment|ness|ght|ck|ing|ed|ly|ous|ful|able|ible|ity|ize|ise|est|less|ship|ward|sh|ct|pt|ft|rk|nk|lt|x|ary|ory|ism|ist|ance|ence|ure|age|ive|ial|ual|ical|ify)s?$|^[^aeiouy]+$/.test(l))return true;
  return [["s",""],["es",""],["ed",""],["ed","e"],["d",""],["er",""],["er","e"],["ies","y"],["ers",""]].some(function(p){return l.length-p[0].length>1&&l.slice(-p[0].length)===p[0]&&VOC[l.slice(0,-p[0].length)+p[1]]})}
 /* S = certainly an Indian-language word, K = could also be English, F = an English joining word, U = small letters and no English word, X = any other */
 function kind(w){var l=w.toLowerCase(),n=norm(w);if(ST.has(n)&&!ENG[l])return /^[A-Z]{2,3}$/.test(w)&&!/^(HAI|KAR|HUN|KAL|KAB|JAB|DUN|DEN|LUN|AUR|KYA|PAR|NHI|HAA)$/.test(w)?"K":"S";if(WK.has(n)||ST.has(n))return FN[l]?"KF":"K";return FN[l]?"F":w===l&&!/['\u2019]/.test(w)&&!english(l)?"U":"X"}
 /* English words these languages borrow (payment, link, number): part of a line when they open it */
 var BOR={current:1,light:1,cut:1};Object.keys(LEX.loan).forEach(function(c){LEX.loan[c].split("|").forEach(function(p){BOR[p.split("=")[1].toLowerCase()]=1})});
 var WORD=new RegExp(LOCK+"|["+IND+"\\u200c\\u200d]+(?:['\\u2019-]["+IND+"]+)*|[A-Za-z]+(?:['\\u2019][A-Za-z]+)*|\\d+(?:[.,:]\\d+)*","g");
 function tokens(s){var o=[],m;WORD.lastIndex=0;while((m=WORD.exec(s))){var w=m[0],c=w.charCodeAt(0),k=c>=0x900&&c<=0xD7F?"N":/^[A-Za-z]+(?:['\u2019][A-Za-z]+)*$/.test(w)?kind(w):/^\d/.test(w)?"D":"L";o.push({a:m.index,z:m.index+w.length,w:w,k:k})}return o}
 function langOf(s){var v={},f=function(m,n){var w=0;CODES.forEach(function(c,i){if(m&1<<i)w++});w=Math.sqrt(w||1);CODES.forEach(function(c,i){if(m&1<<i)v[c]=(v[c]||0)+n/w})};(s.match(/[A-Za-z]+/g)||[]).forEach(function(w){var n=norm(w);if(kind(w)==="S")f(ST.get(n),3);else f(WK.get(n)||0,1)});
  return Object.keys(v).sort(function(a,b){return v[b]-v[a]||(a==="hi"?-1:b==="hi"?1:0)})[0]||""}
 /* stretches of an Indian language inside other text. Cut where English grammar starts or the sentence is laid out as a list. */
 function spans(s,quoted){var T=tokens(s),o=[],i=0,soft=/^[\s,\u0964?!.\u2026'\u2019-]*$/,n=T.length;
  function start(t,j){if(t.k==="N")return true;if(t.k==="U"||t.k==="K"){/* no sure word, but several in a row that no English line has */var u=0,m=j;for(;m<n&&/^[UK]$/.test(T[m].k)&&(m===j||/^\s*$/.test(s.slice(T[m-1].z,T[m].a)));m++)if(T[m].k==="U")u++;return u>=2&&m-j>=3||quoted&&u>=1&&m-j>=2}if(t.k!=="S")return false;if(quoted||!/^[A-Z]/.test(t.w)||t.w==="I")return true;/* a capital in an English sentence is usually a name */var a=T[j-1],b=T[j+1];return !!(a&&/[SN]/.test(a.k)||b&&/^(S|N|K)$/.test(b.k)||!a||/[.?!:]\s*$/.test(s.slice(a.z,t.a)))}
  while(i<n){if(!start(T[i],i)){i++;continue}var a=i,z=i,j=i+1,gap=0,ends=0;
   for(;j<n;j++){var t=T[j],sep=s.slice(T[j-1].z,t.a);if(!soft.test(sep))break;if(/[\u0964?!.]/.test(sep)&&!/[NS]/.test(t.k))break;
    if(t.k==="N"||t.k==="S"||t.k==="U"&&!gap&&T[a].k!=="N"){z=j;gap=0}else if(t.k==="K"||t.k==="KF"){if(!gap&&T[z].k!=="N"&&T[a].k!=="N"&&!(t.k==="KF"&&T[j+1]&&/^[FX]/.test(T[j+1].k)&&!/[,.?!]/.test(s.slice(t.z,T[j+1].a))))z=j;else if(++gap>(T[a].k==="N"?4:2))break}else if(t.k==="F"||!(T[a].k!=="N"&&t.k==="X"&&(BOR[t.w.toLowerCase()]||t.w.length===1))&&++gap>(T[a].k==="N"?4:2))break}
   while(a>0&&(/^[KU]$/.test(T[a-1].k)||T[a-1].k==="KF"&&T[a].k==="S"&&!(T[a-2]&&/^[FX]/.test(T[a-2].k)))&&T[a].k!=="N"&&/^[\s,]*$/.test(s.slice(T[a-1].z,T[a].a))&&!(o.length&&o[o.length-1][1]>T[a-1].a))a--;
   /* "Aap Neha se baat kar rahe hain": the word before a name */
   if(a>1&&T[a].k!=="N"&&T[a-1].k==="X"&&/^[A-Z]/.test(T[a-1].w)&&/^[SK]$/.test(T[a-2].k)&&/^\s+$/.test(s.slice(T[a-1].z,T[a].a))&&/^\s+$/.test(s.slice(T[a-2].z,T[a-1].a))&&!(o.length&&o[o.length-1][1]>T[a-2].a)&&!FN[T[a-2].w.toLowerCase()]&&!VOC[T[a-2].w.toLowerCase()])a-=2;
   /* "link dobara bhejo", "number 5 nahi": the borrowed word that opens the line belongs to it */
   if(T[a].k!=="N"){var b=a,lo=o.length?o[o.length-1][1]:0;while(b>0&&T[b-1].a>=lo&&/^\s*$/.test(s.slice(T[b-1].z,T[b].a))&&(/^[KUD]$/.test(T[b-1].k)||T[b-1].k==="KF"&&b>1&&/^[KU]$/.test(T[b-2].k)||T[b-1].k==="X"&&BOR[T[b-1].w.toLowerCase()]))b--;
    if(b<a&&(b===0||!/^\s*$/.test(s.slice(T[b-1].z,T[b].a))||/^(says?|said|saying|like|heard?)$/i.test(T[b-1].w)))a=b}
   var e=T[z].z,p=/^[\u0964?!.]+/.exec(s.slice(e));if(p&&T[z].k==="N")e+=p[0].length;o.push([T[a].a,e]);i=Math.max(z+1,i+1)}
  return o}
 /* is a whole quoted line in an Indian language? */
 function speech(q){var T=tokens(q),c={N:0,S:0,K:0,U:0,F:0,X:0,KF:0,D:0,L:0};T.forEach(function(t){c[t.k]++});var f=c.F+c.KF*.5,k=c.K+c.KF*.4;
  if(c.N)return !(f>=3&&f>c.N);if(T.length===1&&/^(ji|haa?n?|pais[ae]|rupa?ye)$/i.test(T[0].w))return true;if(T.length===1&&c.K)return !english(T[0].w.toLowerCase());if(!c.S&&!c.F&&!c.X&&c.K&&T.length<=3&&T.some(function(t){return t.k==="K"&&!english(t.w.toLowerCase())}))return true;if(!c.S)return !c.F&&!c.KF&&(c.U>=1&&c.U+k>=2&&c.X<=c.U||c.K>=3&&!c.X);return c.S+c.U+k*.5>=f&&c.S*3+c.U*2+k>=f+c.X*.5}

 /* Hindi in English letters that the word lists alone miss, because its words could be English ("main busy hoon", "paisa do"), or that they find only in part.
    2 = certainly Hindi as a whole, 1 = may be Hindi (the person decides), 0 = no. One word of English grammar means English. */
 var RH={};"a an and or but if then else when while are was were be been am does did not never of for on at by with from as it its this that these those they them their he she his her you your we our i my will would can could should must may might has have had than because which who whom what where why how there every each any says said saying don't doesn't isn't can't won't it's i'm".split(" ").forEach(function(w){RH[w]=1});
 var RPOST=/^(ka|ki|ke|ko|se|mein|mei|tak)$/,RCHAT=/^(kb|tk|kr|krna|krne|krdo|krke|kro|kroge|krunga|krungi|krenge|nhi|nhin|hoon|hun|hu|hai|hain|hoga|hogi|honge|tha|thi|raha|rahi|rahe|rha|rhi|rhe)$/,
  REND=/^(lein|dein|hoon|hun|hu|hai|hain|hoga|hogi|honge|tha|thi|nahi|nahin|nhi|jao|karo|kro|krdo|karna|krna|krunga|krungi|kroge|dena|lena|batao|bolo|raha|rahi|rahe|sakta|sakti|sakte)$|[a-z]{2}(unga|ungi|oonga|oongi|enge|iyega|iye|ein|ega|egi)$/,
  RVERB=/^(de|le|kar|kr|bhej|aa|ja|bata|rakh|chhod|rok|bol|sun|mat)$/,RHELP=/^(do|lo|dena|lena|jao|jana|jaana|dijiye|lijiye|dunga|dungi|doonga|doongi|diya|liya|karo|karna)$/,RMONEY=/^(pais[ae]|rupa?ye|rupay[ae]|rupya|kharcha|jankari|jaankari|samay|waqt|mauka|mohlat)$/,RGIVE=/^(do|lo|de|dena|lena)$/,
  RNUM=/^(ek|do|teen|char|chaar|paanch|panch|chhe|chhah|saat|aath|nau|das|bees|tees|pachas|pachaas|sau|dedh|dhai|adhai|aadha|sawa|saadhe)$/,RUNIT=/^(lakh|crore|hazaa?r|sau|minute|minat|din|mahin[ae]|hafte|hafta|baje|ghant[ae]|second|baar|saal|mahine)$/;
 /* festivals, schemes and other names, and a greeting: Indian words that do not make an English line Hindi. Blanked out, same length. */
 var RFEST=/\b(?:bhai (?:dooj|duj)|bhaiya dooj|raksha ?bandhan|karva? cha?uth|karwa cha?uth|chhath(?: puja)?|ganesh chaturthi|durga puja|(?:shubh |happy )?(?:diwali|deepavali|deepawali|holi|navratri|dussehra|onam|pongal|lohri|baisakhi)|akshaya tritiya|makar sankranti|ram navami|guru nanak jayanti|gandhi jayanti|eid(?: mubarak)?|jan dhan|kisan credit|mudra yojana|awas yojana)\b/gi,RGREET=/\b(?:namaste|namaskar|namaskaar|pranam|dhanyava+d|dhanyawa+d|shukriya)\b/gi,
  RSAY=/^(abhi|kal|aaj|nahi|nahin|haan?|ji|main|mai|mera|meri|mere|aap|aapka|aapki|aapke|kya|kaun|kab|kahan|kitna|kitne|hum|hamara|hamari|hamare|yeh|ye|woh|wo|theek|thik|hai|hain|bas|phir|agar|lekin|aur|baad|pehle|kyun|kaise|paisa|paise|sirf|ab|jab|tab|sab|toh?|bhi|mat|na|karo|bolo)$/i;
 var RJOIN=/^(agar|jab|aur|lekin|phir|pehle|bole)$/;
 function plainer(s){var x=function(m){return "X"+"x".repeat(m.length-1)};s=s.replace(RFEST,x).replace(RGREET,x);
  return s.replace(/\b[A-Z][a-z]+(?: [A-Z][a-z]+)+\b/g,function(m){return m.split(" ").some(function(w){return RSAY.test(w)})||m.split(" ").every(function(w){return kind(w)==="S"})&&!/[A-Za-z]/.test(s.replace(m,""))?m:x(m)})}
 function hindiIn(s){return tokens(plainer(s)).some(function(t){return t.k==="N"||t.k==="S"||t.k==="U"&&!/^x+$/i.test(t.w)||/^[a-z]/.test(t.w)&&(RPOST.test(t.w)||RCHAT.test(t.w)||RJOIN.test(t.w))||t.k==="K"&&!english(t.w.toLowerCase())})}
 /* an English line that only names or greets */
 function englishLine(u){if(IN.test(u))return false;if(/^\s*(?:hello|hi|namaste)\b[\s,]+(?:the\s+)?main\s+(?:desk|branch|office|counter|reception|gate|door|number|line|menu|team|road|street|bank|account|agent|manager|floor|building|centre|center)\W*$/i.test(u))return true;if(hindiIn(u))return false;
  return plainer(u)!==u&&(u.match(/\b[a-z]{2,}\b/g)||[]).some(function(w){return english(w)&&!/^(sir|madam|maam|hello|hi|please|ji|do|to|main)$/.test(w)&&!RGREET.test(w)&&!(RGREET.lastIndex=0)})||plainer(u)!==u&&/\b(?:Card|Payment|Account|Branch|Office|Bank|Scheme|Offer|Leave|Holiday|Loan|Sale)\b/.test(u)}
 function roman(s,alone){if(IN.test(s)||!/[a-z]{2}/i.test(s))return 0;var caps=!/[a-z]/.test(s.replace(LK()," ")),T=tokens(s.replace(/\b(?:out of (?:station|order|stock|town)|thank (?:you|u)|thanks for calling|by (?:mistake|chance|cash|card)|at least|on (?:call|time|hold|the way)|in advance|as per|and then|for example|have a (?:nice|good) day)\b/gi,function(x){return x.replace(/ /g,"x")})),n=T.length;if(n<2)return 0;
  var W=T.map(function(t,i){return t.k==="L"?"\u0001":t.k==="D"?"0":caps||!i||!/^[A-Z]/.test(t.w)?t.w.toLowerCase():"\u0002"+t.w}),near=function(i){return /^[\s-]+$/.test(s.slice(T[i-1].z,T[i].a))},sure=false,i,hard=0;
  if(s.length!==T.reduce(function(x,t){return Math.max(x,t.z)},0)+s.length-T[n-1].z)return 0;
  for(i=0;i<n;i++)if(RH[W[i].replace("\u2019","'")]&&!(/^(on|off)$/.test(W[i])&&/^(kar|kr)/.test(W[i+1]||"")))hard++;
  var word=function(w){return !!w&&!RPOST.test(w)&&!/^(the|to|is|in|us|me|no|per|dr|mr|mrs|ms)$/.test(w.replace("\u0002","").toLowerCase())},own=0;
  for(i=1;i<n;i++){if(!near(i))continue;var a=W[i-1],w=W[i];
   if(RPOST.test(w)&&word(a)&&(i<n-1?/^(ko|se|mein|mei|tak)$/.test(w)||near(i+1):!/^(ka|ki|ke)$/.test(w)))sure=true;
   if(RVERB.test(a)&&RHELP.test(w)&&!(a==="sun"||w===a)||RMONEY.test(a)&&RGIVE.test(w))sure=true;
   if(alone&&n<=4&&RNUM.test(a)&&RUNIT.test(w)&&(a!=="do"||alone===2))sure=true}
  var e=n-1;while(e>1&&/^(na|ji|sir|madam|please|pls|bhai|yaar|payment)$/.test(W[e]))e--;if(REND.test(W[e])&&!VOC[W[e]]&&!ENG[W[e]]&&!FN[W[e]])sure=true;var last=REND.test(W[e]);
  /* names and greetings count for nothing */
  var T0=tokens(plainer(s));T.forEach(function(t,j){if(T0.length===T.length&&T0[j].w!==t.w&&t.k==="S"){T[j]={a:t.a,z:t.z,w:t.w,k:"X"}}});
  if(!hard&&sure)return 2;
  W.forEach(function(w,j){if(RCHAT.test(w)||RJOIN.test(w)||RPOST.test(w)&&j&&W[j-1]!=="per"||T[j].k==="S"&&w[0]!=="\u0002")own++});
  /* English grammar words among the Hindi ones ("Never bolein ki loan waive ho jayega"): more Hindi than English, and never half of it in silence */
  if(hard)return sure&&own>=2&&own>=hard*2&&last?2:own>=hard&&(own>=3||own>=2&&last)?1:0;
  if(own>=2&&(alone||own*2>=n))return 1;
  if(alone&&n<=4){if(/^(do|de|lo)$/.test(W[n-1])&&near(n-1)&&(BOR[W[n-2].replace("\u0002","").toLowerCase()]||/^(link|payment|time|number|otp|receipt|discount|noc|emi|loan|cash|amount|address|offer)$/i.test(W[n-2].replace("\u0002","")))&&!RH[W[n-2]]&&!FN[W[n-2]]&&!/^(please|sorry|thanks|ok|okay)$/.test(W[n-2]))return 1;
   if(n===3&&/^(hello|hi|namaste|namaskar)$/i.test(T[0].w)&&T[1].w==="main"&&(/^[A-Z][a-z]/.test(T[2].w)||!english(T[2].w)))return 1}
  return alone===2&&own&&n<=8?1:0}
 /* the parts already found, with whole Hindi lines in place of their pieces. A part: from, to, quoted, may be Hindi */
 function wholes(b,hide,qs,P){var line=function(a,z){return P.filter(function(p){return p[0]<a||p[1]>z||IN.test(b.slice(p[0],p[1]))})};
  qs.forEach(function(q){if(englishLine(b.slice(q[0]+1,q[1]-1)))P=line(q[0],q[1])});
  var add=function(a,z,al){var c=b.slice(a,z),l=/^[\s,\-]*/.exec(c)[0].length;a+=l;z-=/[\s,\-]*$/.exec(c.slice(l))[0].length;if(z<=a)return;if(englishLine(b.slice(a,z))){P=line(a,z);return}var In=P.filter(function(p){return p[0]<z&&p[1]>a});if(In.some(function(p){return p[0]<a||p[1]>z||p[0]===a&&p[1]===z}))return;
   if(/(?:^|[\s,])['\u2018]|['\u2019](?:[\s,]|$)/.test(b.slice(a,z)))return;var r=roman(b.slice(a,z),al);
   /* part of it was found and Hindi words are left over: the person decides about the whole */
   if(!r&&In.length&&!In.some(function(p){return IN.test(b.slice(p[0],p[1]))})){var o=b.slice(a,z);In.forEach(function(p){o=o.slice(0,p[0]-a)+", "+" ".repeat(p[1]-p[0]-2)+o.slice(p[1]-a)});if(o.length===z-a&&/[a-z]/.test(o)&&hindiIn(o.replace(/\b[A-Z][a-z]+/g,"X")))r=1}
   if(!r||r===1&&!al&&!In.length)return false;P=P.filter(function(p){return In.indexOf(p)<0});P.push([a,z,al===2?1:0,r===1]);return true};
  qs.forEach(function(q){add(q[0]+1,q[1]-1,2)});
  var h=hide.replace(LK(),function(x){return "\u0004".repeat(x.length)}),re=/(?:[^.?!:;()|\u0002\u2014\u2013\u2022*"\u201C\u201D\u2192\/=+<>#\[\]]|\.(?=\d))+/g,m;
  while((m=re.exec(h))){var x=m[0],all=!h.replace(x,"").replace(/[\s.?!]/g,"");if(add(m.index,m.index+x.length,all?1:0)===false){var y=/^[^]*\b(?:says?|said|saying|heard?|like)\s+(?=[a-z])/.exec(x);if(y&&roman(x.slice(y[0].length),2)===2)add(m.index+y[0].length,m.index+x.length,1)}}
  return P}

 /* English words typed in an Indian script */
 var LOAN={};Object.keys(LEX.loan).forEach(function(c){var m=LOAN[c]={};LEX.loan[c].split("|").forEach(function(p){p=p.split("=");m[nk(p[0])]=p[1]})});
 function nk(w){return w.normalize("NFC").replace(/[\u200c\u200d\u093c]/g,"").replace(/[\u0958-\u095F]/g,function(c){return c.normalize("NFD").replace(/\u093c/g,"")}).replace(/\u0901/g,"\u0902")}
 function scriptOf(w){var c=w.charCodeAt(0);return c<0x980?["hi","mr"]:c<0xA00?["bn","as"]:c<0xA80?["pa"]:c<0xB00?["gu"]:c<0xB80?["or"]:c<0xC00?["ta"]:c<0xC80?["te"]:c<0xD00?["kn"]:["ml"]}
 function loan(w){var r="";scriptOf(w).some(function(c){r=LOAN[c]&&LOAN[c][nk(w)]||"";return r});return r}
 function loans(s){var o={};(s.match(INW)||[]).forEach(function(w){var e=loan(w);if(e)o[w]=e});return o}

 /* ---------- reading ---------- */
 var HNAME=/\b(hindi|hinglish|devanagari)\b/i,HNAMEN=/\u0939\u093f(?:\u0902|\u0928\u094d)\u0926\u0940/;
 /* rules about grammar or wording need rethinking for the new language; "speak Hindi" only needs the new name */
 var GRAM=/\b(feminine|masculine|gender\w*|verbs?|grammar|pronouns?|honorific|devanagari|script|words?|spell\w*|sanskriti\w*|colloquial|shuddh|pure|literal\w*|gujarati|marathi|punjabi|bengali|tamil|telugu|kannada|malayalam|odia|assamese|urdu)\b/i,GEND=/\b(feminine|masculine)\b/i;
 function sentences(s){var P=s.match(/[^.?!\u0964]*(?:[.?!\u0964]+["')*]*(?=\s|$)|$|[.?!\u0964]+)\s*/g).filter(Boolean),o=[],c="";P.forEach(function(p){c+=p;if(count(c,/\*\*/g)%2===0&&count(c,/`/g)%2===0&&count(c,/"/g)%2===0&&count(c,/\(/g)===count(c,/\)/g)&&/\s$/.test(c)){o.push(c);c=""}});if(c)o.push(c);return o.join("")===s?o:[s]}
 var MARKS=["\uE000","\uE001"];
 /* a "जी" that stands by itself: what is it here? {a: where its piece starts, c: "" = a yes, else see FACTS.fixed} */
 var JIYES=/\b(?:yes|affirmative|confirm\w*|speaking)\b|\b(?:customer|caller|user|borrower|person|they|he|she)\b[^.]{0,30}\b(?:say|says|said|repl(?:y|ies|ied)|answers?|responds?)\b/i,JIPOL=/filler|open(?:er|ing)|acknowledg|leading|warmly|polite|rude|softener|\balone\b|\bturns?\b|\bopens\b/i,HAAN=/["\u201C]हाँ[.,]?["\u201D]/;
 function jiIn(b,a,z){var w=b.slice(a,z),p=b.slice(0,a),n=b.slice(z),R=function(c,x){return {a:x===undefined?a:x,c:c}};if(!/^जी,?[.\u0964?!]*$/.test(w))return null;
  var inq=count(p,/"/g)%2===1||/\u201C[^\u201D]*$/.test(p),q=/["\u201C]$/.test(p)&&/^["\u201D]/.test(n),m=/((?:\*\*|`)?@?\{\{[^{}\n]+\}\}(?:\*\*|`)?|(?<![\p{L}\p{M}])[A-Za-z]+) +$/u.exec(p),x=m&&m[1].toLowerCase();
  if(m&&(/\{/.test(x)||/^[A-Z][a-z]/.test(m[1])&&!VOC[x]&&!ENG[x]&&!FN[x]&&!BOR[x]))return R(/^\s*[,\u2014]/.test(n)&&/(?:^|["\u201C])$/.test(p.slice(0,-m[0].length))?"call":"after",a-m[0].length);
  if(/[?!]/.test(w))return null;if(inq&&!q)return m?R("tail",a-m[0].length):R("open");if(/,/.test(w))return R("open");
  var P=p.replace(/["\u201C]$/,""),N=n.replace(/^["\u201D]/,"");
  if(/name/i.test(b)&&(/\b(?:followed by|names? with|(?:use|say|speak) (?:the|their) name,?(?: (?:say|add|use|put))?) +$/i.test(P)||/^ is mandatory right after|^[^.\u0964"\u201C]{0,40}\b(?:after|follows?)\b[^.\u0964"\u201C]{0,20}\b(?:it|names?)\b/i.test(N)))return R("name");
  var S=p.split(/[.?!\u0964]\s+/).pop()+w+n.split(/[.?!\u0964](?:\s|$)/)[0];
  /* "हाँ" beside it makes a list of yes answers, but not in a list of words to open with */
  if(JIYES.test(S)||HAAN.test(S)&&!JIPOL.test(S)||/^(?:[^"]*:[*\s]*)?$/.test(P)&&!N.trim())return R("");
  return R(q&&!JIPOL.test(b)?"":"open")}
 /* files -> pieces with an address; the originals are kept whole */
 function read(files){var U={},order=[],seen={},doc=files.map(function(f){if(seen[f.name])throw Error("two files are named "+f.name);seen[f.name]=1;return {name:f.name,L:lines(f.text)}});
  function add(k,mode,raw,fi,li,p){if(!U[k]){U[k]={k:k,mode:mode,raw:raw,at:[],p:p};order.push(k)}U[k].at.push([fi,li]);return k}
  doc.forEach(function(d,fi){var sec="";d.L.forEach(function(l,li){var s=l.s;var hm=/^\s*#{1,6}\s+(.*)/.exec(s);if(hm)sec=hm[1];l.sec=sec;
   var bom=s.charCodeAt(0)===0xFEFF?s[0]:"",m=/^(\s*(?:>\s*)*(?:#{1,6}\s+|[-*+]\s+|\d+[.)]\s+)?)([^]*?)(\s*)$/.exec(s.slice(bom.length));l.pre=bom+m[1];l.body=m[2];l.post=m[3];
   var lab=/^(\**)(HI|HINDI|Hindi)(\**\s*:)/.exec(l.body);if(lab){l.lab=lab;l.body=l.body.slice(lab[0].length)}
   var b=l.body;if(/[\uE000\uE001]/.test(b))return;if(/^\**(EN|English|ENGLISH)\**\s*:/.test(b)&&!IN.test(b))return;
   var parts=[],qs=[],re=/"([^"\n]*)"|\u201C([^\u201C\u201D\n]*)\u201D/g,x,hide=b;if(count(b,/"/g)%2)re=/\u201C([^\u201C\u201D\n]*)\u201D/g;
   while((x=re.exec(b))){var t=x[0].slice(1,-1),a=x.index+1;qs.push([a-1,a+t.length+1]);var lead=/^\s*/.exec(t)[0].length,core=t.trim();if(!core)continue;
    if(speech(core))parts.push([a+lead,a+lead+core.length,1]);else spans(t,true).forEach(function(q){parts.push([a+q[0],a+q[1],1])})}
   qs.forEach(function(q){hide=hide.slice(0,q[0])+hide.slice(q[0],q[1]).replace(/[^]/g,"\u0002")+hide.slice(q[1])});
   spans(hide.replace(/\u0002+/g,function(z){return "("+" ".repeat(z.length-2)+")"}),false).forEach(function(q){parts.push([q[0],q[1],0])});
   parts=wholes(b,hide,qs,parts);
   parts.sort(function(p,q){return p[0]-q[0]});
   parts=parts.filter(function(p){var c=b.slice(p[0],p[1]),r=c.replace(LK()," ");return IN.test(r)||/[A-Za-z]/.test(r)});
   var o="",at=0;l.t=[];parts.forEach(function(p){if(p[0]<at)return;var j=jiIn(b,p[0],p[1]),c=j&&j.c||"";if(j&&j.a>=at)p[0]=j.a;var raw=b.slice(p[0],p[1]),key="T\u0001"+raw+(c?"\u0002"+c:"");l.t.push(add(key,"T",raw,fi,li,p[0]+l.pre.length+(l.lab?l.lab[0].length:0)));U[key].ctx=c;o+=b.slice(at,p[0])+MARKS[0]+(l.t.length-1)+MARKS[1];at=p[1]});o+=b.slice(at);
   parts.forEach(function(p){var u=U["T\u0001"+b.slice(p[0],p[1])];if(u)u.doubt=!!p[3]&&u.doubt!==false});
   /* o: the line with its pieces taken out. Rules in it that name Hindi become pieces of their own. */
   var S=sentences(o);l.o=S.map(function(x){var y=x.replace(LK()," ");if(!HNAME.test(y)&&!(GEND.test(y)&&(l.t.length||/\bform|verb|speak/i.test(y))))return [0,x];
    if(!GRAM.test(y))return [1,x];
    var c=x.trim(),w=x.match(/^\s*/)[0],e=x.slice(w.length+c.length),own=[],k="G\u0001"+c.replace(/\uE000(\d+)\uE001/g,function(_,i){return MARKS[0]+U[l.t[+i]].raw+MARKS[1]});c=c.replace(/\uE000(\d+)\uE001/g,function(_,i){own.push(l.t[+i]);return MARKS[0]+(own.length-1)+MARKS[1]});if(U[k]){U[k].at.push([fi,li])}else{U[k]={k:k,mode:"G",raw:c,at:[[fi,li]],sub:own.slice()};order.push(k)}return [2,k,w,e,own]});
   if(!l.t.length&&!l.lab&&l.o.every(function(x){return !x[0]}))l.o=null})});
  var R={doc:doc,U:U,order:order,files:files,names:[]};R.names=findNames(R);
  /* each name is a piece too, so that a spelling made here can be shown to the person */
  R.names.forEach(function(n){var u=U[order.filter(function(k){return U[k].raw.indexOf(n)>=0})[0]],k="N\u0001"+n;U[k]={k:k,mode:"N",raw:n,at:u.at.slice(0,1),p:u.p};order.push(k)});return R}
 /* the agent's and client's names, written in an Indian script: spelled once per language, then locked everywhere */
 function findNames(R){var N={},W="["+IND+"]+(?:[ .]["+IND+"]+){0,3}",add=function(x){x=x&&x.trim();if(x&&x.length>1&&!/^(आप|मैं|हम|ये|यह|वो|कौन|क्या|आपके|आपसे|मुझसे|उन|बाद|अभी)$/.test(x))N[x]=(N[x]||0)+1};
  R.order.forEach(function(k){if(R.U[k].mode!=="T")return;var s=R.U[k].raw,m;if((m=new RegExp("मैं ("+"["+IND+"]+"+"(?: ["+IND+"]+)?) बोल रह[ीा] हूँ(?:[,।]? ("+W+") (?:से|की तरफ))?").exec(s))){add(m[1]);add(m[2])}
   if((m=new RegExp("मैं (["+IND+"]+), ("+W+") से(?= *[\u0964.,?]|$)").exec(s))){add(m[1]);add(m[2])}if((m=new RegExp("मैं ("+W+") से (["+IND+"]+) बोल").exec(s))){add(m[1]);add(m[2])}if((m=new RegExp("मेरा नाम (["+IND+"]+)(?: ["+IND+"]+)? है").exec(s)))add(m[1])});
  /* "से" inside a longer catch means two parts were taken together */
  return Object.keys(N).filter(function(x){return !/(^| )(से|हूँ|है|में|और|जी|का|की|के|मेरा|मेरी|मेरे|उनका|उनकी|उनके|उसका|उसकी|उसके|इनका|इनकी|इसका|भाई|बहन|पति|पत्नी|बेटा|बेटी|पापा|मम्मी|दोस्त|यहाँ|वहाँ|घर|फिर|भी|तो|ही)( |$)/.test(x)}).sort(function(a,b){return b.length-a.length}).slice(0,6)}
 function esc(s){return s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")}
 function hint(x){var m=/^@\{\{\s*([^{}]+?)\s*\}\}$/.exec(x)||/^\{\{\s*([^{}]+?)\s*\}\}$/.exec(x);if(m)return m[1];if((m=/^@\|\|([^|]+)\|\|$/.exec(x)))return "tool "+m[1];if((m=/^@\(\(([^()]+)\)\)$/.exec(x)))return m[1];return /^https?:|^www/.test(x)?"link":"fixed"}
 /* text -> text with numbered markers, and what each marker stands for */
 function lock(u,names,pins,lang){var n=0,map=[],nm=(names||[]).filter(function(x){return pins&&pins[x]}),re=new RegExp(LOCK+"|\\uE000\\d+\\uE001"+(lang?"|"+FACTS.RUN:"")+(nm.length?"|(?<!["+IND+"])(?:"+nm.map(esc).join("|")+")(?!["+IND+"])":""),"g");
  return {t:u.raw.replace(re,function(x){if(lang&&/^[\u0900-\u0963]/.test(x)&&nm.indexOf(x)<0){var at=arguments[arguments.length-2],ph=FACTS.phone(x,u.raw.slice(0,at),u.raw.slice(at+x.length));if(!ph[1])return x;map.push({n:++n,x:ph[1],to:FACTS.run(ph[1],lang),h:"phone number in words"});return ph[0]+"\u27E6"+n+" phone number in words\u27E7"+ph[2]}var h=x[0]===MARKS[0]?"quote":nm.indexOf(x)>=0?"name":hint(x).replace(/[^\w .-]/g,"").slice(0,30);map.push({n:++n,x:x,to:h==="name"&&nm.indexOf(x)>=0?pins[x]:x,h:h});return "\u27E6"+n+" "+h+"\u27E7"}),map:map}}
 var MK=/\u27E6\s*([\d\u0966-\u0D6F]+)[^\u27E6\u27E7]*\u27E7/g;
 function unlock(t,map){var m={};map.forEach(function(x){m[x.n]=x.to});return t.trim().replace(MK,function(_,n){return m[+digits(n)]})}

 /* ---------- checking one reply; "" = good ---------- */
 var HF="है हैं हूँ नहीं दीजिए कीजिए लीजिए रही रहे मैं आपका आपकी आपके अभी क्या लेकिन और हाँ".split(" "),HSKIP={gu:"नहीं लेकिन हाँ",pa:"है हैं नहीं रही रहे मैं लेकिन और हाँ अभी",mr:"",bn:"",as:"",or:"",ta:"",te:"",kn:"",ml:""};
 var MRHI=new RegExp("(^|[\\s\"'(,])(है|हैं|हूँ|हूं|और|नहीं|नही|मैं|हम|आप|आपका|आपकी|आपके|आपको|आपसे|मुझे|मुझको|मेरा|मेरी|मेरे|मेरेको|हमें|हमारा|हमारी|हमारे|उनका|उनकी|उनके|उनको|इनका|उसका|उसकी|उसके|इसका|इसकी|इसके|इसको|इसे|उसे|कीजिए|दीजिए|लीजिए|दो|दे दें|कर दें|लो|करो|बताओ|भेजो|रही|रहा|रहे|था|थी|थे|यह|वह|वो|भी|से|को|के|में|लिए|हाँ|हां|अभी|क्या|कब|कहाँ|कैसे|क्यों|कितना|कितने|कितनी|कौन|गया|गयी|गई|गए|हुआ|हुई|हुए|सकता|सकती|सकते|चाहिए|बाद|सिर्फ|बहुत|कुछ|कोई|फिर|अगर|लेकिन|मगर|अच्छी|थोड़ा|ज़रूर|कल|परसों|पहले|तक|वाला|वाली|पाँच|पांच|छह|छः|नौ|दस|ग्यारह|बारह|तेरह|चौदह|पंद्रह|पन्द्रह|सोलह|सत्रह|अठारह|उन्नीस|बीस|इक्कीस|बाईस|तेईस|चौबीस|पच्चीस|छब्बीस|सत्ताईस|अट्ठाईस|उनतीस|पचास|पौने|बजे|दोपहर|शाम|सुबह|तुम|उससे|इससे|पूरा|पूरे|पूरी|यहाँ|वहाँ|जैसा|वजह|मुश्किल|हफ्ता|हफ्ते|अगले|पिछली|पिछले|पहली|पहला|इतना|बोलो|चलो|करना|आपने|मैंने|चुकी|लेकर|जल्दी|शायद|आया|आयी|आए|[\\u0900-\\u097F]*(?:[ूऊ][ँं]ग[ाी]|[ूऊ][ँं]|[ेए]ग[ाी]|[ेएो][ँं]ग[ेी]|[ोओ]गे|[िइ]ए|[िइ]ये|ता हूँ)|होगी|करोगी|दोगी)(?=$|[\\s\\u0964,.?!\")'])");
 /* Hindi forms that Punjabi (first test) and the others (second test) do not have */
 function HONLY(w,l){return /([ूऊ][ँं](ग[ाी])?|[ेएो][ँं]गे|[िइ]ए|[िइ]ये)$/.test(w)&&w.length>2||/^(मुझे|मुझको|हमें|आपको|उनको)$/.test(w)||l!=="pa"&&(/[ेए]ग[ाी]$/.test(w)||/^(है|हैं|मैं|मेरा|मेरी|मेरे|आपका|आपकी|आपके|रहा|रही|रहे|और|लेकिन|यह|वह|क्या|क्यों)$/.test(w))}
 function moved(w,base){return w.replace(/[\u0901-\u0963]/g,function(c){var x=c.charCodeAt(0)-0x900;if(base===0xB80)x={0x16:0x15,0x17:0x15,0x18:0x15,0x1B:0x1A,0x1D:0x1C,0x20:0x1F,0x21:0x1F,0x22:0x1F,0x25:0x24,0x26:0x24,0x27:0x24,0x2B:0x2A,0x2C:0x2A,0x2D:0x2A,0x36:0x38,0x01:0x28,0x02:0x28}[x]||x;return String.fromCharCode(base+x)})}
 var POLITE=/^(ok|okay|thank you|thanks|sorry|hello|hi|sure|please|sir|madam|bye|no problem|yes|no|cash|online|link|payment|branch|app|sms|whatsapp|upi|due date|amount|balance|account|emi|charges|interest|salary|customer care)([ ,!.?]+(so much|sir|madam))?[.!?]?$/i;
 function check(src,out,map,lang,mode,raw){
  if(typeof out!=="string"||!out.trim())return "empty";out=out.trim();if(/[\r\n]/.test(out))return "line break added";if(/[\uE000\uE001\uFFFD]/.test(out))return "damaged text";
  var ids=[],m;MK.lastIndex=0;while((m=MK.exec(out)))ids.push(+digits(m[1]));
  if(bag(ids.map(String))!==bag(map.map(function(x){return String(x.n)}))||count(out,/[\u27E6\u27E7]/g)!==map.length*2)return "variable or tool changed";
  var lb={},sw3=false;map.forEach(function(x){lb[x.n]=x.h});digits(out).replace(/\u27E6\s*(\d+)\s*([^\u27E6\u27E7]*?)\s*\u27E7/g,function(_,n,h){if(h&&h!==lb[n]&&map.some(function(x){return x.h===h}))sw3=true});if(sw3)return "variables swapped";
  /* a tool fires where it stands in the line, so it stays there */
  var tools=map.filter(function(x){return /^tool /.test(x.h)}),pos=function(s,n){var r=new RegExp("\\u27E6\\s*"+n+"\\b[^\\u27E6\\u27E7]*\\u27E7").exec(s),z=s.replace(MK,"").replace(/[^\p{L}\p{M}\d]/gu,"").length;return r?[s.slice(0,r.index).replace(MK,"").replace(/[^\p{L}\p{M}\d]/gu,"").length,z]:null};
  if(mode==="T"){var od=digits(out);for(var i=0;i<tools.length;i++){var p=pos(src,tools[i].n),q=pos(od,tools[i].n);if(!p||!q)return "variable or tool changed";if((p[0]===p[1])!==(q[0]===q[1])||(p[0]===0)!==(q[0]===0)||p[1]&&q[1]&&Math.abs(p[0]/p[1]-q[0]/q[1])>.35)return "tool moved"}}
  var b=out.replace(MK," "),s=src.replace(MK," ");
  if(LK().test(b))return "variable, tool or link added";if(/\b[\w-]+\.(com|in|co|org|net)\b/i.test(b)&&!/\b[\w-]+\.(com|in|co|org|net)\b/i.test(s))return "variable, tool or link added";
  if(bag(digits(b).match(/\d+/g)||[])!==bag(digits(s).match(/\d+/g)||[]))return FACTS.left(s,b)?"A number is written in digits":"number changed";
  var base=LANG[lang][2],N=b.match(new RegExp("["+IND+"]","g"))||[],bad=N.filter(function(c){var x=c.charCodeAt(0);return !(x>=base&&x<base+0x80)});
  if(bad.length)return bad.some(function(c){return c.charCodeAt(0)<0x980})?"Hindi left in":"wrong script";
  if(/[\u0400-\u08FF\u0D80-\u1FFF\u3040-\uD7FF]/.test(b))return "wrong script";
  if(lang==="as"&&/\u09B0/.test(b)||lang==="bn"&&/[\u09F0\u09F1]/.test(b))return "Bengali and Assamese mixed";
  if(count(b,/["\u201C\u201D]/g)!==count(s,/["\u201C\u201D]/g))return "quote marks changed";
  if(count(b,/\*\*/g)!==count(s,/\*\*/g)||count(b,/`/g)!==count(s,/`/g)||count(b,/\|/g)!==count(s,/\|/g)||count(b,/\n/g)||["*","\\","{","}","#"].some(function(c){return b.split(c).length!==s.split(c).length}))return "formatting changed";if(mode==="T"&&["[","]","<",">"].some(function(c){return b.split(c).length!==s.split(c).length}))return "placeholder lost";
  var HID=/[\u2028\u2029\u200B\u200E\u200F\u202A-\u202E\u2060-\u2069\uFEFF\u0000-\u0008\u000B-\u001F]/g;if(count(b,HID)>count(s,HID))return "damaged text";if(/^\s*(?:[-+>]\s|\d+[.)]\s)/.test(out)&&!/^\s*(?:[-+>]\s|\d+[.)]\s)/.test(src))return "formatting changed";
  var L=b.trim().length,Z=s.trim().length;
  if(mode==="G"){if(HNAME.test(b)&&lang!=="mr"||/\b(hindi|hinglish)\b/i.test(b))return "still names Hindi";
   var w=function(x){return (x.match(/[A-Za-z]{3,}/g)||[]).map(function(y){return y.toLowerCase()}).filter(function(y){return !/^(hindi|hinglish|devanagari)$/.test(y)})},a=w(s),z=w(b).slice(),hit=0;a.forEach(function(y){var j=z.indexOf(y);if(j>=0){hit++;z.splice(j,1)}});
   if(a.length>=4&&hit/a.length<(GEND.test(s)?a.length<14?.1:.4:.55)||Z>30&&(L<Z*.45||L>Z*2.2))return "English rule changed";
   if(["before","after","unless","until","without"].some(function(w){var r=new RegExp("\\b"+w+"\\b","gi");return count(s,r)!==count(b,r)}))return "English rule changed";
   if(!GEND.test(s)){var KEY=/\b(never|not|no|don't|always|only|before|after|must|without|unless|until|first|except)\b/gi,low=function(x){return bag((x.match(KEY)||[]).map(function(y){return y.toLowerCase()}))};if(low(s)!==low(b))return "English rule changed";if(["(",")","[","]"].some(function(c){return b.split(c).length!==s.split(c).length}))return "formatting changed"}
   if(/\b(never|not|no|don't)\b/i.test(s)&&!GEND.test(s)&&!/\b(never|not|no|don't)\b/i.test(b))return "English rule changed";return ""}
  var sw=s.replace(/[^\p{L}\p{M}\s]/gu," ").trim().split(/\s+/),src1=IN.test(s)||tokens(s).some(function(t){return t.k==="S"});
  if(mode==="T"&&!N.length&&!POLITE.test(b.trim())&&(roman(s,1)===2||b.trim()===s.trim()&&roman(s,2)))return "not translated";
  if(src1&&!N.length&&!((s.match(INW)||[]).length&&(s.match(INW)||[]).every(loan)&&!tokens(s).some(function(t){return t.k==="S"}))&&!(sw.length<=4&&POLITE.test(b.replace(/[\u0964]/g,".").trim())))return tokens(b).some(function(t){return t.k==="S"})?"left in English letters":"not translated";
  if(lang==="mr"){if(MRHI.test(b)||/[\u093C\u0958-\u095F]/.test(b.normalize("NFC")))return "Hindi left in";if(src1&&b.trim()===s.trim()&&sw.length>2&&!sw.every(function(w){return /^(एक|तीन|चार|सात|आठ|शून्य|लाख|हजार|रुपये)$/.test(w)}))return "not translated"}
  else{var X={};HF.forEach(function(h){if((" "+HSKIP[lang]+" ").indexOf(" "+h+" ")<0)X[moved(h,base)]=1});var bw=b.split(/[^\p{L}\p{M}]+/u).filter(Boolean),hh=bw.filter(function(y){return X[y]}).length;if(hh>=2&&hh/bw.length>.2)return "Hindi in "+LANG[lang][0]+" letters"}
  if(lang!=="mr"){var f5=function(x){return x.normalize("NFD").replace(/[\u093C\u0A3C\u09BC\u0B3C\u0CBC]/g,"").replace(/[\u094D\u0ACD\u0A4D\u09CD\u0B4D\u0BCD\u0C4D\u0CCD\u0D4D]/g,"").replace(/[\u0901\u0902\u0A01\u0A02\u0A70\u0A71\u0A81\u0A82\u0981\u0982\u0B01\u0B02\u0C01\u0C02\u0C82\u0D02]/g,"").replace(/[\u0B99\u0BA8\u0BA9\u0BAE]/g,lang==="ta"?"":"$&")},Y={};(s.match(/[\u0900-\u0963\u0970-\u097F]+/g)||[]).forEach(function(w){var q=f5(moved(w.normalize("NFD").replace(/\u093C/g,"").replace(/[\u0901\u0902]/g,""),base));if(q)Y[q]=HONLY(w,lang)?2:1});
   var nw=b.match(INW)||[],nh=nw.filter(function(w){return Y[f5(w)]}).length;if(nw.length>=3&&nh/nw.length>=.75&&nw.some(function(w){return Y[f5(w)]===2}))return "Hindi in "+LANG[lang][0]+" letters"}
  if(src1){var EF=/\b(I|do|have|the|is|are|will|my|you|your|and|of|for|can|with|not|to|me|it|be)\b/g;if(count(b,EF)-count(s,EF)>=3&&count(b,EF)>N.length/4)return "not translated"}
  var had={};tokens(s).forEach(function(t){had[t.w.toLowerCase()]=1});if(N.length&&tokens(b).filter(function(t){return t.k==="S"&&!/^[A-Z]/.test(t.w)&&(!had[t.w.toLowerCase()]||!IN.test(s))}).length>=(IN.test(s)?2:1))return "left in English letters";
  if(HNAMEN.test(s)||/\bHindi\b/i.test(s)){if(/\bhindi\b/i.test(b))return "still names Hindi"}
  if(Z>20&&(L<Z*.4||L>Z*3.2)||Z>6&&L<Z*.25||Z<=20&&L>Z*4+20)return "length far off";
  if(/[\u0964?!.]["*)\s]*$/.test(src.trim())&&!/[\u0964?!.]["*)\s]*$/.test(out)&&Z>12)return "ending missing";
  var kw=["EMI","UPI","SMS","OTP","NACH","CIBIL","RBI","KYC","PAN","ATM","BBPS","NPA","PIN"].concat((s.match(/[^.?!\u0964"\s]\s+[A-Z][a-z]{2,}\b/g)||[]).map(function(x){return x.replace(/^[^]*\s/,"")}).filter(function(x){return kind(x)==="X"&&!/^(Hindi|Hinglish|Devanagari|English)$/.test(x)}));
  for(i=0;i<kw.length;i++){var re=new RegExp("\\b"+kw[i]+"(?![a-z])",/^[A-Z]+$/.test(kw[i])?"g":"gi");if(count(b,re)<count(s,re)&&count(s,re)&&!count(b,re))return "name or term changed"}
  return ""}
 /* English words the service wrote in the local script go back to English letters, when the original line has that word */
 /* "<name> जी" answered with "<name> yes": the title of the new language, or nothing. In these three the word for yes is also "is" or "am", so there it goes only where the source has no such verb after the name. */
 var ISYES=/^(as|mr|pa)$/;
 function noYes(t,src,l){var T=FACTS.SUF[l]||"",A=l==="ta"?"அவர்களே|அவர்கள்|அவங்களே|அவங்க":T,Y="(?:"+FACTS.YES[l]+")";
  return t.replace(new RegExp("(\u27E6[^\u27E6\u27E7]*\u27E7)(?:"+(A?" (?:"+A+")":"(?!)")+")?,? "+Y+"(?![\\p{L}\\p{M}-])"+(A?"(?: (?:"+A+")(?![\\p{L}\\p{M}]))?":"")+"(?=(\\s*(?:[?!.,\u0964\"\u2014]|$))?)","gu"),function(m,k,e,at,all){
   var a=src.indexOf(k),x=a<0?null:/^ *जी(?![\u0900-\u0963])\s*([^]*)$/.exec(src.slice(a+k.length)),n,call;if(!x)return m;n=x[1];call=/^[,.!\u0964\u2014]|^$/.test(n);
   if(ISYES.test(l)&&(!call&&/^\s*(?:,\s*(?:बरोबर|নহয়)|काय|ना|का|नं|न|জানো|ন|নে|নেকি|নাকি|নহয়নে|ਨਾ|ਕੀ)(?![\p{L}\p{M}])/u.test(all.slice(at+m.length))||/^(?:ही |भी |तो )?(?:है|हैं|हो|हूँ|हूं|था|थे|थी)(?![\u0900-\u0963])/.test(n)||e!==undefined&&!/^\s*,/.test(e)&&!/^[?!.,\u0964"\u2014]|^$/.test(n)))return m;
   return k+(T?" "+(l==="ta"&&!call?"அவர்கள்":T):"")})}
 function tidy(t,src,lang){
  /* what a service leaves behind: box signs, a stray letter at the end, Hindi "ji", "sir", digits for number words */
  if(!/[\u25A0-\u25FF]/.test(src))t=t.replace(/ *[\u25A0-\u25FF] */g," ").trim();if(!/\s[a-z]$/.test(src))t=t.replace(/([^\sA-Za-z]) +[a-z]$/,"$1");
  if(IN.test(src)&&!/[.\u0964?!\u2026]["*)\s]*$/.test(src))t=t.replace(/([^.])[.\u0964]$/,"$1");if(IN.test(src)){if("mr or".indexOf(lang)<0)t=FACTS.full(lang,t);t=t.replace(/\?{2,}/g,"?");
   /* polite "जी" at the start is not "yes" */
   var yes=/((?<![\u0900-\u0963])(?:हाँ|हां)(?![\u0900-\u0963])|\byes\b|\bhaan?\b|बिल्कुल|बिलकुल|^\s*जी,? (मैं )?(ही )?(बोल|बात कर) रह)/i.test(src);if(!yes)t=noYes(t,src,lang);
   if(!yes&&(src.trim().split(/\s+/).length>3||/^\s*जी,? +(बताइए|बताइये|कहिए|बोलिए|सुनिए|देखिए|ठीक|अच्छा|धन्यवाद|ज़रूर|नमस्ते)/.test(src)))t=t.replace(new RegExp("^(?:"+FACTS.YES[lang]+")(?![\\p{L}\\p{M}])[,.\u0964 ]*(?=\\S)","u"),"")}
  if(lang==="ta")t=t.replace(/(callee_name\s*\u27E7) ?(?:அவங்களே|அவர்கள்)(?=\s*[,\u2014])/g,"$1 அவர்களே").replace(/([\u0B80-\u0BFF]) அவர்களே(?=\s*[.!\u2014]|$)/g,"$1").replace(/(\u27E6\d+ name\u27E7|ஃ?[பஃ]ைனான்ஸ்)(?:-|\s)?(?:\s?அவர்)?கிட்ட இருந்து/g,"$1-ல இருந்து").replace(/பொன்னான நேர/g,"நேர").replace(/,\s*\?/g,"?").replace(/(ங்க){2,}(?![\u0B80-\u0BFF])/g,"ங்க");
  if(IN.test(src)){var drop=(FACTS.JI[lang]||"")+(/(\bsir\b|madam|सर|मैडम|साहब|यार|भाई|बहन)/i.test(src)||lang==="gu"&&/ભાઈ|બેન/.test(t)?"":"|"+FACTS.SIR[lang])+"";drop=drop.replace(/^\|/,"");if(drop){var t2=t.replace(new RegExp("(?<![\\p{L}\\p{M}-])(?:"+drop+")(?![\\p{L}\\p{M}-])(,)?","gu"),"").replace(/ +([,.?!\u0964])/g,"$1").replace(/^[ ,]+/,"").replace(/,\s*,/g,",").replace(/ {2,}/g," ").trim();if(/[\u0900-\u0D7F]/.test(t2.replace(/\u27E6[^\u27E7]*\u27E7/g,"")))t=t2}
   t=t.split(/(\u27E6[^\u27E6\u27E7]*\u27E7)/).map(function(p,i){return i%2?p:FACTS.words(p,src.replace(/\u27E6[^\u27E7]*\u27E7/g," "),lang)}).join("")}
  var S=" "+src.toLowerCase()+" ",E=loans(src),has=function(e){return new RegExp("[^a-z]"+esc(e)+"(?:s|es)?[^a-z]").test(S)||Object.keys(E).some(function(k){return E[k].toLowerCase()===e})},inM=t.split(/(\u27E6[^\u27E6\u27E7]*\u27E7)/);
  return inM.map(function(p,i){return i%2?p:p.replace(INW,function(w){if(scriptOf(w).indexOf(lang)<0)return w;var e=LOAN[lang]&&LOAN[lang][nk(w)];return e&&has(e.toLowerCase())?e:w})}).join("")}

 /* ---------- who says a line ---------- */
 /* say = the bot to the customer (the tone applies) | plain = the bot, where no tone applies | short = a word, a phrase, or something a customer says */
 var FEM=/(रही हूँ|रही हूं|ूँगी|ऊँगी|सकती हूँ|भेजती हूँ|देती हूँ|लेती हूँ|समझ गयी|समझ गई)/,POL=/(दीजिए|दीजिये|कीजिए|कीजिये|लीजिए|लीजिये|जाइए|जाइये|बताइए|बताइये|जिएगा|इएगा|शुभ हो|धन्यवाद|आपक|आपसे|आपने)/,CUS=/(ूँगा|ूंगा|ऊँगा|ऊंगा|रहा हूँ|सकता हूँ|मैंने|मेर[ाेी]|मुझे|मत कर|बताओ|भेजो|नहीं करना)/,
  STILL=/(उन्हें|उनसे|उन्हीं|जानते|बात कर रही हूँ\?|record हो|रिकॉर्ड|मृत्यु|loss|दुख|ख्याल|helpline|death|तबीयत|ICU|promotional|complaint|comfortable|अपना time|record में यह number|अकेले नहीं|उपलब्ध नहीं)/;
 function role(u){if(u.role)return u.role;var r=u.raw,x=r.replace(LK()," "),n=(x.match(/[\p{L}\p{M}\d]+/gu)||[]).length,tool=/@\|\|/.test(r),end=/@\|\|[^|]*end[^|]*\|\|/i.test(r),bot=FEM.test(x)||POL.test(x)||tool||/@\{\{/.test(r);
  return u.role=n<=2&&!tool||CUS.test(x)&&!FEM.test(x)&&!tool&&(n<10||!POL.test(x)&&n<20)||n<7&&!bot?"short":end||STILL.test(x)?"plain":n<4?"short":"say"}
 /* a request to pay, where Warm asks and Firm tells */
 var ASKS=/(कर दें|कर देंगे|कर दीजिए|कर दीजिएगा|कर दीजिये|करें|करेंगे|कर लें|कर लेते हैं|कर देते हैं|कर लीजिए|कर लीजिएगा|कर पाएंगे|कर पाएँगे|हो पाएगा|clear कर)/,ABOUT=/(payment|EMI|overdue|clear|link|outstanding|total_due|emi_amount|आज|अभी)/;
 function asks(s){return ASKS.test(s)&&ABOUT.test(s)&&!/(toll-free|nearest branch (जाइए|जाइये|visit|से contact)|tap|PIN|check कर|download|select|app से कर लेते)/.test(s)}
 var PAYS=/(payment|\bpay\b|EMI|कर द|कर ल|कर प|करें|करूँ|करना|किया|भर|जमा|due|clear|settle|amount|loan|पैसे|पैसा|balance|link|पेमेंट|भुगतान|हो पाए|हो गया|चुक)/i;
 function ends(t){return Math.max(1,count(t,/[.?!\u0964\u2026]+(?=["'\s)]|$)/g))}
 /* has the meaning moved? raw = the source line, v = the answer. "~" in front: worth another try, but not a reason to refuse */
 function sense(raw,v,l,r,tone){var F=FACTS,s=F.noPhone(raw).replace(LK()," "),b=v.replace(MK," ").replace(LK()," "),toned=r==="say"&&tone&&tone!=="same",ask=toned&&asks(raw),q=/\?/.test(s),o=/\?/.test(b),dash=count(s,/[\u2014\u2013]/g),Z=s.trim().length,L=b.trim().length;
  var turn=F.meaning(s,b,l),exact=F.exact(s,b,l);if(!IN.test(s))return turn&&turn[0]!=="~"?turn:exact||turn;
  if(o&&!q&&!(ask&&tone==="warm")&&!/(^|\s)(क्या|कब|कौन|कहाँ|कैसे|कितन[ाीे]|क्यों|किस|ना)(?=[\s,.\u0964]|$)/.test(s))return "statement became a question";
  if(q&&!o&&!(ask&&tone!=="warm"))return "question became a statement";
  if(r==="short"&&(L>Z*2.8+14||ends(b)>ends(s)+dash+count(s,/,/g)))return "more than the source says";
  if(r!=="short"&&ends(b)>ends(s)+1+dash+(toned?count(s,/,/g):0))return "more than the source says";
  if(/शुभ (हो|रहे)/.test(s)&&!F.DAY[l].test(b))return "closing words lost";
  if(/\bpay(ment)?\b/i.test(b)&&!PAYS.test(s))return "payment added";
  if(r!=="short"&&F.days(b,l).t&&!/(आज|today|इस दिन)/i.test(s))return "today added";
  if(/[\u0900-\u0D7F][a-z]{2,}/.test(b)&&!/[\u0900-\u0D7F][a-z]{2,}/.test(s))return "two scripts in one word";if(l==="ta"&&/கவனமா இருங்க/.test(b)&&/ध्यान/.test(s))return "keep in mind became be careful";
  if(F.LEGAL[l].test(F.flat(b))&&!F.SRC.law.test(F.hi(s))&&!F.SRC.police.test(F.hi(s)))return "a court case was added";if(turn&&turn[0]!=="~")return turn;
  if(F.GOT[l].test(b)&&!/(समझ|understand|पता|मालूम|जान)/i.test(s))return "I understand was added";if(l==="ta"&&/மா(ஃப்?|ப்)\s*(பண்ண|செய்)/.test(b))return "Hindi left in";
  if(exact&&exact[0]!=="~")return exact;
  if(!/(\bsir\b|madam|सर(?![\u0900-\u0963])|मैडम|साहब|भाई|बहन|यार)/i.test(s)&&(/\b(sir|madam|ma'am)\b/i.test(b)||new RegExp("(?<![\\p{L}\\p{M}])(?:"+F.SIR[l]+")","u").test(b)&&!(l==="gu"&&!/(^|\s)(ભાઈ|બેન|સર|સાહેબ|મેડમ)/.test(b))))return "sir or madam added";
  var av=(GUIDE.phrases[l]||{}).avoid||[],bare=function(t){return t.replace(/[^\p{L}\p{M}]/gu,"")};if(toned&&av.some(function(x){return x&&bare(b).indexOf(bare(x))>=0}))return "wording that is not allowed";
  if(ask&&tone==="warm"&&!o)return "~an order in a warm line";if(ask&&tone==="firm"&&!/(पाएगा|पाएंगे|पाएँगे|कब|किस)/.test(s)&&/\?["'\s]*$/.test(b.trim()))return "~a question in a firm line";
  if(r!=="short"&&parts(s,4)>parts(b,1))return "~part of the line is missing";
  return turn||exact}
 function parts(x,n){return x.split(/[.?!\u0964\u2014\u2026;]+/).filter(function(y){return (y.match(/[\p{L}\p{M}\d]+/gu)||[]).length>=n}).length}
 function whole(why,raw,v,l,r,tone,soft){if(why)return why;var w=sense(raw,v,l,r,tone);return w[0]==="~"?(soft?w.slice(1):""):w}

 /* ---------- pieces that need no service ---------- */
 /* rules about language: the name changes, and what does not exist in the new language is said the other way round */
 function rule(raw,l){var n=LANG[l][0],flat="mr gu pa".indexOf(l)<0,x=raw,same1="First-person "+n+" verbs are the same for every speaker";
  if(/Never a word from Gujarati, Marathi, Punjabi or any other language/.test(x))return 'Never a word from Hindi or any other Indian language - "kaise" is not '+n+'.';
  if(flat)x=x.replace(/^(\**)Feminine Hindi verbs always/,"$1"+same1).replace(/, female, feminine Hindi verbs always/,", female. "+same1).replace(/are female and use feminine verbs for YOURSELF/,"are female. "+same1).replace(/NEVER use gendered guesses like (.*?) or any feminine-\/masculine-marked assumption about the customer/,"NEVER assume whether the customer is a man or a woman; use forms that fit anyone, like $1").replace(/\(feminine, name not folded\)/,"(name not folded)").replace(/ \u00B7 masculine verbs/,"")
   .replace(/(ALL|EVERY) Hindi verb[^.]*?(?:is|are)? ?FEMININE, always/,same1).replace(/(Catch and correct|Correct) any masculine (?:self-)?form immediately( - the ear[^.]*)?/,"$1 any wrong verb form immediately").replace(/AND NOT EVERY FEMININE ENDING IS AN ERROR/,"THINGS HAVE NO GENDER EITHER").replace(/^Hindi agrees with the noun, so (.*?) are feminine because /,n+" has no gender for things: $1 are said the same way, whatever the thing is: ")
   .replace(/( and team) are\.$/,"$1.").replace(/THE NOUNS YOU USE MOST KEEP ONE GENDER ALL CALL/,"THE NOUNS YOU USE MOST HAVE NO GENDER").replace(/ are (masculine|feminine) - /g," are used as in ").replace(/For yourself, always feminine: /,"For yourself: ").replace(/For the customer, never assumed: /,"For the customer, whoever it is: ").replace(/Noun agreement is not about you: /,"About things: ").replace(/You always use feminine verbs for yourself/,same1);
  else x=x.replace(/^Hindi agrees with the noun, so (.*?) are feminine because /,n+" agrees with the noun, so $1 take the gender of the thing, not of the speaker: ").replace(/( and team) are\.$/,"$1.").replace(/ are (masculine|feminine) - /g," take their own "+n+" gender - ");
  if(flat&&GEND.test(x))return null;return rename(x,l)}
 /* the answer for a piece that has only one, or null */
 function auto(R,k,l,pins){var u=R.U[k];if(u.mode==="G")return rule(u.raw,l);var c=u.raw.trim(),e=/[.\u0964]$/.exec(c),b=e?c.slice(0,-1):c;if(pins[b])return pins[b]+(e?FACTS.full(l,e[0]):"");return FACTS.fixed(u.raw,l,u.ctx)}
 /* a name letter by letter: the last resort, and always shown to the person. Only letters that exist in the new script. */
 function spell(n,l){var S="ta te kn ml".indexOf(l)>=0,E="bn or as".indexOf(l)>=0,x=n.normalize("NFD"),two=function(a,b){return x=x.replace(a,b)};
  /* ड़ has a letter of its own in the north; vowels that only Hindi or English loans have */
  two(/([\u0921\u0922])\u093C/g,l==="pa"||E?"$1\uE010":"$1");two(/\u093C/g,"");two(/\u0901/g,"\u0902");two(/\u0960/g,"\u090B");two(/\u0944/g,"\u0943");two(/\u0946/g,"\u0947");two(/\u094A/g,"\u094B");two(/\u090E/g,"\u090F");two(/\u0912/g,"\u0913");
  if(S)two(/\u093E\u0907/g,"\u0948");if("mr gu".indexOf(l)<0){two(/\u0945/g,"\u0947");two(/\u090D/g,"\u090F");two(/\u0949/g,E?"":l==="ml"?"\u094B":"\u093E");two(/\u0911/g,E?"\u0905":l==="ml"?"\u0913":"\u0906")}
  if(l==="ta"||l==="pa"){two(/\u090B/g,"\u0930\u093F");two(/\u0943/g,l==="ta"?"\u093F\u0930\u0941":"\u094D\u0930\u093F")}if(l==="ta"){two(/श्र/g,"स्र");two(/श/g,"ष")}if(l==="pa")two(/ष/g,"श");if(E&&l!=="or")two(/ळ/g,"ल");
  /* the nasal dot becomes the nasal of the letter after it */
  if(l==="ta"||l==="ml"||E)two(/\u0902(?=([\u0915-\u0939]))/g,function(_,c){var i="कचटतप".split("").map(function(b){return c.charCodeAt(0)-b.charCodeAt(0)}).findIndex(function(d){return d>=0&&d<4});return (i<0?"न":"ङञणनम"[i])+"\u094D"});else if(S)two(/\u0902(?=[सशष])/g,"न\u094D");if(l==="ta")two(/\u0902/g,"\u092E\u094D");
  if(S)two(/([\u0915-\u092E\u0930-\u0939]|(?<!\u094D)य)(?=\s|$)/g,"$1\u094D");if(E&&l!=="or")two(/(^|\s)व/g,"$1ब");
  x=moved(x,LANG[l][2]);
  if(l==="ta")x=x.replace(/([\u0B80-\u0BFF])\u0BA8(?!\u0BCD\u0BA4)/g,"$1\u0BA9").replace(/(^|\s)\u0BB8(?!\u0BCD)/g,"$1\u0B9A");
  if(l==="ml")x=x.replace(/([\u0D28\u0D30\u0D32\u0D33\u0D23])\u0D4D(?=\s|$)|([\u0D28])\u0D4D(?=\u0D38)|(\u0D30)\u0D4D(?=[\u0D15-\u0D2E\u0D32-\u0D39])/g,function(_,a,b,c){return {"\u0D23":"\u0D7A","\u0D28":"\u0D7B","\u0D30":"\u0D7C","\u0D32":"\u0D7D","\u0D33":"\u0D7E"}[a||b||c]});
  if(E)x=x.replace(l==="or"?/([^\s\u0B4D])\u0B2F/g:/([^\s\u09CD])\u09AF/g,l==="or"?"$1\u0B5F":"$1\u09AF\u09BC").replace(/\uE010/g,l==="or"?"\u0B3C":"\u09BC");if(l==="pa")x=x.replace(/ਡ\uE010/g,"\u0A5C").replace(/ਢ\uE010/g,"\u0A5C\u0A4D\u0A39").replace(/([\u0A15-\u0A39\u0A5C\u0A3F\u0A41])\u0A02/g,"$1\u0A70");
  if(l==="as")x=x.replace(/\u09B0/g,"\u09F0").replace(/\u09B5/g,"\u09F1");if(l==="bn")x=x.replace(/\u09B5/g,"\u09AC");return x.replace(/\p{Cn}|\p{Co}/gu,"").normalize("NFC")}
 /* The sounds of a name, as its consonants. The same sound is written differently in each script, so some letters stand for more than one: the first is the usual one. */
 var MAY={"\uE010":["t","r"],"\uE011":["","k"],"\uE012":["p",""],"\uE013":["c","k",""],"\uE014":["kc","tc"],"\uE015":["r",""],"\uE016":["","k"],"\uE017":["c",""]};
 function prep(x,base,l){x=x.normalize("NFD").replace(/[\u200c\u200d]/g,"");
  if(base===0x900){x=x.replace(/[\u0921\u0922]\u093C/g,"\uE010").replace(/ज्ञ/g,"\uE017").replace(/\u0902ह/g,"\uE016").replace(/र्(?=स्ट)/g,"\uE015");if(l==="ta")x=x.replace(/ह/g,"\uE011").replace(/क्ष/g,"\uE014")}
  /* Malayalam: റ്റ and ന്റ are the English t; ഴ before s is an r */
  if(base===0xD00)x=x.replace(/റ്റ|ന്റ/g,"ട").replace(/ൻ്?റ/g,"\uE010").replace(/ഴ(?=്സ)/g,"ര");
  /* v and w: ওয়, ওয়া; রাও */
  if(base===0x980)x=x.replace(/ও\u09AF\u09BC/g,"\u09F1").replace(/([োুূউ])\u09AF\u09BC|([\u0980-\u09FF])ও/g,"$1$2\uE012").replace(/\u09CE/g,"ত");
  if(base===0xB00)x=x.replace(/\u0B71|ଓ\u0B5F/g,"\u0B35").replace(/([\u0B00-\u0B7F])ଓ/g,"$1\uE012");if(base===0xA00)x=x.replace(/([\u0A00-\u0A7F])ਓ/g,"$1\uE012").replace(/\u0A5C/g,"\uE010");
  if(base===0xB80)x=x.replace(/ட்ச/g,"\uE014");
  /* ज्ञ is said "gya" */
  if(base!==0x900){var L=function(){return [].map.call(arguments,function(i){return String.fromCharCode(base+i)}).join("")};x=x.split(L(0x1C,0x4D,0x1E)).join("\uE017").split(L(0x17,0x4D,0x2F)).join("\uE013");if(base===0xA00)x=x.replace(/ਗਿਆ/g,"\uE013\u0A3E")}
  if(base!==0x900)x=x.replace(base===0x980?/[\u09A1\u09A2]\u09BC/g:/[\u0B21\u0B22]\u0B3C/g,"\uE010");
  return x}
 function forms(x,base,l){x=prep(x,base,l);var o=[""],many=0;x.replace(/[\u0900-\u0D7F\uE010-\uE017]/g,function(c){var i=(c.charCodeAt(0)-base)&0x7F,m=MAY[c]||[base===0xD00&&i>=0x7C&&i<=0x7E?(i===0x7C?"r":"l"):i>=0x15&&i<=0x18?"k":i>=0x1A&&i<=0x1D?"c":i>=0x1F&&i<=0x22||i>=0x24&&i<=0x27?"t":i>=0x2A&&i<=0x2D||i===0x35||base===0x980&&i===0x71?"p":i===0x30||i===0x31||i===0x0B||i===0x43||base===0x980&&i===0x70?"r":i>=0x32&&i<=0x34?"l":i>=0x36&&i<=0x38?"c":""];
   if(m.length>1&&++many>7)m=[m[0]];o=[].concat.apply([],m.map(function(y){return o.map(function(z){return z+y})}));return c});return o.map(function(z){return z.replace(/(.)\1+/g,"$1")})}
 function sounds(x,base){return forms(x,base)[0]}
 /* The whole sound of a name, roughly: vowels in five groups, nasals, h and y too. Two spellings of one name are near each other here; two names with the same consonants (नेहा, मोहन) are not. */
 function loose(x,base,l){x=prep(x,base,l).normalize("NFC").replace(/[ .]/g,"");if(base===0xD00)x=x.replace(/[ൺൻ]/g,"ന്").replace(/ർ/g,"ര്").replace(/[ൽൾ]/g,"ല്");
  var o="",a=false,put=function(y,v){if(a)o+="a";o+=y;a=v},P={"\uE010":"R","\uE011":"h","\uE012":"v","\uE013":"j","\uE014":"kc","\uE016":"ng","\uE017":"j"};
  x.split("").forEach(function(c){if(c==="\uE015")return;if(P[c]){put(P[c],!/[\uE012\uE016]/.test(c));return}var i=(c.charCodeAt(0)-base)&0x7F,A=base===0x980;
   if(i===0x4D)a=false;else if(i>=0x3E&&i<=0x4C||i===0x57){a=false;o+=i===0x3E?"A":i<=0x40?"I":i<=0x42?"U":i<=0x44?"rI":i<=0x48?"E":"O"}
   else if(i>=0x15&&i<=0x39||A&&(i===0x70||i===0x71))put(A&&i===0x70||i===0x30||i===0x31?"r":A&&i===0x71||i===0x35?"v":i===0x19||i===0x1E||i===0x23||i===0x28||i===0x29?"n":i<=0x18?"k":i<=0x1D?"c":i<=0x27?"t":i<=0x2D?"p":i===0x2E?"m":i===0x2F?"y":i<=0x34?"l":i<=0x38?"c":"h",true);
   else if(i===1||i===2||base===0xA00&&i===0x70)put("n",false);
   else if(i>=0x05&&i<=0x14)put(i===5?"a":i===6?"A":i<=8?"I":i<=0x0A?"U":i===0x0B?"rI":i<=0x10?"E":"O",false)});
  if(a)o+="a";return o.replace(/(.)\1+/g,"$1")}
 var GONE={g:.1,a:.1,A:.35,I:.5,E:.5,U:.5,O:.5,y:.2,h:.4,v:.5,n:1,m:1},NEAR={aA:.15,aO:.3,aE:.4,aU:.5,aI:.6,AO:.4,AE:.5,AI:.9,AU:.9,IE:.35,Iy:.1,IU:.9,IO:1,EO:1,EU:1,Ey:.2,UO:.3,Uv:.2,Ov:.2,nm:.7,pv:.1,hk:.4,jk:1.2,jc:.9,jn:.4,gk:.01,gh:.01,Rr:.01,Rt:.01};
 function apart(a,b){var d=function(c){return GONE[c]||.8},n=function(x,y){return x===y?0:NEAR[x+y]||NEAR[y+x]||1.2},p=[0],i,j,q;for(j=1;j<=b.length;j++)p[j]=p[j-1]+d(b[j-1]);
  for(i=1;i<=a.length;i++){q=[p[0]+d(a[i-1])];for(j=1;j<=b.length;j++)q[j]=Math.min(p[j]+d(a[i-1]),q[j-1]+d(b[j-1]),p[j-1]+n(a[i-1],b[j-1]));p=q}
  /* a long "aa" at the end that only the answer has (सिंह, சினேகா) is another name */
  return (p[b.length]+(/A$/.test(b)&&!/A$/.test(a)?.7:0))/Math.max(1,a.replace(/a/g,"").length,b.replace(/a/g,"").length)}
 /* does a name in the new script still have the sounds of the old one? */
 function alike(n,v,l){var a=forms(n,0x900,l),b=LANG[l][2];return forms(v,b).some(function(y){return a.indexOf(y)>=0})&&apart(loose(n,0x900,l),loose(v,b))<=FAR}
 var FAR=.24;

 /* ---------- grouping ---------- */
 /* lines and rules go separately (o.mix: together); neighbours stay together, as few requests as the sizes allow */
 function groups(R,keys,o){var out=[],open={};keys.forEach(function(k){var u=R.U[k],m=u.mode==="G"?"G":role(u),g=open[m],n=u.raw.length*(o.x||1);
   if(!g||g.n+n>o.size||g.keys.length>=o.max){g=open[m]={n:0,keys:[]};out.push(g)}g.keys.push(k);g.n+=n});return out.map(function(g){return g.keys})}

 /* ---------- one service: as fast as the plan allows. The limit is learned from its own "too many" answers. ---------- */
 function Lane(o){this.o=o;this.wait={};this.live=0;this.conc=o.conc||20;this.hold=0;this.rpm=o.rpm||0;this.times=[];this.good=0;this.fails=0;this.sent=0;this.ord=[]}
 Lane.prototype.slot=function(l,run){var t=this;return new Promise(function(ok,no){(t.wait[l]=t.wait[l]||[]).push({ok:ok,no:no,run:run});if(t.ord.indexOf(l)<0)t.ord.push(l);t.pump()})};
 Lane.prototype.clear=function(run){var t=this;Object.keys(t.wait).forEach(function(l){var a=t.wait[l];t.wait[l]=a.filter(function(w){return w.run!==run});a.forEach(function(w){if(w.run===run)w.no(STOP)})})};
 Lane.prototype.pump=function(){var t=this,o=t.o;if(t.tick)return;for(;;){if(t.live>=t.conc)return;var l=t.ord.filter(function(x){return t.wait[x]&&t.wait[x].length})[0];if(l===undefined)return;
   var n=o.now();t.times=t.times.filter(function(x){return n-x<60000});if(t.rpm&&t.last429&&n-t.last429>90000){t.rpm=Math.ceil(t.rpm*1.15);t.last429=n}
   var w=Math.max(t.hold-n,t.rpm&&t.times.length>=t.rpm?60000-(n-t.times[t.times.length-t.rpm])+20:0);
   if(w>0){t.tick=true;o.sleep(w).then(function(){t.tick=false;t.pump()});return}
   t.ord.push(t.ord.splice(t.ord.indexOf(l),1)[0]);t.live++;t.times.push(n);t.sent++;t.wait[l].shift().ok()}};
 var STOP={stop:true};
 /* When a service counts as gone. QUIET: no answer at all (hanging, down, always busy) for this long. MORE: extra time when a small test line does get through, so that hung requests can be sent again.
    SPAN and FEW: it answers now and then, but fewer than FEW times in SPAN, with twice as many failures: at that pace a run would take hours. A slow service without failures is never stopped by this. */
 var QUIET=240000,MORE=90000,SPAN=1200000,FEW=10,HELLO="नमस्ते, आप कैसे हैं?";
 Lane.prototype.ask=async function(l,rq,run){var t=this;if(!t.open){var n=t.o.now();t.open=0;t.okAt=n;t.over=null;t.scoutOk=0;t.fly=[];if(!t.oks||n-t.seen>60000){t.oks=[];t.nos=[];t.from=n}t.halt=new Promise(function(r){t.end=r});t.watch()}t.open++;try{return await t.one(l,rq,run)}finally{t.open--;t.seen=t.o.now();if(!t.open&&t.scout)t.scout.abort()}};
 Lane.prototype.watch=async function(){var t=this,h=t.halt,was=t.o.now(),n,gap,late=function(a,d){return a.map(function(x){return x+d})};for(;;){await t.o.sleep(5000);if(!t.open||t.halt!==h)return;n=t.o.now();gap=n-was;was=n;
   /* The computer slept: that time does not count, and there is time to reconnect. A page in the background gets its timers only once a minute: that is not sleep. */
   if(gap>30000&&!(gap<70000&&typeof document!=="undefined"&&document.hidden)){t.okAt=Math.max(t.okAt+gap,n-QUIET+MORE);t.from+=gap;t.oks=late(t.oks,gap);t.nos=late(t.nos,gap);t.fly.forEach(function(f){f.at+=gap})}
   var old=function(x){return n-x<SPAN};t.oks=t.oks.filter(old);t.nos=t.nos.filter(old);t.look(n);
   if(!(n-t.okAt>=QUIET+(t.scoutOk>t.okAt?MORE:0)||n-t.from>=SPAN&&t.oks.length<FEW&&t.nos.length>2*t.oks.length))continue;
   t.over={fail:t.full?"limit":"down"};Object.keys(t.wait).forEach(function(l){t.wait[l].splice(0).forEach(function(w){w.no(t.over)})});t.end(t.over);return}};
 /* Requests hang and nothing comes back: one small test line at a time looks whether the service is there again. If so, requests that have waited far longer than others of their size took are sent again; the old ones are cancelled first. */
 Lane.prototype.look=async function(n){var t=this,o=t.o,f=t.fly.filter(function(x){return n-x.at>=30000})[0],h=t.halt,ab;if(t.scout||!f||n-t.okAt<Math.max(45000,1.5*Math.max.apply(null,[0].concat((t.took||[]).map(function(y){return y.ms})))))return;ab=t.scout=new AbortController();
   var r={status:0};try{r=await Promise.race([o.send({kind:"lines",role:"",lang:f.l,items:[{id:1,t:HELLO}]},ab.signal),o.sleep(20000).then(function(){return {status:0}}),h])}catch(e){}ab.abort();t.scout=null;if(t.halt!==h||t.over||!t.open||r.status!==200||r.refused||!parse(r.text))return;
   n=t.scoutOk=o.now();t.fly.slice().forEach(function(x){var like=(t.took||[]).filter(function(y){return y.size*2>=x.size}).map(function(y){return y.ms});if(like.length&&n-x.at>Math.max(45000,3*Math.max.apply(null,like)))x.again()})};
 /* one request until it is answered. Returns {items,cut} or {bad:why}; a stop or a dead key throws. */
 Lane.prototype.one=async function(l,rq,run){var t=this,o=t.o,tries=0,slow=0;for(;;){if(run.off)throw STOP;if(t.over)throw t.over;if(t.dead)throw {fail:t.dead};await t.slot(l,run);if(run.off||t.dead){t.live--;t.pump();throw run.off?STOP:{fail:t.dead}}var r,ab=new AbortController(),un=run.on(function(){ab.abort()}),over=false,AGAIN={status:0},me={l:l,at:o.now(),size:JSON.stringify(rq.items||"").length},back=new Promise(function(y){me.again=function(){y(AGAIN)}});t.fly.push(me);
   try{r=await Promise.race([o.send(rq,ab.signal),o.sleep(o.timeout||150000).then(function(){over=true;return {status:0}}),run.gone,t.halt,back])}catch(e){r={status:0}}if(over||r===AGAIN)ab.abort();un();t.live--;t.fly.splice(t.fly.indexOf(me),1);
   if(run.off||r===STOP){t.pump();throw STOP}
   if(t.over){ab.abort();throw t.over}
   if(r===AGAIN){t.pump();continue}
   if(r.status===200){(t.took=t.took||[]).push({size:me.size,ms:o.now()-me.at});if(t.took.length>40)t.took.shift();t.oks.push(o.now())}else if(!r.status||r.status===429||r.status>=500)t.nos.push(o.now());
   t.full=r.status===429;if(r.status===200||r.status>=400&&r.status<429)t.okAt=o.now();
   if(r.status===429){var n=o.now(),k=t.times.filter(function(x){return n-x<60000}).length;t.last429=n;t.hold=Math.max(t.hold,n+(r.after?r.after*1000:Math.min(20000,1500*Math.pow(2,slow))));slow++;t.busyFrom=t.busyFrom||n;if(k>=8)t.rpm=Math.max(8,Math.min(t.rpm||1e9,k-t.live));if(slow>4&&n-(t.low||-1e9)>30000){t.low=n;t.rpm=Math.max(2,Math.floor((t.rpm||20)*.6))}t.conc=Math.max(slow>4?1:3,Math.floor(t.conc*.8));t.pump();continue}
   if(r.status===401||r.status===403){t.pump();throw {fail:"key",msg:r.msg}}if(r.status===402){t.pump();throw {fail:"credit",msg:r.msg}}
   if(r.status===200){t.fails=0;t.busyFrom=0;t.good++;if(t.conc<(o.conc||20)&&t.good%4===0)t.conc++;t.pump();if(r.refused)return {bad:"refused"};var it=parse(r.text);return it||r.cut?{items:it||[],cut:r.cut}:{bad:"unreadable"}}
   if(r.status===400||r.status===404||r.status===413||r.status===422){t.pump();if(!t.good&&(t.odd=(t.odd||0)+1)>=3||r.status===404)throw {fail:"request",msg:r.msg};return {bad:"refused",msg:r.msg}}
   t.fails++;if(++tries>=6&&t.fails>=6){t.pump();throw {fail:"down"}}t.pump();if(tries>12)return {bad:"no answer"};await Promise.race([o.sleep(Math.min(20000,800*Math.pow(2,tries))),run.gone,t.halt])}};
 function parse(text){if(typeof text!=="string")return null;var a=text.indexOf("{"),e=text.lastIndexOf("}");if(a<0)return null;try{var j=JSON.parse(text.slice(a,e+1));return Array.isArray(j.items)?j.items:null}catch(x){var o=[],i=text.indexOf("[",a),d=0,st=-1,q=false;if(i<0)return null;for(;i<text.length;i++){var c=text[i];if(q){if(c==="\\")i++;else if(c==='"')q=false;continue}if(c==='"')q=true;else if(c==="{"){if(!d++)st=i}else if(c==="}"&&d&&!--d)try{o.push(JSON.parse(text.slice(st,i+1)))}catch(y){}}return o.length?o:null}}

 /* ---------- the job ----------
  o: lanes {sarvam, claude}, names(lang)->request part, onChange(lang). Each language walks: names, translate, Sarvam review, Claude review, final check. */
 function Job(R,langs,o){var t=this;t.R=R;t.o=o;t.langs=langs;t.state="idle";t.S={};langs.forEach(function(l){t.S[l]={stage:0,round:1,done:{},need:{},tries:{},pins:{},spelt:{},left:null,changed:{},must:{},pct:0,kept:{},was:{},auto:{}};
   R.order.forEach(function(k){if(same(R.U[k],l))t.S[l].done[k]=R.U[k].raw});
   /* the person says whether it is Hindi: Retry translates it, Keep as is leaves it */
   R.order.forEach(function(k){if(R.U[k].doubt&&!(k in t.S[l].done))t.S[l].need[k]={why:MAYBE,cur:null}})})}
 var MAYBE="Hindi in English letters? Check it";
 /* already in the language being made */
 function same(u,l){if(u.mode!=="T")return false;var x=u.raw.replace(LK()," "),N=x.match(new RegExp("["+IND+"]","g"));if(!N)return false;var b=LANG[l][2];if(l==="mr")return !MRHI.test(x)&&/(^|\s)(आहे|नाही|मी|तुम्ही|तुमच[ाीे]|आपण|होईल|आहेत)(?=$|[\s,.?!])/.test(x);if(l==="bn"&&/[\u09F0\u09F1]/.test(x)||l==="as"&&!/[\u09F0\u09F1]/.test(x))return false;return N.every(function(c){c=c.charCodeAt(0);return c>=b&&c<b+0x80})}
 /* a run can be stopped: its open requests are aborted and its waiting ones dropped */
 function Run(t){var cb=[],go,had=Object.keys(t.o.lanes).map(function(k){return t.o.lanes[k]}),run={off:false,on:function(f){cb.push(f);return function(){var i=cb.indexOf(f);if(i>=0)cb.splice(i,1)}}};run.gone=new Promise(function(r){go=r});run.stop=function(){if(run.off)return;run.off=true;go(STOP);cb.slice().forEach(function(f){f()});had.concat(Object.keys(t.o.lanes).map(function(k){return t.o.lanes[k]})).forEach(function(x){if(x)x.clear(run)})};return run}
 Job.prototype.run=async function(){var t=this;if(t.state==="running")return;var run=t.now=Run(t);
  t.state="running";t.why="";t.msg="";
  /* tries counted while a service was failing do not count against a line */
  t.langs.forEach(function(l){t.S[l].tries={};t.S[l].mute={}});Object.keys(t.o.lanes).forEach(function(k){if(t.o.lanes[k]){t.o.lanes[k].sick={};t.o.lanes[k].sure=undefined;t.o.lanes[k].oks=null}});
  /* two languages at a time with Sarvam: the next starts when one is through its translation and Sarvam review. Claude's review runs beside them.
     Those already begun go first, then the rest in order. */
  var Q=t.langs.filter(function(l){return !t.S[l].fin}).sort(function(a,b){return (t.S[b].on?1:0)-(t.S[a].on?1:0)}),one=function(l){t.S[l].on=true;t.o.onChange&&t.o.onChange(l);return new Promise(function(free){all.push(t.lang(l,run,free).catch(function(e){if(e===STOP||run.off)return;t.why=e.fail||"error";t.svc=e.svc||"sarvam";t.msg=e.msg||e.message||"";run.stop()}).then(free))})},all=[],next=async function(){while(Q.length&&!run.off)await one(Q.shift())},w=[];for(var i=0;i<(t.o.atOnce||2);i++)w.push(next());await Promise.all(w);await Promise.all(all);
  t.state=run.off?"stopped":"done";t.o.onChange&&t.o.onChange()};
 Job.prototype.stop=function(){(this.solo||[]).slice().forEach(function(r){r.stop()});if(this.now&&this.state==="running"){this.why="you";this.now.stop()}};
 Job.prototype.stages=function(){return this.o.lanes.claude?4:3};
 Job.prototype.left=function(l){var s=this.S[l];return this.R.order.filter(function(k){return !(k in s.done)&&!(k in s.need)})};
 Job.prototype.lang=async function(l,run,free){var t=this,s=t.S[l],R=t.R,N=R.order.length||1,say=function(){t.o.onChange&&t.o.onChange(l)};if(s.fin)return;if(s.stage>1)free&&free();
  if(s.stage===0){var nn=R.names.filter(function(n){return !s.pins[n]});if(nn.length){var got=await t.names(l,run,nn);Object.assign(s.pins,got.pins);Object.assign(s.spelt,got.spelt)}
   /* a name that was spelled here waits for the person, like any line that needs them */
   R.names.forEach(function(n){var k="N\u0001"+n;if(k in s.done||k in s.need)return;s.auto[k]=1;if(s.spelt[n]&&s.pins[n]!==n)s.need[k]={why:SPELT,cur:s.pins[n]};else s.done[k]=s.pins[n]});
   R.order.forEach(function(k){if(k in s.done||k in s.need)return;var a=auto(R,k,l,s.pins);if(a!==null){s.done[k]=a;s.auto[k]=1}});
   s.prog=function(){return 1-t.left(l).length/N};await Promise.all(groups(R,t.left(l),{size:2400,max:24}).map(function(g){return t.batch(l,g,run,say)}));s.stage=1;s.round=1;s.left=null;s.prog=null;say()}
  while(s.stage>0&&s.stage<t.stages()-1){var lane=s.stage===2?"claude":"sarvam";
   if(!s.left){s.left=R.order.filter(function(k){return k in s.done&&!s.kept[k]&&!s.auto[k]&&!same(R.U[k],l)});s.changed={};s.all=s.left.length||1}
   var again=[];s.prog=function(){return 1-s.left.length/s.all};
   /* Claude is the optional second reader: a key that is wrong, expired or out of credit skips its review (in every language), it never stops the job */
   var L=t.o.lanes[lane];await Promise.all(groups(R,s.left,{size:5000,max:30,x:2}).map(function(g){return t.review(l,g,run,lane,say).catch(function(e){if(lane!=="claude"||!e||e.fail!=="key"&&e.fail!=="credit")throw e;L.dead=s.skip=e.fail;say()})}));
   if(run.off)throw STOP;
   again=Object.keys(s.changed);
   if(!s.skip&&again.length&&s.round<3){s.round++;s.left=again;s.all=again.length;s.changed={};say();continue}
   Object.keys(s.must).forEach(function(k){if(k in s.done){s.need[k]={why:"The reviewers didn\u2019t agree on a natural phrase",cur:s.done[k]};delete s.done[k]}});s.must={};s.stage++;if(s.stage>1&&free)free();s.round=1;s.left=null;s.prog=null;say()}
  /* final check: every line once more, by the rules and by the second reader */
  if(s.stage===t.stages()-1){t.recheck(l).forEach(function(k){delete s.done[k[0]];s.need[k[0]]={why:k[1],cur:null}});s.stage=t.stages();s.fin=true;s.left=null;s.prog=null;say()}};
 Job.prototype.recheck=function(l){var t=this,s=t.S[l];return t.R.order.filter(function(k){return k in s.done&&!s.kept[k]&&!s.auto[k]&&!same(t.R.U[k],l)}).map(function(k){var u=t.R.U[k],x=lock(u,t.R.names,s.pins,l);return [k,u.mode==="G"?check(x.t,s.was[k],x.map,l,u.mode):whole(check(x.t,s.was[k],x.map,l,u.mode),u.raw,s.was[k],l,role(u),t.o.tone)]}).filter(function(x){return x[1]})};
 var SPELT="The name was spelled letter by letter. Check it";
 Job.prototype.names=async function(l,run,N){var t=this,pins={},spelt={},re=new RegExp("^["+String.fromCharCode(LANG[l][2])+"-"+String.fromCharCode(LANG[l][2]+0x7F)+" .\\u200c\\u200d]+$");
  for(var i=0;i<4&&N.length;i++){var r=await t.ask("sarvam",l,{kind:"names",lang:l,items:N.map(function(n,j){return {id:j+1,t:n}})},run);await t.judge("sarvam",l,"names",!!(r.items||[]).length,run,r.bad);(r.items||[]).forEach(function(x){var own=false,n=N[x&&x.id-1],v=x&&typeof x.t==="string"?x.t.trim().normalize("NFC"):"";/* a word that is right is kept, only the wrong one is written letter by letter */
    if(n&&v&&i>1){var a=n.split(" "),z=v.split(" ");if(a.length===z.length&&a.length>1)v=z.map(function(w,j){if(alike(a[j],w,l))return w;own=true;return spell(a[j],l)}).join(" ")}
    if(n&&v&&re.test(v)&&v.length<=n.length*2+6&&alike(n,v,l)&&!(l==="as"&&/\u09B0/.test(v))&&!(l==="bn"&&/[\u09F0\u09F1]/.test(v))){pins[n]=v;if(own)spelt[n]=1}});N=N.filter(function(n){return !pins[n]})}
  /* no good spelling came back: letter by letter */
  N.forEach(function(n){pins[n]=spell(n,l);spelt[n]=1});return {pins:pins,spelt:spelt}};
 /* another spelling of a name: every line that carries it follows */
 Job.prototype.setName=function(l,n,v){var s=this.S[l],R=this.R,old=s.pins[n],k="N\u0001"+n,re=new RegExp("(?<![\\p{L}\\p{M}])"+esc(old)+"(?!\\p{M})","gu"),swap=function(x){return x.replace(re,function(){return v})};s.pins[n]=v;s.done[k]=v;delete s.need[k];
  R.order.forEach(function(q){var u=R.U[q],a;if(u.mode==="N")return;if(q in s.done){if(s.kept[q])s.done[q]=swap(s.done[q]);else if(s.auto[q]){a=auto(R,q,l,s.pins);if(a!==null)s.done[q]=a}else if(q in s.was)s.done[q]=unlock(s.was[q],lock(u,R.names,s.pins,l).map)}else if(s.need[q]&&s.need[q].cur)s.need[q].cur=swap(s.need[q].cur)})};
 Job.prototype.ask=function(svc,l,rq,run){return this.o.lanes[svc].ask(l,rq,run).catch(function(e){if(e!==STOP&&e&&typeof e==="object")e.svc=svc;throw e})};
 /* A test line that works is no free pass. Per language: answers without one usable line add up, a usable answer takes 6 off. At 12, over enough different lines and once a test line has passed, the service is at fault and the job stops.
    fresh: the lines in the answer that have not failed by themselves yet, so a few hard lines asked again and again never get here. An answer cut off or declined for a longer list says nothing yet: it is halved first.
    A readable answer in which 8 or more new lines are all wrong counts 4. */
 Job.prototype.sick=function(L,svc,l,good,why,fresh,cut,run){var A=L.sick=L.sick||{},a=A[l]=A[l]||{n:0,all:{},odd:{},no:0};if(good){a.n=Math.max(0,a.n-6);if(!a.n)A[l]=null;return}
  if(!fresh.length||fresh.length>(cut?3:why==="refused"?6:1e9))return;a.n+=!why&&!cut&&fresh.length>7?4:1;fresh.forEach(function(k){a.all[k]=1;if(why!=="refused")a.odd[k]=1});if(why==="refused")a.no++;this.enough(L,svc,l,run)};
 Job.prototype.enough=function(L,svc,l,run){var a=L.sick&&L.sick[l],size=function(o){return Object.keys(o).length};if(!a)return;
  if(L.sure!==undefined&&!(run.probe&&run.probe[svc])&&a.n>=12&&(size(a.odd)>=12||size(a.all)>=25)){L.sick[l]=null;throw {fail:a.no>6?"request":"bad",svc:svc}}};
 /* Three answers in a row that cannot be used: the service gets one easy line. When that fails too, the fault is the service's and the job stops, before any line is given up; else the lines are hard ones. */
 Job.prototype.judge=async function(svc,l,kind,good,run,why,fresh,cut){var L=this.o.lanes[svc],now=L.o.now,b=LANG[l][2],hi=HELLO;this.sick(L,svc,l,good,why,fresh||[],cut,run);if(good){L.row=0;return}L.row=(L.row||0)+1;if(L.row<3||L.sure!==undefined&&now()-L.sure<30000)return;
  var t=this,rq=kind==="review"?{kind:"review",role:"",lang:l,items:[{id:1,s:hi,t:spell("नमस्ते",l)}]}:{kind:"lines",role:"",lang:l,items:[{id:1,t:hi}]},
   easy=async function(){for(var i=0;i<3;i++){var r=await t.ask(svc,l,rq,run);if(!r.bad&&!r.cut&&(kind==="review"||(r.items||[]).some(function(x){return x&&[].some.call(String(x.t||""),function(c){c=c.charCodeAt(0);return c>=b&&c<b+0x80})})))return ""}return r.bad||"bad"};
  run.probe=run.probe||{};var p=run.probe[svc]=run.probe[svc]||easy().finally(function(){delete run.probe[svc]}),w=await p;if(!w){L.row=0;L.sure=now();this.enough(L,svc,l,{});return}
  L.row=0;throw {fail:(why||w)==="refused"?"request":"bad",svc:svc}};
 function half(g){var h=Math.ceil(g.length/2);return [g.slice(0,h),g.slice(h)]}
 Job.prototype.batch=async function(l,g,run,say){var t=this,s=t.S[l],R=t.R,it=g.map(function(k,i){var x=lock(R.U[k],R.names,s.pins,l);return {id:i+1,k:k,t:x.t,map:x.map}}),mode=R.U[g[0]].mode,ro=mode==="G"?"":role(R.U[g[0]]),tone=t.o.tone;
  var r=await t.ask("sarvam",l,{kind:mode==="G"?"rules":"lines",role:ro,lang:l,items:it.map(function(x){var o={id:x.id,t:x.t},e=loans(x.t),us=mode==="G"?{}:FACTS.use(x.t.replace(MK," "),l);if(Object.keys(e).length)o.en=e;if(Object.keys(us).length)o.use=us;var f=s.tries[x.k];if(f&&f.why)o.fix=f.why;return o})},run);
  var again=[],by=Object.create(null);(r.items||[]).forEach(function(x){if(x&&typeof x==="object")(by[x.id]=by[x.id]||[]).push(x)});
  /* one answer given to two different long enough lines answers neither */
  var twin={},key=function(x){return String(x||"").replace(/[^\p{L}\p{M}\d]/gu,"")};it.forEach(function(x){var a=(by[x.id]||[])[0];if(a&&key(a.t).length>18){(twin[key(a.t)]=twin[key(a.t)]||{})[key(x.t.replace(/[यई]/g,"").replace(/ये/g,"ए"))]=1}});
  it.forEach(function(x){if(s.kept[x.k])return;var a=by[x.id]||[],why="",v;if(r.bad)why=r.bad;else if(!a.length)why="missing";else if(other(a[0].s,x,it))why="answer of another line";else if(a.some(function(y){return y.t!==a[0].t}))why="two answers";else{v=typeof a[0].t==="string"?tidy(a[0].t.normalize("NFC"),x.t,l):a[0].t;why=check(x.t,v,x.map,l,mode);if(mode!=="G"){why=whole(why,R.U[x.k].raw,v,l,ro,tone,!(s.tries[x.k]&&s.tries[x.k].n>1));if(!why&&Object.keys(twin[key(a[0].t)]||{}).length>1)why="same answer for two lines"}}
   x.why=why;x.v=v});
  await t.judge("sarvam",l,mode,it.some(function(x){return x.why===""}),run,r.bad||((r.items||[]).length?"":"empty"),g.filter(function(k){return !(s.tries[k]&&s.tries[k].n)}),r.cut);
  it.forEach(function(x){if(s.kept[x.k]||x.why===undefined)return;var why=x.why,v=x.v;
   if(!why){t.put(l,x.k,v,x.map);return}
   if(g.length>1&&(r.bad||why==="missing")&&!(s.tries[x.k]&&s.tries[x.k].miss>3)){var y=s.tries[x.k]=s.tries[x.k]||{n:0,miss:0};y.miss++;again.push(x.k);return}
   var f=s.tries[x.k]=s.tries[x.k]||{n:0,miss:0};f.n++;f.why=why;if(f.n>=4)s.need[x.k]={why:why,cur:cand(v,x.map,x.t)};else again.push(x.k)});
  say();if(!again.length)return;await Promise.all((r.cut||r.bad)&&again.length>1?half(again).map(function(h){return t.batch(l,h,run,say)}):groups(R,again,{size:2400,max:8}).map(function(h){return t.batch(l,h,run,say)}))};
 /* "s" repeats how the source line starts: an answer that belongs to another line gives itself away */
 function other(s,x,it){if(typeof s!=="string")return false;var f=function(t){return t.replace(/[^\p{L}\p{M}\d]/gu,"").toLowerCase()},h=f(s).slice(0,14);if(h.length<3||f(x.t).indexOf(h)===0)return false;return it.some(function(y){return y!==x&&f(y.t).indexOf(h)===0})}
 function cand(v,map,src){if(typeof v!=="string"||!v.trim()||/[\r\n]/.test(v)||count(v,/["\u201C\u201D]/g)!==count(src,/["\u201C\u201D]/g)||count(v,/\|/g)!==count(src,/\|/g)||LEAD.test(v)&&!LEAD.test(src))return null;var ids=(digits(v).match(/\u27E6\s*\d+/g)||[]).map(function(x){return x.replace(/\D/g,"")});if(LK().test(v.replace(MK," "))||/[\uE000\uE001]/.test(v))return null;return bag(ids)===bag(map.map(function(x){return String(x.n)}))?unlock(v,map):null}
 Job.prototype.put=function(l,k,v,map){var s=this.S[l];map.forEach(function(m){if(m.h==="name"&&s.pins[m.x])m.to=s.pins[m.x]});s.was[k]=v;s.done[k]=unlock(v,map);delete s.need[k]};
 Job.prototype.review=async function(l,g,run,lane,say){var t=this,s=t.S[l],R=t.R,it=g.map(function(k,i){var x=lock(R.U[k],R.names,s.pins,l);return {id:i+1,k:k,t:x.t,map:x.map}});
  var ro=R.U[g[0]].mode==="G"?"":role(R.U[g[0]]),r=await t.ask(lane,l,{kind:"review",role:ro,lang:l,items:it.map(function(x){return {id:x.id,s:x.t,t:s.was[x.k]}})},run);
  await t.judge(lane,l,"review",!r.bad&&!r.cut,run,r.bad,g.filter(function(k){return !(s.mute&&s.mute[k])}),r.cut);
  if((r.bad||r.cut)&&g.length>1){await Promise.all(half(g).map(function(h){return t.review(l,h,run,lane,say)}));return}
  if(r.bad||r.cut){var K0=g[0],nn=s.mute=s.mute||{};if((nn[K0]=(nn[K0]||0)+1)<3)return t.review(l,g,run,lane,say);nn[K0]=0;s.left=s.left.filter(function(k){return k!==K0});if(K0 in s.done){s.need[K0]={why:"The review gave no answer",cur:s.done[K0]};delete s.done[K0]}say();return}
  /* "no fault here" is not a fault */
  r.items=(r.items||[]).filter(function(y){return !(y&&/\bno (?:real )?(?:fault|error|change|issue)s?\b[^.]{0,30}\.?\s*$|\btranslation is (?:correct|accurate|fine)\b[^.]{0,20}\.?\s*$/i.test(String(y.why||"")))});
  if(!r.bad&&!r.cut){var hit=Object.create(null);(r.items||[]).forEach(function(y){if(y)hit[y.id]=1});it.forEach(function(x){if(!hit[x.id])delete s.must[x.k]})}
  (r.items||[]).forEach(function(y){var x=y&&it[y.id-1];if(!x||typeof y.t!=="string"||!(x.k in s.done)||s.kept[x.k])return;var v=tidy(y.t.trim().normalize("NFC"),x.t,l),why=check(x.t,v,x.map,l,R.U[x.k].mode);
   /* a correction may not add anything, nor undo the tone */
   if(ro){why=whole(why,R.U[x.k].raw,v,l,ro,t.o.tone);if(!why){var sf=sense(R.U[x.k].raw,v,l,ro,t.o.tone),wa=s.was[x.k];if(sf&&!sense(R.U[x.k].raw,wa,l,ro,t.o.tone))why=sf;else if(v.length<wa.length*.75&&wa.length>40)why="part of the line is missing";else if(v.length>wa.length*1.4+12&&v.length>x.t.length*1.3)why="more than the source says"}}
   if(why){if(y.must===true){s.must[x.k]=1;s.changed[x.k]=1}return}delete s.must[x.k];if(v===s.was[x.k])return;t.put(l,x.k,v,x.map);s.changed[x.k]=1});
  var d={};g.forEach(function(k){d[k]=1});s.left=s.left.filter(function(k){return !d[k]});say()};
 Job.prototype.pct=function(l){var s=this.S[l],n=this.stages();if(s.fin)return 100;var f=s.prog?s.prog():0;if(s.stage>0)f=(s.round-1+f)/3;return Math.min(99,Math.round((s.stage+f)/(n-.2)*100))};
 /* one line again, on the person's request; stop() ends it too. true = fixed. A dead key or a stop throws, and the line stays in the list. */
 Job.prototype.retry=async function(l,k){var t=this,s=t.S[l],o=s.need[k],run=Run(t);if(!o||o.busy)return k in s.done;t.solo=t.solo||[];t.solo.push(run);o.busy=true;s.tries[k]={n:2,miss:0,why:o.why};try{var u=t.R.U[k];if(u.mode==="N"){var got=await t.names(l,run,[u.raw]);if(!got.spelt[u.raw]&&!s.kept[k])t.setName(l,u.raw,got.pins[u.raw])}else await t.batch(l,[k],run,function(){})}catch(e){if(!(k in s.done))s.need[k]=o;throw e}finally{delete o.busy;t.solo.splice(t.solo.indexOf(run),1)}return k in s.done};
 /* a start like a heading, a list or a quote */
 var LEAD=/^\s*(#{1,6} |[-*+] |\d+[.)] |>)/;
 /* what the finished file could not hold: the download would be refused for it */
 Job.prototype.shape=function(k,T){var R=this.R,u=R.U[k],D={},f=function(x){return (LEAD.exec(x)||[""])[0]};if(count(T,/\|/g)!==count(u.raw,/\|/g))return "bar";if(u.mode==="N")return f(T)&&!f(u.raw)?"start":"";
  Object.keys(R.U).forEach(function(q){D[q]=R.U[q].raw});D[k]=T;return u.at.some(function(a){var l=R.doc[a[0]].L[a[1]],n=l.pre.length;return f(line(l,D).slice(n))!==f(l.s.slice(n))})?"start":""};
 /* what a person types: only the variables, tools and shape are checked, the wording is theirs */
 Job.prototype.fix=function(l,k,text){var u=this.R.U[k],T=String(text).trim(),a=u.raw.replace(/\uE000\d+\uE001/g,"").match(LK())||[];if(!T)return "empty";if(/[\r\n]/.test(T))return "line";
  if(bag(T.match(LK())||[])!==bag(a)||bag(T.match(/\uE000\d+\uE001/g)||[])!==bag(u.raw.match(/\uE000\d+\uE001/g)||[]))return "tokens";if(count(T,/"/g)!==count(u.raw,/"/g))return "quotes";
  var sh=this.shape(k,T);if(sh)return sh;
  if(u.mode==="N")this.setName(l,u.raw,T);var s=this.S[l];s.done[k]=T;s.kept[k]=1;delete s.need[k];return ""};
 Job.prototype.keep=function(l,k){var s=this.S[l],n=s.need[k];s.done[k]=n&&n.cur||this.R.U[k].raw;s.kept[k]=1;delete s.need[k]};
 Job.prototype.ready=function(l){return !!this.S[l].fin&&!Object.keys(this.S[l].need).length};

 /* ---------- writing: walk the original and swap in only the pieces ---------- */
 function rename(x,g){var n=LANG[g];return x.split(new RegExp("("+LOCK+")")).map(function(p,i){return i%2?p:p.replace(/\b(Hinglish|HINGLISH|hinglish)([ -](?:and|\+|\/|&)?[ ]?English)?\b/g,function(w,h){return h==="HINGLISH"?n[0].toUpperCase()+" MIXED WITH ENGLISH":n[0]+" mixed with English"}).replace(/\bHindi\b/g,n[0]).replace(/\bHINDI\b/g,n[0].toUpperCase()).replace(/\bhindi\b/g,n[0]).replace(/\bDevanagari(?: script)?\b/gi,n[3])}).join("")}
 function line(l,D,g){if(!l.o)return l.s;var put=function(x,t){return x.replace(/\uE000(\d+)\uE001/g,function(_,i){var k=t[+i];if(!(k in D))throw Error("missing piece");return D[k]})};
  return l.pre+(l.lab?(g?l.lab[1]+(l.lab[2]==="HI"?LANG[g][1]:l.lab[2]==="HINDI"?LANG[g][0].toUpperCase():LANG[g][0])+l.lab[3]:l.lab[0]):"")+l.o.map(function(x){if(x[0]===2){if(!(x[1] in D))throw Error("missing piece");return x[2]+put(D[x[1]],x[4])+x[3]}return put(x[0]===1&&g?rename(x[1],g):x[1],l.t)}).join("")+l.post}
 /* say "A" in place of "B": B must be the very words of the sentence it points at, so it is copied from there, and A is cut to the same clause */
 var CL=/\s*(?:[\u0964.?!,\u2026;]+|\u2014)\s*/;
 function core(m){var i=m.search(/\s*@\|\|[^|]+\|\|/);if(i<0)return null;var a=m.slice(0,i).split(CL),z=m.slice(i).replace(/^\s*@\|\|[^|]+\|\|/,"");return {t:a[a.length-1].trim(),next:(/^\s*([^\s.,?!\u0964\u2014\u2026]+)/.exec(z)||[])[1]||"",join:(/^\s*,?\s*[^\s.,?!\u0964\u2014\u2026]+/.exec(z)||[""])[0].replace(/^\s*,\s*/,", ").replace(/^\s+/," ")}}
 function cl(x){return x.split(CL).filter(function(y){return y.trim()})}
 function align(s,o){if(s.indexOf('" in place of "')<0)return o;var a=s.split('"'),b=o.split('"');if(a.length!==b.length)return o;
  for(var i=2;i<a.length-1;i+=2){if(a[i]!==" in place of ")continue;var j=i-3;while(j>0&&!/@\|\|[^|]+\|\|/.test(a[j]))j-=2;if(j<1)continue;var x=core(a[j]),y=core(b[j]);if(!x||!y||!x.t||!y.t)continue;
   var bare=function(t){return t.replace(/\s*@\|\|[^|]+\|\|/g,"").replace(/[\s.\u0964]+$/,"")};if(bare(b[j]).indexOf(bare(b[i+1]))>=0)continue;
   var B=cl(a[i+1]),A=cl(a[i-1]),T=cl(b[i-1]),n=B.indexOf(x.t);if(n>=0&&A.length===B.length&&T.length===A.length){b[i-1]=T[n].trim();b[i+1]=y.t}
   else if(n<0&&B.length===1&&x.next&&y.join&&B[0].trim()===x.t+" "+x.next){var w=(/,?\s*[^\s,]+$/.exec(b[i+1])||[""])[0];if(w&&b[i-1].slice(-w.length)===w)b[i-1]=b[i-1].slice(0,-w.length)+y.join;b[i+1]=y.t+y.join}}
  return b.join('"')}
 function join(R,D,g){var O={};Object.keys(R.U).forEach(function(k){O[k]=R.U[k].raw});return R.doc.map(function(d){return {name:d.name,text:d.L.map(function(l){var y=line(l,D,g);return (g&&y.indexOf('" in place of "')>=0?align(line(l,O),y):y)+l.e}).join("")}})}
 /* join copies the words after "in place of" out of the sentence they point at. When a person kept that sentence, its words are kept here too: only a quote that is, word for word, a part of a kept text goes, and the word join put at the end of both quotes */
 function own(y,K){var a=y.split('"'),flat=function(t){return t.replace(TK(),"").replace(/\s+/g," ").replace(/ ,/g,",").trim()},F=null;for(var i=2;i<a.length-1;i+=2){if(a[i]!==" in place of ")continue;F=F||K.map(flat);var b=flat(a[i+1]),w=/,?\s*[^\s,]+$/.exec(a[i+1]);if(!b||!F.some(function(k){return k.indexOf(b)>=0}))continue;if(w&&a[i-1].slice(-w[0].length)===w[0])a[i-1]=a[i-1].slice(0,-w[0].length);a[i+1]=""}return a.join('"')}
 /* second opinion on the finished files, written without join: what may differ, line by line */
 function audit(src,out,g,kept){var bad=[],K=(kept||[]).map(function(x){return String(x||"").replace(TK(),"")}).filter(function(x){return x.trim()}).sort(function(a,b){return b.length-a.length});if(src.length!==out.length)return ["file count"];src.forEach(function(f,i){var a=f.text.split("\n"),b=out[i].text.split("\n");if(f.name!==out[i].name)bad.push("name");if(a.length!==b.length){bad.push(f.name+" lines "+a.length+"/"+b.length);return}
   a.forEach(function(x,n){var y=b[n],at=f.name+":"+(n+1);if(x===y)return;if(!IN.test(x)&&!HNAME.test(x)&&!GEND.test(x)&&!/\bHI\b/.test(x)&&!tokens(x).some(function(t){return t.k==="S"})&&!read([{name:"x",text:x}]).order.length)bad.push(at+" English line changed");
    if(bag(x.match(TK())||[])!==bag(y.match(TK())||[]))bad.push(at+" variables");if(/^\s*/.exec(x)[0]!==/^\s*/.exec(y)[0]||/\s*$/.exec(x)[0]!==/\s*$/.exec(y)[0])bad.push(at+" spacing");
    var lead=/^\s*(#{1,6} |[-*+] |\d+[.)] |> ?)/,p=lead.exec(x),q=lead.exec(y);if((p&&p[0])!==(q&&q[0]))bad.push(at+" bullet or number");if(count(x,/\|/g)!==count(y,/\|/g))bad.push(at+" table");
    if(count(x,/"/g)!==count(y,/"/g))bad.push(at+" quotes");if(/[\uE000\uE001]/.test(y)||count(x,/[\u27E6\u27E7]/g)!==count(y,/[\u27E6\u27E7]/g))bad.push(at+" marker left");
    var z=own(y,K).replace(TK(),"");K.forEach(function(c){z=z.split(c).join("")});if(g&&g!=="mr"&&/[\u0900-\u0963\u0970-\u097F]/.test(z))bad.push(at+" Hindi left")})});return bad}
  /* rules about Hindi itself that turn wrong word for word: the title after a name, and "always X, never Y" where the new language says X and Y the same way. Changes English rule text only; lines stay lines. */
 var SUF=FACTS.SUF,ONEFORM=/^(ta|te|kn|ml|bn|as|or)$/;
 /* two Hindi words can become one word: a list of quoted words says each only once */
 var LIST=/"[^"]*"(?:(?:\s*[,\/]\s*|\s+)(?:(?:or|and)\s+)?"[^"]*")+/g;
 function once(l){return l.replace(LIST,function(m){var had={},o="";m.replace(/((?:\s*[,\/]\s*|\s+)(?:(?:or|and)\s+)?)?("[^"]*")/g,function(x,s,q){var w=q.slice(1,-1).replace(/[\s.,?!\u0964]+$/,"").trim();if(/[\u0900-\u0D7F]/.test(w)&&had[w])return "";had[w]=1;o+=(o?s||"":"")+q;return ""});return o})}
 function polish(t,g){return t.split("\n").map(function(l){
  l=l.replace(/^(#+ )Name & "[^"]*" Rule/,"$1Name Rule").replace(/Most turns use "[^"]*" alone\./,"Most turns go without the name.").replace(/WHEN you use the name, "[^"]*" is mandatory right after( it)?( \u2014 never the bare name)?\./,SUF[g]?'WHEN you use the name, "'+SUF[g]+'" is mandatory right after$1$2.':"WHEN you use the name, say it alone: no title or polite word after it.")
   .replace(/, "no title" comes immediately after it( - never the bare name)?/,", say it alone: no title or polite word after it").replace(/([Aa])lways followed by "?no title"?/g,"$1lways said alone, no title after it").replace(/"?no title"? always follows the name/i,"The name is always said alone").replace(/"no title"/g,"no title")
   .replace(/(Am I speaking with @?\{\{[^{}]*\}\}) [^"?]*\?/g,"$1?");
  l=l.replace(/(ALWAYS ((?:"[^"]*"(?:, )?)+)\.) NEVER ((?:"[^"]*"(?:, )?)+)\./g,function(m,head,yes,no){var Y=yes.match(/"[^"]*"/g),N=no.match(/"[^"]*"/g).filter(function(x){return Y.indexOf(x)<0});return ONEFORM.test(g)||!N.length?head:head+" NEVER "+N.join(", ")+"."});
  l=l.replace(/\(((?:"[^"]*" not "[^"]*"(?:, )?)+)\)/g,function(m,x){var P=x.match(/"[^"]*" not "[^"]*"/g),K=P.filter(function(y){var q=y.split('"');return q[1].trim()!==q[3].trim()});return K.length===P.length?m:K.length?"("+K.join(", ")+")":""}).replace(/Prefer common words \./,"Prefer common words.");
  l=once(l);return l.replace(/\(never ([^\s\/()]+)\/\1\)/g,"(never $1)")}).join("\n")}
 /* a divider needs a blank line above it, else it is an underlined heading and stays */
 function end(t){return t.replace(/(?:\r?\n[ \t]*\r?\n[ \t]*(?:-[ \t]*){3,}|\s)+$/,"")}
 /* "may be Hindi" is a question for the person, not a fault to tell the service about */
 var again0=Job.prototype.retry;Job.prototype.retry=function(l,k){var o=this.S[l].need[k];if(!o||o.why!==MAYBE)return again0.call(this,l,k);o.why="";var p=again0.call(this,l,k);o.why=MAYBE;return p};
 return {roman:roman,
  read:read,join:join,align:align,end:end,polish:polish,line:line,audit:audit,check:check,lock:lock,unlock:unlock,Lane:Lane,Job:Job,LANG:LANG,groups:groups,role:role,sense:sense,rule:rule,asks:asks,sounds:sounds,alike:alike,spell:spell,spans:spans,speech:speech,tokens:tokens,kind:kind,norm:norm,langOf:langOf,loans:loans,loan:loan,tidy:tidy,parse:parse,same:same,rename:rename,TK:TK,LK:LK,IN:IN,STOP:STOP}})();
