// Encenação: quem / o que está onde em cada quadro. Tudo em segundos reais da voz.
import {TOTAL, shotAt, T} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {seq, type PersonP} from '../../engine/chars/rig';
import type {Who, Expr} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {SHOT_REAL as R} from './timeline';
import {CXT, DEGRAU, CAD, PLACA, GUA, CAN, TELL, TELP, PCAD, PPL, FZ, type V3} from './world';
export {TOTAL, shotAt};
export type Held = {who: Who; hand: 'L' | 'R'; kind: 'moeda' | 'recibo' | 'vassoura' | 'fone'; alvo?: V3; c?: string};
type Placa = {p: V3; ry?: number; t: string[]; bg?: string; k?: number; h?: number; pe?: boolean; rz?: number};
export type World = {praia: boolean; cadeira: {p: V3; r?: V3} | null; placas: Placa[]; caes: {p: V3; dir?: 1 | -1; feliz?: boolean; k?: number}[]; guarita: {p: V3; esc?: V3} | null; cancela: {p: V3; a: number; esc?: V3} | null; moedas: {p: V3; r?: number}[]; papel: {p: V3; r: V3} | null; foneL: boolean; foneP: boolean; held: Held[]; recibo?: {p: V3; k: number; ry: number; mao: boolean}; /** força da sombra de contato (1 = normal) */ aoK?: number; cones: V3[]; caixote: V3 | null};
type Carro = CarP & {plate?: string; grip?: number[]; incl?: number};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: Carro[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u;
const ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a)), L3 = (a: V3, b: V3, u: number): V3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
function path(t: number, K: [number, number, number][]) {
  let d = 0; if (t <= K[0][0]) return {p: [K[0][1], 0, K[0][2]] as V3, dist: 0, anda: false};
  for (let i = 1; i < K.length; i++) { const [a, x0, z0] = K[i - 1], [b, x1, z1] = K[i], D = Math.hypot(x1 - x0, z1 - z0); if (t < b) { const u = sm((t - a) / (b - a)); return {p: [L(x0, x1, u), 0, L(z0, z1, u)] as V3, dist: d + D * u, anda: D > 0}; } d += D; }
  const k = K[K.length - 1]; return {p: [k[1], 0, k[2]] as V3, dist: d, anda: false};
}
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
/** peça que cai do alto na palavra e assenta com peso (amassa e volta) */
const cai = (t: number, t0: number, p: V3): {p: V3; esc: V3} | null => { if (t < t0 - 0.42) return null; const u = (t0 - t) / 0.42, y = u > 0 ? 3.6 * (1 - (1 - u) * (1 - u)) : 0, s = u > 0 ? 0 : 0.16 * Math.exp(9 * u * 0.42) * Math.cos(26 * u * 0.42); return {p: [p[0], y, p[2]], esc: [1 + s * 0.5, 1 - s, 1 + s * 0.5]}; };
const EST = ['ESTACIONAMENTO', '1 MOEDA'], SOM = ['SOMBRA', '1 MOEDA'];
/** motorista sentado: quadril no banco, mãos no aro (só com o carro alinhado à rua) */
const aro = (c: V3, s: number, a: number): V3 => [c[0] + s * (-0.13 + 0.17 * Math.cos(a) * 0.48), c[1] + 1.03 + 0.17 * Math.cos(a) * 0.88, c[2] + s * 0.17 * Math.sin(a)];
const drv = (who: Who, c: Carro, expr: Expr, o: Partial<PersonP> = {}): PersonP => { const r = c.ry ?? 0, s = Math.cos(r) >= 0 ? 1 : -1, reto = Math.abs(Math.sin(r)) < 0.05; return {who, p: [c.p[0] - 0.49 * Math.cos(r), c.p[1] + 0.245, c.p[2] + 0.49 * Math.sin(r)], sit: true, inCar: true, act: 'idle', expr, ...(reto ? {view: 'side', dir: s as 1 | -1, reach: {L: aro(c.p, s, -0.7), R: aro(c.p, s, 0.7)}} : {}), ...o} as PersonP; };
const CORES = ['#b23c28', '#2f6f96', '#3f8a6a', '#e0a030', '#5a6f8a', '#8a4a34', '#7a2f4a'];
/** nó: carros atravessados, sem encostar um no outro */
export const NO: [number, number, number, number, Who][] = [[-1.34, 10.09, -0.005, 0, 'shopper2'], [4.19, 11.20, 1.577, 1, 'mechanic'], [1.30, 13.00, 1.200, 3, 'youngwoman'], [-2.60, 13.40, 2.500, 4, 'magee'], [9.73, 13.68, -1.799, 2, 'rancher'], [2.02, 16.42, 0.249, 6, 'shopper'], [-3.00, 16.90, 0.000, 1, 'oldman'], [7.60, 11.20, 1.570, 6, 'cop'], [7.10, 16.60, 2.980, 0, 'florista'], [-7.90, 15.00, -1.082, 2, 'pescador']];
export const PREFX = -0.35, PREFZ = 10.0;
export function stage(f: number): Stage {
  const n = shotAt(f).name, t = f / 30, P: PersonP[] = [], cars: Carro[] = [];
  const w: World = {praia: n === 'praia' || n === 'placa', cadeira: {p: CAD}, placas: t < R.prefeito ? [{p: PLACA, t: EST, k: 0.88}] : [], caes: [], guarita: null, cancela: null, moedas: [], papel: null, foneL: false, foneP: false, held: [], cones: [], caixote: null};
  const V = T('guarita', 'guarita.'), CN = T('guarita', 'cancela.');
  if (t >= R.prefeito) { w.guarita = {p: GUA}; w.cancela = {p: CAN, a: 1.32}; }
  if (n === 'cadeira') { w.cadeira = {p: CAD, r: [0, Math.PI, 0]}; // câmera do lado das lojas: a rua e os carros ficam atrás dele
    const m = T('cadeira', 'moeda.'), td = T('cadeira', 'Todo'), pl = T('cadeira', 'placa:'), bo = T('cadeira', 'boné'), palma: V3 = [CAD[0] + 0.42, 0.74, CAD[2] - 0.22];
    const QUEDA = [m + 0.12, T('cadeira', 'pagou.') + 0.1, 99];
    P.push({who: 'guarda', p: [CAD[0], 0, CAD[2] - 0.02], sit: true, ...act(t, [[0, 'idle', 'smug'], [bo - 0.1, 'idle', 'happy'], [m, 'idle', 'grin']]), gaze: t < m - 0.4 ? 'cam' : [1.5, 1, 7.4], reach: {L: palma, R: t > pl - 0.35 && t < pl + 0.75 ? [CAD[0] - 0.44, 0.92, CAD[2] - 0.12] : [CAD[0] - 0.34, 0.6, CAD[2] - 0.2], kR: 1}} as PersonP);
    (['shopper2', 'youngwoman', 'magee'] as Who[]).forEach((who, i) => { // cada um dá um passo, solta a moeda e sai pela rua
      const u = path(t, i === 0 ? [[2.0, 2.6, 7.5], [4.4, 1.22, 7.5], [QUEDA[0] + 0.2, 1.22, 7.5], [QUEDA[0] + 0.95, 1.5, 8.35], [QUEDA[0] + 2.6, 3.0, 8.5]] : [[1.6, 2.7 + i * 0.75, 7.5], [4.6 + i * 0.3, 1.22 + i * 0.72, 7.5], [m + 0.0 + i * 0.2, 1.22 + i * 0.72, 7.5], [m + 0.7 + i * 0.35, 1.22 + (i - 1) * 0.72, 7.5]]), solta = t > QUEDA[i], ex = ramp(t, QUEDA[i] - 0.45, QUEDA[i] - 0.1) * (1 - ramp(t, QUEDA[i] + 0.1, QUEDA[i] + 0.35)), mao: V3 = [L(u.p[0] - 0.28, CAD[0] + 0.52, ex), L(0.55, 1.0, ex), L(u.p[2] - 0.1, CAD[2] - 0.22, ex)];
      P.push({who, p: u.p, dist: u.dist, act: u.anda ? 'walk' : 'idle', lf: 99, expr: solta ? 'happy' : 'neutral', seed: i * 2 + 1, gaze: [CAD[0], 1, CAD[2]], reach: {R: mao, kR: ex}} as PersonP);
      if (t > QUEDA[i] - 0.5 && !solta) w.held.push({who, hand: 'R', kind: 'moeda'}); const q = t - QUEDA[i]; if (q >= 0 && q < 0.22) w.moedas.push({p: [CAD[0] + 0.5 - 0.08 * q / 0.22, 1.0 - 4.9 * q * q, CAD[2] - 0.24], r: q * 14}); });
    const ch = (x1: number, t1: number) => x1 - 9 * Math.pow(1 - cl(t / t1), 2); [[0.9, 9.75, 0, 'grandma', 0.01], [5.7, 9.75, 1, 'florista', 0.01], [-4.0, 9.75, 3, 'rancher', 3.0]].forEach(([x, z, c, who, t1]: any) => { const xx = ch(x, t1), k: Carro = {p: [xx, 0, z], ry: 0, col: CORES[c], spin: xx / 0.36, incl: -0.5, grip: [-0.7, 0.7]}; cars.push(k); P.push(drv(who, k, 'neutral', {seed: x})); });
  }
  if (n === 'padeiro' || n === 'cuida' || n === 'guarita') {
    const es = T('padeiro', 'estranhou:'), de = T('padeiro', '"De'), so = T('padeiro', 'sorriu:'), q2 = T('padeiro', '"De', 2), va = T('cuida', 'Varria'), ca = T('cuida', 'calçada,'), vg = T('cuida', 'vaga,'), sb = T('cuida', 'sabia'), co = T('cuida', 'cachorro.');
    const b = path(t, [[R.padeiro - 0.8, -2.35, 7.1], [es, -1.2, 7.62]]);
    P.push({who: 'padeiro', p: b.p, dist: b.dist, ...act(t, [[0, 'walk', 'worried'], [es, 'cross', 'worried'], [de, 'talk', 'worried'], [so, 'cross', 'smirk'], [T('padeiro', 'dela."'), 'cross', 'surprised']]), talk: t > de && t < so - 0.25, gaze: [0.2, 1, 7.9]} as PersonP);
    const g = path(t, [[va - 0.75, 0.15, 7.95], [vg - 0.95, 1.9, 7.3], [vg - 0.25, 3.1, 7.55], [sb - 0.35, 3.1, 7.55], [co - 0.2, 4.65, 7.2], [V - 0.1, 4.65, 7.2], [CN + 0.1, 1.55, 7.5]]);
    const varre = t > va - 0.75 && t < vg - 0.95, vaga = t > vg - 0.35 && t < sb - 0.3, afaga = t > co - 0.45 && t < V - 0.3, osc = 0.17 * Math.sin((t - va) * 8.5);
    P.push({who: 'guarda', p: g.p, dist: g.dist, ...(g.anda && t > V - 0.1 ? {corre: [-1, 0.1] as [number, number]} : {}), ...act(t, [[0, 'idle', 'happy'], [so, 'proud', 'smug'], [q2, 'talk', 'smug'], [va - 0.75, 'walk', 'happy'], [vg - 0.35, 'idle', 'proud'], [sb - 0.35, 'walk', 'happy'], [co - 0.2, 'idle', 'happy'], [V - 0.1, 'walk', 'happy'], [CN + 0.1, 'proud', 'proud']]), talk: t > q2 && t < R.cuida - 0.3, gaze: t < so ? [-1.2, 1, 7.6] : t < R.cuida ? 'cam' : afaga ? [5.2, 0.6, 7.3] : t > CN - 0.2 ? 'cam' : [g.p[0] + 1.5, 0.6, 8.2],
      reach: varre ? {R: [g.p[0] + 0.2, 0.72, g.p[2] + 0.22], L: [g.p[0] - 0.02, 0.9, g.p[2] + 0.2]} : vaga ? {R: [g.p[0] + 0.36, 1.0 + 0.03 * Math.sin(t * 9), g.p[2] + 0.12], L: [g.p[0] - 0.34, 0.62, g.p[2]]} : afaga ? {R: [g.p[0] + 0.36, 0.72 + 0.02 * Math.sin(t * 11), g.p[2] + 0.14]} : undefined} as PersonP);
    if (varre) w.held.push({who: 'guarda', hand: 'R', kind: 'vassoura', alvo: [g.p[0] + 0.52 + osc, 0.02, g.p[2] + 0.42]});
    const dx = 5.22 + 1.2 * (1 - ramp(t, sb - 0.2, co - 0.5)); if (t > R.cuida) w.caes.push({p: [dx, 0, 7.38], dir: -1, feliz: t > sb});
    if (t < V - 0.1) w.cones = [[2.35, 0, 8.75], [3.9, 0, 8.75]];   // vaga guardada
    if (t > V - 0.36) { const u = ramp(t, V - 0.36, V + 0.02), e = L(0.88, 0.5, u); w.placas = t < V + 0.02 ? [{p: [L(PLACA[0], GUA[0], u), L(0, 2.02 - 1.02 * e, u) + 0.9 * u * (1 - u), L(PLACA[2], GUA[2] + 0.6, u)], t: EST, k: e}] : []; }
    const G = cai(t, V, GUA), C = cai(t, CN, CAN); if (G) w.guarita = G; if (C) w.cancela = {...C, a: L(1.32, 0, ramp(t, CN + 0.05, CN + 0.5))};
  }
  if (n === 'prefeito') {
    const pa = T('prefeito', 'parou'), ru = T('prefeito', 'rua'), en = T('prefeito', 'enfiou'), bl = T('prefeito', 'bolso...'), pg = T('prefeito', 'pagou.'), re = T('prefeito', 'recibo.'), x = PREFX - 7.5 * Math.pow(1 - cl((t - R.prefeito + 0.35) / (pa + 0.55 - R.prefeito + 0.35)), 2);
    const k: Carro = {p: [x, 0, PREFZ], ry: 0, col: '#1b2f55', spin: x / 0.36, incl: -0.5, grip: t < en - 0.2 ? [-0.7, 0.7] : [-0.7]}; cars.push(k);
    w.caixote = CXT; w.cancela = {p: CAN, a: 1.25 * ramp(t, pg + 0.35, pg + 0.95)};
    // recibo: sai da mão dele, passa para a mão do prefeito e para em cima da porta, de frente para a câmera
    const RY = -0.26, tr = pg + 0.72, rA: V3 = [-0.2, 1.0, 9.2], rB: V3 = [-0.5, 1.14, 10.34], ur = ramp(t, tr, tr + 0.42), r0 = L3(rA, rB, ur), rp: V3 = [r0[0] + 0.12 * Math.sin(Math.PI * ur), r0[1] + 0.5 * Math.sin(Math.PI * ur), r0[2]], canto = (s: number, h: number): V3 => [rp[0] + s * 0.2 * Math.cos(RY), rp[1] + h, rp[2] - s * 0.2 * Math.sin(RY) + 0.02]; w.aoK = 1 - 0.8 * ramp(t, pg + 0.2, pg + 0.75); if (t > pg + 0.35) w.recibo = {p: [rp[0], rp[1] - 0.19, rp[2]], k: 1.6 * ramp(t, pg + 0.3, pg + 0.55), ry: RY, mao: t > tr + 0.02};
    const D: V3 = [x - 0.49, 0.245, PREFZ], enc: V3 = [-0.38, 1.24, 9.4], bolso: V3 = [D[0] + 0.14, 0.82, D[2] + 0.12], h = t < en - 0.2 ? aro(k.p, 1, 0.7) : t < bl + 0.35 ? L3(aro(k.p, 1, 0.7), bolso, ramp(t, en - 0.2, en + 0.25)) : t < pg + 0.35 ? L3(bolso, enc, ramp(t, bl + 0.35, pg - 0.05)) : L3(enc, canto(-0.95, -0.14), ramp(t, tr - 0.3, tr)), solta = t > pg + 0.02, q = t - pg - 0.02;
    P.push({who: 'prefeito', p: D, sit: true, inCar: true, view: 'side', dir: 1, ...act(t, [[0, 'idle', 'smug'], [pa + 0.3, 'idle', 'surprised'], [ru, 'idle', 'angry'], [en, 'idle', 'neutral'], [pg, 'idle', 'happy']]), reach: {L: aro(k.p, 1, -0.7), R: h}, gaze: [0.4, 1.1, 8.7]} as PersonP);
    if (t > bl + 0.3 && !solta) w.held.push({who: 'prefeito', hand: 'R', kind: 'moeda'}); if (q >= 0 && q < 0.16) w.moedas.push({p: [-0.33 + 0.5 * q, 1.22 - 4.9 * q * q, 9.34 - 1.0 * q], r: q * 14});
    const da = ramp(t, bl + 0.3, pg - 0.1), dr = t > pg + 0.35, G0: V3 = [CXT[0], DEGRAU, CXT[2]], gl: V3 = dr && t < tr + 0.05 ? canto(0.6, 0.1) : L3([-0.16, 0.95, 8.8], [-0.24, 1.08, 9.12], da);
    P.push({who: 'guarda2', p: G0, on: DEGRAU, ...act(t, [[0, 'idle', 'neutral'], [ru, 'idle', 'worried'], [pg + 0.05, 'idle', 'grin'], [re, 'proud', 'smug']]), sweat: t > ru && t < pg, gaze: t > re + 0.3 ? 'cam' : [D[0], 1.2, D[2]], reach: {L: gl}} as PersonP);
    ([['padeiro', -1.75, 6.6], ['woman', -2.75, 5.7], ['shopper', 1.75, 6.4], ['kid', 1.2, 7.35], ['grandma', 3.1, 6.2], ['mechanic', -3.7, 6.8]] as [Who, number, number][]).forEach(([who, px, z], i) => P.push({who, p: [px, 0, z], act: 'idle', lf: 99, expr: t < pa + 0.3 ? 'neutral' : t < pg + 0.1 ? 'shock' : (['grin', 'happy', 'surprised', 'grin', 'happy', 'surprised'] as Expr[])[i], seed: i * 1.7, gaze: [-0.4, 1.1, 9.6]} as PersonP));
  }
  if (n === 'vazia' || n === 'no' || n === 'telefone') {
    const v = t - R.vazia; if (n === 'vazia') w.papel = {p: [-2.6 + 1.25 * v + 0.2 * Math.sin(v * 3), 0.3 + 0.24 * Math.sin(v * 2.4) + 0.1 * v, 7.9 + 0.3 * Math.sin(v * 1.7)], r: [v * 2.1, v * 3.1, v * 1.3]};
    if (t > 1066 / 30) NO.forEach(([xf, z, r, c, who], i) => { const x = i ? xf : xf - 8 * Math.pow(1 - cl((t - R.no - 0.55) / 1.5), 2); const k: Carro = {p: [x, 0, z], ry: r, col: CORES[c], spin: 0, incl: -0.5}; cars.push(k); P.push(drv(who, k, (['angry', 'rage', 'shock'] as Expr[])[i % 3], {seed: i * 1.3, gaze: [x + (i % 2 ? 3 : -3), 1, z + 1], talk: i % 2 === 0})); });
    if (n !== 'vazia') ([['padeiro', -2.6, 6.9, 'shrug', 'shock'], ['cop', 3.0, 7.4, 'wave', 'worried']] as [Who, number, number, any, Expr][]).forEach(([who, x, z, a, e], i) => { if (who !== 'cop' && t < 41) P.push({who, p: [x, 0, z], act: a, lf: 99, expr: e, seed: i, gaze: [0, 1, 11]} as PersonP); });
  }
  if (n === 'telefone' || n === 'no') {
    const ma = T('telefone', '"Mandem'), ap = T('telefone', 'prefeitura', 2), no = T('telefone', '"Nosso?'), el = T('telefone', 'Ele'), si = T('telefone', 'Silêncio.');
    w.foneL = true; w.foneP = t > T('telefone', 'prefeitura') || n === 'telefone'; const lp: V3 = [-2.25, 0, 3.25], pp: V3 = [16.05, 0, 3.3];
    P.push({who: 'woman', p: lp, ...act(t, [[0, 'idle', 'worried'], [ma - 0.1, 'talk', 'rage'], [ap - 0.2, 'idle', 'worried'], [si - 0.2, 'idle', 'shock']]), talk: t > ma - 0.1 && t < ap - 0.2, gaze: 'cam', reach: {R: [lp[0] + 0.33, 1.02, lp[2] + 0.08], L: t > ma - 0.1 && t < ap - 0.2 ? [lp[0] - 0.4, 0.95 + 0.1 * Math.sin(t * 13), lp[2] + 0.1] : [lp[0] - 0.26, 0.55, lp[2] + 0.05]}} as PersonP); w.held.push({who: 'woman', hand: 'R', kind: 'fone', alvo: [TELL[0] - 0.12, TELL[1] + 0.06, TELL[2]]});
    P.push({who: 'professora', p: pp, ...act(t, [[0, 'idle', 'neutral'], [no - 0.1, 'talk', 'surprised'], [el, 'talk', 'worried'], [si - 0.25, 'idle', 'shock']]), talk: t > no - 0.1 && t < si - 0.3, gaze: 'cam', reach: {L: [pp[0] - 0.33, 1.02, pp[2] + 0.08], R: t > no ? [pp[0] + 0.36, 0.95 + 0.05 * Math.sin(t * 9), pp[2] + 0.1] : [pp[0] + 0.28, 0.9, pp[2] + 0.1]}} as PersonP); w.held.push({who: 'professora', hand: 'L', kind: 'fone', alvo: [TELP[0] + 0.1, TELP[1] + 0.06, TELP[2]], c: '#7a1f1a'});
  }
  if (n === 'virada') {
    const so = T('virada', 'Só'), cada = T('virada', 'cada'), ou = T('virada', 'outro.');
    P.push({who: 'professora', p: [16.05, 0, 3.3], act: 'idle', lf: 99, expr: 'shock', gaze: 'cam'} as PersonP);
    P.push({who: 'woman', p: [-0.72, 0, 7.75], ...act(t, [[0, 'idle', 'worried'], [cada, 'idle', 'angry'], [ou + 0.1, 'idle', 'shock']]), gaze: [1.6, 1, 8], reach: {R: [-0.3, 0.98, 7.87], kR: ramp(t, cada - 0.1, cada + 0.35)}} as PersonP);
    P.push({who: 'prefeito', p: [1.32, 0, 7.75], ...act(t, [[0, 'idle', 'worried'], [cada + 0.4, 'idle', 'angry'], [ou + 0.1, 'idle', 'shock']]), gaze: [-1, 1, 8], reach: {L: [0.9, 0.98, 7.87], kL: ramp(t, cada + 0.3, cada + 0.75)}} as PersonP); void so;
  }
  if (w.praia) {
    const ab = T('praia', 'abriu'), cd = T('praia', 'cadeira.'), fi = T('placa', 'fincou'), sb = T('placa', '"Sombra,'), sent = t >= sb - 0.2, gx: V3 = [PCAD[0] - 0.7, 0, PCAD[2] + 0.12], y = 0.42 * (1 - ramp(t, ab - 0.05, ab + 0.4)), u = ramp(t, fi - 0.35, fi + 0.12), py = t < fi - 0.35 ? 0.15 * ramp(t, fi - 0.75, fi - 0.38) : L(0.15, -0.12, u * u);
    w.cadeira = {p: [PCAD[0], y, PCAD[2]], r: [-0.5 * y, 0, 0.5 * y]}; w.placas = [{p: [PPL[0], py, PPL[2]], t: SOM, bg: '#a8341f', pe: false, k: 0.85, h: 1.24, rz: 0.06 * (1 - u)}];
    P.push({who: 'guarda3', p: sent ? [PCAD[0], 0, PCAD[2] + 0.02] : gx, sit: sent, ...act(t, [[0, 'idle', 'happy'], [cd, 'idle', 'proud'], [fi, 'idle', 'grin'], [sb - 0.2, 'idle', 'smug'], [T('placa', 'uma', 2) - 0.05, 'wink', 'wink']]), gaze: t < cd ? [PCAD[0], 0.6, PCAD[2]] : 'cam', reach: sent ? {L: [PCAD[0] - 0.36, 0.62, PCAD[2] + 0.2]} : {R: [PCAD[0] - 0.24, 0.92, PCAD[2] - 0.08], L: [PPL[0] + 0.2, py + 0.84, PPL[2] + 0.06]}} as PersonP);
    ([['shopper', -2.4, 2.75, 'grin'], ['kid', 1.75, 3.75, 'grin'], ['mechanic', 3.5, 2.7, 'grin'], ['grandma', -4.9, 3.4, 'surprised'], ['youngwoman', -1.2, 0.5, 'grin'], ['magee', 1.6, -1.2, 'surprised'], ['rancher', 5.6, 3.2, 'grin'], ['florista', 3.0, 0.4, 'grin'], ['oldman', -3.4, -1.5, 'surprised'], ['shopper2', 6.4, 0.4, 'grin'], ['woman_b', 0.6, -2.7, 'grin'], ['man_b', -5.6, 0.5, 'grin']] as [Who, number, number, Expr][]).forEach(([who, x, z, e], i) => P.push({who, p: [x, 0, z], act: i % 4 === 3 ? 'wave' : 'idle', lf: 99, expr: e, seed: i * 1.7, gaze: [PCAD[0] - 0.4, 1, PCAD[2] + 1.5]} as PersonP));
  }
  void FZ; autoGaze(P, []);
  return {people: P, carts: [], extra: ['semluz'], cars, meters: [], things: {}, clock: 10, nStoryCars: cars.length, w};
}
