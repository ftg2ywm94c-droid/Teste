// Vídeo 24 "The Milkman's Watch" (canal You decide 3D, inglês; ficção baseada em fatos reais; roteiros/24_relogio_do_leiteiro.md).
// Um mundo só e uma câmera só (ESTILO §10/§11): a estação A (1853, o relógio emprestado do leiteiro) -> o trem parte ->
// o relógio da estação B (outra hora) -> o condutor confere o relógio no trem -> o trilho único e o desvio lá na frente ->
// o outro trem vindo -> o encontro (clarão, foto sépia com o fotógrafo) -> o relógio no cascalho -> 30 anos (o relógio gira) ->
// a estação C (18/11/1883): o chefe acerta o relógio, o meio-dia duas vezes -> o trem de 1883 passa pelos relógios iguais ->
// o astrônomo -> o leiteiro velho oferece o relógio (o loop volta ao quadro 0).
// Tempos: palavras do N1.mp3 (analysis/narracao/24_words_N1.json). Trilho único ao longo de x (z = 0); norte = +z.
export type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

export const TOTAL24 = 2070;   // 69,0 s (narração 68,36 s)

/** marcos (s), das palavras do áudio */
export const E = {
  y1853: 0.32, borrowed: 2.54, watch: 3.2, milkman: 3.88, fourteen: 5.92, died: 6.88, back: 9.08, town: 10.24, time: 11.4,
  noon: 12.74, sun: 14.22, highest: 14.78, ride: 15.82, next: 16.46, clock: 18.2, different: 18.68, conductor: 20.5, late: 21.44,
  checked: 22.78, watch2: 23.64, still: 24.9, sidetrack: 26.26, but: 27.52, one: 28.62, track: 28.86, coming: 30.16, other: 30.7,
  another: 31.8, train: 32.56, met: 34.64, valley: 35.2, first: 37.32, photographed: 38.56, milkmans: 40.34, slow: 42.52,
  took: 44.54, thirty: 44.78, years: 45.46, november: 46.78, y1883: 48.0, every: 49.92, station: 50.86, reset: 51.6, clocks: 52.68,
  many: 54.38, noon2: 55.1, happened: 56.02, twice: 56.76, thats: 58.58, zones: 61.0, not: 62.26, scientists: 62.88, trains: 64.68,
  would: 66.44, trust: 66.86, watch3: 67.76,
};

// ---------------- geografia (metros) ----------------
export const PLAT_Y = 0.35;                                           // altura das plataformas
export const ST_A = { x0: 6, x1: 16, z0: 5, z1: 10, h: 4.2, plat: [0, 30] as [number, number] };   // estação A (1853)
export const ST_B = { x0: 65, x1: 75, z0: 5, z1: 10, h: 4.0, plat: [58, 82] as [number, number] }; // estação B (1853, outra cidade)
export const ST_C = { x0: 232, x1: 246, z0: 5, z1: 11, h: 4.6, plat: [222, 256] as [number, number] }; // estação C (1883)
export const CLOCK_A: V3 = [11, 5.9, 4.86], CLOCK_B: V3 = [70, 5.6, 4.86], CLOCK_C: V3 = [239, 6.2, 4.86];
export const POSTS: number[] = [205, 190, 175];                        // relógios de poste ao longo da linha (1883), z -3
export const POST_Z = -3.0, POST_Y = 3.2;
export const MEET_X = 225.4;                                         // onde os dois trens se encontram (perto de Valley Falls)
export const SIDING = { x0: 250, x1: 340, z: -4.2 };                 // o desvio (lá na frente, onde ele queria chegar)
export const MILKMAN: V3 = [26.95, PLAT_Y, 2.8], CONDUCTOR: V3 = [28.0, PLAT_Y, 2.8];   // na ponta leste da plataforma, na frente da locomotiva (perto o bastante para as mãos se encontrarem)   // na ponta leste da plataforma, na frente da locomotiva
export const CART_A: V3 = [25.0, PLAT_Y, 3.7];
export const WATCH_GRAVEL: V3 = [222.0, 0.058, -2.25];   // na encosta do lastro, fora de baixo da locomotiva                 // o relógio caído no cascalho
export const PHOTOG: V3 = [216.2, 0, -10.4];                         // o fotógrafo (câmera de fole no tripé, mirando o norte)
export const ASTRO: V3 = [186.2, 0, -5.4];                           // o astrônomo com a luneta
export const OLDMILK: V3 = [171.0, 0, -3.3];                         // o leiteiro, 30 anos depois
export const CART_C: V3 = [169.6, 0, -3.9];

