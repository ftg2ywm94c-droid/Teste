// "Ele fechou a porta e o ar acabou" — roteiro numérico (câmera + atuação + eventos), arquivo puro usado pela composição e
// pelos testes (tools/camara/check_*.mjs). Tempo em s na narração com ritmo (stories/camara-de-ar/words-ritmo.json, 55,6 s).
// Mundo em metros (src/camara/mundo.ts). Câmera: posição p, alvo a, fov (40–50); movimentos sobrepostos com curva nomeada.
function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t) => ((ax * t + bx) * t + cx) * t, sy = (t) => ((ay * t + by) * t + cy) * t, dsx = (t) => (3 * ax * t + 2 * bx) * t + cx;
  return (x) => { if (x <= 0) return 0; if (x >= 1) return 1; let t = x; for (let i = 0; i < 8; i++) { const d = dsx(t); if (Math.abs(d) < 1e-6) break; t -= (sx(t) - x) / d; } return sy(Math.min(1, Math.max(0, t))); };
}
export const CURVA = {pico: bezier(0.825, 0, 0.15, 1), picoSuave: bezier(0.695, 0, 0.29, 1), freioLongo: bezier(0.35, 0, 0, 1)};
const cl = (x) => Math.min(1, Math.max(0, x));
export const ease = (t, a, b, f = CURVA.picoSuave) => f(cl((t - a) / (b - a)));
const lerp = (a, b, w) => a + (b - a) * w;
export const DURACAO = 57.4;
export const ROSTO_M = 0.298;

