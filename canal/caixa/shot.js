const { chromium } = require('playwright');
(async () => {
  const times = process.argv[2].split(',').map(Number); const pre = process.argv[3] || 'f';
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 540, height: 960 } });
  p.on('pageerror', e => console.log('pageerror', e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('console', m.text().slice(0, 300)); });
  await p.goto('file://' + __dirname + '/dev.html?render', { waitUntil: 'load', timeout: 300000 });
  await p.waitForFunction('window.__ready', null, { timeout: 300000 });
  for (const t of times) { const t0 = Date.now(); await p.evaluate(t => window.seek(t), t); await p.screenshot({ path: `${pre}_${t}.png` }); console.log(t, Date.now() - t0, 'ms'); }
  await br.close();
})();
