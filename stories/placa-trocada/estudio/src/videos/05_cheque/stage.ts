// Encenação: quem / o que está onde em cada quadro. Tudo em segundos reais da voz.
import {TOTAL, shotAt, T} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {seq, type PersonP} from '../../engine/chars/rig';
import {BASE_WHO, type Who, type Expr} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {SHOT_REAL as R} from './timeline';
import {MESA, M_REST, M_ALF, M_CAR, FZ, CARRO, PAR, PORTA_B, N, lugar, desenho, FIM_ASS, type V3} from './world';
export {TOTAL, shotAt};
type Mao = 'L' | 'R' | 'LR';
export type Held = {who: Who; hand: Mao; kind: 'cheque' | 'talao' | 'carteira' | 'moldura'; k?: number; dy?: number};
export type World = {dentro: boolean; tel: {p: V3; r: V3} | null; semTelhado: boolean; chuva: boolean; mR: 0 | 1 | 2; mA: 0 | 1 | 2; mC: 0 | 1 | 2; vazias: boolean; qt: number; quebra: {p: V3; u: number} | null; soltos: {p: V3; r: V3; k?: number; des?: number}[]; caneta: {ponta: V3; dir: [number, number]} | null; held: Held[]};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: (CarP & {plate?: string; grip?: number[]; incl?: number})[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u;
const ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a)), L3 = (a: V3, b: V3, u: number): V3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
function path(t: number, K: [number, number, number][]) {
  let d = 0; if (t <= K[0][0]) return {p: [K[0][1], 0, K[0][2]] as V3, dist: 0};
  for (let i = 1; i < K.length; i++) { const [a, x0, z0] = K[i - 1], [b, x1, z1] = K[i], D = Math.hypot(x1 - x0, z1 - z0); if (t < b) { const u = sm((t - a) / (b - a)); return {p: [L(x0, x1, u), 0, L(z0, z1, u)] as V3, dist: d + D * u}; } d += D; }
  const k = K[K.length - 1]; return {p: [k[1], 0, k[2]] as V3, dist: d};
}
/** corrida em linha quebrada sem parar nas dobras: arranca e freia só nas pontas */
function rota(t: number, t0: number, t1: number, K: [number, number][]) {
  const D = K.slice(1).map((q, i) => Math.hypot(q[0] - K[i][0], q[1] - K[i][1])), tot = D.reduce((a, b) => a + b, 0), e = 0.12, u = cl((t - t0) / (t1 - t0)), v = 1 / (1 - e);
  let s = tot * (u < e ? v * u * u / (2 * e) : u > 1 - e ? 1 - v * (1 - u) * (1 - u) / (2 * e) : v * (u - e / 2)); const dist = s;
  for (let i = 0; i < D.length; i++) { if (s <= D[i] || i === D.length - 1) { const k = D[i] ? Math.min(1, s / D[i]) : 1; return {p: [L(K[i][0], K[i + 1][0], k), 0, L(K[i][1], K[i + 1][1], k)] as V3, dist, anda: u > 0 && u < 1, h: [(K[i + 1][0] - K[i][0]) / (D[i] || 1), (K[i + 1][1] - K[i][1]) / (D[i] || 1)] as [number, number]}; } s -= D[i]; }
  return {p: [K[0][0], 0, K[0][1]] as V3, dist, anda: false, h: [1, 0] as [number, number]}; }
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
/** fila: os três donos primeiro, depois o resto do elenco com roupas diferentes (47 pessoas, nenhuma repetida) */
export const FILA: Who[] = (() => { const o: Who[] = ['man', 'oldman', 'woman'], b = BASE_WHO.slice(3); return [...o, ...b, ...['_b', '_c'].flatMap((x) => BASE_WHO.map((w) => (w + x) as Who))].slice(0, N); })();
/** cheque na mesa no plano do gato: de cabeça para cima para ele (câmera do lado dele) */
export const CQ: V3 = [MESA[0] + 0.02, MESA[1] + 0.006, MESA[2] - 0.32], CQK = 1.0;
const naMesa = (u: number, v: number): V3 => [CQ[0] - (u - 0.5) * 0.46 * CQK, CQ[1], CQ[2] - (v - 0.5) * 0.23 * CQK];
const CO = T('tempestade', 'correu') - 0.45, V1 = T('fila', 'viu.', 1) - 0.65, V2 = T('fila', 'viu.', 2) - 0.37, P0 = lugar(0).p, P1 = lugar(1).p, P2 = lugar(2).p;
const dono = (t: number) => rota(t, CO, CO + 5.4, [[2.35, FZ + 0.72], [4.2, 6.4], [25.2, 6.4], [P0[0], P0[2]]]);
const alf = (t: number) => rota(t, V1, V1 + 3.75, [[7.35, FZ + 0.75], [8.8, 6.2], [19, 6.2], [23, 7.1], [26.4, 7.1], [P1[0], P1[2]]]);
const loja = (t: number) => rota(t, V2, V2 + 3.0, [[15.35, FZ + 0.75], [16.6, 6.2], [20, 6.2], [23, 7.1], [27.0, 7.1], [P2[0], P2[2]]]);
const TV = T('tempestade', 'levou'), QB = T('tempestade', 'quebrou') + 0.1;
/** telhado: treme, solta e vai embora girando para trás e para cima */
const telhado = (t: number): World['tel'] => { const u = t - TV; if (u < -0.5) return null; if (u < 0) { const s = Math.sin(t * 55) * 0.02 * (u + 0.5) * 2; return {p: [s, PAR + Math.abs(s) * 1.5, 0], r: [0, 0, s * 0.4]}; } const e = u * u; return {p: [0.9 * e + 0.3 * u, PAR + 0.9 * u + 1.5 * e, -0.8 * e], r: [-0.16 * u - 0.1 * e, 0.12 * e, 0.1 * u + 0.16 * e]}; };
export function stage(f: number): Stage {
  const n = shotAt(f).name, t = f / 30, P: PersonP[] = [], cars: Stage['cars'] = [];
  const w: World = {dentro: ['padeira', 'talao', 'fim'].includes(n), tel: null, semTelhado: false, chuva: t >= R.tempestade && t < R.queda, mR: 0, mA: 0, mC: 0, vazias: false, qt: ['molduras', 'luxo'].includes(n) ? 0 : 47, quebra: null, soltos: [], caneta: null, held: []};
  const pos = t >= R.tempestade, fila = t >= R.fila; w.mR = t > T('molduras', 'emoldurou.') - 0.3 ? (pos && t >= QB - 0.62 ? 0 : 1) : 0; w.mA = t >= R.molduras ? (alf(t).p[0] > 8.0 ? 2 : 1) : 0; w.mC = t >= R.molduras ? (loja(t).p[0] > 15.85 ? 2 : 1) : 0; w.vazias = fila;
  if (n === 'almoco' || n === 'gato') {
    const pg = T('almoco', 'pagou'), un = T('almoco', 'não'), g = n === 'gato';
    if (!g) { const u = ramp(t, pg - 0.1, pg + 0.75), d: V3 = [MESA[0] + 0.45, MESA[1] + 0.02, MESA[2] - 0.38], a: V3 = [MESA[0] + 0.24, MESA[1] + 0.02, MESA[2] - 0.44];
      P.push({who: 'youngman', p: [MESA[0], 0, MESA[2] - 0.9], sit: true, ...act(t, [[0, 'idle', 'happy'], [pg, 'idle', 'grin'], [un, 'idle', 'smug']]), gaze: t < un ? [0.2, 1, 1.7] : 'cam', reach: {R: L3([a[0] - 0.12, a[1] + 0.03, a[2]], [d[0] - 0.2, d[1] + 0.03, d[2] - 0.06], u), L: [MESA[0] - 0.36, L(0.62, 0.74, ramp(t, un - 0.2, un + 0.4)), MESA[2] - 0.6]}} as PersonP);
      w.held.push({who: 'youngman', hand: 'L', kind: 'carteira'});
      const pega = ramp(t, pg + 0.55, pg + 0.95), ho: V3 = [-0.3, 0.64, MESA[2] - 0.12]; P.push({who: 'man', p: [0.06, 0, MESA[2] - 0.2], ...act(t, [[0, 'idle', 'neutral'], [pg + 0.4, 'idle', 'happy'], [un, 'idle', 'surprised']]), gaze: [MESA[0], 1, MESA[2] - 0.9], reach: {L: L3([-0.26, 0.45, MESA[2] - 0.12], ho, pega)}} as PersonP);
      if (pega < 0.5) w.soltos.push({p: L3(a, d, u), r: [-Math.PI / 2, 0, 0]}); else w.held.push({who: 'man', hand: 'L', kind: 'cheque'}); }
    else { const as = T('gato', 'assinava'), ds = T('gato', 'desenhava'), fi = T('gato', 'gato.') + 0.35, u = t < ds ? FIM_ASS * cl((t - as + 0.25) / (ds - as + 0.1)) : FIM_ASS + (1 - FIM_ASS) * cl((t - ds) / (fi - ds)), q = desenho(u).ponta, sai = ramp(t, fi + 0.05, fi + 0.4), pt = naMesa(q[0], q[1]);
      w.soltos.push({p: CQ, r: [-Math.PI / 2, 0, Math.PI], k: CQK, des: u}); w.caneta = {ponta: [pt[0] - 0.18 * sai, pt[1] + 0.05 * sai, pt[2] - 0.12 * sai], dir: [-0.62, -0.78]};
      P.push({who: 'man', p: [MESA[0] + 0.1, 0, MESA[2] + 1.25], act: 'idle', lf: 99, expr: t > ds + 0.6 ? 'surprised' : 'neutral', gaze: [MESA[0], 0.6, MESA[2]]} as PersonP); }
  }
  if (n === 'padeira') {
    const pi = T('padeira', 'piscou:'), ng = T('padeira', '"Ninguém');
    P.push({who: 'youngman', p: [-0.95, 0, 1.75], ...act(t, [[0, 'idle', 'smirk'], [pi - 0.05, 'wink', 'wink'], [ng, 'talk', 'smug']]), talk: t > ng && t < R.molduras - 0.3, gaze: t < T('padeira', 'Ele') ? [-1.96, 1.2, 0.9] : 'cam'});
    P.push({who: 'baker', p: [-1.96, 0.3, 0.84], on: 0.3, ...act(t, [[0, 'point', 'worried'], [T('padeira', 'avisou'), 'cross', 'worried'], [ng + 0.4, 'cross', 'neutral']]), talk: t < T('padeira', 'desconta!",') + 0.6, gaze: [-0.95, 1, 1.7]} as PersonP);
    ([['grandma', 0.35, 0.1], ['mechanic', -0.35, -0.9]] as [Who, number, number][]).forEach(([who, x, z], i) => P.push({who, p: [x, 0, z], act: i ? 'cross' : 'idle', lf: 99, expr: 'neutral', seed: i + 3, gaze: [-1.2, 1, 1.5]} as PersonP));
  }
  if (n === 'molduras' || n === 'luxo') {
    const em = T('molduras', 'emoldurou.'), al = T('molduras', 'também.'), dl = T('molduras', 'dela');
    P.push({who: 'man', p: [1.95, 0, FZ + 0.62], ...act(t, [[0, 'idle', 'happy'], [em, 'proud', 'proud']]), gaze: 'cam', seed: 2});
    P.push({who: 'oldman', p: [7.35, 0, FZ + 0.75], ...act(t, [[0, 'idle', 'happy'], [al - 0.2, 'proud', 'proud']]), gaze: 'cam', seed: 5});
    P.push({who: 'woman', p: [15.35, 0, FZ + 0.75], ...act(t, [[0, 'idle', 'happy'], [dl, 'present', 'grin']]), gaze: 'cam', seed: 7});
    P.push({who: 'youngterno', p: [18.3, 0, 11.15], ...act(t, [[0, 'proud', 'smug'], [T('luxo', 'Carro'), 'present', 'grin']]), gaze: 'cam'});
    cars.push({p: CARRO, ry: 0, col: '#b23c28', spin: 0, incl: -0.5} as any);
  }
  if (n === 'parede') { ([['kid', 11.1, 6.3], ['youngwoman', 12.1, 6.4], ['shopper', 13.1, 6.2]] as [Who, number, number][]).forEach(([who, x, z], i) => P.push({who, p: [x, 0, z], view: 'back', act: i === 1 ? 'point' : 'idle', lf: 99, expr: 'happy', seed: i} as PersonP)); }
  if (n === 'tempestade') {
    w.tel = telhado(t); w.semTelhado = t >= TV; const cx = CO, u = t > CO ? dono(t) : path(t, [[QB - 1.15, 1.35, FZ + 0.72], [QB - 0.7, 2.35, FZ + 0.72]]), tira = t >= QB - 0.62 && t < QB, ch = t >= QB;
    P.push({who: 'man', p: u.p, dist: u.dist, ...(t > CO ? {corre: dono(t).h} : {}), ...act(t, [[0, 'idle', 'worried'], [TV - 0.1, 'idle', 'shock'], [QB - 1.15, 'walk', 'worried'], [QB - 0.7, 'idle', 'worried'], [QB, 'idle', 'angry'], [cx, 'walk', 'shock']]), gaze: t < QB - 1.2 ? [2, 5, 2] : 'cam', reach: tira ? {L: [u.p[0] - 0.36, 0.5, u.p[2] + 0.12], R: [u.p[0] + 0.36, 0.5, u.p[2] + 0.12]} : ch ? {R: [u.p[0] + 0.38, 0.62, u.p[2] + 0.1]} : undefined} as PersonP);
    if (tira) w.held.push({who: 'man', hand: 'LR', kind: 'moldura', k: 1.5}); if (ch) { w.held.push({who: 'man', hand: 'R', kind: 'cheque', k: 1.15}); w.quebra = {p: [2.35, 0.55, FZ + 0.95], u: t - QB}; }
    P.push({who: 'oldman', p: [7.35, 0, FZ + 0.75], act: 'idle', lf: 99, expr: t > V1 - 0.35 ? 'shock' : 'worried', seed: 5, gaze: u.p} as PersonP);
    ([['grandma', 0.3, 2.3], ['magee', -2.3, 1.6]] as [Who, number, number][]).forEach(([who, x, z], i) => P.push({who, p: [x, 0, z], act: 'idle', lf: 99, expr: t > TV - 0.1 ? 'shock' : 'worried', seed: i, gaze: [0, 5, 2]} as PersonP));
  }
  if (n === 'fila' || n === 'virada') {
    w.semTelhado = true; const v = n === 'virada';
    FILA.forEach((who, i) => { const q = lugar(i), esq = q.dir[1] === 1, mx = esq ? 0.36 : -0.36, fim = T('fila', 'esquina.') + 0.4;
      // os três donos correm até a porta; os últimos da rua lateral ainda estão chegando; o resto já está na fila
      const c = v ? null : i === 0 ? dono(t) : i === 1 ? alf(t) : i === 2 ? loja(t) : i > 36 ? rota(t, fim - 2.6, fim + (i - 46) * 0.06, [[q.p[0], q.p[2] - 4.2], [q.p[0], q.p[2]]]) : null, u = c ?? {p: q.p, dist: 0, anda: false, h: [1, 0] as [number, number]}, naLoja = !v && (i === 1 ? t < V1 : i === 2 ? t < V2 : false), tem = v || (i === 1 ? alf(t).p[0] > 8.0 : i === 2 ? loja(t).p[0] > 15.85 : true), lado = u.anda ? 0.3 : mx;
      const vira = naLoja && t > (i === 1 ? V1 : V2) - 0.35;
      P.push({who, p: u.p, ...(u.anda || naLoja ? {dist: u.dist} : {}), ...(u.anda ? {act: 'walk', ...(i < 3 ? {corre: u.h} : {})} : {act: 'idle', lf: 99}), expr: naLoja ? (vira ? 'shock' : 'worried') : u.anda && i < 3 ? 'shock' : (['angry', 'worried', 'shock', 'rage', 'neutral'] as Expr[])[i % 5], seed: i * 1.7, gaze: naLoja ? (vira ? [u.p[0] + 6, 1, u.p[2] + 1.5] : 'cam') : [q.p[0] + q.dir[0] * 3, 1, q.p[2] + q.dir[1] * 3], reach: tem ? {[lado > 0 ? 'R' : 'L']: [u.p[0] + lado, 0.56 + 0.04 * Math.sin(i * 2.3), u.p[2] + 0.1]} : undefined} as PersonP); if (tem) w.held.push({who, hand: lado > 0 ? 'R' : 'L', kind: 'cheque'}); });
    // ele chega de carro depois que a fila se formou e para na frente dela
    const TC = T('fila', 'esquina.') + 0.3, cu = v ? 1 : cl((t - TC) / 2.35), xc = 11 + 16.2 * (1 - (1 - cu) ** 2), c = {p: [xc, 0, 10.0] as V3, ry: 0, col: '#b23c28', spin: xc / 0.36, incl: -0.5, grip: [-0.7, 0.7]}; const wh = (a: number): V3 => [c.p[0] - 0.13 + 0.17 * Math.cos(a) * 0.48, 1.03 + 0.17 * Math.cos(a) * 0.88, c.p[2] + 0.17 * Math.sin(a)];
    if (cu > 0) { cars.push(c as any);
    P.push({who: 'youngterno', p: [c.p[0] - 0.49, 0.245, c.p[2]], sit: true, inCar: true, view: 'side', dir: 1, act: 'idle', expr: 'shock', sweat: true, reach: {L: wh(-0.7), R: wh(0.7)}, look: 0.5} as PersonP); }
  }
  if (n === 'queda') { P.push({who: 'youngman', p: [17.4, 0, 7.2], act: 'slump', lf: 99, expr: 'sad', gaze: 'cam'} as PersonP); const x = 20.3 + 2.0 * Math.pow(t - R.queda, 1.6); cars.push({p: [x, 0, 9.5], ry: 0, col: '#b23c28', spin: x / 0.36, incl: -0.5, grip: [-0.7, 0.7]} as any); const wh = (a: number): V3 => [x - 0.13 + 0.17 * Math.cos(a) * 0.48, 1.03 + 0.17 * Math.cos(a) * 0.88, 9.5 + 0.17 * Math.sin(a)]; P.push({who: 'woman', p: [x - 0.49, 0.245, 9.5], sit: true, inCar: true, view: 'side', dir: 1, act: 'idle', expr: 'happy', reach: {L: wh(-0.7), R: wh(0.7)}, look: 0.5} as PersonP); }
  if (n === 'talao' || n === 'fim') {
    const m = T('talao', 'padaria'), px = T('talao', 'puxou'), q = T('talao', '"Aceita'), si = R.fim, so = T('fim', 'sorriu:'), r = T('fim', '"Aceito.'), ms = T('fim', 'Mas'), u = path(t, [[R.talao - 0.1, 0.15, 1.78], [m, -1.02, 1.75]]), up = ramp(t, px - 0.1, px + 0.3);
    P.push({who: 'youngman', p: u.p, dist: u.dist, ...act(t, [[0, 'walk', 'sad'], [m, 'idle', 'worried'], [q - 0.05, 'talk', 'fake'], [si, 'idle', 'worried'], [ms, 'slump', 'shock']]), talk: t > q - 0.05 && t < T('talao', 'cheque?"') + 0.5, gaze: [-1.96, 1.2, 0.9], reach: t > px - 0.35 ? {R: [u.p[0] + 0.33, L(0.4, 0.55, up), u.p[2] + 0.1], kR: ramp(t, px - 0.35, px)} : undefined});
    if (up > 0.02) w.held.push({who: 'youngman', hand: 'R', kind: 'talao', k: 0.8 * up});
    P.push({who: 'baker', p: [-1.96, 0.3, 0.84], on: 0.3, ...act(t, [[0, 'idle', 'neutral'], [si, 'cross', 'neutral'], [so - 0.1, 'proud', 'smug'], [r - 0.05, 'talk', 'smug']]), talk: t > r - 0.05 && t < 58.8, gaze: t > so ? 'cam' : [-1.05, 1, 1.72]} as PersonP);
    ([['grandma', -0.35, 0.2], ['shopper2', 0.45, -0.2], ['mechanic', 0.1, -1.05]] as [Who, number, number][]).forEach(([who, x, z], i) => P.push({who, p: [x, 0, z], act: i % 2 ? 'cross' : 'idle', lf: 99, expr: (['neutral', 'smug', 'surprised'] as Expr[])[i], seed: i * 1.7 + 1, gaze: [-1.12, 1, 1.72]} as PersonP));
  }
  autoGaze(P, []);
  return {people: P, carts: [], extra: w.dentro ? [] : ['semluz'], cars, meters: [], things: {}, clock: 10, nStoryCars: cars.length, w};
}