// ---------------------------------------------------------------- CÂMERA
// cada movimento leva a câmera de onde ela estiver até k (p = posição, a = alvo, fov) entre t0 e t1 com a curva;
// movimentos vizinhos se sobrepõem 0,3–1,3 s (a velocidade nunca zera). push = empurrão (fração da distância ao alvo).
export const CAM = {
  k0: {p: [1.0, 2.3, 2.9], a: [0.0, 1.0, -2.1], fov: 46},
  movs: [
    {nome: 'B1 gancho: aproxima do Rafael na porta (chega em "minutos")', t0: 0.0, t1: 2.6, curva: 'freioLongo', k: {p: [0.55, 2.05, 1.9], a: [0.0, 1.05, -2.1], fov: 45}},
    {nome: 'B1 push-in de impacto em "minutos"', t0: 2.2, t1: 2.6, curva: 'picoSuave', push: 0.12, solta: [2.6, 4.4]},
    {nome: 'B2 "Você vê": recua e sobe revelando a câmara (Rafael entra andando)', t0: 2.4, t1: 8.3, curva: 'picoSuave', k: {p: [-1.9, 2.6, 3.1], a: [0.4, 0.45, -0.5], fov: 48}},
    {nome: 'B2 desliza até o dinheiro na mesa (chega em "mil")', t0: 7.0, t1: 9.2, curva: 'freioLongo', k: {p: [-1.2, 2.1, 3.0], a: [-0.5, 0.8, 1.0], fov: 40}},
    {nome: 'B2 abre para a cadeira com o vão aberto ao fundo (chega em "sentado")', t0: 8.0, t1: 10.8, curva: 'picoSuave', k: {p: [0.3, 2.05, 3.2], a: [0.9, 0.85, -1.6], fov: 48}},
    {nome: 'B2 desliza para o Rafael sorrindo (chega em "aceitou")', t0: 9.5, t1: 12.9, curva: 'picoSuave', k: {p: [0.75, 2.0, 3.1], a: [0.55, 1.0, -1.9], fov: 45}},
    {nome: 'B2 desliza para a direita: Rafael sentado + Rival rindo pelo vão (chega em "riu")', t0: 11.7, t1: 15.3, curva: 'picoSuave', k: {p: [0.9, 2.0, 2.9], a: [-0.25, 1.15, -1.5], fov: 44}},
    {nome: 'B3 aproxima da porta fechando (chega em "travou")', t0: 14.2, t1: 18.7, curva: 'picoSuave', k: {p: [-0.9, 1.9, 1.4], a: [-0.4, 1.2, -2.0], fov: 44}},
    {nome: 'B3 sobe para o relógio de O2 (chega em "relógio")', t0: 17.5, t1: 19.7, curva: 'pico', k: {p: [-0.6, 1.75, 0.85], a: [0.0, 2.55, -2.0], fov: 44}},
    {nome: 'B3 desce para o vidro embaçando (chega em "embaçou")', t0: 18.5, t1: 23.6, curva: 'freioLongo', k: {p: [0.25, 1.75, 0.65], a: [-0.06, 1.2, -2.0], fov: 42}},
    {nome: 'B3 gira até o Rafael sentado (chega em "estalou")', t0: 22.4, t1: 26.1, curva: 'picoSuave', k: {p: [0.1, 1.85, 3.1], a: [0.8, 1.0, -0.06], fov: 42}},
    {nome: 'B3 push-in de reação no ouvido', t0: 25.7, t1: 26.1, curva: 'picoSuave', push: 0.1, solta: [27.4, 28.6]},
    {nome: 'B4 volta ao vidro: Rival bate (chega em "bateu")', t0: 24.9, t1: 29.5, curva: 'picoSuave', k: {p: [0.45, 1.75, 0.75], a: [-0.04, 1.3, -2.0], fov: 43}},
    {nome: 'B4 recua: sala fica vermelha (chega em "vermelha")', t0: 28.3, t1: 33.1, curva: 'picoSuave', k: {p: [-1.85, 2.6, 3.1], a: [0.6, 0.9, -0.6], fov: 48}},
    {nome: 'B4 aproxima da cadeira tremendo (chega em "tremer")', t0: 31.9, t1: 34.7, curva: 'picoSuave', k: {p: [-0.6, 1.95, 2.85], a: [0.8, 0.95, -0.1], fov: 44}},
    {nome: 'B5 Rafael percebe: acompanha o salto', t0: 33.5, t1: 37.4, curva: 'picoSuave', k: {p: [-0.9, 2.3, 3.1], a: [0.95, 0.3, 0.3], fov: 46}},
    {nome: 'B5 vira para a válvula atrás do painel (chega em "válvula")', t0: 36.2, t1: 39.3, curva: 'freioLongo', k: {p: [-0.6, 2.45, 2.9], a: [1.6, 0.05, -0.8], fov: 44}},
    {nome: 'B5 empurra na analogia (chega em "panela")', t0: 38.1, t1: 42.1, curva: 'picoSuave', k: {p: [-0.4, 2.2, 2.7], a: [1.6, 0.55, -1.2], fov: 42}},
    {nome: 'B5 push-in de impacto em "girou"', t0: 43.6, t1: 44.2, curva: 'picoSuave', push: 0.12, solta: [44.9, 46.0]},
    {nome: 'B6 abre: ar volta, Rafael gargalha (chega em "ar voltou")', t0: 40.9, t1: 46.1, curva: 'picoSuave', k: {p: [1.2, 2.0, 1.9], a: [1.5, 0.75, -1.5], fov: 45}},
    {nome: 'B6 vira para a porta abrindo (chega em "abriu")', t0: 44.9, t1: 48.4, curva: 'picoSuave', k: {p: [1.2, 2.0, 1.4], a: [0.1, 0.45, -2.0], fov: 45}},
    {nome: 'B6 viagem: segue o Rafael pelo vão da porta', t0: 47.6, t1: 49.8, curva: 'picoSuave', k: {p: [-0.5, 1.6, -2.9], a: [0.5, 0.75, -4.2], fov: 46}},
    {nome: 'B6 viagem: recua pelo corredor revelando porta + Rafael', t0: 48.6, t1: 51.4, curva: 'picoSuave', k: {p: [-0.7, 2.0, -7.3], a: [0.0, 0.7, -2.6], fov: 46}},
    {nome: 'B6 empurra para a porta batendo (chega em "fechou")', t0: 50.2, t1: 52.1, curva: 'pico', k: {p: [-0.5, 1.95, -6.6], a: [0.3, 0.7, -2.3], fov: 45}},
    {nome: 'B6 desliza para o relógio de fora, ao lado da porta (chega em "zero")', t0: 50.9, t1: 56.0, curva: 'picoSuave', k: {p: [-0.2, 1.85, -6.4], a: [1.3, 0.85, -2.4], fov: 44}},
    {nome: 'B6 recua para o quadro final (loop na porta)', t0: 54.8, t1: 57.4, curva: 'picoSuave', k: {p: [-0.75, 2.0, -7.35], a: [0.35, 0.75, -2.4], fov: 46}},
  ],
  // deriva mínima por beat (m/s na direita da câmera; alterna o sentido): a câmera nunca para
  derivaV: 0.3, derivaAlvo: 0.3, derivaSegMax: 2.0, derivaR: 0.35, derivaT: 7.0,
  deriva_antiga: [[0, 4.15, 0.15], [4.15, 12.5, -0.15], [12.5, 17.8, 0.15], [17.8, 24.1, -0.15], [24.1, 29.0, 0.15], [29.0, 35.9, -0.15], [35.9, 43.9, 0.15], [43.9, 47.3, -0.15], [49.6, 53.3, 0.15], [53.3, 57.4, -0.15]],
  zoom: [1.0, 1.1],   // escala 1,00 -> 1,10 ao longo de cada beat (pela lente)
};
export const BEATS = [[0, 4.15, 'gancho'], [4.15, 12.54, 'você vê'], [12.54, 17.77, 'aceita e rival ri'], [17.77, 29.04, 'porta trava, relógio, vidro, ouvido'],
  [29.04, 35.93, 'rival bate, luz vermelha, cadeira treme'], [35.93, 45.32, 'válvula e panela de pressão'], [45.32, 49.1, 'ar volta, porta abre, viagem'], [49.1, DURACAO, 'rival preso, loop']];
