// Vídeo 30 "O carteiro e a pedra": tempos da narração (narracao/30_vozes/N1_palavras.json, 63,0 s), planos e câmera.
// Quatro cenários, cada um num lugar do mundo e montado num referencial local (x, y, z em metros):
//   A (origem)  : a estrada de terra no campo e o vilarejo (cenas 1, 2, 5, 6, 8); o sol fica em -z local
//   B (x = 400) : o jardim do carteiro, onde o palácio cresce (cenas 3, 7, 9, 10, 11); a frente do palácio em z = -1
//   C (x = 800) : o interior da casa (cena 4)
//   D (x = 1200): o cemitério com o túmulo (cena 12)
// Os sóis dos dois HDRIs (entardecer e dia) têm quase o mesmo azimute, então todos os cenários usam a mesma direção.
export const FPS = 30;
export const TOTAL30 = Math.round(63.0 * FPS);
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];

/** marcos da narração (s) */
export const N = {
  pedra: 1.1, castelo: 2.8, fimHook: 3.5, carteiro: 3.57, anos33: 6.76, sonhava: 9.68, segredo: 11.9, ese: 13.1, casaB: 19.0,
  leva: 19.86, bolso: 21.92, cesto: 23.02, carrinho: 24.05, vizinhos: 25.04, riem: 25.51, louco: 26.4, naoPara: 28.54, costas: 31.22,
  noite: 32.9, lanterna: 33.66, empilha: 34.48, voceVe: 36.12, cartoes: 41.51, lego: 43.4, rua: 45.54, anosDepois: 46.91, palacio: 48.36,
  hoje: 49.07, milhares: 51.08, razao: 53.64, enterrado: 54.84, naoDeixaram: 56.1, entao: 57.46, tumulo: 58.96, eVoce: 59.56,
};

// ---- referenciais ----
const SUN_H: [number, number] = [0.788, 0.616];   // sol do HDRI de entardecer (qwantani_dusk_2); o do dia (kloofendal_48d) está a 4° dele
export const SUN_DIR: V3 = [SUN_H[0], 0, SUN_H[1]];
export const SUN_EL = 10.5 * Math.PI / 180;
export const YAW_A = Math.atan2(-SUN_H[0], -SUN_H[1]);
export type SetId = "A" | "B" | "C" | "D";
export const SETS: Record<SetId, { o: V3; yaw: number }> = {
  A: { o: [0, 0, 0], yaw: YAW_A },
  B: { o: [400, 0, 0], yaw: YAW_A + Math.PI - 0.6 },   // o sol baixo atrás da câmera, de lado: a fachada do palácio fica dourada
  C: { o: [800, 0, 0], yaw: 0 },
  D: { o: [1200, 0, 0], yaw: YAW_A + 0.4 },
};
export const toW = (set: V3, yaw: number, p: V3): V3 => { const c = Math.cos(yaw), s = Math.sin(yaw); return [set[0] + c * p[0] + s * p[2], set[1] + p[1], set[2] - s * p[0] + c * p[2]]; };
export const W = (id: SetId, p: V3): V3 => toW(SETS[id].o, SETS[id].yaw, p);
export const A = (p: V3) => W("A", p);
export const B = (p: V3) => W("B", p);
export const C = (p: V3) => W("C", p);
export const D = (p: V3) => W("D", p);

// ---- luz por plano ----
export type LightName = "golden" | "day" | "dusk2night" | "night" | "interior" | "lastsun";

