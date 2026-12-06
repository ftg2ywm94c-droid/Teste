// Vídeo 31 "O homem atingido por um raio 7 vezes": tempos da narração (narracao/31_vozes/N1_palavras.json, 61,4 s),
// planos e câmera. Cenários, cada um num lugar do mundo, montados num referencial local (x, y, z em metros):
//   A (origem)  : a clareira e a trilha na mata da montanha (cenas 1, 3, 4, 9)
//   B (x = 400) : o morro com a torre de vigia e a guarita (cenas 5, 6, 8a)
//   C (x = 800) : a estrada de montanha à noite, na chuva (cenas 7 e 8c); o carro anda em -z
//   D (x = 1200): o lago na montanha (cenas 10, 11, 12)
//   E (x = 1600): o mirante sobre as montanhas em camadas (cena 2)
export const FPS = 30;
export const TOTAL31 = Math.round(61.4 * FPS);
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];

/** marcos da narração (s) */
export const N = {
  raio: 0.16, caiu: 0.52, sobreviveu: 1.42, mas: 2.33, ceu: 2.61, roy: 4.17, trabalho: 6.8, sol: 8.98, chuva: 9.74, raio7: 10.45, sete: 11.44,
  ese: 13.14, a: 14.22, b: 16.24, umaVez: 21.36, torre: 22.66, incendiou: 23.68, correu: 25.1, perna: 27.3, pegouPerna: 26.7, depois: 27.9,
  pegouCarro: 28.56, ele: 28.86, apagou: 30.13, queimou: 30.88, relogio: 32.49, cabelo: 33.19, fogo: 34.14, lata: 35.82, seguir: 37.54,
  voceVe: 38.47, alvo: 42.69, parar: 44.0, aiVeio: 45.56, pescando: 47.54, caiuCabeca: 48.58, peito: 50.41, sobreviveu2: 51.38, nunca: 52.59,
  ateHoje: 54.27, recorde: 55.04, todas: 57.29, eVoce: 57.96, comenta: 59.96,
};

export const SUN_DIR: V3 = [0.62, 0, 0.78];   // o sol baixo (quando aparece) vem de +z/+x local
export type SetId = "A" | "B" | "C" | "D" | "E";
export const SETS: Record<SetId, { o: V3; yaw: number }> = {
  A: { o: [0, 0, 0], yaw: 0 },
  B: { o: [400, 0, 0], yaw: 0 },
  C: { o: [800, 0, 0], yaw: 0 },
  D: { o: [1200, 0, 0], yaw: 0 },
  E: { o: [1600, 0, 0], yaw: 0 },
};
export const toW = (set: V3, yaw: number, p: V3): V3 => { const c = Math.cos(yaw), s = Math.sin(yaw); return [set[0] + c * p[0] + s * p[2], set[1] + p[1], set[2] - s * p[0] + c * p[2]]; };
export const W = (id: SetId, p: V3): V3 => toW(SETS[id].o, SETS[id].yaw, p);
export const A = (p: V3) => W("A", p);
export const C = (p: V3) => W("C", p);

export type LightName = "storm" | "sunny" | "rain" | "nightRain" | "nightFire" | "guarita" | "lake" | "clearing" | "sunset";

