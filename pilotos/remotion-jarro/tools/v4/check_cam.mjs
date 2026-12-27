// Teste da câmera da cena Jarro 15 s (v4): velocidade (vale/pico >= 10 %, janela de 1 s), cobertura (todo pixel do quadro
// cai dentro da imagem aprovada projetada: nada de borda vazia) e tamanho do Rafael (40–60 % da altura; rosto 35–50 %
// da largura no close). uso: node tools/v4/check_cam.mjs [v]
import fs from 'fs';
import {cam, CAM, RAF, ALTURA} from '../../src/v4/roteiro.mjs';
const J = JSON.parse(fs.readFileSync('public/v4/corredor.json'));
const FPS = 30, N = 450, AS = 1080 / 1920;
const sub = (a, b) => a.map((v, i) => v - b[i]), add = (a, b) => a.map((v, i) => v + b[i]), mul = (a, s) => a.map((v) => v * s);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], nrm = (a) => mul(a, 1 / Math.hypot(...a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
function base(p, a) { const z = nrm(sub(p, a)); const x = nrm(cross([0, 1, 0], z)); const y = cross(z, x); return {x, y, z}; }
function ray(c, sx, sy) { // sx, sy em [-1,1]
  const B = base(c.p, c.a), th = Math.tan(c.fov * Math.PI / 360);
  return nrm(add(add(mul(B.x, sx * th * AS), mul(B.y, sy * th)), mul(B.z, -1)));
}
function hit(o, d) {
  let t = Infinity; const c = (v) => { if (v > 1e-6 && v < t) t = v; };
  c((0 - o[1]) / d[1]); c((J.C - o[1]) / d[1]); c((J.XL - o[0]) / d[0]); c((J.XR - o[0]) / d[0]); c((J.ZF - o[2]) / d[2]);
  return add(o, mul(d, t));
}
const C0 = {p: J.cam, f: (J.H / 2) / Math.tan(J.fovv * Math.PI / 360), fwd: J.fwd, up: J.up};
C0.right = cross(C0.fwd, C0.up);
function naImagem(P) {
  const v = sub(P, C0.p), z = dot(v, C0.fwd); if (z <= 0) return [NaN, NaN];
  return [J.W / 2 + C0.f * dot(v, C0.right) / z, J.H / 2 - C0.f * dot(v, C0.up) / z];
}
function proj(c, P) { const B = base(c.p, c.a), v = sub(P, c.p), z = -dot(v, B.z), th = Math.tan(c.fov * Math.PI / 360);
  return [dot(v, B.x) / (z * th * AS), dot(v, B.y) / (z * th)]; }
let pior = {m: 0}, fr = [];
for (let i = 0; i < N; i++) {
  const t = i / FPS, c = cam(t);
  let fora = 0;
  for (let gx = -1; gx <= 1.0001; gx += 0.25) for (let gy = -1; gy <= 1.0001; gy += 0.125) {
    const [u, v] = naImagem(hit(c.p, ray(c, gx, gy)));
    const m = Math.max(-u, u - J.W, -v, v - J.H, 0); if (m > fora) fora = m;
  }
  const pe = proj(c, RAF), to = proj(c, [RAF[0], ALTURA, RAF[2]]);
  const alt = (to[1] - pe[1]) / 2;                                  // fração da altura do quadro
  // rosto: círculo de raio 0,298 m com centro a 1,21 m do chão (medido na folha: r = 263 px, escala 1,7 m / 1500 px)
  const B = base(c.p, c.a), fc = [RAF[0], 1.21, RAF[2]];
  const e1 = proj(c, add(fc, mul(B.x, 0.298))), e2 = proj(c, add(fc, mul(B.x, -0.298)));
  const rosto = Math.abs(e1[0] - e2[0]) / 2;
  const peY = (1 - pe[1]) / 2;                                       // posição do pé (0 = topo, 1 = base)
  fr.push({t, c, fora, alt, rosto, peY});
  if (fora > pior.m) pior = {m: fora, t};
}
// velocidade composta: posição + alvo (m/s) + lente (graus/s convertido)
const vel = fr.map((f, i) => { if (!i) return 0; const a = fr[i - 1].c, b = f.c;
  return (Math.hypot(...sub(b.p, a.p)) + 0.5 * Math.hypot(...sub(b.a, a.a)) + 0.05 * Math.abs(b.fov - a.fov)) * FPS; });
vel[0] = vel[1];
const pk = Math.max(...vel), lo = vel.slice(Math.round(0.1 * N), Math.round(0.85 * N));
let picos = []; for (let i = 1; i < vel.length - 1; i++) if (vel[i] >= vel[i - 1] && vel[i] >= vel[i + 1] && vel[i] > 0.1 * pk) picos.push(i);
const menorPico = Math.min(...picos.filter((i) => i >= 0.1 * N && i <= 0.85 * N).map((i) => vel[i]));
const vale = Math.min(...lo);
let jan = Infinity; for (let i = 0; i + 30 <= N; i++) jan = Math.min(jan, vel.slice(i, i + 30).reduce((s, v) => s + v, 0) / 30);
console.log('câmera por beat:'); for (const m of CAM.movs) console.log(`  ${m.nome}: ${m.t0.toFixed(2)}–${m.t1.toFixed(2)} s, curva ${m.curva}` + (m.dp ? `, push-in ${Math.round(m.pct * 100)} % em ${Math.round((m.t1 - m.t0) * 1000)} ms` : `, até p=${m.p} alvo=${m.a} fov ${m.fov}°`));
console.log(`deriva: ${CAM.deriva.map((d) => `${d.t0}–${d.t1} s v=${d.v} m/s`).join(' | ')}; zoom ${CAM.zoom.join('→')}`);
console.log(`velocidade: vale ${vale.toFixed(3)} / menor pico ${menorPico.toFixed(3)} = ${(vale / menorPico).toFixed(3)} ${vale / menorPico >= 0.1 ? 'PASS' : 'REPROVA'} (mín 0,10); janela de 1 s mais lenta ${jan.toFixed(3)} ${jan > 0.15 ? 'PASS' : 'REPROVA'}`);
console.log(`cobertura: pior saída da imagem aprovada ${pior.m.toFixed(1)} px em ${pior.t?.toFixed(2)} s ${pior.m < 1 ? 'PASS' : 'REPROVA'}`);
const A = fr.map((f) => f.alt); console.log(`Rafael: altura no quadro ${(100 * Math.min(...A)).toFixed(0)}–${(100 * Math.max(...A)).toFixed(0)} %; pé mais baixo em ${(100 * Math.max(...fr.map((f) => f.peY))).toFixed(0)} % da altura`);
for (const s of [0, 1.2, 2.9, 5, 6.6, 8.6, 10, 12.2, 14.9]) { const f = fr[Math.min(N - 1, Math.round(s * FPS))]; console.log(`  ${s.toFixed(1)} s: altura ${(100 * f.alt).toFixed(0)} %, rosto ≈ ${(100 * f.rosto).toFixed(0)} % da largura, pé em ${(100 * f.peY).toFixed(0)} %, cam p=${f.c.p.map((v) => v.toFixed(2))} fov ${f.c.fov.toFixed(1)}°, fora ${f.fora.toFixed(0)} px`); }
if (process.argv[2] === 'v') console.log(vel.filter((_, i) => i % 6 === 0).map((v, i) => `${(i * 0.2).toFixed(1)}:${v.toFixed(2)}`).join(' '));
