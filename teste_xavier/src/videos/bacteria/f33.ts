// Vídeo 33 "O médico que bebeu as bactérias" (canal E se?, pt; história real; roteiros/33_bacteria.md; storyboard v2/ep33/storyboard_blender.md).
// Tempos da narração aprovada (narracao/33_vozes/N1_palavras.json, 61,8 s; o vídeo fecha em 62,3 s). A/B + CTA (mograph).
// Quatro cenários, cada um num lugar do mundo, com referencial local (metros):
//   L (origem)  : o laboratório à noite. Bancada-ilha no centro (x -1,3..1,3, z -0,4..0,4, tampo a 0,92 m); o médico SEMPRE em pé
//                 atrás dela (z -0,85: 45 cm de folga), de frente para +z. Parede do fundo z = -2,8 com a janela. Canto do exame em x 2,3.
//   A (x = 200) : o auditório. Palco (y 0,6) de z -5 a -1,5; telão na parede do fundo (z -5,4); poltronas em fileiras de z 0,6 em diante.
//   C (x = 400) : a casa de manhã. Pia na parede esquerda (x -2,4..-1,8), calendário na parede do fundo, goteira no teto sobre o balde.
//   V (x = 600) : a "visão" (ocular do microscópio / tela do endoscópio): um disco de luz no escuro, com as bactérias em sprites.
// Regra do V33 (pedido do usuário depois do V32): o personagem nunca senta em móvel nem deita; o cartão fica sempre a ≥ 25 cm de
// qualquer geometria. A plateia sentada fica na BORDA da frente do assento (o cartão não atravessa a poltrona).
export const FPS = 30;
export const TOTAL33 = Math.round(62.3 * FPS);
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const crs = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a: V3): V3 => { const L = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / L, a[1] / L, a[2] / L]; };

/** marcos da narração (s), já com as pausas */
export const N = {
  copo: 1.12, esposa: 3.75, australia: 4.32, estresse: 7.26, dizia: 8.16, bicho: 8.96, levou: 11.16, recusaram: 12.64, riram: 13.44,
  ese: 14.7, A: 15.86, B: 20.38, louco: 22.96, bebeu: 23.65, gole: 26.03, ninguem: 27.19, nemEsposa: 28.19, dias: 29.14, halito: 30.14,
  enjoo: 31.49, vomitava: 32.49, voceVe: 34.31, goteira: 35.3, buraco: 36.94, pingando: 38.39, exame: 39.01, estavam: 40.23, bacterias: 41.38,
  inflamado: 42.95, antibiotico: 43.83, curado: 45.2, ideia: 45.8, ulcera: 47.7, vinte: 49.3, louco2: 51.72, palco: 52.6, marshall: 53.71,
  nobel: 54.89, porCausa: 56.23, escondido: 57.89, eVoce: 58.64, comenta: 60.16, fim: 61.81,
};

export type SetId = "L" | "A" | "C" | "V";
export const SETS: Record<SetId, V3> = { L: [0, 0, 0], A: [200, 0, 0], C: [400, 0, 0], V: [600, 0, 0] };
export const W = (id: SetId, p: V3): V3 => add(SETS[id], p);

// ================= o laboratório =================
export const LAB = { x0: -3.2, x1: 3.2, z0: -2.8, z1: 3.6, h: 2.9 };
export const BENCH = { x0: -1.3, x1: 1.3, z0: -0.4, z1: 0.4, top: 0.92 };
export const LWIN = { x0: -1.1, x1: 0.7, y0: 1.2, y1: 2.4 };
export const DOC: V3 = [0.05, 0, -0.85];                       // o médico atrás da bancada (45 cm de folga)
export const GLASS0: V3 = [0.32, BENCH.top, 0.02];             // o copo na bancada
export const MICRO: V3 = [-0.72, BENCH.top, -0.12];
export const PHOTO: V3 = [0.86, BENCH.top, 0.12];
export const LAMP: V3 = [1.08, BENCH.top, -0.2];
export const MONITOR: V3 = [2.35, 0, -1.9];                    // carrinho do monitor do exame (tela a 1,35 m, virada para +z)

