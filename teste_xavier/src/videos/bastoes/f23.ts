// Vídeo 23 "O graveto que ninguém conseguia falsificar" (ficção baseada em fatos reais; roteiros/23_bastoes.md).
// Um mundo só e uma câmera só (ESTILO §10/§11): o moinho fora do muro -> o portão de Londres -> o salão do Tesouro
// (mesa xadrez) -> a rampa -> o porão das fornalhas -> o duto embaixo do piso -> a Câmara dos Lordes -> o telhado ->
// o Tâmisa à noite, com o palácio em chamas. Tempos: palavras do N3.mp3 (analysis/narracao/23_words.json).
type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

/** terreno HD v2 (terrain.ts) */
export const TERRAIN_HD2 = true;
export const TOTAL23 = 2046;   // 68,2 s (narração 67,2 s)

export const E = {
  moedas: 1.9, dez: 3.16, entregou: 4.64, pau: 5.66, assim: 6.86, corte: 7.74, racha: 9.88, rachado: 11.04, metade: 13.2, rei: 14.4,
  meses: 15.54, voltou: 16.7, aqui: 17.38, treze: 17.98, faltam: 19.12, novos: 20.02, moleira: 22.58, tirou: 24.06, avental: 25.18,
  tesouro: 25.78, juntou: 27.92, encaixou: 29.12, dez2: 31.34, outros: 34.2, madeira: 36.42, ninguem: 38.86, seiscentos: 41.32,
  y1826: 45.28, carrocas: 48.3, y1834: 50.3, queimar: 52.68, fornalhas: 53.62, dutos: 56.04, noite: 58.38, parlamento: 59.72,
  sistema: 61.52, voce: 65.22,
};

// ---------------- geografia (metros) ----------------
export const MILL = { x0: -5.5, x1: 1.5, z0: 2, z1: 8, h: 4.2 };          // o moinho (porta na frente, z0), roda d'água a leste
export const MEET: V3 = [-1.2, 0, 0.4];                                   // onde a moleira paga o cobrador
export const MOL: V3 = [-0.55, 0, 0.55], COB: V3 = [-1.85, 0, 0.3];       // moleira e cobrador
export const STICK: V3 = [-1.2, 1.25, 0.15];                              // o bastão em pé entre os dois (cabe no quadro vertical)
export const ROAD_Z = -0.6;                                               // a estrada ao longo de x (oeste: o campo; leste: Londres)
export const WALL_X = 5;                                                  // o muro de Londres, com o portão em z -1,6..1,6
export const HALL = { x0: 7, x1: 19, z0: -6, z1: 6, h: 7 };               // o salão do Tesouro
export const TABLE: V3 = [10.2, 0, 0];                                    // a mesa xadrez
export const CLERK: V3 = [11.4, 0, 0.1];                                  // o escrivão atrás da mesa
export const LORDS = { x0: 21, x1: 34, z0: -5, z1: 5, h: 8 };             // a Câmara dos Lordes (por cima do porão)
export const CELLAR_Y = -3.6;                                             // o piso do porão
export const FURN: V3[] = [[33.0, CELLAR_Y, -2.2], [33.0, CELLAR_Y, 2.2]]; // as duas fornalhas, na parede leste do porão
export const DUCT = { y0: -0.75, y1: -0.15, z: -2.2 };                    // o duto sob o piso: sai da fornalha 1 para oeste
export const GRATE: V3 = [25.5, 0, -2.2];                                 // a grade do piso, onde o fogo aparece na Câmara
export const RIVER = { z0: -14, z1: -90 };                                // o Tâmisa ao sul do palácio
export const FLOAT: V3 = [21.5, -0.25, -24];                              // o bastão queimado boiando

