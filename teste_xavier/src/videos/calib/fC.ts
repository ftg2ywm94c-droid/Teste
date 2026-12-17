// C1 — CALIBRAÇÃO PRIVADA "o espinho no volante" — NÃO POSTAR (pedido do Bruno, 17/12/2026).
// Recriação cena a cena do padrão de qualidade da referência (RicksClips "The Spike Effect"), com narração e desenho nossos
// (roteiros/C1_calib_espinho_NAO_POSTAR.md; voz em narracao/C1_vozes/N1.mp3, 59,53 s; o vídeo fecha em 60,67 s com 1 s parado).
// Lugares no mundo (metros, y para cima):
//   R (origem)  : a rua do bairro (asfalto em |x| < 4, calçadas a 0,15 m, fachadas em x = ±7,5): a delegacia com o placar,
//                 a padaria, o outdoor da funilaria, a faixa de pedestre. Mão: quem vai para −z anda em x > 0.
//   M (x=500)   : a sala de reunião da delegacia (mesa, quadro com o gráfico, janela com persiana).
//   O (x=1000)  : a oficina (o carro no meio, bancada, parede de ferramentas, a caixa de espinhos).
//   O carro do motorista (interior detalhado) roda na rua R nas cenas de dentro.
import type { Expr } from "./toon";
export const FPS = 30;
export const TOTALC = 1820;   // 60,67 s
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const hash = (k: number) => { const x = Math.sin(k * 127.1) * 43758.5453; return x - Math.floor(x); };

export type SetId = "R" | "M" | "O" | "F";
export const SETS: Record<SetId, V3> = { R: [0, 0, 0], M: [500, 0, 0], O: [1000, 0, 0], F: [0, 0, 0] };
export const W = (s: SetId, p: V3): V3 => add(SETS[s], p);
export const SEAT_EDGE = 0.4;
export const CURB = 4, WALK_Y = 0.15, FACADE = 7.5;
/** o chão de cada lugar (a rua: asfalto 0, calçada 0,15) */
export const riverH = (x: number, _z: number) => (x > 250 ? 0 : Math.abs(x) >= CURB ? WALK_Y : 0);

export type Hands = "none" | "point" | "wave" | "mouth" | "belly" | "clap" | "up" | "wheel" | "screw" | "pull" | "cane" | "bars" | "chart" | "money" | "cheer";
export type Pose = {
  set: SetId; p: V3; mode: "stand" | "walk" | "sit"; expr: Expr; look?: number; tilt?: number; headTilt?: number; roll?: number; seatH?: number;
  hands?: Hands; blink?: number; path?: (t: number) => V3; walkT0?: number; back?: boolean; yaw?: number;
  flat?: number; seatFwd?: [number, number]; yawFrom?: V3; seatAxisZ?: boolean; seatEdge?: number; leanX?: number; noGround?: boolean;
  /** extras desenhados por cima do cartão: óculos escuros (0 = na testa, 1 = nos olhos), cinto (diagonal do ombro ao quadril) */
  shades?: number; belt?: boolean; sweat?: boolean;
};

/** marcos da narração (s), já com as pausas (N1_palavras.json) */
export const N = {
  delegado: 0.13, espinho: 1.73, volante: 2.92, cidade: 4.48, riu: 6.12, reuniao: 6.83, grafico: 8.05, problema: 9.41, protege: 11.33,
  colegas: 12.59, riram: 13.24, apostaram: 14.29, dinheiro: 14.77, semana: 16.63, mesmo: 17.29, caixas: 18.29, umEsp: 19.2, meio: 21.01, peito: 22.21,
  voce: 23.36, ponta: 24.62, coracao: 26.44, acelerar: 28.13, ninguem: 28.92, velhinha: 30.14, entregador: 31.98, inteiro: 33.1, taxi: 34.08,
  seta: 36.32, voceVe: 36.98, atencao: 39.65, placar: 40.45, contar: 42.15, um: 42.77, dez: 44.45, trinta: 45.07, dia31: 45.68, tirar: 47.32,
  esperaram: 49.65, batida: 50.56, nunca: 52.25, esquecido: 54.25, corre: 55.29, mesma: 56.26, aplaude: 58.52, fim: 59.53,
};

