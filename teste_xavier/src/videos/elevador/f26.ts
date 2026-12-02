// Vídeo 26 "O 13º andar" (canal E se?, pt; Você decide, ficção; roteiros/26_elevador_13.md).
// Um mundo só (ESTILO §10/§11): o poço do elevador com a cabine que anda de verdade; no 18º andar, o hall do escritório
// (pilar com o interruptor, divisória de vidro, mesas, janelas da cidade); no "13º", o corredor de carpete vermelho
// (corre em x, com a porta do elevador na parede sul), a lâmpada piscando e a porta entreaberta no fim, com luz embaixo.
// A câmera é UMA só. As chaves ficam no referencial da cabine (y local = y do mundo − altura do piso da cabine, cy(t)):
// dentro da cabine a câmera desce junto; no corredor (cy = 0) e no hall (cy = 16,5) o referencial está parado.
// Tempos: palavras de narracao/26_narracao.mp3 (analysis/narracao/26_words.json).
export type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

export const TOTAL26 = 1830;   // 61,0 s (narração 57,0 s + 4 s do cartão final "Comenta A ou B")

/** marcos (s), das palavras do áudio */
export const E = {
  elevador: 0.24, existe: 1.9, hora: 2.66, voce: 3.9, ultimo: 4.42, predio: 5.1, entra: 5.74, aperta: 6.84, terreo: 7.32, desce: 7.98,
  n18: 8.64, n16: 9.32, n14: 10.32, para: 11.32, painel: 11.9, botao13: 12.6, nunca: 13.56, mas: 14.42, visor: 14.78, marca: 15.46,
  porta: 16.6, abre: 16.84, corredor: 17.52, carpete: 18.84, lampada: 20.34, piscando: 21.34, fim: 22.18, porta2: 23.12, luz: 24.42,
  baixo: 25.18, aperta2: 25.94, terreo2: 26.42, nada: 27.52, aperta3: 27.78, fechar: 28.52, naofecha: 29.68, interfone: 30.78,
  chia: 31.78, voz: 32.48, nome: 33.8, diz: 34.38, naodesce: 34.96, mesmo: 36.46, botao2: 37.56, acende: 38.38, alguem: 39.48,
  chamou: 40.34, porta3: 41.78, fechar3: 42.54, cinco: 43.52, segundos: 43.96, A: 44.82, B: 48.48, comenta: 51.48, parte: 53.88,
  inscreve: 54.92, decide: 56.44, fim2: 57.0,
};

