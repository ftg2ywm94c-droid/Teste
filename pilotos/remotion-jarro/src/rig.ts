// @ts-nocheck
// Rig facial paramétrico: avalia, para um personagem e um instante, todos os parâmetros da expressão a partir de
// expressoes.json (biblioteca única) + roteiro-expressoes.json (o que entra em cada palavra). Regras de tempo da
// especificação EXPRESSÕES, CÂMERA E COR: troca 160 ms easeOutCubic (olho e boca com overshoot de 10 %), pico segurado,
// relaxa ao neutro em 300 ms, cabeça 250 ms easeInOut começando 80 ms depois da pupila, piscar 2,4–4,0 s, idle.
import LIB from '../expressoes.json';
import ROT from '../roteiro-expressoes.json';

const EX = LIB.expressoes;
const NEU = EX['neutro'];
const NORM = ['olho_abertura', 'pupila_tamanho', 'olhar_x', 'olhar_y', 'sobrancelha_altura', 'sobrancelha_angulo',
  'boca_abertura', 'boca_largura', 'boca_curva', 'cabeca_inclinacao', 'cabeca_giro', 'corpo_squash', 'bochecha',
  'lagrima', 'suor', 'boca_assimetria', 'boca_ondulada', 'sobrancelha_assimetria', 'pele_verde', 'olheira'];
const DISC = ['iris', 'dentes', 'simbolo'];
const HEAD = new Set(['cabeca_inclinacao', 'cabeca_giro']);
const OVER = new Set(['olho_abertura', 'boca_abertura']);
const READ = new Set(['olho_abertura', 'sobrancelha_altura', 'sobrancelha_angulo', 'boca_abertura', 'boca_largura', 'boca_curva']);
const D_FACE = 0.16, D_HEAD = 0.25, LEAD = 0.08, RELAX = 0.3;

const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
const easeOutBack = (x) => {const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);};
const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const cl = (x, a, b) => Math.max(a, Math.min(b, x));

function target(ev) {
  const p = EX[ev.exp];
  if (!p) throw new Error('expressão fora da biblioteca: ' + ev.exp);
  const out = {};
  const lr = p.leitura || 1;
  for (const k of NORM) {
    const n = NEU[k] ?? 0, v = p[k] ?? n;
    out[k] = n + (v - n) * ev.int * (READ.has(k) ? lr : 1);
  }
  return out;
}

const CACHE = {};
export function timeline(name, words, rot = ROT, tag = 'jarro') {
  const ck = tag + '|' + name;
  if (CACHE[ck]) return CACHE[ck];
  const evs = (rot[name] || []).map((e) => {
    const peak = e.t ?? words[e.palavra].s;
    return {...e, peak, t: target(e), hold: e.pico_ms / 1000};
  });
  // valores de partida de cada evento (o que estava valendo no instante em que ele começa)
  const at = (i, t, k) => {
    if (i < 0) return NEU[k] ?? 0;
    const e = evs[i];
    const d = HEAD.has(k) ? D_HEAD : D_FACE, s0 = e.peak - D_FACE + (HEAD.has(k) ? LEAD : 0);
    const from = e.from[k];
    if (t < s0) return from;
    if (t < s0 + d) {
      const x = (t - s0) / d;
      const f = HEAD.has(k) ? easeInOut(x) : OVER.has(k) ? easeOutBack(x) : easeOutCubic(x);
      return from + (e.t[k] - from) * f;
    }
    const last = i === evs.length - 1;
    const hEnd = s0 + d + e.hold;
    if (last || t < hEnd) return e.t[k];
    if (t < hEnd + RELAX) return e.t[k] + ((NEU[k] ?? 0) - e.t[k]) * easeInOut((t - hEnd) / RELAX);
    return NEU[k] ?? 0;
  };
  evs.forEach((e, i) => {
    e.from = {};
    const s0 = e.peak - D_FACE;
    for (const k of NORM) e.from[k] = at(i - 1, s0 + (HEAD.has(k) ? LEAD : 0), k);
  });
  // piscadas: intervalo pseudoaleatório 2,4–4,0 s; nunca perto de um pico
  const blinks = [];
  let seed = name.length * 7.31;
  let tb = 1.1 + (name.length % 3) * 0.5;
  while (tb < 12) {
    if (!evs.some((e) => Math.abs(tb - e.peak) < 0.35)) blinks.push(tb);
    seed = (seed * 9301 + 49297) % 233280;
    tb += 2.4 + 1.6 * (seed / 233280);
  }
  CACHE[ck] = {evs, at, blinks};
  return CACHE[ck];
}