// ================= o auditório =================
export const STAGE = { x0: -4.2, x1: 4.2, z0: -5.4, z1: -1.5, y: 0.6 };
export const PODIUM: V3 = [1.25, STAGE.y, -2.55];
export const SPEAKER: V3 = [1.25, STAGE.y, -2.95];              // ele atrás do púlpito (40 cm de folga)
export const SCREEN = { x0: -2.3, x1: 2.3, y0: 1.75, y1: 4.15, z: -5.35 };
export const ROWS = { z0: 0.8, dz: 1.15, n: 6, x0: -4.0, dx: 0.78, nx: 11, seat: 0.46 };
export const NOBEL_SPOT: V3 = [0, STAGE.y, -3.0];              // no Nobel: centro do palco

// ================= a casa =================
export const HOUSE = { x0: -2.6, x1: 2.6, z0: -2.6, z1: 3.4, h: 2.65 };
export const SINK = { x0: -2.6, x1: -1.95, z0: -1.6, z1: 0.1, top: 0.9 };
export const LEAK: V3 = [1.15, 2.65, -0.9];
export const BUCKET: V3 = [1.15, 0, -0.9];
/** ele anda da porta até ao lado da pia (para à direita dela, a 40 cm, de frente para a câmera) */
export const walkC = (t: number): V3 => {
  const a: V3 = [0.4, 0, 1.6], b: V3 = [-1.45, 0, -0.55], t0 = 30.9, t1 = 32.3;
  const u = clamp01((t - t0) / (t1 - t0)), s = u * u * (3 - 2 * u) * 0.35 + u * 0.65;
  return lerp3(a, b, s);
};

// ================= o copo =================
export type GlassPose = { p: V3; tilt: number; fill: number; bubbles: boolean };
const GLASS_HAND = (t: number): V3 => W("L", [DOC[0] + 0.3, 1.12 + 0.01 * Math.sin(t * 1.4), DOC[2] + 0.2]);
const MOUTH: V3 = W("L", [DOC[0] + 0.05, 1.25, DOC[2] + 0.16]);
export const glassAt = (t: number): GlassPose => {
  const bench = W("L", GLASS0);
  if (t < 2.3) return { p: bench, tilt: 0, fill: 1, bubbles: true };
  if (t < 2.9) { const u = smooth((t - 2.3) / 0.6); return { p: lerp3(bench, GLASS_HAND(t), u), tilt: 0, fill: 1, bubbles: true }; }
  if (t < 14.4) return { p: t < 4.27 ? GLASS_HAND(t) : bench, tilt: 0, fill: 1, bubbles: true };   // cenas 2–4: o copo esperando na bancada
  if (t < 24.2) { const u = smooth((t - 23.55) / 0.6); return { p: lerp3(bench, GLASS_HAND(t), u), tilt: 0, fill: 1, bubbles: true }; }
  if (t < 26.0) { const u = smooth((t - 24.2) / 0.7); return { p: lerp3(GLASS_HAND(t), MOUTH, u), tilt: 0.25 * u, fill: 1, bubbles: true }; }
  if (t < 26.9) { const u = smooth((t - 26.0) / 0.75); return { p: MOUTH, tilt: 0.25 + 1.75 * u, fill: 1 - u, bubbles: false }; }   // o gole
  if (t < 27.4) { const u = smooth((t - 26.9) / 0.5); return { p: lerp3(MOUTH, bench, u), tilt: 2.0 * (1 - u), fill: 0, bubbles: false }; }
  return { p: bench, tilt: 0, fill: 0, bubbles: false };
};

