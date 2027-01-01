// Encenação: quem / o que está onde em cada quadro. Tudo em segundos reais da voz.
import {TOTAL, shotAt, T} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {seq, type PersonP} from '../../engine/chars/rig';
import type {Who, Expr} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {SHOT_REAL as R} from './timeline';
import {MESAS, MH, MD, SENTA, ARQ, AD, PALCO, CMESA, ZB, type V3, ASSENTO} from './world';
import {LOOKS} from '../../engine/chars/charparts';
export {TOTAL, shotAt};
export type World = {lugar: 'escritorio' | 'rua' | 'casa'; hora: number; porta: number; ab?: (i: number) => number; mesaDele: {y: number; esc: V3} | null; maquina: {p: V3; ry?: number; aberta?: number} | null; carrinho: {p: V3; dist?: number} | null; bolo: {p: V3; k?: number} | null; pilhas: {p: V3; n?: number; s?: number}[]; pasta: {p: V3; r?: V3; k?: number} | null; papel: {p: V3; r: V3} | null; carimbo: V3 | null; chave: {p: V3; r?: V3; k?: number} | null; cracha: {p: V3; r?: V3; k?: number} | null; crachaEm: Who | null; molhados: V3[]; /** força da sombra de contato (1 = normal) */ aoK?: number};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (u: number) => { u = cl(u); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u;
const ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a)), L3 = (a: V3, b: V3, u: number): V3 => [L(a[0], b[0], u), L(a[1], b[1], u), L(a[2], b[2], u)];
function path(t: number, K: [number, number, number][]) {
  let d = 0; if (t <= K[0][0]) return {p: [K[0][1], 0, K[0][2]] as V3, dist: 0, anda: false, corre: undefined as [number, number] | undefined};
  for (let i = 1; i < K.length; i++) { const [a, x0, z0] = K[i - 1], [b, x1, z1] = K[i], D = Math.hypot(x1 - x0, z1 - z0); if (t < b) { const u = sm((t - a) / (b - a)); return {p: [L(x0, x1, u), 0, L(z0, z1, u)] as V3, dist: d + D * u, anda: D > 0, corre: (D > 0 ? [(x1 - x0) / D, (z1 - z0) / D] : undefined) as [number, number] | undefined}; } d += D; }
  const k = K[K.length - 1]; return {p: [k[1], 0, k[2]] as V3, dist: d, anda: false, corre: undefined as [number, number] | undefined};
}
const act = (t: number, l: [number, any, Expr?][]) => seq(t * 30, l.map(([a, b, c]) => [a * 30, b, c] as [number, any, Expr?]));
/** peça que cai do alto na palavra e assenta com peso */
const cai = (t: number, t0: number): {y: number; esc: V3} | null => { if (t < t0 - 0.4) return null; const u = (t0 - t) / 0.4, y = u > 0 ? 3.8 * (1 - (1 - u) * (1 - u)) : 0, s = u > 0 ? 0 : 0.14 * Math.exp(9 * u * 0.4) * Math.cos(26 * u * 0.4); return {y, esc: [1 + s * 0.4, 1 - s, 1 + s * 0.4]}; };
const [DX, DZ] = MESAS[0], CAD0: V3 = [DX, 0, DZ - SENTA];
/** colega sentado à mesa i, batucando na máquina */
const colega = (who: Who, i: number, t: number, o: Partial<PersonP> = {}): PersonP => { const [x, z] = MESAS[i], k = 0.035 * Math.abs(Math.sin(t * 9 + i * 2)), dx = i % 2 ? 0.1 : -0.15; return {who, p: [x, ASSENTO.topo * (1 - (LOOKS[who].scale ?? 1)), z - SENTA], sit: true, act: 'idle', expr: 'neutral', seed: i * 2.3, gaze: [x, 0.6, z + 0.6], reach: {L: [x + dx - 0.13, MH + 0.13 + k, z - 0.16], R: [x + dx + 0.13, MH + 0.165 - k, z - 0.16]}, ...o} as PersonP; };
const EQUIPE: [Who, number][] = [['youngwoman', 1], ['shopper2', 2], ['magee', 3], ['shopper', 4], ['oldman', 5]];
const equipe = (t: number, fora: Who[] = [], o: (w: Who, i: number) => Partial<PersonP> = () => ({})) => EQUIPE.filter(([w]) => !fora.includes(w)).map(([w, i]) => colega(w, i, t, o(w, i)));
/** pasta segurada por uma pessoa: mãos nas bordas */
const bordas = (c: V3, ry: number, k = 1): {L: V3; R: V3} => ({L: [c[0] - 0.2 * k * Math.cos(ry), c[1] - 0.04, c[2] + 0.2 * k * Math.sin(ry) + 0.03], R: [c[0] + 0.2 * k * Math.cos(ry), c[1] - 0.04, c[2] - 0.2 * k * Math.sin(ry) + 0.03]});
export function stage(f: number): Stage {
  const n = shotAt(f).name, t = f / 30, P: PersonP[] = [];
  const w: World = {lugar: n === 'casa' ? 'casa' : n === 'predio' ? 'rua' : 'escritorio', hora: 10.2, porta: 0, mesaDele: {y: 0, esc: [1, 1, 1]}, maquina: null, carrinho: null, bolo: null, pilhas: [], pasta: null, papel: null, carimbo: null, chave: null, cracha: null, crachaEm: null, molhados: []};
  if (n === 'mesa' || n === 'ali') {
    const k = (t * 1.35) % 1, b = k < 0.35 ? 1 - sm(k / 0.35) : k < 0.45 ? 0 : sm((k - 0.45) / 0.55), ali = n === 'ali', who: Who = ali ? 'heroi2' : 'heroi';
    w.pilhas = [{p: [DX - 0.42, MH, DZ + 0.06], n: 9, s: 1}, {p: [DX + 0.1, MH, DZ - 0.04], n: 2, s: 4}]; const cb: V3 = [DX + 0.12, MH + 0.05 + 0.24 * b, DZ - 0.1];
    w.carimbo = cb; w.crachaEm = who;
    P.push({who, p: CAD0, sit: true, ...act(t, [[0, 'idle', 'happy'], [T('mesa', 'nunca'), 'idle', 'smug'], [R.ali, 'idle', 'happy'], [T('ali', 'atrasado.'), 'idle', 'grin']]), gaze: 'cam', reach: {R: [cb[0] + 0.02, cb[1] + 0.13, cb[2] + 0.03], L: [DX - 0.34, MH + 0.27, DZ - 0.08]}} as PersonP);
    P.push(...equipe(t, [], (q, i) => ali ? {expr: 'happy', gaze: [DX, 1, DZ], ...(i % 2 ? {act: 'wave', reach: undefined} : {})} : {}));
  }
  if (n === 'chuva') {
    const fa = T('chuva', 'falar.'), al = T('chuva', 'Alguém'), ps = T('chuva', 'pasta'), es = T('chuva', '"Está'), at = T('chuva', 'atrasado!"'), ol = T('chuva', 'olhou'), se = T('chuva', 'sentou.'), en = T('chuva', 'entrou');
    w.porta = ramp(t, R.chuva + 0.2, en - 0.15) * (1 - 0.0 * t); const HP: [number, number] = [-6.75, 0.15];
    const h = path(t, [[R.chuva + 0.55, -7.7, ZB - 0.35], [fa - 0.75, HP[0], HP[1]], [ol + 0.5, HP[0], HP[1]], [ol + 0.95, -5.9, 0.74], [ol + 1.15, -5.5, 0.56], [se - 0.02, CAD0[0] - 0.02, CAD0[2] + 0.16]]), sent = t >= se, c = path(t, [[al - 0.95, -4.3, -0.45], [ps - 0.1, -5.78, 0.12], [se + 2, -5.78, 0.12]]);
    const mC: V3 = [c.p[0] - 0.18, 0.9, c.p[2] + 0.26], mH: V3 = [h.p[0] + 0.1, 0.84, h.p[2] + 0.28], u = ramp(t, ps - 0.05, T('chuva', 'mão') + 0.1), q = sent ? [DX, 0.78, DZ - 0.3] as V3 : L3(mC, mH, u), ry = L(-0.35, 0.12, u), B = bordas(q, ry), dele = t > ps + 0.15;
    if (t > al - 0.95) w.pasta = {p: q, r: [sent ? -0.5 : -0.25, sent ? 0 : ry, 0]};
    P.push({who: 'heroi', p: sent ? [DX, 0.05 * (1 - ramp(t, se, se + 0.14)), CAD0[2] + 0.16 * (1 - ramp(t, se, se + 0.14))] : h.p, view: sent ? 'front' : undefined, dist: h.dist, corre: h.corre, sit: sent, ...act(t, [[0, 'walk', 'worried'], [fa - 0.75, 'idle', 'surprised'], [fa - 0.25, 'pointUp' as any, 'surprised'], [al + 0.2, 'idle', 'surprised'], [es, 'idle', 'shock'], [ol - 0.3, 'idle', 'worried'], [ol + 0.5, 'walk', 'smirk'], [se, 'idle', 'happy']].map(([a, b, e]) => [a, b === 'pointUp' ? 'talk' : b, e] as any)), talk: t > fa - 0.4 && t < al, gaze: t < al ? 'cam' : t < ol - 0.3 ? [c.p[0], 1.2, c.p[2]] : t < ol + 0.1 ? [-7.7, 1.2, ZB] : t < se ? q : 'cam',
      reach: sent ? {L: [DX - 0.2, 0.76, DZ - 0.26], R: [DX + 0.2, 0.76, DZ - 0.26]} : dele ? {L: B.L, R: B.R, kL: u, kR: u} : t > fa - 0.3 && t < ps ? {R: [h.p[0] + 0.34, 1.12, h.p[2] + 0.15]} : undefined} as PersonP);
    if (t < se + 0.3 && t > R.chuva + 0.5) w.molhados.push(sent ? CAD0 : h.p);
    if (t > al - 0.95) P.push({who: 'chefe', p: c.p, dist: c.dist, corre: c.corre, ...act(t, [[0, 'walk', 'angry'], [ps - 0.1, 'idle', 'angry'], [es - 0.05, 'talk', 'rage'], [at + 0.75, 'idle', 'smug']]), talk: t > es - 0.05 && t < at + 0.55, gaze: [h.p[0], 1.2, h.p[2]], reach: t < ps + 0.35 ? {L: B.L, R: B.R, kL: 1 - ramp(t, ps - 0.04, ps + 0.3), kR: 1 - ramp(t, ps - 0.04, ps + 0.3)} : t > es - 0.1 && t < at + 0.7 ? {R: [c.p[0] + 0.33, 1.1 + 0.05 * Math.sin(t * 16), c.p[2] + 0.12]} : undefined} as PersonP);
    P.push(...equipe(t, ['magee'], () => t > es ? {gaze: [-6.3, 1, 0.1], expr: 'surprised'} : {})); w.hora = 9.25; w.mesaDele = null;
  }
  if (n === 'anos') {
    const me = T('anos', 'mesa.'), cr = T('anos', 'crachá.'), bo = T('anos', 'bolo'), an = T('anos', 'aniversário.'), D = cai(t, me); w.mesaDele = D ?? null; w.hora = 9 + (t - R.anos) * 1.2;
    if (D && D.y < 0.01) w.pilhas = [{p: [DX - 0.44, MH, DZ + 0.05], n: 4 + Math.floor(cl((t - me) / 5) * 6), s: 1}];
    const sent = true, who: Who = t > an - 0.2 ? 'heroi2' : 'heroi', hp: V3 = sent ? CAD0 : [DX, 0, DZ - SENTA - 0.02]; if (t < cr + 0.12 && t > cr - 0.45) { const u = ramp(t, cr - 0.45, cr); w.cracha = {p: L3([DX + 0.9, 1.9, DZ + 0.7], [DX + 0.12, 0.75, DZ - 0.38], u), r: [0, 0, 6.28 * (1 - u) - 0.06], k: L(2.2, 0.72, u)}; } if (t >= cr + 0.12) w.crachaEm = who;
    P.push({who, p: hp, sit: sent, ...act(t, [[0, 'idle', 'worried'], [me - 0.3, 'idle', 'surprised'], [me + 0.3, 'idle', 'happy'], [cr, 'idle', 'proud'], [bo, 'idle', 'surprised'], [an, 'idle', 'grin']]), gaze: 'cam', reach: {L: L3([DX - 0.13, 0.55, DZ - 0.58], [DX - 0.3, MH + 0.05, DZ - 0.34], ramp(t, me - 0.34, me - 0.08)), R: L3([DX + 0.13, 0.55, DZ - 0.58], [DX + 0.3, MH + 0.05, DZ - 0.34], ramp(t, me - 0.34, me - 0.08))}} as PersonP);
    const g = path(t, [[bo - 1.2, -2.35, 0.2], [bo + 0.35, DX + 1.04, DZ - 0.18]]), u = ramp(t, bo + 0.3, bo + 0.75), b0: V3 = [g.p[0] - 0.2, 0.89, g.p[2] + 0.28], bp = L3(b0, [DX + 0.4, MH, DZ + 0.03], u); bp[1] += 0.12 * Math.sin(Math.PI * u);
    if (t > bo - 1.25) { w.bolo = {p: bp}; P.push({who: 'youngwoman', p: g.p, dist: g.dist, corre: g.corre, ...act(t, [[0, 'walk', 'happy'], [bo + 0.35, 'idle', 'grin']]), gaze: [DX, 1, DZ], reach: t < bo + 0.9 ? {L: [bp[0] - 0.2, bp[1] + 0.02, bp[2] + 0.04], R: [bp[0] + 0.2, bp[1] + 0.02, bp[2] + 0.04], kL: 1 - ramp(t, bo + 0.3, bo + 0.8), kR: 1 - ramp(t, bo + 0.3, bo + 0.8)} : undefined} as PersonP); }
    if (t > bo - 0.6) P.push({who: 'chefe', p: [DX - 1.02, 0, DZ - 0.42], act: 'cheer', lf: (t - bo + 0.6) * 30, expr: 'happy', gaze: [DX, 1, DZ]} as PersonP);
    P.push(...equipe(t, t > bo - 1.25 ? ['youngwoman'] : [], () => t > bo ? {expr: 'happy', gaze: [DX, 1, DZ]} : {}));
  }
  if (n === 'cafe') {
    const es = T('cafe', 'estranhou:'), q1 = T('cafe', '"O'), aq = T('cafe', 'aqui?"'), so = T('cafe', 'sorriu:'), q2 = T('cafe', '"O', 2), fz = T('cafe', 'fazer."'); w.hora = 15.1;
    const c = path(t, [[R.cafe - 0.3, -2.1, 1.95], [es, -3.3, 1.95]]); w.carrinho = {p: [c.p[0] - 0.72, 0, c.p[2] + 0.04], dist: c.dist}; w.crachaEm = 'heroi2'; w.pilhas = [{p: [DX - 0.44, MH, DZ + 0.05], n: 12, s: 1}, {p: [DX - 0.1, MH, DZ + 0.1], n: 7, s: 3}];
    P.push({who: 'woman', p: c.p, dist: c.dist, corre: c.corre, ...act(t, [[0, 'walk', 'neutral'], [es, 'idle', 'smirk'], [q1, 'talk', 'worried'], [so, 'cross', 'smirk'], [fz + 0.2, 'idle', 'surprised']]), talk: t > q1 && t < aq + 0.4, gaze: [DX, 1, DZ - 0.4], reach: t < q1 ? {L: [c.p[0] - 0.25, 0.9, c.p[2] + 0.14], R: [c.p[0] - 0.22, 0.9, c.p[2] - 0.04]} : t < so ? {L: [c.p[0] - 0.36, 1.0 + 0.04 * Math.sin(t * 9), c.p[2] - 0.05]} : undefined} as PersonP);
    P.push({who: 'heroi2', p: CAD0, sit: true, ...act(t, [[0, 'idle', 'neutral'], [q1, 'idle', 'surprised'], [so, 'idle', 'smug'], [q2, 'talk', 'happy'], [fz + 0.45, 'idle', 'smug']]), talk: t > q2 && t < fz + 0.4, gaze: t < q2 ? [c.p[0], 1.1, c.p[2]] : 'cam', reach: {L: [DX - 0.16, MH + 0.22, DZ - 0.05], R: t > q2 ? [DX + 0.42, 0.98 + 0.03 * Math.sin(t * 8), DZ - 0.15] : [DX + 0.28, MH + 0.05, DZ - 0.34]}} as PersonP);
    P.push(...equipe(t));
  }
  if (n === 'faztudo') {
    const co = T('faztudo', 'Consertava'), mq = T('faztudo', 'máquina,'), ac = T('faztudo', 'achava'), pd = T('faztudo', 'perdido,'), ca = T('faztudo', 'acalmava'), fu = T('faztudo', 'furioso.'); w.hora = 16.4;
    const [x1, z1] = MESAS[1], [x2, z2] = MESAS[2], A: [number, number] = [x1 - 0.98, z1 + 0.1], B_: [number, number] = [x2 - 1.12, z2 + 0.62], C: [number, number] = [3.66, 1.35];
    const c1 = ac - 0.16, c2 = ca - 0.12;   // montagem: três trabalhos, corte seco, ele já em ação em cada um
    const h = t < c1 ? path(t, [[R.faztudo, A[0], A[1]]]) : t < c2 ? path(t, [[c1, B_[0], B_[1]]]) : path(t, [[c2, C[0], C[1]]]);
    const mpos: V3 = [x1 - 0.46, MH, z1 + 0.05], conserta = t > co - 0.2 && t < c1, acha = t > ac && t < c2, ab = conserta ? Math.abs(Math.sin((t - co) * 9)) * (1 - ramp(t, mq + 0.1, mq + 0.3)) : 0; w.maquina = {p: mpos, ry: Math.PI, aberta: ab};
    if (t > c1) { const u = ramp(t, ac + 0.25, pd - 0.05); w.papel = {p: L3([B_[0] + 0.36, 0.05, B_[1] + 0.2], [h.p[0] + 0.4, 1.02, h.p[2] + 0.15], u), r: [L(-1.5, 0, u), 0, 0.15]}; const q = ramp(t, pd + 0.3, pd + 0.52); if (q > 0) w.papel = {p: L3([B_[0] + 0.4, 1.02, B_[1] + 0.15], [x2 - 0.52, MH + 0.012, z2 + 0.16], q), r: [L(0, -1.57, q), 0, 0.15]}; }
    P.push({who: 'heroi2', p: h.p, dist: h.dist, corre: h.corre, ...act(t, [[0, 'walk', 'happy'], [co - 0.1, 'idle', 'smirk'], [c1, 'idle', 'surprised'], [pd - 0.1, 'idle', 'grin'], [c2, 'talk', 'happy']]), talk: t > c2, gaze: conserta ? mpos : acha ? 'cam' : t > c2 ? [4.6, 1.2, 1.3] : undefined,
      reach: conserta ? {R: [mpos[0] - 0.14, MH + 0.24 + 0.05 * ab, mpos[2] + 0.14], L: [mpos[0] - 0.24, MH + 0.1, mpos[2] + 0.2]} : acha && w.papel ? {R: [w.papel.p[0] - 0.02, w.papel.p[1] - 0.12, w.papel.p[2] + 0.02], kR: ramp(t, ac + 0.3, pd - 0.02) * (1 - ramp(t, pd + 0.34, pd + 0.55))} : t > c2 ? {R: [4.06, 0.95, 1.4], kR: 1, L: [3.36, 1.0 + 0.04 * Math.sin(t * 8), 1.5]} : undefined} as PersonP); w.crachaEm = 'heroi2';
    const calmo = ramp(t, fu - 0.1, fu + 0.35); P.push({who: 'rancher', p: [4.55, 0, 1.25], ...act(t, [[0, 'talk', 'rage'], [fu + 0.15, 'idle', 'happy']]), talk: t < fu, gaze: [3.5, 1.1, 1.3], reach: calmo < 0.5 ? {L: [4.22, 1.02 + 0.09 * Math.sin(t * 15), 1.38], R: [4.88, 1.02 - 0.09 * Math.sin(t * 15), 1.4]} : undefined} as PersonP);
    P.push(...equipe(t, [], (q, i) => i === 1 ? {expr: t > mq ? 'grin' : 'worried', reach: undefined, gaze: mpos} : i === 2 ? {expr: t > pd - 0.1 ? 'grin' : 'worried', reach: undefined, gaze: [x2 - 0.9, 0.9, z2 + 0.4]} : {}));
  }
  if (n === 'diretor' || n === 'pergunta' || n === 'chave') {
    const de = T('diretor', 'decidiu:'), di = T('diretor', 'diretor.'), fa = T('diretor', 'Faltava'), g1 = T('diretor', 'gaveta.'), n1 = T('diretor', 'Nada.'), ar = T('diretor', 'arquivo'), n2 = T('diretor', 'Nada.', 2), sl = T('pergunta', 'salário?'), ti = T('chave', 'tirou'), ch = T('chave', 'chave'), al = T('chave', 'aluguel."'); w.hora = 17.6;
    const H0 = PALCO, R0: V3 = [5.46, 0, -1.99], K = (i: number) => (i * 7) % 12; w.ab = (i) => i === 2 ? ramp(t, g1 - 0.25, g1 + 0.1) : ramp(t, ar + K(i) * 0.05 - 0.1, ar + K(i) * 0.05 + 0.15); w.crachaEm = 'heroi2';
    const mao: V3 = [H0[0] - 0.47, 0.98, H0[2] + 0.24], bolso: V3 = [H0[0] - 0.2, 0.46, H0[2] + 0.14], uk = ramp(t, ti + 0.3, ch), hp = n === 'chave' ? L3(bolso, mao, uk) : undefined; if (t > ti + 0.3) { const o = 0.12 * Math.sin((t - ch) * 7) * Math.exp(-(t - ch) * 1.2); w.chave = {p: [hp![0], hp![1] + 0.0, hp![2] + 0.05], r: [0, 0.15, t > ch ? o : 0], k: L(0.5, 1.15, uk)}; }
    P.push({who: 'heroi2', p: H0, ...act(t, [[0, 'idle', 'surprised'], [di, 'proud', 'grin'], [n1, 'idle', 'worried'], [R.pergunta, 'idle', 'worried'], [R.chave, 'idle', 'smirk'], [T('chave', '"Do') - 0.05, 'idle', 'smug']]), talk: t > T('chave', '"Do') && t < al + 0.5, sweat: t > n1 && t < R.chave, gaze: t < di ? [3.2, 1.2, 0.9] : t < R.chave ? (t > g1 - 0.3 ? [5.6, 1.2, -2] : 'cam') : 'cam', reach: hp ? {L: [hp[0], hp[1] + 0.05, hp[2] + 0.02]} : undefined} as PersonP);
    P.push({who: 'chefe', p: [H0[0] - 1.02, 0, H0[2] - 0.05], ...act(t, [[0, 'idle', 'smug'], [de, 'talk', 'grin'], [di + 0.5, 'idle', 'happy'], [n1, 'idle', 'surprised'], [n2, 'idle', 'shock'], [R.pergunta, 'idle', 'shock']]), talk: t > de && t < di + 0.4, gaze: t > g1 - 0.3 && t < R.pergunta ? [5.6, 1.2, -2] : [H0[0], 1.2, H0[2]], reach: t > de - 0.1 && t < fa + 0.6 ? {R: [H0[0] - 0.63, 0.98, H0[2] + 0.1], kR: ramp(t, de - 0.1, de + 0.3)} : undefined} as PersonP);
    const gp: V3 = [ARQ[0] - 0.05, 0.665, ARQ[2] + AD / 2 + 0.06 + 0.52 * w.ab(2)]; P.push({who: 'professora', p: R0, ...act(t, [[0, 'idle', 'happy'], [g1 - 0.3, 'idle', 'neutral'], [n1, 'idle', 'surprised'], [n2, 'idle', 'shock'], [R.pergunta - 0.05, 'talk', 'shock'], [T('pergunta', 'E') - 0.1, 'talk', 'surprised'], [R.chave, 'idle', 'surprised']]), talk: t > R.pergunta - 0.05 && t < R.chave - 0.2, gaze: t > g1 - 0.4 && t < R.pergunta ? [6.4, 1.1, -2.6] : [H0[0], 1.2, H0[2]], reach: t > g1 - 0.45 && t < g1 + 0.35 ? {R: gp, kR: ramp(t, g1 - 0.45, g1 - 0.25) * (1 - ramp(t, g1 + 0.1, g1 + 0.35))} : t > R.pergunta - 0.1 && t < R.chave ? {L: [R0[0] - 0.36, 1.0 + 0.05 * Math.sin(t * 9), R0[2] + 0.2]} : undefined} as PersonP); void sl;
    P.push(...equipe(t, [], (q, i) => ({reach: undefined, act: t > di && t < g1 - 0.4 ? 'wave' : 'idle', lf: 99, expr: t < di ? 'neutral' : t < n1 ? 'happy' : t < n2 ? 'surprised' : 'shock', gaze: [H0[0], 1.1, H0[2]]})));
  }
  if (n === 'predio') {
    const so = T('predio', 'só'), cb = T('predio', 'cobrar.'), p: V3 = [0.15, 0, 6.5]; w.molhados = [p]; w.chave = {p: [p[0] - 0.46, 0.94, p[2] + 0.2], r: [0, 0, 0.05 * Math.sin(t * 5)], k: 0.85};
    P.push({who: 'heroi', p, ...act(t, [[0, 'idle', 'smug'], [so, 'idle', 'neutral'], [cb, 'idle', 'angry']]), gaze: 'cam', reach: {L: [p[0] - 0.46, 0.99, p[2] + 0.18]}} as PersonP); void so;
  }
  if (n === 'casa') {
    const p: V3 = [CMESA[0] - 0.35, 0, CMESA[2] - 0.62], ng = T('casa', 'ninguém');
    P.push({who: 'heroi', p, sit: true, ...act(t, [[0, 'idle', 'sad'], [ng, 'idle', 'sad']]), gaze: t < ng - 0.2 ? [CMESA[0] - 0.3, 0.75, CMESA[2] + 0.2] : [CMESA[0] + 0.5, 0.9, CMESA[2] - 0.5], reach: {L: [p[0] - 0.24, 0.79, p[2] + 0.25], R: [p[0] + 0.3, 0.84, p[2] + 0.4]}} as PersonP);
  }
  if (n === 'fim') {
    const en = T('fim', 'entrou'), ve = T('fim', 'velho'), ps = T('fim', 'pasta'), es = T('fim', '"Está'), at = T('fim', 'atrasado!"'), HP: [number, number] = [-6.75, 0.15]; w.hora = 9.25; w.porta = ramp(t, R.fim + 0.25, en - 0.1);
    const r = path(t, [[R.fim + 0.55, -7.7, ZB - 0.35], [ve - 0.15, HP[0], HP[1]]]), v = path(t, [[ve - 0.9, -4.5, -0.45], [ps - 0.1, -5.78, 0.12]]), mC: V3 = [v.p[0] - 0.18, 0.9, v.p[2] + 0.26], mH: V3 = [r.p[0] + 0.1, 0.84, r.p[2] + 0.28], u = ramp(t, ps - 0.05, T('fim', 'mão') + 0.1), q = L3(mC, mH, u), ry = L(-0.35, 0.12, u), B = bordas(q, ry);
    w.pasta = {p: q, r: [-0.25, ry, 0]}; w.molhados.push(r.p); w.crachaEm = 'heroi3';
    P.push({who: 'youngman', p: r.p, dist: r.dist, corre: r.corre, ...act(t, [[0, 'walk', 'worried'], [ve - 0.15, 'talk', 'surprised'], [ps, 'idle', 'surprised'], [es, 'idle', 'shock']]), talk: t > ve - 0.1 && t < ps, gaze: t < ve ? 'cam' : [v.p[0], 1.2, v.p[2]], reach: t > ps + 0.15 ? {L: B.L, R: B.R, kL: u, kR: u} : undefined} as PersonP);
    P.push({who: 'heroi3', p: v.p, dist: v.dist, corre: v.corre, ...act(t, [[0, 'walk', 'happy'], [ps - 0.1, 'idle', 'smug'], [es - 0.05, 'talk', 'grin'], [at + 0.6, 'wink', 'wink']]), talk: t > es - 0.05 && t < at + 0.55, gaze: t > at + 0.55 ? 'cam' : [r.p[0], 1.2, r.p[2]], reach: t < ps + 0.35 ? {L: B.L, R: B.R, kL: 1 - ramp(t, ps - 0.04, ps + 0.3), kR: 1 - ramp(t, ps - 0.04, ps + 0.3)} : t > es - 0.1 ? {R: [v.p[0] + 0.34, 1.12 + 0.04 * Math.sin(t * 12), v.p[2] + 0.12]} : undefined} as PersonP);
    P.push(...equipe(t, ['magee']));
  }
  void MD; autoGaze(P, []);
  return {people: P, carts: [], extra: ['semluz'], cars: [], meters: [], things: {}, clock: 10, nStoryCars: 0, w};
}
