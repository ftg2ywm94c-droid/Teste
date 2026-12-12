// Vídeo 22 "O Exército Fantasma" (história real, série "Como ele fez isso?").
// Um mundo só, uma câmera só (ESTILO §10): campo com a fileira de tanques infláveis -> barraca dos artistas ->
// tanque murcho que enche -> estrada (os franceses e os 4 soldados levantando o tanque) -> anoitece -> caminhão de
// alto-falante -> barraca de rádio -> sobe sobre o rio Reno (fileira falsa na margem) -> binóculos na outra margem ->
// desliza até a ponte de barcos (o exército de verdade cruzando) -> amanhece: os veteranos -> sobe até o quadro 0 (loop).
// Tempos: frases do N2.mp3 (Whisper, analysis/narracao/22_words_v2.json).
type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

/** terreno HD v2 (grama/terra/ponte, terrain.ts). false = o terreno do vídeo entregue em 29/11 */
export const TERRAIN_HD2 = true;

export const TOTAL22 = 2190;   // 73,0 s (narração 72,2 s)

export const E = {
  frase1: 0.0, artistas: 9.24, borracha: 14.84, verdade: 18.34, ar: 22.46, franceses: 25.16, levanta: 26.6, gira: 29.2,
  respondeu: 31.44, fortes: 33.46, noite: 36.8, radio: 41.98, marco: 45.78, alemaes: 54.23, real: 56.68, medalha: 64.4, caido: 70.5,
};

// ---------------- geografia (metros) ----------------
export const HERO: V3 = [0, 0, 20];                  // o tanque do começo (balança com o vento)
export const ROW_Z = 20, ROW_X = [-42, -35, -28, -21, -14, -7, 7, 14, 21, 28, 35, 42];
export const ROW2: V3[] = [[-24, 0, 31], [-10, 0, 32], [4, 0, 31], [18, 0, 32], [32, 0, 31]];
export const TENT: V3 = [-10, 0, 10];                // barraca dos artistas (aberta para -z)
export const FLAT: V3 = [6, 0, 8];                   // o tanque murcho que enche
export const ROAD_Z = -4;                            // estrada de terra ao longo de x
export const LIFT: V3 = [22, 0, -4];                 // o tanque que os 4 levantam
export const TRUCK: V3 = [36, 0, 6];                 // caminhão do alto-falante (horn virado para +z, o "inimigo")
export const RADIO: V3 = [42, 0, 14];                // barraca de rádio (x 40..44, z 12..16)
export const RIVER = { z0: 46, z1: 96 };             // o Reno corre ao longo de x
export const FAKE_Z = 40, FAKE_X = [30, 37, 44, 51, 58, 65, 72, 79, 86, 93, 100, 107];
export const GLINT: V3 = [62, 2.6, 98.5];            // os binóculos na outra margem (só o brilho)
export const BRIDGE_X = -40;                         // a ponte de barcos, longe da fileira falsa
export const VETS: V3 = [-40, 0, 38];                // os veteranos (2024), na margem, ao amanhecer

/** hora do dia: 0 dia, 1 pôr/nascer do sol, 2 noite */
export const tod22 = (t: number) => {
  if (t < 33.8) return 0;
  if (t < 37.4) return 2 * sm((t - 33.8) / 3.6);
  if (t < 61.8) return 2;
  if (t < 64.6) return 2 - sm((t - 61.8) / 2.8);        // amanhece (dourado) para a medalha
  if (t < 69.6) return 1;
  return 1 - sm((t - 69.6) / 2.6);                       // e volta ao dia do quadro 0
};

// ---------------- o que acontece com os objetos ----------------
/** o tanque murcho: 0 no chão .. 1 cheio (com um pequeno passo além e volta, como borracha) */
export const inflateAt = (t: number) => {
  const u = c01((t - (E.ar - 0.2)) / 2.0);
  return u <= 0 ? 0 : Math.min(1.04, sm(u) + 0.04 * Math.sin(Math.PI * c01((u - 0.7) / 0.3)));
};
/** o tanque da estrada: altura do chão (m) e giro (rad) */
export const liftAt = (t: number): { y: number; yaw: number } => {
  const up = sm((t - E.levanta) / 1.4), down = sm((t - (E.gira + 1.8)) / 0.9);   // sobe, gira e desce antes de "o soldado só respondeu"
  return { y: 2.05 * up * (1 - down), yaw: (Math.PI / 2) * sm((t - E.gira) / 1.6) };   // acima das cabeças, nos braços
};
/** balanço do vento no tanque inflável (rad), pequeno e lento; igual no começo e no fim (loop) */
export const swayAt = (t: number, k = 0) => 0.018 * Math.sin(2 * Math.PI * (t / 3.65 + k * 0.37)) + 0.008 * Math.sin(2 * Math.PI * (t / 1.46 + k * 0.21));
/** ondas de som do alto-falante: 0..1 */
export const soundOn = (t: number) => c01((t - (E.noite - 0.3)) / 0.5) * (1 - c01((t - 46.0) / 0.8));
/** brilho dos binóculos (a lente pega a lua): dois piscos */
export const glintAt = (t: number) => {
  const a = t - E.alemaes; if (a < 0 || a > 2.4) return 0;
  return Math.max(0, Math.sin(Math.PI * c01(a / 0.9))) + 0.8 * Math.max(0, Math.sin(Math.PI * c01((a - 1.2) / 0.9)));
};
/** os soldados atravessando a ponte: avanço em z (m) */
export const crossZ = (t: number) => RIVER.z0 - 6 + 2.2 * Math.max(0, t - 50);
/** medalha: brilho 0..1 */
export const medalAt = (t: number) => sm((t - (E.medalha + 0.6)) / 0.8);

