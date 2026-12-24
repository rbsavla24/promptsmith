/* "जी" after a name, in a rule about the name, or before a sentence is never the word for yes; as an answer it still is */
load('lib.js');load('mock.js');var ALL=Object.keys(TR.LANG),TITLE={ta:'அவர்களே',te:'గారు',kn:'ಅವರು',pa:'ਜੀ'};
/* the whole way: read, translate with the pretend service, write */
async function go(lines,langs){var R=TR.read([{name:'a.md',text:lines.join('\n')}]),c=new Clock(),j=new TR.Job(R,langs,{lanes:{sarvam:lane(c,new Mock(c,{ms:10}))}}),o={};await j.run();langs.forEach(function(l){Object.keys(j.S[l].need).forEach(function(k){j.keep(l,k)});o[l]=TR.polish(TR.join(R,j.S[l].done,l)[0].text,l).split('\n')});return o}
var NAME=['**EN:** "@{{callee_name}} जी, your EMI was due on @{{due_date}}."','Confirm you are speaking with @{{customer_name}} जी before saying anything about the loan.','| @{{callee_name}} | Customer name (always followed by "जी"; used sparingly, not every turn) |','The customer: @{{customer_name}} - always followed by जी. Total due: @{{total_due}}.','When you do use the name, "जी" comes immediately after it - never the bare name.','Whenever you use the name, "जी" follows it.','Never thank them for confirming who they are. जी always follows the name.','You are gender-neutral: the name with जी, never sir.','WHEN you use the name, "जी" is mandatory right after — never the bare name.','Address the customer as "@{{customer_name}} जी" - never sir.','- Says they don\'t know @{{customer_name}} जी, or hangs up:','**EN:** "Ramesh जी, your EMI was due on the first and it is not paid."'],
 OPEN=['**EN:** "जी, last time you\'d said you\'d pay by @{{d}}."','Real fillers, varied: "जी", "अच्छा", "देखिए".','"जी" warmly but at most 1 in 3 turns leading.','A short acknowledgement of one or two words ("जी,", "अच्छा,").','जी has a job: answering a direct question politely, and the closes.','FIRM IS NOT RUDE: "जी" stays, the voice never rises.','Do not simply swap the name for जी on every turn.','**EN:** "Thank you जी."'],
 YES=['- Confirms clearly ("हाँ", "जी", "yes", "speaking") → STEP 2.','- Any plain yes ("जी", "yes") → STEP 2.','These all confirm identity: "जी", "yes", or their own name given as @{{customer_name}}.','If the customer says "जी", go to STEP 2.','**Customer:** जी','- "जी"','With or without "जी" or "हाँ", it is not a yes.'];
