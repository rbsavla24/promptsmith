load('lib.js');
IDS.forEach(function(id){var b=BOT(id),v={one:[{name:'a.md',text:b}],five:FIVE(b)};
 v.crlf=[{name:'a.md',text:b.replace(/\n/g,'\r\n')}];v.bom=[{name:'a.md',text:'\uFEFF'+b}];v.trail=[{name:'a.md',text:b.replace(/\n/g,'  \n')}];v.noeol=[{name:'a.md',text:b.replace(/\s+$/,'')}];
 Object.keys(v).forEach(function(k){var R=TR.read(v[k]);ok(same(TR.join(R,ORIG(R)),v[k]),id+' '+k+' join');if(k==='one'||k==='five')ok(R.names.indexOf(BANK)>=0&&R.names.indexOf(AGENT)>=0&&R.names.length===2,id+' names '+k,R.names.join('|'));
  R.doc.forEach(function(d){d.L.forEach(function(l){var rest=l.o?l.o.map(function(x){return x[0]===2?'':x[1]}).join(''):l.s;if(TR.IN.test(rest.replace(TR.LK(),''))&&!/^\W*(EN|English)\W*:/.test(l.s))ok(false,id+' '+k+' missed',l.s)})})})});
ok(same(TR.join(TR.read([{name:'x',text:''}]),{}),[{name:'x',text:''}]),'empty file');
done('read and join');
