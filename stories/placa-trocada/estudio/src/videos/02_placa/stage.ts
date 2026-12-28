// Encenação: quem / o que está onde em cada quadro. Tudo em segundos reais da voz.
import {TOTAL, shotAt, T, type V3} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {Who, Expr} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {SHOT_REAL as R} from './timeline';
import {CAR_ELE, CAR_VIZ, RED, TEAL, P_ELE, P_VIZ, LANE, BOX_ELE, BOX_VIZ, RADARS, RADAR_T, PILE, type V3 as W3} from './world';
export {TOTAL, shotAt};
type RCar = CarP & {plate?: string; grip?: number[]};
type Env = {p: W3; r: W3; s?: number};
export type Held = {who: Who; hand: 'L' | 'R' | 'LR'; kind: 'placa' | 'pilha' | 'saco' | 'chave' | 'nota'; txt?: string; n?: number; assina?: number; rz?: number};
export type Fixed = {txt: string; p: W3; ry: number; k: number};
export type World = {open: number; doorV: number; doorE: number; night: number; boxE: number; boxV: number; env: Env[]; flash: number[]; visto: boolean[]; toc?: number; tv: number; held: Held[]; cash: number; assina: number; mount?: {u: number; txt: string}};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: RCar[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u;
const ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a));
const L3 = (a: W3, b: W3, u: number): W3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
const H = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
/** caminho [t, x, z]; devolve posição, distância andada e se está andando */
function path(t: number, K: [number, number, number][]) {
  let d = 0; if (t <= K[0][0]) return {p: [K[0][1], 0, K[0][2]] as V3, dist: 0, mv: false};
  for (let i = 1; i < K.length; i++) { const [a, x0, z0] = K[i - 1], [b, x1, z1] = K[i], D = Math.hypot(x1 - x0, z1 - z0); if (t < b) { const u = sm((t - a) / (b - a)); return {p: [L(x0, x1, u), 0, L(z0, z1, u)] as V3, dist: d + D * u, mv: D > 0.01}; } d += D; }
  const k = K[K.length - 1]; return {p: [k[1], 0, k[2]] as V3, dist: d, mv: false};
}
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
/** monte de multas: cada envelope pousa em cima do que já está embaixo dele */
const NP = 47, PILED = (() => { const g = new Map<string, number>(), o: {p: W3; r: W3; t: number}[] = [];
  for (let i = 0; i < NP; i++) { const a = H(i) * 6.283, r = 0.5 * Math.pow(H(i + 50), 0.8), x = PILE[0] + Math.cos(a) * r, z = PILE[2] + Math.sin(a) * r * 0.75; let h = 0; const cs: string[] = [];
    for (let u = -2; u <= 2; u++) for (let v = -2; v <= 2; v++) { const k = Math.round((x + u * 0.07) / 0.07) + '_' + Math.round((z + v * 0.055) / 0.055); cs.push(k); h = Math.max(h, g.get(k) ?? 0); }
    cs.forEach((k) => g.set(k, h + 0.0135)); o.push({p: [x, h + 0.008, z], r: [0, H(i + 99) * 6.283, 0], t: i / (NP - 1)}); } return o; })();
