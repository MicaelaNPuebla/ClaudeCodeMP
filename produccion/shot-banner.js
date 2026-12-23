// Genera ../piezas/banner-formulario.png (1600 × 400, encabezado de Google Forms)
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:400}});
await p.goto('file://'+__dirname+'/banner-formulario.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.screenshot({path:__dirname+'/../piezas/banner-formulario.png'});await b.close()})();
