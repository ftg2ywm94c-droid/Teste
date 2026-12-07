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
export const B = (p: V3) => W("B", p);
export const D = (p: V3) => W("D", p);
export const E = (p: V3) => W("E", p);

/** o relevo do cenário A (morros suaves); plano na clareira (raio 9 m em volta da origem) e na trilha (z = 1, x < -6).
 *  (antes o plano ficava centrado 40 m atrás: o chão sob o guarda estava 1,7 m abaixo dos pés dele) */
export const TRAIL_Z = 1;
export const hA = (x: number, z: number) => {
  const zl = z + 40, kc = smooth((Math.hypot(x, z) - 9) / 25), kx = smooth((-x - 6) / 4), kt = 1 - kx * (1 - smooth((Math.abs(z - TRAIL_Z) - 5) / 10)), k = Math.min(kc, kt);
  return k * (1.6 * Math.sin(x * 0.07 + 1) * Math.cos(zl * 0.06) + 0.8 * Math.sin(x * 0.19 + zl * 0.13)) + 0.04 * k * Math.sin(x * 2.1) * Math.sin(zl * 1.7);
};

export type LightName = "storm" | "storm2" | "sunny" | "rain" | "nightRain" | "nightFire" | "guarita" | "hutIn" | "cloudy" | "lake" | "sunset";
/** luz de um plano: um nome, ou a passagem de uma para outra entre t0 e t1 */
export type LightSpec = LightName | [LightName, LightName, number, number];