// ---------------- os trens ----------------
/** frente da locomotiva do trem 1 (o de excursão, para +x): parado na estação A, sai em "ride", 11 m/s até o encontro */
export const xT1 = (t: number) => {
  const tt = Math.min(t, 35.5);
  if (tt < 15.2) return 24;
  if (tt < 19.2) return 24 + 1.375 * (tt - 15.2) ** 2;
  return 46 + 11 * (tt - 19.2);
};
/** frente do trem 2 (o regular, para -x): vem de longe e encontra o 1 em MEET_X */
export const xT2 = (t: number) => MEET_X + 0.2 + 11 * Math.max(0, 35.5 - t);
/** frente do trem 3 (1883, para -x): chega na estação C, para, e sai acelerando para oeste */
export const xT3 = (t: number) => {
  if (t < 47.5) return 228 + 2 * (47.5 - t) ** 2;
  if (t < 57.8) return 228;
  return 228 - (t - 57.8) ** 2;
};
export const speed = (x: (t: number) => number, t: number) => Math.abs(x(t + 0.02) - x(t - 0.02)) / 0.04;
/** a composição: comprimentos (m) a partir da frente da locomotiva, para trás */
export const CONSIST = { loco: 9.5, gap: 0.3, tender: 6.0, coach: 12.5 };
export const coachFront = (k: number) => CONSIST.loco + CONSIST.gap + CONSIST.tender + CONSIST.gap + k * (CONSIST.coach + CONSIST.gap);   // distância da frente do trem até a frente do vagão k
/** o condutor na plataforma da frente do 1º vagão (lado sul), em relação à frente do trem */
export const COND_ON = { dx: -9.55, y: 0.55, z: -1.55 };   // no degrau da cabine (lado sul), entre a cabine e o tênder, inclinado para fora
/** o encontro: o trem 1 e o 2 param ali (destroços, sem gente machucada) */
export const wrecked = (t: number) => t >= 35.5 && t < 44.0;
export const sepiaAt = (t: number) => (t < 35.45 ? 0 : t < 39.6 ? 1 : 1 - sm((t - 39.6) / 1.4));
export const flashAt = (t: number) => { const n = Math.round((t - 35.3) * 30); return n < 0 || n > 6 ? 0 : [0.55, 0.95, 1, 0.9, 0.6, 0.3, 0.1][n]; };
/** 1853 até o time-lapse; 1883 depois */
export const is1883 = (t: number) => t >= 45.2;

// ---------------- relógios (minutos depois das 12:00; negativo = antes do meio-dia) ----------------
/** estação A: chega ao meio-dia em "Noon" */
export const clockA = (t: number) => -2 + t / 6;
/** estação B: outra cidade, outra hora (9 minutos na frente) */
export const clockB = (t: number) => 9 + (t - 18.5) / 6;
/** o relógio emprestado: atrasado; no time-lapse ("30 more years") os ponteiros giram */
export const watchMin = (t: number) => { const base = -7 + (t - 22.8) / 6; if (t < 44.0) return base; const u = c01((t - 44.0) / 2.6); return base + 60 * 26 * sm(u); };
/** estação C, 1883: bate meio-dia em "1883", o chefe volta o ponteiro (hora padrão) e bate meio-dia de novo em "happened" */
export const clockC = (t: number) => {
  if (t < 47.95) return Math.max(-3, t - 47.95);           // chega ao meio-dia (local) em "1883"
  if (t < 51.4) return Math.min(3.5, t - 47.95);
  if (t < 52.8) { const u = sm((t - 51.4) / 1.4); return 3.5 + (-4 - 3.5) * u; }   // o chefe volta os ponteiros
  if (t < 56.0) return -4 + 4 * (t - 52.8) / 3.2;
  return (t - 56.0) / 6;
};
/** os relógios de poste (1883): a mesma hora da estação C */
export const clockPost = (t: number) => clockC(t);
/** o sino da estação C: bate nos dois meios-dias */
export const BELLS = [47.95, 56.0];
export const bellAt = (t: number) => BELLS.reduce((a, b) => (t > b && t < b + 1.6 ? Math.max(a, Math.sin((t - b) * 18) * (1 - (t - b) / 1.6)) : a), 0);