// ================= o médico =================
export type Expr = "neutral" | "stern" | "nervous" | "shock" | "relief" | "smile" | "pained" | "dazed" | "grin" | "smile_closed";
export type DocPose = { set: SetId; p: V3; mode: "stand" | "walk"; expr: Expr; eyes: "open" | "closed"; hands: "none" | "glass" | "micro" | "mouth" | "medal" | "podium" | "sink"; headTilt: number; tilt: number; grey: boolean; coat: boolean };
export const docAt = (t: number): DocPose | null => {
  const base = { mode: "stand" as const, eyes: "open" as const, headTilt: 0, tilt: 0, grey: false, coat: true };
  if (t < 4.27) return { ...base, set: "L", p: W("L", DOC), expr: t < 3.0 ? "stern" : "nervous", hands: t > 2.3 ? "glass" : "none" };
  if (t < 7.85) return null;                                                                            // cena 2: só a plateia e o telão
  if (t < 11.1) return { ...base, set: "L", p: W("L", [MICRO[0] + 0.05, 0, DOC[2]]), expr: "stern", hands: "micro", headTilt: t > 9.2 ? -0.08 : 0 };
  if (t < 14.4) return { ...base, set: "A", p: W("A", SPEAKER), expr: t < N.recusaram ? "stern" : "nervous", hands: "podium" };
  if (t < 23.42) return { ...base, set: "L", p: W("L", DOC), expr: t < N.B ? "stern" : "nervous", hands: "none" };
  if (t < 29.08) {
    const drink = t > 24.2 && t < 26.9, tip = t > 26.0 && t < 26.9 ? smooth((t - 26.0) / 0.4) * (1 - smooth((t - 26.6) / 0.3)) : 0;
    return { ...base, set: "L", p: W("L", DOC), expr: t < 24.2 ? "stern" : drink ? "smile_closed" : t < 28.0 ? "grin" : "nervous", eyes: t > 25.9 && t < 26.9 ? "closed" : "open",
      hands: t > 23.55 && t < 27.4 ? "glass" : "none", headTilt: -0.32 * tip };
  }
  if (t < 34.25) {
    const p = walkC(t), atSink = t > 32.3;
    return { ...base, set: "C", p: W("C", p), mode: t > 30.95 && t < 32.25 ? "walk" : "stand", coat: false,
      expr: t < N.enjoo ? "dazed" : "nervous", hands: t > N.enjoo + 0.15 ? "mouth" : "none", tilt: atSink ? 9 * smooth((t - 32.4) / 0.4) : 0, headTilt: atSink ? 0.12 : 0 };
  }
  if (t < 38.97) return null;                                                                           // cena 8: a goteira
  if (t < 45.7) return null;                                                                            // o exame (visão)
  if (t < 49.2) return { ...base, set: "L", p: W("L", DOC), expr: t < 46.3 ? "relief" : "smile", hands: "none" };
  if (t < 56.15) return { ...base, set: "A", p: W("A", NOBEL_SPOT), expr: t < 53.4 ? "relief" : "smile", hands: t > 52.8 ? "medal" : "none", grey: true };
  return null;                                                                                          // cena 12: só o copo vazio
};
export const medalAt = (t: number) => (t > 52.8 && t < 56.15 ? smooth((t - 52.8) / 0.6) : 0);

// ================= a plateia =================
export type Crowd = "none" | "nod" | "laugh" | "clap";
export const crowdAt = (t: number): Crowd => (t >= 4.27 && t < 7.85 ? "nod" : t >= 11.1 && t < 14.4 ? (t > N.riram - 0.1 ? "laugh" : "nod") : t >= 49.2 && t < 56.15 ? (t > 54.6 ? "clap" : "nod") : "none");
export const nobelDecor = (t: number) => t >= 49.2 && t < 56.15;
export type Slide = "estresse" | "bacteria" | "recusado" | "none";
export const slideAt = (t: number): Slide => (t >= 4.27 && t < 7.85 ? "estresse" : t >= 11.1 && t < 14.4 ? (t > N.recusaram - 0.05 ? "recusado" : "bacteria") : "none");

