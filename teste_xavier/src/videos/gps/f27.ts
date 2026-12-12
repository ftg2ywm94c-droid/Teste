// Vídeo 27 "Vire à direita" (canal E se?, pt; Você decide, ficção; roteiros/27_gps.md).
// Um mundo só (ESTILO §10/§11): uma rodovia de pista simples à noite, reta e longa (corre em z; o carro anda para −z),
// mato e árvores dos dois lados, o lugar "sem rua" onde o GPS manda virar, a placa velha sem nome e a estradinha de terra que
// sai à direita, o outdoor sombrio do "INSCREVA-SE" à esquerda e o carro parado no acostamento, de frente para você.
// O carro anda de verdade (rodas, faróis). A câmera é UMA só. Até 30 s as chaves ficam no referencial do carro (a câmera anda
// junto, como um drone preso ao carro); a partir de 30 s (o carro parado na boca da estradinha) as chaves ficam no referencial
// da parada (o mundo, deslocado de STOP). Na troca o carro está parado no mesmo ponto, então não há salto.
// Tempos: palavras de narracao/27_narracao.mp3 (analysis/narracao/27_words.json).
export type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

export const TOTAL27 = 1770;   // 59,0 s (narração 54,6 s + o cartão final "Comenta A ou B")

/** marcos (s), das palavras do áudio */
export const E = {
  em: 0.0, vire: 1.58, onde: 2.44, rua: 3.0, uma: 4.06, voce: 5.3, estrada: 6.42, gps: 7.52, unica: 8.46, carro: 9.16, tela: 9.82,
  linha: 10.44, reto: 11.16, muda: 12.16, em2: 12.62, vire2: 14.0, olha: 15.1, direita: 15.86, mato: 16.68, escuridao: 17.14,
  mapa: 17.96, nenhuma: 18.62, seta: 19.72, insiste: 19.94, passa: 20.84, reto2: 21.1, gps2: 21.86, recalcula: 22.24, retorne: 23.4,
  vire3: 24.02, farois: 25.06, placa: 26.0, semnome: 26.84, atras: 27.66, estradinha: 28.84, ali: 30.24, sinal: 30.76, some: 31.44,
  radio: 32.24, chia: 32.86, la: 33.34, acost: 34.12, carro2: 35.08, apagados: 36.26, chega: 37.84, acende: 38.84, farois2: 39.28,
  gps3: 40.14, agora: 41.62, A: 42.32, B: 45.54, comenta: 49.0, parte: 51.5, inscreve: 52.48, decide: 53.76, fim: 54.6,
};

// ---------------- o mundo (metros) ----------------
/** a rodovia: asfalto x ∈ [−3,5; 3,5] (faixa central amarela), acostamentos até ±6; você na faixa da direita (x = 1,75) */
export const ROAD = { half: 3.5, shoulder: 6.0, z0: -160, z1: 760 };
export const LANE_X = 1.75;
/** onde o GPS manda virar a primeira vez (só mato) */
export const Z_TURN1 = 137.4;
/** a estradinha de terra (sai para +x), a placa velha sem nome na esquina, o carro parado no acostamento, o outdoor */
export const DIRT = { z: -4.0, w: 3.4, x0: ROAD.shoulder, x1: 70 };
export const SIGN: V3 = [6.9, 0, -1.2];
export const PARKED: V3 = [4.7, 0, -29.0];            // centro do carro parado (de frente para +z, para você)
export const BILLBOARD: V3 = [-12.5, 0, -15.0];       // o pé do outdoor (painel de 6 × 3 m a 4 m do chão)
export const BB_YAW = 0.62;                            // gira para encarar a estrada (normal entre +x e +z)

// ---------------- o carro (referencial do carro: chão em y 0, frente para −z) ----------------
export const CAR = { x0: -0.88, x1: 0.88, z0: -2.25, z1: 2.2, belt: 0.95, roof: 1.42 };
export const WHEEL_R = 0.33;
export const SEAT_D: V3 = [-0.4, 0.3, 0.42];           // o assento do motorista (o chão do carro em y 0,3)
export const HEAD: V3 = [-0.4, 1.17, 0.4];
export const WHEEL: V3 = [-0.4, 0.93, -0.38];          // o centro do volante
export const PHONE: V3 = [0.14, 1.04, -0.6];           // a tela do celular no suporte (virada para o motorista)
export const PHONE_YAW = -0.42;
export const RADIO: V3 = [0.0, 0.76, -0.62];           // o mostrador do rádio, no console

