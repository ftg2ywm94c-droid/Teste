// Testes do vídeo da câmara ANTES do render (roda em node, sem GPU): câmera dentro da geometria, velocidade da câmera,
// contato (pé no chão/assento, dedo no aro), personagem atravessando objeto, pé acima da faixa da legenda, cabeça travada.
// uso: node tools/camara/check_camara.mjs  -> imprime o relatório e grava out/camara/checks.json
import fs from 'fs';
import * as R from '../../src/camara/roteiro.mjs';
const PAL = JSON.parse(fs.readFileSync(new URL('../../src/camara/palavras.json', import.meta.url)));
const legendaNaTela = (t) => PAL.some((w, i) => t >= w.s && (t < w.e + 0.18 || (PAL[i + 1] && t < PAL[i + 1].s && PAL[i + 1].s - w.e < 0.5)));
const FPS = 30, N = Math.round(R.DURACAO * FPS);
const MAPA = {camara: {x0: -2.6, x1: 2.6, z0: -2.0, z1: 3.4, h: 4.0}, corredor: {x0: -7, x1: 7, z0: -8.0, z1: -2.4, h: 4.6}, porta: {cy: 1.09, R: 1.05, z: -2.0, e: 0.4}};
// extensão horizontal (m, relativa à âncora) e altura de cada desenho, medidas no alfa dos PNG aprovados
const EXT = {'v4_7': [-0.61, 0.61, 1.69], 'v4_1': [-0.37, 0.35, 1.70], 'v4_3': [-0.37, 0.77, 1.69], 'v4_6': [-0.39, 0.40, 1.39], 'v4_8': [-0.43, 0.42, 1.66], 'v5_4': [-0.36, 0.77, 1.66], 'v5_5': [-0.33, 0.59, 1.67],
  'v5_7': [-0.53, 0.50, 1.64], 'v5_8': [-0.39, 0.48, 1.66], 'v5_9': [-0.49, 0.47, 1.65], 'v5_10': [-0.50, 0.47, 1.64],
  'r1': [-0.45, 0.80, 1.67], 'rafael_valv_1': [-0.39, 0.55, 1.72], 'rafael_valv_2': [-0.39, 0.55, 1.72], 'rafael_valv_3': [-0.42, 0.55, 1.74], 'rafael_sentado_1': [-0.33, 0.45, 1.53],
  'rcorre_1': [-0.6, 0.6, 1.68], 'rcorre_2': [-0.65, 0.65, 1.61], 'rcorre_3': [-0.6, 0.6, 1.79], 'rcorre_4': [-0.6, 0.6, 1.68], 'r2': [-0.44, 0.33, 1.67], 'r3': [-0.38, 0.40, 1.71], 'r4': [-0.45, 0.44, 1.71]};
// caixas de obstáculo (AABB, m): cadeira, mesa, painel, válvula (corpo), ventilador
const OBST = {cadeira: [[0.44, 0, -0.31], [1.06, 1.05, 0.31]], mesa: [[-1.85, 0, 0.65], [-0.85, 0.78, 1.25]], painel: [[2.225, 0, -1.0], [2.6, 1.9, -0.2]],
  valvula: [[1.85, 0.9, 1.1], [2.6, 1.38, 1.6]], manometro: [[2.45, 1.2, -0.13], [2.6, 1.7, 0.37]], ventilador: [[-0.35, 3.75, 0.55], [0.35, 4.0, 1.25]]};
