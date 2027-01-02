// Mundo do promo das skills (30 s): quarto vivo (gancho, problema, solução, chamada) e quatro cenas-relâmpago. Dados puros.
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const QX = 4.6, QZ = -2.4, QH = 4.2;                     // quarto: meia largura, parede do fundo, altura
export const TEL = {p: [0.68, 0, 0.5] as V3, w: 0.68, h: 1.28, e: 0.07};   // celular gigante apoiado no chão
export const JAN = {p: [0.1, 0, -1.2] as V3, w: 2.3, h: 2.2, y0: 0.16};    // janela de chat gigante
export const BOCA: V3 = [0.1, 1.2, -1.14];                      // centro do portal da janela
export const ASSENTO = {topo: 0.425, apoio: 0.255, frente: -0.04};
export const CAD_RY = 0;
export const PC_P: V3 = [-0.86, 0, -0.45], PR_P: V3 = [0.89, 0, -0.25];
