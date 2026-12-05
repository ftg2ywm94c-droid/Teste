// Vídeo 28 "A piscina embaixo do reator" (canal E se?, pt; Você decide + fato real; roteiros/28_chernobyl.md).
// Um mundo só (ESTILO §10/§11/§14): a usina à noite (o salão do reator com o rombo aceso, a fumaça, a chaminé listrada), a porta
// de serviço no bloco da frente, a sala de apoio (com o cartaz do "INSCREVA-SE", §12), a escada que desce, o patamar seco onde
// os voluntários se apresentam, o porão alagado (água no joelho, os canos e as válvulas) e, atrás da parede, a piscina embaixo
// do reator. Ilustrativo: não é a planta real da usina. A câmera é UMA só, no referencial do mundo.
// Tempos: palavras de narracao/28_narracao.mp3 (analysis/narracao/28_words.json).
export type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

export const TOTAL28 = 1785;   // 59,5 s (narração 57,7 s + o cartão final)

/** marcos (s), das palavras do áudio */
export const E = {
  embaixo: 0.0, queimando: 2.3, piscina: 3.3, entrar: 4.6, chernobyl: 5.6, maio: 6.4, dias: 8.6, explosao: 9.3, medo: 10.1,
  derretido: 10.9, agua: 12.4, encontrar: 13.1, vapor: 15.3, saida: 15.8, abrir: 16.6, valvulas: 17.1, esvaziar: 17.8,
  so: 18.9, embaixo2: 20.4, porao: 21.0, radio: 22.1, escuro: 23.6, precisam: 24.6, voluntarios: 25.1, voce: 26.1, usina: 27.0,
  A: 27.5, levanta: 28.2, desce: 29.0, B: 29.2, fica: 30.1, culpar: 31.4, tres: 31.9, levantaram: 32.5, alexei: 33.6,
  valeri: 34.8, boris: 36.0, com: 37.1, joelho: 37.7, varreram: 38.5, lanterna: 39.6, luz: 40.7, cano: 41.4, levava: 42.3,
  valvulas2: 42.8, abriram: 43.8, internet: 44.5, morreram: 45.7, mentira: 47.2, baranov: 48.0, ananenko: 50.0, entrevista: 51.0,
  heroi: 54.0, voce2: 54.5, mao: 55.9, comenta: 56.4, fim: 57.7,
};

// ---------------- o mundo (metros; y para cima; a fachada em z = 0, a usina para −z) ----------------
/** a porta de serviço no bloco da frente */
export const DOOR = { x0: -1.25, x1: 1.25, y1: 2.65 };
/** a sala de apoio dentro do bloco da frente */
export const ROOM = { x0: -5, x1: 5, z0: -10, z1: -0.35, h: 3.4 };
/** a escada: do fundo da sala (z −10, y 0) até o patamar (z −18, y −4,5), entre x 0 e 2,8 */
export const STAIR = { x0: 0.0, x1: 2.8, z0: -10, z1: -18, y1: -4.5 };
/** o patamar seco (os voluntários) e os degraus que entram na água */
export const LAND = { x0: -2.4, x1: 4.2, z0: -21.2, z1: -18, y: -4.5 };
/** o porão alagado: piso em −6,5 m, água em −6,0 m (no joelho), teto em −2,4 m */
export const BASE = { x0: -8, x1: 8, z0: -32, z1: -18, floor: -6.5, ceil: -2.2 };
export const WATER_Y = -6.0;
/** a piscina embaixo do reator (mais funda e maior), atrás da parede com a abertura */
export const POOL = { x0: -16, x1: 16, z0: -58, z1: -32, floor: -10, ceil: -1.2, gap: [-4.5, 4.5] as [number, number] };
/** o cano que corre junto da parede da direita e as três válvulas (o volante em cima, na altura do peito) */
export const PIPE_X = 7.2, PIPE_Y = -5.75;
export const VALVES: V3[] = [[PIPE_X, PIPE_Y, -26.0], [PIPE_X, PIPE_Y, -28.0], [PIPE_X, PIPE_Y, -30.0]];
export const WHEEL_UP = 0.72;   // o volante fica 0,72 m acima do centro do cano
/** o rombo do reator (o brilho) e a chaminé */
export const BREACH: V3 = [0, 50, -40];
export const STACK: V3 = [-46, 0, -40];
/** o cartaz do "INSCREVA-SE" na parede da esquerda da sala */
export const POSTER: V3 = [-4.98, 1.75, -5.2];

