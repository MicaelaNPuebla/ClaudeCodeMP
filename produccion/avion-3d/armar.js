// node armar.js salida.webm [cuadros sueltos, por ejemplo 10,30,50]   Necesita three, esbuild y playwright.
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const CUADROS = 48, salida = process.argv[2], sueltos = process.argv[3] && process.argv[3].split(',').map(Number);
(async () => {
  const js = require('esbuild').buildSync({ entryPoints: [path.join(__dirname, 'avion.js')], bundle: true, write: false, format: 'iife',
    nodePaths: (process.env.NODE_PATH || '').split(path.delimiter).filter(Boolean) }).outputFiles[0].text;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', (e) => { console.error(String(e)); process.exit(1); });
  await p.setContent('<body style="margin:0"></body>');
  await p.addScriptTag({ content: js });
  await p.waitForFunction(() => window.lista);
  const sacar = async (n) => Buffer.from((await p.evaluate((t) => { window.cuadro(t); return document.querySelector('canvas').toDataURL('image/png'); },
    n / (CUADROS - 1))).split(',')[1], 'base64');
  if (sueltos) for (const n of sueltos) fs.writeFileSync(salida.replace(/(\.\w+)?$/, `-${n}.png`), await sacar(n));
  else {
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', '30', '-i', '-', '-c:v', 'libvpx-vp9',
      '-pix_fmt', 'yuva420p', '-crf', '20', '-b:v', '0', '-row-mt', '1', '-auto-alt-ref', '0', salida], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let n = 0; n < CUADROS; n++) if (!ff.stdin.write(await sacar(n))) await new Promise((r) => ff.stdin.once('drain', r));
    ff.stdin.end();
    await new Promise((r) => ff.on('close', r));
  }
  await b.close();
})();