// ---- planos: [início, fim, cenário, luz, chaves da câmera (t, pos, mira, fov) no referencial local] ----
// follow "car": as chaves estão no referencial do carro (frente em -z, motorista em x -0,4) e andam com ele
type Key = [number, V3, V3, number];
export type Shot = { a: number; b: number; scene: number; set: SetId; light: LightSpec; keys: Key[]; cInf?: number; farFocus?: boolean; follow?: "car" | "car8"; rain?: number | [number, number, number, number] };
export const SHOTS31: Shot[] = [
  // 1 hook: a clareira na tempestade; o raio cai ao lado dele (0,52 s); push-in; no "céu" sobe até a nuvem acesa
  { a: 0, b: 4.17, scene: 1, set: "A", light: "storm", keys: [
    [0.0, [0.5, 0.55, 6.2], [0.0, 1.05, 0.0], 42], [0.5, [0.48, 0.55, 5.6], [0.05, 1.0, 0.0], 42], [1.9, [0.32, 0.72, 3.5], [0.05, 0.95, 0.0], 38],
    [2.6, [0.28, 0.75, 3.35], [0.0, 1.3, -0.5], 38], [4.17, [0.2, 0.62, 3.8], [0.0, 5.5, -7.0], 46]] },
  // 2 o mirante: ele caminha pela beira, a câmera anda junto de lado e revela as camadas de montanha
  { a: 4.17, b: 6.8, scene: 2, set: "E", light: "sunny", keys: [
    [4.17, [-1.3, 1.15, 0.6], [-2.1, 1.05, -4.5], 38], [5.5, [-0.2, 1.2, 0.5], [-0.75, 1.05, -4.5], 38], [6.8, [1.4, 1.25, 0.4], [0.55, 1.05, -4.5], 38]] },
  // 3 a trilha: ele anda para a câmera, a câmera recua na frente dele; sol entre as árvores -> nublado e chuva no "chuva"
  { a: 6.8, b: 10.28, scene: 3, set: "A", light: ["sunny", "rain", 9.15, 10.1], rain: [0, 1, 9.6, 10.2], keys: [
    [6.8, [-36.6, 0.85, 1.75], [-40, 1.05, 1.0], 40], [8.5, [-34.7, 0.9, 1.65], [-38.05, 1.05, 1.0], 40], [10.28, [-32.5, 0.95, 1.55], [-36.0, 1.05, 1.0], 40]] },
  // 4 a trilha escurece: 7 raios ao fundo, push-in lento; ele olha o céu
  { a: 10.28, b: 12.6, scene: 4, set: "A", light: ["rain", "storm2", 10.28, 10.75], rain: 1, keys: [
    [10.28, [-32.5, 0.95, 1.55], [-36.0, 1.05, 1.0], 40], [11.4, [-31.4, 0.9, 1.45], [-35.8, 1.2, 0.98], 40], [12.6, [-31.6, 0.85, 1.35], [-35.7, 1.3, 0.95], 37]] },
  // 5 a porta da guarita (atrás dos cartões A/B, desfocado na montagem): órbita lenta
  { a: 12.6, b: 21.4, scene: 5, set: "B", light: "guarita", rain: 1, keys: [
    [12.6, [7.135, 1.25, 7.07], [9, 1.05, 4.1], 38], [15.5, [8.343, 1.3, 7.58], [9, 1.05, 4.1], 38], [18.5, [9.657, 1.3, 7.58], [9, 1.05, 4.1], 38], [21.4, [10.865, 1.25, 7.07], [9, 1.05, 4.1], 38]] },
  // 6 a torre à noite: sobe e se abriga; o raio incendeia a torre; ele desce correndo; o raio no chão ao lado do pé
  { a: 21.4, b: 27.9, scene: 6, set: "B", light: "nightFire", rain: 0.6, keys: [
    [21.4, [5.0, 3.0, 6.5], [0, 4.2, -0.5], 40], [22.7, [5.5, 5.5, 6.0], [0, 7.2, -4.8], 40], [24.0, [5.8, 7.4, 5.2], [0, 8.5, -5.5], 46], [25.1, [7.5, 6.5, 9.5], [0, 6.0, -3.0], 52],
    [26.3, [4.0, 2.8, 9.5], [0.1, 1.6, 3.0], 42], [27.9, [2.6, 1.2, 11.5], [0.6, 0.95, 7.2], 40]] },
  // 7 o carro: de fora, ao lado do motorista, andando junto; o raio bate na árvore e entra pela janela (28,86 s); a câmera chega na janela
  { a: 27.9, b: 33.02, scene: 7, set: "C", light: "nightRain", follow: "car", rain: 1, keys: [
    [27.9, [-2.9, 1.25, -2.4], [-0.5, 0.95, 0.1], 40], [28.9, [-2.6, 1.22, -1.6], [-0.45, 0.95, 0.15], 40], [29.8, [-2.1, 1.12, -0.7], [-0.4, 0.95, 0.25], 36],
    [31.2, [-2.5, 1.14, -0.55], [-0.5, 0.95, 0.2], 37], [33.02, [-2.35, 1.12, -0.5], [-0.52, 0.95, 0.18], 35]] },   // fim: o rosto e o braço na porta com o relógio fumegando
  // 8a dentro da guarita: o cabelo pega fogo, ele abafa
  { a: 33.02, b: 35.0, scene: 8, set: "B", light: "hutIn", keys: [
    [33.02, [10.4, 1.25, 4.15], [8.6, 1.0, 2.4], 60], [35.0, [10.2, 1.2, 4.0], [8.6, 1.05, 2.4], 56]] },
  // 8b sai com a lata d'água pendurada; a câmera vai recuando na frente
  { a: 35.0, b: 37.4, scene: 8, set: "B", light: "cloudy", keys: [
    [35.0, [10.1, 1.2, 7.4], [9.1, 0.95, 4.6], 40], [37.4, [10.4, 1.15, 9.4], [9.4, 0.85, 6.6], 40]] },
  // 8c a caminhonete na estrada e a nuvem escura colada atrás dela (plano alto, anda junto)
  { a: 37.4, b: 38.47, scene: 8, set: "C", light: "cloudy", follow: "car8", keys: [
    [37.4, [-16, 20, 22], [0, 1, 0], 40], [38.47, [-15, 21, 18], [0, 2, -4], 40]] },
  // 9 a mata em tempestade vista do alto; raios em pontos distantes; a grua desce até ele, que segue andando
  { a: 38.47, b: 45.56, scene: 9, set: "A", light: "storm2", rain: [0.25, 1, 41.5, 43.5], keys: [
    [38.47, [-40, 26, 24], [-60, 0, 1], 42], [41.0, [-46, 16, 15], [-58, 0.5, 1], 40], [44.0, [-52.0, 1.6, 3.8], [-56.3, 1.0, 1], 38], [45.56, [-50.5, 1.5, 3.6], [-54.6, 1.0, 1], 38]] },
  // 10 o lago: ele pesca sentado na pedra; o raio na cabeça; silêncio; "sobreviveu"
  { a: 45.56, b: 52.23, scene: 10, set: "D", light: "lake", keys: [
    [45.56, [-2.9, 0.95, 4.2], [0, 0.95, -0.8], 38], [47.5, [-3.3, 0.6, 0.2], [0, 0.95, -0.3], 38], [49.2, [-1.6, 0.45, -3.4], [0, 1.0, 0], 36], [52.23, [-1.2, 0.5, -3.0], [0, 1.05, 0], 34]] },
  // 11 as nuvens abrem, o sol volta: a água da lata no chapéu, o chapéu de volta, o sorriso; push-out
  { a: 52.23, b: 56.4, scene: 11, set: "D", light: ["lake", "sunset", 52.4, 54.8], keys: [
    [52.23, [-1.2, 0.5, -3.0], [0, 1.05, 0], 34], [54.3, [-1.9, 0.9, -4.6], [0, 1.2, 0], 38], [56.4, [-2.8, 1.5, -7.0], [0, 1.6, 2], 42]] },
  // 12 de pé na pedra contra o céu que limpa; ao longe a nuvem ainda ronca; a grua sobe e abre (CTA por cima)
  { a: 56.4, b: 61.4, scene: 12, set: "D", light: "sunset", keys: [
    [56.4, [-2.8, 1.5, -7.0], [0, 1.6, 2], 42], [58.5, [-3.6, 2.6, -8.4], [0, 1.8, 3], 44], [61.4, [-4.8, 4.6, -10.5], [0, 2.2, 4], 46]] },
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
/** fl: luz do flash perto do raio (intensidade), sky: o céu acende (0..), gs: tamanho do brilho do impacto */
export type Bolt = { t: number; set: SetId; hit: V3; top: V3; seed: number; scene: number; car?: boolean; arc?: V3; fl?: number; fd?: number; sky?: number; gs?: number };
export const BOLTS31: Bolt[] = [
  { t: 0.5, set: "A", hit: [1.05, 0, -0.9], top: [1.8, 34, -30], seed: 11, scene: 1 },   // o traço inclina para dentro do quadro (antes cortado na beira direita)
  { t: 28.42, set: "C", hit: [-4.1, 0, 0], top: [-9, 40, -30], seed: 71, scene: 7, car: true },   // na árvore (x da árvore, z vem do carro)
  { t: 28.86, set: "C", hit: [-0.45, 1.05, 0.05], top: [-4.1, 1.7, 0], seed: 72, scene: 7, car: true, arc: [0, 0, 0] },   // da árvore para a janela
  // cena 4: os 7 raios ao fundo, longe, em pontos diferentes; intervalos desiguais (8 a 11 quadros); a luz só no céu e fraca
  // (o flash de cada um não muda o brilho médio da tela o bastante para virar estrobo; o 7º, mais perto, é o maior)
  ...([[10.4, -95, -8, 0.35], [10.7, -120, 9, 0.3], [10.98, -88, -3, 0.4], [11.3, -130, 12, 0.3], [11.58, -100, -11, 0.38], [11.92, -115, 5, 0.42], [12.3, -78, 1.5, 0.6]] as const).map(([t, x, z, k], i) =>
    ({ t, set: "A" as SetId, hit: [x, hA(x, z), z] as V3, top: [x - 6 + 3 * (i % 3), 48, z - 10] as V3, seed: 41 + i, scene: 4, fl: 0, sky: k, gs: 6 })),
  // cena 6: na torre (incendeia) e no chão ao lado do pé
  { t: 23.45, set: "B", hit: [0, 10.2, -6], top: [-6, 46, -30], seed: 61, scene: 6, fl: 380, fd: 40, sky: 1.0, gs: 2.2 },
  { t: 26.85, set: "B", hit: [0.75, 0, 5.0], top: [4, 44, -20], seed: 62, scene: 6, fl: 260, fd: 30, sky: 0.8, gs: 1.6 },
  // cena 9: pontos distantes (árvore, pedra, mastro) e um perto dele no "alvo"
  { t: 39.15, set: "A", hit: [-74, hA(-74, -14) + 6, -14], top: [-80, 50, -40], seed: 91, scene: 9, fl: 260, fd: 60, sky: 0.7, gs: 4 },
  { t: 40.35, set: "A", hit: [-47, hA(-47, 13) + 0.4, 13], top: [-40, 50, -10], seed: 92, scene: 9, fl: 260, fd: 60, sky: 0.7, gs: 4 },
  { t: 41.55, set: "A", hit: [-66, hA(-66, 10) + 9.3, 10], top: [-72, 50, -16], seed: 93, scene: 9, fl: 260, fd: 60, sky: 0.7, gs: 4 },
  { t: 42.65, set: "A", hit: [-57, hA(-57, -5), -5], top: [-62, 48, -30], seed: 94, scene: 9, fl: 320, fd: 50, sky: 0.9, gs: 3 },
  // cena 10: na cabeça dele, no lago
  { t: 48.45, set: "D", hit: [0, 1.78, 0], top: [3, 40, 25], seed: 101, scene: 10, fl: 160, fd: 20, sky: 1.2, gs: 1.0 },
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

/** cena 8c: a caminhonete na estrada de dia (bem à frente do trecho da cena 7) */
export const carPos8 = (t: number): V3 => [1.6, 0, -130 - 9 * (t - 37.4)];

// ================= o guarda nas cenas 2 a 12 (posições no referencial do cenário) =================
export const ranger2 = (t: number): V3 => [-2.2 + 1.05 * (t - 4.17), 0, -4.5];
export const ranger3 = (t: number): V3 => { const x = -40 + 1.15 * (Math.min(t, 10.28) - 6.8) + (t > 10.28 ? 0.3 * smooth((t - 10.28) / 0.35) : 0); return [x, hA(x, TRAIL_Z), TRAIL_Z]; };
export const HUT: V3 = [9, 0, 3];             // a guarita (porta em +z, z = 4,3)
export const TOWER: V3 = [0, 0, -6];          // a torre de vigia (plataforma a 7 m; escada desce para +z)
export const stairAt = (u: number): V3 => [0, 7 * (1 - u), -4 + 7.5 * u];   // u = 0 no alto, 1 no chão
/** cena 6: sobe de costas, fica na plataforma, desce correndo de frente e corre no chão */
/** cena 6, com o ciclo de passos amarrado aos degraus (vídeo 31, revisão do andar): sobe 6 degraus de costas (1 por passo),
 *  anda até o meio da plataforma, espera o fogo, corre de volta e desce os 24 degraus de 2 em 2, correndo; no chão, corre.
 *  phase = ciclos de passo (2 passos por ciclo); rise = degrau por passo em metros (+ subindo, - descendo). */
export const TREAD = 7 / 24;
export const ranger6 = (t: number): { p: V3; back: boolean; walk: number; jump: number; phase: number; rise: number; run: boolean } => {
  const st = (p: V3, phase: number) => ({ p, back: false, walk: 0, jump: 0, phase, rise: 0, run: false });
  if (t < 22.9) { const k = clamp01((t - 21.4) / 1.5); return { p: stairAt(0.25 * (1 - k)), back: true, walk: 1, jump: 0, phase: (6 * k) / 2, rise: TREAD, run: false }; }
  if (t < 23.5) { const k = smooth((t - 22.9) / 0.6); return { p: [0, 7, -4 - k], back: false, walk: 1, jump: 0, phase: 3 + k / 1.2, rise: 0, run: false }; }
  if (t < 24.1) return st([0, 7, -5.0], 3.83);
  if (t < 24.4) { const k = (t - 24.1) / 0.3; return { p: [0, 7, -5 + k], back: false, walk: 1.8, jump: 0, phase: 3.83 + k / 1.6, rise: 0, run: true }; }
  if (t < 26.3) { const u = (t - 24.4) / 1.9; return { p: stairAt(u), back: false, walk: 1.8, jump: 0, phase: 4.5 + (24 * u) / 4, rise: -2 * TREAD, run: true }; }
  const sx = 2.5 * (t - 26.3), j = t > 26.9 && t < 27.3 ? Math.sin(((t - 26.9) / 0.4) * Math.PI) : 0;
  return { p: [0.8 * Math.min(1, sx / 4), 0, 3.5 + sx], back: false, walk: 1.8, jump: 0.35 * j, phase: 10.5 + sx / 1.8, rise: 0, run: true };
};
export const ranger8b = (t: number): V3 => [9.0 + 0.17 * (t - 35.0), 0, 4.3 + 0.95 * (t - 35.0)];
export const ranger9 = (t: number): V3 => { const x = -60 + 0.85 * (t - 38.47); return [x, hA(x, TRAIL_Z), TRAIL_Z]; };
export const FISH: V3 = [0, 0, 0];             // a pedra onde ele senta (topo a 0,45 m); a água começa em z = -1,2
export const ROCK_TOP = 0.45;

/** vídeo 31 (revisão das legendas): onde está o guarda (mundo), a altura do cartão dele (m) e meia largura com os braços */
export const rangerBox = (t: number): { p: V3; h: number; w: number } | null => {
  const sc = sceneAt(t);
  if (sc === 1) return { p: A(RANGER1), h: ranger1(t).mode === "sit" ? 1.5 : 1.95, w: 0.5 };
  if (sc === 2) return { p: E(ranger2(t)), h: 1.95, w: 0.5 };
  if (sc === 3 || sc === 4) return { p: A(ranger3(t)), h: 1.95, w: 0.5 };
  if (sc === 5) return { p: B([HUT[0], 0, HUT[2] + 1.35]), h: 1.95, w: 0.5 };
  if (sc === 6) { const s = ranger6(t); return { p: B([s.p[0], s.p[1] + s.jump, s.p[2]]), h: 1.95, w: 0.5 }; }
  if (sc === 7) { const q = carPos(t); return { p: C([q[0] + DRIVER[0], q[1] + DRIVER[1], q[2] + DRIVER[2]]), h: 1.5 * 0.64, w: 0.5 * 0.64 }; }
  if (sc === 8) return t < 35.0 ? { p: B([HUT[0] - 0.3, 0, HUT[2] - 0.5]), h: 1.95, w: 0.5 } : t < 37.4 ? { p: B(ranger8b(t)), h: 1.95, w: 0.5 } : null;
  if (sc === 9) return { p: A(ranger9(t)), h: 1.95, w: 0.5 };
  return { p: D([0, ROCK_TOP, 0]), h: sc === 12 ? 1.95 : 1.5, w: 0.5 };
};
/** faixa da legenda (1080x1920): o guarda tem de caber entre Y_TOP e Y_BOT; abaixo de Y_BOT fica a legenda */
export const CAP_TOP = 1385, Y_BOT0 = 1360, Y_TOP0 = 100;
const sub3 = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot3 = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const crs3 = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm3 = (a: V3): V3 => { const L = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / L, a[1] / L, a[2] / L]; };
/** caixa do guarda na tela para uma câmera (pos, mira, fov vertical em graus) */
export const boxOnScreen = (pos: V3, look: V3, fov: number, rb: { p: V3; h: number; w: number }) => {
  const fw = nrm3(sub3(look, pos)), rt = nrm3(crs3(fw, [0, 1, 0])), up = crs3(rt, fw), th = Math.tan((fov * Math.PI) / 360), asp = 1080 / 1920;
  const sd = nrm3([-(rb.p[2] - pos[2]), 0, rb.p[0] - pos[0]]);
  let y0 = 1e9, y1 = -1e9, x0 = 1e9, x1 = -1e9;
  for (const dy of [0, rb.h]) for (const dx of [-rb.w, rb.w]) {
    const P: V3 = [rb.p[0] + sd[0] * dx, rb.p[1] + dy, rb.p[2] + sd[2] * dx], d = sub3(P, pos), z = Math.max(0.05, dot3(d, fw));
    const X = 540 + (540 * dot3(d, rt)) / (z * th * asp), Y = 960 - (960 * dot3(d, up)) / (z * th);
    x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y);
  }
  return { x0, x1, y0, y1 };
};
/** a guarda do enquadramento: se o guarda invadiria a faixa da legenda, abre o fov (se ele não cabe) e inclina a mira (sobe o
 *  quadro) só o necessário. Contínuo no tempo (depende só das posições), então a câmera continua deslizando. */
