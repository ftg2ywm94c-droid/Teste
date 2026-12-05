// Vídeo 30 "O carteiro e a pedra": tempos da narração (narracao/30_vozes/N1_palavras.json, 63,0 s) e câmera.
// Por enquanto só as cenas de teste: 1 (hook, estrada de terra ao pôr do sol) e 9 (jardim à noite com o lampião).
// Cada cenário fica num lugar do mundo (SET_A na origem, SET_B em x = 400) e é montado num referencial local:
// no SET_A o sol fica em -z local (contraluz: o carteiro vem do sol na direção da câmera).
export const FPS = 30;
export const TOTAL30 = Math.round(63.0 * FPS);
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };

/** marcos da narração (s) */
export const N = { pedra: 1.1, castelo: 2.8, fimHook: 3.5, noite: 32.9, lanterna: 33.7, empilha: 34.6, pedra9: 35.5, fim9: 36.1 };

// ---- referenciais dos cenários ----
// sol do HDRI de entardecer (qwantani_dusk_2): u 0,608, elevação 10,5° -> direção horizontal (0,788, 0,616) no mundo
const SUN_H: [number, number] = [0.788, 0.616];
/** giro do SET_A para o -z local apontar para o sol */
export const YAW_A = Math.atan2(-SUN_H[0], -SUN_H[1]);   // o sol no eixo: a câmera, deslocada 0,7 m e mirando a estrada, o vê ~5° à direita da cabeça dele
export const SUN_DIR: V3 = [SUN_H[0], 0, SUN_H[1]];
export const SUN_EL = 10.5 * Math.PI / 180;
export const SET_A: V3 = [0, 0, 0], SET_B: V3 = [400, 0, 0];
export const YAW_B = 0;
export const toW = (set: V3, yaw: number, p: V3): V3 => { const c = Math.cos(yaw), s = Math.sin(yaw); return [set[0] + c * p[0] + s * p[2], set[1] + p[1], set[2] - s * p[0] + c * p[2]]; };
export const A = (p: V3) => toW(SET_A, YAW_A, p);
export const B = (p: V3) => toW(SET_B, YAW_B, p);

/** qual cenário está no ar */
export const sceneAt = (t: number): 1 | 9 => (t >= 28.4 && t < 45.9 ? 9 : 1);

// ---- cena 1: o carteiro anda na direção da câmera, tropeça (1,1 s), olha para trás e levanta a pedra ----
export const STONE0: V3 = [0.32, 0.075, -0.28];       // a pedra no chão (local A), um pouco ao lado, logo atrás de onde ele tropeça
export const WALK_V = 1.05;
/** posição do carteiro (local A) e o que ele faz */
export const postman1 = (t: number): { p: V3; mode: "stroll" | "fall" | "stand"; phase: number; tilt: number } => {
  if (t < N.pedra) return { p: [0, 0, -WALK_V * (N.pedra - t)], mode: "stroll", phase: t * 1.55, tilt: 0 };
  if (t < 1.55) { const u = smooth((t - N.pedra) / 0.12) * (1 - smooth((t - 1.35) / 0.2)); return { p: [0, 0, 0.18 * smooth((t - N.pedra) / 0.3)], mode: "stroll", phase: 0.42, tilt: 0.16 * u * Math.sin(1 + (t - N.pedra) * 9) }; }
  // dá um passo de lado, na direção da pedra
  const k = smooth((t - 1.75) / 0.4);
  return { p: [0.12 * k, 0, 0.12 - 0.02 * k], mode: t > 1.75 && t < 2.15 ? "stroll" : "stand", phase: t * 1.55, tilt: 0 };
};
/** a pedra: no chão até 2,15 s, sobe até o peito, à frente dele, até 2,7 s; no "castelo" fica no alto e gira devagar */
export const stone1 = (t: number): { p: V3; ry: number } => {
  const up = smooth((t - 2.15) / 0.55);
  const top: V3 = [0.16, 1.02, 0.38];
  const p: V3 = [STONE0[0] + (top[0] - STONE0[0]) * up, STONE0[1] + (top[1] - STONE0[1]) * up + 0.08 * Math.sin(Math.PI * up), STONE0[2] + (top[2] - STONE0[2]) * up];
  return { p, ry: 0.6 + 0.5 * up + 0.12 * Math.max(0, t - N.castelo) };
};
/** o sopro de poeira dourada no "castelo" (0..1 de vida) */
export const dustAt = (t: number) => clamp01((t - N.castelo) / 0.9);