(async function(){var n=await go(NAME,ALL),o=await go(OPEN,ALL),y=await go(YES,ALL);
 ALL.forEach(function(l){var W=new RegExp('(?<![\\p{L}\\p{M}])(?:'+FACTS.YES[l]+')(?![\\p{L}\\p{M}])','u'),T=TITLE[l];
  n[l].forEach(function(x,i){ok(!W.test(x)&&!/""|जी/.test(l==='mr'?x.replace(/""/,'!!'):x),l+' name: '+NAME[i],x);if(T)ok(x.indexOf(T.slice(0,-1))>=0,l+' has its title: '+NAME[i],x);else ok(!/ ,| \.|"no title"/.test(x),l+' name alone: '+NAME[i],x)});
  ok(n[l][0]==='**EN:** "@{{callee_name}}'+(T?' '+T:'')+', your EMI was due on @{{due_date}}."',l+' spoken line',n[l][0]);if(!T)ok(/say it alone/.test(n[l][4])&&/no title follows it/.test(n[l][5])&&/name is always said alone/.test(n[l][6]),l+' rules say the name alone',n[l].slice(4,7));
  o[l].forEach(function(x,i){ok(!W.test(x)&&!/""/.test(x)&&(l==='mr'||!/जी/.test(x)),l+' opener: '+OPEN[i],x)});
  y[l].forEach(function(x,i){ok(W.test(x),l+' yes: '+YES[i],x)})});
 ok(n.ta[1].indexOf('அவர்கள் before')>0&&n.ta[10].indexOf('அவர்கள்,')>0,'Tamil: the calling form only when calling',n.ta[1]);
 /* every bot: no "<name> yes", and the lists of yes answers keep theirs */
 for(var i=0;i<IDS.length;i++){var R=TR.read(FIVE(BOT(IDS[i])));ALL.forEach(function(l){var D={};R.order.forEach(function(k){var u=R.U[k],a=u.mode==='T'?FACTS.fixed(u.raw,l,u.ctx):null;D[k]=a===null?u.raw:a});var w=FACTS.YES[l].split('|').pop(),t=TR.join(R,D,l).map(function(f){return TR.polish(f.text,l)}).join('\n');
  ok(!new RegExp('(?:\\}\\}|followed by|name with|use the name,|swap the name for) "?(?:'+FACTS.YES[l]+')(?![\\p{L}\\p{M}])|(?:'+FACTS.YES[l]+')"? (?:always )?follows|"(?:'+FACTS.YES[l]+'), last time','u').test(t),IDS[i]+' '+l+' name yes');if(!/^pdm|stabilize/.test(IDS[i]))ok(new RegExp('"(?:'+FACTS.YES[l]+')"','u').test(t),IDS[i]+' '+l+' keeps yes answers')})}
 /* what a service writes: yes after a name or before a request goes, a real yes stays */
 var t=function(s,x,l){return TR.tidy(x,s,l)};ok(t('⟦1 callee_name⟧ जी, आपकी EMI आज due है।','⟦1 callee_name⟧ ஆமா, உங்க EMI இன்னைக்கு due.','ta')==='⟦1 callee_name⟧ அவர்களே, உங்க EMI இன்னைக்கு due.','yes after a name (Tamil)');ok(t('⟦1 callee_name⟧ जी, आपकी EMI आज due है।','⟦1 callee_name⟧ হ্যাঁ, আপনার EMI আজ due।','bn')==='⟦1 callee_name⟧, আপনার EMI আজ due।','yes after a name (Bengali)');
 ok(t('जी, बताइए।','అవును, చెప్పండి.','te')==='చెప్పండి.','opener of a short line');ok(/^ஆமா/.test(t('जी, मैं बोल रहा हूँ।','ஆமா, நான்தான் பேசறேன்.','ta')),'yes, speaking');ok(/^ஆமா/.test(t('जी हाँ।','ஆமா.','ta')),'yes yes');
 /* the same in the middle of a line, with punctuation or without; कहाँ, यहाँ, वहाँ hold no yes; "is" and "am" stay */
 [['ta','धन्यवाद ⟦1 callee_name⟧ जी। आपकी EMI कल due है।','நன்றி ⟦1 callee_name⟧ ஆமா. உங்க EMI நாளைக்கு due.','நன்றி ⟦1 callee_name⟧ அவர்களே. உங்க EMI நாளைக்கு due.'],
 ['bn','धन्यवाद ⟦1 callee_name⟧ जी। आपकी EMI कल due है।','ধন্যবাদ ⟦1 callee_name⟧ হ্যাঁ। আপনার EMI আগামীকাল due।','ধন্যবাদ ⟦1 callee_name⟧। আপনার EMI আগামীকাল due।'],
 ['te','ठीक है ⟦1 callee_name⟧ जी। आपकी EMI कल due है।','సరే ⟦1 callee_name⟧ అవును. మీ EMI రేపు due.','సరే ⟦1 callee_name⟧ గారు. మీ EMI రేపు due.'],
 ['bn','क्या ⟦1 customer_name⟧ जी अभी available हैं?','⟦1 customer_name⟧ হ্যাঁ এখন available আছেন?','⟦1 customer_name⟧ এখন available আছেন?'],
 ['ta','क्या ⟦1 customer_name⟧ जी अभी available हैं?','⟦1 customer_name⟧ ஆமா இப்போ available-ஆ இருக்காங்களா?','⟦1 customer_name⟧ அவர்கள் இப்போ available-ஆ இருக்காங்களா?'],
 ['te','धन्यवाद ⟦1 n⟧ जी। आपकी EMI कल due है।','ధన్యవాదాలు ⟦1 n⟧ గారు అవును. మీ EMI రేపు due.','ధన్యవాదాలు ⟦1 n⟧ గారు. మీ EMI రేపు due.'],
 ['ta','जी, अटका कहाँ है, बताइए?','ஆமா, எங்க சிக்கிருக்கு, சொல்லுங்க?','எங்க சிக்கிருக்கு, சொல்லுங்க?'],
 ['bn','जी, वहाँ से हो जाएगा, ठीक है?','হ্যাঁ, ওখান থেকে হয়ে যাবে, ঠিক আছে?','ওখান থেকে হয়ে যাবে, ঠিক আছে?'],
 ['ta','⟦1 callee_name⟧ जी, link यहाँ से खुलेगा।','⟦1 callee_name⟧ ஆமா, link இங்கிருந்து திறக்கும்.','⟦1 callee_name⟧ அவர்களே, link இங்கிருந்து திறக்கும்.'],
 ['ta','जी, हाँ, मैं सुन रही हूँ।','ஆமா, நான் கேட்டுட்டு இருக்கேன்.','ஆமா, நான் கேட்டுட்டு இருக்கேன்.'],
 ['as','जी, क्या आप ही ⟦1 customer_name⟧ जी हैं?','আপুনিয়েই ⟦1 customer_name⟧ হয়?','আপুনিয়েই ⟦1 customer_name⟧ হয়?'],
 ['as','⟦1 n⟧ जी, क्या आप ही ⟦2 m⟧ जी हैं?','⟦1 n⟧ হয়, আপুনিয়েই ⟦2 m⟧ হয়?','⟦1 n⟧, আপুনিয়েই ⟦2 m⟧ হয়?'],
 ['as','धन्यवाद ⟦1 n⟧ जी। आपकी EMI कल due है।','ধন্যবাদ ⟦1 n⟧ হয়। আপোনাৰ EMI কাইলৈ due।','ধন্যবাদ ⟦1 n⟧। আপোনাৰ EMI কাইলৈ due।'],
 ['pa','मैं ⟦1 agent⟧ जी हूँ।','ਮੈਂ ⟦1 agent⟧ ਹਾਂ।','ਮੈਂ ⟦1 agent⟧ ਹਾਂ।'],['mr','आप ⟦1 n⟧ जी हो?','तुम्ही ⟦1 n⟧ हो?','तुम्ही ⟦1 n⟧ हो?'],
 ['mr','⟦1 n⟧ जी, आपकी EMI आज due है।','⟦1 n⟧ हो, तुमची EMI आज due आहे.','⟦1 n⟧, तुमची EMI आज due आहे.'],
 ['mr','क्या मैं ⟦1 n⟧ जी से बात कर रही हूँ?','तुम्ही ⟦1 n⟧ हो ना?','तुम्ही ⟦1 n⟧ हो ना?'],
 ['mr','क्या ⟦1 n⟧ जी बोल रहे हैं?','तुम्ही ⟦1 n⟧ हो का?','तुम्ही ⟦1 n⟧ हो का?'],
 ['as','क्या मैं ⟦1 n⟧ जी से बात कर रही हूँ?','আপুনি ⟦1 n⟧ হয় নে?','আপুনি ⟦1 n⟧ হয় নে?'],
 ['as','⟦1 n⟧ जी बोल रहे हैं?','⟦1 n⟧ হয় নেকি?','⟦1 n⟧ হয় নেকি?'],['mr','क्या मैं ⟦1 n⟧ जी से बात कर रही हूँ?','तुम्ही ⟦1 n⟧ हो काय?','तुम्ही ⟦1 n⟧ हो काय?'],['mr','क्या मैं ⟦1 n⟧ जी से बात कर रही हूँ?','तुम्ही ⟦1 n⟧ हो, बरोबर ना?','तुम्ही ⟦1 n⟧ हो, बरोबर ना?'],['as','क्या मैं ⟦1 n⟧ जी से बात कर रही हूँ?','আপুনি ⟦1 n⟧ হয় জানো?','আপুনি ⟦1 n⟧ হয় জানো?']].forEach(function(c){var x=t(c[1],c[2],c[0]);ok(x===c[3],c[0]+' '+c[1],x)});
 /* words to open with are no list of yes answers, even with "हाँ" among them */
 var list=function(s){var R=TR.read([{name:'a.md',text:s}]);return R.order.filter(function(k){return /^जी/.test(R.U[k].raw)}).map(function(k){return R.U[k].ctx||'yes'}).join()};
 var x=list('Rotate how ACKNOWLEDGE opens ("हाँ", "मैं समझ रही हूँ", "ये बात सही है", "अच्छा", "जी") and the feeling word');ok(x==='open','list of openers',x);x=list('- Confirms clearly ("हाँ", "जी", "yes") → STEP 2.');ok(x==='yes','list of answers',x);x=list('These count: "हाँ", "जी".');ok(x==='yes','हाँ beside it',x);
 var E=EN('npa_settlement'),P=E.presets.filter(function(p){return p.values.payment_structure==='two_shot'&&p.values.trigger_mode==='per_call'})[0],B=E.assemble(Object.assign({},E.defaults,P.values,{bank_name:BANK,bank_name_en:'Suraksha Finance',agent_name:AGENT})).bot,m=/^.*ACKNOWLEDGE opens.*$/m.exec(B);ok(m&&list(m[0]).split(',').indexOf('yes')<0,'the real settlement line',m&&list(m[0]));
 /* two Hindi words, one new word: once in a list */
 [['bn','Fillers: "আচ্ছা", "হাঁ জি", "আচ্ছা", "দেখুন".','Fillers: "আচ্ছা", "হাঁ জি", "দেখুন".'],['gu','("સારું,", "સારું,") or a one-line answer','("સારું,") or a one-line answer'],['or','"ହଁ" or "ହଁ", then','"ହଁ", then'],['bn','with or without "হ্যাঁ" or "হ্যাঁ" before it','with or without "হ্যাঁ" before it'],
 ['bn','| "আচ্ছা" | "আচ্ছা" |','| "আচ্ছা" | "আচ্ছা" |'],['bn','"আচ্ছা" → "আচ্ছা"','"আচ্ছা" → "আচ্ছা"'],['bn','"yes", "", ""','"yes", "", ""']].forEach(function(c){var x=TR.polish(c[1],c[0]);ok(x===c[2],'once in a list: '+c[1],x)});
 [['bn','আচ্ছা'],['gu','સારું'],['or','ଆଚ୍ଛା']].forEach(function(c){IDS.forEach(function(id){var R=TR.read(FIVE(BOT(id))),D={};R.order.forEach(function(k){var u=R.U[k],a=u.mode==='T'?FACTS.fixed(u.raw,c[0],u.ctx):null;D[k]=a===null?u.raw.replace(/^अच्छा(?=[,.]?$)/,c[1]):a});
  ok(!new RegExp('"'+c[1]+'[,.]?"(?:, | or )(?:"[^"]*",? )*(?:or )?"'+c[1]+'[,.]?"').test(TR.join(R,D,c[0]).map(function(f){return TR.polish(f.text,c[0])}).join('\n')),id+' '+c[0]+' opener twice')})});
 done('ji')})().catch(function(e){ok(false,'crash',e+' '+e.stack);done('ji')});
