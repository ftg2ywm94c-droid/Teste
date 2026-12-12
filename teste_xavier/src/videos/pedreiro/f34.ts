// Vídeo 34 "O pedreiro que molhava a parede pronta" (canal E se?, pt; ficção; roteiros/34_pedreiro.md; storyboard v2/ep34/storyboard.md).
// Formato Rick Clips (sem A/B, sem CTA). Tempos da narração aprovada (narracao/34_vozes/N1_palavras.json, 59,4 s; o vídeo fecha em 60,7 s).
// Dois lugares no mundo, referencial local em metros:
//   O (origem) : a laje da obra, de dia. Piso y = 0. As duas paredes novas lado a lado, face em z = -1,5 (viradas para +z):
//                a DELE em x -2,7..-0,5 (concreto que ele molha), a DO VIZINHO em x 0,5..2,7 (seca, rebocada, pintada, racha).
//                Pilares e viga de concreto atrás (z -1,65); andaime, betoneira, tijolos e sacos de cimento em volta.
//   V (x = 600): o "mergulho" dentro do concreto (grãos de cimento + água, o bolo no forno), um disco de luz no escuro.
// Regra do V32/V33: ninguém senta, deita ou encosta em nada; o cartão de cada personagem fica a >= 25 cm de qualquer geometria.
export const FPS = 30;
export const TOTAL34 = Math.round(60.7 * FPS);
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
  jogou: 0.22, agua: 0.52, levantar: 1.96, encarregado: 2.74, riu: 3.32, voceVe: 4.4, seca: 7.23, quanto: 7.76, sol: 9.18, entregava: 10.21,
  molhava: 11.24, manha: 12.86, tarde: 13.6, sete: 14.34, pedreiros: 16.3, rindo: 17.32, banho: 18.2, avisou: 19.89, desconto: 21.66, bolso: 22.78,
  terceiro: 23.48, vizinho: 24.86, pintada: 26.83, dele: 27.5, molhada: 28.3, malfeito: 30.48, setimo: 31.32, sol7: 32.22, foiAi: 34.68,
  bonita: 35.78, estalo: 37.3, outro: 38.59, rachadura: 39.6, baixo: 41.21, trincando: 42.47, aDele: 43.18, fio: 44.16, voceVe2: 45.05,
  concreto: 45.7, cozinha: 47.1, bolo: 48.6, tirar: 49.76, racha: 51.32, forte: 52.6, olhou: 54.25, rachada: 54.9, pradele: 55.86, disse: 56.78,
  amanha: 57.34, minha: 58.66, fim: 59.34,
};

export type SetId = "O" | "V";
export const SETS: Record<SetId, V3> = { O: [0, 0, 0], V: [600, 0, 0] };
export const W = (id: SetId, p: V3): V3 => add(SETS[id], p);

// ================= a obra =================
export const SLAB = { x0: -7.5, x1: 7.5, z0: -7, z1: 7.5 };
export const WALL = { z: -1.5, th: 0.15, h: 2.75 };
export const P1 = { x0: -2.7, x1: -0.5 };      // a parede DELE
export const P2 = { x0: 0.5, x1: 2.7 };        // a parede do VIZINHO
export const PED: V3 = [-1.6, 0, -0.72];        // ele em frente à parede dele (78 cm de folga)
export const VIZ: V3 = [1.75, 0, -0.72];        // o vizinho em frente à dele
export const BARREL: V3 = [-3.35, 0, -0.55];    // o tambor azul com a torneira de onde sai a mangueira
/** onde a água do balde bate na parede dele (à direita dele, para a mancha aparecer ao lado do corpo e não atrás da cabeça) */
export const HIT: V3 = [PED[0] + 0.62, 1.3, WALL.z];
export type Day = 1 | 3 | 7;
export const dayAt = (t: number): Day => (t < 23.2 ? 1 : t < 31.15 ? 3 : 7);

