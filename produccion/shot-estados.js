// Genera los estados de WhatsApp en ../piezas/
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of ['estado-menu','estado-cierre-nochebuena']){
await p.goto('file://'+__dirname+'/'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);await p.screenshot({path:__dirname+'/../piezas/'+n+'.png'});}
await b.close()})();