/** hora do dia: 0 dia (meio-dia de verão, 1853) .. o time-lapse dos 30 anos (dia -> noite -> dia) .. 0 (meio-dia de novembro) */
export const tod24 = (t: number) => (t < 44.0 || t > 46.6 ? 0 : 2 * Math.sin(Math.PI * c01((t - 44.0) / 2.6)) ** 2);
/** outono de 1883 (folhas) */
export const autumnAt = (t: number) => sm((t - 44.6) / 1.8);

// ---------------- câmera contínua (t, posição, mira, fov) ----------------
export const ZOOM_OUT24 = 1.22;   // o mesmo campo da v23b ("personagem não tão próximo, porém próximo")
const X1 = (t: number) => xT1(t), C1 = (t: number) => X1(t) + COND_ON.dx;   // x do condutor no trem
const F3 = (t: number) => xT3(t);
/** acompanhando o condutor no degrau da cabine (21,0–24,6 s): a câmera anda junto com o trem */
const RIDE: [number, V3, V3, number][] = Array.from({ length: 13 }, (_, i) => { const t = 21.0 + i * 0.3, u = Math.min(1, Math.max(0, (t - 21.6) / 1.2)), c = C1(t);
  return [t, [c + 2.3 - 1.7 * u, 2.05 - 0.2 * u, -4.9 + 1.6 * u], [c + 0.25 * u, 1.75 + 0.05 * u, -1.6 - 0.2 * u], 40 - 6 * u] as [number, V3, V3, number]; });   // chega perto o bastante para ler o relógio
