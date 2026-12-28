// Encenação: quem / o que está onde em cada quadro. Tudo em segundos reais da voz.
import {TOTAL, shotAt, T} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {seq, type PersonP} from '../../engine/chars/rig';
import type {Who, Expr} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {SHOT_REAL as R} from './timeline';
import {PX, barcoPose, CORES, COMPRADORES as CP, SEATT, VOLT, type V3} from './world';
export {TOTAL, shotAt};
type Mao = 'L' | 'R' | 'LR';
export type Held = {who: Who; hand: Mao; kind: 'chave' | 'dinheiro' | 'livro' | 'mala' | 'caneca' | 'cartaz'; n?: number; rz?: number; k?: number; ab?: number; /** passa de mão em mão: u 0..1, arco em m */ para?: {who: Who; hand: Mao; u: number; arco: number}};
export type Cam = {p: V3; ry: number; col: string; spin: number; grip?: number[]};
export type World = {porta: number; ponte: number; acende: number; numeros: boolean; barco: boolean; caminhoes: Cam[]; vende: V3 | null; lacre: number; balcao: boolean; held: Held[]};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: (CarP & {plate?: string; grip?: number[]; incl?: number})[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u;
const ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a)), L3 = (a: V3, b: V3, u: number): V3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
const pop = (t: number, a: number) => { const u = cl((t - a) / 0.22); return u <= 0 ? 0 : 1 + 1.7 * Math.pow(u - 1, 3) + 0.7 * Math.pow(u - 1, 2); };
function path(t: number, K: [number, number, number][]) {
  let d = 0; if (t <= K[0][0]) return {p: [K[0][1], 0, K[0][2]] as V3, dist: 0};
  for (let i = 1; i < K.length; i++) { const [a, x0, z0] = K[i - 1], [b, x1, z1] = K[i], D = Math.hypot(x1 - x0, z1 - z0); if (t < b) { const u = sm((t - a) / (b - a)); return {p: [L(x0, x1, u), 0, L(z0, z1, u)] as V3, dist: d + D * u}; } d += D; }
  const k = K[K.length - 1]; return {p: [k[1], 0, k[2]] as V3, dist: d};
}
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
export const noCam = (c: Cam, l: V3): V3 => { const a = c.ry; return [c.p[0] + l[0] * Math.cos(a) + l[2] * Math.sin(a), c.p[1] + l[1], c.p[2] - l[0] * Math.sin(a) + l[2] * Math.cos(a)]; };
const aro = (c: Cam, a: number): V3 => noCam(c, [VOLT[0] + 0.18 * Math.cos(a) * 0.52, VOLT[1] + 0.18 * Math.cos(a) * 0.85, 0.18 * Math.sin(a)]);
export const GRIP = [-0.75, 0.75];
const motorista = (c: Cam, who: Who): PersonP => ({who, p: noCam(c, [SEATT[0], SEATT[1] - 0.495, 0]), sit: true, inCar: true, view: 'front', dir: 1, act: 'idle', expr: 'happy', reach: {L: aro(c, GRIP[1]), R: aro(c, GRIP[0])}} as PersonP);
/** fila de 12 caminhões: freia até parar com o primeiro na cabeceira da ponte */
const PARA = 12.2, TB = 28.5, TF = 33.2, D0 = 22;
export const falta = (t: number) => (t < TB ? D0 + (2 * D0 / (TF - TB)) * (TB - t) : D0 * Math.pow(1 - cl((t - TB) / (TF - TB)), 2));
/** carro vermelho: chega freando e para */
const CX = 14.0, C0 = 21.5, C1 = 23.6;
export const carX = (t: number) => CX + 14 * Math.pow(1 - cl((t - C0) / (C1 - C0)), 2);
export const TROCA_BARCO = T('riqueza', 'No', 2);
/** passo da montagem: 12 vendas na abertura, 12 devoluções no fim */
export const V0 = 1.95, VP = 0.2, DV0 = 51.5, DVP = 0.13;
const FAM = T('caminhoes', 'Doze', 2);
const QX = [-1.64, -0.76, 0.76, 1.64], LUG: V3[] = CP.map((_, i) => [PX + QX[i % 4], 0, 1.35 + Math.floor(i / 4) * 1.0]);
/** policial entra andando pela direita com o livro fechado na frente, para, vira e abre */
function policial(t: number, P: PersonP[], w: World) {
  const ab = T('livro', 'abriu'), cd = T('livro', 'Cada'), ch = ab - 0.05, u = path(t, [[37.7, 18.9, 4.0], [ch, 16.5, 4.0]]); if (t < 37.7) return;
  const v = ramp(t, ch, ch + 0.15), o = ramp(t, ab + 0.15, ab + 0.7), hx = L(0.13, 0.3, o), x = u.p[0];
  P.push({who: 'cop', p: u.p, dist: u.dist, ...act(t, [[0, 'walk', 'neutral'], [ch, 'idle', 'neutral'], [cd, 'idle', 'smug']]), gaze: t < ch ? [15, 1, 4] : 'cam', reach: {L: [L(x - 0.29, x - hx, v), 0.47, 4.1], R: [L(x - 0.25, x + hx, v), 0.47, 4.1]}});
  w.held.push({who: 'cop', hand: 'LR', kind: 'livro', k: 0.6, ab: o, n: Math.floor(12 * cl((t - cd + 0.35) / 1.0) + 0.001)});
}
export function stage(f: number): Stage {
  const n = shotAt(f).name, t = f / 30, P: PersonP[] = [], cars: Stage['cars'] = [];
  const w: World = {porta: 0, ponte: 0, acende: 0, numeros: false, barco: false, caminhoes: [], vende: null, lacre: 0, balcao: false, held: []};
  w.ponte = t < R.ponte ? 3 : t < R.buzinas ? 6 : 12; w.barco = t >= R.riqueza;
  if (n === 'venda') {
    const i = Math.min(11, Math.max(0, Math.floor((t - V0) / VP) + 1)), who = CP[i], u = ramp(t, 0.55, 1.25), h: V3 = [16.57, 0.64, 1.48], fica = T('venda', 'nunca');
    w.porta = 1; w.vende = [15.72, 0, 0.62];
    P.push({who: 'youngman', p: [16.06, 0, 1.35], ...act(t, [[0, 'idle', 'grin'], [fica, 'idle', 'smug']]), gaze: t < 0.9 ? [17.1, 1, 1.4] : 'cam', reach: {R: [h[0] - 0.03 - (t < V0 ? 0 : 0.06), h[1] - (t < V0 ? 0 : 0.06) + 0.03 * Math.sin(t * 3), h[2]]}});
    P.push({who, p: [17.1, 0, 1.4], act: 'idle', lf: 99, expr: 'happy', seed: i, gaze: [16.06, 1, 1.35], reach: {L: i ? [16.6, 0.86, 1.47] : [h[0] + 0.08, h[1], h[2]]}} as PersonP);
    if (i === 0) { w.held.push({who: 'youngman', hand: 'R', kind: 'chave', n: 1, k: 1.25, para: {who, hand: 'L', u, arco: 0.22}}, {who, hand: 'L', kind: 'dinheiro', n: 5, para: {who: 'youngman', hand: 'R', u, arco: -0.16}}); }
    else w.held.push({who, hand: 'L', kind: 'chave', n: i + 1, k: 1.25}, {who: 'youngman', hand: 'R', kind: 'dinheiro', n: 5 + Math.round(1.1 * i)});
  }
  if (n === 'mercearia' || n === 'ombros') {
    const b = T('mercearia', 'boca'), q = T('mercearia', '"Um'), o = R.ombros, q2 = T('ombros', '"Só');
    P.push({who: 'youngman', p: [0, 0, 0.55], ...act(t, [[0, 'idle', 'smirk'], [o + 0.1, 'shrug', 'smirk'], [q2, 'talk', 'smirk'], [T('ombros', 'ficar'), 'wink', 'wink']]), talk: t > q2 && t < R.ponte - 0.35, gaze: 'cam'});
    ([['baker', -0.8, 0.05], ['grandma', 0.82, 0.05], ['mechanic', -0.42, -0.95], ['shopper2', 0.45, -1.05], ['kid', 1.05, 0.95 - 0.35]] as [Who, number, number][]).forEach(([who, x, z], i) => { const bk = who === 'baker';
      P.push({who, p: [who === 'kid' ? 1.15 : x, 0, who === 'kid' ? 0.95 : z], ...act(t, bk ? [[0, 'idle', 'surprised'], [b - 0.1, 'idle', 'shock'], [q - 0.1, 'point', 'worried'], [o + 0.3, 'cross', 'neutral']] : [[0, 'idle', 'surprised'], [b - 0.1 + i * 0.05, 'idle', 'shock'], [o + 0.3 + i * 0.07, i % 2 ? 'think' : 'cross', i % 2 ? 'worried' : 'neutral']]), seed: 1.3 * i + 2, dir: bk ? 1 : undefined, talk: bk && t > q && t < T('mercearia', 'morar!",') + 0.5, gaze: [0, 1, 0.55]}); });
  }
  if (n === 'ponte' || n === 'chaves' || n === 'riqueza') {
    const pg = T('chaves', 'ganhavam'), es = T('chaves', 'esperavam.');
    CP.forEach((who, i) => { const tr = Math.floor(i / 6), x = PX + (i % 6 - 2.5) * 1.02 + tr * 0.5, z = 21.75 + tr * 0.95, a = pg + 0.1 + ((i * 5) % 12) * 0.075, k = pop(t, a), up = ramp(t, a - 0.1, a + 0.15) * (1 - ramp(t, es, es + 0.5));
      P.push({who, p: [x, 0, z], ...act(t, [[0, 'idle', 'happy'], [a, 'idle', 'grin'], [es + (i % 4) * 0.12, i % 3 ? 'slump' : 'idle', i % 2 ? 'tired' : 'neutral']]), seed: i * 1.9, gaze: t < es ? 'cam' : [PX, 0.8, 4], reach: {R: [x - 0.4, 0.55 + 0.2 * up, z - 0.1]}} as PersonP);
      if (k > 0) w.held.push({who, hand: 'R', kind: 'chave', n: i + 1, k}); else w.held.push({who, hand: 'R', kind: 'dinheiro', n: 4}); });
  }
  if (n === 'riqueza') {
    const x = carX(t), naBarca = t >= TROCA_BARCO, c = {p: [x, 0, 6.65] as V3, ry: Math.PI, col: '#b23c28', spin: (CX + 14 - x) / 0.36, incl: -0.5, grip: naBarca ? [] : [-0.7, 0.7]}; cars.push(c);
    const wh = (a: number): V3 => [x + 0.13 - 0.17 * Math.cos(a) * 0.48, 1.03 + 0.17 * Math.cos(a) * 0.88, 6.65 - 0.17 * Math.sin(a)];
    if (!naBarca) P.push({who: 'youngman', p: [x + 0.49, 0.245, 6.65], sit: true, inCar: true, view: 'side', dir: 1, act: 'idle', expr: t > C1 - 0.3 ? 'grin' : 'smirk', reach: {L: wh(-0.7), R: wh(0.7)}, look: 0.5} as PersonP);
    else { const b = barcoPose(t), y = b.p[1] + 0.05, lx = 0.2; P.push({who: 'youngman', p: [b.p[0] + lx * Math.cos(b.ry), y, b.p[2] - lx * Math.sin(b.ry)], on: y, view: 'front', act: 'proud', lf: 99, expr: 'smug', gaze: 'cam'} as PersonP); }
  }
  if (n === 'buzinas' || n === 'caminhoes') {
    const bz = T('buzinas', 'buzinas.'), fam = T('caminhoes', 'famílias.'), chv = T('caminhoes', 'chaves.'), fe = T('caminhoes', 'fechadura.'), gr = T('caminhoes', '"Essa'), u = path(t, [[27.35, 16.5, -0.75], [28.45, 16.5, 0.62]]);
    w.porta = n === 'buzinas' ? ramp(t, 26.9, 27.45) : 1 - ramp(t, 34.95, 35.45);
    P.push({who: 'youngman', p: u.p, dist: u.dist, ...act(t, [[0, 'idle', 'closed'], [27.35, 'walk', 'happy'], [28.45, 'idle', 'happy'], [bz + 0.05, 'idle', 'surprised'], [30.2, 'idle', 'shock'], [chv, 'idle', 'worried'], [fe + 0.3, 'idle', 'shock']]), sweat: t > chv, gaze: t > bz && t < FAM ? [16.5, 1, 9] : 'cam', reach: t < FAM ? {R: [u.p[0] + 0.36, 0.62, u.p[2] + 0.1]} : undefined});
    if (t < FAM) w.held.push({who: 'youngman', hand: 'R', kind: 'caneca'});
    const r = falta(t); for (let i = 0; i < 12; i++) { const c: Cam = {p: [PX, 0, PARA + i * 5.4 + r], ry: Math.PI / 2, col: CORES[i], spin: -r / 0.4, grip: GRIP}; w.caminhoes.push(c); if (t < FAM && i < 8) P.push(motorista(c, CP[i])); }
    if (t >= FAM) CP.forEach((who, i) => { const q = LUG[i], s = FAM - 0.35 + (i % 4) * 0.05 + Math.floor(i / 4) * 0.1, m = path(t, [[s, q[0], q[2] + 1.1], [s + 1.35, q[0], q[2]]]), a = chv - 0.35 + ((i * 7) % 12) * 0.04, up = ramp(t, a, a + 0.25), sh = t > gr ? 0.05 * Math.sin(t * 17 + i * 2) : 0, d = q[0] < PX ? 1 : -1;
      P.push({who, p: m.p, dist: m.dist, ...(t < s + 1.35 ? {view: 'back'} : {}), ...act(t, [[0, 'walk', 'happy'], [s + 1.35, 'idle', 'grin'], [fe + 0.35 + (i % 5) * 0.07, 'idle', 'surprised'], [gr - 0.05 + (i % 4) * 0.05, 'idle', i % 2 ? 'rage' : 'angry']]), seed: i * 2.1, talk: t > gr && t < T('caminhoes', 'todos.') + 0.5, gaze: t < gr ? [PX, 1, 0.6] : [PX + d * 1.2, 1, q[2]], reach: {[d > 0 ? 'R' : 'L']: [m.p[0] + d * 0.385, 0.46 + 0.18 * up + sh, m.p[2] + 0.08]}} as PersonP);
      w.held.push({who, hand: d > 0 ? 'R' : 'L', kind: 'chave', n: i + 1, k: 0.95}); });
  }
  if (n === 'caminhoes') policial(t, P, w);
  if (n === 'livro' || n === 'virada' || n === 'queda') {   // caminhões já estacionados na rua, dos dois lados
    for (let i = 0; i < 12; i++) w.caminhoes.push({p: [PX + (i % 2 ? 1 : -1) * (8.2 + Math.floor(i / 2) * 5.5), 0, 6.65], ry: 0, col: CORES[i], spin: 0});
    w.numeros = true;
  }
  if (n === 'livro') {
    const ab = T('livro', 'abriu'), cd = T('livro', 'Cada'), im = T('livro', 'cada', 2), pt = T('livro', 'ponte.');
    P.push({who: 'youngman', p: [16.5, 0, 0.62], act: 'idle', lf: 99, expr: t > cd + 1 ? 'shock' : 'worried', sweat: true, gaze: [16.5, 0.8, 4]} as PersonP);
    CP.forEach((who, i) => P.push({who, p: LUG[i], act: 'idle', lf: 99, expr: i % 2 ? 'surprised' : 'neutral', seed: i * 2.1, gaze: [16.5, 0.8, 4.1], reach: {[LUG[i][0] < PX ? 'R' : 'L']: [LUG[i][0] + (LUG[i][0] < PX ? 0.36 : -0.36), 0.5, LUG[i][2] + 0.08]}} as PersonP)); CP.forEach((who, i) => w.held.push({who, hand: LUG[i][0] < PX ? 'R' : 'L', kind: 'chave', n: i + 1, k: 0.95}));
policial(t, P, w); w.acende = 12 * cl((t - im - 0.75) / (pt + 0.35 - im - 0.75));
  }
  if (n === 'virada' || n === 'queda') {
    const v = n === 'virada', cs = T('queda', 'casa'), pr = T('queda', 'cinco'), i = Math.min(11, Math.max(0, Math.floor((t - DV0) / DVP))), who = CP[i], paga = t >= DV0 + 12 * DVP, nota = 27 - 2 * (i + (t >= DV0 ? 1 : 0));
    w.porta = 1 - ramp(t, cs + 0.05, cs + 0.55); w.lacre = pop(t, cs + 0.6);
    P.push({who: 'youngman', p: [16.5, 0, 0.72], ...act(t, [[0, 'idle', 'shock'], [R.queda - 0.1, 'idle', 'worried'], [cs + 0.2, 'slump', 'sad'], [pr, 'slump', 'worried']]), sweat: t > R.queda, gaze: v ? 'cam' : t < cs ? [17.5, 0.8, 0.9] : t < pr ? [16.5, 1, -1] : [15.6, 0.8, 1], reach: v || paga ? undefined : {R: [16.97, 0.62, 0.86]}});
    const sai = path(t, [[53.35, 17.52, 0.8], [55.15, 19.1, 0.8]]);
    if (!v && t < 55.2) P.push({who, p: sai.p, ...(t > 53.35 ? {dist: sai.dist, act: 'walk'} : {act: 'idle', lf: 99}), expr: 'happy', seed: i, gaze: paga ? [19, 1, 1] : [16.5, 1, 0.8], reach: {L: [sai.p[0] - (t > 53.35 ? 0.2 : 0.46), 0.62, 0.88]}} as PersonP);
    if (!v && !paga) w.held.push({who: 'youngman', hand: 'R', kind: 'dinheiro', n: Math.max(1, nota)}); if (!v && t >= DV0) w.held.push({who, hand: 'L', kind: 'dinheiro', n: 3});
    const c = pop(t, pr - 0.1); P.push({who: 'cop', p: [15.68, 0, 1.02], act: 'idle', lf: 99, expr: t > pr ? 'smug' : 'neutral', gaze: t < pr ? [16.5, 1, 0.7] : 'cam', reach: {L: [15.42, 0.42, 1.14], R: [15.94, 0.42, 1.14]}} as PersonP); if (c > 0) w.held.push({who: 'cop', hand: 'LR', kind: 'cartaz', k: c});
  }
  if (n === 'fim') {
    const m = T('fim', 'mala.'), q = T('fim', '"Tem'), si = T('fim', 'Silêncio.'), so = T('fim', 'sorriu:'), r = T('fim', '"Tem.', 2), u = path(t, [[R.fim - 0.1, 0.35, 1.78], [m - 0.15, -1.08, 1.75]]);
    P.push({who: 'youngman', p: u.p, dist: u.dist, ...act(t, [[0, 'walk', 'sad'], [m - 0.15, 'idle', 'worried'], [q, 'talk', 'fake'], [si, 'idle', 'worried'], [T('fim', 'doze'), 'slump', 'shock']]), talk: t > q - 0.05 && t < T('fim', 'quarto?"') + 0.45, gaze: t < si ? [-1.96, 1.2, 0.9] : [-1.96, 1.2, 0.9], reach: {R: [u.p[0] + 0.19, 0.46, u.p[2] + 0.04]}});
    w.held.push({who: 'youngman', hand: 'R', kind: 'mala'});
    P.push({who: 'baker', p: [-1.96, 0.3, 0.84], on: 0.3, ...act(t, [[0, 'idle', 'neutral'], [si, 'cross', 'neutral'], [so - 0.1, 'proud', 'smug'], [r - 0.05, 'talk', 'smug']]), talk: t > r - 0.05 && t < 64.85, gaze: t > so ? 'cam' : [-1.12, 1, 1.72]});
    ([['grandma', -0.35, 0.2], ['shopper2', 0.45, -0.2], ['mechanic', 0.1, -1.05], ['kid', 0.42, 0.75]] as [Who, number, number][]).forEach(([who, x, z], i) => P.push({who, p: [x, 0, z], act: i % 2 ? 'cross' : 'idle', lf: 99, expr: (['neutral', 'smug', 'surprised', 'neutral'] as Expr[])[i], seed: i * 1.7 + 1, gaze: [-1.12, 1, 1.72]} as PersonP));
  }
  autoGaze(P, []);
  return {people: P, carts: [], extra: [], cars, meters: [], things: {}, clock: 10, nStoryCars: cars.length, w};
}