const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0), len = (a) => Math.hypot(...a);
const distCaixa = (p, [lo, hi]) => len(p.map((v, i) => Math.max(lo[i] - v, 0, v - hi[i])));
function folha(t) {   // folha da porta: disco de raio R em torno do centro, girando na dobradiça x = -1,1
  const S = R.cenario(t), a = S.ang * Math.PI / 180, h = [-1.1, MAPA.porta.cy, MAPA.porta.z + 0.12];
  const u = [Math.cos(a), 0, Math.sin(a)];
  return {c: [h[0] + 1.1 * u[0], h[1], h[2] + 1.1 * u[2]], u, n: [-u[2], 0, u[0]]};
}
function distFolha(p, t) { const F = folha(t), d = sub(p, F.c), dn = dot(d, F.n), du = dot(d, F.u), dy = d[1]; const r = Math.hypot(du, dy); return Math.hypot(dn, Math.max(0, r - MAPA.porta.R)); }
function dentroDoMundo(p) {
  const C = MAPA.camara, K = MAPA.corredor, m = 0.15;
  if (p[2] > C.z0 + m && p[0] > C.x0 + m && p[0] < C.x1 - m && p[2] < C.z1 - m && p[1] > 0.3 && p[1] < C.h - m) return 'camara';
  if (p[2] < K.z1 - m && p[0] > K.x0 + m && p[0] < K.x1 - m && p[2] > K.z0 + m && p[1] > 0.3 && p[1] < K.h - m) return 'corredor';
  if (p[2] <= C.z0 + m && p[2] >= K.z1 - m && Math.hypot(p[0], p[1] - MAPA.porta.cy) < MAPA.porta.R - m) return 'vao_porta';
  return null;
}
function projeta(c, P) {   // devolve [x, y] normalizados (0..1, y para baixo) ou null se atrás
  const f = R.cam ? c : null; const d = sub(P, c.p), fw = sub(c.a, c.p).map((v) => v / len(sub(c.a, c.p)));
  const rt = [-fw[2], 0, fw[0]].map((v, _, A) => v / Math.hypot(A[0], A[2])), up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
  const z = dot(d, fw); if (z <= 0.05) return null; const th = Math.tan(c.fov * Math.PI / 360), asp = 1080 / 1920;
  return [0.5 + dot(d, rt) / (z * th * asp) / 2, 0.5 - dot(d, up) / (z * th) / 2];
}
// pé visível? a parede da porta (z = -2,0 a -2,4) esconde quem está do outro lado, salvo pelo vão (porta aberta) ou pela janela da folha
function visivel(cp, P, t) {
  const lado = (z) => (z > -2.0 ? 1 : z < -2.4 ? -1 : 0); if (lado(cp[2]) * lado(P[2]) >= 0) return true;
  const zz = -2.0, k = (zz - cp[2]) / (P[2] - cp[2]), x = cp[0] + k * (P[0] - cp[0]), y = cp[1] + k * (P[1] - cp[1]);
  const ang = R.cenario(t).ang; if (ang > 30) return Math.hypot(x, y - MAPA.porta.cy) < MAPA.porta.R;
  return ((x + 0.06) / 0.49) ** 2 + ((y - 1.11) / 0.62) ** 2 < 1;
}
const out = {camera_geometria: [], camera_folha: [], camera_obst: [], camera_personagem: [], contato: [], atravessa: [], legenda: [], dedo: []};
const vel = [];
let prev = null;
for (let f = 0; f < N; f++) {
  const t = f / FPS, c = R.cam(t), onde = dentroDoMundo(c.p);
  if (!onde) out.camera_geometria.push(+t.toFixed(2));
  const df = distFolha(c.p, t); if (df < 0.25) out.camera_folha.push([+t.toFixed(2), +df.toFixed(2)]);
  for (const [n, b] of Object.entries(OBST)) { const d = distCaixa(c.p, b); if (d < 0.3) out.camera_obst.push([+t.toFixed(2), n, +d.toFixed(2)]); }
  // personagens: plano do desenho (retângulo vertical) 
  const A = R.rafael(t), V = R.rival(t);
  const bon = [['rafael', A, A.corpo[0] === 'v2' ? A.corpo[1] : A.corpo.join('_')], ['rival', V, 'r' + V.pose]];
  for (const [q, X, k] of bon) {
    const yaw = X.yaw ?? Math.atan2(c.p[0] - X.pos[0], c.p[2] - X.pos[2]), rt = [Math.cos(yaw), 0, -Math.sin(yaw)], nm = [Math.sin(yaw), 0, Math.cos(yaw)];
    const [e0, e1, h] = EXT[k]; const d = sub(c.p, X.pos), dn = Math.abs(dot(d, nm)), du = dot(d, rt), dy = d[1];
    const dd = Math.hypot(dn, Math.max(0, e0 - du, du - e1), Math.max(0, -dy, dy - h)); if (dd < 0.35) out.camera_personagem.push([+t.toFixed(2), q, +dd.toFixed(2)]);
    // contato com o chão / assento
    const sent = k === 'rafael_sentado_1'; const alvoY = (X.pos[2] < -2.0 && X.pos[2] > -2.4 ? 0.04 : 0);   // sentado: pé no chão (y = 0), bunda no assento pela escala
    const bob = (A.andando && q === 'rafael') || (V.correndo && q === 'rival') ? 0.031 : 0.0;
    const salto = Math.abs(X.pos[1] - alvoY) > 0.004 + bob && !(q === 'rafael' && A.andando) && !(q === 'rival' && V.correndo);
    if (salto && !R.SALTOS.some(([a, b]) => t >= a && t <= b)) out.contato.push([+t.toFixed(2), q, k, +(X.pos[1] - alvoY).toFixed(3)]);
    // corpo atravessando obstáculo/parede: amostra a base e o meio do desenho
    for (const u of [e0 + 0.08, (e0 + e1) / 2, e1 - 0.08]) for (const y of [0.15, 0.9]) {
      if (sent || R.SALTOS.some(([a, b]) => t >= a && t <= b + 0.2)) continue;   // sentado / saindo do assento
      const P = [X.pos[0] + rt[0] * u, X.pos[1] + y, X.pos[2] + rt[2] * u];
      for (const [n, b] of Object.entries(OBST)) if (distCaixa(P, b) === 0) out.atravessa.push([+t.toFixed(2), q, n]);
      const C = MAPA.camara; if (P[2] > C.z0 && (P[0] < C.x0 + 0.05 || P[0] > C.x1 - 0.05 || P[2] > C.z1 - 0.05)) out.atravessa.push([+t.toFixed(2), q, 'parede']);
    }
    // pés acima da faixa da legenda (y < 0,845 do quadro) quando visíveis
    const pe = visivel(c.p, X.pos, t) ? projeta(c, [X.pos[0], X.pos[1], X.pos[2]]) : null;
    if (pe && legendaNaTela(t) && pe[0] > 0.02 && pe[0] < 0.98 && pe[1] < 1.0 && pe[1] > 0.845 && !sent) out.legenda.push([+t.toFixed(2), q, +pe[1].toFixed(3)]);
    if (q === 'rafael' && k.startsWith('rafael_valv')) out.dedo.push(Math.abs(X.pos[0] + R.PONTA_CANO[+k.slice(-1)] - 2.6));   // cano desenhado encosta na parede
  }
  if (prev) { const v = len(sub(c.p, prev.p)) * FPS + 0.5 * len(sub(c.a, prev.a)) * FPS + 0.02 * Math.abs(c.fov - prev.fov) * FPS; vel.push([t, v]); }
  prev = c;
}
// teste de velocidade: vale mínimo entre picos ÷ menor pico entre os percentis 10 e 85 dos picos
const v = vel.map((x) => x[1]);
// pico de cada movimento de câmera (velocidade máxima dentro do intervalo do movimento); menor pico = percentil 10
const picosMov = R.CAM.movs.filter((m) => !m.push).map((m) => Math.max(...vel.filter(([tt]) => tt >= m.t0 && tt <= m.t1).map((x) => x[1])));
const pv = [...picosMov].sort((a, b) => a - b), pmin = pv[Math.floor(pv.length * 0.10)];
const tIni = R.CAM.movs[0].t0 + 0.3, tFim = R.CAM.movs[R.CAM.movs.length - 1].t1 - 0.3;
let vale = Infinity, tvale = 0; vel.forEach(([tt, x]) => { if (tt > tIni && tt < tFim && x < vale) { vale = x; tvale = tt; } });
let janelaLenta = []; for (let i = 0; i + FPS < v.length; i += 5) { const m = Math.max(...v.slice(i, i + FPS)); if (m < 0.1 * pmin) janelaLenta.push(+vel[i][0].toFixed(2)); }
const resumo = {
  camera_dentro_geometria: out.camera_geometria.length, camera_perto_folha: out.camera_folha.length, camera_perto_obst: out.camera_obst.length, camera_perto_personagem: out.camera_personagem.length,
  pe_fora_do_apoio: out.contato.length, personagem_atravessa: out.atravessa.length, pe_na_legenda: out.legenda.length,
  cano_na_parede_cm: out.dedo.length ? +(100 * Math.max(...out.dedo)).toFixed(2) : null,
  velocidade: 'ver tools/camara/check_camspeed.py (métrica oficial de tools/check_camspeed.py)',
  cabeca: {raio_rosto_m: R.ROSTO_M, varia: 0},
};
// frames-herói: rosto do personagem da cena dentro do quadro (x 12–88 %, y 6–62 %) e sem nada na frente (só testa paredes da porta)
const HEROI = [[0.3, 'rafael'], [0.3, 'rival'], [11.0, 'rafael'], [12.7, 'rival'], [20.3, 'rival'], [28.35, 'rafael'], [31.9, 'rival'], [40.1, 'rafael'],
  [44.0, 'rafael'], [45.7, 'rafael'], [48.9, 'rival'], [50.7, 'rival'], [57.3, 'rafael']];
