// Genera ../personaje/personaje-navidad.png (personaje alegre con gorro navideño)
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:907,height:1129}});
await p.goto('file://'+__dirname+'/gorro-navidad.html');await p.waitForFunction(()=>document.title==='ok');
await p.locator('#c').screenshot({path:__dirname+'/../personaje/personaje-navidad.png',omitBackground:true});await b.close()})();
