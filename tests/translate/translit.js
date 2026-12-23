/* Words typed in the "wrong" letters: Indian languages in English letters, English words in Indian letters.
   From the repo's top folder:  jsc tests/translate/translit.js [-- -v] [-- big-english-text.txt]
   (jsc = /System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc) */
var AR=typeof arguments!=="undefined"?[].slice.call(arguments):[],V=AR.indexOf("-v")>=0,CORP=AR.filter(function(x){return x[0]!=="-"})[0],D="app/translate/",bad=[],notes=[];
(0,eval)(readFile(D+"lexicon.js"));(0,eval)(readFile(D+"facts.js"));(0,eval)(readFile(D+"engine.js"));
function ok(c,m){if(!c)bad.push(m)}
var P=JSON.parse(readFile("tests/translate/translit_sentences.json"));
Object.keys(P).forEach(function(c){var d=JSON.parse(readFile(D+"data/"+c+".json")),q=0,r=0,l=0,pl=0,any=0;
 d.samples.forEach(function(s){ok(TR.speech(s),c+" sample missed: "+s)});
 d.plain.forEach(function(s){if(TR.speech(s)||TR.spans(s,false).length){pl++;notes.push(c+" English taken: "+s)}});
 P[c].forEach(function(s){if(TR.speech(s))q++;else notes.push(c+" quoted missed: "+s);if(TR.langOf(s)===c)l++;
  var x="If the customer says "+s+", then ask again.",y=TR.spans(x,false);if(y.length)any++;if(y.length===1&&y[0][0]===21&&y[0][1]===21+s.length)r++;else notes.push(c+" in a rule: "+s+" => "+y.map(function(z){return x.slice(z[0],z[1])}).join(" | "))});
 var n=P[c].length;print(c+": quoted "+q+"/"+n+", whole in a rule "+r+"/"+n+", noticed in a rule "+any+"/"+n+", language named right "+l+"/"+n+", trick English taken "+pl+"/"+d.plain.length);
 ok(q===n,c+" quoted "+q+"/"+n);ok(r>=n*.88,c+" rule "+r+"/"+n);ok(pl<=1,c+" English taken "+pl)});
["usko aur loan nahi chahiye","salary se pehle paise hote hi nahi","20 taarikh tak khatm ho jaata hai","nahi aaya"].forEach(function(s){var x="Listen for: "+s+" - then ask when.",y=TR.spans(x,false);ok(TR.speech(s)&&y.length===1&&x.slice(y[0][0],y[0][1])===s,"real case: "+s)});
["nahi","hoyni","thik ache","nohoi","heini","illa","ledu","alla","haanji","avunu","howdu","athe","LINK SAFE HAI","KAL KAR DUNGA"].forEach(function(s){ok(TR.speech(s),"short answer missed: "+s)});
["ok","yes","no","sure","Thank you","cash","payment done","Lok Adalat","two lakh rupees","Neha","Suraksha Finance","City Example Bank","Please pay today","I will call you back"].forEach(function(s){ok(!TR.speech(s),"English taken: "+s)});
["Mention the Lok Adalat only once.","Neha speaks for Suraksha Finance.","Say one lakh, never 100000.","Use the UPI app or the branch.","Wait for the reply, then pay the main amount."].forEach(function(s){ok(!TR.spans(s,false).length,"English taken: "+s)});
/* English words in Indian letters */
Object.keys(LEX.loan).forEach(function(c){LEX.loan[c].split("|").forEach(function(p){p=p.split("=");ok(TR.loan(p[0])===p[1],c+" loan "+p[0]+" "+TR.loan(p[0]))})});
[["ऑफ़िस","office"],["ऑफिस","office"],["पेमेन्ट","payment"],["పేమెంట్\u200c","payment"],["ಪೇಮೆಂಟ್\u200c","payment"],["ബാങ്ക്","bank"],["बँक","bank"],["बैंक","bank"],["পেমেণ্ট","payment"],["பேமெண்ட்","payment"]].forEach(function(p){ok(TR.loan(p[0])===p[1],"loan "+p[0])});
[["பேமெண்ட் பண்ணுங்க, லிங்க் வரும்","आज payment कर दीजिए","payment பண்ணுங்க, லிங்க் வரும்"],["பேமெண்ட் பண்ணுங்க","पेमेंट कर दीजिए","payment பண்ணுங்க"],["பேமெண்ட்டை ⟦1 பேமெண்ட்⟧","payment ⟦1 x⟧","பேமெண்ட்டை ⟦1 பேமெண்ட்⟧"]].forEach(function(p){ok(TR.tidy(p[0],p[1],"ta")===p[2],"tidy "+p[0]+" => "+TR.tidy(p[0],p[1],"ta"))});
if(CORP){var t=Date.now(),L=readFile(CORP).split("\n"),w=0,h=0;L.forEach(function(x){w+=x.split(/\s+/).length;var y=TR.spans(x,false);h+=y.length;y.forEach(function(z){notes.push("corpus: "+x.slice(z[0],z[1]))})});print("English text: "+w+" words, "+h+" wrong hits, "+(Date.now()-t)+" ms");ok(h<=w/10000,"too many wrong hits")}
if(V)print(notes.join("\n"));print(bad.length?"FAIL "+bad.length+"\n"+bad.join("\n"):"OK");