const sub = (a, b) => a.map((v, i) => v - b[i]);
const add = (a, b) => a.map((v, i) => v + b[i]);
const mul = (a, s) => a.map((v) => v * s);
const nrm = (a) => { const l = Math.hypot(...a) || 1; return a.map((v) => v / l); };
const TROCAS = (() => { let ts = [0]; for (const m of CAM.movs) if (!m.push) ts.push((m.t0 + m.t1) / 2); ts.push(DURACAO + 1); ts = [...new Set(ts)].sort((x, y) => x - y);
  const out = [ts[0]]; for (let i = 1; i < ts.length; i++) { const L = ts[i] - ts[i - 1], n = Math.ceil(L / CAM.derivaSegMax); for (let k = 1; k <= n; k++) out.push(ts[i - 1] + L * k / n); } return out; })();
// velocidade da deriva: ±CAM.derivaV, invertendo o sentido de forma suave (smoothstep de 1,0 s) em cada TROCA
const DERIVA_TAB = (() => { const dt = 1 / 120, n = Math.ceil((DURACAO + 1) / dt), tab = new Float64Array(n + 1); let x = 0;
  const sinal = (t) => { let sg = 1; for (let i = 1; i + 1 < TROCAS.length; i++) { const u = cl((t - TROCAS[i] + 0.5) / 1.0), w = u * u * (3 - 2 * u); sg *= 1 - 2 * w; if (t < TROCAS[i] - 0.5) break; } return sg; };
  for (let i = 0; i < n; i++) { tab[i] = x; x += CAM.derivaV * sinal(i * dt) * dt; } tab[n] = x; return {tab, dt}; })();
export function deriva(t) { const f = Math.max(0, t) / DERIVA_TAB.dt, i = Math.min(DERIVA_TAB.tab.length - 2, Math.floor(f)), w = f - i; return DERIVA_TAB.tab[i] * (1 - w) + DERIVA_TAB.tab[i + 1] * w; }
export function cam(t) {
  let p = [...CAM.k0.p], a = [...CAM.k0.a], fov = CAM.k0.fov, prev = CAM.k0, push = 0;
  for (const m of CAM.movs) {
    const w = ease(t, m.t0, m.t1, CURVA[m.curva]);
    if (m.push) { push += m.push * w * (1 - ease(t, m.solta[0], m.solta[1])); continue; }
    p = add(p, mul(sub(m.k.p, prev.p), w)); a = add(a, mul(sub(m.k.a, prev.a), w)); fov += (m.k.fov - prev.fov) * w; prev = m.k;
  }
  // deriva circular contínua: a câmera descreve um círculo lento (raio CAM.derivaR, período CAM.derivaT) no plano direita/cima
  // dela mesma — velocidade constante (nunca zera, nunca acumula); o alvo acompanha uma fração (derivaAlvo)
  const dir = nrm(sub(a, p)), right = nrm([-dir[2], 0, dir[0]]), up = [right[1] * dir[2] - right[2] * dir[1], right[2] * dir[0] - right[0] * dir[2], right[0] * dir[1] - right[1] * dir[0]];
  const w = 2 * Math.PI / CAM.derivaT, ox = CAM.derivaR * (Math.cos(w * t) - 1), oy = CAM.derivaR * 0.6 * Math.sin(w * t);
  const off = add(mul(right, ox), mul(up, oy));
  p = add(p, off); a = add(a, mul(off, CAM.derivaAlvo));
  p = add(a, mul(sub(p, a), 1 - push));
  const b = BEATS.find(([t0, t1]) => t >= t0 && t < t1) || BEATS[BEATS.length - 1];
  const z = lerp(CAM.zoom[0], CAM.zoom[1], ease(t, b[0], b[1], CURVA.picoSuave));
  fov = 2 * Math.atan(Math.tan(fov * Math.PI / 360) / z) * 180 / Math.PI;
  return {p, a, fov, push, zoom: z};
}