// ================= a casa e a goteira =================
export const calendarAt = (t: number) => Math.min(4, Math.max(0, Math.floor((t - 29.3) / 0.35)));          // folhas virando
export const breathAt = (t: number) => (t > 30.2 && t < 31.6 ? clamp01((t - 30.2) / 1.4) : -1);
export const dropAt = (t: number) => {                                                                   // a gota: cresce, cai, respinga
  if (t < 34.25 || t > 38.97) return { grow: 0, y: -1, splash: -1 };
  const g = smooth((t - 34.6) / 1.6), fall = clamp01((t - 37.75) / 0.48);
  return { grow: g, y: fall > 0 ? 2.62 - 2.25 * fall * fall : 2.62, splash: t > 38.23 ? clamp01((t - 38.23) / 0.6) : -1 };
};
export const stainAt = (t: number) => (t < 34.25 ? 0.2 : 0.2 + 0.8 * smooth((t - 34.3) / 2.5));

// ================= a visão (microscópio / endoscópio) =================
export type Vision = { kind: "micro" | "endo" | "none"; bugs: number; red: number; pill: number; gone: number };
export const visionAt = (t: number): Vision => {
  if (t >= 9.6 && t < 11.1) return { kind: "micro", bugs: 1, red: 0, pill: -1, gone: 0 };
  if (t >= 39.9 && t < 45.7) {
    const bugs = smooth((t - (N.estavam - 0.1)) / 0.6), red = smooth((t - N.inflamado) / 0.7), pill = t > 43.7 ? clamp01((t - 43.7) / 0.9) : -1, gone = smooth((t - 44.55) / 0.7);
    return { kind: "endo", bugs, red: red * (1 - gone), pill, gone };
  }
  return { kind: "none", bugs: 0, red: 0, pill: -1, gone: 0 };
};
export const lampOff = (t: number) => (t > 48.25 && t < 49.2 ? smooth((t - 48.25) / 0.5) : 0);          // a pausa de 1 s: a luminária apaga devagar