// ---- planos: [início, fim, cenário, luz, chaves da câmera (t, pos, mira, fov) no referencial local, desfoque] ----
type Key = [number, V3, V3, number];
export type Shot = { a: number; b: number; scene: number; set: SetId; light: LightName; keys: Key[]; cInf?: number; farFocus?: boolean };
export const SHOTS30: Shot[] = [
  // 1 hook: estrada ao pôr do sol (testada e aprovada)
  { a: 0, b: 3.5, scene: 1, set: "A", light: "golden", keys: [
    [0.0, [0.7, 0.32, 6.4], [0.0, 0.95, -1.2], 40], [1.1, [0.6, 0.32, 5.0], [0.05, 0.85, -0.2], 39], [2.15, [0.7, 0.38, 4.0], [0.2, 0.75, -0.1], 37],
    [2.8, [0.6, 0.6, 3.1], [0.15, 0.95, 0.2], 35], [3.5, [0.45, 0.85, 2.35], [0.15, 1.0, 0.3], 33]] },
  // 2 a rota: travelling lateral junto com ele, o vilarejo de pedra atrás
  { a: 3.5, b: 6.4, scene: 2, set: "A", light: "golden", keys: [
    [3.5, [4.6, 1.05, -35.0], [-0.6, 1.25, -36.0], 40], [6.4, [4.6, 1.1, -38.2], [-0.6, 1.25, -39.2], 40]] },
  // 3 o jardim vazio e o palácio fantasma: grua subindo devagar do carteiro até o jardim
  { a: 6.4, b: 9.5, scene: 3, set: "B", light: "golden", keys: [
    [6.4, [1.1, 0.9, 6.4], [0.0, 1.2, 3.2], 40], [7.9, [2.0, 2.4, 11.0], [0.0, 2.6, -1.0], 42], [9.5, [2.8, 4.6, 17.0], [0.0, 4.0, -4.0], 44]] },
  // 4 a casa: por cima do ombro (de costas, nunca de perfil), push-in lento até o papel
  { a: 9.5, b: 12.6, scene: 4, set: "C", light: "interior", keys: [
    [9.5, [1.8, 2.5, 2.75], [-0.1, 0.75, -0.15], 40], [12.6, [1.5, 2.25, 2.0], [-0.08, 0.76, -0.12], 37]] },
  // 5 o cartão A/B: a cena 1 parada (pedra na mão), órbita lenta, tudo desfocado atrás do cartão
  { a: 12.6, b: 19.6, scene: 5, set: "A", light: "golden", cInf: 16, farFocus: true, keys: [
    [12.6, [1.2, 1.0, 2.0], [0.15, 1.0, 0.3], 36], [16.1, [0.0, 1.05, 2.25], [0.15, 1.0, 0.3], 36], [19.6, [-1.1, 1.1, 1.9], [0.15, 1.0, 0.3], 36]] },
  // 6a "ele leva": vem pela estrada com a pedra na mão e põe no bolso (21,9 s)
  { a: 19.6, b: 21.95, scene: 6, set: "A", light: "day", keys: [
    [19.6, [0.6, 0.85, -1.2], [0.0, 0.95, -4.4], 38], [21.95, [0.45, 0.9, 0.9], [0.05, 0.85, -1.9], 36]] },
  // 6b o cesto nas costas, de costas indo embora, a câmera atrás
  { a: 21.95, b: 23.3, scene: 6, set: "A", light: "day", keys: [
    [21.95, [0.7, 1.7, -4.8], [0.0, 1.1, -9.3], 40], [23.3, [0.65, 1.65, -6.2], [0.0, 1.1, -10.7], 40]] },
  // 6c o carrinho de mão cheio, vindo para a câmera
  { a: 23.3, b: 24.8, scene: 6, set: "A", light: "day", keys: [
    [23.3, [1.0, 0.6, -9.9], [0.0, 0.85, -14.2], 38], [24.8, [0.9, 0.65, -8.7], [0.0, 0.85, -12.9], 37]] },
  // 7 os vizinhos riem na cerca; a câmera gira e revela o carteiro carregando pedra no fundo
  { a: 24.8, b: 28.4, scene: 7, set: "B", light: "day", keys: [
    [24.8, [2.0, 1.3, 4.4], [5.65, 1.25, 2.5], 40], [26.3, [1.8, 1.35, 5.0], [5.4, 1.2, 1.6], 40], [27.3, [2.7, 1.42, 5.6], [-0.6, 0.95, -0.1], 40], [28.4, [2.5, 1.4, 5.0], [-0.7, 0.95, -0.1], 38]] },
  // 8 volta no escuro: estrada no crepúsculo, curvado com o cesto, câmera baixa recuando na frente dele
  { a: 28.4, b: 32.9, scene: 8, set: "A", light: "dusk2night", keys: [
    [28.4, [0.55, 0.42, -15.0], [0.0, 1.0, -19.2], 38], [32.9, [0.5, 0.48, -10.8], [0.0, 1.0, -14.9], 36]] },
  // 9 à noite, com o lampião (testada e aprovada)
  { a: 32.9, b: 36.1, scene: 9, set: "B", light: "night", keys: [
    [32.9, [2.6, 1.1, 4.7], [0.0, 0.85, -0.4], 40], [34.5, [1.8, 1.05, 4.1], [-0.05, 0.85, -0.4], 38], [36.1, [0.9, 1.0, 3.7], [-0.1, 0.85, -0.45], 36]] },
  // 10a "você vê": a bolsa de couro abre e os cartões-postais voam
  { a: 36.1, b: 39.1, scene: 10, set: "B", light: "golden", keys: [
    [36.1, [1.3, 0.95, 3.45], [0.2, 0.95, 1.4], 36], [39.1, [1.4, 1.4, 3.6], [0.0, 1.9, 0.0], 40]] },
  // 10b os cartões no ar viram paredes de pedra; o palácio sobe
  { a: 39.1, b: 42.7, scene: 10, set: "B", light: "golden", keys: [
    [39.1, [6.5, 2.2, 10.0], [0.0, 2.0, -3.5], 42], [42.7, [3.5, 2.6, 11.5], [0.0, 2.4, -3.5], 42]] },
  // 10c blocos se encaixando sozinhos num arco, "sem manual"
  { a: 42.7, b: 45.9, scene: 10, set: "B", light: "golden", keys: [
    [42.7, [-2.4, 1.6, 5.4], [-5.2, 1.3, 0.15], 40], [45.9, [-4.0, 2.0, 5.8], [-5.2, 1.5, 0.15], 40]] },
  // 11a "anos depois": grua longa subindo e abrindo, o palácio pronto ao pôr do sol
  { a: 45.9, b: 49.07, scene: 11, set: "B", light: "golden", keys: [
    [45.9, [0.7, 0.6, 3.6], [0.0, 1.3, 1.4], 36], [47.4, [1.6, 2.2, 8.0], [0.0, 3.0, -1.0], 40], [49.07, [3.8, 5.5, 18.0], [0.0, 4.6, -4.0], 44]] },
  // 11b "hoje": o mesmo lugar cheio de visitantes, travelling lateral
  { a: 49.07, b: 52.98, scene: 11, set: "B", light: "golden", keys: [
    [49.07, [-5.0, 1.5, 12.5], [-1.0, 2.2, -2.0], 44], [52.98, [3.5, 1.6, 12.8], [0.5, 2.2, -2.0], 44]] },
  // 11c "o louco tinha razão": os vizinhos, velhos, de boca aberta
  { a: 52.98, b: 54.28, scene: 11, set: "B", light: "golden", keys: [
    [52.98, [5.4, 1.35, 6.4], [3.0, 1.35, 3.2], 38], [54.28, [5.0, 1.4, 5.8], [3.0, 1.35, 3.2], 37]] },
  // 11d "queria ser enterrado lá dentro. Não deixaram.": ele, velho, olhando o palácio
  { a: 54.28, b: 56.9, scene: 11, set: "B", light: "golden", keys: [
    [54.28, [1.2, 1.2, 5.6], [0.0, 1.6, 1.0], 38], [56.9, [0.8, 1.6, 4.3], [0.0, 2.2, -1.0], 38]] },
  // 12 o túmulo: ele assenta a última pedra (58,96 s); push-out lento até o túmulo pronto
  { a: 56.9, b: 63.0, scene: 12, set: "D", light: "lastsun", keys: [
    [56.9, [1.9, 1.35, 3.9], [0.8, 1.15, 0.0], 38], [59.6, [2.0, 1.5, 5.2], [0.5, 1.05, 0.0], 40], [63.0, [2.6, 1.85, 7.6], [0.2, 1.0, 0.0], 40]] },
];
export const shotAt = (t: number) => SHOTS30.find((s) => t >= s.a && t < s.b) ?? SHOTS30[SHOTS30.length - 1];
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
export type Cam = { pos: V3; look: V3; fov: number };
export const cam30 = (t: number): Cam => {
  const s = shotAt(t), c = along(s.keys, t);
  let pos = c.pos;
  if (s.scene === 1) { const k = Math.max(0, 1 - Math.abs(t - N.pedra - 0.08) / 0.25), sh = 0.025 * k * Math.sin(t * 70); pos = [pos[0] + sh, pos[1] + 0.6 * sh, pos[2]]; }   // o tranco do tropeço
  return { pos: W(s.set, pos), look: W(s.set, c.look), fov: c.fov };
};
/** desfoque: cInf por plano; no cartão A/B o foco vai para longe e tudo perto borra */
export const dof30 = (t: number) => { const s = shotAt(t); return { cInf: s.cInf ?? 6, far: !!s.farFocus }; };