// ---- as paredes ----
/** quanto a parede dele está molhada (0 seca .. 1 encharcada e escura) */
export const wet1At = (t: number) => {
  if (t < 0.62) return 0;
  if (t < 4.4) return 0.85 * smooth((t - 0.62) / 1.1);
  if (t < 10.9) return 0.8;
  if (t < 15.7) return 0.8 + 0.2 * smooth((t - 11.0) / 1.5);
  if (t < 43.15) return 1;
  return 0.42;                                                                 // "A dele?": úmida e lisa, sem uma rachadura
};
/** a parede do vizinho: secagem no dia 1, reboco + tinta no dia 3, rachadura no dia 7 */
export const wall2At = (t: number) => {
  const day = dayAt(t);
  const dark = day === 1 ? (t < 7.8 ? 0.45 : 0.45 * (1 - smooth((t - 7.9) / 2.6))) : 0;
  const paint = day === 1 ? 0 : day === 3 ? 0.72 + 0.28 * smooth((t - 23.4) / 3.3) : 1;
  return { dark, rebocada: day !== 1, paint };
};
/** a rachadura: 0 nada; ticks em 37,3 e 38,6; depois desce de cima (0) até embaixo (1) entre 39,6 e 42,5 */
export const crackAt = (t: number) => {
  if (t < N.estalo) return { tick1: 0, tick2: 0, run: 0, dust: -1 };
  const tick1 = smooth((t - N.estalo) / 0.18), tick2 = smooth((t - N.outro) / 0.18), run = smooth((t - N.rachadura) / 2.9) * (t > N.rachadura ? 1 : 0);
  return { tick1, tick2, run, dust: t > N.rachadura && t < 44.0 ? (t - N.rachadura) : -1 };
};
/** riscos de giz no canto da parede dele (dias que ele já molhou) */
export const tallyAt = (t: number) => (t < 10.9 ? 0 : dayAt(t));

// ---- a água ----
export type Bucket = { p: V3; tilt: number; water: number; held: "ped" | "enc" | "none" };
/** o balde do gancho: nas mãos dele, joga a água (0,2–0,7 s) e fica vazio */
export const bucket1At = (t: number): Bucket => {
  const hold: V3 = [PED[0] + 0.42, 0.78, PED[2] + 0.12];
  if (t < 4.4) { const sw = smooth((t - 0.05) / 0.35) * (1 - smooth((t - 0.9) / 0.6)); return { p: add(hold, [0.1 * sw, 0.42 * sw, -0.3 * sw]), tilt: 2.1 * sw, water: t < 0.3 ? 1 : 0, held: "ped" }; }
  if (t < 53.1) return { p: [PED[0] + 0.55, 0, PED[2] + 0.35], tilt: 0, water: 0, held: "none" };   // no chão, ao lado dele
  return { p: hold, tilt: 0, water: 1, held: "ped" };                                                // no fim ele segura o dele
};
/** o balde do encarregado (o final): ele estende e entrega (57,3–58,3) */
export const bucket2At = (t: number): Bucket | null => {
  if (t < 53.1) return null;
  const encHand: V3 = add(encAt(t)!.p, [0.34, 0.86, 0.3]), pedHand: V3 = [PED[0] - 0.36, 0.92, PED[2] + 0.34];
  const u = smooth((t - 57.35) / 0.95);
  return { p: lerp3(encHand, pedHand, u), tilt: 0, water: 1, held: u < 0.6 ? "enc" : "ped" };
};
/** o jato d'água do balde (o gancho) e o da mangueira */
export const throwAt = (t: number) => (t > 0.22 && t < 0.95 ? (t - 0.22) / 0.73 : -1);
export const hoseOn = (t: number) => (t >= 10.9 && t < 15.7) || (t >= 23.2 && t < 31.15 && t > 27.3);
export const splashAt = (t: number) => (t > 0.6 && t < 1.6 ? (t - 0.6) / 1.0 : -1);

