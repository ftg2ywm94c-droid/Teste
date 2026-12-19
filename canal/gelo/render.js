const { chromium } = require('playwright');
const { spawn } = require('child_process');
(async () => {
  const [a, b, out] = process.argv.slice(2).map((x, i) => i < 2 ? +x : x); const VW = +(process.env.VW || 720), VH = +(process.env.VH || 1280);
  const FPS = 30;
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: VW, height: VH } });
  p.on('pageerror', e => console.log('pageerror', e.message));
  await p.goto('file:///home/user/Teste/toolkit-rio-congelado.html?render', { waitUntil: 'load', timeout: 180000 });
  await p.waitForFunction('window.__ready', null, { timeout: 180000 });
  const t0 = Date.now();
  for (let i = a; i < b; i++) {
    await p.evaluate(t => window.seek(t), i / FPS);
    const buf = await p.screenshot({ type: 'jpeg', quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((i - a) % 30 === 0) console.log(out, i, ((Date.now() - t0) / (i - a + 1)).toFixed(0), 'ms/frame');
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await br.close(); console.log('DONE', out);
})();
