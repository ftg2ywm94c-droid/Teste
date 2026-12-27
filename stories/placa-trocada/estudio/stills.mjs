// node stills.mjs <pasta> <quadros,...> [comp] : um bundle, vários quadros em paralelo
import {bundle} from '@remotion/bundler'; import {selectComposition, renderStill, openBrowser} from '@remotion/renderer'; import fs from 'fs'; import path from 'path';
import * as cfg from './webpack.mjs';
const [dir, list, comp = 'Preview'] = process.argv.slice(2); fs.mkdirSync(dir, {recursive: true});
const EXE = '/opt/pw-browsers/chromium_headless_shell', opts = {gl: 'swangle'};
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), webpackOverride: cfg.override, publicDir: path.resolve('public')});
const c = await selectComposition({serveUrl, id: comp, browserExecutable: EXE, chromiumOptions: opts, timeoutInMilliseconds: 300000});
const F = list.split(',').map(Number); let i = 0;
await Promise.all([0, 1, 2].map(async () => { const b = await openBrowser('chrome', {browserExecutable: EXE, chromiumOptions: opts});
  while (i < F.length) { const f = F[i++], o = `${dir}/f${String(f).padStart(4, '0')}.png`; await renderStill({serveUrl, composition: c, frame: f, output: o, puppeteerInstance: b, chromiumOptions: opts, timeoutInMilliseconds: 300000, overwrite: true, onBrowserLog: (l) => { if (l.type === 'error') console.log('LOG', l.text.slice(0, 300)); }}); console.log(o); } await b.close({silent: true}); }));
