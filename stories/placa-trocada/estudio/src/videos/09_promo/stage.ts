// Encenação do promo: quem / o que está onde em cada quadro, em segundos reais da voz.
import {TOTAL, shotAt, T} from '../../engine/core/clock';
import {seq, type PersonP} from '../../engine/chars/rig';
import type {Expr, Who} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {SHOT_REAL as R} from './timeline';
import {TEL, BOCA, PC_P, PR_P, type V3} from './world';
export {TOTAL, shotAt};
type Pc = {p: V3; r?: V3; k?: number};
export type World = {lugar: 'quarto' | 'rua' | 'pele' | 'mar' | 'sala'; tel: {p: V3; ry: number} | null; pc: number; pr: number; fum: {p: V3; u: number; w?: number; k?: number}[]; chat: {k: number; estado: 0 | 1 | 2; portal: number} | null; caixa: Pc | null; casa: Pc | null; casa2: Pc | null; arvore: Pc | null; cine: Pc | null; leg: Pc | null; pouso: number; baleia: {p: V3; r: V3; k: number} | null; barco: V3 | null; remo: {a: V3; b: V3} | null; vira: number; aoK?: number};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
export const HEROI: Who = 'youngman';
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u, ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a)), L3 = (a: V3, b: V3, u: number): V3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
const pop = (u: number) => { u = cl(u); return u < 1 ? 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2 : 1; };
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
const mao = (p: V3, sx: number, h: number, A = 0, n = 0.1): V3 => { const a = A * Math.PI / 180; return [p[0] + sx * Math.cos(a) + n * Math.sin(a), p[1] + h, p[2] - sx * Math.sin(a) + n * Math.cos(a)]; };
export const VOO = 0.6;
/** sai do portal, faz o arco e assenta no chão com um quique amortecido */
const voa = (t: number, a: number, q: V3, ry = 0, gira = 1, alt = 1.0, fk = 1): Pc | null => { const u = (t - a) / VOO; if (u <= 0) return null; const e = cl(u), s = t - a - VOO, qk = s > 0 ? 0.1 * Math.exp(-s * 9) * Math.abs(Math.sin(s * 13)) : 0; return {p: [L(BOCA[0], q[0], e), L(BOCA[1], 0, e * e) + alt * 4 * e * (1 - e) * 0.55 + qk, L(BOCA[2], q[2], e) + 1.5 * e * (1 - e)], r: [0, ry + gira * 1.1 * (1 - e) ** 2, 0.5 * gira * (1 - e) * e * 2], k: fk * (0.15 + 0.85 * sm(e * 1.4))}; };
export function stage(f: number): Stage {
  const n = shotAt(f).name, t = f / 30, P: PersonP[] = [], cars: CarP[] = [], add = (o: any) => P.push(o as PersonP);
  const w: World = {lugar: n === 'rua' ? 'rua' : n === 'abelha' ? 'pele' : n === 'baleia' ? 'mar' : n === 'armadura' ? 'sala' : 'quarto', tel: null, pc: 0, pr: 0, fum: [], chat: null, caixa: null, casa: null, casa2: null, arvore: null, cine: null, leg: null, pouso: 0, baleia: null, barco: null, remo: null, vira: 0};
  if (n === 'gancho') { const fe = T('gancho', 'feito'), ce = T('gancho', 'celular.'), p: V3 = [0, 0, 0.6]; w.tel = {p: TEL.p, ry: -0.12};
    const borda: V3 = [TEL.p[0] - TEL.w / 2 - 0.005, 0.8, TEL.p[2] + 0.03], ap = ramp(t, fe - 0.2, fe + 0.15), b = 0.03 * Math.sin(t * 8);
    add({who: HEROI, p, ...act(t, [[0, 'idle', 'surprised'], [fe - 0.15, 'idle', 'surprised'], [ce + 0.5, 'idle', 'grin']]), talk: t < 1.5, gaze: 'cam', reach: {R: borda, L: L3(mao(p, -0.34, 1.02 + b), mao(p, -0.3, 0.72 + b * 0.5), ap)}, hand: {L: 'open'}}); }
  if (n === 'problema') { const a = T('problema', 'gamer,') + 0.5, b = T('problema', 'desenhar,') + 0.55, p: V3 = [0, 0, 0.75], an = T('problema', 'animar.') + 0.4;
    w.pc = t < a + 0.2 ? 0.92 : 0; w.pr = t < b + 0.2 ? 1 : 0; w.fum = [{p: PC_P, u: (t - a) / 1.15, w: 0.72}, {p: PR_P, u: (t - b) / 1.15, w: 0.62}];
    const bal = 0.5 * Math.sin((t - R.problema) * 8.5) * (t < an ? 1 : 1 - ramp(t, an, an + 0.25)), abre = ramp(t, R.problema + 0.2, R.problema + 0.6), h = 0.86 + 0.02 * Math.sin(t * 5);
    add({who: HEROI, p, ...act(t, [[0, 'idle', 'worried'], [a, 'idle', 'surprised'], [a + 0.6, 'idle', 'sad'], [b, 'idle', 'surprised'], [an, 'idle', 'grin']]), look: bal, reach: {L: mao(p, -0.36, h), R: mao(p, 0.36, h), kL: abre, kR: abre}, hand: {L: 'open', R: 'open'}}); }
  if (n === 'solucao') { const jo = T('solucao', 'joguei'), cla = T('solucao', 'Claude,'), tu = T('solucao', 'tudo:'), pe = T('solucao', 'personagem,'), ce = T('solucao', 'cenário,'), ca = T('solucao', 'câmera,'), le = T('solucao', 'legenda.'), p: V3 = [0, 0, 1.4];
    const sol = T('solucao', 'skills') + 0.15, che = cla + 0.02, u = cl((t - sol) / (che - sol)), prep = ramp(t, jo, jo + 0.3), lanca = ramp(t, sol - 0.16, sol), m: V3 = L3(L3([0.04, 0.66, 1.66], [0.02, 0.6, 1.66], prep), [0.5, 0.98, 1.62], lanca), c0: V3 = [0.5, 0.98, 1.62], mR: V3 = [m[0] + L(0.235, 0.07, lanca), m[1] - 0.2 * lanca, m[2] + 0.1 + 0.1 * Math.sin(lanca * 3.1416)], mL: V3 = [m[0] - 0.235, m[1], m[2] + 0.1];
    const portal = ramp(t, che - 0.35, che - 0.05) * (1 + 0.07 * Math.sin(t * 9)) * (0.82 + 0.18 * (1 - ramp(t, le + 0.5, le + 0.9)));
    w.chat = {k: pop((t - R.solucao) / 0.01), estado: t < che ? 0 : t < tu + 0.2 ? 1 : 2, portal}; if (t < che) w.caixa = u <= 0 ? {p: m, r: [0, 0, 0], k: 0.88} : {p: [L(c0[0], BOCA[0], u) + 0.16 * Math.sin(Math.PI * Math.min(1, u / 0.4)), L(c0[1], BOCA[1], u) + 3.9 * u * (1 - u), L(c0[2], BOCA[2] + 0.1, Math.pow(u, 1.35))], r: [0, 0.35 * Math.sin(u * 6.283), 0.2 * Math.sin(u * 3.14)], k: 0.88 - 0.62 * ramp(u, 0.72, 1)};
    const v = t > tu - 0.1, d = (a: number, h = 0.7) => ({u: (t - a - VOO) / h});
    const q = voa(t, pe - 0.25, [-0.68, 0, 0.2], 0, 0, 1.1); if (q) { const ch = t > pe - 0.25 + VOO; add({who: 'woman', p: [q.p[0], q.p[1], q.p[2]], chao: -0.0, ...act(t, [[0, 'cheer', 'grin'], [pe + 0.75, 'wave', 'grin']]), gaze: 'cam', ...(ch ? {} : {bg: false})}); w.fum.push({p: [-0.74, -0.68, 0.3], w: 0.4, k: 0.5, ...d(pe - 0.25)}); }
    w.casa = voa(t, ce - 0.25, [-1.2, 0, -0.6], 0.25, 1, 1, 1.2); w.casa2 = voa(t, ce - 0.05, [1.3, 0, -0.64], -0.3, -1, 1, 1.15); w.arvore = voa(t, ce + 0.15, [0.24, 0, -0.6], 0, 1, 1, 1); w.fum.push({p: [-1.1, -0.68, -0.2], w: 0.5, k: 0.5, ...d(ce - 0.25)}, {p: [1.1, -0.68, -0.2], w: 0.5, k: 0.5, ...d(ce - 0.05)});
    w.cine = voa(t, ca - 0.25, [0.72, 0, 0.5], -0.6, -1); w.leg = voa(t, le - 0.25, [-0.5, 0, 1.1], 0.1, 1, 1.3, 0.8);
    const fest = ramp(t, tu - 0.1, tu + 0.25), b = 0.04 * Math.sin(t * 8), alto = ramp(t, le - 0.1, le + 0.3);
    add({who: HEROI, p, ...act(t, [[0, 'idle', 'smirk'], [sol - 0.1, 'idle', 'grin'], [che, 'idle', 'surprised'], [tu, 'idle', 'grin'], [ca - 0.1, 'idle', 'surprised'], [le, 'idle', 'grin']]), talk: t > R.solucao + 0.2 && t < che, gaze: t < jo ? 'cam' : t < tu - 0.1 ? [BOCA[0], 1.4, BOCA[2]] : 'cam', reach: {R: t < sol ? mR : L3(L3([0.57, 0.78, 1.72], mao(p, 0.38, 0.84 + b), ramp(t, sol + 0.1, sol + 0.5)), mao(p, 0.4, 1.12 + b), alto), L: t < sol - 0.16 ? mL : L3(L3([-0.215, 0.6, 1.76], mao(p, -0.32, 0.7), ramp(t, sol - 0.16, sol + 0.2)), L3(mao(p, -0.38, 0.84 - b), mao(p, -0.4, 1.12 - b), alto), fest)}, hand: {R: t < sol ? 'open' : 'open', L: 'open'}}); void v; void BOCA; }
  if (n === 'rua') { const u = t - R.rua, x = 3.2 + 0.55 * u; add({who: 'woman', p: [x, 0, 9.1], dist: 0.55 * u, act: 'walk', expr: 'shock', view: 'front', gaze: 'cam'}); add({who: 'preacher', p: [-1.2 + 0.7 * u, 0, 8.55], dist: 0.7 * u, act: 'walk', expr: 'smug', view: 'front', gaze: 'cam'}); }
  if (n === 'abelha') w.pouso = 0;
  if (n === 'baleia') { const u = t - R.baleia, s = ramp(u, -0.5, 1.2); w.baleia = {p: [0.2, L(-0.9, 1.5, s), -2.9], r: [0.12, 0.25, -0.24], k: 1.0}; const by = -0.06 + 0.03 * Math.sin(t * 4), b: V3 = [-0.1, by, 1.2], q: V3 = [b[0] - 0.05, by + 0.24 - 0.425, b[2] - 0.08], m = mao(q, 0.34, 0.92, 4); w.barco = b; w.remo = {a: [m[0], m[1] + 0.15, m[2]], b: [b[0] + 0.5, -0.12, b[2] + 0.55]}; add({who: 'pescador', p: q, chao: q[1], sit: true, act: 'idle', expr: 'shock', gaze: 'cam', reach: {R: m, L: mao(q, -0.33, 1.05 + 0.04 * Math.sin(t * 15), 4)}, hand: {L: 'open'}}); }
  if (n === 'armadura') { const u = t - R.armadura; w.vira = 0.5 * ramp(u, 0.15, 0.6); add({who: 'kid', p: [0.64, 0, 0.8], act: 'idle', expr: 'shock', gaze: 'cam', reach: {L: [0.43, 0.62 + 0.02 * Math.sin(t * 20), 0.9], R: [0.85, 0.62 + 0.02 * Math.cos(t * 20), 0.9]}, hand: {L: 'open', R: 'open'}}); }
  if (n === 'cta') { const li = T('cta', 'link'), sa = T('cta', 'sabe'), p: V3 = [0.34, 0, 1.0]; const ap = ramp(t, li - 0.25, li + 0.05), b = t < 29 ? 0.05 * Math.sin((t - li) * 7.5) * ap : 0, g = 0.02 * Math.sin(t * 5);
    add({who: HEROI, p, ...act(t, [[0, 'idle', 'grin'], [li - 0.2, 'idle', 'happy'], [li + 1.6, 'idle', 'grin'], [sa, 'idle', 'wink'], [sa + 0.9, 'idle', 'grin']]), talk: t < li + 1.2, gaze: 'cam', reach: {L: L3(mao(p, -0.36, 0.95 + g), mao(p, -0.36, 0.54 + b), ap), R: mao(p, 0.29, 0.62)}, hand: {L: ap > 0.4 ? 'point' : 'open'}}); }
  return {people: P, carts: [], extra: ['semluz'], cars, meters: [], things: {} as Things, clock: t, nStoryCars: 0, w};
}
