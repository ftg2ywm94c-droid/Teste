// Cena "Jarro 15 s" (v7: escala real do palácio, elenco no piso livre, mesmos beats e câmera da v6): câmera numérica + atuação de Rafael, Rival e Prefeito. Arquivo puro, usado
// pela composição e pelo teste (tools/v7/check_cam.mjs). Mundo em metros; C0 = câmera da imagem aprovada (0; 2,8; 0): escala real medida (tools/v7/medir_escala.py).
function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t) => ((ax * t + bx) * t + cx) * t, sy = (t) => ((ay * t + by) * t + cy) * t, dsx = (t) => (3 * ax * t + 2 * bx) * t + cx;
  return (x) => { if (x <= 0) return 0; if (x >= 1) return 1; let t = x; for (let i = 0; i < 8; i++) { const d = dsx(t); if (Math.abs(d) < 1e-6) break; t -= (sx(t) - x) / d; } return sy(Math.min(1, Math.max(0, t))); };
}
export const CURVA = {pico: bezier(0.825, 0, 0.15, 1), picoSuave: bezier(0.695, 0, 0.29, 1), freioLongo: bezier(0.35, 0, 0, 1)};
const cl = (x) => Math.min(1, Math.max(0, x));
export const ease01 = (t, a, b, f = CURVA.picoSuave) => f(cl((t - a) / (b - a)));
const lerp = (a, b, w) => a + (b - a) * w;

