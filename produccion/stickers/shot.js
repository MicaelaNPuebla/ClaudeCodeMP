// node shot.js entrada.html salida.png ancho_mm alto_mm px_por_mm   |   node shot.js entrada.html salida.pdf 297 420
const {chromium}=require('playwright');const path=require('path');
(async()=>{const [,,i,o,w,h,k]=process.argv;const mm=96/25.4;const b=await chromium.launch();
const p=await b.newPage({viewport:{width:Math.ceil(w*mm),height:Math.ceil(h*mm)},deviceScaleFactor:(+k||10)/mm});
await p.goto('file://'+path.resolve(i));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
if(o.endsWith('.pdf'))await p.pdf({path:o,width:w+'mm',height:h+'mm',printBackground:true,pageRanges:'1'});
else await p.screenshot({path:o,omitBackground:true});await b.close()})();