// ---- planos: [início, fim, cenário, luz, chaves da câmera (t, pos, mira, fov) no referencial local] ----
// follow "car": as chaves estão no referencial do carro (frente em -z, motorista em x -0,4) e andam com ele
type Key = [number, V3, V3, number];
export type Shot = { a: number; b: number; scene: number; set: SetId; light: LightName; keys: Key[]; cInf?: number; farFocus?: boolean; follow?: "car"; rain?: number };
export const SHOTS31: Shot[] = [
  // 1 hook: a clareira na tempestade; o raio cai ao lado dele (0,52 s); push-in; no "céu" sobe até a nuvem acesa
  { a: 0, b: 4.17, scene: 1, set: "A", light: "storm", keys: [
    [0.0, [0.5, 0.55, 6.2], [0.0, 1.05, 0.0], 42], [0.5, [0.48, 0.55, 5.6], [0.05, 1.0, 0.0], 42], [1.9, [0.32, 0.72, 3.5], [0.05, 0.95, 0.0], 38],
    [2.6, [0.28, 0.75, 3.35], [0.0, 1.3, -0.5], 38], [4.17, [0.2, 0.62, 3.8], [0.0, 5.5, -7.0], 46]] },
  // 7 o carro: de fora, ao lado do motorista, andando junto; o raio bate na árvore e entra pela janela (28,86 s); a câmera chega na janela
  { a: 27.9, b: 33.02, scene: 7, set: "C", light: "nightRain", follow: "car", rain: 1, keys: [
    [27.9, [-2.9, 1.25, -2.4], [-0.5, 0.95, 0.1], 40], [28.9, [-2.6, 1.22, -1.6], [-0.45, 0.95, 0.15], 40], [29.8, [-2.1, 1.12, -0.7], [-0.4, 0.95, 0.25], 36],
    [31.2, [-2.5, 1.14, -0.55], [-0.5, 0.95, 0.2], 37], [33.02, [-2.35, 1.12, -0.5], [-0.52, 0.95, 0.18], 35]] },   // fim: o rosto e o braço na porta com o relógio fumegando
];
export const shotAt = (t: number) => SHOTS31.find((s) => t >= s.a && t < s.b) ?? SHOTS31[SHOTS31.length - 1];
export const sceneAt = (t: number) => shotAt(t).scene;

const cr = (p0: number, p1: number, p2: number, p3: number, u: number) => 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
const along = (ks: Key[], t: number) => {
  if (t <= ks[0][0]) return { pos: ks[0][1], look: ks[0][2], fov: ks[0][3] };
  const L = ks.length; if (t >= ks[L - 1][0]) return { pos: ks[L - 1][1], look: ks[L - 1][2], fov: ks[L - 1][3] };
  let i = 0; while (t > ks[i + 1][0]) i++;
  const k0 = ks[Math.max(0, i - 1)], k1 = ks[i], k2 = ks[i + 1], k3 = ks[Math.min(L - 1, i + 2)], u = (t - k1[0]) / (k2[0] - k1[0]);
  const v = (j: 1 | 2) => [0, 1, 2].map((c) => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c], u)) as V3;
  return { pos: v(1), look: v(2), fov: cr(k0[3], k1[3], k2[3], k3[3], u) };
};

// ================= os raios =================
/** cada raio: instante (s), cenário, ponto de impacto (local), topo (local), semente; o flash dura poucos quadros */
export type Bolt = { t: number; set: SetId; hit: V3; top: V3; seed: number; scene: number; car?: boolean; arc?: V3 };
export const BOLTS31: Bolt[] = [
  { t: 0.5, set: "A", hit: [1.05, 0, -0.9], top: [1.8, 34, -30], seed: 11, scene: 1 },   // o traço inclina para dentro do quadro (antes cortado na beira direita)
  { t: 28.42, set: "C", hit: [-4.1, 0, 0], top: [-9, 40, -30], seed: 71, scene: 7, car: true },   // na árvore (x da árvore, z vem do carro)
  { t: 28.86, set: "C", hit: [-0.45, 1.05, 0.05], top: [-4.1, 1.7, 0], seed: 72, scene: 7, car: true, arc: [0, 0, 0] },   // da árvore para a janela
];
/** envelope do flash por quadro: 0 e 1 fortes, depois cai em 5 quadros (a tela nunca fica toda branca: é luz na cena, não um véu) */
export const FLASH_ENV = [1.0, 0.8, 0.42, 0.22, 0.1, 0.04];
export const boltAt = (t: number) => {
  const f = Math.round(t * FPS); let best: { b: Bolt; k: number; i: number } | null = null;
  BOLTS31.forEach((b, i) => { const d = f - Math.round(b.t * FPS); if (d >= 0 && d < FLASH_ENV.length) { const k = FLASH_ENV[d]; if (!best || k > best.k) best = { b, k, i }; } });
  return best as { b: Bolt; k: number; i: number } | null;
};
/** o raio em si (o traço) só aparece nos 2 primeiros quadros */
export const boltVisible = (t: number, b: Bolt) => { const d = Math.round(t * FPS) - Math.round(b.t * FPS); return d >= 0 && d < 2; };