// ---------------- o que acontece com os objetos ----------------
/** quantos cortes já foram feitos no bastão (0..10), um por moeda */
export const notchesAt = (t: number) => Math.floor(10 * c01((t - (E.corte + 0.15)) / 1.6) + 1e-6);
/** a racha: 0 inteiro .. 1 rachado até o fim (a faca corre de ponta a ponta) */
export const splitAt = (t: number) => sm((t - (E.rachado - 0.3)) / 1.7);
/** as metades se afastando (m), depois de rachar */
export const apartAt = (t: number) => sm((t - (E.metade - 0.2)) / 0.9);
/** os 3 cortes falsos na metade do cobrador (aparecem enquanto ele está longe, "meses depois") */
export const FAKE_ON = 16.0;
/** as moedas: quantas já caíram na mão do cobrador */
export const coinsAt = (t: number) => Math.floor(10 * c01((t - 1.0) / 2.6) + 1e-6);
/** o cobrador: x ao longo da estrada (vai embora para oeste e volta, "meses depois") */
export const cobX = (t: number) => {
  if (t < 14.9) return COB[0];
  if (t < 15.9) return COB[0] - 5.0 * sm((t - 14.9) / 1.0);
  if (t < 16.3) return COB[0] - 5.0;
  return COB[0] - 5.0 + 5.0 * sm((t - 16.3) / 1.1);
};
/** estação do ano das árvores: 0 verão .. 1 outono (meses depois) */
export const autumnAt = (t: number) => sm((t - 15.4) / 1.4);
/** a caminhada até o Tesouro: 0 na porta do moinho .. 1 na mesa */
export const walkAt = (t: number) => sm((t - 24.4) / 3.9);
/** as duas metades encaixando na mesa: 0 separadas .. 1 juntas */
export const fitAt = (t: number) => sm((t - 28.95) / 0.5);
/** os anos passando no salão (prateleiras enchendo, teia, poeira): 0 .. 1 */
export const agesAt = (t: number) => sm((t - E.seiscentos) / 3.6);
/** a carroça descendo a rampa: avanço 0..1 */
export const cartAt = (t: number) => sm((t - (E.y1826 + 1.0)) / 4.4);
/** a pá: 0..1 por golpe (dois golpes entre "queimar" e "Lordes") */
export const shovelAt = (t: number) => { const a = (t - (E.queimar - 0.5)) / 1.6; return a < 0 || a > 2 ? 0 : Math.sin(Math.PI * (a % 1)); };
/** a força do fogo: fornalha, duto, Câmara, telhado (0..1 cada) */
export const fireAt = (t: number) => ({
  furnace: c01((t - (E.fornalhas - 1.2)) / 1.0),
  duct: sm((t - (E.dutos - 0.2)) / 1.6),
  floor: sm((t - 57.6) / 1.4),
  hall: sm((t - (E.noite - 0.2)) / 2.4),   // o painel começa a pegar em "naquela noite"
  roof: sm((t - 59.8) / 2.2),
});

/** hora/ambiente: 0 manhã .. 1 tarde dourada .. 2 noite (o porão e a Câmara são escuros por dentro, com fogo) */
export const tod23 = (t: number) => {
  if (t < 41.3) return 0;
  if (t < 45.3) return sm((t - 41.3) / 4.0);                   // os anos passam: luz de fim de tarde no salão
  if (t < 58.4) return 1 + 0.7 * sm((t - 45.3) / 5.0);
  return 2;                                                   // a noite do incêndio
};