export const ROSTO_M = 0.298;                    // raio do rosto de todo o elenco (m): mesma escala para os três
// posições no PISO LIVRE do palácio (tools/v7/check_contato.py confere o pé de cada um sobre chão de verdade da imagem):
// Rival no tapete, à esquerda do corredor (fora do banco/aparador); Prefeito no piso aberto à direita (fora do braseiro e da escada)
export const ELENCO = {
  rafael: {pos: [-0.55, 0, -5.55]},
  rival: {pos: [-1.55, 0, -14.0]},
  prefeito: {pos: [-0.4, 0, -14.4]},
};
export const RAF = ELENCO.rafael.pos;
// Câmera em órbita em volta do Rafael (números por beat): az = azimute (graus; 0 = de frente, + = câmera vai p/ a
// direita do Rafael), dist = distância horizontal (m), h = altura do olho (m), fov (graus), peY = altura do pé do Rafael
// na tela (-1 base, +1 topo; mantém o pé acima da margem de 8 %), off = deslocamento lateral do alvo (m, + = Rafael vai
// p/ a esquerda da tela). A deriva gira a órbita e aproxima: a câmera nunca para e o Rafael não sai do quadro.
export const CAM = {
  k0: {az: 9, dist: 4.1, h: 2.95, fov: 45, peY: -0.74, off: 0.0},
  movs: [
    {nome: 'B1 aproxima descendo (freio longo)', t0: 0.0, t1: 2.6, curva: 'freioLongo', k: {az: 7, dist: 4.25, h: 2.7, fov: 45, peY: -0.76, off: 0.0}},
    {nome: 'B1 push-in de reação na realização', t0: 0.80, t1: 1.20, curva: 'picoSuave', push: 0.10, solta: [2.9, 4.6]},
    {nome: 'B2 abre: recua, sobe e orbita p/ direita (revela Rival, Prefeito e palácio)', t0: 2.6, t1: 6.6, curva: 'picoSuave', k: {az: 9, dist: 3.85, h: 3.0, fov: 45, peY: -0.74, off: 0.1}},
    {nome: 'B2→B3 orbita p/ esquerda aproximando', t0: 5.8, t1: 8.6, curva: 'picoSuave', k: {az: 8, dist: 4.2, h: 2.8, fov: 45, peY: -0.76, off: 0.05}},
    {nome: 'B3 push-in na batida', t0: 8.10, t1: 8.50, curva: 'picoSuave', push: 0.10, solta: [10.6, 12.0]},
    {nome: 'B3 órbita curta p/ direita', t0: 8.0, t1: 11.9, curva: 'picoSuave', k: {az: 10, dist: 4.25, h: 2.75, fov: 45, peY: -0.76, off: 0.05}},
    {nome: 'B4 aproxima até o close (freio longo)', t0: 11.4, t1: 15.4, curva: 'freioLongo', k: {az: 7, dist: 4.75, h: 2.5, fov: 44, peY: -0.78, off: 0.0}},
    {nome: 'B4 push-in na virada para a câmera', t0: 11.80, t1: 12.20, curva: 'picoSuave', push: 0.08, solta: [99, 100]},
  ],
  deriva: [{t0: 0, t1: 3, az: -1.2, dist: -0.18}, {t0: 3, t1: 8, az: 1.2, dist: 0.18}, {t0: 8, t1: 12, az: -1.5, dist: -0.21}, {t0: 12, t1: 15, az: 2.0, dist: -0.2}],
  zoom: [1.0, 1.1],
};
const CH = ['az', 'dist', 'h', 'fov', 'peY', 'off'];
export function camK(t) {
  const k = {...CAM.k0}; let prev = CAM.k0; let push = 0;
  for (const m of CAM.movs) {
    const w = ease01(t, m.t0, m.t1, CURVA[m.curva]);
    if (m.push) { push += m.push * w * (1 - ease01(t, m.solta[0], m.solta[1])); continue; }
    for (const c of CH) k[c] += (m.k[c] - prev[c]) * w; prev = m.k;
  }
  for (const d of CAM.deriva) { const dt = Math.min(Math.max(t - d.t0, 0), d.t1 - d.t0); k.az += d.az * dt; k.dist += d.dist * dt; }
  k.dist *= 1 - push; k.push = push;
  k.fov = 2 * Math.atan(Math.tan((k.fov * Math.PI) / 360) / lerp(CAM.zoom[0], CAM.zoom[1], ease01(t, 0, 15))) * 180 / Math.PI;
  return k;
}
export function cam(t) {
  const k = camK(t), R = ELENCO.rafael.pos, az = k.az * Math.PI / 180;
  const p = [R[0] + k.dist * Math.sin(az), k.h, R[2] + k.dist * Math.cos(az)];
  const right = [Math.cos(az), 0, -Math.sin(az)];
  const th = Math.tan(k.fov * Math.PI / 360);
  // altura do alvo no eixo do Rafael tal que o pé caia em peY na tela (bisseção; monotônico)
  const pe = (hA) => { const a = [R[0] + right[0] * k.off, hA, R[2] + right[2] * k.off];
    const z = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], zn = Math.hypot(...z), Z = z.map((v) => v / zn);
    const X0 = [Z[2], 0, -Z[0]], xn = Math.hypot(...X0), X = X0.map((v) => v / xn), Y = [Z[1] * X[2] - Z[2] * X[1], Z[2] * X[0] - Z[0] * X[2], Z[0] * X[1] - Z[1] * X[0]];
    const v = [R[0] - p[0], -p[1], R[2] - p[2]], zz = -(v[0] * Z[0] + v[1] * Z[1] + v[2] * Z[2]);
    return {y: (v[0] * Y[0] + v[1] * Y[1] + v[2] * Y[2]) / (zz * th), a}; };
  let lo = -3, hi = 3;
  for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (pe(m).y < k.peY) hi = m; else lo = m; }
  return {p, a: pe((lo + hi) / 2).a, fov: k.fov, k};
}
// ---- atuação (só desenhos aprovados) ----
// Rafael: corpo = ['v4', N] (pose inteira da folha v4) ou ['v5', N] (corpo da folha extra) + cabeça da v4 (tamanho travado)
// expressões pelo mapa; nunca a mesma expressão de outro personagem no mesmo instante
export const RAFAEL = [
  [0.00, ['v4', 5], null, 'orelha no jarro'],
  [0.95, ['v5', 3], 1, 'baixa o jarro da orelha'],
  [1.20, ['v5', 3], 7, 'realização'],
  [2.80, ['v6', 1], 7, 'jarro baixo, ao lado da perna'],
  [2.90, ['v6', 2], 7, 'jarro subindo'],
  [3.00, ['v6', 3], 7, 'jarro no peito'],
  [3.40, ['v6', 3], 3, 'curioso'],
  [7.60, ['v6', 3], 1, 'atento'],
  [8.25, ['v6', 4], 1, 'ergue a mão'],
  [8.50, ['v6', 5], 1, 'bate (1)'],
  [8.65, ['v6', 4], 1, 'mão sobe de novo'],
  [8.85, ['v6', 5], 3, 'bate (2): sorriso de quem sabe'],
  [9.05, ['v6', 4], 3, 'mão sobe'],
  [9.30, ['v6', 3], 3, 'volta a segurar, sabe que é oco'],
  [12.20, ['v6', 3], 2, 'confiante para a câmera'],
];
export const RIVAL = [[0, 1, 'deboche (rindo e apontando)'], [3.0, 2, 'superioridade (braços cruzados)'], [5.4, 3, 'aponta para o Rafael'], [8.75, 4, 'choque (mãos no rosto)'], [12.2, 5, 'humilhado (cabeça baixa)']];
export const PREFEITO = [[0, 1, 'desconfiado (mão no queixo)'], [3.4, 3, 'neutro, observando'], [8.75, 2, 'incrédulo (braços para cima, dentro do quadro)'], [12.2, 4, 'surpreso (mãos no rosto)']];
export const BATIDAS = [8.50, 8.85];                        // quadro da mão no jarro = som da batida oca
const PISC = {rafael: [2.4, 5.3, 7.7, 11.2, 14.0], rival: [1.7, 4.4, 7.3, 10.5, 13.6], prefeito: [2.1, 5.0, 7.9, 11.6, 14.4]};
const pega = (L, t) => { let r = L[0]; for (const x of L) if (t >= x[0]) r = x; return r; };
function vivo(t, fase) {
  return {resp: Math.sin((t + fase) * 2 * Math.PI / 2.8), bal: 0.008 * Math.sin((t + fase) * 2 * Math.PI / 3.6)};
}
export function atuacao(t) {
  const r = pega(RAFAEL, t), rv = pega(RIVAL, t), pf = pega(PREFEITO, t);
  const pisca = (k) => PISC[k].some((p) => t >= p && t < p + 0.07);
  let inc = 0;
  inc += -4 * ease01(t, 1.2, 1.45) * (1 - ease01(t, 3.2, 3.6));
  inc += 6 * ease01(t, 3.4, 3.65) * (1 - ease01(t, 7.4, 7.8));
  inc += 4 * ease01(t, 9.4, 9.65) * (1 - ease01(t, 12.0, 12.3));
  return {
    rafael: {corpo: r[1], cabeca: r[2], nome: r[3], pisca: pisca('rafael'), inc, tranco: BATIDAS.reduce((s, b) => { const d = t - b; return s + (d >= 0 && d < 0.12 ? -0.008 * Math.sin(d / 0.12 * Math.PI) : 0); }, 0), ...vivo(t, 0)},
    rival: {pose: rv[1], nome: rv[2], pisca: pisca('rival'), ...vivo(t, 0.9)},
    prefeito: {pose: pf[1], nome: pf[2], pisca: pisca('prefeito'), ...vivo(t, 1.7)},
  };
}
// escala e ponto de apoio de cada desenho: todo o elenco com o mesmo raio de rosto (ROSTO_M).
// Rafael (cabeça separada): âncora horizontal = centro do rosto (cabeça não pula entre corpos);
// Rival e Prefeito (pose inteira): âncora = centro dos pés (pé não desliza na troca de pose)
// a folha v6 do Rafael foi desenhada com perna/tronco 15 % mais longos em relação ao rosto: o corpo v6 é escalado
// para o pescoço ficar na mesma altura dos corpos v4/v5 (cabeça não sobe nem cresce na troca de desenho)
export const ALTURA_ROSTO_RAFAEL = 1.208;   // centro da cabeça nos corpos v5 (m)
export function escala(rigs, quem, P) {
  if (quem === 'rafael') return P && P.folha === 'v6' ? (ALTURA_ROSTO_RAFAEL - 0.98 * ROSTO_M) / (P.pes_y - P.rosto[1] - 0.98 * P.rosto[2]) : ROSTO_M / (P ? P.rosto[2] : rigs.v4.poses['1'].rosto[2]);
  const rs = Object.values(rigs[quem].poses).map((p) => p.rosto[2]).sort((a, b) => a - b);
  return ROSTO_M / rs[Math.floor(rs.length / 2)];
}
export const ancoraX = (quem, P) => (quem === 'rafael' ? P.rosto[0] : P.centro_x);
export function poseRafael(rigs, corpo) { return rigs[corpo[0] === 'v4' ? 'v4' : corpo[0] === 'v5' ? 'rafael' : 'rafael6'].poses[corpo[1]]; }
// v7: os corpos da folha v6 ficavam 17 % mais estreitos que o desenho v5 (escala pelo pescoço). Alargamento horizontal
// de 12 %: o tronco fica a 7 % do v5 sem achatar o jarro mais que 7 % (meio-termo medido; ver relatório)
export const SX_V6 = 1.12;
export const escalaX = (P) => (P && P.folha === 'v6' ? SX_V6 : 1);