// ================= cena 1 =================
export const RANGER1: V3 = [0, 0, 0];
/** postura do guarda na cena 1: em pé olhando o céu; o raio derruba sentado; levanta no "sobreviveu" */
export const ranger1 = (t: number): { mode: "stand" | "sit"; expr: "nervous" | "shock" | "dazed" | "stern"; look: number; tilt: number; dy: number } => {
  if (t < N.caiu) return { mode: "stand", expr: "nervous", look: 0, tilt: 0, dy: 0 };
  if (t < 1.3) return { mode: "sit", expr: t < 0.75 ? "shock" : "dazed", look: 0, tilt: 0.12 * Math.sin((t - N.caiu) * 9) * (1 - clamp01((t - 0.6) / 0.7)), dy: 0 };
  if (t < N.mas) return { mode: "stand", expr: "dazed", look: 0, tilt: 0.06 * Math.sin(t * 5), dy: 0 };
  return { mode: "stand", expr: "nervous", look: 0, tilt: 0, dy: 0 };
};
/** fumaça do chapéu: do raio até o fim do gancho */
export const hatSmoke1 = (t: number) => (t > 0.6 ? clamp01((3.6 - t) / 1.0) : 0);
/** a nuvem acende por dentro no "terminado" (pulsos lentos, sem estrobo) */
export const cloudGlow1 = (t: number) => { const u = t - 2.75; if (u < 0) return 0; return 0.55 * Math.max(0, Math.sin(u * 3.2)) ** 2 + 0.35 * Math.max(0, Math.sin(u * 1.9 + 1.2)) ** 2; };

// ================= cena 7: o carro =================
/** distância andada (m): 9 m/s até 30,2 s, freia devagar até parar em 32,6 s */
export const carS = (t: number) => {
  const v0 = 9, t0 = N.depois, tb = 30.2, te = 32.6;
  if (t < tb) return v0 * (t - t0);
  const u = Math.min(t, te) - tb, T = te - tb;
  return v0 * (tb - t0) + v0 * (u - (u * u) / (2 * T));
};
/** posição local do carro (anda em -z pela pista da direita, x = 1,6) */
export const carPos = (t: number): V3 => [1.6, 0, -carS(t)];
export const DRIVER: V3 = [-0.4, 0.3, 0.42];   // no referencial do carro
/** a árvore atingida: à esquerda da estrada, onde o carro passa no instante do raio */
export const TREE7: V3 = [-4.6, 0, -carS(28.42) - 1.2];

export type Cam = { pos: V3; look: V3; fov: number };
export const cam31 = (t: number): Cam => {
  const s = shotAt(t), c = along(s.keys, t);
  let pos = c.pos, look = c.look;
  if (s.follow === "car") { const p = carPos(t); pos = [pos[0] + p[0], pos[1] + p[1], pos[2] + p[2]]; look = [look[0] + p[0], look[1] + p[1], look[2] + p[2]]; }
  // o tranco do raio (só 4 quadros, pequeno)
  const bt = boltAt(t);
  if (bt && bt.b.scene === s.scene) { const sh = 0.03 * bt.k * Math.sin(t * 90); pos = [pos[0] + sh, pos[1] + 0.6 * sh, pos[2]]; }
  return { pos: W(s.set, pos), look: W(s.set, look), fov: c.fov };
};
export const dof31 = (t: number) => { const s = shotAt(t); return { cInf: s.cInf ?? 6, far: !!s.farFocus }; };
