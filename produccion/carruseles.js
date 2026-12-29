// Genera las placas de los carruseles de rellenos en ../instagram/rellenos/
const {chromium}=require('playwright');const fs=require('fs');(async()=>{
const out=__dirname+'/../instagram/rellenos/';fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+__dirname+'/carruseles.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const el of await p.$$('.x'))await el.screenshot({path:out+await el.getAttribute('id')+'.png'});
await b.close()})();
