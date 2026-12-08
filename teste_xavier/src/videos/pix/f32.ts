// Vídeo 32 "O Pix que voltou duas vezes" (canal E se?, pt; ficção; roteiros/32_pix.md; storyboard v2/ep32/storyboard_blender.md).
// Tempos da narração aprovada (narracao/32_vozes/N1_palavras.json, 61,2 s; o vídeo fecha em 61,7 s). Sem A/B, sem CTA.
// Dois cenários, cada um num lugar do mundo, com referencial local (metros):
//   Q (origem)  : o quarto. Parede do fundo z = -2,2 (janela à direita, x 0,9..2,0), parede esquerda x = -2,2 (lisa: onde cai a
//                 sombra do golpista), parede direita x = 2,2; a cama encostada na direita (x 1,2..2,2, z -2,1..-0,1); o criado-mudo
//                 à esquerda da cabeceira. Sentado na beira da cama, você olha para -x (para a parede da sombra).
//   R (x = 400) : a rua. Calçada no eixo z (x -1,3..1,3, a 0,15 m), rua de x 1,3 a 8,3, muros e casas em x < -1,3; você anda em +z.
// O celular é um objeto 3D com a tela desenhada (UI genérica, sem banco real). Quando a tela é o assunto, a câmera vai para a
// frente da tela (POV, entre o seu rosto e o celular: o seu cartão fica atrás da câmera), com a tela na metade de cima do quadro.
export const FPS = 30;
export const TOTAL32 = Math.round(61.7 * FPS);
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const scl = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const crs = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a: V3): V3 => { const L = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / L, a[1] / L, a[2] / L]; };

/** marcos da narração (s) */
export const N = {
  caiu: 0.0, devolver: 2.14, acorda: 4.45, celular: 5.18, mil: 6.44, desconhecido: 8.61, chega: 9.78, foi: 10.76, diz: 13.9, travou: 15.65,
  devolve2: 16.2, chave: 17.35, deNovo: 20.53, eDeNovo: 21.12, olha: 22.21, saldo: 22.55, pensa: 23.0, mae: 23.58, eDevolve: 25.38, naHora: 26.21,
  mandou: 27.57, dorme: 28.37, voceVe: 32.6, escolheu: 34.63, sua: 35.24, dias: 36.78, susto: 39.04, debitou: 40.11, deNovo2: 42.09, porque: 42.74,
  estorno: 43.46, golpe: 45.28, devolveu: 46.38, tambem: 47.48, recebeu: 48.21, pagou: 50.12, botao: 51.62, ali: 52.92, pix: 55.14, quem: 55.75,
  acertou: 59.49, fim: 61.2,
};

export type SetId = "Q" | "R";
export const SETS: Record<SetId, V3> = { Q: [0, 0, 0], R: [400, 0, 0] };
export const W = (id: SetId, p: V3): V3 => add(SETS[id], p);
export const Q = (p: V3) => W("Q", p);
export const R = (p: V3) => W("R", p);

// ================= o quarto =================
export const ROOM = { x0: -2.2, x1: 2.2, z0: -2.2, z1: 3.4, h: 2.7 };
export const BED = { x0: 1.2, x1: 2.2, z0: -2.1, z1: -0.1, top: 0.55 };
export const STAND = { x0: 0.5, x1: 1.05, z0: -2.15, z1: -1.7, top: 0.6 };
export const WIN = { x0: 0.9, x1: 2.0, y0: 1.0, y1: 2.15 };   // na parede do fundo
/** você sentado na beira da cama, olhando para -x */
export const SEAT: V3 = [1.12, 0, -0.85];
export const SEAT_H = 0.5;
/** deitado: o cartão rolado sobre a cama, a cabeça no travesseiro (z -1,75) */
export const LIE: V3 = [1.7, 0.6, -1.15];
/** a parede da sombra (esquerda) e a parede atrás de você (direita, sobre a cama) */
export const WALL_L = -2.19, WALL_R = 2.19;

