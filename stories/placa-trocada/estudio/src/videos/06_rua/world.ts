// Mundo de "Ele cobrou estacionamento por 20 anos numa rua que não era dele": dados puros (cena, encenação e checks).
// x: padaria -9,6..-4,1 | loja de chapéus -4,1..4,1 | tecidos 4,1..9,6 | jornal 9,6..14,4 | prefeitura 14,4..22,4 | carros 22,4..30,4 | rua lateral 30,4..36
// z: fachadas 4,12 | calçada 4,2..8,3 | rua 8,3..18,1. A praia é outro lugar: mesma origem, sem a cidade.
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const FZ = 4.12, LOJA: [number, number] = [-4.1, 4.1], VAO: [number, number] = [-3.7, -0.5], PREF: [number, number] = [14.4, 22.4], GUI: [number, number] = [14.95, 17.25], PORTA_P = 19.8, SUL = 8;
export const CAD: V3 = [0.3, 0, 7.55], PLACA: V3 = [-0.56, 0, 7.6];         // cadeira e placa na calçada
export const GUA: V3 = [0.3, 0, 6.35], GW = 1.15, GD = 1.0, GH = 2.15;        // guarita atrás da cadeira
export const CAN: V3 = [2.2, 0, 8.6], CANY = 0.98, CANL = 4.5;                // poste da cancela; braço ao longo de +z
export const DEGRAU = 0.3, CXT: V3 = [0.12, 0, 8.68];                       // caixote onde ele sobe para falar com o prefeito
export const TELL: V3 = [-1.35, 0.95, 2.95], TELP: V3 = [15.45, 0.86, 3.98];  // aparelhos: balcão da loja e guichê da prefeitura
export const PCAD: V3 = [0.2, 0, 5.2], PPL: V3 = [-1.14, 0, 5.3];             // cadeira e placa na praia
export const SOIS: [number, number, number, string][] = [[0.2, 4.1, 1.15, '#c8432a'], [-2.6, 2.0, 1, '#2f6f96'], [3.0, 1.6, 1, '#e0a030'], [-4.6, 4.4, 1, '#3f8a6a'], [5.0, 4.2, 1, '#c8432a'], [-0.6, -0.4, 1, '#e0a030'], [-5.6, -0.6, 1, '#c8432a'], [6.2, -0.8, 1, '#2f6f96'], [2.2, -2.4, 1, '#3f8a6a'], [-3.4, -2.8, 1, '#2f6f96'], [8.6, 2.0, 1, '#3f8a6a'], [-8.4, 2.2, 1, '#e0a030']];   // guarda-sóis: x, z, escala, cor
export const MAR_Z = -5.2;                                                    // linha média da água