// ================= tomadas =================
export type Shot = { name: string; t0: number; t1: number; set: SetId; inCar?: boolean; light: "dia" | "sala" | "oficina" | "dourado" };
export const SHOTS: Shot[] = [
  { name: "A1_voo", t0: 0, t1: 2.7, set: "R", light: "dia" },
  { name: "A2_espinho", t0: 2.7, t1: 4.95, set: "R", light: "dia" },
  { name: "A3_riu", t0: 4.95, t1: 6.72, set: "R", light: "dia" },
  { name: "B1_grafico", t0: 6.72, t1: 12.0, set: "M", light: "sala" },
  { name: "B2_aposta", t0: 12.0, t1: 17.2, set: "M", light: "sala" },
  { name: "C1_caixa", t0: 17.2, t1: 19.15, set: "O", light: "oficina" },
  { name: "C2_parafusa", t0: 19.15, t1: 21.3, set: "O", light: "oficina" },
  { name: "C3_lataria", t0: 21.3, t1: 23.3, set: "O", light: "oficina" },
  { name: "D1_dentro", t0: 23.3, t1: 28.75, set: "R", inCar: true, light: "dia" },
  { name: "E1_velhinha", t0: 28.75, t1: 31.85, set: "R", light: "dia" },
  { name: "E2_entregador", t0: 31.85, t1: 33.7, set: "R", light: "dia" },
  { name: "E3_taxi", t0: 33.7, t1: 36.95, set: "R", light: "dia" },
  { name: "F1_delegacia", t0: 36.95, t1: 40.3, set: "R", light: "dia" },
  { name: "F2_placar", t0: 40.3, t1: 45.6, set: "R", light: "dia" },
  { name: "G1_tirar", t0: 45.6, t1: 48.9, set: "O", light: "oficina" },
  { name: "G2_colegas", t0: 48.9, t1: 52.2, set: "M", light: "sala" },
  { name: "G3_oculos", t0: 52.2, t1: 56.15, set: "R", inCar: true, light: "dourado" },
  { name: "H1_aplauso", t0: 56.15, t1: 60.67, set: "R", light: "dourado" },
];
export const shotAt = (t: number) => SHOTS.find((s) => t >= s.t0 && t < s.t1) ?? SHOTS[SHOTS.length - 1];

// ================= rua (R) =================
export const DP = { z0: -16, z1: -3 };                    // a delegacia (lado direito)
export const BOARD: V3 = [6.55, WALK_Y, -6.2];             // o placar em pé na calçada, na frente da delegacia (centro da base)
export const BOARD_YAW = -Math.PI / 2;                     // a face olha para a rua (−x)
export const BOARD_S = { w: 3.2, h: 2.15, base: 0.75 };
export const CROSS_Z = 22;                                 // a faixa de pedestre
export const DEL_R: V3 = [5.6, WALK_Y, -4.3];              // o delegado na calçada (gancho, placar, aplauso)
export const HERO_CAR_R: V3 = [2.95, 0, -0.6];             // o carro do gancho, estacionado, porta do motorista aberta para a calçada? (motorista à esquerda: porta para a rua)
/** a turma rindo atrás (gancho) e aplaudindo (fim): ninguém repetido */
export const CROWD_R: V3[] = [
  [6.2, WALK_Y, 1.4], [5.25, WALK_Y, 2.2], [6.65, WALK_Y, 2.9], [5.7, WALK_Y, 3.6], [6.9, WALK_Y, 4.5], [5.1, WALK_Y, 4.9],
  [6.3, WALK_Y, 5.8], [4.75, WALK_Y, 0.6],
];
/** o carro do motorista andando devagar (rua R, faixa x = 2), frente para −z */
export const driveAt = (t: number): { p: V3; yaw: number; speed: number } => {
  if (t < 40) { const z = 34 - 2.6 * (t - 23.3); return { p: [2.0, 0, z], yaw: 0, speed: 2.6 }; }   // D1: ~9 km/h
  const z = 52 - 3.0 * (t - 52.2); return { p: [2.0, 0, z], yaw: 0, speed: 3.0 };                    // G3
};
/** o trânsito devagar (E*): carros em fila, nas duas mãos */
export const TRAFFIC: { lane: number; z0: number; v: number; kind: number }[] = [
  { lane: 2.0, z0: 46, v: 2.2, kind: 0 }, { lane: 2.0, z0: 36, v: 2.2, kind: 1 }, { lane: -2.0, z0: -8, v: -2.4, kind: 2 }, { lane: -2.0, z0: 4, v: -2.4, kind: 3 },
  { lane: 2.0, z0: 58, v: 2.2, kind: 4 },
];
/** a mão −z (lane −2) para antes da faixa enquanto a velhinha atravessa: o da frente encosta a 17,6 (para-choque a 19,9, faixa começa em 20,4); o de trás 6 m atrás */
const stopAt = (z: number, stop: number) => (z < stop - 3 ? z : stop - 3 * Math.exp(-(z - (stop - 3)) / 3));
export const trafficAt = (k: number, t: number): V3 => { const c = TRAFFIC[k], z = c.z0 - c.v * (t - 28.75); return [c.lane, 0, c.v < 0 ? stopAt(z, k === 3 ? 17.6 : 11.6) : z]; };
/** o táxi (E3): para na faixa, pisca a seta e sai devagar */
export const taxiAt = (t: number): V3 => { const u = t - 33.7; const z = u < 1.6 ? 30 - 2.2 * u : u < 2.4 ? 26.5 : 26.5 - 1.6 * (u - 2.4); return [2.0, 0, z]; };
export const SETA = (t: number) => (Math.floor(t * 2.6) % 2 === 0 ? 1 : 0);
/** a velhinha atravessando a faixa (E1), devagar, sem correr */
export const velhinhaAt = (t: number): V3 => { const x = 4.6 - 0.9 * Math.max(0, t - 28.75); return [x, x >= CURB ? WALK_Y : 0, CROSS_Z]; };
/** o entregador na moto (E2) */
export const motoAt = (t: number): V3 => [-1.6, 0, -10 + 2.4 * (t - 31.85)];

