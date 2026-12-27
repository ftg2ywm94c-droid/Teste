// Teste da cena Jarro 15 s (v7): velocidade da câmera (vale/pico >= 0,10; janela de 1 s), cobertura (nada fora da imagem
// aprovada projetada), tamanho do Rafael (40–60 % da altura; rosto 35–50 % da largura no close), elenco dentro do quadro
// com margem de 8 % e sem um personagem cobrindo o outro, e cabeça travada (posição do rosto entre poses).
import fs from 'fs';
import {cam, CAM, ELENCO, RAFAEL, RIVAL, PREFEITO, atuacao, escala, ancoraX, ROSTO_M, poseRafael, escalaX} from '../../src/v7/roteiro.mjs';
const J = JSON.parse(fs.readFileSync('public/v7/corredor.json'));
const rigs = {v4: JSON.parse(fs.readFileSync('public/v4/rafael/rig.json')), rafael: JSON.parse(fs.readFileSync('public/v5/rafael/rig.json')), rafael6: JSON.parse(fs.readFileSync('public/v6/rafael/rig.json')),
  rival: JSON.parse(fs.readFileSync('public/v5/rival/rig.json')), prefeito: JSON.parse(fs.readFileSync('public/v6/prefeito/rig.json'))};
const FPS = 30, N = 450, AS = 1080 / 1920;
const sub = (a, b) => a.map((v, i) => v - b[i]), add = (a, b) => a.map((v, i) => v + b[i]), mul = (a, s) => a.map((v) => v * s);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], nrm = (a) => mul(a, 1 / Math.hypot(...a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const base = (p, a) => { const z = nrm(sub(p, a)); const x = nrm(cross([0, 1, 0], z)); return {x, y: cross(z, x), z}; };
const ray = (c, sx, sy) => { const B = base(c.p, c.a), th = Math.tan(c.fov * Math.PI / 360); return nrm(add(add(mul(B.x, sx * th * AS), mul(B.y, sy * th)), mul(B.z, -1))); };
function hit(o, d) { let t = Infinity; const c = (v) => { if (v > 1e-6 && v < t) t = v; };
  c((0 - o[1]) / d[1]); c((J.C - o[1]) / d[1]); c((J.XL - o[0]) / d[0]); c((J.XR - o[0]) / d[0]); c((J.ZF - o[2]) / d[2]); return add(o, mul(d, t)); }
const C0 = {p: J.cam, f: (J.H / 2) / Math.tan(J.fovv * Math.PI / 360), fwd: J.fwd, up: J.up}; C0.right = cross(C0.fwd, C0.up);
const naImagem = (P) => { const v = sub(P, C0.p), z = dot(v, C0.fwd); return z <= 0 ? [NaN, NaN] : [J.W / 2 + C0.f * dot(v, C0.right) / z, J.H / 2 - C0.f * dot(v, C0.up) / z]; };
const proj = (c, P) => { const B = base(c.p, c.a), v = sub(P, c.p), z = -dot(v, B.z), th = Math.tan(c.fov * Math.PI / 360); return [dot(v, B.x) / (z * th * AS), dot(v, B.y) / (z * th)]; };
// caixa do personagem na tela ([-1,1]): desenho de frente para a câmera (billboard em y)
function caixa(c, quem, A) {
  let P, s = escala(rigs, quem);
  if (quem === 'rafael') { P = poseRafael(rigs, A.corpo); s = escala(rigs, quem, P); }
  else P = rigs[quem].poses[A.pose];
  const pos = ELENCO[quem].pos, ax = ancoraX(quem, P); let topo = P.pes_y - 14;
  if (quem === 'rafael' && A.cabeca != null) {   // topo real = topo da cabeça trocável (raio fixo) sobre o pescoço do corpo
    const H = rigs.v4.poses[String(A.cabeca)], hs = ROSTO_M / H.rosto[2];
    const cabC = (P.pes_y - P.rosto[1] - 0.98 * P.rosto[2]) * s + 0.98 * ROSTO_M;
    topo = Math.max(topo, (cabC + (H.rosto[1] - 14) * hs) / s);
  }
  const yaw = Math.atan2(c.p[0] - pos[0], c.p[2] - pos[2]), right = [Math.cos(yaw), 0, -Math.sin(yaw)];
  const sx = quem === 'rafael' ? escalaX(P) : 1;
  const pts = [[-ax, 0], [P.w - ax, 0], [-ax, topo], [P.w - ax, topo]].map(([x, y]) => proj(c, add(pos, add(mul(right, x * s * sx), [0, y * s, 0]))));
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  const fc = add(pos, [0, (P.pes_y - P.rosto[1]) * s, 0]);
  const e = [proj(c, add(fc, mul(right, ROSTO_M))), proj(c, add(fc, mul(right, -ROSTO_M)))];
  return {x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys), alt: (Math.max(...ys) - Math.min(...ys)) / 2, rosto: Math.abs(e[0][0] - e[1][0]) / 2,
    pe: (1 - Math.min(...ys)) / 2, dist: Math.hypot(...sub(pos, c.p))};
}
const fr = []; let pior = {m: 0, t: 0};
for (let i = 0; i < N; i++) {
  const t = i / FPS, c = cam(t), A = atuacao(t); let fora = 0;
  for (let gx = -1; gx <= 1.0001; gx += 0.25) for (let gy = -1; gy <= 1.0001; gy += 0.125) {
    const [u, v] = naImagem(hit(c.p, ray(c, gx, gy))); const m = Math.max(-u, u - J.W, -v, v - J.H, 0); if (m > fora) fora = m; }
  if (fora > pior.m) pior = {m: fora, t};
  const K = {}; for (const q of ['rafael', 'rival', 'prefeito']) K[q] = caixa(c, q, A[q]);
  fr.push({t, c, fora, K});
}
const vel = fr.map((f, i) => { if (!i) return 0; const a = fr[i - 1].c, b = f.c; return (Math.hypot(...sub(b.p, a.p)) + 0.5 * Math.hypot(...sub(b.a, a.a)) + 0.05 * Math.abs(b.fov - a.fov)) * FPS; });
vel[0] = vel[1];
const pk = Math.max(...vel), lo = vel.slice(Math.round(0.1 * N), Math.round(0.85 * N));
const picos = []; for (let i = 1; i < N - 1; i++) if (vel[i] >= vel[i - 1] && vel[i] >= vel[i + 1] && vel[i] > 0.1 * pk && i >= 0.1 * N && i <= 0.85 * N) picos.push(vel[i]);
const vale = Math.min(...lo), menor = Math.min(...picos);
let jan = Infinity, jan_t = 0; for (let i = 0; i + 30 <= N; i++) { const m = vel.slice(i, i + 30).reduce((s, v) => s + v, 0) / 30; if (m < jan) { jan = m; jan_t = i / FPS; } }
const out = [];
out.push(`câmera por beat (início: az ${CAM.k0.az}°, dist ${CAM.k0.dist} m, olho ${CAM.k0.h} m, fov ${CAM.k0.fov}°):`); for (const m of CAM.movs) out.push(`  ${m.nome}: ${m.t0.toFixed(2)}–${m.t1.toFixed(2)} s, curva ${m.curva}` + (m.push ? `, push-in ${Math.round(m.push * 100)} % da distância em ${Math.round((m.t1 - m.t0) * 1000)} ms` : `, até az ${m.k.az}°, dist ${m.k.dist} m, olho ${m.k.h} m, fov ${m.k.fov}°`));
out.push(`deriva: ${CAM.deriva.map((d) => `${d.t0}–${d.t1} s órbita ${d.az}°/s, aproxima ${-d.dist} m/s`).join(' | ')}; zoom ${CAM.zoom.join('→')}`);
out.push(`velocidade: vale ${vale.toFixed(3)} / menor pico ${menor.toFixed(3)} = ${(vale / menor).toFixed(3)} ${vale / menor >= 0.1 ? 'PASS' : 'REPROVA'} (mín 0,10); janela de 1 s mais lenta ${jan.toFixed(3)} m/s (início ${jan_t.toFixed(2)} s) ${jan > 0.15 ? 'PASS' : 'REPROVA'}`);
out.push(`cobertura: pior saída da imagem aprovada ${pior.m.toFixed(1)} px em ${pior.t.toFixed(2)} s ${pior.m < 1 ? 'PASS' : 'REPROVA'}`);
const R = fr.map((f) => f.K.rafael.alt); out.push(`Rafael: altura no quadro ${(100 * Math.min(...R)).toFixed(0)}–${(100 * Math.max(...R)).toFixed(0)} %`);
// elenco no quadro (margem 8 %) e sobreposição
const M = 0.16; let foraQ = {rival: [], prefeito: [], rafael: []}, sobre = [];
for (const f of fr) {
  for (const q of ['rafael', 'rival', 'prefeito']) { const k = f.K[q]; const m = Math.min(k.x0 + 1, 1 - k.x1, 1 - k.y1) / 2; if (m < 0.08) foraQ[q].push([f.t, m]); }
  for (const q of ['rival', 'prefeito']) { const a = f.K.rafael, b = f.K[q]; const ox = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), oy = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
    if (ox > 0 && oy > 0 && (ox * oy) / ((b.x1 - b.x0) * (b.y1 - b.y0)) > 0.10) sobre.push([f.t, q, (ox * oy) / ((b.x1 - b.x0) * (b.y1 - b.y0))]); }
}
for (const q of ['rafael', 'rival', 'prefeito']) { const L = foraQ[q]; out.push(`${q}: ${L.length ? `fora da margem de 8 % em ${L.length} quadros (${L[0][0].toFixed(2)}–${L[L.length - 1][0].toFixed(2)} s, pior ${(100 * Math.min(...L.map((x) => x[1]))).toFixed(1)} %)` : 'sempre dentro da margem de 8 % PASS'}`); }
out.push(`Rival/Prefeito com mais de 10 % da caixa atrás do Rafael: ${sobre.length ? sobre.length + ' quadros, pior ' + (100 * Math.max(...sobre.map((s) => s[2]))).toFixed(0) + ' % (' + sobre[0][0].toFixed(2) + ' s ' + sobre[0][1] + ')' : 'nenhum quadro PASS'}`);
for (const s of [0, 1.2, 2.9, 5, 6.6, 8.5, 10, 12.2, 14.9]) { const f = fr[Math.min(N - 1, Math.round(s * FPS))], K = f.K;
  out.push(`  ${s.toFixed(1)} s: Rafael x[${K.rafael.x0.toFixed(2)},${K.rafael.x1.toFixed(2)}] y[${K.rafael.y0.toFixed(2)},${K.rafael.y1.toFixed(2)}] ${(100 * K.rafael.alt).toFixed(0)} % alt / rosto ${(100 * K.rafael.rosto).toFixed(0)} % larg · Rival ${(100 * K.rival.alt).toFixed(0)} % x[${K.rival.x0.toFixed(2)},${K.rival.x1.toFixed(2)}] y[${K.rival.y0.toFixed(2)},${K.rival.y1.toFixed(2)}] · Prefeito ${(100 * K.prefeito.alt).toFixed(0)} % x[${K.prefeito.x0.toFixed(2)},${K.prefeito.x1.toFixed(2)}] y[${K.prefeito.y0.toFixed(2)},${K.prefeito.y1.toFixed(2)}] · cam p=${f.c.p.map((v) => v.toFixed(2))} fov ${f.c.fov.toFixed(1)}°`); }
