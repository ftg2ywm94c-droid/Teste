// Render por cena, retomável. VIDEO=02_placa REMOTION_LOOK=full node render_cenas.mjs <pasta> [Preview|Video] [--status]
import {bundle} from '@remotion/bundler'; import {selectComposition, renderMedia} from '@remotion/renderer'; import fs from 'fs'; import path from 'path'; import {override} from './webpack.mjs';
const [dir, comp = 'Preview'] = process.argv.slice(2).filter((a) => !a.startsWith('--')); fs.mkdirSync(dir, {recursive: true});
const T = fs.readFileSync(`src/videos/${process.env.VIDEO}/timeline.ts`, 'utf8'), S = Object.entries(JSON.parse(T.match(/SHOT_START.*?= (\{.*?\});/)[1])), END = +T.match(/OLD_TOTAL = (\d+)/)[1];
const L = S.map(([n, a], i) => ({n: `${String(i + 1).padStart(2, '0')}_${n}`, a, b: (S[i + 1]?.[1] ?? END) - 1}));
if (process.argv.includes('--status')) { L.forEach((s) => console.log(s.n, fs.existsSync(`${dir}/${s.n}.mp4`) ? 'pronta' : 'falta')); process.exit(); }
const EXE = '/opt/pw-browsers/chromium_headless_shell', o = {gl: 'swangle'};
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), webpackOverride: override, publicDir: path.resolve('public')});
const composition = await selectComposition({serveUrl, id: comp, browserExecutable: EXE, chromiumOptions: o, timeoutInMilliseconds: 300000});
const so = process.env.CENAS?.split(',').map(Number);   // CENAS=2,5,8 divide o trabalho entre processos
for (const s of L) { if (so && !so.includes(+s.n.slice(0, 2))) continue; const f = `${dir}/${s.n}.mp4`; if (fs.existsSync(f)) continue; const t = Date.now();
  await renderMedia({serveUrl, composition, codec: 'h264', crf: 16, muted: true, frameRange: [s.a, Math.min(s.b, composition.durationInFrames - 1)], outputLocation: f + '.tmp.mp4', concurrency: Number(process.env.ABAS ?? 4), browserExecutable: EXE, chromiumOptions: o, timeoutInMilliseconds: 300000, logLevel: 'error'});
  fs.renameSync(f + '.tmp.mp4', f); console.log(s.n, s.b - s.a + 1, 'quadros', ((Date.now() - t) / 1000).toFixed(0), 's'); }