export const TRAVEL24: [number, V3, V3, number][] = [
  [0.0, [27.45, 1.5, -0.45], [27.47, 1.28, 2.7], 36],                         // o relógio pendurado na mão do leiteiro (pente fino: recuado, os dois inteiros)
  [3.2, [27.5, 1.5, -0.3], [27.5, 1.26, 2.7], 36],                            // passa para a mão do condutor
  [5.4, [27.5, 1.6, -0.2], [27.45, 1.2, 2.8], 42],                            // os dois na plataforma
  [7.6, [33.5, 2.6, -3.2], [24.5, 1.6, 2.0], 44],                             // recua: o trem de excursão na plataforma
  [9.4, [19.0, 4.4, -3.2], [12.0, 4.6, 4.2], 44],                            // sobe para a estação (por fora da cobertura)
  [10.5, [13.2, 5.3, -0.8], [11, 5.7, 4.86], 40],
  [11.4, [9.6, 5.3, 1.3], [11, 5.85, 4.86], 36],                             // o relógio da estação A
  [12.3, [9.5, 5.35, 1.45], [11, 5.85, 4.86], 35],
  [13.2, [9.6, 5.4, 1.6], [11, 5.9, 4.86], 35],                              // meio-dia
  [13.95, [14.2, 5.7, 1.2], [22.4, 4.3, 0.0], 44],                            // passa para a chaminé (por cima do beiral)
  [14.8, [20.0, 3.4, 3.0], [28.0, 12.0, -5.0], 50],                         // olha o sol lá no alto, com a chaminé e a fumaça embaixo
  [15.35, [19.5, 5.4, -1.2], [23.0, 2.6, 0.0], 50],                          // passa por cima da locomotiva (pente fino: não rente ao farol)
  [16.0, [18.5, 4.6, -5.0], [22.0, 2.6, 0.0], 46],                           // atrás dela, do lado: ela sai olhando a linha
  [16.9, [22.5, 4.8, -4.6], [30.0, 2.8, 0.0], 44],
  [17.6, [40.0, 5.2, -4.0], [70, 5.5, 4.86], 44],                            // voa pela linha até a próxima cidade
  [18.5, [68.2, 4.6, -2.6], [70, 5.5, 4.86], 34],                             // o relógio da estação B: outra hora
  [19.2, [74.5, 4.6, -3.0], [70, 5.5, 4.86], 38],                            // contorna para o leste
  [19.9, [77.0, 3.8, -3.4], [55.0, 2.4, 0.0], 44],                           // vira para o trem chegando
  ...RIDE,                                                                    // junto da cabine: o condutor confere o relógio (chaves a cada 0,3 s, o trem anda 11 m/s)
  [24.95, [C1(24.95) + 0.2, 3.6, -3.9], [X1(24.95) + 6, 2.4, 0.2], 42],       // pente fino: sobe pelo lado da cabine (não atravessa o tênder)
  [25.6, [X1(25.6) - 15, 5.8, -1.8], [X1(25.6) + 25, 2.6, 0.6], 44],          // sobe por cima do trem: a locomotiva e o trilho na frente
  [26.6, [X1(26.6) - 18, 6.6, -1.4], [X1(26.6) + 50, 3.4, 0.4], 44],        // o desvio lá longe
  [28.7, [X1(28.7) - 20, 7.6, -1.4], [X1(28.7) + 60, 3.6, 0.4], 42],          // um trilho só
  [30.6, [X1(30.6) - 18, 7.2, -1.4], [xT2(30.6), 4.0, 0.4], 36],              // a fumaça do outro trem
  [32.6, [X1(32.6) - 14, 6.6, -1.4], [xT2(32.6), 3.6, 0.4], 34],
  [34.3, [190, 10, -2.5], [232, 1.5, 0.0], 40],                              // "They met near Valley Falls": os dois no quadro (no eixo da linha)
  [35.4, [204, 7, -5.0], [MEET_X + 1, 2.0, 0.0], 42],                        // clarão
  [36.9, [210.4, 2.6, -15.4], [MEET_X, 1.9, 0.0], 44],                       // a foto: o fotógrafo na frente, à esquerda
  [37.8, [211.6, 2.4, -14.4], [MEET_X, 1.8, 0.0], 42],
  [38.7, [212.9, 2.9, -13.2], [MEET_X, 1.7, 0.0], 40],                       // por cima do ombro dele (ele à esquerda, a câmera dele inteira)
  [39.5, [214.6, 3.4, -9.6], [MEET_X, 1.4, 0.0], 40],                        // passa ao lado dele (a oeste), sem atravessar
  [40.3, [219.6, 1.5, -6.6], [WATCH_GRAVEL[0], 0.1, WATCH_GRAVEL[2]], 40],    // desce até o cascalho
  [41.6, [221.85, 0.62, -3.25], [WATCH_GRAVEL[0], WATCH_GRAVEL[1], WATCH_GRAVEL[2]], 37],
  [42.5, [222.05, 0.5, -2.66], [WATCH_GRAVEL[0], WATCH_GRAVEL[1], WATCH_GRAVEL[2]], 36],                     // o relógio: atrasado
  [43.4, [222.04, 0.45, -2.62], [WATCH_GRAVEL[0], WATCH_GRAVEL[1], WATCH_GRAVEL[2]], 35],
  [44.3, [222.02, 0.41, -2.58], [WATCH_GRAVEL[0], WATCH_GRAVEL[1], WATCH_GRAVEL[2]], 34],                    // 30 anos: os ponteiros giram
  [45.4, [222.01, 0.42, -2.6], [WATCH_GRAVEL[0], WATCH_GRAVEL[1], WATCH_GRAVEL[2]], 34],
  [46.3, [222.0, 0.5, -2.66], [WATCH_GRAVEL[0], WATCH_GRAVEL[1], WATCH_GRAVEL[2]], 35],
  [47.0, [222.5, 1.4, -3.7], [224.5, 1.2, 0.5], 42],                         // sobe olhando a linha
  [47.7, [224.5, 3.4, -5.2], [236, 4.0, 6.0], 46],                           // sobe e vira: a estação C, 1883
  [49.7, [237.0, 4.8, 2.2], [CLOCK_C[0] - 0.5, CLOCK_C[1] - 0.3, CLOCK_C[2]], 40],  // o chefe na escada, no relógio
  [51.7, [238.2, 5.5, 2.6], [CLOCK_C[0] - 0.45, CLOCK_C[1] - 0.1, CLOCK_C[2]], 36],  // volta os ponteiros
  [52.7, [241.4, 3.4, 2.3], [238.3, 1.6, 3.0], 46],                          // pente fino: desce por fora (não atravessa o chefe, a escada e a parede)
  [53.9, [240.4, 2.05, 4.6], [237.9, 1.35, 3.0], 50],
  [55.0, [241.0, 4.6, 0.6], [239.0, 5.9, 4.86], 44],                          // e sobe por fora de volta ao relógio                       // o povo na plataforma com os relógios (de costas para a estação)
  [56.0, [237.4, 4.6, 2.3], [CLOCK_C[0] - 0.3, CLOCK_C[1] + 0.25, CLOCK_C[2]], 40],  // meio-dia de novo (o sino)
  [57.9, [221.0, 3.0, -5.6], [229.0, 2.2, 0.0], 44],                         // o trem de 1883 sai (vem para a câmera)
  [59.6, [F3(59.6) - 7, 2.6, -5.4], [F3(59.6) + 2, 2.0, 0.0], 44],           // "time zones": na frente da locomotiva, olhando para ela
  [61.1, [199.5, 2.7, -6.4], [210.0, 2.6, -1.0], 42],                        // o relógio de poste na frente, o trem vindo atrás
  [62.7, [199.5, 2.8, -7.6], [190, 2.2, -4.0], 42],                          // o astrônomo e o próximo poste
  [64.3, [181.0, 2.2, -8.6], [ASTRO[0], 1.6, ASTRO[2]], 40],                 // o trem passa atrás dele
  [65.7, [173.6, 1.9, -6.6], [OLDMILK[0] + 0.4, 1.25, OLDMILK[2] - 0.35], 38], // o leiteiro, velho, com o relógio
  [67.1, [171.95, 1.6, -5.6], [OLDMILK[0] + 0.3, 1.34, OLDMILK[2] - 0.38], 38],
  [69.0, [171.85, 1.55, -5.3], [OLDMILK[0] + 0.32, 1.33, OLDMILK[2] - 0.38], 37],
];
/** pente fino v24: a MIRA trava no assunto de cada trecho (§11). [início, fim, ponto(t)]; null = mira da spline.
 *  Entre dois trechos a mira passa de um assunto ao outro (smoothstep), com o assunto ainda andando. */