// ================= a rua =================
export const WALK_V = 1.15;
/** posição na calçada (local R): anda em +z de 13,7 a 22,1 s (freia nos últimos 0,5 s) e para na faixa */
export const walkZ = (t: number) => {
  const t0 = 13.7, t1 = 21.6, T = 0.5, z0 = -8.5;
  if (t <= t0) return z0;
  if (t < t1) return z0 + WALK_V * (t - t0);
  const u = Math.min(t, t1 + T) - t1;
  return z0 + WALK_V * (t1 - t0) + WALK_V * (u - (u * u) / (2 * T));
};
export const you4 = (t: number): V3 => [0, 0.15, walkZ(t)];

// ================= o celular: onde está e o que a tela mostra =================
export type Screen =
  | { k: "off" }
  | { k: "lock"; clock: string; notif: boolean }
  | { k: "saldo" }
  | { k: "chat"; n: number; typing: boolean }
  | { k: "pix"; step: 0 | 1 | 2 }
  | { k: "debit" }
  | { k: "detail"; glow: number };
/** mensagens do golpista, em ordem (a 5ª é o cartão da chave) */
export const MSGS = ["foi engano, pelo amor de Deus, devolve pra mim", "era o aluguel", "minha conta travou", "devolve nessa outra chave, a do meu irmão, é urgente", "KEY", "??", "por favor", "responde", "URGENTE"];
export const KEY = "irmao.pix@email.com";
export const SENDER = "R. Almeida";
const MSG_T = [10.7, 14.0, 15.1, 16.25, 17.3, 19.75, 20.35, 20.95, 21.45];
export const msgsAt = (t: number) => MSG_T.filter((x) => t >= x).length;
export const screenAt = (t: number): Screen => {
  if (t < 0.35) return { k: "off" };
  if (t < 6.3) return { k: "lock", clock: "07:12", notif: true };
  if (t < 9.6) return { k: "saldo" };
  if (t < 25.2) { const n = msgsAt(t); return { k: "chat", n, typing: (t > 9.75 && t < 10.7) || (t > 15.7 && t < 16.25) }; }
  if (t < 28.1) return { k: "pix", step: t < 26.35 ? 0 : t < 26.6 ? 1 : 2 };
  if (t < 32.55) return { k: "off" };
  if (t < 36.6) return { k: "lock", clock: "03:14", notif: false };
  if (t < 48.0) return { k: "debit" };
  return { k: "detail", glow: t > 51.5 ? 1 : 0 };
};
/** vibrando: o celular treme */
export const buzzAt = (t: number) => {
  const on = (a: number, b: number) => t > a && t < b;
  const b = on(0.4, 1.5) || on(2.0, 2.9) || on(10.7, 11.2) || on(14.0, 14.4) || on(15.1, 15.5) || on(16.25, 16.7) || on(19.75, 20.0) || on(20.35, 20.6) || on(20.95, 21.2) || on(21.45, 21.8) || on(32.6, 33.2) || on(39.0, 39.5) || on(42.09, 42.5);
  return b ? 0.0028 * Math.sin(t * 190) : 0;
};
export type PhonePose = { p: V3; n: V3; up: V3 };
/** o celular no mundo (n = normal da tela, up = para onde aponta o topo da tela) */
export const PHONE_W = 0.08, PHONE_H = 0.166;
const ON_STAND: PhonePose = { p: Q([0.78, 0.612, -1.92]), n: [0, 1, 0], up: [0, 0, -1] };
/** na mão, sentado (olhando para -x): na frente do peito, a tela virada para o rosto */
const IN_HAND_SIT = (t: number): PhonePose => {
  const face = Q([SEAT[0], 1.42, SEAT[2]]), p = Q([SEAT[0] - 0.36, 0.98 + 0.006 * Math.sin(t * 1.3), SEAT[2] + 0.04]);
  const n = nrm(sub(face, p)), up = nrm(crs(crs(n, [0, 1, 0]), n));
  return { p, n, up: dot(up, [0, 1, 0]) < 0 ? scl(up, -1) : up };
};
/** na mão, andando (+z) ou parado na rua */
const IN_HAND_WALK = (t: number): PhonePose => {
  const q = R(you4(t)), bob = t > 13.7 && t < 22.1 ? 0.012 * Math.cos(4 * Math.PI * (walkZ(t) - walkZ(13.7)) / 1.2) : 0;
  const p: V3 = [q[0] + 0.1, q[1] + 1.02 + bob, q[2] + 0.34], face: V3 = [q[0], q[1] + 1.5, q[2]];
  const n = nrm(sub(face, p)), up = nrm(crs(crs(n, [0, 1, 0]), n));
  return { p, n, up: dot(up, [0, 1, 0]) < 0 ? scl(up, -1) : up };
};
/** dormindo à noite: no criado-mudo; de dia (dias depois) e no fim: na mão, sentado */
export const phonePose = (t: number): PhonePose => {
  if (t < 4.5) return ON_STAND;   // no corte do "acorda" o celular já está na mão
  if (t < 13.7) return IN_HAND_SIT(t);
  if (t < 28.05) return IN_HAND_WALK(t);
  if (t < 36.55) return ON_STAND;
  return IN_HAND_SIT(t);
};

