// Encenação do promo 2: quem / o que está onde em cada quadro, em segundos reais da voz.
import {TOTAL, shotAt, T} from '../../engine/core/clock';
import {seq, type PersonP} from '../../engine/chars/rig';
import type {Expr, Who} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {SHOT_REAL as R, END_REAL} from './timeline';
import {H0, H1, H2, H3, CARRO_X, CARRO_Z, VAGA, PC_P, PR_P, CI_P, noChat, type V3} from './world';
import {BOCA} from '../09_promo/world';
export {TOTAL, shotAt};
export const HEROI: Who = 'youngman';
export type CarroP = {p: V3; ry: number; spin: number; c1: string; c2: string; /** pintura: 0 = c1, 1 = c2, varrendo da frente para trás */ tinta: number; /** 0 inteiro, 1 desmontado */ x: number};
export type CubosP = {id: string; p: V3; ry?: number; dim: V3; y0?: number; cols: string[]; n: number; lado: number; u: number; modo: 'explode' | 'sobe' | 'monta'};
export type World = {wt: number; nub: number; chuva: number; gel: number; molha: number; raio: number; bolt: number; cz: [number, number]; czC: V3; cor: [number, number]; corC: V3; isento: [V3, number][]; blocos: number; carro: CarroP | null; cubos: CubosP[]; pc: number; pr: number; ci: number; janelas: {id: number; p: V3; k: number; u: number}[]; chat: {k: number; estado: 0 | 1 | 2; portal: number; /** 1 = aberta, 0 = sugada pelo portal */ some: number} | null; caixa: {p: V3; r: V3; k: number} | null; fum: {p: V3; u: number; w?: number; k?: number}[]; fone: {p: V3; icone: 0 | 1 | 2; k: number} | null; guarda: {p: V3; r: V3} | null; jornais: {p: V3; r: V3}[]; sol: number; aoK?: number};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u, ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a)), L3 = (a: V3, b: V3, u: number): V3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
const pop = (u: number) => { u = cl(u); return u < 1 ? 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2 : 1; };
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
/** ponto da mão: sx = para a direita da tela, h = altura, n = para a câmera (azimute A) */
const mao = (p: V3, sx: number, h: number, n = 0.1, A = 84): V3 => { const a = A * Math.PI / 180; return [p[0] + sx * Math.cos(a) + n * Math.sin(a), p[1] + h, p[2] - sx * Math.sin(a) + n * Math.cos(a)]; };
/** raio da onda que varre o mundo (m) */
const onda = (s: number) => (s <= 0 ? 0 : 7 * s + 46 * s ** 4);
const PAUSA = T('pausa', 'Pausa!') + 0.06, ABRE = T('carro', 'Abre') + 0.05, FECHA = T('carro', 'Fecha') + 0.02, VERM = T('carro', 'Vermelho?'), AZUL = T('carro', 'azul.'), FILM = T('codigo', 'filmado.'), NADA = FILM - 0.3, COD = T('codigo', 'É'), PC0 = T('codigo', 'PC') - 0.25, PC1 = T('codigo', 'gamer,') + 0.42, PR0 = T('codigo', 'sem', 2) - 0.1, PR1 = T('codigo', 'desenhar,') + 0.45, CI0 = T('codigo', 'sem', 3) - 0.1, CI1 = T('codigo', 'animar.') + 0.35, JOG = T('chat', 'joguei'), SKI = T('chat', 'skills') + 0.15, CHE = T('chat', 'chat.') + 0.1, PERS = T('troca', 'personagem?'), COR = T('troca', 'cor?') - 0.08, LUZ = T('troca', 'luz?'), TEMP = T('sol', 'tempestade') - 0.05, MES = T('sol', 'Mesmo'), SOLP = T('sol', 'sol.'), LINK = T('cta', 'link'), EEE = T('cta', 'e...'), PLAY = T('play', 'play!') + 0.08;
export const MARCAS = {PAUSA, ABRE, FECHA, VERM, AZUL, NADA, FILM, COD, PC0, PC1, PR0, PR1, CI0, CI1, JOG, SKI, CHE, PERS, COR, LUZ, TEMP, MES, SOLP, LINK, EEE, PLAY};
/** o carro derrapando: chega de longe, rabeando, e congela a um palmo dele */
const derrapa = (wt: number) => { const u = cl((wt + 1.6) / (PAUSA + 1.6)), e = 1 - (1 - u) ** 1.55, x = L(-19, CARRO_X, e), q = 1 - u; return {x, z: CARRO_Z + 0.55 * Math.sin(u * 9.2 - 9.2) * (0.25 + q), ry: 0.24 + 0.34 * Math.sin(u * 9.2 - 9.2 + 0.9) * (0.25 + q) - 0.24 * 0.0, spin: x / 0.36 * 0.35}; };
export const noCarro = (c: {p: V3; ry: number}, q: V3): V3 => [c.p[0] + q[0] * Math.cos(c.ry) + q[2] * Math.sin(c.ry), c.p[1] + q[1], c.p[2] - q[0] * Math.sin(c.ry) + q[2] * Math.cos(c.ry)];
const ANT = '#2f7a5a', VER = '#c8281e', AZU = '#1f62b8';
export function stage(f: number): Stage {
  const t = f / 30, n = shotAt(f).name, P: PersonP[] = [], add = (o: any) => P.push(o as PersonP);
  const volta = t >= PLAY, wt = volta ? t - END_REAL : t < PAUSA ? t : t < TEMP ? PAUSA : t, temp = t < PAUSA || volta;   // tempo do temporal
  const nub = volta ? 1 : 1 - ramp(t, MES + 0.3, SOLP + 0.15);
  const w: World = {wt, nub, chuva: volta ? 1 : t < TEMP ? 1 - ramp(t, NADA + 0.05, NADA + 0.6) : ramp(t, TEMP, TEMP + 0.5) * (1 - ramp(t, MES + 0.2, MES + 1.1)), gel: temp || t > TEMP ? 0 : ramp(t, PAUSA, PAUSA + 0.1), molha: volta ? 1 : t < CHE ? 1 - 0.55 * ramp(t, NADA, NADA + 0.5) : L(L(0.45, 1, ramp(t, CHE + 0.2, CHE + 0.9)), 0.34, ramp(t, MES + 0.4, SOLP + 0.3)), raio: 0, bolt: 0,
    cz: [onda(t - NADA), onda(t - CHE)], czC: L3([0.4, 0.8, 9.6], noChat(BOCA), t < CHE ? 0 : 1), cor: [onda(t - COR), onda(t - R.sol)], corC: [H3[0], 0.8, H3[2]], isento: [], blocos: ramp(t, NADA + 0.3, NADA + 1.5) * (1 - ramp(t, CHE, CHE + 0.5)), carro: null, cubos: [], pc: 0, pr: 0, ci: 0, janelas: [], chat: null, caixa: null, fum: [], fone: null, guarda: null, jornais: [], sol: 1 - nub};
  if (t > CHE + 2) w.cz = [0, 0]; if (volta) w.cor = [0, 0]; if (t > R.sol + 2.2) w.cor = [0, 0];
  // relâmpagos: dois no começo; o segundo fica preso no céu com a pausa
  const fl = (a: number, d = 0.4) => (wt >= a && wt < a + d ? Math.exp(-(wt - a) * 9) * (0.72 + 0.28 * Math.cos((wt - a) * 55)) : 0);
  w.raio = Math.max(fl(0.5), fl(PAUSA - 0.13, 9)) * (t < CHE ? 1 - ramp(t, NADA, NADA + 0.4) : volta ? 1 : 0); w.bolt = w.raio > 0.12 ? cl(w.raio * 1.6) : 0; if (volta) { const u = t - PLAY; w.raio = Math.max(w.raio, Math.exp(-u * 7)); w.bolt = cl(w.raio * 1.5); }
  // ---------- carro ----------
  if (t < FILM || volta) { const d = derrapa(wt), tr = t < ABRE || volta ? 0 : t < FECHA ? pop((t - ABRE) / 0.55) : 1 - sm((t - FECHA) / 0.42); const ver = ramp(t, VERM, VERM + 0.38), az = ramp(t, AZUL, AZUL + 0.38);
    w.carro = {p: [d.x, 0, d.z], ry: d.ry, spin: d.spin, c1: volta || t < AZUL - 0.01 ? ANT : VER, c2: volta || t < AZUL - 0.01 ? VER : AZU, tinta: volta ? 0 : t < AZUL - 0.01 ? ver : az, x: tr}; }
  else if (t > CHE + 0.75) w.carro = {p: VAGA, ry: 0.06, spin: 0.4, c1: AZU, c2: AZU, tinta: 0, x: 0};
  if (w.carro) { const c = w.carro, g = (a: number) => noCarro(c, [-0.13 + 0.17 * Math.cos(a) * 0.48, 1.03 + 0.17 * Math.cos(a) * 0.88, 0.17 * Math.sin(a)]), fim = t > CHE && !volta, ac = fim ? 0.05 * Math.sin(t * 9) : 0, q = noCarro(c, [-0.49, 0.245, 0]);
    add({who: 'rancher', p: q, chao: q[1], sit: true, inCar: true, view: 'front', act: 'idle', expr: fim ? 'happy' : t > FECHA + 0.4 && t < FILM ? 'surprised' : 'shock', gaze: 'cam', reach: {L: g(-0.9), R: fim && t > SOLP - 0.3 ? noCarro(c, [-0.2, 1.3 + ac, -0.42]) : g(0.9)}, ...(fim && t > SOLP - 0.3 ? {hand: {R: 'open'}} : {})}); }
  const ccol = [AZU, AZU, AZU, '#d8dde4', '#26211e', '#8a4a2a'];
  if (t >= FILM && t < FILM + 2.4) { const d = derrapa(PAUSA); w.cubos.push({id: 'carro', p: [d.x, 0, d.z], ry: d.ry, dim: [4.1, 1.05, 1.6], y0: 0.15, cols: ccol, n: 420, lado: 0.17, u: t - FILM, modo: 'sobe'}); }
  if (t >= CHE + 0.05 && t < CHE + 0.8) w.cubos.push({id: 'volta', p: VAGA, ry: 0.06, dim: [4.1, 1.05, 1.6], y0: 0.15, cols: ccol, n: 420, lado: 0.17, u: 0.75 - (t - CHE - 0.05), modo: 'monta'});
  if (t > NADA && t < FILM + 1.1) w.isento.push([[-3.4, 0.9, 8.5], 2.7 * (1 - ramp(t, FILM + 0.2, FILM + 1.1))]);
  // ---------- coisas voando no vento (param no ar com a pausa) ----------
  if (t < NADA + 0.5 || volta) { const q = wt - PAUSA; w.guarda = {p: [-1.7 + 2.5 * q, 2.35 + 0.28 * Math.sin(wt * 2.3 - 1), 10.75 + 0.35 * q], r: [0.5 + 0.9 * Math.sin(q * 1.9), q * 2.2, 0.8 + 0.5 * Math.sin(q * 2.7)]}; w.jornais = [0, 1].map((i) => ({p: [-2.4 - i * 2.1 + (2.1 + i * 0.6) * q, 2.75 + i * 0.3 + 0.3 * Math.sin(wt * 3 + i * 2), 7.15 + i * 2.1 + 0.15 * q] as V3, r: [0.3 + q * 2.1 + i, 0.9 + q * 1.3, 0.4 + q * 1.1] as V3})); }
  // ---------- mundo cinza: provas de que é código ----------
  const jk = (a: number, b: number) => pop((t - a) / 0.35) * (1 - ramp(t, b, b + 0.3)), fimJ = R.chat - 0.55;
  ([[0, [-1.5, 1.95, 9.98], COD, 1.5], [1, [-1.5, 1.87, 8.4], COD + 0.45, 1.6], [2, [-2.6, 2.95, 9.2], T('codigo', 'Claude.') - 0.3, 1.2]] as [number, V3, number, number][]).forEach(([id, p, a, d]) => { if (t > a && t < fimJ + 0.3) w.janelas.push({id, p: [p[0], p[1] + 0.04 * Math.sin(t * 1.7 + id * 2), p[2]], k: jk(a, fimJ), u: cl((t - a - 0.15) / d)}); });
  const prova = (a: number, b: number) => (t > a && t < b ? pop((t - a) / 0.28) : 0); w.pc = prova(PC0, PC1); w.pr = prova(PR0, PR1); w.ci = prova(CI0, CI1);
  ([['pc', PC1, PC_P, [0.55, 1.25, 1.0], ['#3a3c46', '#26282e', '#e8503a', '#7fd0dc']], ['pr', PR1, PR_P, [0.4, 1.2, 0.75], ['#a8693c', '#fffdf6', '#fffdf6', '#6e432a']], ['ci', CI1, CI_P, [0.55, 1.3, 0.5], ['#2c3038', '#3a3c46', '#8a5a38', '#d8dde4']]] as [string, number, V3, V3, string[]][]).forEach(([id, a, p, dim, cols]) => { if (t >= a && t < a + 1.5) w.cubos.push({id, p, dim, y0: 0.05, cols, n: 190, lado: 0.11, u: t - a, modo: 'explode'}); });
  if (w.pc) w.isento.push([[PC_P[0], 0.7, PC_P[2]], 1.05]); if (w.pr) w.isento.push([[PR_P[0], 0.7, PR_P[2]], 0.95]); if (w.ci) w.isento.push([[CI_P[0], 0.8, CI_P[2]], 0.95]);
  // ---------- chat e caixa SKILLS (coreografia aprovada no promo 1, virada para esta câmera) ----------
  const c3 = noChat; let rL: V3 | null = null, rR: V3 | null = null;
  if (t > R.chat - 0.25 && t < CHE + 0.75) { const som = 1 - ramp(t, CHE + 0.35, CHE + 0.7); w.chat = {k: pop((t - R.chat + 0.25) / 0.4), some: som, estado: t < CHE ? 0 : 1, portal: ramp(t, CHE - 0.4, CHE - 0.08) * (1 + 0.07 * Math.sin(t * 9)) * som}; w.isento.push([noChat([0.1, 1.2, -1.2]), 1.75 * w.chat.k * som]); }
  if (n === 'chat' && t < CHE + 0.6) { const u = cl((t - SKI) / (CHE - SKI)), sobe = ramp(t, R.chat - 0.0, R.chat + 0.4), prep = ramp(t, JOG, JOG + 0.25), lan = ramp(t, SKI - 0.16, SKI), m = L3(L3([0.04, 0.66, 1.66], [0.02, 0.6, 1.66], prep), [0.5, 0.98, 1.62], lan), c0: V3 = [0.5, 0.98, 1.62];
    const q: V3 = u <= 0 ? m : [L(c0[0], BOCA[0], u) + 0.16 * Math.sin(Math.PI * Math.min(1, u / 0.4)), L(c0[1], BOCA[1], u) + 3.9 * u * (1 - u), L(c0[2], BOCA[2] + 0.1, Math.pow(u, 1.35))];
    if (t < CHE) { w.caixa = {p: c3(q), r: [0, Math.PI / 2 + (u > 0 ? 0.35 * Math.sin(u * 6.283) : 0), u > 0 ? 0.2 * Math.sin(u * 3.14) : 0], k: 0.88 * (0.3 + 0.7 * sobe) - 0.62 * ramp(u, 0.72, 1)}; w.isento.push([w.caixa.p, 0.5]); }
    const s2 = ramp(t, SKI + 0.1, SKI + 0.5); rR = t < SKI ? c3([m[0] + L(0.235, 0.07, lan), m[1] - 0.2 * lan, m[2] + 0.1 + 0.1 * Math.sin(lan * 3.1416)]) : L3(c3([0.57, 0.78, 1.72]), mao(H3, 0.36, 0.9), s2); rL = t < SKI - 0.16 ? c3([m[0] - 0.235, m[1], m[2] + 0.1]) : L3(c3([-0.215, 0.6, 1.76]), mao(H3, -0.36, 0.9), ramp(t, SKI - 0.1, SKI + 0.4)); }
  // ---------- ele ----------
  const passos: [number, number, V3, V3][] = [[6.05, 6.95, H0, H1], [FILM + 0.15, FILM + 1.05, H1, H2], [CI1 - 0.4, R.chat - 0.02, H2, H3], [SOLP + 0.65, SOLP + 1.5, H3, H0]];
  let p: V3 = H0, dist = 0, anda = false; for (const [a, b, A, B] of passos) { if (t < a) break; const u = cl((t - a) / (b - a)), e = u < 1 ? L(u, sm(u), 0.5) : 1; p = L3(A, B, e); dist = Math.hypot(B[0] - A[0], B[2] - A[2]) * e; anda = u > 0.02 && u < 0.98; }
  if (volta) { p = H0; anda = false; }
  const outro = t > PERS - 0.02 && t < TEMP;   // no lugar dele, outra pessoa
  if (outro) { const u = t - PERS; add({who: 'woman', p: H3, ...act(t, [[0, 'idle', 'surprised'], [PERS + 0.45, 'wave', 'grin'], [COR - 0.05, 'cheer', 'grin'], [COR + 0.9, 'present', 'happy'], [LUZ - 0.1, 'idle', 'surprised'], [LUZ + 0.45, 'idle', 'happy']]), talk: u > 0.3, gaze: 'cam'}); }
  else { const g = 0.02 * Math.sin(t * 5), desc = (s: number): V3 => mao(p, s * 0.3, 0.6 + g * 0.6), ab: V3 = mao(p, 0.36, 0.86), al: V3 = mao(p, -0.36, 0.86);
    let L0 = desc(-1), R0 = desc(1), hL: any = undefined, hR: any = undefined; const vai = (a: V3, b: V3, t0: number, t1: number) => L3(a, b, ramp(t, t0, t1));
    const ce = T('tempestade', 'feito'), eu = T('pausa', 'eu.');
    if (t < 5.3 || t > EEE) {   // celular na mão: mostra, aperta pausa; no fim, play
      const fim = t > EEE, up = fim ? ramp(t, EEE, EEE + 0.4) * (1 - ramp(t, PLAY + 0.5, PLAY + 1.05)) : ramp(t, ce - 0.15, ce + 0.25) * (1 - ramp(t, 4.95, 5.25)), aperta = fim ? ramp(t, PLAY - 0.16, PLAY - 0.03) * (1 - ramp(t, PLAY + 0.2, PLAY + 0.5)) : ramp(t, PAUSA - 0.2, PAUSA - 0.04) * (1 - ramp(t, PAUSA + 0.3, PAUSA + 0.6));
      R0 = L3(mao(p, 0.28, 0.62, 0.14), L3(mao(p, 0.4, 0.84 + g, 0.16), mao(p, 0.41, 0.9, 0.2), aperta), up); hR = 'open'; w.fone = {p: [R0[0] + 0.03, R0[1] + 0.13, R0[2]], icone: fim ? (t < PLAY - 0.04 ? 1 : 2) : t < PAUSA - 0.04 ? 0 : 1, k: fim ? ramp(t, EEE - 0.05, EEE + 0.25) : 1 - ramp(t, 5.0, 5.2)};
      if (!fim) L0 = vai(mao(p, -0.33, 0.84 + 0.03 * Math.sin(t * 7)), desc(-1), 1.0, 1.4); }
    if (t >= 5.3 && t < ABRE - 0.3) { const k = ramp(t, 5.35, 5.65) * (1 - ramp(t, eu + 0.25, eu + 0.5)); L0 = L3(L0, mao(p, -0.22, 0.72), k); R0 = L3(R0, mao(p, 0.1, 0.76, 0.16), k); }   // mão no peito: "sou eu"
    if (t >= ABRE - 0.3 && t < NADA) { const a = ramp(t, ABRE - 0.25, ABRE + 0.2), b = ramp(t, FECHA - 0.25, FECHA + 0.12), c = ramp(t, FECHA + 0.5, FECHA + 0.85), v = ramp(t, VERM - 0.2, VERM + 0.1) * (1 - ramp(t, VERM + 0.7, VERM + 1.0)), z = ramp(t, AZUL - 0.25, AZUL + 0.05) * (1 - ramp(t, AZUL + 0.55, AZUL + 0.85));
      const jl = mao(p, -0.07, 0.74, 0.3), jr = mao(p, 0.07, 0.74, 0.3); L0 = L3(L3(L3(desc(-1), mao(p, -0.42, 0.98), a), jl, b), desc(-1), c); R0 = L3(L3(L3(desc(1), mao(p, 0.42, 0.98), a), jr, b), desc(1), c); R0 = L3(R0, mao(p, 0.42, 0.84), Math.max(v, z)); hL = hR = 'open'; if (v + z > 0.4) hR = 'point'; }
    if (t >= NADA && t < R.chat) { const k = ramp(t, NADA + 1.0, NADA + 1.4) * (1 - ramp(t, CI1, CI1 + 0.3)), so = (a: number, b: number) => ramp(t, a, a + 0.25) * (1 - ramp(t, b - 0.1, b + 0.2)), r = Math.max(so(PC0, PC1), so(CI0, CI1)), l = so(PR0, PR1); L0 = L3(desc(-1), L3(al, mao(p, -0.42, 0.8 + g), l), Math.max(k * 0.85, l)); R0 = L3(desc(1), L3(ab, mao(p, 0.42, 0.8 + g), r), Math.max(k * 0.85, r)); hL = hR = 'open'; }
    if (rL && rR) { L0 = rL; R0 = rR; hL = hR = 'open'; }
    else if (n === 'chat' || n === 'troca') { L0 = mao(p, -0.36, 0.9 + g); R0 = mao(p, 0.36, 0.9 - g); hL = hR = 'open'; }
    if (n === 'sol') { const a = ramp(t, TEMP + 0.25, TEMP + 0.6) * (1 - ramp(t, MES - 0.2, MES + 0.1)), b = ramp(t, MES + 0.2, SOLP) * (1 - ramp(t, SOLP + 0.2, SOLP + 0.6)); L0 = L3(L3(desc(-1), al, a), mao(p, -0.42, 0.98), b); R0 = L3(L3(desc(1), ab, a), mao(p, 0.42, 0.98), b); hL = hR = 'open'; }
    if (n === 'cta' && t < EEE) { const ap = ramp(t, LINK - 0.25, LINK + 0.05); L0 = L3(mao(p, -0.36, 0.92 + g), mao(p, -0.38, 0.52 + 0.05 * Math.sin((t - LINK) * 7.5) * ap), ap); hL = ap > 0.4 ? 'point' : 'open'; }
    if (t >= EEE) { L0 = L3(mao(p, -0.38, 0.52), desc(-1), ramp(t, EEE, EEE + 0.4)); }
    const ex = act(t, [[0, 'idle', 'smirk'], [ce, 'idle', 'happy'], [PAUSA - 0.15, 'idle', 'surprised'], [PAUSA + 0.3, 'idle', 'grin'], [5.3, 'idle', 'smug'], [ABRE - 0.1, 'idle', 'grin'], [VERM, 'idle', 'surprised'], [T('carro', 'Não...'), 'idle', 'worried'], [AZUL, 'idle', 'grin'], [NADA, 'idle', 'surprised'], [COD, 'idle', 'smirk'], [PC0, 'idle', 'worried'], [PC1, 'idle', 'surprised'], [PR0, 'idle', 'worried'], [PR1, 'idle', 'surprised'], [CI0, 'idle', 'worried'], [CI1, 'idle', 'grin'], [SKI - 0.1, 'idle', 'grin'], [CHE, 'idle', 'surprised'], [R.troca, 'idle', 'smirk'], [TEMP, 'idle', 'worried'], [MES, 'idle', 'grin'], [R.cta, 'idle', 'grin'], [LINK - 0.2, 'idle', 'happy'], [EEE, 'idle', 'surprised'], [EEE + 0.9, 'idle', 'grin'], [PLAY, 'idle', 'surprised'], [PLAY + 0.7, 'idle', 'smirk']]);
    const olhaCarro = (t > ABRE + 0.1 && t < ABRE + 1.0) || (t > VERM + 0.1 && t < VERM + 0.8);
    add({who: HEROI, p, ...ex, ...(anda ? {act: 'walk', from: undefined, k: undefined, view: 'front', dist} : {}), talk: true, gaze: olhaCarro ? [CARRO_X, 1.2, CARRO_Z] : n === 'chat' && t > SKI && t < CHE + 0.4 ? noChat([BOCA[0], 1.4, BOCA[2]]) : 'cam', reach: {L: L0, R: R0}, hand: {...(hL ? {L: hL} : {}), ...(hR ? {R: hR} : {})}}); }
  const puf = (a: number, q: V3) => w.fum.push({p: [q[0] + 0.12, 0, q[2]], u: (t - a + 0.12) / 0.75, w: 0.42, k: 0.72}); puf(PERS, H3); puf(TEMP, H3);
  // ---------- figurantes ----------
  if (temp || t < NADA + 0.3) { const d = 0.9 * (wt + 2); add({who: 'grandma', p: [-9.2 + d, 0, 12.55], dist: d, act: 'walk', expr: 'shock', view: 'front', bg: true, seed: 3}); }
  if (t > MES + 0.9 && !volta) { const d = 0.5 * (t - MES); add({who: 'grandma', p: [-6.6 + d * 0.7, 0, 12.5], dist: d * 0.7, act: 'walk', expr: 'happy', view: 'front', bg: true, seed: 3}); add({who: 'kid', p: [-8.6 + d, 0, 6.2], dist: d, act: 'walk', expr: 'grin', view: 'front', bg: true, seed: 5}); }
  return {people: P, carts: [], extra: ['semluz'], cars: [], meters: [], things: {} as Things, clock: t, nStoryCars: 0, w};
}