// ---- cena 9: de noite, com o lampião, ele empilha pedra por pedra (uma a cada 1,6 s) ----
export const LAMP: V3 = [0.78, 0, 0.22];
export const POSTMAN9: V3 = [-0.15, 0, 0.05];
export const PILE: V3 = [-0.55, 0.09, 0.32];
export const WALL_Z = -0.55;
export const CYCLE9 = 1.6;
/** quantas pedras já foram assentadas e a fase da pedra em mãos (0 no monte .. 1 assentada) */
export const lay9 = (t: number) => { const x = Math.max(0, t - 28.4 + 2.2) / CYCLE9; return { n: Math.floor(x), u: x - Math.floor(x) }; };

// ---- câmera: chaves [t, pos, mira, fov] no referencial local do cenário; Catmull-Rom no tempo ----
type Key = [number, V3, V3, number];
const K1: Key[] = [
  [0.0, [0.7, 0.32, 6.4], [0.0, 0.95, -1.2], 40],
  [1.1, [0.6, 0.32, 5.0], [0.05, 0.85, -0.2], 39],
  [2.15, [0.7, 0.38, 4.0], [0.2, 0.75, -0.1], 37],
  [2.8, [0.6, 0.6, 3.1], [0.15, 0.95, 0.2], 35],
  [3.5, [0.45, 0.85, 2.35], [0.15, 1.0, 0.3], 33],
];
const K9: Key[] = [
  [28.4, [2.9, 1.15, 5.0], [0.0, 0.85, -0.4], 40],
  [32.9, [2.6, 1.1, 4.7], [0.0, 0.85, -0.4], 40],
  [34.5, [1.8, 1.05, 4.1], [-0.05, 0.85, -0.4], 38],
  [36.1, [0.9, 1.0, 3.7], [-0.1, 0.85, -0.45], 36],
  [45.9, [0.6, 1.0, 3.5], [-0.1, 0.85, -0.45], 36],
];
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) => 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
const along = (ks: Key[], t: number) => {
  if (t <= ks[0][0]) return { pos: ks[0][1], look: ks[0][2], fov: ks[0][3] };
  const L = ks.length; if (t >= ks[L - 1][0]) return { pos: ks[L - 1][1], look: ks[L - 1][2], fov: ks[L - 1][3] };
  let i = 0; while (t > ks[i + 1][0]) i++;
  const k0 = ks[Math.max(0, i - 1)], k1 = ks[i], k2 = ks[i + 1], k3 = ks[Math.min(L - 1, i + 2)], u = (t - k1[0]) / (k2[0] - k1[0]);
  const v = (j: 1 | 2) => [0, 1, 2].map((c) => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c], u)) as V3;
  return { pos: v(1), look: v(2), fov: cr(k0[3], k1[3], k2[3], k3[3], u) };
};
export type Cam = { pos: V3; look: V3; fov: number };
export const cam30 = (t: number): Cam => {
  if (sceneAt(t) === 9) { const c = along(K9, t); return { pos: B(c.pos), look: B(c.look), fov: c.fov }; }
  const c = along(K1, t), k = Math.max(0, 1 - Math.abs(t - N.pedra - 0.08) / 0.25), sh = 0.025 * k * Math.sin(t * 70);
  return { pos: A([c.pos[0] + sh, c.pos[1] + 0.6 * sh, c.pos[2]]), look: A(c.look), fov: c.fov };
};
