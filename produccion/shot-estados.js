// Genera los estados de WhatsApp en ../piezas/. Para uno solo: node shot-estados.js estado-feliz-navidad
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [html,png] of [['estado-menu.html','estado-menu'],['estado-cierre-nochebuena.html','estado-cierre-nochebuena'],
['estado-cierre-nochebuena.html?cupos=2','estado-cierre-nochebuena-quedan-2'],['estado-cierre-nochebuena.html?cupos=1','estado-cierre-nochebuena-queda-1'],
['estado-feliz-navidad.html','estado-feliz-navidad']].filter(e=>!process.argv[2]||e[1]===process.argv[2])){
await p.goto('file://'+__dirname+'/'+html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);await p.screenshot({path:__dirname+'/../piezas/'+png+'.png'});}
await b.close()})();