// ---------------- geografia (metros; y do mundo; o "13º" no y 0) ----------------
export const FLOOR_H = 3.3;
export const Y18 = 5 * FLOOR_H;                                        // 16,5: o piso do 18º (o do escritório)
/** a cabine por dentro (referencial dela: piso em y 0); a porta da cabine fica na frente (+z) */
export const CAB = { x0: -1.0, x1: 1.0, z0: -1.35, z1: 0.9, h: 2.35 };
export const DOOR = { x0: -0.55, x1: 0.55, h: 2.1 };                      // o vão da porta (cabine e pavimento)
export const SHAFT = { x0: -1.3, x1: 1.3, z0: -1.6, z1: 1.05 };      // o poço; a parede da frente vai de z 1,05 a 1,25
export const WALL_Z = 1.25;                                            // a face da parede do lado do corredor / do hall
export const LAND_Z = 1.12;                                            // as folhas da porta do pavimento
export const PANEL = { x: 0.98, z0: 0.28, z1: 0.78, y0: 0.82, y1: 1.62 };   // a botoeira, na parede direita da cabine (virada para −x)
export const GRILLE: V3 = [0.98, 1.86, 0.53];                          // o alto-falante do interfone, em cima da botoeira
export const DISP_IN: V3 = [0, 2.13, 0.87];                            // o visor dentro da cabine, em cima da porta
export const DISP_OUT: V3 = [0, 2.42, WALL_Z];                         // o visor do lado de fora, em cima da porta do pavimento
/** os botões: duas colunas, de baixo para cima T, 1..12, 14..18 (não há 13), mais abrir/fechar e alarme embaixo */
export const FLOORS = ["T", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "14", "15", "16", "17", "18"];
export const btnPos = (label: string): V3 => {
  const i = FLOORS.indexOf(label);
  if (label === "<>") return [PANEL.x, PANEL.y0 + 0.05, PANEL.z0 + 0.14];
  if (label === "><") return [PANEL.x, PANEL.y0 + 0.05, PANEL.z1 - 0.14];
  const row = Math.floor(i / 2), col = i % 2;
  return [PANEL.x, PANEL.y0 + 0.17 + row * 0.052, col ? PANEL.z1 - 0.15 : PANEL.z0 + 0.15];
};
/** o corredor do 13º: corre em x; a porta do elevador fica no meio da parede sul (z = WALL_Z) */
export const COR = { x0: -3.0, x1: 11.0, z0: WALL_Z, z1: 3.45, h: 2.6 };
export const LAMP: V3 = [5.0, COR.h - 0.05, 2.35];                      // a única lâmpada acesa (piscando)
export const END_DOOR = { x: COR.x1, z0: 1.85, z1: 2.85, h: 2.1 };     // a porta entreaberta no fim, na parede leste
/** o hall do 18º (y local 0 = y do mundo 16,5) */
export const HALL = { x0: -5.0, x1: 5.0, z0: WALL_Z, z1: 9.5, h: 2.9 };
export const PILLAR = { x: -0.65, z: 3.25, r: 0.22 };                    // o pilar com o interruptor
export const SWITCH: V3 = [-0.65, 1.22, 3.25 - 0.22];                    // o interruptor, na face do pilar virada para o elevador
export const GLASS_Z = 5.6;                                            // a divisória de vidro do escritório