// ================= você =================
export type YouPose = { set: SetId; p: V3; mode: "lie" | "sit" | "walk" | "stand"; expr: "neutral" | "nervous" | "shock" | "smile" | "smile_closed" | "relief" | "stern" | "dazed"; eyes: "open" | "closed"; hands: boolean };
export const youAt = (t: number): YouPose => {
  if (t < N.acorda + 0.05) return { set: "Q", p: Q(LIE), mode: "lie", expr: t < 3.0 ? "smile_closed" : "neutral", eyes: "closed", hands: false };
  if (t < 13.7) return { set: "Q", p: Q(SEAT), mode: "sit", expr: t < N.desconhecido ? (t < 6.5 ? "neutral" : "smile") : "nervous", eyes: "open", hands: true };
  if (t < 22.1) return { set: "R", p: R(you4(t)), mode: "walk", expr: t < 19.6 ? "nervous" : "nervous", eyes: "open", hands: true };
  if (t < 28.05) return { set: "R", p: R(you4(t)), mode: "stand", expr: t < 24.6 ? "nervous" : "stern", eyes: "open", hands: true };
  if (t < 36.55) return { set: "Q", p: Q(LIE), mode: "lie", expr: "smile_closed", eyes: "closed", hands: false };
  if (t < 48.0) return { set: "Q", p: Q(SEAT), mode: "sit", expr: t < N.susto ? "nervous" : "shock", eyes: "open", hands: true };
  return { set: "Q", p: Q(SEAT), mode: "sit", expr: t < 51.5 ? "nervous" : t < 58.8 ? "neutral" : "shock", eyes: "open", hands: true };
};

// ================= a sombra do golpista e os cartões =================
/** força da sombra (0..1) na parede esquerda (cenas 9 e 11) e na parede atrás de você (fim) */
export const shadowL = (t: number) => {
  if (t > 32.9 && t < 36.55) return smooth((t - 32.9) / 1.0);
  if (t > 42.6 && t < 48.0) return smooth((t - 42.7) / 0.6) * (1 - 0.65 * smooth((t - 47.48) / 0.5));
  if (t >= 48.0 && t < 51.4) return 0.55;
  return 0;
};
export const shadowR = (t: number) => (t > 58.8 ? smooth((t - 58.8) / 0.5) : 0);
/** cartões de chaves na parede (cena 9): aparecem em leque; o seu acende em "sua" */
export const keyCardsAt = (t: number) => ({ n: t < 33.1 ? 0 : Math.min(6, Math.floor((t - 33.1) / 0.13) + 1), mine: t > N.sua - 0.05 ? smooth((t - N.sua + 0.05) / 0.25) : 0, on: t > 32.9 && t < 36.55 });
/** o cartão da contestação aceita (cena 11) */
export const contestAt = (t: number) => (t > 43.4 && t < 48.0 ? smooth((t - 43.4) / 0.4) * (1 - smooth((t - 47.6) / 0.4)) : 0);
/** as duas transferências voando do seu celular até a sombra (cena 12a): 0..1 de cada; o "2×" */
export const flyAt = (t: number) => ({ a: clamp01((t - 48.25) / 1.1), b: clamp01((t - 50.15) / 1.1), two: t > 50.3 && t < 51.45 ? smooth((t - 50.3) / 0.3) : 0 });
/** balões de mensagem que saem do celular na rua (cenas 4 e 5b) */
export const bubblesAt = (t: number): { txt: string; age: number; i: number }[] => {
  const out: { txt: string; age: number; i: number }[] = [];
  if (t >= 13.7 && t < 16.15) for (const i of [1, 2]) if (t >= MSG_T[i]) out.push({ txt: MSGS[i], age: t - MSG_T[i], i });
  if (t >= 19.6 && t < 21.95) for (const i of [5, 6, 7, 8]) if (t >= MSG_T[i]) out.push({ txt: MSGS[i], age: t - MSG_T[i], i });
  return out;
};
/** o balão de pensamento com a mãe (cena 6) */
export const momAt = (t: number) => (t > 23.0 && t < 25.25 ? smooth((t - 23.0) / 0.35) * (1 - smooth((t - 24.9) / 0.35)) : 0);

