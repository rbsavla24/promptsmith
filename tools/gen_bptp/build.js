const fs=require('fs');
const H=fs.readFileSync(process.argv[2],'utf8');const L=H.split('\n');
const line=(re)=>{const i=L.findIndex(l=>re.test(l));if(i<0)throw re;return i;};
const one=re=>L[line(re)];
const span=(a,b)=>{const i=line(a);let j=i;while(!b.test(L[j]))j++;return L.slice(i,j).join('\n');};
const tag=id=>{const m=H.match(new RegExp('<script id="'+id+'" type="application/json">([\\s\\S]*?)</script>'));JSON.parse(m[1]);return m[1];};
let lifted=[one(/^var JDEF_BX=/),one(/^const DW=\{/),one(/^const HIH=\{8:/),one(/^const h12=h=>/),one(/^function computeCashFallback/),one(/^function parseJourneySteps/),
 span(/^function resolveBlocks\(text,d\)/,/^window\.nameSwap=/),
 one(/^window\.nameSwap=/).replace('window.nameSwap=function','var nameSwap=function'),
 span(/^function group433/,/for\(let hh=8;hh<=13;hh\+\+\)\$\('bx_bo'\)/)
   .replace(/^(\s*)const (BXTPL|BXATPL|BX2v2TPL|BX3TPL|BX3ATPL)=JSON\.parse\(document\.getElementById\('(\w+)'\)\.textContent\);$/mg,(m,s,v,id)=>s+'const '+v+'='+tag(id)+';'),
 one(/^\s*const SEC=\[\['## First Message'/),
 span(/^\s*function split\(bot,ana\)/,/^\s*function grab\(pfx\)/)
].join('\n').split('window.nameSwap(').join('nameSwap(');
if(/document\.|\$\(/.test(lifted))throw new Error('DOM ref left');
const tpl=fs.readFileSync(__dirname+'/tail.js','utf8');
fs.writeFileSync(process.argv[3],"/* BPTP engine — lifted verbatim from Bench v9.68 by eng_bptp/build.js. Do not hand-edit lifted section. */\n(function(){\n'use strict';\n/* ---- LIFTED FROM BENCH (verbatim) ---- */\n"+lifted+"\n/* ---- END LIFTED ---- */\n"+tpl+"\n})();\n");
