// Mundo de "Ele vendeu guarda-chuva só em dia de sol": dados puros (cena, encenação e checks).
// Rua estreita: loja dele no lado perto (fachada z = 4,12, olha para +z), rival no lado longe (fachada z = 14, olha para -z), as duas em x -2,4..2,4. Estrado de 28 cm na frente de cada uma.
// Calçadas 4,2..6,9 e 11,3..14; rua 6,9..11,3. Fábrica e porão são outros lugares, com a mesma origem.
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const FZ = 4.12, FL = 14, LX = 2.4, VX = 1.5, VH = 2.3, LH = 4.45;             // fachadas, meia largura, meio vão, altura do vão e da loja
export const DK = 0.28, DZ = 1.25, DX = 2.1;                                        // estrado: altura, profundidade, meia largura
export const CAD: V3 = [-1.0, DK, FZ + 0.72];                                       // cadeira dele no estrado
export const CAD_RY = 0.35;                                                        // cadeira virada para a rua: assento sempre atrás das pernas
export const ASSENTO = {topo: 0.425, apoio: 0.255, frente: -0.04};
export const CARRO: V3 = [-1.5, 0, 10.4];                                         // carro novo do rival
export const FAB = {x0: -5, x1: 5, h: 6.2, z: 0, agua: 1.05};
export const POR = {x0: -2.9, x1: 2.9, z0: -2.4, h: 3.5};