// ---------------- a cabine pelo tempo ----------------
/** andar mostrado pela cabine (número real do prédio; "13" é o andar sem nome) */
const pchip = (K: [number, number][], t: number) => {
  if (t <= K[0][0]) return K[0][1]; if (t >= K[K.length - 1][0]) return K[K.length - 1][1];
  let i = 0; while (t > K[i + 1][0]) i++;
  const d = K.map((_, k) => (k === 0 || k === K.length - 1 ? 0 : (() => { const a = (K[k][1] - K[k - 1][1]) / (K[k][0] - K[k - 1][0]), b = (K[k + 1][1] - K[k][1]) / (K[k + 1][0] - K[k][0]); return a * b <= 0 ? 0 : (2 * a * b) / (a + b); })()));
  const h = K[i + 1][0] - K[i][0], u = (t - K[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * K[i][1] + (u3 - 2 * u2 + u) * h * d[i] + (-2 * u3 + 3 * u2) * K[i + 1][1] + (u3 - u2) * h * d[i + 1];
};
/** no gancho a cabine está no 13; "onze e cinquenta" volta a fita (sobe até o 18); "ele desce" e para no 13 */
const RISE: [number, number][] = [[2.75, 13], [3.45, 18]];
const FALL: [number, number][] = [[8.0, 18], [8.45, 17.7], [9.32, 16], [10.32, 14], [11.32, 13]];
export const floorAt = (t: number) => (t < 2.75 ? 13 : t < 3.45 ? pchip(RISE, t) : t < 8.0 ? 18 : pchip(FALL, t));
export const cyAt = (t: number) => (floorAt(t) - 13) * FLOOR_H;
/** o número no visor (o andar mais perto) */
export const dispAt = (t: number) => Math.round(floorAt(t));
/** porta aberta (0 fechada, 1 aberta) da cabine e do pavimento onde ela está */
export const doorAt = (t: number) => {
  if (t < 0.3) return 0;
  if (t < 2.15) return sm((t - 0.3) / 1.3);
  if (t < 3.55) return 1 - sm((t - 2.15) / 0.55);
  if (t < 7.25) return sm((t - 3.55) / 0.55);
  if (t < 16.45) return 1 - sm((t - 7.25) / 0.6);
  if (t < 28.9) return sm((t - 16.45) / 0.65);
  if (t < 29.9) return 1 - 0.14 * Math.sin(Math.PI * c01((t - 28.9) / 0.8)) - 0.05 * Math.sin(Math.PI * c01((t - 29.45) / 0.35));   // "ela não fecha": ensaia e volta
  if (t < 41.7) return 1;
  return 1 - sm((t - 41.7) / 7.3);   // começa a fechar; fechada em 49,0 s
};
/** botão do térreo aceso; o fechar sendo apertado; o interfone chiando; a seta para baixo */
export const tLitAt = (t: number) => (t > 6.9 && t < 11.32) || t > 38.38;
export const closePressAt = (t: number) => t > 27.85 && t < 28.7;
export const intercomAt = (t: number) => (t > 30.78 && t < 36.2 ? 1 : 0);
export const arrowAt = (t: number) => (t > 2.75 && t < 3.45 ? "up" : t > 8.0 && t < 11.32 ? "down" : t > 39.5 ? "down" : null);
/** o escritório: luzes acesas (antes de você sair; a fita volta e elas acendem) */
export const officeOn = (t: number) => t > 4.15 && t < 4.45;
/** a porta do fim: entreaberta; no fim do vídeo abre mais um pouco sozinha (radianos) */
export const endDoorAt = (t: number) => -0.16 - 0.3 * sm((t - 53.4) / 3.6);
/** a lâmpada do corredor piscando (padrão fixo pelo tempo do vídeo) */
export const lampAt = (t: number) => { const k = Math.floor(t * 12); const r = Math.sin(k * 12.9898) * 43758.5453; const n = r - Math.floor(r);
  return Math.floor(t * 0.7) % 3 === 2 && n < 0.55 ? 0.08 : n < 0.12 ? 0.25 : 1; };

// ---------------- você, pelo tempo (referencial da cabine/andar: y local 0) ----------------
const P0: V3 = [-0.35, 0, -0.55], P1: V3 = [0.5, 0, 0.05], DOORW: V3 = [0.0, 0, 0.95], MID: V3 = [-0.3, 0, 2.0], SWP: V3 = [-0.6, 0, 2.72], P2: V3 = [0.3, 0, -0.8];
const along = (pts: V3[], u: number): V3 => {
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[2] - pts[i][2])), L = seg.reduce((a, b) => a + b, 0);
  let s = c01(u) * L, i = 0; while (i < seg.length - 1 && s > seg[i]) { s -= seg[i]; i++; }
  const k = seg[i] ? s / seg[i] : 0, a = pts[i], b = pts[i + 1];
  return [a[0] + (b[0] - a[0]) * k, 0, a[2] + (b[2] - a[2]) * k];
};
/** onde você está (local), se anda, a fase do passo e se a fita está voltando */
export const youAt = (t: number): { p: V3; walk: boolean; phase: number; rewind: boolean } => {
  if (t < 3.6) return { p: P0, walk: false, phase: 0, rewind: false };
  if (t < 4.15) { const u = (t - 3.6) / 0.55; return { p: along([P0, DOORW, MID, SWP], u), walk: true, phase: -u * 6, rewind: true }; }
  if (t < 4.55) return { p: SWP, walk: false, phase: 0, rewind: false };
  if (t < 6.0) { const u = sm((t - 4.55) / 1.45); return { p: along([SWP, MID, DOORW, P1], u), walk: u < 0.98, phase: (t - 4.55) * 2.2, rewind: false }; }
  if (t < 30.9) return { p: P1, walk: false, phase: 0, rewind: false };
  // o interfone chia: você recua até o fundo da cabine (de costas, sem tirar o olho do alto-falante)
  if (t < 31.8) { const u = sm((t - 30.9) / 0.9); return { p: along([P1, P2], u), walk: u < 0.98, phase: -(t - 30.9) * 1.6, rewind: false }; }
  return { p: P2, walk: false, phase: 0, rewind: false };
};
export const youHead = (t: number): V3 => { const y = youAt(t).p; return [y[0], 1.5, y[2]]; };
/** a mão vai até um ponto (local) ou fica parada */
export const reachAt = (t: number): V3 | null => {
  const on = (a: number, b: number) => t > a && t < b;
  if (on(4.2, 4.55)) return SWITCH;
  if (on(6.45, 7.15) || on(26.35, 27.2)) return btnPos("T");
  if (on(27.55, 28.75)) return btnPos("><");
  return null;
};