// ---------------- o carro pelo tempo ----------------
const V0 = 24;                     // m/s (86 km/h)
const TD0 = 23.4, TD1 = 30.0;      // freia de "retorne" até parar na boca da estradinha
const Z_STOP1 = 3.0, Z_STOP2 = 0.0;
const zD0 = Z_STOP1 + (V0 * (TD1 - TD0)) / 2;   // 82,2
/** centro do carro em z (mundo) */
export const carZ = (t: number) => {
  if (t < TD0) return zD0 + V0 * (TD0 - t);
  if (t < TD1) { const s = t - TD0; return zD0 - V0 * (s - (s * s) / (2 * (TD1 - TD0))); }
  if (t < 37.5) return Z_STOP1;
  return Z_STOP1 + (Z_STOP2 - Z_STOP1) * sm((t - 37.5) / 1.7);   // "quando você chega perto": anda mais 3 m
};
export const carSpeed = (t: number) => (t < TD0 ? V0 : t < TD1 ? V0 * (1 - (t - TD0) / (TD1 - TD0)) : t > 37.5 && t < 39.2 ? 3 / 1.7 * 1.5 * Math.sin(Math.PI * (t - 37.5) / 1.7) : 0);
/** quanto as rodas giraram (rad) */
export const wheelRot = (t: number) => (carZ(0) - carZ(t)) / WHEEL_R;
/** o carro no mundo = ponto do carro + [LANE_X, 0, carZ] */
export const carToWorld = (p: V3, t: number): V3 => [p[0] + LANE_X, p[1], p[2] + carZ(t)];

// ---------------- o GPS (tela) pelo tempo ----------------
export type GpsState = { mode: "turn" | "straight" | "recalc" | "nosignal" | "now"; dist: number; arrow: "right" | "up" | "uturn"; signal: number; blink: boolean };
export const gpsAt = (t: number): GpsState => {
  const sig = t < 30.76 ? 4 : t < 31.44 ? Math.max(0, 4 - Math.floor((t - 30.76) * 6)) : 0;
  const d1 = Math.max(0, carZ(t) - Z_TURN1), dF = Math.max(0, carZ(t) + 2.25 - DIRT.z - 2);
  if (t < 3.6 || t > 57.6) return { mode: "turn", dist: 200, arrow: "right", signal: 4, blink: false };          // o gancho (e no fim o GPS volta a ele: loop)
  if (t < 12.16) return { mode: "straight", dist: Math.round((12.4 - t * 0.024) * 10) / 10, arrow: "up", signal: 4, blink: false };       // "siga em frente"
  if (t < 21.86) return { mode: "turn", dist: Math.round(d1 / 10) * 10, arrow: "right", signal: 4, blink: t > 19.6 && Math.floor(t * 4) % 2 === 0 };
  if (t < 23.4) return { mode: "recalc", dist: 0, arrow: "up", signal: 4, blink: false };
  if (t < 24.6) return { mode: "turn", dist: 0, arrow: "uturn", signal: 4, blink: false };                          // "retorne"
  if (t < 30.76) return { mode: "turn", dist: Math.round(dF / 5) * 5, arrow: "right", signal: sig, blink: false };
  if (t < 40.14) return { mode: "nosignal", dist: Math.round(dF / 5) * 5, arrow: "right", signal: sig, blink: false };
  return { mode: "now", dist: 0, arrow: "right", signal: 0, blink: Math.floor(t * 3) % 2 === 0 };                 // "vire agora"
};
/** o rádio chiando (0..1) */
export const radioAt = (t: number) => (t > 32.1 ? 1 : 0);
/** os faróis do carro parado (0 apagados .. 1 acesos; acendem de uma vez, com um tremor de lâmpada velha) */
export const parkedLightsAt = (t: number) => (t < 38.84 ? 0 : t < 38.95 ? 0.6 : t < 39.02 ? 0.15 : 1);
/** os refletores do outdoor: quatro lâmpadas; a terceira queimada; as outras falham num padrão fixo pelo tempo */
export const bbLampAt = (i: number, t: number) => {
  if (i === 2) return 0.04 * (Math.floor(t * 9) % 17 === 3 ? 6 : 1);
  const k = Math.floor(t * 14 + i * 37), r = Math.sin(k * 12.9898 + i * 78.233) * 43758.5453, n = r - Math.floor(r);
  const out = Math.floor(t * 0.9 + i * 0.37) % 4 === 3 && n < 0.6;
  return out ? 0.06 : n < 0.1 ? 0.35 : 1;
};