// ================= o placar =================
/** o número do placar em cada momento */
export const daysAt = (t: number) => (t < N.um - 0.15 ? 0 : t < N.dez - 0.15 ? 1 : t < N.trinta - 0.15 ? 10 : t < N.dia31 ? 30 : 31);
/** fase da virada (0..1) perto de cada troca: a lâmina gira */
export const flipPhase = (t: number) => { for (const x of [N.um - 0.15, N.dez - 0.15, N.trinta - 0.15]) if (t >= x - 0.12 && t < x + 0.22) return clamp01((t - (x - 0.12)) / 0.34); return -1; };
/** o tempo passando na cena do placar (F2): 0 = manhã, 1 = fim de tarde; o ninho vai aparecendo; a folha cai */
export const duskAt = (t: number) => (t < 40.3 ? 0 : smooth((t - 41.6) / 3.6));
export const nestAt = (t: number) => (t < N.dez - 0.3 ? 0 : t < N.trinta - 0.3 ? 0.55 : 1);
/** o "dissolve" da passagem de tempo: o delegado parado, o cenário troca em volta (0..1 de mistura no meio da troca) */
export const dissolveAt = (t: number) => { for (const x of [N.dez - 0.15, N.trinta - 0.15]) { const d = Math.abs(t - x); if (d < 0.35) return 1 - d / 0.35; } return 0; };

// ================= sala (M) =================
export const TABLE = { x0: -1.3, x1: 1.3, z0: -0.75, z1: 0.75, h: 0.76 };
export const BOARD_M: V3 = [0, 0, -2.85];                  // o quadro do gráfico na parede do fundo (z = −3)
export const MEET: { p: V3; side: number }[] = [            // os colegas sentados (lado da mesa: −1 = perto do fundo? usa z)
  { p: [-0.95, 0, 1.25], side: 1 }, { p: [0.0, 0, 1.25], side: 1 }, { p: [0.95, 0, 1.25], side: 1 }, { p: [1.85, 0, 0.0], side: 2 },
];
export const DEL_M: V3 = [-1.55, 0, -2.15];                 // o delegado de pé ao lado do quadro
export const WINDOW_M = { x: 3.0, z0: -1.4, z1: 1.4, y0: 0.9, y1: 2.4 };   // a janela (parede x = +3)

// ================= oficina (O) =================
export const CAR_O: V3 = [0, 0, 0];                         // o carro na oficina (frente para −z), porta do motorista aberta
export const MECH_O: V3 = [-1.55, 0, -0.55];                 // o mecânico de pé na porta aberta (lado esquerdo do carro)
export const BENCH_O = { x0: 2.6, x1: 4.4, z0: -2.6, z1: 0.2, h: 0.92 };
export const BOX_O: V3 = [3.5, 0.92, -1.6];                 // a caixa de espinhos em cima da bancada