export function evalRig(name, t, words, rot = ROT, tag = 'jarro') {
  const T = timeline(name, words, rot, tag);
  const {evs, at} = T;
  let i = -1;
  for (let j = 0; j < evs.length; j++) if (evs[j].peak - D_FACE <= t) i = j;
  const P = {};
  for (const k of NORM) P[k] = at(i, t, k);
  // ciclos (gargalhada, fala, choro...) enquanto o evento vale
  if (i >= 0) {
    const e = evs[i], ex = EX[e.exp];
    const s0 = e.peak - D_FACE, hEnd = e.peak + e.hold;
    const w = i === evs.length - 1 ? cl((t - s0) / D_FACE, 0, 1) : cl((t - s0) / D_FACE, 0, 1) * cl(1 - (t - hEnd) / RELAX, 0, 1);
    for (const c of ex.ciclo || []) P[c.param] += c.amp * e.int * w * Math.sin(2 * Math.PI * c.hz * (t - s0));
  }
  for (const e of evs) if (e.fala && t > e.fala[0] && t < e.fala[1]) {
    const u = t - e.fala[0];
    P.boca_abertura += 0.2 * Math.max(0, Math.sin(2 * Math.PI * 4.5 * u)) * cl(u / 0.1, 0, 1) * cl((e.fala[1] - t) / 0.1, 0, 1);
  }
  // campos discretos do desenho (íris, dentes, símbolo): valem enquanto a expressão está acima da metade
  for (const k of DISC) P[k] = 0;
  if (i >= 0) {
    const e = evs[i], ex = EX[e.exp];
    const s0 = e.peak - D_FACE, hEnd = e.peak + e.hold;
    const on = t >= s0 + D_FACE * 0.5 && (i === evs.length - 1 || t < hEnd + RELAX * 0.5);
    if (on) for (const k of DISC) P[k] = ex[k] ?? 0;
  }
  // piscar: fecha em 70 ms, abre em 110 ms
  let blink = 0;
  for (const b of T.blinks) {
    if (t >= b && t < b + 0.07) blink = (t - b) / 0.07;
    else if (t >= b + 0.07 && t < b + 0.18) blink = 1 - (t - b - 0.07) / 0.11;
  }
  P.olho_efetivo = P.olho_abertura * (1 - blink);
  // idle: corpo 0,4 % da altura a cada 2,8 s, cabeça 1 grau
  const ph = name.length;
  P.corpo_squash *= 1 + 0.004 * Math.sin((2 * Math.PI * t) / 2.8 + ph);
  P.cabeca_inclinacao += 1.0 * Math.sin((2 * Math.PI * t) / 2.8 * 0.9 + ph * 1.7);
  P.boca_abertura = cl(P.boca_abertura, 0, 1.15);
  P.olho_efetivo = cl(P.olho_efetivo, 0, 1.12);
  return P;
}

export function pushIn(t, words) {
  let p = 0;
  for (const q of ROT.pushins || []) {
    const t0 = words[q.palavra].s - q.entra_ms / 1000; // chega no pico na palavra
    const t1 = words[q.palavra].s;
    let v = 0;
    if (t >= t0 && t < t1) v = easeOutCubic((t - t0) / (t1 - t0));
    else if (t >= t1 && t < q.segura_ate) v = 1;
    else if (t >= q.segura_ate && t < q.solta_ate) v = 1 - easeInOut((t - q.segura_ate) / (q.solta_ate - q.segura_ate));
    p = Math.max(p, v * q.pct);
  }
  return p;
}
export const RIGGED = new Set(Object.keys(ROT).filter((k) => !k.startsWith('_') && k !== 'pushins'));

// Preset puro (folha de conferência da biblioteca): todos os campos da expressão na intensidade 1.
export const NOMES = Object.keys(EX);
export function presetRig(name) {
  const p = EX[name], P = {};
  const lr = p.leitura || 1;
  for (const k of NORM) { const n = NEU[k] ?? 0, v = p[k] ?? n; P[k] = n + (v - n) * (READ.has(k) ? lr : 1); }
  for (const k of DISC) P[k] = p[k] ?? 0;
  P.olho_efetivo = P.olho_abertura;
  P.__preset = name;
  return P;
}