// ---- o sol ----
/** direção do sol: manhã (baixo, leste) -> tarde (dourado, oeste) no time-lapse; dia 7 alto e branco */
export const sunAt = (t: number): { dir: V3; col: string; I: number; big: number } => {
  if (t >= 10.9 && t < 15.7) { const u = smooth((t - 11.0) / 4.2); return { dir: [lerp(0.75, -0.75, u), lerp(0.42, 0.42, u) + 0.12 * Math.sin(u * Math.PI), 0.55], col: u < 0.5 ? "#ffd2a0" : "#ffbe78", I: 3.0, big: 1 }; }
  if (dayAt(t) === 7) return { dir: [0.2, 0.78, 0.5], col: "#fff0d8", I: 2.5, big: 1.6 };
  return { dir: [0.55, 0.45, 0.62], col: "#ffcf96", I: 3.1, big: 1 };
};

// ================= os personagens =================
export type Expr = "neutral" | "stern" | "nervous" | "shock" | "relief" | "smile" | "smile_closed" | "grin" | "laugh" | "dazed" | "pained";
export type Hands = "none" | "bucket" | "hose" | "wallTouch" | "twoBuckets" | "pocket";
export type Pose = { p: V3; mode: "stand" | "walk"; expr: Expr; look: number; hands: Hands; tilt: number; headTilt: number; walkT0?: number; path?: (t: number) => V3 };
const base = { mode: "stand" as const, look: 0, tilt: 0, headTilt: 0 };

/** ele (o principal): sério e calmo; preocupado com o desconto; tranquilo no fim, sorriso de canto */
export const pedAt = (t: number): Pose | null => {
  if (t < 4.4) return { ...base, p: PED, expr: t < 2.6 ? "stern" : "neutral", hands: "bucket" };
  if (t < 10.9) return { ...base, p: PED, expr: "neutral", hands: "none" };
  if (t < 19.24) return { ...base, p: PED, expr: t < 17.0 ? "neutral" : "stern", hands: "hose" };
  if (t < 23.2) return { ...base, p: PED, expr: t < N.desconto ? "stern" : "nervous", hands: t < N.desconto + 0.4 ? "hose" : "none", look: t > 20.5 ? 0.6 : 0 };
  if (t < 31.15) return { ...base, p: PED, expr: "neutral", hands: t > 27.3 ? "hose" : "none" };
  if (t < 34.68) return { ...base, p: PED, expr: "neutral", hands: "hose", headTilt: -0.05 };
  if (t < 43.15) return { ...base, p: [-1.15, 0, 0.55], expr: t < 40.2 ? "neutral" : "shock", hands: "none", look: 0.8 };   // dia 7: ele recua e olha a rachadura
  if (t < 45.05) return { ...base, p: [-2.25, 0, -0.85], expr: "smile", hands: "wallTouch" };
  if (t < 53.1) return null;                                                                                  // o mergulho
  return { ...base, p: [-1.55, 0, -0.42], expr: t < 57.3 ? "neutral" : t < 58.4 ? "relief" : "smile", hands: t < 57.4 ? "bucket" : "twoBuckets", look: t < 57.3 ? 0.4 : 0 };
};

/** o encarregado: gargalha no gancho, aponta o sol, vem cobrar, se espanta, entrega o balde */
const ENC0: V3 = [0.05, 0, 0.55];
const encWalk = (t: number): V3 => { const a: V3 = [1.3, 0, 1.55], b: V3 = [-0.75, 0, -0.32], u = smooth((t - 19.3) / 1.35); return lerp3(a, b, u); };
export const encAt = (t: number): Pose | null => {
  if (t < 2.2) return null;
  if (t < 4.4) return { ...base, p: ENC0, expr: "laugh", hands: "none", tilt: 5 * Math.sin(t * 15), headTilt: 0.06 * Math.sin(t * 13) };
  if (t < 7.8) return { ...base, p: [0.0, 0, 0.75], expr: "grin", hands: "none" };
  if (t < 10.9) return { ...base, p: [0.25, 0, 0.45], expr: t < 9.0 ? "stern" : "grin", hands: "none", look: -0.3 };
  if (t < 15.7) return null;
  if (t < 19.24) return { ...base, p: [1.5, 0, 1.6], expr: "grin", hands: "none" };
  if (t < 23.2) return { ...base, p: encWalk(t), mode: t < 20.6 ? "walk" : "stand", walkT0: 19.3, path: encWalk, expr: "stern", hands: t > N.desconto + 0.1 ? "pocket" : "none", look: -0.6 };
  if (t < 31.15) return { ...base, p: [0.0, 0, 0.9], expr: t < 27.4 ? "grin" : "stern", hands: "none", headTilt: t > 28.3 ? 0.07 * Math.sin(t * 5) : 0, look: t < 27.4 ? 0.6 : -0.6 };
  if (t < 34.68) return { ...base, p: [-0.2, 0, 1.3], expr: "nervous", hands: "none", headTilt: 0.04 };
  if (t < 43.15) return { ...base, p: [0.25, 0, 1.15], expr: t < 37.6 ? "nervous" : "shock", hands: "none", look: 0.7 };
  if (t < 53.1) return null;
  const look = t < N.olhou ? 0 : t < 55.55 ? 0.9 : t < 56.6 ? -0.9 : -0.4;
  return { ...base, p: [-0.35, 0, 0.35], expr: t < 56.6 ? "stern" : "neutral", hands: t < 58.0 ? "bucket" : "none", look };
};