// ================= luz =================
export type LightName = "manha" | "noite" | "frio" | "quente" | "rua";

// ================= planos e câmera =================
type Key = [number, V3, V3, number];
export type Shot = { a: number; b: number; scene: number; set: SetId; light: LightName; keys?: Key[]; pov?: { d: [number, number]; fov: number; side?: number }; guard?: boolean };
export const SHOTS32: Shot[] = [
  // 1 o celular vibra no criado-mudo; você dorme ao fundo; push-in até a notificação
  { a: 0, b: 4.1, scene: 1, set: "Q", light: "manha", keys: [
    [0.0, [-0.45, 0.78, 0.75], [1.05, 0.5, -1.55], 44], [2.2, [0.12, 0.86, -0.45], [0.86, 0.58, -1.8], 42], [3.3, [0.62, 1.0, -1.3], [0.79, 0.6, -1.9], 38], [4.1, [0.76, 1.0, -1.52], [0.79, 0.59, -1.93], 36]] },
  // 2 você acorda e pega o celular: a câmera recua do criado-mudo e sobe em arco até o seu rosto (3/4 de frente)
  // 2a: o celular vibrando no criado-mudo (o push continua) — corte limpo no "acorda" (sem a câmera atravessar o quarto)
  { a: 4.1, b: 4.5, scene: 2, set: "Q", light: "manha", keys: [
    [4.1, [0.76, 1.0, -1.52], [0.79, 0.59, -1.93], 36], [4.5, [0.775, 0.97, -1.6], [0.79, 0.59, -1.93], 34]] },
  // 2b: você já sentado na beira da cama, com o celular na mão; a câmera desliza de frente, de longe (a lente não abre de uma vez)
  { a: 4.5, b: 6.4, scene: 2, set: "Q", light: "manha", guard: true, keys: [
    [4.5, [-0.75, 1.1, -0.55], [1.1, 0.95, -0.85], 40], [6.4, [-0.45, 1.12, -0.25], [1.1, 0.95, -0.85], 40]] },
  // 3a a tela: o saldo com + R$ 1.000,00 (POV, empurra devagar)
  { a: 6.4, b: 9.55, scene: 2, set: "Q", light: "manha", pov: { d: [0.4, 0.34], fov: 38 } },
  // 3b o seu rosto quando a mensagem chega (dúvida)
  { a: 9.55, b: 10.75, scene: 3, set: "Q", light: "manha", guard: true, keys: [
    [9.55, [-0.35, 1.15, -0.55], [1.1, 1.0, -0.85], 40], [10.75, [-0.15, 1.15, -0.7], [1.1, 1.02, -0.85], 38]] },
  // 3c a conversa: "foi engano, pelo amor de Deus, devolve pra mim"
  { a: 10.75, b: 13.7, scene: 3, set: "Q", light: "manha", pov: { d: [0.38, 0.33], fov: 38 } },
  // 4 a rua: andando com o celular, a câmera recua na sua frente (3/4); balões saem do celular
  { a: 13.7, b: 16.15, scene: 4, set: "R", light: "rua", guard: true, keys: [
    [13.7, [-0.75, 1.05, -5.4], [0.32, 1.05, -8.5], 40], [16.15, [-0.7, 1.05, -2.6], [0.32, 1.05, -5.7], 40]] },
  // 5a POV andando: "devolve nessa outra chave" + o cartão da chave
  { a: 16.15, b: 19.6, scene: 5, set: "R", light: "rua", pov: { d: [0.38, 0.34], fov: 38 } },
  // 5b de lado, andando junto: os balões empilham ("??", "por favor", "responde", "URGENTE")
  { a: 19.6, b: 21.95, scene: 5, set: "R", light: "rua", guard: true, keys: [
    [19.6, [1.9, 1.05, -1.6], [0.0, 1.15, -1.4], 40], [21.95, [1.9, 1.05, 1.3], [0.0, 1.15, 1.1], 40]] },
  // 6 para na faixa: push-in de frente contornando; o balão com a mãe
  { a: 21.95, b: 25.3, scene: 6, set: "R", light: "rua", guard: true, keys: [
    [21.95, [1.4, 1.05, 4.4], [0.1, 1.2, 0.9], 40], [25.3, [0.55, 1.1, 3.3], [0.05, 1.25, 0.9], 38]] },
  // 7 POV: Novo Pix para a outra chave -> Confirmar -> Pix enviado
  { a: 25.3, b: 28.05, scene: 7, set: "R", light: "rua", pov: { d: [0.37, 0.33], fov: 38 } },
  // 8 noite: você dorme sorrindo; dolly para trás
  { a: 28.05, b: 32.3, scene: 8, set: "Q", light: "noite", keys: [
    [28.05, [0.35, 1.35, -0.2], [1.7, 0.6, -1.3], 40], [32.3, [-0.9, 1.55, 1.7], [1.5, 0.75, -1.2], 44]] },
  // 9 o celular acende; a câmera desliza até a parede: a sombra escolhe a sua chave; segura na pausa de 1 s
  { a: 32.3, b: 36.55, scene: 9, set: "Q", light: "noite", keys: [
    [32.3, [-0.9, 1.55, 1.7], [1.2, 0.7, -1.6], 44], [33.4, [0.2, 1.5, 1.4], [-1.6, 1.45, -0.3], 46], [35.2, [1.2, 1.5, 0.45], [-2.2, 1.55, -0.6], 50], [36.55, [1.35, 1.5, 0.3], [-2.2, 1.55, -0.6], 50]] },
  // 10a dias depois: você na beira da cama com o celular; o susto
  { a: 36.55, b: 39.4, scene: 10, set: "Q", light: "frio", guard: true, keys: [
    [36.55, [-0.9, 1.2, 0.6], [1.1, 0.95, -0.85], 42], [39.4, [-0.25, 1.15, -0.45], [1.1, 1.0, -0.85], 38]] },
  // 10b POV: o débito (- R$ 1.000,00) e o tremor em "De novo"
  { a: 39.4, b: 42.6, scene: 10, set: "Q", light: "frio", pov: { d: [0.39, 0.34], fov: 38 } },
  // 11 da sua mão até a parede: a sombra com o celular e a contestação aceita
  { a: 42.6, b: 48.0, scene: 11, set: "Q", light: "frio", keys: [
    [42.6, [-0.2, 1.2, -0.3], [1.1, 1.0, -0.85], 40], [44.2, [1.0, 1.55, 0.7], [-1.2, 1.4, -0.45], 46], [48.0, [1.35, 1.55, 0.4], [-2.2, 1.5, -0.45], 50]] },
  // 12a as duas transferências voam até a sombra; "2×"
  { a: 48.0, b: 51.4, scene: 12, set: "Q", light: "quente", keys: [
    [48.0, [1.35, 1.55, 0.4], [-2.2, 1.5, -0.45], 50], [51.4, [1.6, 1.55, 1.5], [-2.2, 1.5, -0.45], 50]] },
  // 12b POV: o Pix recebido com o botão Devolver aceso
  { a: 51.4, b: 55.7, scene: 12, set: "Q", light: "quente", pov: { d: [0.4, 0.33], fov: 38 } },
  // 12c recua até você de frente; na pausa, a sombra aparece atrás e aponta; fim
  { a: 55.7, b: 61.7, scene: 12, set: "Q", light: "quente", guard: true, keys: [
    [55.7, [-0.05, 1.12, -0.9], [1.1, 1.02, -0.85], 38], [58.8, [-0.9, 1.2, -0.7], [1.3, 1.15, -0.8], 42], [61.7, [-1.4, 1.25, -0.7], [1.4, 1.2, -0.75], 44]] },
];
export const shotAt = (t: number) => SHOTS32.find((s) => t >= s.a && t < s.b) ?? SHOTS32[SHOTS32.length - 1];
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