const SUN_FAR: V3 = [100, 89.4, -77];   // a direção do sol vista da chaminé (longe: direção quase fixa)
export const AIM24: [number, number, ((t: number) => V3) | null][] = [
  [0.0, 5.0, () => [27.48, 1.27, 2.7]],                    // o relógio entre as mãos
  [5.6, 7.0, () => [27.45, 1.3, 2.8]],                     // os dois
  [7.6, 9.0, null],                                         // o trem de excursão
  [10.2, 13.15, () => [11, 5.78, 4.86]],                   // o relógio da estação A
  [13.85, 14.0, (t) => [xT1(t) - 1.6, 4.4, 0]],            // a chaminé
  [14.65, 15.05, () => SUN_FAR],                           // o sol no alto
  [15.65, 16.9, (t) => [xT1(t) - 3, 2.4, 0]],              // a locomotiva saindo
  [17.75, 19.0, () => [70, 5.45, 4.86]],                   // o relógio da estação B
  [19.7, 20.4, (t) => [xT1(t) - 3, 2.2, 0]],               // o trem chegando
  [21.0, 35.3, null],                                       // a viagem e o encontro (spline já validada)
  [36.0, 39.6, () => [MEET_X, 1.7, 0]],                    // o desastre na foto
  [41.2, 46.4, () => [WATCH_GRAVEL[0], WATCH_GRAVEL[1], WATCH_GRAVEL[2]]],
  [47.0, 54.3, null],
  [54.9, 56.6, () => [239.0, 6.0, 4.86]],                  // o relógio da estação C, meio-dia de novo
  [57.3, 69.0, null],
];
export const S0: [V3, V3] = [TRAVEL24[0][1], TRAVEL24[0][2]];
