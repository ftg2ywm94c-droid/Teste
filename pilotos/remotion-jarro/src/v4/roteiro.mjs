// Cena de teste "Jarro 15 s" (pacote v4): câmera numérica + atuação do Rafael. Arquivo puro (sem React), usado pela
// composição e pelo teste de velocidade/cobertura (tools/v4/check_cam.mjs).
// Mundo: metros. C0 = câmera da imagem aprovada (0; 3,3; 0) olhando o corredor (-z). Rafael de pé em RAF.
function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t) => ((ax * t + bx) * t + cx) * t, sy = (t) => ((ay * t + by) * t + cy) * t, dsx = (t) => (3 * ax * t + 2 * bx) * t + cx;
  return (x) => { if (x <= 0) return 0; if (x >= 1) return 1; let t = x; for (let i = 0; i < 8; i++) { const d = dsx(t); if (Math.abs(d) < 1e-6) break; t -= (sx(t) - x) / d; } return sy(Math.min(1, Math.max(0, t))); };
}
export const CURVA = {pico: bezier(0.825, 0, 0.15, 1), picoSuave: bezier(0.695, 0, 0.29, 1), freioLongo: bezier(0.35, 0, 0, 1)};
const cl = (x) => Math.min(1, Math.max(0, x));
export const ease01 = (t, a, b, f = CURVA.picoSuave) => f(cl((t - a) / (b - a)));
const lerp = (a, b, w) => a + (b - a) * w;