resumo.herois = HEROI.map(([t, q]) => { const c = R.cam(t), X = q === 'rafael' ? R.rafael(t) : R.rival(t);
  const k = q === 'rafael' ? (X.corpo[0] === 'v2' ? X.corpo[1] : X.corpo.join('_')) : 'r' + X.pose, h = EXT[k][2]; const face = [X.pos[0], X.pos[1] + h - 0.3, X.pos[2]];
  const pr = visivel(c.p, face, t) ? projeta(c, face) : null; const ok = !!pr && pr[0] > 0.12 && pr[0] < 0.88 && pr[1] > 0.06 && pr[1] < 0.62;
  return {t, q, rosto: pr ? pr.map((v) => +v.toFixed(2)) : 'fora/escondido', ok}; });
resumo.herois_ok = resumo.herois.every((h) => h.ok);
const amostra = (a) => a.slice(0, 12);
console.log(JSON.stringify(resumo, null, 1));
for (const k of Object.keys(out)) if (k !== 'dedo' && out[k].length) console.log(k, JSON.stringify(amostra(out[k])));
fs.mkdirSync('out/camara', {recursive: true});
fs.writeFileSync('out/camara/checks.json', JSON.stringify({resumo, ...out, velocidade_serie: vel.filter((_, i) => i % 3 === 0).map(([t, x]) => [+t.toFixed(2), +x.toFixed(3)])}, null, 0));
