// Mundo do promo 2 (formato da referência: um personagem comanda o mundo). Um lugar só: a rua do kit, olhada no comprimento (câmera em +x). Dados puros.
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const H0: V3 = [0.6, 0, 9.75];          // ele, na abertura e na chamada (mesmo ponto: o fim emenda no começo)
export const H1: V3 = [0.2, 0, 9.98];         // ao lado, para mostrar o carro
export const H2: V3 = [0.4, 0, 9.2];           // no meio, com o mundo cinza
export const H3: V3 = [1.1, 0, 9.2];           // diante da janela de chat; troca de personagem
export const CARRO_X = -3.4, CARRO_Z = 8.5;    // onde o carro congela
export const VAGA: V3 = [-5.4, 0, 8.25];       // onde ele volta inteiro
export const CHAT_O: V3 = [-0.3, 0, 9.2];      // origem da janela de chat (peça do promo 1, girada para a câmera)
export const PC_P: V3 = [-0.5, 0, 8.3], PR_P: V3 = [-0.4, 0, 10.12], CI_P: V3 = [-0.4, 0, 8.3];
/** ponto do referencial do chat (frente = +z) para o mundo (frente = +x) */
export const noChat = (p: V3): V3 => [CHAT_O[0] + p[2], p[1], CHAT_O[2] - p[0]];
export const ASSENTO = {topo: 0.425, apoio: 0.255, frente: -0.04};
export const CAD_RY = Math.PI / 2;   // banco do carro: virado para a câmera