// ---------------------------------------------------------------- ATUAÇÃO (só desenhos aprovados: v4 poses-simples, v5 extras, rival v5)
// Rafael: [t, corpo, cabeça v4, posição] — corpo ['v4', n] (pose inteira) ou ['v5', n] (corpo extra) + cabeça v4 (raio travado)
// posição: [x, y, z] do apoio (pé no chão, ou assento da cadeira para 'sentado'); 'anda' = trecho de caminhada
export const ASSENTO = 0.45;
// válvula: aro do volante a 0,942 m (altura medida da ponta do dedo do corpo v5-4); o Rafael fica de frente para a câmera
// média do trecho, com a ponta do dedo (0,772 m à direita do rosto) exatamente no aro
export const ARO = [2.6 - 0.38, 0.942, -1.45 + 0.2];
export const DEDO = [0.772, 0.942];
function noAro(alvo) {
  let pos = [ARO[0] - 0.7, 0, ARO[2] - 0.3], yaw = 0;
  for (let k = 0; k < 20; k++) { yaw = Math.atan2(alvo[0] - pos[0], alvo[2] - pos[2]); pos = [ARO[0] - Math.cos(yaw) * DEDO[0], 0, ARO[2] + Math.sin(yaw) * DEDO[0]]; }
  return {pos, yaw};
}
export const VALV = noAro([0.4, 0, 1.3]);
export const POS = {
  porta: [-0.1, 0.04, -2.2], frenteCadeira: [0.8, 0, 0.72], cadeira: [0.8, ASSENTO + 0.012, -0.06],
  valvula: VALV.pos, corredorRafael: [0.75, 0, -2.95], rivalJanela: [-0.06, 0, -1.3],
  rivalGancho: [-0.95, 0, -3.65], rivalVidro: [-0.08, 0, -2.85], rivalFora: [-1.85, 0, -3.35], rivalMesa: [-0.2, 0, 1.75],
};
export const RAFAEL = [
  [0.0, ['v4', 7], 7, POS.porta, 'gancho: choque, mãos para cima'],
  [4.2, {anda: [POS.porta, [-0.25, 0, -0.9], [0.2, 0, 0.5], POS.frenteCadeira], ate: 8.4}, 2, null, 'entra andando na câmara (contorna a cadeira)'],
  [8.4, ['v4', 1], 1, POS.frenteCadeira, 'parado na frente da cadeira'],
  [10.55, ['v4', 6], 6, POS.cadeira, 'senta (salto curto para o assento)'],
  [12.9, ['v4', 6], 3, POS.cadeira, 'aceitou: sorriso'],
  [14.7, ['v4', 6], 6, POS.cadeira, 'atento (o Rival ri)'],
  [18.55, ['v4', 6], 7, POS.cadeira, 'porta travou: susto'],
  [20.0, ['v4', 6], 6, POS.cadeira, 'olha o relógio'],
  [25.95, ['v4', 6], 7, POS.cadeira, 'ouvido estalou'],
  [28.2, ['v4', 6], 1, POS.cadeira, 'escuta o Rival'],
  [32.55, ['v4', 6], 7, POS.cadeira, 'luz vermelha / cadeira treme'],
  [35.85, ['v4', 3], 3, POS.frenteCadeira, 'percebe: salta e aponta'],
  [38.9, {anda: [POS.frenteCadeira, [1.75, 0, 0.5], POS.valvula], ate: 40.55}, 2, null, 'anda até a válvula (passa entre cadeira e painel)'],
  [40.55, ['v5', 4], 3, POS.valvula, 'dedo no aro do volante', VALV.yaw],
  [45.4, ['v4', 8], 8, POS.valvula, 'clímax: gargalhada (segura 0,9 s)', VALV.yaw],
  [46.3, {anda: [POS.valvula, [0.5, 0, -1.4], [0.0, 0.04, -2.2], [0.25, 0, -3.1], POS.corredorRafael], ate: 49.3}, 2, null, 'sai andando pelo vão da porta'],
  [49.3, ['v5', 5], 3, POS.corredorRafael, 'no corredor: tchau'],
  [52.3, ['v4', 8], 8, POS.corredorRafael, 'final: gargalhada'],
];
export const RIVAL = [
  [0.0, 1, POS.rivalGancho, 'deboche apontando o Rafael'],
  [4.2, 2, POS.rivalGancho, 'superioridade, braços cruzados (visível pelo vão aberto)'],
  [14.75, 1, POS.rivalGancho, 'riu: deboche'],
  [17.0, 2, POS.rivalGancho, 'superioridade'],
  [18.45, 2, POS.rivalVidro, 'na janela da porta (troca com a folha cobrindo o vão)'],
  [29.4, 3, POS.rivalVidro, 'bate no vidro'],
  [30.5, 2, POS.rivalVidro, 'manda relaxar'],
  [45.4, 4, POS.rivalVidro, 'choque: o ar voltou'],
  [46.3, 4, POS.rivalFora, 'sai da frente do vidro (fora do quadro)'],
  [47.9, 1, POS.rivalMesa, 'dentro da câmara: aponta o dinheiro (troca atrás da câmera)', Math.PI],
  [52.12, 4, POS.rivalJanela, 'porta fechou: choque na janela (troca no quadro da batida)'],
];
// saltos curtos desenhados (0,3 s): sentar (pé deixa o chão e o corpo assenta no assento) e levantar de um pulo
export const SALTOS = [[10.55, 10.85, 'senta'], [35.85, 36.15, 'levanta']];
export const BATIDAS_VIDRO = [29.5, 29.78, 30.05];
const PASSO = 0.55;                                          // comprimento do passo (m) — 2 desenhos por passo
export function rafael(t) {
  let i = 0; while (i + 1 < RAFAEL.length && RAFAEL[i + 1][0] <= t) i++;
  const [t0, corpo, cab, pos] = RAFAEL[i];
  if (corpo.anda) {
    const L = corpo.anda, seg = []; let tot = 0;
    for (let k = 0; k < L.length - 1; k++) { const d = Math.hypot(L[k + 1][0] - L[k][0], L[k + 1][2] - L[k][2]); seg.push(d); tot += d; }
    const u = cl((t - t0) / (corpo.ate - t0)); let s = tot * u, k = 0;
    while (k < seg.length - 1 && s > seg[k]) { s -= seg[k]; k++; }
    const w = seg[k] ? Math.min(1, s / seg[k]) : 1, A = L[k], B = L[k + 1];
    const fase = (tot * u) / PASSO, quadro = 7 + (Math.floor(fase * 2) % 4);
    const bob = 0.012 * Math.abs(Math.sin(fase * Math.PI));
    return {corpo: ['v5', quadro], cabeca: cab, pos: [lerp(A[0], B[0], w), lerp(A[1], B[1], w) + bob, lerp(A[2], B[2], w)], andando: true, nota: RAFAEL[i][4]};
  }
  let p = pos;
  if (corpo[1] === 6 && t - t0 < 0.3 && RAFAEL[i - 1] && RAFAEL[i - 1][3] && RAFAEL[i - 1][1][1] !== 6) { const q = RAFAEL[i - 1][3], u = CURVA.picoSuave((t - t0) / 0.3); p = [lerp(q[0], pos[0], u), lerp(q[1], pos[1], u) + 0.08 * Math.sin(u * Math.PI), lerp(q[2], pos[2], u)]; }
  if (corpo[1] === 3 && RAFAEL[i - 1] && RAFAEL[i - 1][1][1] === 6 && t - t0 < 0.3) { const q = [RAFAEL[i - 1][3][0], RAFAEL[i - 1][3][1], 0.45], u = CURVA.picoSuave((t - t0) / 0.3); p = [lerp(q[0], pos[0], u), lerp(q[1], pos[1], u) + 0.1 * Math.sin(u * Math.PI), lerp(q[2], pos[2], u)]; }
  return {corpo, cabeca: cab, pos: p, nota: RAFAEL[i][4], yaw: RAFAEL[i][5]};
}
export function rival(t) {
  let i = 0; while (i + 1 < RIVAL.length && RIVAL[i + 1][0] <= t) i++;
  let [, pose, pos] = RIVAL[i]; pos = [...pos];
  for (const b of BATIDAS_VIDRO) { const d = t - b; if (d > -0.08 && d < 0.12) pos[2] += 0.04 * Math.sin(cl((d + 0.08) / 0.2) * Math.PI); }
  return {pose, pos, nota: RIVAL[i][3], yaw: RIVAL[i][4]};
}
// piscar a cada 2,4–4,0 s (fecha 70 ms + abre 110 ms), nunca no pico da expressão
export const PISCA = {rafael: [1.6, 5.3, 8.0, 11.2, 14.1, 16.9, 21.0, 24.2, 27.4, 31.2, 34.0, 37.5, 41.8, 49.6, 53.0, 56.2], rival: [2.2, 6.1, 9.3, 12.4, 16.1, 19.4, 22.6, 26.0, 31.7, 35.2, 38.4, 41.6, 44.6, 50.2, 54.4]};
export const pisca = (q, t) => PISCA[q].some((b) => t >= b && t < b + 0.18);