/** caixa de você na tela (para a faixa da legenda) */
export const youBox = (t: number): { p: V3; h: number; w: number } => {
  const y = youAt(t);
  return { p: y.p, h: y.mode === "sit" ? 1.95 : y.mode === "lie" ? 0.6 : 1.95, w: 0.5 };
};
export const CAP_TOP = 1385, Y_BOT0 = 1360, Y_TOP0 = 100;
export const boxOnScreen = (pos: V3, look: V3, fov: number, rb: { p: V3; h: number; w: number }) => {
  const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360), asp = 1080 / 1920;
  const sd = nrm([-(rb.p[2] - pos[2]), 0, rb.p[0] - pos[0]]);
  let y0 = 1e9, y1 = -1e9, x0 = 1e9, x1 = -1e9;
  for (const dy of [0, rb.h]) for (const dx of [-rb.w, rb.w]) {
    const P: V3 = [rb.p[0] + sd[0] * dx, rb.p[1] + dy, rb.p[2] + sd[2] * dx], d = sub(P, pos), z = Math.max(0.05, dot(d, fw));
    const X = 540 + (540 * dot(d, rt)) / (z * th * asp), Y = 960 - (960 * dot(d, up)) / (z * th);
    x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y);
  }
  return { x0, x1, y0, y1 };
};
/** a guarda do enquadramento (regra travada das legendas): você nunca entra na faixa da legenda */
const guardFrame = (t: number, c: { pos: V3; look: V3; fov: number }) => {
  const rb = youBox(t), Y_TOP = t < 3.5 ? 235 : Y_TOP0, Y_BOT = Y_BOT0;
  let { look, fov } = c; const pos = c.pos;
  for (let it = 0; it < 3; it++) {
    const b = boxOnScreen(pos, look, fov, rb), hgt = b.y1 - b.y0, room = Y_BOT - Y_TOP;
    if (b.y1 <= Y_BOT + 0.5 && b.y0 >= Y_TOP - 0.5) break;
    if (hgt > room) fov = (2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (hgt / room) * 1.01) * 180) / Math.PI;
    const b2 = boxOnScreen(pos, look, fov, rb), dy = b2.y1 > Y_BOT ? b2.y1 - Y_BOT : b2.y0 < Y_TOP ? b2.y0 - Y_TOP : 0;
    if (Math.abs(dy) < 0.5) continue;
    const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360);
    const ang = -Math.atan((dy / 960) * th);
    const nf: V3 = [fw[0] * Math.cos(ang) + up[0] * Math.sin(ang), fw[1] * Math.cos(ang) + up[1] * Math.sin(ang), fw[2] * Math.cos(ang) + up[2] * Math.sin(ang)];
    const L = Math.hypot(...sub(look, pos)); look = [pos[0] + nf[0] * L, pos[1] + nf[1] * L, pos[2] + nf[2] * L];
  }
  return { pos, look, fov };
};
/** POV na tela: a câmera na normal da tela, a tela na metade de cima do quadro (centro da tela em y ≈ 780 de 1920) */
const povCam = (t: number, s: Shot) => {
  const ph = phonePose(t), u = smooth((t - s.a) / (s.b - s.a)), d = lerp(s.pov!.d[0], s.pov!.d[1], u), fov = s.pov!.fov;
  const pos = add(ph.p, scl(ph.n, d)), th = Math.tan((fov * Math.PI) / 360), shift = ((960 - 780) / 960) * th * d;
  const look = sub(ph.p, scl(ph.up, shift));
  return { pos, look, fov };
};
export type Cam = { pos: V3; look: V3; fov: number };
export const cam32 = (t: number): Cam => {
  const s = shotAt(t);
  if (s.pov) return povCam(t, s);
  const c = along(s.keys!, t), cw = { pos: W(s.set, c.pos), look: W(s.set, c.look), fov: c.fov };
  // os planos da rua andam com você (as chaves estão relativas ao lugar em que você está em 13,7 s / parado)
  return s.guard ? guardFrame(t, cw) : cw;
};
export const dof32 = (t: number) => { const s = shotAt(t); return { cInf: s.pov ? 3 : 6, far: false }; };