// ================= o carro (local: frente em −z, motorista à esquerda) =================
export const CAR = { x0: -1.31, x1: 1.31, z0: -2.73, z1: 2.39, belt: 0.87, roof: 1.25 };   // carro de verdade (carC.HI)
export const WHEEL_R = 0.36;
export const STEER: V3 = [-0.482, 0.686, -1.004];               // centro do volante
export const STEER_TILT = 0.349;                             // o volante inclinado para o motorista (rad)
export const SEAT_D: V3 = [-0.48, 0.06, -0.36];                // o banco do motorista (chão do carro a 0,3)
export const DRIVER_SEAT_H = 0.45;                          // assento a 0,5 m (y local)
/** o espinho: no centro do volante, 16 cm, apontando para o peito */
export const SPIKE_L = 0.16;
export const spikeOn = (t: number) => t < 48.9 && !(t >= 17.2 && t < 19.15);
/** o mecânico tirando o espinho (G1): o espinho sai do volante com a mão */
export const spikePull = (t: number) => (t < 46.9 ? 0 : smooth((t - 46.9) / 0.9));
/** parafusando (C2): o espinho gira e entra */
export const spikeScrew = (t: number) => (t < 19.15 ? 0 : t > 21.0 ? 1 : (t - 19.15) / 1.85);

