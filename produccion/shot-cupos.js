// Genera piezas/cupos-completos-historia.png (1080 x 1920) y piezas/cupos-completos-post.png (1080 x 1350)
const {chromium}=require('playwright');(async()=>{
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/cupos-completos.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const el of await p.$$('.x'))await el.screenshot({path:__dirname+'/../piezas/'+await el.getAttribute('id')+'.png'});
await b.close()})();