// ---------------- o elenco pelo tempo ----------------
/** você (no patamar, com os colegas) e os três voluntários: Ananenko, Bespalov, Baranov */
export const YOU_AT: V3 = [3.7, LAND.y, -19.6];
export const MATES: V3[] = [[0.0, LAND.y, -19.9], [1.1, LAND.y, -19.5], [2.2, LAND.y, -20.0], [-1.9, LAND.y, -20.3]];
/** v2 (pente fino): você é o fio da câmera fora do trecho dos três. Chega pelo pátio, entra pela porta, cruza a sala, desce a
 *  escada, para na grade do patamar olhando a água; no fim sobe a escada e sai pela porta até o mesmo ponto do quadro 0 (loop). */
export const YOU_SPOT: V3 = [3.7, LAND.y, -20.9];
const YOU_PATH: [number, V3][] = [
  [1.0, [5.0, 0, 6.5]], [4.6, [1.0, 0, 1.6]], [5.2, [0.4, 0, -0.6]], [6.9, [0.9, 0, -5.0]], [8.6, [1.4, 0, -9.6]],
  [12.8, [1.4, LAND.y, -18.2]], [13.4, [1.7, LAND.y, -18.75]], [14.0, [3.4, LAND.y, -18.95]], [14.6, YOU_SPOT], [24.8, YOU_SPOT], [26.0, YOU_AT],
  [45.0, YOU_AT], [46.2, [1.4, LAND.y, -18.3]], [50.7, [1.4, 0, -9.8]], [52.2, [0.4, 0, -5.2]], [53.6, [0.0, 0, -1.0]],
  [54.6, [0.5, 0, 2.0]], [57.0, [5.0, 0, 6.5]], [58.0, [6.2, 0, 8.9]],
];
export const youAt = (t: number): { p: V3; walk: boolean; phase: number; dir: V3 } => {
  const P = YOU_PATH;
  if (t <= P[0][0]) return { p: P[0][1], walk: false, phase: 0, dir: [-1, 0, -1] };
  if (t >= P[P.length - 1][0]) return { p: P[P.length - 1][1], walk: false, phase: 0, dir: [-1, 0, -1] };
  let k = 0; while (t >= P[k + 1][0]) k++;
  const [ta, a] = P[k], [tb, b] = P[k + 1], u = (t - ta) / (tb - ta), d: V3 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const moving = Math.hypot(d[0], d[2]) > 0.05;
  return { p: [a[0] + d[0] * u, a[1] + d[1] * u, a[2] + d[2] * u], walk: moving, phase: t * 1.7, dir: d };
};
const YH = (t: number): V3 => { const p = youAt(t).p; return [p[0], p[1] + 1.15, p[2]]; };
/** quem levanta a mão: você no "A" (só o gesto da opção), e os três no "três homens levantaram" */
export const youHandAt = (t: number) => sm((t - (E.A + 0.55)) / 0.35) * (1 - sm((t - (E.B + 0.1)) / 0.35));
export const matesHandAt = (i: number, t: number) => (i < 3 ? sm((t - (E.levantaram + i * 0.18)) / 0.35) * (1 - sm((t - (E.com - 0.6)) / 0.4)) : 0);
/** os três descendo para a água e andando até as válvulas (com a água no joelho) */
const WALK0 = E.com - 0.5;
export const threeAt = (i: number, t: number): { p: V3; walk: boolean; phase: number } => {
  const start = MATES[i];
  if (t < WALK0) return { p: start, walk: false, phase: 0 };
  // descem os degraus (x 1,6..3,6, z −21,2..−22,6) e seguem pela água até perto das válvulas
  // cada um desce por um lado dos degraus (x 1,8 / 2,6 / 3,4) e sai um pouco depois do outro: nunca embolados
  const path: V3[] = [start, [1.8 + i * 0.8, LAND.y, -21.0], [1.8 + i * 0.8, BASE.floor, -22.8], [3.8 + i * 0.5, BASE.floor, -24.2 - i * 1.6], [6.0, BASE.floor, VALVES[i][2] + 0.1]];
  const d = i * 0.35, T: number[] = [WALK0 + d, WALK0 + 0.9 + d, WALK0 + 2.0 + d, WALK0 + 4.2 + i * 0.3, E.valvulas2 + 0.3];
  if (t < T[0]) return { p: start, walk: false, phase: 0 };
  if (t >= T[4]) return { p: path[4], walk: false, phase: 0 };
  let k = 0; while (k < 3 && t >= T[k + 1]) k++;
  const u = (t - T[k]) / (T[k + 1] - T[k]), a = path[k], b = path[k + 1];
  return { p: [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u], walk: true, phase: (t - WALK0) * 1.7 + i * 0.3 };
};
/** a lanterna de cada um varre o escuro e, no "luz bater num cano", trava no cano */
export const torchAim = (i: number, t: number): V3 => {
  const { p } = threeAt(i, t), sw = Math.sin((t - WALK0) * 1.3 + i * 2.1);
  const free: V3 = [p[0] + 2.5 * sw - 0.5, WATER_Y + 0.2, p[2] - 4.5];
  const pipe: V3 = [PIPE_X, PIPE_Y + 0.05, Math.max(VALVES[i][2] - 1.0, p[2] - 3.0)];
  const k = sm((t - (E.luz - 0.1)) / 0.5);
  return [free[0] + (pipe[0] - free[0]) * k, free[1] + (pipe[1] - free[1]) * k, free[2] + (pipe[2] - free[2]) * k];
};
/** o volante girando (rad) depois do "eles abriram" */
export const wheelRot = (t: number) => Math.max(0, t - (E.abriram - 0.4)) * 3.2;
/** o nível da água baixando devagar depois que as válvulas abrem (m) */
export const drainAt = (t: number) => -0.32 * sm((t - E.abriram) / 9);