// ================= a câmera =================
type Key = [number, V3, V3, number?];   // tempo, posição, alvo (no referencial do lugar, ou do carro se inCar), fov
const CAM: Record<string, Key[]> = {
  A1_voo: [[0, [-14, 46, -30], [2.5, 0.6, -1.5], 48], [1.3, [-6, 15, -12], [2.0, 1.0, -1.6], 44], [2.7, [-0.6, 1.6, -4.4], [1.9, 1.15, -1.6], 40]],
  A2_espinho: [[2.7, [-0.2, 1.1, -4.4], [1.5, 1.0, -1.5], 40], [3.9, [0.3, 1.05, -3.4], [1.6, 0.95, -1.4], 34], [4.95, [0.6, 1.2, -0.4], [2.6, 0.8, -1.5], 40]],
  A3_riu: [[4.95, [0.6, 1.2, -0.4], [2.6, 0.8, -1.5], 40], [6.72, [-0.6, 1.5, -3.2], [4.2, 1.5, 2.0], 42]],
  B1_grafico: [[6.72, [-2.5, 1.7, 1.6], [-0.2, 1.45, -2.7], 44], [9.4, [-2.4, 1.6, 0.2], [-0.3, 1.5, -2.75], 40], [12.0, [-2.0, 1.55, -0.9], [-0.6, 1.5, -2.6], 36]],
  B2_aposta: [[12.0, [-2.4, 1.35, -1.4], [0.6, 0.9, 1.1], 44], [14.6, [-1.6, 1.15, -1.1], [0.3, 0.85, 0.6], 40], [17.2, [-0.4, 1.05, -1.0], [0.9, 0.85, 1.0], 40]],
  C1_caixa: [[17.2, [4.9, 1.5, 1.5], [2.6, 1.15, -1.1], 46], [19.15, [4.4, 1.35, 0.6], [2.8, 1.1, -1.2], 40]],
  C2_parafusa: [[19.15, [-2.3, 1.8, 2.5], [-1.05, 1.1, -0.45], 46], [21.3, [-2.1, 1.65, 2.0], [-1.0, 1.08, -0.5], 41]],   // por fora, de trás, por cima do ombro: o teto não corta o rosto
  C3_lataria: [[21.3, [0.6, 0.9, -3.4], [-0.2, 0.75, -2.2], 30], [22.4, [0.9, 1.15, -3.2], [-0.2, 0.85, -1.6], 36], [23.3, [0.15, 0.98, -1.25], [-0.46, 0.8, -0.3], 50]],
  D1_dentro: [[23.3, [0.15, 0.98, -1.25], [-0.46, 0.8, -0.3], 50], [25.0, [0.3, 0.95, -1.15], [-0.48, 0.78, -0.35], 54], [26.8, [0.1, 1.0, -1.25], [-0.5, 0.62, -0.95], 46], [28.75, [0.3, 0.97, -1.2], [-0.47, 0.8, -0.32], 50]],
  E1_velhinha: [[28.75, [-1.5, 1.4, 16.5], [3.6, 0.9, 22], 42], [31.85, [-1.0, 1.3, 17.5], [1.8, 0.9, 22], 40]],
  E2_entregador: [[31.85, [-5.0, 1.0, -1.0], [-1.6, 0.9, -5.5], 40], [33.7, [-5.2, 1.1, 0.6], [-1.6, 1.0, -4.8], 40]],
  E3_taxi: [[33.7, [-1.6, 1.4, 19.5], [2.0, 0.9, 27], 42], [36.95, [-0.4, 1.2, 20.5], [2.0, 1.0, 25.5], 38]],
  F1_delegacia: [[36.95, [-6.5, 9.5, 4], [6.0, 3.0, -9], 46], [40.3, [1.2, 1.75, -1.2], [6.5, 1.7, -6.2], 40]],
  F2_placar: [[40.3, [2.6, 1.6, -3.2], [5.8, 1.45, -4.9], 44], [45.6, [3.4, 1.6, -3.8], [6.1, 1.5, -5.1], 38]],
  G1_tirar: [[45.6, [-3.0, 1.55, 1.7], [-0.9, 1.15, -0.2], 46], [48.9, [-2.6, 1.45, 1.2], [-0.85, 1.1, -0.3], 40]],   // por fora, por trás-esquerda
  G2_colegas: [[48.9, [-1.8, 1.4, -0.2], [3.0, 1.45, 0.2], 42], [52.2, [-0.6, 1.45, 0.1], [3.0, 1.5, 0.0], 36]],
  G3_oculos: [[52.2, [0.2, 0.97, -1.22], [-0.47, 0.82, -0.3], 52], [54.2, [0.12, 0.98, -1.2], [-0.47, 0.84, -0.3], 44], [56.15, [0.28, 0.96, -1.25], [-0.47, 0.82, -0.3], 50]],
  H1_aplauso: [[56.15, [-0.5, 1.6, 3.4], [5.4, 1.55, -3.6], 48], [59.6, [0.9, 1.7, 1.7], [4.5, 1.6, -1.7], 58], [60.67, [0.95, 1.7, 1.62], [4.5, 1.6, -1.7], 57]],   // fecho: faixa inteira + delegado + placar 31
};
const ease = (u: number) => u * u * (3 - 2 * u);
const catmull = (p0: number, p1: number, p2: number, p3: number, u: number) => 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
/** a câmera da tomada (no referencial do lugar, ou do carro em tomadas de dentro): desliza entre as chaves */
export const camLocal = (t: number) => {
  const s = shotAt(t), K = CAM[s.name];
  let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[Math.min(K.length - 1, i + 1)], k3 = K[Math.min(K.length - 1, i + 2)];
  const span = Math.max(1e-3, k2[0] - k1[0]);
  let u = clamp01((t - k1[0]) / span);
  u = s.name === "A1_voo" && i === 0 ? 1 - (1 - u) ** 2 : K.length === 2 ? lerp(u, ease(u), 0.5) : ease(u);
  const P = (j: 1 | 2) => [0, 1, 2].map((a) => catmull(k0[j][a], k1[j][a], k2[j][a], k3[j][a], u)) as V3;
  return { pos: P(1), look: P(2), fov: lerp(k1[3] ?? 40, k2[3] ?? 40, u), shot: s };
};
/** leve inclinação sempre (CLAUDE.md §0.8) */
export const rollAt = (t: number) => 0.03 * Math.sin(t * 0.9 + 0.4) + (t < 2.7 ? 0.08 * (1 - t / 2.7) : 0);
export const dofAt = (t: number) => { const s = shotAt(t); return { cInf: s.name === "A1_voo" || s.name === "F1_delegacia" ? 2 : s.inCar ? 4 : 7 }; };
/** a transição pelo vidro (C3 → D1): a câmera encosta no para-brisa e atravessa; um clarão curto do reflexo esconde a troca de lugar */
export const glassFlash = (t: number) => { const d = t - 23.3; return d > -0.18 && d < 0.14 ? 1 - Math.abs(d) / (d < 0 ? 0.18 : 0.14) : 0; };
/** dissolves suaves entre lugares (opacidade do branco quente por cima) */
export const fadeAt = (t: number) => { let k = glassFlash(t) * 0.85; for (const s of SHOTS) { const d = Math.abs(t - s.t0); if (s.t0 > 0 && d < 0.1) k = Math.max(k, 0.25 * (1 - d / 0.1)); } return k; };
