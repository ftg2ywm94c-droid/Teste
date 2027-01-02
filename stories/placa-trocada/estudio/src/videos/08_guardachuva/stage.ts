// Encenação: quem / o que está onde em cada quadro. Tudo em segundos reais da voz.
import {TOTAL, shotAt, T} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {seq, type PersonP} from '../../engine/chars/rig';
import type {Who, Expr} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import type {GuardaP} from './props';
import {SHOT_REAL as R} from './timeline';
import {FZ, FL, DK, DZ, CAD, CARRO, FAB, type V3} from './world';
export {TOTAL, shotAt};
type Fe = {p: V3; r?: V3; c?: number; k?: number};
export type World = {lugar: 'rua' | 'fabrica' | 'porao'; /** 0 sol .. 1 tempestade */ nub: number; chuva: number; agua: number; portaS: number; portaC: number; estS: number; estC: number; cadeira: V3 | null; guardas: GuardaP[]; fechados: Fe[]; vales: {p: V3; r?: V3; k?: number; aberto?: boolean}[]; jornal: {p: V3; r?: V3} | null; moedas: {p: V3; n?: number}[]; barco: {p: V3; ry?: number; lado?: number} | null; remo: {a: V3; b: V3} | null; carroca: {p: V3; dist?: number; n?: number} | null; fumo: number; brilho: {p: V3; k: number} | null; molhados: V3[]; aoK?: number};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u;
const ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a)), L3 = (a: V3, b: V3, u: number): V3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
function path(t: number, K: [number, number, number][]) {
  let d = 0; if (t <= K[0][0]) return {p: [K[0][1], 0, K[0][2]] as V3, dist: 0, corre: undefined as [number, number] | undefined};
  for (let i = 1; i < K.length; i++) { const [a, x0, z0] = K[i - 1], [b, x1, z1] = K[i], D = Math.hypot(x1 - x0, z1 - z0); if (t < b) { const u = sm((t - a) / (b - a)); return {p: [L(x0, x1, u), 0, L(z0, z1, u)] as V3, dist: d + D * u, corre: (D > 0 ? [(x1 - x0) / D, (z1 - z0) / D] : undefined) as [number, number] | undefined}; } d += D; }
  const k = K[K.length - 1]; return {p: [k[1], 0, k[2]] as V3, dist: d, corre: undefined as [number, number] | undefined};
}
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
/** ponto da mão: sx para a direita da tela, h acima dos pés, n para a câmera; A = azimute da câmera em graus */
const mao = (p: V3, sx: number, h: number, A = 0, n = 0.1): V3 => { const a = A * Math.PI / 180; return [p[0] + sx * Math.cos(a) + n * Math.sin(a), p[1] + h, p[2] - sx * Math.sin(a) + n * Math.cos(a)]; };
/** altura do piso: degrau e estrado das duas lojas */
const piso = (z: number) => { const d = Math.min(z - FZ, FL - z); return d < DZ ? DK : d < DZ + 0.3 ? DK / 2 : 0; };
const no = (p: V3): V3 => [p[0], piso(p[2]), p[2]];
const pes = (p: V3) => ({p, on: p[1], chao: p[1]});
const ENF: [Who, number][] = [['woman', -0.8], ['shopper2', -1.5], ['baker', -2.2], ['cop', -2.9]];
export function stage(f: number): Stage {
  const n = shotAt(f).name, t = f / 30, P: PersonP[] = [], cars: CarP[] = [];
  const w: World = {lugar: n === 'porao' ? 'porao' : n === 'fabrica' || n === 'carroca' ? 'fabrica' : 'rua', nub: 1, chuva: 1, agua: 0, portaS: 0, portaC: 0, estS: 1, estC: 1, cadeira: CAD, guardas: [], fechados: [], vales: [], jornal: null, moedas: [], barco: null, remo: null, carroca: null, fumo: 1, brilho: null, molhados: []};
  const add = (o: any) => P.push(o as PersonP);
  if (n === 'sol') {
    const ch = T('sol', 'chover,'), fe = T('sol', 'fechava'), lo = T('sol', 'loja.'), h = path(t, [[ch + 0.02, 0.15, 6.05], [fe - 0.1, 0.15, 4.62]]), p = no(h.p), a = 1 - ramp(t, ch - 0.1, ch + 0.35), no0 = t > fe - 0.1;
    w.nub = w.chuva = ramp(t, ch - 0.45, ch + 0.3); w.portaS = 1 - ramp(t, fe, lo + 0.25);
    const g = mao(p, 0.36, 1.0), alca: V3 = [-0.02, DK + 0.06 + w.portaS * 2.18, FZ - 0.05], pega = ramp(t, fe - 0.2, fe + 0.05), al: V3 = [alca[0], cl(alca[1], DK + 0.42, DK + 1.12), alca[2]];
    if (a > 0.25) w.guardas.push({p: g, c: 1, a, r: [0, t * 0.25, 0.05]}); else w.fechados.push({p: g, c: 1});
    add({who: 'sol', ...pes(p), dist: h.dist, corre: h.corre, ...act(t, [[0, 'idle', 'grin'], [ch - 0.25, 'idle', 'surprised'], [ch + 0.02, 'walk', 'worried'], [fe - 0.1, 'idle', 'smug'], [lo + 0.3, 'idle', 'happy']]), talk: t < ch - 0.4, gaze: t > ch - 0.3 && t < ch + 0.15 ? [-1, 3, 6] : 'cam', reach: {R: g, L: no0 ? al : [p[0] - 0.36, p[1] + 1.02 + 0.05 * Math.sin(t * 9), p[2] + 0.1], kL: no0 ? pega * (1 - ramp(t, lo + 0.2, lo + 0.5)) : t < ch - 0.2 ? 1 : 1 - ramp(t, ch - 0.2, ch)}});
    const X1 = L(-2.6, -1.35, ramp(t, 0, 1.6)); void X1;
    const s1 = path(t, [[0, -2.0, 6.5], [ch, -1.25, 6.45], [ch + 0.25, -1.25, 6.45], [fe + 0.5, -3.4, 6.5]]), s2 = path(t, [[0, 2.3, 6.55], [ch + 0.15, 1.45, 6.5], [ch + 0.4, 1.45, 6.5], [fe + 0.6, 3.6, 6.6]]);
    add({who: 'shopper', p: s1.p, dist: s1.dist, corre: s1.corre, ...act(t, [[0, 'walk', 'grin'], [ch, 'idle', 'shock'], [ch + 0.25, 'walk', 'worried']]), gaze: [0, 1, 6]}); add({who: 'youngterno', p: s2.p, dist: s2.dist, corre: s2.corre, ...act(t, [[0, 'walk', 'smirk'], [ch + 0.15, 'idle', 'shock'], [ch + 0.4, 'walk', 'worried']]), gaze: [0, 1, 6]});
  }
  if (n === 'riso') {
    const ri = T('riso', 'ria.'), co = T('riso', 'cobrava'), mo = T('riso', 'moeda,'), en = T('riso', 'entregava'), pa = T('riso', 'papelzinho'), so = T('riso', 'sorria.'), p: V3 = [0.4, DK, 5.2], c: V3 = [-0.42, 0, 5.95]; w.nub = w.chuva = 0; w.portaS = 1;
    const mD: V3 = [0.05, 1.12, 5.6], mC: V3 = [-0.06, 0.78, 6.0], g = mao(p, 0.4, 1.0); w.guardas.push({p: g, c: 1, r: [0, t * 0.25, -0.05]});
    const u1 = ramp(t, co + 0.1, mo + 0.05), u2 = ramp(t, en, pa + 0.05), meio: V3 = [0.04, 1.04, 5.7]; if (t > co - 0.3 && t < mo + 0.35) w.moedas.push({p: L3([mC[0], mC[1] + 0.06, mC[2] + 0.1], [meio[0], meio[1] + 0.06, meio[2] + 0.1], u1)}); if (t > en - 0.1) w.vales.push({p: t < pa + 0.25 ? [meio[0], meio[1] + 0.05, meio[2] + 0.12] : L3([meio[0], meio[1] + 0.05, meio[2] + 0.12], [mC[0] + 0.02, 1.02, mC[2] + 0.14], ramp(t, pa + 0.25, pa + 0.65)), r: [0, 0, 0.1], k: 1.15}); void u2;
    add({who: 'sol', ...pes(p), ...act(t, [[0, 'idle', 'happy'], [co, 'idle', 'smirk'], [so - 0.05, 'idle', 'grin']]), gaze: t > so - 0.1 ? 'cam' : t > co - 0.1 ? [c[0], 1, c[2]] : 'cam', reach: {R: g, L: t < co ? [0.05, 1.0, 5.3] : L3([0.05, 1.0, 5.3], meio, ramp(t, co, mo)), kL: t < pa + 0.3 ? 1 : 1 - ramp(t, pa + 0.3, pa + 0.7)}}); void mD;
    add({who: 'woman', p: c, ...act(t, [[0, 'idle', 'grin'], [co, 'idle', 'smirk'], [pa + 0.3, 'idle', 'surprised'], [so, 'idle', 'grin']]), gaze: t > pa + 0.4 ? [c[0] + 0.3, 0.9, 6.2] : [p[0], 1, p[2]], reach: {R: t < pa ? L3(mC, [meio[0] - 0.03, meio[1], meio[2]], u1) : L3([meio[0] - 0.03, meio[1], meio[2]], mC, ramp(t, pa + 0.25, pa + 0.65)), kR: ramp(t, co - 0.4, co - 0.1)}});
    const r = (i: number) => 0.05 * Math.abs(Math.sin(t * 11 + i)); ([['cop', -1.55, 6.5], ['kid', -1.05, 6.85], ['grandma', 1.35, 6.3], ['baker', 2.05, 6.0], ['shopper2', -2.25, 6.1]] as [Who, number, number][]).forEach(([who, x, z], i) => add({who, p: [x, 0, z], act: i % 2 ? 'cheer' : 'bounce', expr: 'grin', talk: t < co + 0.3, lf: (t - R.riso) * 30 + 20 + i * 7, gaze: [p[0], 1.1, p[2]], ...(who === 'cop' ? {act: 'idle', reach: {R: [x + 0.42, 1.12 + r(i), z + 0.1]}, hand: {R: 'point'}} : {})})); void ri;
  }
  if (n === 'rival') {
    const ab = T('rival', 'abria'), ch = T('rival', 'chuva,'), dz = T('rival', 'dez.'), p: V3 = [0.15, DK, 13.05], h = mao(p, -0.34, 1.02, 180), g = mao(p, 0.36, 1.0, 180); w.nub = w.chuva = ramp(t, ab - 0.5, ab + 0.5); w.portaS = 1 - ramp(t, 10.6, 11.0); w.portaC = ramp(t, ab, ch);
    const u = ramp(t, dz - 0.45, dz - 0.1); if (u > 0.05) w.moedas.push({p: [h[0], h[1] + 0.07, h[2] - 0.05], n: Math.max(1, Math.round(10 * ramp(t, dz - 0.3, dz + 0.2)))}); if (t > ch - 0.3) w.guardas.push({p: g, c: 5, a: pop(t, ch - 0.2), r: [0, 0.3, 0.06]});
    add({who: 'rival', ...pes(p), ...act(t, [[0, 'cross', 'smirk'], [ab - 0.3, 'idle', 'surprised'], [ab + 0.3, 'idle', 'smug'], [dz - 0.3, 'idle', 'grin']]), gaze: 'cam', reach: t > ab - 0.3 ? {L: t > dz - 0.5 ? h : mao(p, -0.3, 0.75, 180), R: g, kL: ramp(t, ab, ab + 0.3) * (t > dz - 0.5 ? 1 : 0.999), kR: ramp(t, ch - 0.4, ch - 0.15)} : undefined});
    if (t < 11.2) { const q: V3 = [0.45, DK, 5.1], gg = mao(q, 0.4, 1.0); w.guardas.push({p: gg, c: 1, r: [0, t * 0.25, -0.05]}); add({who: 'sol', ...pes(q), act: 'idle', expr: 'happy', gaze: 'cam', reach: {R: gg}}); }
  }
  if (n === 'rico') {
    const fi = T('rico', 'fila.'), te = T('rico', 'terno,'), ca = T('rico', 'carro'), de = T('rico', 'dentes.'), luxo = T('rico', 'trocou') - 0.1; w.portaC = 1;
    if (t < luxo) { const p: V3 = [0.15, DK, 13.05], k = 0.5 + 0.5 * Math.sin((t - R.rico) * 7), a = mao(p, 0.42, 0.74, 150); w.estC = 0.8;
      add({who: 'rival', ...pes(p), act: 'idle', expr: 'grin', gaze: [-1, 1, 12.2], reach: {R: L3(mao(p, 0.28, 0.85, 150), a, k), L: mao(p, -0.3, 0.9, 150)}}); w.fechados.push({p: L3(mao(p, 0.28, 0.85, 150), a, k), c: Math.floor((t - R.rico) / 0.9), r: [0, 0, 0.25]});
      ENF.forEach(([who, x], i) => { const q: V3 = [x, 0, 12.15 - 0.06 * i]; w.molhados.push(q); add({who, p: q, act: 'idle', expr: i % 2 ? 'sad' : 'worried', gaze: [0.1, 1, 13], seed: i * 1.7, reach: i === 0 ? {L: mao(q, -0.3, 1.0, 150)} : undefined}); }); void fi; }
    else { const p: V3 = [0, 0, 9.3], novo = t > te - 0.05, g = mao(p, 0.38, 1.0, 180), x = L(-13, CARRO[0], sm(cl((t - ca + 0.7) / 0.7) ** 0.6)); w.estC = 0.6; cars.push({p: [x, 0, CARRO[2]], ry: 0, col: '#8a1f2c', spin: -(x - CARRO[0]) / 0.36} as CarP);
      w.guardas.push({p: g, c: novo ? 5 : 2, r: [0, 0.3, 0.06]}); const q = pop(t, te - 0.1);
      add({who: novo ? 'rival2' : 'rival', p, ...act(t, [[0, 'idle', 'smirk'], [te - 0.05, 'proud' as any, 'proud'], [ca, 'idle', 'smug'], [de - 0.25, 'idle', 'grin']].map(([a, b, e]) => [a, b === 'proud' ? 'idle' : b, e] as any)), gaze: 'cam', reach: {R: g, L: novo ? mao(p, -0.24, 0.72, 180) : mao(p, -0.3, 0.6, 180)}}); void q;
      if (t > de - 0.05) w.brilho = {p: [0.025, 1.045, 9.0], k: 0.6 * ramp(t, de - 0.05, de + 0.15) * (0.7 + 0.3 * Math.sin((t - de) * 9))}; }
  }
  if (n === 'provoca') {
    const ap = T('provoca', '"Aprende,'), gu = T('provoca', 'Guarda-chuva'), na = T('provoca', 'chuva!"'), p: V3 = [0.1, DK, 12.95], s: V3 = [CAD[0], DK, CAD[2]]; w.portaC = 1; w.estC = 0.6; cars.push({p: [-5.6, 0, CARRO[2]], ry: 0, col: '#8a1f2c', spin: 0} as CarP);
    const b = 0.03 * Math.sin(t * 14); add({who: 'rival2', ...pes(p), ...act(t, [[0, 'idle', 'smug'], [ap - 0.35, 'talk', 'rage'], [na + 0.35, 'idle', 'grin']]), talk: t > ap - 0.1 && t < na + 0.3, gaze: [0, 1, 5], reach: {L: mao(p, -0.13, 1.06 + b, 180, 0.2), R: mao(p, 0.42, 1.0 - b, 180), kL: ramp(t, ap - 0.4, ap - 0.15)}});
    const sobe = ramp(t, gu + 0.35, gu + 0.75), j: V3 = [s[0], L(1.16, 0.98, sobe), s[2] + 0.3]; w.jornal = {p: j, r: [-0.1, 0, 0]}; add({who: 'sol', p: s, sit: true, ...act(t, [[0, 'idle', 'neutral'], [gu + 0.5, 'idle', 'smug'], [na + 0.1, 'idle', 'smirk']]), chao: DK, gaze: t > gu + 0.4 ? 'cam' : [s[0], 0.9, s[2] + 0.5], reach: {L: [j[0] - 0.24, j[1] - 0.08, j[2]], R: [j[0] + 0.24, j[1] - 0.08, j[2]]}});
  }
  if (n === 'mes') {
    const d1 = T('mes', 'dia.'), d2 = T('mes', 'semana.'), d3 = T('mes', 'mês.'); w.portaC = 1; w.agua = 0.02 + 0.05 * ramp(t, d1 - 0.3, d1 + 0.2) + 0.08 * ramp(t, d2 - 0.3, d2 + 0.3) + 0.09 * ramp(t, d3 - 0.5, d3 + 0.2); w.estC = L(0.55, 0.12, ramp(t, R.mes, d3)); w.nub = 1;
    const p: V3 = [0.15, DK, 13.0], k = 0.5 + 0.5 * Math.sin((t - R.mes) * 9), a = mao(p, 0.42, 0.74, 140); add({who: 'rival2', ...pes(p), act: 'idle', expr: 'grin', gaze: [-1, 1, 12.2], reach: {R: L3(mao(p, 0.28, 0.85, 140), a, k), L: mao(p, -0.3, 0.9, 140)}}); w.fechados.push({p: L3(mao(p, 0.28, 0.85, 140), a, k), c: Math.floor((t - R.mes) / 0.7), r: [0, 0, 0.25]});
    ENF.forEach(([who, x], i) => { const q: V3 = [x, 0, 12.1 - 0.06 * i]; w.molhados.push([q[0], w.agua, q[2]]); add({who, p: q, act: 'idle', expr: i % 2 ? 'sad' : 'worried', gaze: [0.1, 1, 13], seed: i * 1.7, reach: i === 0 ? {L: mao(q, -0.3, 1.0, 140)} : undefined}); });
    const bx = L(-5.4, 0.8, cl((t - (d2 - 0.3)) / 1.95)), by = w.agua - 0.06; if (t > d2 - 0.3) { w.barco = {p: [bx, by, 9.1], lado: -1}; const q: V3 = [bx - 0.05, by + 0.24 - 0.425, 9.18], m = mao(q, 0.34, 0.92 + 0.06 * Math.sin(t * 5), 140); w.remo = {a: [m[0], m[1] + 0.15, m[2]], b: [bx - 0.1 + 0.35 * Math.cos(t * 5), 0.02, 8.45]}; add({who: 'pescador', p: q, chao: q[1], sit: true, act: 'idle', expr: 'happy', gaze: 'cam', reach: {R: m, L: mao(q, 0.12, 0.8, 140)}}); }
  }
  if (n === 'acaba') {
    const ac = T('acaba', 'acabou.'); w.portaC = 1; w.agua = 0.24; w.estC = t < ac - 0.1 ? 0.07 : 0; const p: V3 = [0, DK, 13.0], u = ramp(t, ac - 0.15, ac + 0.2);
    add({who: 'rival2', ...pes(p), ...act(t, [[0, 'idle', 'worried'], [ac - 0.1, 'shrug', 'shock']]), gaze: t < ac - 0.1 ? [0.4, 0.5, 14] : 'cam', sweat: t > ac, reach: {L: mao(p, L(-0.25, -0.5, u), L(0.8, 1.05, u), 180), R: mao(p, L(0.25, 0.5, u), L(0.8, 1.05, u), 180)}, hand: {L: 'open', R: 'open'}});
  }
  if (n === 'fabrica') {
    const pa = T('fabrica', 'parou.'); w.agua = FAB.agua; w.fumo = 1 - ramp(t, pa - 0.6, pa + 0.5); const bx = L(-1.5, 0.3, ramp(t, R.fabrica - 1, R.abre)), y = w.agua - 0.06, q: V3 = [bx - 0.05, y + 0.24 - 0.425, 3.12], m = mao(q, 0.34, 0.9, 10); w.barco = {p: [bx, y, 3.2]}; w.remo = {a: [m[0], m[1] + 0.15, m[2]], b: [bx + 0.45, w.agua - 0.2, 3.75]};
    add({who: 'mechanic', p: q, chao: q[1], sit: true, ...act(t, [[0, 'idle', 'worried'], [pa, 'idle', 'sad']]), gaze: [0, 4, 0], reach: {R: m, L: mao(q, -0.2, 1.2, 10)}});
  }
  const freg: [Who, number, number, number][] = [['woman', -0.75, 6.1, 2], ['grandma', -1.5, 6.35, 3], ['cop', 0.95, 6.3, 0], ['baker', 1.48, 6.1, 4], ['kid', 0.66, 6.62, 5]];
  if (n === 'abre' || n === 'papel') {
    const ab = T('abre', 'abriu.'), ve = T('abre', 'vendeu'), nen = T('abre', 'nenhum.'), en = T('abre', 'entregou.'), va = T('papel', '"Vale'), fa = T('papel', 'faltar."'); w.agua = 0.24; w.portaS = ramp(t, ab - 0.35, ab + 0.45); w.estC = 0; w.cadeira = null;
    const h = path(t, [[ab + 0.35, 0.35, 3.7], [ab + 1.05, -0.02, 5.1]]), p: V3 = [h.p[0], DK, h.p[2]], W: V3 = [-0.75, 0, 6.1], m0 = mao(p, -0.34, 0.9), mw: V3 = [-0.42, 0.98, 5.95], u = ramp(t, en - 0.35, en + 0.05), aberto = pop(t, en + 0.05), nega = t > ve - 0.1 && t < nen + 0.5;
    const depois = n === 'papel';
    add({who: 'sol', ...pes(p), dist: h.dist, corre: h.corre, ...act(t, [[0, 'idle', 'smug'], [ab + 0.35, 'walk', 'happy'], [ab + 1.05, 'idle', 'happy'], [ve, 'idle', 'smirk'], [en - 0.1, 'idle', 'grin']]), gaze: nega ? 'cam' : [W[0], 1, W[2]], reach: depois ? {L: mao(p, -0.3, 0.72), R: mao(p, 0.42, 1.1 + 0.03 * Math.sin(t * 7))} : t > ab + 0.9 ? {L: L3(m0, mw, u), R: nega ? mao(p, 0.38 + 0.06 * Math.sin(t * 15), 1.12) : mao(p, 0.3, 0.72), kL: ramp(t, ab + 0.9, ab + 1.2) * (1 - ramp(t, en + 0.05, en + 0.4)), kR: ramp(t, ve - 0.2, ve)} : undefined, hand: nega ? {R: 'point'} : undefined});
    if (!depois && t > ab + 0.9) { if (aberto < 0.25) w.fechados.push({p: L3(m0, mw, u), c: 2, r: [0, 0, L(0, 0.1, u)], k: 1.1}); else w.guardas.push({p: mw, c: 2, a: aberto, r: [0, 0.2, 0.06]}); }
    freg.forEach(([who, x, z, c], i) => { const q: V3 = [x, 0, z]; if (!depois && who === 'kid') return; if (!depois) { w.molhados.push([x, w.agua, z]); const tem = i === 0; if (tem) w.vales.push({p: [x - 0.3, 1.0, z + 0.12], r: [0, 0, -0.1], k: 1.1}); add({who, p: q, ...act(t, [[0, 'idle', i % 2 ? 'sad' : 'worried'], [ab, 'idle', 'surprised'], [en, 'idle', tem ? 'grin' : 'happy']]), gaze: [p[0], 1, p[2]], seed: i * 1.9, reach: tem ? {L: [x - 0.3, 0.95, z + 0.1], R: mw, kR: ramp(t, en - 0.4, en)} : undefined}); return; }
      const s = LK[who] ?? 1, lado = x > 0 ? 1 : -1; if (i === 0) { const v: V3 = [x, 0.74, z + 0.16]; w.vales.push({p: v, r: [-0.06, 0, 0], k: 1.12, aberto: true}); w.guardas.push({p: [x - 0.3, 1.02, z - 0.16], c, r: [0, 0.2, -0.16]}); add({who, p: q, ...act(t, [[0, 'idle', 'surprised'], [fa - 0.2, 'idle', 'grin']]), gaze: t < fa ? [x, 0.9, z + 0.4] : 'cam', reach: {L: [x - 0.2, 0.66, z + 0.14], R: [x + 0.2, 0.66, z + 0.14]}}); }
      else { const g = mao(q, 0.34 * lado * s, 1.0 * s); w.guardas.push({p: g, c, k: s, r: [0, i * 0.4, 0.05 * lado]}); add({who, p: q, act: 'idle', expr: 'grin', gaze: 'cam', seed: i * 1.9, reach: lado > 0 ? {R: g} : {L: g}}); } }); void va;
  }
  if (n === 'carroca') {
    const ni = T('carroca', 'ninguém'), fb = T('carroca', 'fábrica'), v = T('carroca', 'vendia'); w.nub = w.chuva = 0; const c = path(t, [[fb + 0.1, 1.15, 2.6], [R.porao + 1.1, -1.2, 2.6]]), h: V3 = [c.p[0] - 1.52, 0, 2.66]; w.carroca = {p: c.p, dist: -c.dist, n: 22};
    add({who: 'sol', p: h, dist: c.dist, corre: c.corre, ...act(t, [[0, 'idle', 'happy'], [ni, 'idle', 'smug'], [fb + 0.1, 'walk', 'grin']]), gaze: 'cam', reach: {R: [c.p[0] - 1.3, 0.66, 2.72]}});
    const o: V3 = [2.3, 0, 2.3]; add({who: 'mechanic', p: o, ...act(t, [[0, 'idle', 'sad'], [fb, 'shrug', 'sad']]), gaze: [h[0], 1, h[2]], reach: {R: mao(o, 0.36, 0.95)}}); w.moedas.push({p: [2.66, 1.02, 2.44], n: 2}); void v;
  }
  if (n === 'porao') {
    const q = T('porao', 'enchia'), po = T('porao', 'porão.'), p: V3 = [0.25, 0, 0.2], k = ramp(t, q - 0.2, po + 0.05), a: V3 = [0.62, 1.16, 0.3], b: V3 = [1.2, 1.22, -0.5]; void b; w.nub = w.chuva = 0;
    add({who: 'sol', p, ...act(t, [[0, 'idle', 'happy'], [po - 0.1, 'idle', 'grin']]), gaze: t > po ? 'cam' : [1.4, 1.2, 0], reach: {R: L3(mao(p, 0.34, 0.92), a, k), L: mao(p, -0.34, 0.95)}}); w.fechados.push({p: L3(mao(p, 0.34, 0.92), a, k), c: 4, k: 1.15}, {p: mao(p, -0.34, 0.95), c: 1, k: 1.15}, {p: mao(p, -0.3, 0.97, 0, 0.07), c: 2, k: 1.15, r: [0, 0, 0.12]}, {p: mao(p, -0.38, 0.97, 0, 0.05), c: 3, k: 1.15, r: [0, 0, -0.14]});
  }
  if (n === 'fim') {
    const en = T('fim', 'encharcado:'), me = T('fim', '"Me'), um = T('fim', 'um?"'), ol = T('fim', 'olhou'), ce = T('fim', 'céu:'), cl0 = T('fim', '"Claro.'), so = T('fim', 'sol."'); w.agua = 0.24; w.portaS = 1; w.estC = 0; w.estS = 0.5;
    const h = path(t, [[R.fim - 0.4, 0.75, 9.3], [me - 0.25, 0.42, 6.15]]), s: V3 = [CAD[0], DK, CAD[2]]; w.molhados.push([h.p[0], w.agua, h.p[2]]);
    add({who: 'rival2', p: h.p, dist: h.dist, corre: h.corre, ...act(t, [[0, 'walk', 'worried'], [me - 0.25, 'talk', 'sad'], [um + 0.5, 'idle', 'worried'], [cl0 + 0.1, 'idle', 'happy'], [so - 0.1, 'idle', 'shock']]), talk: t > me - 0.05 && t < um + 0.35, gaze: [s[0], 1, s[2]], reach: t > me - 0.3 ? {L: mao(h.p, -0.36, 1.0, 20), R: mao(h.p, 0.34, 0.86, 20), kL: ramp(t, me - 0.25, me + 0.05) * (1 - ramp(t, so - 0.1, so + 0.2)), kR: 0} : undefined, hand: {L: 'open'}});
    const c: V3 = [s[0] + 0.36, 0.95, s[2] + 0.28]; w.fechados.push({p: c, c: 1, k: 1.0}); add({who: 'sol', p: s, sit: true, chao: DK, ...act(t, [[0, 'idle', 'smug'], [me, 'idle', 'neutral'], [ol, 'idle', 'surprised'], [cl0 - 0.05, 'talk', 'happy'], [so + 0.3, 'idle', 'wink']]), talk: t > cl0 - 0.05 && t < so + 0.3, gaze: t > ol && t < cl0 - 0.05 ? [s[0] + 0.6, 4, s[2] + 2] : t > so ? 'cam' : [h.p[0], 1.2, h.p[2]], reach: {R: c, L: [s[0] - 0.24, DK + 0.55, s[2] + 0.2]}}); void en; void ce;
  }
  autoGaze(P, []);
  return {people: P, carts: [], extra: ['semluz'], cars, meters: [], things: {}, clock: 10, nStoryCars: 0, w};
}
const LK: Partial<Record<Who, number>> = {kid: 0.64, grandma: 0.95};
/** abre com um leve passo além e volta */
function pop(t: number, t0: number) { const u = cl((t - t0) / 0.3); return u <= 0 ? 0 : Math.min(1.06, 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2); }
