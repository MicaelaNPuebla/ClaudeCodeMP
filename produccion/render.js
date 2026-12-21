const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/reel.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const total=await p.evaluate(()=>window.TOTAL);const fps=+process.argv[2]||30;const only=process.argv[3];
fs.mkdirSync(__dirname+'/frames',{recursive:true});
const times=only?only.split(',').map(Number):[...Array(Math.round(total*fps)).keys()].map(i=>i/fps);
let i=0;for(const t of times){await p.evaluate(t=>{for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000}},t);
await p.screenshot({path:__dirname+`/frames/${only?'chk_'+t:String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});i++}
await b.close()})();