// ---------------- a câmera ----------------
export const T_FRAME = 0;
export const frameOff = (_t: number): V3 => [0, 0, 0];
const VL = (i: number): V3 => [VALVES[i][0], VALVES[i][1] + WHEEL_UP, VALVES[i][2]];
const HEAD = (p: V3, h = 1.55): V3 => [p[0], p[1] + h, p[2]];
/** quadro 0 e o último: de cima, o rombo aceso do reator e a fumaça */
export const FRAME0_POS: V3 = [62, 24, 104];
const FRAME0_LOOK: V3 = [-10, 30, -32];
export const TRAVEL28: [number, V3, V3, number][] = [
  [0.0, FRAME0_POS, FRAME0_LOOK, 50],                          // "embaixo de um reator que ainda está queimando"
  [1.6, [40, 16, 70], [-4, 18, -20], 50],
  [3.3, [16, 6, 30], [2.4, 1.0, 3.4], 50],                     // "tem uma piscina": acha você no pátio, indo para a porta
  [4.9, [4.0, 2.4, 8.5], [0.6, 1.0, -0.4], 50],                // "e alguém precisa entrar nela": atrás de você, na porta
  [6.6, [0.6, 1.9, 3.0], [0.7, 1.0, -3.6], 50],                // "Chernobyl, maio de 1986": entra atrás de você
  [8.4, [0.8, 2.0, -3.0], [1.4, 1.0, -9.4], 52],               // a sala; você na boca da escada
  [10.0, [1.3, 1.9, -7.6], [1.4, -0.5, -12.4], 52],            // "o medo": desce atrás de você
  [11.6, [1.4, 0.4, -12.0], [1.4, -2.2, -15.6], 52],
  [13.0, [1.4, -1.8, -15.6], [2.4, -3.4, -18.4], 52],          // "até essa água": o patamar
  [14.4, [2.2, -2.7, -18.5], [3.7, -3.4, -20.8], 50],          // você chega na grade
  [15.2, [4.4, -2.45, -18.15], [0.0, -2.6, -46], 58],            // "explosão de vapor": você de perfil na grade; as rachaduras acesas
  [17.0, [2.5, -2.45, -18.15], VL(0), 56],                      // "abrir as válvulas": o cano e as válvulas, você em primeiro plano
  [18.8, [2.8, -2.45, -18.15], VL(1), 54],
  [21.0, [3.3, -2.5, -18.15], [5.0, -5.9, -29], 56],            // "lá embaixo, no porão alagado": a água
  [23.4, [4.6, -2.5, -18.15], [0.4, -6.0, -30], 58],            // "água radioativa, escuro total"
  [24.5, [5.6, -2.9, -21.5], [3.4, -3.4, -21.2], 54],          // contorna você pela direita (sem passar por cima)
  [25.9, [2.8, -3.9, -24.2], [2.2, -3.4, -19.8], 50],          // "precisam de voluntários": de frente para o grupo
  [27.0, [4.4, -3.2, -22.6], HEAD(YOU_AT, 1.35), 46],          // "e você trabalha na usina"
  [29.0, [4.0, -3.1, -22.0], HEAD(YOU_AT, 1.45), 42],          // A: você levanta a mão
  [31.2, [4.6, -3.1, -22.4], HEAD(YOU_AT, 1.3), 44],           // B: você fica
  [32.8, [1.0, -3.0, -23.4], [1.0, -3.1, -19.7], 50],          // "três homens levantaram a mão"
  [34.0, [0.0, -3.1, -22.4], HEAD(MATES[0], 1.35), 44],        // Alexei Ananenko
  [35.2, [1.1, -3.1, -22.3], HEAD(MATES[1], 1.35), 44],        // Valeri Bespalov
  [36.5, [2.2, -3.1, -22.6], HEAD(MATES[2], 1.35), 44],        // Boris Baranov
  [38.2, [0.8, -3.6, -26.0], [2.6, -4.9, -21.5], 50],            // "com água no joelho": atrás deles, descendo
  [39.8, [1.2, -4.1, -27.4], [4.0, -5.3, -24.0], 50],            // "varreram o escuro com a lanterna"
  [41.3, [2.2, -4.3, -28.4], [PIPE_X - 0.6, PIPE_Y + 0.1, -26.8], 48],     // "até a luz bater num cano"
  [42.8, [3.0, -4.3, -29.4], VL(1), 46],                       // "o cano levava às válvulas"
  [44.2, [3.6, -4.2, -29.8], VL(1), 44],                       // "eles abriram"
  [46.0, [2.6, -3.4, -23.4], [1.8, -3.3, -18.5], 52],          // "a internet diz": vira das válvulas para você, que vai para a escada
  [47.6, [2.0, -3.0, -20.6], [1.4, -3.1, -15.7], 52],
  [48.4, [1.5, -2.75, -18.6], [1.4, -2.3, -14.2], 52],          // "mentira": atrás de você, subindo
  [49.2, [1.4, -1.9, -16.6], [1.4, -1.5, -12.5], 52],          // Baranov 2005
  [50.6, [1.4, 0.9, -12.6], [1.4, 1.0, -10.0], 52],            // Ananenko 2019: a sala, o cartaz na parede
  [52.0, [1.2, 1.8, -9.0], [0.5, 1.1, -5.7], 52],
  [53.4, [0.6, 1.9, -5.0], [0.1, 1.1, -1.6], 52],              // "eu não sou herói": você vai para a porta
  [54.6, [0.5, 1.9, -1.2], [0.5, 1.1, 2.0], 52],
  [55.4, [0.7, 2.0, 0.8], [2.4, 1.1, 4.0], 52],                // passa a porta atrás de você
  [56.4, [4.6, 3.2, 2.0], [4.4, 1.0, 6.0], 52],                // "teria levantado a mão?": você no pátio; a câmera abre e sobe
  [57.2, [9.8, 3.4, 6.2], [5.6, 1.1, 7.6], 50],               // contorna você pelo lado
  [58.0, [8.8, 3.2, 13.6], [6.0, 1.4, 8.0], 50],              // na frente: a usina atrás de você
  [58.6, [13.5, 5.5, 22.0], [4.0, 4.0, 2.0], 50],             // recua: você embaixo, a usina e o reator em cima
  [59.5, FRAME0_POS, FRAME0_LOOK, 50],                         // = quadro 0 (loop)
];
export const ZOOM_OUT28 = 1.0;
/** a mira trava nos três enquanto andam na água (a câmera segue quem anda) */
export const AIM28: [number, number, ((t: number) => V3) | null][] = [
  [0, 1.6, null], [2.8, 14.4, YH], [15.2, 23.2, null], [23.9, 26.2, YH], [26.9, 37.7, null],
  [38.3, 40.4, (t) => { const p = threeAt(1, t).p; return [p[0], p[1] + 1.1, p[2]]; }], [41.0, 44.6, null],
  [45.4, 58.0, YH], [58.7, 60, null],
];
export const KICKS28: number[] = [];