// ---------------- câmera contínua (t, posição, mira, fov) ----------------
export const ZOOM_OUT23 = 1.22;   // 1 = v23 original (mais fechado); 1.22 = v23b, pedido "tire um pouco do zoom"
export const S0: [V3, V3] = [[-1.36, 1.13, -0.28], [-1.4, 1.03, 0.18]];   // as mãos: as moedas caindo
export const TRAVEL23: [number, V3, V3, number][] = [
  [0.0, S0[0], S0[1], 36],                                       // as moedas caem uma a uma na mão do cobrador
  [3.4, [-1.3, 1.2, -0.45], [-1.38, 1.06, 0.18], 38],
  [5.2, [-1.2, 1.45, -2.4], [-1.2, 1.25, 0.3], 40],              // abre: os dois na porta do moinho, ele mostra o bastão
  [6.9, [-1.2, 1.38, -1.5], [-1.2, 1.25, 0.15], 34],
  [8.4, [-1.16, 1.3, -0.78], [-1.2, 1.25, 0.15], 30],            // os cortes, um por moeda
  [11.0, [-1.24, 1.28, -0.72], [-1.2, 1.24, 0.15], 28],          // a faca racha de cima a baixo
  [13.2, [-1.2, 1.42, -1.45], [-1.2, 1.2, 0.2], 36],             // uma metade para cada um
  [14.8, [-1.9, 1.6, -2.4], [-2.6, 1.1, 0.3], 38],               // segue o cobrador indo embora pela estrada
  [16.3, [-4.0, 1.9, -4.6], [-6.4, 1.1, -0.4], 40],              // as árvores ficam douradas; ele volta
  [17.6, [-2.4, 1.6, -2.2], [-1.7, 1.25, 0.2], 36],              // "Aqui diz treze moedas"
  [19.4, [-1.58, 1.36, -1.25], [-1.62, 1.3, 0.1], 34],   // v23c: menos colado no bastão            // close da metade dele: 13 cortes
  [21.6, [-1.6, 1.42, -1.15], [-1.6, 1.36, 0.1], 32],           // os 3 novos, de madeira mais clara
  [23.4, [-0.9, 1.3, -1.3], [-0.72, 0.9, 0.5], 34],              // a mão dela vai ao avental
  [24.6, [-0.95, 1.4, -1.75], [-0.82, 1.1, 0.3], 34],   // v23c: um pouco atrás (cabeça dela na lente)           // a outra metade sai do avental
  [25.8, [-2.2, 1.9, -2.8], [1.5, 1.2, -0.3], 40],               // vão os dois para o portão de Londres; a câmera atrás
  [27.0, [1.2, 2.0, -1.9], [6.5, 1.3, 0.0], 40],
  [27.9, [6.6, 1.8, -0.9], [10.1, 1.1, 0.5], 38],                // passa o portão e a porta do salão
  [28.8, [9.95, 1.45, -0.7], [10.2, 1.2, 0.45], 36],
  [29.6, [10.2, 1.45, -1.2], [10.33, 1.3, 0.45], 36],   // v23c: o encaixe visto com o escrivão e as mãos (antes 10 s colado no bastão)           // o escrivão segura as duas metades em pé
  [30.4, [10.24, 1.4, -1.1], [10.33, 1.3, 0.45], 34],          // a rachadura encaixa
  [33.4, [10.7, 1.32, -0.98], [10.33, 1.22, 0.45], 32],   // v23c: gira devagar em volta do escrivão         // os 10 cortes atravessam as duas metades
  [35.9, [9.95, 1.45, -0.98], [10.33, 1.36, 0.45], 30],          // os 3 param no meio
  [38.6, [10.25, 1.4, -1.15], [10.33, 1.28, 0.45], 32],           // desce ao longo da racha
  [41.3, [10.2, 1.8, -1.8], [10.2, 1.2, 0.2], 34],               // sobe da mesa...
  [43.6, [9.0, 4.2, -3.8], [14.5, 2.6, 5.4], 44],                // ...e revela as prateleiras cheias (600 anos)
  [45.6, [10.8, 2.6, -2.4], [12.6, 0.6, 0.0], 42],               // 1826: o funcionário de cartola e a carroça
  [47.0, [11.6, 2.6, -2.3], [14.2, -0.3, 0.0], 40],   // v23c: mais alto e atrás (a cabeça do funcionário passava na lente)
  [48.5, [15.4, 0.4, -0.9], [20.0, -3.0, 0.0], 42],              // segue a carroça rampa abaixo
  [50.0, [21.0, -1.9, -1.5], [26.5, -3.0, 0.2], 42],   // v23c: longe do funcionário             // o porão das fornalhas
  [51.4, [24.2, -1.8, -2.2], [29.6, -2.9, -1.2], 40],   // v23c: afastado do funcionário
  [53.2, [28.6, -2.1, -0.4], [33.0, -2.9, -2.2], 38],            // a pá com os bastões entrando no fogo
  [55.4, [31.2, -2.75, -2.0], [33.2, -2.95, -2.2], 34],          // a boca da fornalha
  [56.0, [32.05, -2.35, -2.2], [33.0, -1.6, -2.2], 42],          // v23d: sobe na frente da fornalha, olhando o fogo subir pela chaminé aberta
  [56.5, [32.8, -1.7, -2.2], [32.9, -0.4, -2.2], 42],            // entra na chaminé (lado aberto) e sobe com as chamas
  [56.9, [32.85, -0.85, -2.2], [32.3, -0.45, -2.2], 42],
  [57.3, [32.3, -0.45, -2.2], [26.0, -0.45, -2.2], 44],          // o duto embaixo do piso, o fogo correndo à frente
  [57.95, [27.4, -0.45, -2.2], [24.6, -0.35, -2.2], 44],         // v23c: segue o fogo no duto (antes olhava o teto de tábuas)
  [58.3, [25.9, -0.45, -2.35], [25.5, 0.6, -2.2], 44],           // a grade vista de dentro do duto, o fogo subindo por ela
  [58.85, [25.5, 1.3, -2.2], [25.3, 0.9, -3.8], 44]   /* v23d: sai reto pela abertura da grade, acima dos bancos */,           // sai pela grade e recua: o fogo da grade na frente, o painel pegando fogo atrás (corredor entre os bancos)
  [59.4, [26.2, 1.7, -0.6], [23.6, 1.6, -4.0], 44],              // a Câmara pegando fogo (as chamas no painel)
  [60.6, [26.6, 6.4, 0.6], [27.0, 9.0, -1.0], 50],               // sobe com as chamas até o telhado
  [61.4, [27.4, 10.5, -5.5], [26.2, 7.0, -1.5], 48],             // v23c: olha de volta para o telhado em chamas (antes 1 s de céu vazio)
  [62.2, [28.0, 15.0, -14.0], [24.0, 6.0, 0.0], 46],             // sai pelo céu e vira: o palácio em chamas
  [64.6, [23.0, 6.5, -32.0], [20.0, 6.0, -4.0], 40],             // visto do Tâmisa
  [66.4, [21.9, 0.95, -26.6], [21.4, 0.2, -21.0], 46],            // desce até o bastão queimado boiando, o palácio atrás
  [68.2, [21.7, 0.62, -25.7], [21.5, -0.05, -22.0], 44],          // e chega bem perto (o loop corta para o quadro 0)
];
