// Teste de velocidade da câmera do Teste25D: extrai CAM25/cam25 e as curvas do código e mede.
import fs from 'fs';
const tun = fs.readFileSync('src/Tunel.tsx', 'utf8'), t25 = fs.readFileSync('src/Teste25D.tsx', 'utf8');
const pega = (src, ini, fim) => src.slice(src.indexOf(ini), src.indexOf(fim, src.indexOf(ini)));
let code = pega(tun, 'function bezier', '\nconst eio').replace(/export /g, '') + '\n';
code += t25.match(/const eio = .*\n/)[0] + t25.match(/const ease01 = .*\n/)[0] + t25.match(/const lerp = .*\n/)[0];
code += pega(t25, 'export const CAM25', '// ----').replace(/export /g, '');
code += '\nreturn {cam25, CAM25};';
const {cam25, CAM25} = new Function(code)();
const dt = 1 / 30, sp = [], out = [];
let prev = null;
for (let f = 0; f <= 150; f++) {
  const c = cam25(f * dt), ang = Math.atan2(c.a[0] - c.p[0], c.a[2] - c.p[2]);
  if (prev) {
    const dp = Math.hypot(...c.p.map((v, i) => v - prev.p[i])), da = Math.hypot(...c.a.map((v, i) => v - prev.a[i]));
    const dz = Math.abs(Math.tan(c.fov * Math.PI / 360) - Math.tan(prev.fov * Math.PI / 360)) * 6;
    sp.push((dp + 0.5 * da + dz) / dt);
  }
  prev = c;
}
const n = sp.length, a = Math.floor(n * 0.1), b = Math.floor(n * 0.85);
const pico = Math.max(...sp.slice(a, b)), vale = Math.min(...sp.slice(a, b));
let pior = 1e9; for (let i = 0; i + 30 <= n; i++) pior = Math.min(pior, sp.slice(i, i + 30).reduce((x, y) => x + y) / 30);
out.push('Câmera do teste 2.5D (5 s): movimentos com números');
for (const m of CAM25.movs) out.push(`  ${m.nome}: ${m.t0.toFixed(2)}–${m.t1.toFixed(2)} s (${(m.t1 - m.t0).toFixed(2)} s), curva ${m.curva}` + (m.dp ? `, push-in ${Math.round(m.pct * 100)} % da distância` : `, até p=[${m.p}] alvo=[${m.a}] fov ${m.fov}`));
for (const d of CAM25.deriva) out.push(`  deriva ${d.t0}–${d.t1} s: v=[${d.v}] m/s`);
out.push(`  escala pela lente ${CAM25.zoom[0].toFixed(2)} → ${CAM25.zoom[1].toFixed(2)}`);
out.push(`velocidade composta: pico ${pico.toFixed(3)}, vale ${vale.toFixed(3)} (entre 10 % e 85 %) → vale/pico = ${(vale / pico).toFixed(3)} ${vale / pico >= 0.1 ? 'PASS' : 'REPROVA'} (mínimo 0,10)`);
out.push(`janela de 1 s mais lenta: ${pior.toFixed(3)} m/s ${pior > 0.1 ? 'PASS' : 'REPROVA'}`);
if (process.argv[2]) console.log(sp.map((v, i) => ((i + 1) / 30).toFixed(2) + ':' + v.toFixed(2)).join(' '));
console.log(out.join('\n'));