// ================= cena 1 (e 5, parada em 3,4 s) =================
export const STONE0: V3 = [0.32, 0.075, -0.28];
export const WALK_V = 1.05;
export const postman1 = (t: number): { p: V3; mode: "stroll" | "fall" | "stand"; phase: number; tilt: number } => {
  if (t < N.pedra) return { p: [0, 0, -WALK_V * (N.pedra - t)], mode: "stroll", phase: t * 1.55, tilt: 0 };
  if (t < 1.55) { const u = smooth((t - N.pedra) / 0.12) * (1 - smooth((t - 1.35) / 0.2)); return { p: [0, 0, 0.18 * smooth((t - N.pedra) / 0.3)], mode: "stroll", phase: 0.42, tilt: 0.16 * u * Math.sin(1 + (t - N.pedra) * 9) }; }
  const k = smooth((t - 1.75) / 0.4);
  return { p: [0.12 * k, 0, 0.12 - 0.02 * k], mode: t > 1.75 && t < 2.15 ? "stroll" : "stand", phase: t * 1.55, tilt: 0 };
};
export const stone1 = (t: number): { p: V3; ry: number } => {
  const up = smooth((t - 2.15) / 0.55), top: V3 = [0.16, 1.02, 0.38];
  const p: V3 = [STONE0[0] + (top[0] - STONE0[0]) * up, STONE0[1] + (top[1] - STONE0[1]) * up + 0.08 * Math.sin(Math.PI * up), STONE0[2] + (top[2] - STONE0[2]) * up];
  return { p, ry: 0.6 + 0.5 * up + 0.12 * Math.max(0, t - N.castelo) };
};
export const dustAt = (t: number) => clamp01((t - N.castelo) / 0.9);
/** o tempo de pose da cena 1 (a cena 5 é a 1 parada no fim, com a pedra levemente girando) */
export const t1Of = (t: number) => (sceneAt(t) === 5 ? 3.4 : t);