export const RAF = [-0.55, 0, -5.55];            // pés do Rafael (perto de onde ele está na imagem aprovada)
export const ALTURA = 1.7;                       // m (o Rafael desenhado na imagem mede isso nessa escala)
// Beats: B1 0–3 orelha no jarro → realização (1,2 s) · B2 3–8 câmera abre, curioso (3,4 s) · B3 8–12 batida oca (8,6 s)
//        e reação (8,75 s) · B4 12–15 confiante para a câmera (12,2 s), câmera aproxima e segura
export const CAM = {
  p0: [-0.32, 3.0, -1.35], a0: [-0.55, 1.0, -5.55], fov0: 45,
  movs: [
    {nome: 'B1 aproxima descendo (freio longo)', t0: 0.0, t1: 2.6, curva: 'freioLongo', p: [-0.42, 2.85, -1.55], a: [-0.55, 1.0, -5.55], fov: 45},
    {nome: 'B1 push-in de reação na realização', t0: 0.80, t1: 1.20, curva: 'picoSuave', dp: 'push', pct: 0.10, solta: [2.9, 4.6]},
    {nome: 'B2 abre: recua, sobe e desliza p/ direita (revela o palácio)', t0: 2.6, t1: 6.6, curva: 'picoSuave', p: [0.12, 3.15, -1.0], a: [-0.42, 1.25, -5.9], fov: 45},
    {nome: 'B2→B3 desliza p/ esquerda aproximando', t0: 5.8, t1: 8.6, curva: 'picoSuave', p: [-0.65, 3.0, -1.2], a: [-0.55, 1.05, -5.55], fov: 45},
    {nome: 'B3 push-in na batida oca', t0: 8.20, t1: 8.60, curva: 'picoSuave', dp: 'push', pct: 0.10, solta: [10.6, 12.0]},
    {nome: 'B3 órbita curta p/ direita', t0: 8.0, t1: 11.9, curva: 'picoSuave', p: [-0.15, 3.0, -1.35], a: [-0.55, 1.05, -5.55], fov: 45},
    {nome: 'B4 aproxima até o close (freio longo)', t0: 11.4, t1: 15.4, curva: 'freioLongo', p: [-0.42, 2.85, -1.6], a: [-0.55, 1.0, -5.55], fov: 44},
    {nome: 'B4 push-in na virada para a câmera', t0: 11.80, t1: 12.20, curva: 'picoSuave', dp: 'push', pct: 0.08, solta: [99, 100]},
  ],
  deriva: [  // a câmera nunca para: deriva lateral/aproximação alternando a direção entre beats
    {t0: 0, t1: 3, v: [-0.15, 0, -0.05]}, {t0: 3, t1: 8, v: [0.15, 0.02, 0]}, {t0: 8, t1: 12, v: [-0.15, 0, -0.04]}, {t0: 12, t1: 15, v: [0.15, 0, -0.04]},
  ],
  zoom: [1.0, 1.1],
};
export function cam(t) {
  let p = CAM.p0.slice(), a = CAM.a0.slice(), fov = CAM.fov0, pp = CAM.p0, pa = CAM.a0, pf = CAM.fov0;
  const pushes = [];
  for (const m of CAM.movs) {
    const w = ease01(t, m.t0, m.t1, CURVA[m.curva]);
    if (m.dp === 'push') { pushes.push([m, w]); continue; }
    p = p.map((v, i) => v + (m.p[i] - pp[i]) * w); a = a.map((v, i) => v + (m.a[i] - pa[i]) * w); fov += (m.fov - pf) * w;
    pp = m.p; pa = m.a; pf = m.fov;
  }
  for (const d of CAM.deriva) { const dt = Math.min(Math.max(t - d.t0, 0), d.t1 - d.t0); p = p.map((v, i) => v + d.v[i] * dt); a = a.map((v, i) => v + d.v[i] * dt); }
  for (const [m, w] of pushes) {
    const hold = 1 - ease01(t, m.solta[0], m.solta[1]);
    const dir = a.map((v, i) => v - p[i]); p = p.map((v, i) => v + dir[i] * m.pct * w * hold);
  }
  const z = lerp(CAM.zoom[0], CAM.zoom[1], ease01(t, 0, 15));
  fov = 2 * Math.atan(Math.tan((fov * Math.PI) / 360) / z) * 180 / Math.PI;
  return {p, a, fov};
}
// atuação do Rafael (só assets aprovados: corpo = pose N da folha; cabeça = cabeça da pose M, normalizada)
// expressões pelo mapa: gancho com pico (realização = cabeça "surpreso" da pose 7), curioso (pose 3), batida -> susto
// (pose 7), virada confiante para a câmera (pose 2, sorriso de canto)
export const TROCAS = [
  [0.0, 5, null, 'ouvindo (orelha no jarro)'], [1.2, 4, 7, 'realização'], [3.4, 4, 3, 'curioso'], [7.6, 4, 1, 'atento'],
  [8.75, 4, 7, 'susto com a batida oca'], [10.3, 4, 3, 'curioso (o jarro é oco)'], [12.2, 4, 2, 'confiante para a câmera'],
];
export const BATIDAS = [8.6, 8.95];
export const PISCADAS = [2.4, 5.3, 7.9, 11.2, 14.0];   // 2,4–4,0 s entre piscadas, nunca no pico de expressão
export function atuacao(t) {
  let tr = TROCAS[0]; for (const x of TROCAS) if (t >= x[0]) tr = x;
  const pisca = PISCADAS.some((p) => t >= p && t < p + 0.07);   // fecha 70 ms (2 quadros), abre em seguida
  const resp = Math.sin(t * 2 * Math.PI / 2.8);                    // respiração: ciclo de 2,8 s
  const bal = 0.008 * Math.sin(t * 2 * Math.PI / 3.6);             // balanço ±0,46°
  // inclinação da cabeça (graus): realização puxa para trás; curioso inclina para o lado; confiante endireita
  let inc = 0;
  inc += -4 * ease01(t, 1.2, 1.45, CURVA.picoSuave) * (1 - ease01(t, 3.2, 3.6));
  inc += 6 * ease01(t, 3.4, 3.65) * (1 - ease01(t, 7.4, 7.8));
  inc += -3 * ease01(t, 8.75, 8.95) * (1 - ease01(t, 10.1, 10.5));
  inc += 5 * ease01(t, 10.3, 10.55) * (1 - ease01(t, 12.0, 12.3));
  // batida: o jarro (e as mãos) dão um tranco curto a cada batida (o corpo inteiro treme 1 cm por 120 ms)
  let tranco = 0; for (const b of BATIDAS) { const d = t - b; if (d >= 0 && d < 0.12) tranco += 0.010 * Math.sin(d / 0.12 * Math.PI); }
  return {corpo: tr[1], cabeca: tr[2], nome: tr[3], pisca, resp, bal, inc, tranco};
}
