// Generates engine/up.js by lifting Bench source verbatim.
const fs=require('fs');
const B=fs.readFileSync(require('path').resolve(__dirname,'..','..','sources/UP_BPTP_Bot_Assembly_Bench_v9_68.html'),'utf8').split('\n');
const L=(a,b)=>B.slice(a-1,b).join('\n'); // 1-based inclusive
const tplRaw=id=>{const l=B.find(x=>x.startsWith('<script id="'+id+'" type="application/json">'));return l.replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,'');};
JSON.parse(tplRaw('tpl4')); // sanity
const lifted=[
 L(2626,2626),            // JDFT4
 L(2631,2636),            // DW, HIH, h12, JDFT, GOLDEN_VER
 L(2637,2638),            // computeCashFallback, parseJourneySteps
 L(2640,2712),            // derive + resolveBlocks
].join('\n');
const nameSwap=B[2712].replace(/^window\.nameSwap=/,'var nameSwap=');
const ceil=L(2921,2923); // CEIL table (up4 copy; identical in upb2/upb3)
const fill=B[2932].trim();
const ringg=B.slice(3800,3807).join('\n'); // SEC + split
const out=`/* PB engine — UP family (up4, upb2, upb3). Generated from Bench v9.68 by scratchpad/eng_up/gen.js.
   All logic below the marker is lifted verbatim from bench.html; only the cfg adapter + assemble() are new. */
(function(){
var TPL={tpl4:${tplRaw('tpl4')},atpl4:${tplRaw('atpl4')},upb2Tpl:${tplRaw('upb2Tpl')},upb2Atpl:${tplRaw('upb2Atpl')},upb3Tpl:${tplRaw('upb3Tpl')},upb3Atpl:${tplRaw('upb3Atpl')}};
/* ---- lifted from bench.html (global engine script) ---- */
${lifted}
${nameSwap}
/* ---- lifted from bench.html (UP v4.0 / B2 / B3 engine IIFEs) ---- */
${ceil}
function deriveBase(c){
${L(2925,2927)}
    const ini=(c.entity_name_en||"client").split(/\\s+/).map(w=>w[0]).join("").toLowerCase()||"client";
    const ag=(c.agent_name||"bot").toLowerCase().replace(/[^a-z0-9]/g,"")||"bot";
    d.bot_pin=ag+"-"+ini+"-golden-v4.0";
    return d;
}
function deriveUP4(c){return deriveBase(c);}
function deriveUPB2(c){const d=deriveBase(c); if(c.field_visit) d.bot_pin=d.bot_pin+"-b2f"; return d;}
function deriveUPB3(c){const d=deriveBase(c); if(c.field_visit) d.bot_pin=d.bot_pin+"-b2f"; d.bot_pin=d.bot_pin+(c.legal_threat?"-b3l":"-b3"); return d;}
${fill}
function body(tpl){return tpl.split("<!-- BODY-START -->\\n")[1].split("\\n<!-- BODY-END -->")[0];}
/* ---- lifted from bench.html (Ringg zip splitter) ---- */
${ringg}
${fs.readFileSync(__dirname+'/adapter.js','utf8')}
})();
`;
fs.writeFileSync(require('path').resolve(__dirname,'..','..','engine/raw/up.js'),out);
console.log('ok',out.length);