// ---------------- câmera contínua (t, posição, mira, fov) ----------------
export const S0: [V3, V3] = [[-30, 30, 0], [6, 0, 26]];
export const TRAVEL22: [number, V3, V3, number][] = [
  [0.0, S0[0], S0[1], 44],                                       // de cima: o campo cheio de tanques
  [3.2, [-16, 17, 4], [2, 1, 22], 42],
  [6.4, [-4, 5.5, 9.5], [0, 2.2, 20], 40],
  [8.6, [-1.5, 2.3, 13.0], [0, 2.0, 20], 40],                    // o tanque balança: é de mentira
  [10.6, [-9.6, 1.62, 6.6], [-10.0, 1.4, 9.2], 44],             // de frente para a barraca dos artistas
  [12.2, [-9.75, 1.59, 6.9], [-10.15, 1.38, 9.2], 42],
  [13.6, [-9.9, 1.56, 7.2], [-10.1, 1.35, 9.2], 40],
  [15.8, [2.4, 1.9, 3.6], [5.0, 0.7, 8.2], 46],                 // o tanque murcho no chão
  [18.6, [2.8, 1.7, 3.8], [5.0, 0.7, 8.2], 44],
  [21.4, [2.6, 1.6, 3.4], [5.2, 0.8, 8.2], 44],
  [24.2, [2.2, 2.3, 2.6], [6.0, 1.5, 8.2], 46],                  // cheio
  [26.6, [13.6, 2.4, -14.2], [20.6, 1.9, -4.6], 46],             // a estrada: os franceses e os 4 soldados, de longe
  [30.0, [14.4, 2.2, -13.4], [20.6, 2.0, -4.6], 44],
  [32.2, [18.9, 1.62, -7.6], [20.0, 1.45, -5.75], 40],           // "o soldado só respondeu": de perto
  [35.0, [19.2, 1.6, -7.5], [20.0, 1.45, -5.75], 38],
  [36.2, [18.4, 4.0, -7.4], [23.0, 1.6, -2.0], 42],              // recua e sobe por cima dos soldados e do tanque
  [37.8, [25.8, 2.4, 3.6], [36.0, 3.0, 8.2], 46],                // anoitece: o caminhão, de lado (o alto-falante para a direita)
  [40.6, [27.4, 2.3, 4.6], [36.0, 3.2, 8.6], 44],
  [42.4, [41.8, 1.6, 10.0], [42.3, 1.35, 14.6], 42],              // entra pela lona da barraca de rádio
  [43.5, [41.95, 1.6, 12.55], [42.45, 1.32, 15.0], 40],
  [45.0, [42.0, 1.58, 13.0], [42.5, 1.3, 15.0], 38],
  [45.7, [41.45, 1.62, 13.7], [38.0, 1.5, 14.6], 40],           // vira para a porta da lateral
  [46.4, [40.65, 1.66, 14.2], [37.0, 1.7, 16.8], 40],
  [47.0, [39.4, 1.8, 14.45], [38.4, 2.0, 20.0], 42],              // sai pela porta, entre dois tanques da fileira
  [47.8, [38.6, 2.8, 18.4], [38.5, 2.0, 26.0], 44],
  [48.6, [38.0, 4.6, 24.0], [60.0, 1.0, 42.0], 44],              // atrás da fileira falsa
  [50.8, [34.0, 9.0, 33.0], [72.0, 0.8, 42.0], 42],              // ao longo da fileira de tanques de mentira, o rio do lado
  [53.8, [46.0, 12.0, 36.0], [62.0, 2.0, 96.0], 36],             // a outra margem
  [56.4, [52.0, 9.0, 44.0], [62.0, 2.6, 98.5], 26],              // os binóculos
  [59.6, [6.0, 13.0, 34.0], [-38.0, 1.0, 64.0], 44],             // rio abaixo...
  [63.0, [-31.0, 6.0, 44.0], [-40.0, 0.8, 64.0], 44],            // ...a ponte de barcos, os soldados cruzando
  [65.2, [-39.7, 1.8, 30.8], [-40.0, 1.35, 38.0], 42],            // amanhece: os veteranos
  [69.4, [-39.8, 1.75, 31.6], [-40.0, 1.35, 38.0], 40],
  [70.8, [-38.6, 4.5, 28.6], [-38.0, 1.2, 37.0], 42],          // sobe devagar (sem puxão da curva)
  [73.0, S0[0], S0[1], 44],                                      // e sobe até o quadro 0
];