// ================= planos e câmera =================
export type LightName = "lab" | "congresso" | "nobel" | "casa" | "visao";
type Key = [number, V3, V3, number];
export type Shot = { a: number; b: number; scene: number; set: SetId; light: LightName; keys: Key[]; guard?: boolean };
export const SHOTS33: Shot[] = [
  // 1 rente à bancada: desliza até o copo borbulhando e sobe com ele até o rosto
  { a: 0, b: 4.27, scene: 1, set: "L", light: "lab", keys: [
    [0.0, [0.75, 1.3, 1.4], [0.28, 1.15, -0.85], 42], [1.6, [0.55, 1.28, 1.15], [0.25, 1.18, -0.85], 38], [3.0, [0.45, 1.3, 1.25], [0.2, 1.3, -0.6], 38], [4.27, [0.2, 1.38, 1.55], [0.1, 1.38, -0.7], 40]] },
  // 2 o congresso: travelling lateral ao longo da fileira, o telão "ÚLCERA = ESTRESSE" ao fundo
  { a: 4.27, b: 7.85, scene: 2, set: "A", light: "congresso", keys: [
    [4.27, [-3.2, 2.5, 7.6], [-0.4, 1.8, -3.0], 44], [7.85, [-0.9, 2.35, 6.6], [0.2, 2.1, -3.6], 42]] },
  // 3 o microscópio: dele, push-in até a ocular (a partir de 9,6 s, a visão)
  { a: 7.85, b: 9.6, scene: 3, set: "L", light: "lab", guard: true, keys: [
    [7.85, [-0.2, 1.35, 1.55], [-0.62, 1.25, -0.6], 40], [9.6, [-0.58, 1.3, 0.35], [-0.7, 1.22, -0.3], 34]] },
  { a: 9.6, b: 11.1, scene: 3, set: "V", light: "visao", keys: [
    [9.6, [0, 1.5, 1.6], [0, 1.5, -3], 40], [11.1, [0, 1.5, 0.6], [0, 1.5, -3], 40]] },
  // 4 o congresso: do fundo da plateia até ele no púlpito
  { a: 11.1, b: 14.4, scene: 4, set: "A", light: "congresso", keys: [
    [11.1, [-0.6, 2.2, 7.4], [0.9, 1.9, -2.8], 40], [14.4, [0.1, 2.3, 2.6], [0.85, 1.95, -2.9], 40]] },
  // 5 o dilema: órbita lenta em volta dele, o copo na frente
  { a: 14.4, b: 23.42, scene: 5, set: "L", light: "lab", guard: true, keys: [
    [14.4, [-1.1, 1.3, 2.1], [0.1, 1.15, -0.5], 40], [18.9, [0.2, 1.25, 2.35], [0.12, 1.15, -0.5], 40], [23.42, [1.35, 1.35, 2.0], [0.15, 1.2, -0.5], 40]] },
  // 6 o gole: frontal subindo com o copo, depois desliza até o porta-retrato
  { a: 23.42, b: 29.08, scene: 6, set: "L", light: "lab", keys: [
    [23.42, [0.0, 1.25, 2.2], [0.1, 1.3, -0.6], 40], [26.0, [0.15, 1.45, 1.75], [0.1, 1.5, -0.7], 38], [27.6, [0.75, 1.3, 1.6], [0.6, 1.05, -0.2], 38], [29.08, [1.0, 1.1, 0.95], [0.86, 1.03, 0.12], 34]] },
  // 7 a casa: acompanha da porta até a pia (o calendário passa no começo)
  { a: 29.08, b: 34.25, scene: 7, set: "C", light: "casa", guard: true, keys: [
    [29.08, [0.9, 1.55, 3.0], [-0.6, 1.55, -2.5], 42], [31.0, [0.6, 1.45, 3.1], [0.1, 1.15, 0.8], 44], [34.25, [-0.4, 1.35, 1.75], [-1.45, 1.1, -0.55], 42]] },
  // 8 a goteira: do teto manchado, a câmera desce com a gota até o balde
  { a: 34.25, b: 38.97, scene: 8, set: "C", light: "casa", keys: [
    [34.25, [1.6, 1.85, 0.6], [1.15, 2.62, -0.9], 40], [37.7, [1.75, 1.6, 0.75], [1.15, 2.3, -0.9], 40], [38.97, [1.7, 0.95, 0.55], [1.15, 0.25, -0.9], 42]] },
  // 9 o exame: push-in no monitor, depois a tela (visão do endoscópio)
  { a: 38.97, b: 39.9, scene: 9, set: "L", light: "lab", keys: [
    [38.97, [1.4, 1.45, 0.3], [2.35, 1.3, -1.9], 40], [39.9, [2.1, 1.38, -1.2], [2.35, 1.35, -1.9], 36]] },
  { a: 39.9, b: 45.7, scene: 9, set: "V", light: "visao", keys: [
    [39.9, [0, 1.5, 1.9], [0, 1.5, -3], 40], [45.7, [0, 1.5, 0.9], [0, 1.5, -3], 40]] },
  // 10 curado: de frente, push-in; na pausa, a luminária apaga
  { a: 45.7, b: 49.2, scene: 10, set: "L", light: "lab", guard: true, keys: [
    [45.7, [-0.7, 1.35, 2.3], [0.05, 1.25, -0.6], 40], [49.2, [-0.25, 1.4, 1.7], [0.05, 1.3, -0.7], 38]] },
  // 11 o Nobel: grua do fundo do salão até o palco, terminando frontal
  { a: 49.2, b: 56.15, scene: 11, set: "A", light: "nobel", keys: [
    [49.2, [-2.0, 3.4, 8.0], [0, 1.8, -3.2], 44], [52.6, [-0.6, 2.4, 3.2], [0, 1.75, -3.1], 40], [56.15, [0.05, 1.85, 0.4], [0, 1.65, -3.0], 36]] },
  // 12 o copo vazio: push-in lento sob a luminária
  { a: 56.15, b: 62.31, scene: 12, set: "L", light: "lab", keys: [
    [56.15, [1.0, 1.32, 1.35], [0.35, 1.02, 0.0], 40], [62.31, [0.62, 1.2, 0.78], [0.32, 1.0, 0.02], 34]] },
];
export const shotAt = (t: number) => SHOTS33.find((s) => t >= s.a && t < s.b) ?? SHOTS33[SHOTS33.length - 1];