export const PILE_TOP = Math.max(...PILED.map((q) => q.p[1]));
/** queda com gravidade até o pouso (posição final), com giro que zera ao encostar */
function fall(a: W3, q: {p: W3; r: W3}, t: number, i: number): Env | null {
  if (t < 0) return null; const h = Math.max(0.05, a[1] - q.p[1]), T1 = Math.sqrt(2 * h / 7.5), u = cl(t / T1);
  return {p: [L(a[0], q.p[0], u), u >= 1 ? q.p[1] : a[1] - 0.5 * 7.5 * t * t, L(a[2], q.p[2], u)], r: [(1 - u) * (H(i + 7) - 0.5) * 5, q.r[1] + (1 - u) * 2, (1 - u) * (H(i + 17) - 0.5) * 5]};
}
/** 47 multas empilhadas na mão / no balcão */
export const CARX = (t: number) => -36 + 8.5 * (t - 14.045);
const TW = {placa: T('troca', 'placa'), multa: T('troca', 'multa')};
const CROWD: [Who, number, number][] = [['baker', -0.78, -0.05], ['grandma', 0.8, 0.0], ['woman', -0.42, -0.95], ['shopper2', 0.45, -1.05], ['mechanic', 1.15, -1.0], ['kid', -0.98, 0.95 - 0.35], ['man', -1.1, -1.05]];
export function stage(f: number): Stage {
  const s = shotAt(f), n = s.name, t = f / 30, P: PersonP[] = [], K: RCar[] = [];
  const w: World = {open: 0, doorV: 0, doorE: 0, night: 0, boxE: 0, boxV: 0, env: [], flash: [0, 0, 0], visto: [false, false, false], tv: -1, held: [], cash: 0, assina: 0};
  const out = t < R.riso || t >= R.radares, golden = t >= R.virada;
  let carE: RCar | null = {p: CAR_ELE, ry: -Math.PI / 2, col: RED, spin: 0, plate: golden ? undefined : P_VIZ}, carV: RCar | null = {p: CAR_VIZ, ry: -Math.PI / 2, col: TEAL, spin: 0, plate: golden ? undefined : P_ELE};
  if (n === 'troca') {
    w.night = 1; w.open = 1; carE.plate = undefined; carV.plate = undefined;
    const q = path(t, [[1.2, 22.3, 5.25], [2.45, 20.98, 5.25]]), up = ramp(t, 2.3, 2.95), hold = 1 - ramp(t, 3.75, 4.0), mnt: W3 = [20.62, 0.52, 4.86];
    const base: W3 = [q.p[0] - 0.41, 0.5, q.p[2] + 0.04], hl = L3(base, mnt, up);
    P.push({who: 'youngman', p: q.p, dist: q.dist, ...act(t, [[0, 'idle', 'smirk'], [1.2, 'walk', 'smirk'], [2.45, 'idle', 'smirk'], [3.3, 'idle', 'grin']]), gaze: t < 1.4 || t > 3.3 ? 'cam' : [20.3, 0.6, 4.7],
      reach: {L: hl, kL: hold, R: [q.p[0] + 0.41 - 0.2 * up, 0.5 + 0.02 * Math.sin(t * 2.4), q.p[2] + 0.06]}});
    w.mount = {u: up, txt: P_VIZ}; w.held.push({who: 'youngman', hand: 'R', kind: 'placa', txt: P_ELE});
  }
  if (n === 'riso' || n === 'ombros') {
    const la = n === 'riso', b = R.riso, o = R.ombros, q = T('ombros', '"Errado');
    P.push({who: 'youngman', p: [0, 0, 0.55], ...act(t, [[0, 'idle', 'surprised'], [b + 1.6, 'idle', 'fake'], [o + 0.1, 'shrug', 'smirk'], [q, 'talk', 'smirk'], [T('ombros', 'casa') - 0.1, 'wink', 'wink']]), talk: t > q && t < R.radares - 0.15, gaze: 'cam'});
    CROWD.forEach(([who, x, z], i) => { const sp = who === 'baker' && t > T('riso', '"Isso') - 0.1 && t < T('riso', 'gritou') + 0.9;
      P.push({who, p: [x, 0, z], ...act(t, who === 'baker' ? [[0, 'idle', 'grin'], [T('riso', '"Isso') - 0.15, 'point', 'grin'], [o + 0.4, 'proud', 'smirk']] : [[0, i % 2 ? 'cheer' : 'bounce', 'grin'], [o + 0.2 + i * 0.06, i % 3 ? 'idle' : 'cross', i % 2 ? 'grin' : 'happy']]), seed: 1.3 * i + 2, talk: sp, dir: who === 'baker' ? 1 : undefined, gaze: [0, 1, 0.55]}); });
  }
  if (n === 'radares') {
    const x = CARX(t); carE = {p: [x, 0, LANE], ry: 0, col: RED, spin: (x + 36) / 0.36, plate: P_VIZ, grip: [-0.6, 0.75]};
    const jolt = 0.004 * Math.sin(t * 31), hp: V3 = [x - 0.52, 0.245 + jolt, LANE];
    const wh = (a: number): V3 => [x - 0.13 - 0.17 * Math.cos(a) * 0.48, 1.03 + 0.17 * Math.cos(a) * 0.88, LANE + 0.17 * Math.sin(a)];
    P.push({who: 'youngman', p: hp, sit: true, inCar: true, view: 'side', dir: 1, act: 'idle', expr: t > T('radares', 'primeiro') - 0.4 ? 'grin' : 'smirk', reach: {L: wh(-0.6), R: wh(0.75)}, look: 0.5});
    RADARS.forEach((r, i) => { const d = t - RADAR_T[i]; void r; w.visto[i] = d >= 0; w.flash[i] = d < 0 ? 0 : Math.exp(-d * 9); });
  }
  if (n === 'correio') {
    const a = T('correio', 'dele,'), c = T('correio', 'nenhuma'), v = T('correio', 'vizinho,'); w.boxE = ramp(t, a - 0.75, a - 0.2); w.boxV = 0.75;
    P.push({who: 'youngman', p: [20.66, 0, 7.72], ...act(t, [[0, 'idle', 'smirk'], [a, 'idle', 'happy'], [c, 'present', 'grin'], [v, 'lookSide', 'smirk'], [T('correio', 'cabia'), 'proud', 'smug']]), gaze: t < c ? [21.3, 0.95, 7.9] : t < v ? 'cam' : [23.4, 0.95, 7.9],
      reach: {R: [21.14, 0.98 + 0.05 * ramp(t, a - 0.75, a - 0.2), 7.93], kR: ramp(t, a - 1.0, a - 0.7) * (1 - ramp(t, c - 0.25, c))}});
  }
  if (t >= R.correio && t < R.camera) {
    const v0 = T('correio', 'vizinho,') - 0.1, bx = BOX_VIZ;
    for (let i = 0; i < 9; i++) w.env.push({p: [bx[0] + (H(i) - 0.5) * 0.16, 0.875 + i * 0.031, bx[2] + 0.27 + (i % 3) * 0.03], r: [0.22 - i * 0.02, (H(i + 4) - 0.5) * 0.7 + Math.PI / 2, (H(i + 8) - 0.5) * 0.2]});
    for (let i = 0; i < 16; i++) { const g: W3 = [bx[0] + (H(i + 20) - 0.5) * 0.85, 0.008 + 0.0135 * Math.floor(i / 6), bx[2] + 0.5 + H(i + 30) * 0.42], e = fall([bx[0] + (H(i) - 0.5) * 0.2, 1.0, bx[2] + 0.42], {p: g, r: [0, H(i + 40) * 6.28, 0]}, i < 5 ? 9 : t - v0 - (i - 5) * 0.17, i); if (e) w.env.push(e); }
  }
  const nd: Expr = 'worried';
  if (n === 'policia' || n === 'garagem' || n === 'placa') {
    const kn = T('policia', 'bateu'), op = kn + 0.72, q1 = T('policia', '"Quarenta'), g = R.garagem, pl = R.placa, u = path(t, [[g + 1.0, 27.6, 0.48], [g + 1.5, 27.45, 1.25], [g + 2.95, 26.4, 1.5]]), v = path(t, [[op + 0.25, 28.3, -1.55], [op + 1.45, 28.36, 0.72], [g + 0.1, 28.36, 0.72], [g + 0.85, 27.9, 1.75], [g + 2.45, 25.72, 1.6]]);
    w.doorV = ramp(t, op, op + 0.55); w.open = ramp(t, T('garagem', 'garagem') - 0.1, T('garagem', 'garagem') + 0.85);
    { const q = (t - kn) / 0.23; if (t > kn + 0.1 && t < kn + 0.7) { const fase = ((q % 1) + 1) % 1; w.toc = fase > 0.5 ? 1 - Math.min(1, (fase - 0.5) / 0.5) : 0; } }
    const hit = t < kn + 0.7 ? 0.2 * Math.max(0, Math.sin((t - kn) * Math.PI * 2 / 0.23)) : 0, kk = ramp(t, kn - 0.45, kn - 0.1) * (1 - ramp(t, kn + 0.7, kn + 0.95)), pk = T('placa', 'homem') - 0.2;
    const st: V3 = [u.p[0], 0.5, u.p[2] + 0.1], both = ramp(t, kn + 0.8, kn + 1.15), away = ramp(t, pl + 0.1, pl + 0.5);
    P.push({who: 'cop', p: u.p, dist: u.dist, ...act(t, [[0, 'idle', 'neutral'], [q1 - 0.1, 'idle', 'angry'], [g + 1.0, 'walk', 'neutral'], [g + 2.95, 'idle', 'neutral'], [pl + 0.5, 'think', 'surprised'], [pk, 'point', 'angry']]), dir: t > pk ? -1 : undefined, talk: t > q1 && t < T('policia', 'seu?"') + 0.3,
      gaze: t < g ? [28.4, 1, 0.7] : t < pk ? [24.5, 0.6, -0.4] : [16.5, 1, 0.4], reach: t < pl + 0.5 ? {L: [st[0] - 0.13, st[1], st[2]], kL: 1 - away, R: t < kn + 0.8 ? [28.03 - hit, 0.72, 0.03 + hit * 0.8] : [st[0] + 0.13, st[1], st[2]], kR: t < kn + 0.8 ? kk : both * (1 - away)} : undefined});
    if (t < pl + 0.3) w.held.push({who: 'cop', hand: t < kn + 0.8 ? 'L' : 'LR', kind: 'pilha', n: 47});
    if (t > op - 0.1) P.push({who: 'oldman', p: v.p, dist: v.dist, ...act(t, [[0, 'idle', 'neutral'], [op + 0.25, 'walk', 'neutral'], [op + 1.45, 'idle', 'surprised'], [q1 + 1.6, 'shrug', nd], [g + 0.1, 'walk', nd], [g + 2.45, 'talk', nd], [T('garagem', 'meses."') + 0.4, 'idle', nd], [T('placa', 'não'), 'idle', 'shock']]), talk: t > g && t < T('garagem', 'meses."') + 0.35, gaze: t < g + 0.2 ? [27.45, 1, 0.6] : [24.5, 0.6, -0.4]});
    if (n === 'placa') { w.doorE = 1; P.push({who: 'youngman', p: [16.42, 0, 0.3], ...act(t, [[0, 'idle', 'worried'], [T('placa', 'ao'), 'idle', 'shock']]), gaze: [23, 1, 1.5]}); }
  }
  if (n === 'camera') {
    w.open = 1; w.tv = t - R.camera; w.doorV = 1; const sr = T('camera', 'ainda');
    P.push({who: 'oldman', p: [27.2, 0, 1.22], ...act(t, [[0, 'point', 'proud'], [T('camera', 'Duas'), 'proud', 'smirk'], [sr, 'cross', 'smug']]), dir: -1, gaze: [26.5, 1.1, 0.7]});
    P.push({who: 'cop', p: [25.8, 0, 1.22], ...act(t, [[0, 'think', 'neutral'], [T('camera', 'chave'), 'idle', 'surprised'], [sr, 'proud', 'angry']]), gaze: [26.5, 1.1, 0.7]});
  }
  if (n === 'virada' || n === 'multas') {
    w.open = 1; w.doorE = 1; const lift = ramp(t, T('virada', 'deixar') - 0.3, T('virada', 'dele.')); w.assina = cl((t - T('virada', 'assinar') + 0.1) / 1.15);
    P.push({who: 'cop', p: [24.9, 0, 2.35], act: 'idle', expr: t > T('virada', 'assinar') ? 'smug' : 'neutral', gaze: 'cam', reach: {L: [24.49, 0.49, 2.39], R: [25.31, 0.49 + 0.1 * lift, 2.39]}});
    w.held.push({who: 'cop', hand: 'L', kind: 'placa', txt: P_VIZ}, {who: 'cop', hand: 'R', kind: 'placa', txt: P_ELE, assina: w.assina});
    P.push({who: 'oldman', p: [25.98, 0, 1.25], act: 'cross', expr: 'smug', lf: 99, gaze: [24.9, 1, 2.3]});
    const m0 = R.multas + 0.1, m1 = T('multas', 'vez.') + 0.35, dn = ramp(t, m1 + 0.25, m1 + 0.8), hx: V3 = [17.16, L(1.0, 0.52, dn), 1.52];
    P.push({who: 'youngman', p: [16.06, 0, 0.8], ...act(t, [[0, 'idle', 'smirk'], [m0 + 0.25, 'idle', 'surprised'], [T('multas', 'uma'), 'cheer', 'shock'], [T('multas', 'trocar'), 'slump', 'worried'], [T('multas', 'seis'), 'slump', 'sad']]), sweat: t > T('multas', 'trocar'), gaze: t < T('multas', 'trocar') ? [16.95, 0.3, 1.35] : 'cam'});
    P.push({who: 'mechanic', p: [17.5, 0, 1.45], act: 'idle', expr: 'neutral', gaze: [16.5, 0.6, 1.2], reach: {L: [hx[0] - 0.0, hx[1], hx[2]], R: [hx[0] + 0.1, hx[1] + 0.02, hx[2]]}});
    w.held.push({who: 'mechanic', hand: 'L', kind: 'saco', rz: Math.PI - 0.12});
    PILED.forEach((q, i) => { const e = fall([17.16 + (H(i) - 0.5) * 0.1, 0.92, 1.52], q, t - m0 - q.t * (m1 - m0), i); if (e) w.env.push(e); });
  }
  if (n === 'fim') {
    const b = T('fim', 'pagou'), PAY = [b, T('fim', 'uma'), T('fim', 'uma', 2) + 0.1, T('fim', 'frente'), T('fim', 'riu.') - 0.1], per = 0.5, sil = T('fim', 'Silêncio.'), pg = T('fim', 'padeira');
    let k = 0; for (const p of PAY) { const u = (t - p) / per; if (u > 0) k = Math.max(k, 0); if (u > 0.5) w.cash++; }
    const cur = PAY.findIndex((p) => t >= p - 0.05 && t < p + per), u = cur >= 0 ? (t - PAY[cur] + 0.05) / per : 1, dip = cur >= 0 ? Math.sin(Math.PI * cl(u)) : 0;
    const top = 1.09 + 0.016 * w.cash, hand: V3 = L3([-1.36, 0.66, 1.84], [-1.56, top, 1.74], sm(dip));
    P.push({who: 'youngman', p: [-1.22, 0, 1.72], ...act(t, [[0, 'idle', 'sad'], [sil, 'slump', 'sad'], [pg + 1.1, 'slump', 'worried']]), gaze: t < sil ? [-1.8, 1, 1.6] : 'cam', reach: {L: hand, kL: 1 - ramp(t, sil - 0.2, sil + 0.2)}});
    if (cur >= 0 && u < 0.5) w.held.push({who: 'youngman', hand: 'L', kind: 'nota'});
    // multas: a pagar (esquerda) -> pagas, levadas pela mão da padeira
    const A = 14; let mv: V3 | null = null; for (let i = 0; i < A; i++) { const from: V3 = [-2.2, 1.058 + i * 0.013, 1.36], j = A - 1 - i, to: V3 = [-1.74, 1.058 + j * 0.013, 1.36]; let q = 0; if (j < PAY.length) { q = ramp(t, PAY[j] + 0.28, PAY[j] + 0.62); }
      const p = L3(from, to, q); p[1] += 0.12 * Math.sin(Math.PI * q); if (q > 0 && q < 1) mv = p; w.env.push({p, r: [0, 0.12 * Math.sin(i * 2.3) + q * 0.2, 0]}); }
    P.push({who: 'baker', p: [-1.96, 0.3, 0.84], on: 0.3, ...act(t, [[0, 'idle', 'neutral'], [sil, 'proud', 'smug'], [pg + 0.3, 'talk', 'smug']]), talk: t > T('fim', '"Errado') - 0.05 && t < 64.55, gaze: t > pg ? 'cam' : [-1.22, 1, 1.72], reach: mv ? {[mv[0] < -1.96 ? 'L' : 'R']: [mv[0], mv[1] + 0.03, mv[2]]} : undefined});
    ([['grandma', -0.35, 0.25], ['shopper2', 0.42, -0.2], ['woman', -0.72, -0.62], ['mechanic', 0.1, -1.05], ['kid', 0.35, 0.72], ['man', 1.02, -0.75]] as [Who, number, number][]).forEach(([who, x, z], i) => P.push({who, p: [x, 0, z], act: i % 2 ? 'cross' : 'idle', lf: 99, expr: (['neutral', 'smug', 'neutral', 'surprised', 'neutral', 'smug'] as Expr[])[i], seed: i * 1.7 + 1, gaze: [-1.22, 1, 1.72]}));
  }
  if (out || n === 'fim') { K.push(carE!, carV!); }
  autoGaze(P, []);
  return {people: P, carts: [], extra: [], cars: K, meters: [], things: {}, clock: golden ? 5.6 : w.night ? 2 : 10, nStoryCars: K.length, w};
}
void BOX_ELE; void TW;
