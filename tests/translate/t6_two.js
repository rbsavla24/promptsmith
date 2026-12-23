/* Sarvam works on two languages at a time; a language with Claude no longer holds a place */
load('lib.js');load('mock.js');
(async function(){for(var cl of [false,true]){var c=new Clock(),m=new Mock(c,{ms:500}),k=new Mock(c,{ms:60000}),R=TR.read(FIVE(BOT('pdmLR'))),L={sarvam:lane(c,m)},most=0,beside=0,order=[],J;if(cl)L.claude=lane(c,k);
 var A=Object.keys(TR.LANG);J=new TR.Job(R,A,{lanes:L,onChange:function(){var b=A.filter(function(l){return J.S[l].on&&J.S[l].stage<2&&!J.S[l].fin});most=Math.max(most,b.length);if(b.length&&A.some(function(l){return J.S[l].stage===2&&!J.S[l].fin}))beside++;A.forEach(function(l){if(J.S[l].on&&order.indexOf(l)<0)order.push(l)})}});await J.run();
 ok(J.state==='done',cl+' done',J.why+J.msg);ok(most===2,cl+' two at a time',most);ok(order.join()===A.join(),cl+' in order',order);if(cl)ok(beside>0,'the next starts during the Claude review');
 /* stopped half way: the rest stay in line, and Continue finishes everything */
 c=new Clock();m=new Mock(c,{ms:500});J=new TR.Job(R,A,{lanes:{sarvam:lane(c,m)},onChange:function(){if(J.S[A[2]].on&&J.state==='running'&&!J.cut){J.cut=1;J.stop()}}});await J.run();ok(J.state==='stopped'&&A.filter(function(l){return J.S[l].on}).length<=4,cl+' stop leaves the line waiting');await J.run();ok(J.state==='done'&&A.every(function(l){return J.S[l].fin}),cl+' continue finishes')}
 done('two at a time')})().catch(function(e){ok(false,'crash',e+' '+e.stack);done('two at a time')});