// ---------------- a câmera (referencial da cabine; camAt soma cy(t) em y) ----------------
const T = btnPos("T"), CL = btnPos("><");
const PANEL_C: V3 = [PANEL.x, 1.2, (PANEL.z0 + PANEL.z1) / 2];
const DOOR_FAR: V3 = [END_DOOR.x - 0.02, 1.05, 2.35], DOOR_BOT: V3 = [END_DOOR.x - 0.02, 0.06, 2.4];
const CAB_DOORS: V3 = [0, 1.1, 1.15], FRAME0: V3 = [0, 1.35, 1.25];
/** um quadro velho na parede sul, entre o elevador e a porta 6 (a câmera passa por ele quando vira) */
export const PAINTING: V3 = [3.4, 1.55, WALL_Z];
/** a placa do andar na parede em frente ao elevador */
export const PLAQUE: V3 = [0.0, 1.6, 3.45];
/** o armário de incêndio na parede sul, entre o elevador e o quadro */
export const CABINET: V3 = [1.85, 1.3, WALL_Z];
export const TRAVEL26: [number, V3, V3, number][] = [
  [0.0, [1.3, 0.3, 3.3], FRAME0, 62],                    // rente ao carpete, de frente para a porta do elevador (= último quadro)
  [1.0, [0.9, 0.7, 3.1], [0.0, 1.25, 0.8], 56],
  [1.9, [-0.1, 1.2, 2.6], [-0.35, 1.5, -0.55], 50],      // a porta abre: você lá dentro
  [2.25, [0.5, 1.52, 0.4], [-0.35, 1.5, -0.55], 56],     // entra na cabine pelo seu lado direito
  [2.85, [0.6, 1.6, -0.7], [-1.0, 1.5, 0.33], 58],       // a fita volta: gira por você e pelo aviso na parede...
  [3.2, [0.7, 1.62, -1.05], [-0.5, 1.8, 0.6], 58],       // ...pelo visor (13 → 18)...
  [3.55, [0.72, 1.62, -1.12], [-0.1, 1.5, 1.8], 58],     // ...até a porta: abre no 18
  [4.4, [0.72, 1.62, -1.12], [-0.6, 1.3, 2.9], 56],      // você no interruptor do pilar
  [6.0, [0.45, 1.62, -1.15], [0.5, 1.45, 0.05], 58],                 // você entra
  [6.9, [0.0, 1.62, -1.15], [0.75, 1.15, 0.3], 56],      // aperta o térreo
  [7.9, [-0.35, 1.6, -1.15], [0.3, 1.65, 0.45], 60],     // desce: você e o visor (18, 16, 14...)
  [11.2, [-0.45, 1.6, -1.0], [0.3, 1.68, 0.45], 58],      // ...e para
  [12.25, [-0.5, 1.45, 0.5], PANEL_C, 40],              // a botoeira: 12 e 14, sem 13
  [13.9, [-0.15, 1.42, 0.5], [PANEL.x, 1.42, 0.53], 40],
  [14.7, [-0.55, 1.55, -0.85], [0, 1.9, 0.87], 54],      // o visor marca 13
  [16.4, [-0.4, 1.5, -0.7], [0.0, 1.3, 2.5], 54],        // a porta abre
  [17.4, [-0.05, 1.4, 0.7], PLAQUE, 50],                 // sai: a placa "13º ANDAR" em frente ao elevador...
  [18.4, [0.4, 1.25, 2.2], [8.0, 1.0, 2.35], 46],        // ...que aponta o corredor
  [19.5, [2.0, 0.9, 2.3], [5.0, 0.0, 2.35], 46],         // o carpete vermelho
  [20.6, [3.0, 1.05, 2.3], LAMP, 46],                    // a lâmpada piscando
  [21.9, [3.6, 1.0, 2.35], DOOR_FAR, 44],                // a porta entreaberta no fim
  [23.3, [4.3, 0.8, 2.35], DOOR_FAR, 42],
  [24.4, [4.6, 0.32, 2.4], DOOR_BOT, 38],                // abaixa: a luz saindo por baixo
  [25.2, [4.4, 0.42, 2.4], DOOR_BOT, 38],
  [25.8, [2.6, 1.1, 2.95], PAINTING, 46],                // volta pelo quadro da parede...
  [26.35, [0.3, 1.45, 2.9], [0.5, 1.45, 0.05], 48],                  // ...para você
  [26.9, [-0.35, 1.5, 0.75], [0.65, 1.3, -0.05], 56],    // aperta o térreo de novo: nada
  [28.0, [-0.4, 1.5, 0.7], [0.75, 1.2, 0.45], 52],       // aperta para fechar
  [29.2, [-0.3, 1.5, -0.6], [0.0, 1.25, 1.6], 54],       // a porta ensaia e não fecha (vista de dentro)
  [30.6, [-0.3, 1.6, 0.45], GRILLE, 48],                 // o interfone
  [33.5, [0.15, 1.75, 0.6], GRILLE, 44],
  [36.2, [0.0, 1.6, 0.6], T, 44],                        // o térreo acende sozinho
  [38.4, [0.2, 1.45, 0.65], T, 42],
  [39.8, [0.25, 1.55, 2.4], DISP_OUT, 46],               // a seta para baixo: alguém chamou
  [41.4, [0.3, 1.45, 2.85], [0.3, 1.45, -0.8], 46],                 // a porta começa a fechar
  [43.9, [0.35, 1.4, 2.95], [0.3, 1.45, -0.8], 46],
  [44.5, [0.8, 1.4, 3.0], CABINET, 54],                  // vira pelo armário de incêndio...                // vira pelo quadro...
  [45.3, [1.0, 1.35, 2.7], DOOR_FAR, 44],                // A: o corredor e aquela porta
  [47.3, [1.6, 1.3, 2.9], DOOR_FAR, 42],
  [48.1, [1.5, 1.35, 3.1], CABINET, 54],                // vira pelo quadro na parede...
  [48.8, [1.2, 1.35, 3.2], [0, 1.7, 1.25], 56],          // B: o visor e o térreo
  [51.0, [1.25, 1.2, 3.2], FRAME0, 58],
  [52.3, [1.6, 1.1, 3.05], CABINET, 56],
  [53.6, [2.0, 1.0, 2.8], DOOR_FAR, 50],                 // a porta do fim abre mais um pouco sozinha
  [57.2, [2.5, 0.6, 2.7], DOOR_FAR, 46],
  [58.9, [2.0, 0.5, 2.9], PAINTING, 54],
  [61.0, [1.3, 0.3, 3.3], FRAME0, 62],                   // volta ao quadro 0 (loop)
];
export const ZOOM_OUT26 = 1.0;
/** a mira trava em você enquanto anda no hall (o resto segue a mira das chaves) */
export const AIM26: [number, number, ((t: number) => V3) | null][] = [[0, 3.55, null], [4.0, 5.85, youHead], [6.3, 61.5, null]];
/** trancos da câmera: a cabine sai e para */
export const KICKS26 = [8.0, 11.32];