/** o vizinho de andaime: seca no dia 1, pinta no dia 3 (joinha), fica de queixo caído no dia 7 */
export const vizAt = (t: number): (Pose & { roller: boolean }) | null => {
  if (t >= 4.4 && t < 10.9) return { ...base, p: VIZ, expr: "grin", hands: "none", roller: false };
  if (t >= 15.7 && t < 19.24) return { ...base, p: VIZ, expr: "grin", hands: "none", roller: false };
  if (t >= 23.2 && t < 31.15) return { ...base, p: VIZ, expr: t < 26.9 ? "smile" : "grin", hands: "none", roller: t < 27.2 };
  if (t >= 31.15 && t < 34.68) return { ...base, p: [1.3, 0, 0.9], expr: "nervous", hands: "none", look: -0.6, roller: false };
  if (t >= 34.68 && t < 43.15) return { ...base, p: [2.4, 0, 0.55], expr: t < 37.4 ? "nervous" : "shock", hands: "none", look: -0.6, roller: false };
  if (t >= 53.1) return { ...base, p: [2.1, 0, 0.6], expr: "nervous", hands: "none", look: -0.7, roller: false };
  return null;
};

/** os 2 pedreiros que passam rindo (cena 6): andando de verdade, da esquerda para a direita */
export const walkW = (k: 0 | 1, t: number): V3 => { const u = (t - 15.4) / 4.0, x0 = k ? -3.0 : -4.4; return [x0 + 4.6 * u, 0, k ? 1.75 : 0.7]; };
export const walkersOn = (t: number) => t >= 15.4 && t < 19.4;
export const walkerExpr = (k: 0 | 1, t: number): Expr => (t > N.rindo - 0.2 ? (k ? "laugh" : "grin") : "neutral");

/** o rolo de tinta do vizinho: sobe e desce na faixa ainda sem tinta */
export const rollerAt = (t: number): { top: V3; hand: V3 } => {
  const paint = wall2At(t).paint, y = 0.15 + WALL.h * paint - 0.1 + 0.18 * Math.sin(t * 4.2), x = VIZ[0] + 0.55 + 0.18 * Math.sin(t * 1.3);
  return { top: [x, Math.min(2.55, y), WALL.z + 0.06], hand: [VIZ[0] + 0.4, 1.02, VIZ[2] + 0.22] };   // cabo pelo lado direito, nunca na frente do rosto
};
/** o bico da mangueira nas mãos dele e o ponto onde o jato bate */
export const nozzleAt = (t: number): { p: V3; hit: V3 } => {
  const sw = Math.sin(t * 1.7);
  return { p: [PED[0] + 0.36, 0.98, PED[2] + 0.26], hit: [PED[0] + 0.78 + 0.22 * sw, 1.0 + 0.4 * Math.sin(t * 1.1 + 1), WALL.z + 0.02] };   // jato para o lado direito dele, longe do rosto
};