// ---------------- você (sentado ao volante, referencial do carro) ----------------
export const lookRightAt = (t: number) => (t > 14.9 && t < 17.8 ? 1 : t > 42.4 && t < 45.3 ? 1 : 0);

// ---------------- a câmera ----------------
/** troca de referencial: até 30 s, o do carro; depois, o da parada (mundo − [LANE_X, 0, Z_STOP1]) */
export const T_FRAME = 30.0;
export const frameOff = (t: number): V3 => (t < T_FRAME ? [LANE_X, 0, carZ(t)] : [LANE_X, 0, Z_STOP1]);
/** ponto do mundo no referencial da câmera, no tempo t */
export const W2L = (p: V3, t: number): V3 => { const o = frameOff(t); return [p[0] - o[0], p[1] - o[1], p[2] - o[2]]; };
/** ponto do carro no referencial da parada, com o carro já na boca da estradinha (depois de 39,2 s) */
const C2: (p: V3) => V3 = (p) => [p[0], p[1], p[2] + Z_STOP2 - Z_STOP1];
const n2 = (yaw: number, d: number, p: V3): V3 => [p[0] + Math.sin(yaw) * d, p[1] + 0.012, p[2] + Math.cos(yaw) * d];
/** a câmera de frente para a tela do celular (quadro 0 e o último) */
export const FRAME0_POS: V3 = n2(PHONE_YAW, 0.23, PHONE);
const PH = PHONE, PH_NEAR = n2(PHONE_YAW, 0.3, PHONE);
// pontos no referencial da parada (mundo − [1,75, 0, 3])
const S = (p: V3): V3 => [p[0] - LANE_X, p[1], p[2] - Z_STOP1];
const SIGN_S = S([SIGN[0], 1.9, SIGN[2]]), DIRT_S = S([22, 0.4, DIRT.z - 1]), PARK_S = S([PARKED[0], 0.85, PARKED[2] + 2.3]);
const BB_S = S([BILLBOARD[0], 5.5, BILLBOARD[2]]);
export const TRAVEL27: [number, V3, V3, number][] = [
  // ---- referencial do carro (andando a 86 km/h) ----
  [0.0, FRAME0_POS, PH, 40],                                   // a tela: "em 200 m, vire à direita"
  [1.7, n2(PHONE_YAW, 0.27, PHONE), PH, 42],
  [2.7, [0.28, 1.3, -0.62], [0.9, 1.0, -12], 52],              // "onde não tem rua": sobe por cima do celular, pelo para-brisa
  [3.3, [0.55, 1.6, -3.4], [3.6, 0.6, -24], 56],               // sai pelo vidro: a estrada à noite, mato à direita
  [5.3, [0.1, 1.45, -4.3], HEAD, 50],                          // vira e olha você pelo para-brisa (a luz azul da tela)
  [6.6, [-2.6, 1.35, -2.4], [0.0, 0.85, -0.4], 52],            // "volta sozinho pela estrada": o carro inteiro, de lado
  [7.6, [-1.8, 1.7, 2.6], [0.2, 0.95, -1.6], 54],             // passa por trás e por cima (v2: longe da nuca)...
  [8.3, [0.0, 1.15, 1.8], PH, 48],                             // (v2) atrás do vidro de trás, no meio: entra pelo vão entre os encostos
  [8.9, [0.02, 1.25, 0.7], PH, 46],                            // ...e entra pelo vidro de trás: "a única voz no carro"
  [10.0, PH_NEAR, PH, 40],                                     // "na tela, a linha azul segue reto"
  [12.6, FRAME0_POS, PH, 38],                                  // "aí ela muda": vire à direita
  [14.4, PH_NEAR, PH, 40],
  [15.3, [-0.05, 1.22, 0.15], [2.0, 1.05, -0.8], 50],          // "você olha": a câmera segue o seu olhar pela janela direita
  [16.4, [1.4, 1.25, -0.3], [7.0, 0.7, -2.5], 52],             // sai pela janela: "só mato e escuridão"
  [17.1, [2.3, 1.35, -0.6], [8.0, 0.5, -1.0], 52],
  [18.6, [0.1, 1.2, -0.12], PH, 46],                           // volta pela janela e fica de frente para a tela: "no mapa, nenhuma rua" (v2: antes rente ao painel)
  [19.7, PH_NEAR, PH, 40],                                     // "mas a seta insiste"
  [20.4, [0.9, 1.9, 1.2], [0.0, 1.0, -2.0], 52],               // sobe pelo teto: "você passa reto"
  [21.2, [2.4, 3.0, 4.6], [0.5, 0.6, -6], 56],                 // por trás e de cima: o lugar sem rua fica para trás
  [22.3, [0.45, 1.35, 1.2], PH, 48],                           // entra pelo vidro de trás: "recalcula"
  [23.6, PH_NEAR, PH, 40],                                     // "retorne, vire à direita"
  [24.6, [0.2, 1.3, -0.75], [1.2, 0.6, -20], 50],              // os faróis: pelo para-brisa
  [25.7, [0.9, 1.05, -3.6], [4.0, 1.2, -30], 50],              // sai rente ao capô, no facho dos faróis
  [27.0, [1.8, 1.4, -6.5], [5.0, 1.8, -12], 48],               // a placa velha sem nome (a mira trava nela)
  [28.6, [1.3, 1.85, -2.9], [12, 0.4, -9], 50],                // (v2) de cima do capô, à direita: a placa e a boca da estradinha no facho                 // "atrás do mato, uma estradinha de terra"
  [30.0, [1.7, 1.8, -3.4], [5.8, 0.7, -7], 50],                // (o carro parou: troca de referencial)
  // ---- referencial da parada (o carro parado em z = 0 até 37,5 s; depois anda 3 m) ----
  [31.0, n2(PHONE_YAW, 0.3, PHONE), PH, 40],                   // "o sinal do celular some"
  [32.3, [0.1, 0.99, -0.22], RADIO, 46],                      // "o rádio só chia"
  [33.4, [0.3, 1.3, -0.72], [3.0, 1.0, -26], 46],              // "lá na frente": sobe pelo para-brisa
  [34.6, [1.2, 1.5, -4.5], PARK_S, 44],                        // "no acostamento, um carro parado"
  [36.2, [2.0, 1.25, -12.0], PARK_S, 40],                      // "faróis apagados"
  [37.6, [-0.8, 2.6, 5.5], [2.4, 0.8, -18], 46],              // recua por cima de você: o seu carro chegando perto...
  [39.1, [-0.4, 2.35, 2.6], [2.6, 0.8, -20], 46],              // ...e os faróis dele acendem na sua cara
  [40.4, C2([0.12, 1.3, 1.05]), C2(PH), 50],                   // "e o GPS diz": desce pelo vidro de trás, pelo banco do carona
  [41.6, C2(n2(PHONE_YAW, 0.28, PHONE)), C2(PH), 40],          // "vire agora"
  [42.8, C2([0.55, 1.25, -0.3]), [4.0, 1.0, -4.5], 48],        // A: pela janela direita...
  [43.8, C2([2.2, 1.55, -1.6]), DIRT_S, 46],                   // ...a estradinha de terra que não está no mapa
  [45.4, C2([2.0, 1.6, -2.6]), DIRT_S, 46],
  [46.4, C2([1.0, 1.7, -3.4]), PARK_S, 46],                    // B: passar pelo carro parado
  [48.4, C2([1.2, 1.65, -4.6]), PARK_S, 44],
  [49.6, [1.4, 3.6, 2.2], [2.2, 0.6, -10], 54],                // "comenta A ou B": de cima, os dois caminhos
  [51.4, [0.2, 4.2, 1.0], [0.0, 1.0, -12], 56],
  [52.5, [-2.8, 3.0, -3.4], BB_S, 56],                         // "se inscreve": o outdoor
  [53.6, [-3.6, 2.9, -5.2], BB_S, 54],
  [54.6, [-3.4, 2.2, 0.6], C2([0.0, 1.0, 0.2]), 52],             // vira para o carro
  [55.4, [-2.2, 1.65, 3.2], C2(HEAD), 50],                     // "você decide": dá a volta por trás do carro...
  [57.2, C2([0.12, 1.3, 1.1]), C2(PH), 46],                    // ...entra pelo vidro de trás, por cima do banco do carona
  [59.0, C2(FRAME0_POS), C2(PH), 40],                          // = quadro 0 (loop)
];
export const ZOOM_OUT27 = 1.0;
/** a mira trava em pontos do mundo enquanto o carro anda (a placa e a estradinha); null = mira das chaves */
export const AIM27: [number, number, ((t: number) => V3) | null][] = [
  [0, 26.3, null], [26.7, 27.6, (t) => W2L([SIGN[0], 1.9, SIGN[2]], t)], [28.3, 29.9, (t) => W2L([7.5, 0.7, DIRT.z], t)], [30.4, 60, null],
];
/** trancos da câmera: o carro freia forte no fim da parada */
export const KICKS27: number[] = [];
export { SIGN_S, DIRT_S, PARK_S, BB_S };
