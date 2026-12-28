// Mundo de "Ele vendeu a mesma casa por 12 anos": dados puros, usados pela cena, encenação e checks.
// z: casa 0 | gramado até 4,2 | calçada 4,2–5,0 | rua 5,0–8,4 | margem 8,4–9,4 | rio 9,4–20,6 | outra margem 20,6+
// A ponte é reta e aponta para a porta da casa (x = 16,5): é a virada da história.
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const PX = 16.5, PW2 = 1.55, R0 = 9.4, R1 = 20.6, SEC = (R1 - R0) / 12, AGUA = -0.85;
export const CORES = ['#c8432a', '#2f6f73', '#e0a030', '#5a3a7a', '#3f6a4a', '#d0607a', '#2a5f9a', '#8a5a32', '#e8732a', '#4a8a86', '#a8341f', '#6f8a5c'];
export const CAIS: [number, number, number, number] = [9.6, 11.0, 8.6, 12.4], BARCO: V3 = [8.42, AGUA, 11.2];
export const SEATT: V3 = [0.98, 0.98, 0], VOLT: V3 = [1.25, 1.24, 0];   // quadril e volante no caminhão
export const COMPRADORES = ['goldman', 'woman', 'rancher', 'youngwoman', 'magee', 'florista', 'man', 'shopper', 'pescador', 'oldman', 'professora', 'preacher'] as const;
