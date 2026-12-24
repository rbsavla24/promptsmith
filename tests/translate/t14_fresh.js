/* the independent tester's answers: every turned-round one is refused, every right one accepted */
load('lib.js');load('fresh_cases.js');
function why(s,t,l){var u={raw:s,mode:'T'},x=TR.lock(u,[],{},l),v=TR.tidy(t.normalize('NFC'),x.t,l);return TR.check(x.t,v,x.map,l,'T')||TR.sense(s,v,l,TR.role(u),'same')}
var n={G:0,bad:0,no:0,slip:0,again:0};Object.keys(C).forEach(function(l){C[l].split('\n').forEach(function(x){var m=/^(\S+) (\S) (.*)$/.exec(x),w=why(S[m[1]],m[3],l),hard=w&&w[0]!=='~';if(m[2]==='G'){n.G++;if(hard)n.no++;if(w&&!hard){n.again++;if(typeof SHOW!=='undefined')print('again',l,x,w)}ok(!hard,'right, '+l+' '+x,w)}else{n.bad++;if(!hard)n.slip++;ok(hard,'turned round, '+l+' '+x,w||'accepted')}})});
print('  right '+n.G+', refused '+n.no+', asked once more '+n.again+'; turned round '+n.bad+', accepted '+n.slip);done('fresh cases');