const cr = (p0: number, p1: number, p2: number, p3: number, u: number) => 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
const along = (ks: Key[], t: number) => {
  if (t <= ks[0][0]) return { pos: ks[0][1], look: ks[0][2], fov: ks[0][3] };
  const L = ks.length; if (t >= ks[L - 1][0]) return { pos: ks[L - 1][1], look: ks[L - 1][2], fov: ks[L - 1][3] };
  let i = 0; while (t > ks[i + 1][0]) i++;
  const k0 = ks[Math.max(0, i - 1)], k1 = ks[i], k2 = ks[i + 1], k3 = ks[Math.min(L - 1, i + 2)], u = (t - k1[0]) / (k2[0] - k1[0]);
  const v = (j: 1 | 2) => [0, 1, 2].map((c) => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c], u)) as V3;
  return { pos: v(1), look: v(2), fov: cr(k0[3], k1[3], k2[3], k3[3], u) };
};

/** a guarda da legenda: o médico nunca entra na faixa da legenda (y > 1360 de 1920) nem passa do topo */
const CAP_TOP = 1360, Y_TOP0 = 110;
const boxOnScreen = (pos: V3, look: V3, fov: number, p: V3, h: number, w: number) => {
  const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360), asp = 1080 / 1920;
  const sd = nrm([-(p[2] - pos[2]), 0, p[0] - pos[0]]);
  let y0 = 1e9, y1 = -1e9;
  for (const dy of [0.95, h]) for (const dx of [-w, w]) {   // de 0,95 m (acima da bancada) até o topo da cabeça
    const P: V3 = [p[0] + sd[0] * dx, p[1] + dy, p[2] + sd[2] * dx], d = sub(P, pos), z = Math.max(0.05, dot(d, fw));
    const Y = 960 - (960 * dot(d, up)) / (z * th); void asp;
    y0 = Math.min(y0, Y); y1 = Math.max(y1, Y);
  }
  return { y0, y1 };
};
const guardFrame = (t: number, c: { pos: V3; look: V3; fov: number }) => {
  const d = docAt(t); if (!d) return c;
  const Y_TOP = t < 3.5 ? 235 : Y_TOP0;
  let { look, fov } = c; const pos = c.pos;
  for (let it = 0; it < 3; it++) {
    const b = boxOnScreen(pos, look, fov, d.p, 1.98, 0.42), hgt = b.y1 - b.y0, room = CAP_TOP - Y_TOP;
    if (b.y1 <= CAP_TOP + 0.5 && b.y0 >= Y_TOP - 0.5) break;
    if (hgt > room) fov = (2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (hgt / room) * 1.01) * 180) / Math.PI;
    const b2 = boxOnScreen(pos, look, fov, d.p, 1.98, 0.42), dy = b2.y1 > CAP_TOP ? b2.y1 - CAP_TOP : b2.y0 < Y_TOP ? b2.y0 - Y_TOP : 0;
    if (Math.abs(dy) < 0.5) continue;
    const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360);
    const ang = -Math.atan((dy / 960) * th);
    const nf: V3 = [fw[0] * Math.cos(ang) + up[0] * Math.sin(ang), fw[1] * Math.cos(ang) + up[1] * Math.sin(ang), fw[2] * Math.cos(ang) + up[2] * Math.sin(ang)];
    const L = Math.hypot(...sub(look, pos)); look = [pos[0] + nf[0] * L, pos[1] + nf[1] * L, pos[2] + nf[2] * L];
  }
  return { pos, look, fov };
};
export type Cam = { pos: V3; look: V3; fov: number };
export const cam33 = (t: number): Cam => {
  const s = shotAt(t), c = along(s.keys, t), cw = { pos: W(s.set, c.pos), look: W(s.set, c.look), fov: c.fov };
  return s.guard ? guardFrame(t, cw) : cw;
};
export const dof33 = (t: number) => { const s = shotAt(t), card = (t >= 14.4 && t < 23.4) || t >= 58.5; return { cInf: card ? 14 : s.set === "V" ? 2 : 6, far: card }; };   // cartão A/B e CTA: o 3D atrás desfoca