// ================= o mergulho (V) =================
/** dentro do concreto: grãos + gotas se ligando (cozinha), o bolo no forno, depois a metade sem água racha */
export const diveAt = (t: number) => {
  if (t < 45.05 || t >= 53.1) return null;
  return {
    links: smooth((t - 46.9) / 1.4),                  // "cozinha por dentro": as ligações brilham entre os grãos
    cake: t > 48.15 && t < 49.75 ? smooth((t - 48.15) / 0.4) * (1 - smooth((t - 49.45) / 0.3)) : 0,
    dry: smooth((t - 49.8) / 1.3),                   // "se tirar a água cedo demais": a metade direita seca (gotas sobem e somem)
    crack: smooth((t - 51.2) / 0.9),                 // "ele racha": as ligações da direita quebram e uma rachadura atravessa
  };
};

// ================= planos e câmera =================
export type LightName = "obra" | "obra7" | "visao";
type Key = [number, V3, V3, number];
export type Shot = { a: number; b: number; scene: number; set: SetId; light: LightName; keys: Key[]; guard?: ("ped" | "enc" | "viz" | "walk")[] };
export const SHOTS34: Shot[] = [
  // 1 colada no balde: a água voa até a parede e a mancha escura se espalha
  { a: 0, b: 2.2, scene: 1, set: "O", light: "obra", keys: [
    [0.0, [-0.45, 1.25, 2.1], [-1.4, 1.15, -1.1], 44], [1.0, [-0.3, 1.3, 2.4], [-1.35, 1.15, -1.1], 44], [2.2, [-0.15, 1.35, 2.8], [-1.15, 1.1, -0.9], 44]] },
  // 2 contorna e chega no encarregado gargalhando (ele sério ao fundo)
  { a: 2.2, b: 4.4, scene: 2, set: "O", light: "obra", guard: ["ped", "enc"], keys: [
    [2.2, [-0.3, 1.35, 2.75], [-0.75, 1.1, -0.3], 44], [4.4, [0.55, 1.42, 3.0], [-0.55, 1.1, -0.2], 44]] },
  // 3 sobe por cima do andaime: a laje inteira ao sol (DIA 1)
  { a: 4.4, b: 7.8, scene: 3, set: "O", light: "obra", guard: ["ped", "enc", "viz"], keys: [
    [4.4, [2.2, 2.0, 5.2], [0.2, 1.3, -1.2], 46], [7.8, [-1.2, 3.9, 6.2], [0.3, 0.9, -1.4], 46]] },
  // 4 desce do sol até o encarregado batendo na prancheta; a parede do vizinho clareando (secando)
  { a: 7.8, b: 10.9, scene: 4, set: "O", light: "obra", guard: ["enc", "viz"], keys: [
    [7.8, [2.2, 1.6, 3.6], [0.9, 3.2, -3.0], 44], [9.2, [1.7, 1.45, 3.7], [0.7, 1.5, -1.2], 44], [10.9, [1.3, 1.4, 3.4], [0.6, 1.15, -0.9], 44]] },
  // 5 gira em volta dele molhando com a mangueira; a luz passa de manhã para tarde
  { a: 10.9, b: 15.7, scene: 5, set: "O", light: "obra", guard: ["ped"], keys: [
    [10.9, [-3.0, 1.35, 1.9], [-1.6, 1.2, -0.95], 42], [13.3, [-1.6, 1.45, 2.3], [-1.55, 1.2, -0.95], 42], [15.7, [-0.3, 1.45, 2.0], [-1.55, 1.2, -0.95], 42]] },
  // 6 travelling lateral com os dois pedreiros que passam rindo
  { a: 15.7, b: 19.24, scene: 6, set: "O", light: "obra", guard: ["walk", "ped"], keys: [
    [15.7, [-2.6, 1.45, 4.6], [-2.2, 1.1, -0.2], 44], [17.5, [-1.5, 1.45, 4.7], [-1.2, 1.1, -0.2], 44], [19.24, [-0.4, 1.45, 4.6], [-0.4, 1.1, -0.3], 44]] },
  // 7 acompanha o encarregado que vem cobrar e fecha no rosto dele (push-in)
  { a: 19.24, b: 23.2, scene: 7, set: "O", light: "obra", guard: ["ped", "enc"], keys: [
    [19.24, [0.9, 1.45, 3.6], [0.4, 1.15, 0.6], 44], [20.8, [-0.3, 1.45, 2.9], [-0.9, 1.15, -0.4], 42], [23.2, [-0.85, 1.5, 2.25], [-1.25, 1.2, -0.55], 40]] },
  // 8 DIA 3: desliza ao longo da parede bonita (o vizinho pintando) até a dele, escura; as duas lado a lado
  { a: 23.2, b: 31.15, scene: 8, set: "O", light: "obra", guard: ["viz", "ped", "enc"], keys: [
    [23.2, [3.1, 1.4, 2.0], [1.6, 1.35, -1.3], 42], [26.8, [2.0, 1.45, 2.7], [1.3, 1.25, -1.2], 44], [28.6, [0.1, 1.6, 5.4], [0.0, 1.25, -1.3], 48], [31.15, [-0.35, 1.55, 5.0], [-0.35, 1.25, -1.2], 48]] },
  // 9 DIA 7: baixa, contra o sol, subindo devagar (na pausa: só cigarra)
  { a: 31.15, b: 34.68, scene: 9, set: "O", light: "obra7", guard: ["ped", "enc", "viz"], keys: [
    [31.15, [-0.15, 0.8, 7.4], [-0.15, 1.9, -3.0], 50], [34.68, [-0.2, 1.05, 6.8], [-0.15, 1.6, -3.0], 49]] },
  // 10 a virada: fecha no primeiro estalo, desce junto com a rachadura, abre nas reações
  { a: 34.68, b: 43.15, scene: 10, set: "O", light: "obra7", keys: [
    [34.68, [1.0, 2.0, 1.2], [1.75, 2.15, -1.5], 42], [37.2, [1.35, 2.25, 0.25], [1.85, 2.35, -1.5], 40], [39.6, [1.45, 2.0, 1.6], [1.85, 1.95, -1.5], 42],
    [40.6, [1.45, 1.6, 2.6], [1.85, 1.4, -1.5], 44], [41.6, [1.4, 1.35, 2.7], [1.82, 1.15, -1.5], 44], [43.15, [0.75, 1.55, 3.4], [0.9, 1.1, -0.6], 46]] },   // a rachadura inteira cabe no quadro enquanto desce
  // 11 "A dele?": da parede rachada até a dele, lisa; ele passa a mão. No fim, entra na parede
  { a: 43.15, b: 45.05, scene: 11, set: "O", light: "obra7", keys: [
    [43.15, [0.2, 1.5, 2.6], [0.3, 1.2, -1.5], 44], [44.3, [-1.3, 1.45, 2.3], [-2.0, 1.2, -1.2], 44], [45.05, [-1.55, 1.35, -0.95], [-1.7, 1.3, -1.5], 40]] },
  // 12a o mergulho: dentro do concreto
  { a: 45.05, b: 53.1, scene: 12, set: "V", light: "visao", keys: [
    [45.05, [0, 1.5, 1.2], [0, 1.5, -3], 40], [53.1, [0.15, 1.5, 0.75], [0.05, 1.5, -3], 40]] },
  // 12b o final: push-in lento nos dois; termina subindo um pouco, sem corte
  { a: 53.1, b: 60.71, scene: 12, set: "O", light: "obra7", guard: ["ped", "enc"], keys: [
    [53.1, [1.25, 1.45, 3.4], [-0.55, 1.15, -0.5], 44], [58.0, [0.45, 1.5, 2.6], [-0.85, 1.15, -0.45], 42], [60.71, [0.3, 1.8, 2.7], [-0.9, 1.15, -0.45], 42]] },
];
export const shotAt = (t: number) => SHOTS34.find((s) => t >= s.a && t < s.b) ?? SHOTS34[SHOTS34.length - 1];