const guardFrame = (t: number, c: { pos: V3; look: V3; fov: number }) => {
  const rb = rangerBox(t); if (!rb) return c;
  const cta = smooth((t - 57.0) / 0.9);   // CTA (57,9 s): o guarda desce para baixo do "COMENTA A OU B" (as legendas já sumiram)
  const Y_TOP = t < 3.5 ? 235 : Y_TOP0 + (960 - Y_TOP0) * cta, Y_BOT = Y_BOT0 + (1560 - Y_BOT0) * cta;   // no gancho, o chapéu abaixo do selo
  let { look, fov } = c; const pos = c.pos;
  for (let it = 0; it < 3; it++) {
    const b = boxOnScreen(pos, look, fov, rb), hgt = b.y1 - b.y0, room = Y_BOT - Y_TOP;
    if (b.y1 <= Y_BOT + 0.5 && b.y0 >= Y_TOP - 0.5) break;
    if (hgt > room) fov = (2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (hgt / room) * 1.01) * 180) / Math.PI;
    const b2 = boxOnScreen(pos, look, fov, rb), dy = b2.y1 > Y_BOT ? b2.y1 - Y_BOT : b2.y0 < Y_TOP ? b2.y0 - Y_TOP : 0;   // px a subir (+) ou descer (-)
    if (Math.abs(dy) < 0.5) continue;
    const fw = nrm3(sub3(look, pos)), rt = nrm3(crs3(fw, [0, 1, 0])), up = crs3(rt, fw), th = Math.tan((fov * Math.PI) / 360);
    const ang = -Math.atan((dy / 960) * th);   // mira para baixo: o guarda sobe na tela
    const nf: V3 = [fw[0] * Math.cos(ang) + up[0] * Math.sin(ang), fw[1] * Math.cos(ang) + up[1] * Math.sin(ang), fw[2] * Math.cos(ang) + up[2] * Math.sin(ang)];
    const L = Math.hypot(...sub3(look, pos)); look = [pos[0] + nf[0] * L, pos[1] + nf[1] * L, pos[2] + nf[2] * L];
  }
  return { pos, look, fov };
};
export type Cam = { pos: V3; look: V3; fov: number };
export const cam31 = (t: number): Cam => {
  const s = shotAt(t), c = along(s.keys, t);
  let pos = c.pos, look = c.look;
  if (s.follow) { const p = s.follow === "car" ? carPos(t) : carPos8(t); pos = [pos[0] + p[0], pos[1] + p[1], pos[2] + p[2]]; look = [look[0] + p[0], look[1] + p[1], look[2] + p[2]]; }
  // o tranco do raio (só 4 quadros, pequeno)
  const bt = boltAt(t);
  if (bt && bt.b.scene === s.scene) { const sh = 0.03 * bt.k * Math.sin(t * 90); pos = [pos[0] + sh, pos[1] + 0.6 * sh, pos[2]]; }
  return guardFrame(t, { pos: W(s.set, pos), look: W(s.set, look), fov: c.fov });
};
export const dof31 = (t: number) => { const s = shotAt(t); return { cInf: s.cInf ?? 6, far: !!s.farFocus }; };
