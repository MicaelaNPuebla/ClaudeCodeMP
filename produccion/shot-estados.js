// Genera los estados de WhatsApp en ../piezas/
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [html,png] of [['estado-menu.html','estado-menu'],['estado-cierre-nochebuena.html','estado-cierre-nochebuena'],
['estado-cierre-nochebuena.html?cupos=2','estado-cierre-nochebuena-quedan-2'],['estado-cierre-nochebuena.html?cupos=1','estado-cierre-nochebuena-queda-1'],
['estado-cierre-anio-nuevo.html','estado-cierre-anio-nuevo'],['estado-cierre-anio-nuevo.html?cupos=2','estado-cierre-anio-nuevo-quedan-2'],['estado-cierre-anio-nuevo.html?cupos=1','estado-cierre-anio-nuevo-queda-1']]){
await p.goto('file://'+__dirname+'/'+html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);await p.screenshot({path:__dirname+'/../piezas/'+png+'.png'});}
await b.close()})();
