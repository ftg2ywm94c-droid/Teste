// Mundo de "Ele trabalhou 15 anos numa empresa que nunca contratou ele": dados puros (cena, encenação e checks).
// Escritório: x -9..9, parede do fundo z = -3,2, frente aberta para a câmera (z = 5,5). Casa: outro lugar, mesma origem. Prédio: rua do centro do kit, no vão x -4,1..4,1.
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const X0 = -9, X1 = 9, ZB = -3.2, ZF = 5.5, PD = 4.4;                        // paredes e pé-direito
export const PORTA: [number, number] = [-8.35, -7.05], PH = 2.45;                   // porta da rua (fundo, à esquerda)
export const MW = 1.4, MD = 0.72, MH = 0.74;                                        // mesa: largura, fundo, altura
export const MESAS: [number, number][] = [[-4.6, 1.0], [-1.5, 1.0], [1.6, 1.0], [-3.1, -1.5], [-0.1, -1.5], [2.9, -1.5]];   // 0 = a dele
export const SENTA = 0.6;                                                           // quem senta fica a 0,6 m atrás do centro da mesa
export const ARQ: V3 = [6.0, 0, -2.86], AW = 0.62, AD = 0.56, AN = 3, GAV = 4, AH = 1.72;   // arquivo: 3 módulos de 4 gavetas
export const PALCO: V3 = [4.2, 0, 0.9];                                             // onde ele é chamado para diretor
export const JAN = [-5.3, -2.6, 0.1, 2.8];                                          // janelas do fundo
export const FZ = 4.12, PRED: [number, number] = [-4.1, 4.1], ALT = 11.2;           // fachada do prédio dele
export const CMESA: V3 = [0, 0, 0.4];                                               // mesa da casa

/** cadeira: topo do assento, topo do apoio dos pés e borda da frente (relativa a quem senta; negativa = atrás das pernas) */
export const ASSENTO = {topo: 0.425, apoio: 0.255, frente: -0.04};