// cabeça travada: centro do rosto (m) relativo à âncora em cada pose usada
out.push('cabeça (centro do rosto em relação ao ponto de apoio, por pose usada):');
for (const [q, L] of [['rival', RIVAL], ['prefeito', PREFEITO]]) { const s = escala(rigs, q);
  out.push(`  ${q}: ` + [...new Set(L.map((x) => x[1]))].map((k) => { const P = rigs[q].poses[k]; return `pose ${k}: dx ${((P.rosto[0] - P.centro_x) * s * 100).toFixed(1)} cm, altura ${((P.pes_y - P.rosto[1]) * s).toFixed(3)} m, raio ${(P.rosto[2] * s * 100).toFixed(1)} cm`; }).join(' | ')); }
out.push('  rafael (cabeças trocáveis da v4, raio fixo ' + (ROSTO_M * 100).toFixed(1) + ' cm): ' + [...new Set(RAFAEL.map((x) => x[1].join('-')))].map((k) => { const c = k.split('-'); const P = poseRafael(rigs, c); const s = escala(rigs, 'rafael', P); return `${k}: centro da cabeça a ${((P.pes_y - P.rosto[1] - 0.98 * P.rosto[2]) * s + 0.98 * ROSTO_M).toFixed(3)} m do chão, dx ${((P.rosto[0] - P.centro_x) * s * 100).toFixed(1)} cm`; }).join(' | '));
console.log(out.join('\n'));
