const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/menu.html');await p.waitForTimeout(800);await p.screenshot({path:__dirname+'/menu.png'});await b.close()})();