// ================= cena 2: a rota (anda em -z pela estrada, o vilarejo à esquerda) =================
export const postman2 = (t: number): V3 => [-0.3, 0, -35.6 - 1.05 * (t - 3.5)];

// ================= cena 6 =================
/** 6a: vem na direção da câmera com a pedra na mão; no "bolso" a pedra vai para o bolso */
export const postman6a = (t: number): V3 => [0, 0, -4.4 + 1.0 * (t - 19.6)];
/** 6b: de costas, indo embora com o cesto */
export const postman6b = (t: number): V3 => [0, 0, -8.6 - 1.0 * (t - 21.95)];
/** 6c: empurrando o carrinho para a câmera */
export const postman6c = (t: number): V3 => [0, 0, -14.6 + 0.85 * (t - 23.3)];

// ================= cena 8: volta no escuro, curvado =================
export const postman8 = (t: number): V3 => [0, 0, -19.4 + 0.93 * (t - 28.4)];

// ================= jardim (B) =================
export const LAMP: V3 = [0.78, 0, 0.22];
export const POSTMAN9: V3 = [-0.15, 0, 0.05];
export const PILE: V3 = [-0.55, 0.09, 0.32];
export const WALL_Z = -0.55;
export const CYCLE9 = 1.6;
export const lay9 = (t: number) => { const x = Math.max(0, t - 28.4 + 2.2) / CYCLE9; return { n: Math.floor(x), u: x - Math.floor(x) }; };
/** palácio: 0 nada, 1 a parte de baixo, 2 a de cima, 3 torres e gigantes; (k = quanto da etapa já subiu, 0..1) */
export const palaceAt = (t: number): { g0: number; g1: number; g2: number; ghost: boolean } => {
  const sc = sceneAt(t);
  if (sc === 3) return { g0: 1, g1: 1, g2: 1, ghost: true };
  if (sc === 10) return { g0: smooth((t - 39.3) / 3.2), g1: smooth((t - 42.0) / 3.6), g2: 0, ghost: false };
  if (sc === 11) return { g0: 1, g1: 1, g2: 1, ghost: false };
  return { g0: 0, g1: 0, g2: 0, ghost: false };
};
/** cena 7: o carteiro no fundo levando uma pedra grande do monte para o muro */
export const postman7 = (t: number): V3 => [-1.2 + 0.5 * smooth((t - 25.5) / 2.5), 0, -0.1];
export const NEIGH: [V3, V3] = [[5.6, 0, 2.0], [5.7, 0, 3.0]];
/** cena 10: o carteiro e a bolsa */
export const POSTMAN10: V3 = [0.0, 0, 1.0];
export const BAG10: V3 = [0.32, 0.82, 1.22];
/** os cartões-postais: saem da bolsa (36,6 s em diante) e vão para as vagas da parede, onde viram pedra */
export const CARD_N = 9;
export const cardSlot = (i: number): V3 => [-8 + (16 * i) / (CARD_N - 1), 1.2 + 1.3 * (i % 2), -1.1];
export const cardAt = (i: number, t: number): { p: V3; s: number; ry: number; rz: number } | null => {
  const t0 = 36.6 + i * 0.22; if (t < t0) return null;
  const tEnd = 40.0 + i * 0.3; if (t > tEnd + 0.35) return null;
  const u = clamp01((t - t0) / (tEnd - t0)), up: V3 = [BAG10[0] + (i - 4) * 0.25 * u, BAG10[1] + 2.2 * Math.sin(Math.PI * Math.min(1, u * 1.4)) + 0.6 * u, BAG10[2] - 0.4 * u];
  const p = lerp3(up, cardSlot(i), smooth((u - 0.35) / 0.65));
  const s = t > tEnd ? 1 - (t - tEnd) / 0.35 : 1;
  return { p, s, ry: 2.5 * u + i, rz: 0.6 * Math.sin(t * 3 + i) };
};
/** cena 10c: o arco à esquerda (x -5,4) se monta sozinho, bloco por bloco */
export const ARCH: V3 = [-5.4, 0, 0.15];   // um portal solto na frente da fachada (as colunas da arcada ficam em z -0,75)
export const ARCH_N = 13;
export const archBlockAt = (i: number, t: number): number => clamp01((t - (42.85 + i * 0.22)) / 0.45);   // 0 no monte .. 1 encaixado
/** cena 11: visitantes de hoje e os vizinhos velhos */
export const VISIT: [number, number, number][] = [[-4.2, 3.6, 0], [-2.8, 5.2, 1], [-1.0, 4.0, 2], [0.6, 6.0, 3], [1.9, 3.8, 4], [3.3, 5.0, 5], [-3.6, 6.8, 6], [2.6, 7.2, 7]];
export const OLD_NEIGH: [V3, V3] = [[2.6, 0, 3.1], [3.4, 0, 3.4]];
export const OLD11: V3 = [0.0, 0, 1.4];

// ================= casa (C) =================
export const SEAT4: V3 = [0.0, 0, 0.55];
export const PAPER4: V3 = [-0.05, 0.77, -0.05];
/** alguém passa na janela (11,15 s a 12,0 s) e ele cobre o papel */
export const coverAt = (t: number) => smooth((t - 11.35) / 0.3);
export const passerX = (t: number) => -2.6 + 4.4 * clamp01((t - 11.0) / 1.3);

// ================= cemitério (D) =================
export const OLD12: V3 = [1.3, 0, 0.45];
export const LAST_STONE: V3 = [0.35, 1.5, 0.0];
/** a última pedra: sai da mão (57,5 s) e assenta no topo (58,96 s, no "túmulo") */
export const lastStoneAt = (t: number) => smooth((t - 57.5) / (N.tumulo - 57.5));