const cr = (p0: number, p1: number, p2: number, p3: number, u: number) => 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
const along = (ks: Key[], t: number) => {
  if (t <= ks[0][0]) return { pos: ks[0][1], look: ks[0][2], fov: ks[0][3] };
  const L = ks.length; if (t >= ks[L - 1][0]) return { pos: ks[L - 1][1], look: ks[L - 1][2], fov: ks[L - 1][3] };
  let i = 0; while (t > ks[i + 1][0]) i++;
  const k0 = ks[Math.max(0, i - 1)], k1 = ks[i], k2 = ks[i + 1], k3 = ks[Math.min(L - 1, i + 2)], u = (t - k1[0]) / (k2[0] - k1[0]);
  const v = (j: 1 | 2) => [0, 1, 2].map((c) => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c], u)) as V3;
  return { pos: v(1), look: v(2), fov: cr(k0[3], k1[3], k2[3], k3[3], u) };
};

/** a guarda da legenda: quem está marcado no plano nunca entra na faixa da legenda (y > 1330 de 1920) nem passa do topo */
const CAP_TOP = 1290, Y_TOP = 150;
const boxOnScreen = (pos: V3, look: V3, fov: number, pts: V3[]) => {
  const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360);
  let y0 = 1e9, y1 = -1e9;
  for (const p of pts) { const d = sub(p, pos), z = dot(d, fw); if (z < 0.2) continue; const Y = 960 - (960 * dot(d, up)) / (z * th); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); }
  return { y0, y1 };
};
const guardPts = (t: number, who: NonNullable<Shot["guard"]>): V3[] => {
  const ps: V3[] = [];
  const box = (p: V3) => { ps.push([p[0], 0.0, p[2]], [p[0], 2.02, p[2]]); };
  for (const w of who) {
    if (w === "ped") { const q = pedAt(t); if (q) box(q.p); }
    if (w === "enc") { const q = encAt(t); if (q) box(q.p); }
    if (w === "viz") { const q = vizAt(t); if (q) box(q.p); }
    if (w === "walk" && walkersOn(t)) { box(walkW(0, t)); box(walkW(1, t)); }
  }
  return ps;
};
const guardFrame = (t: number, c: { pos: V3; look: V3; fov: number }, who: NonNullable<Shot["guard"]>) => {
  const pts = guardPts(t, who); if (!pts.length) return c;
  let { look, fov } = c; const pos = c.pos;
  for (let it = 0; it < 4; it++) {
    const b = boxOnScreen(pos, look, fov, pts), hgt = b.y1 - b.y0, room = CAP_TOP - Y_TOP;
    if (b.y1 <= CAP_TOP + 0.5 && b.y0 >= Y_TOP - 0.5) break;
    if (hgt > room) fov = Math.min(70, (2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (hgt / room) * 1.01) * 180) / Math.PI);
    const b2 = boxOnScreen(pos, look, fov, pts), dy = b2.y1 > CAP_TOP ? b2.y1 - CAP_TOP : b2.y0 < Y_TOP ? b2.y0 - Y_TOP : 0;
    if (Math.abs(dy) < 0.5) continue;
    const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360);
    const ang = -Math.atan((dy / 960) * th);
    const nf: V3 = [fw[0] * Math.cos(ang) + up[0] * Math.sin(ang), fw[1] * Math.cos(ang) + up[1] * Math.sin(ang), fw[2] * Math.cos(ang) + up[2] * Math.sin(ang)];
    const L = Math.hypot(...sub(look, pos)); look = [pos[0] + nf[0] * L, pos[1] + nf[1] * L, pos[2] + nf[2] * L];
  }
  return { pos, look, fov };
};
/** leve inclinação da câmera (roll) que respira devagar: a imagem nunca fica parada */
export const rollAt = (t: number) => (shotAt(t).set === "V" ? 0 : 0.025 * Math.sin(t * 0.55) + 0.012 * Math.sin(t * 1.3 + 1));
export type Cam = { pos: V3; look: V3; fov: number };
export const cam34 = (t: number): Cam => {
  const s = shotAt(t), c = along(s.keys, t), cw = { pos: W(s.set, c.pos), look: W(s.set, c.look), fov: c.fov };
  return s.guard ? guardFrame(t, cw, s.guard) : cw;
};
export const dof34 = (t: number) => { const s = shotAt(t); return { cInf: s.set === "V" ? 2 : s.scene === 10 && t < 42.6 ? 9 : 5 }; };