// ---------------------------------------------------------------- EVENTOS DO CENÁRIO
export function cenario(t) {
  // porta: 80° aberta para dentro até 17,8; bate em 18,6 ("travou"); destrava 46,9; abre 47,45–48,6; bate de novo 51,66–52,1
  let ang = 80 * (1 - ease(t, 17.8, 18.6, CURVA.pico));
  ang += 80 * ease(t, 46.95, 47.8, CURVA.freioLongo) * (1 - ease(t, 51.66, 52.1, CURVA.pico));
  let trava = ease(t, 18.65, 19.3) * (1 - ease(t, 46.5, 46.95)) + ease(t, 52.1, 52.6);
  // relógio de O2: 04:00 parado; conta a partir de "relógio" (19,5) a 8 s por s; alerta em "vermelha"; para no ar; zera em "zero"
  let seg = 240, estado = 'ok';
  if (t >= 19.5) seg = 240 - 8 * (t - 19.5);
  if (t >= 32.6) estado = 'alerta';
  if (t >= 45.45) { seg = 240 - 8 * (45.45 - 19.5); estado = 'parado'; }
  if (t >= 54.96) { seg = 240 - 8 * Math.max(0, t - 55.3); estado = 'ok'; }
  const vermelho = ease(t, 32.5, 32.85) * (1 - ease(t, 45.45, 45.9));
  const embaco = ease(t, 22.9, 24.2) * (1 - 0.6 * ease(t, 29.45, 30.1)) * (1 - ease(t, 45.45, 46.3));
  let treme = ease(t, 33.85, 34.25) * (1 - 0.55 * ease(t, 35.85, 36.2)) * (1 - ease(t, 45.45, 45.8));
  const voltas = 1.5 * ease(t, 43.95, 45.35, CURVA.picoSuave);
  const vapor = Math.max(0.55 * ease(t, 41.2, 41.6) * (1 - ease(t, 42.9, 43.6)), 1.0 * ease(t, 45.35, 45.6) * (1 - ease(t, 46.3, 47.3)));
  const carro = -26 + 9.5 * t;                     // carro passando na rua (lado de fora), 9,5 m/s
  return {ang, trava, seg, estado, vermelho, embaco, treme, voltas, vapor, carro: ((carro + 26) % 70) - 26};
}
// ---------------------------------------------------------------- SOM (efeitos ElevenLabs, stories/camara-de-ar/sfx)
export const SFX = [
  ['amb_camara', 0, 0.32, true], ['suspense', 17.6, 0.22, true],
  ['porta_fecha', 17.95, 0.9], ['trava_gira', 18.6, 0.75], ['bip_relogio', 19.55, 0.5], ['bip_relogio', 20.55, 0.4], ['bip_relogio', 21.3, 0.45],
  ['vidro_embaca', 22.9, 0.6], ['ouvido_estala', 26.0, 0.9], ['batida_vidro', 29.42, 0.85], ['alarme', 32.6, 0.42], ['alarme', 38.6, 0.32],
  ['cadeira_treme', 33.85, 0.6], ['passos_metal', 38.95, 0.5], ['ar_volta', 41.2, 0.35], ['valvula_gira', 43.95, 0.85], ['ar_volta', 45.35, 0.95],
  ['porta_abre', 46.5, 0.8], ['riso_rival', 14.85, 0.55], ['porta_fecha', 51.75, 1.0], ['trava_gira', 52.1, 0.6], ['bip_relogio', 54.96, 0.6], ['passos_metal', 4.3, 0.45],
];
