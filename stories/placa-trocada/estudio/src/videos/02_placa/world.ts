// Mundo de "Ele trocou a placa do carro": dados puros (sem three/React), usados pela cena, pela encenação e pelos checks.
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const P_ELE = 'ESP3RTO', P_VIZ = 'V1Z1NHO';
export const RED = '#b23c28', TEAL = '#2f7f86';
/** garagens (centro x), portas (centro x), fachadas em z = 0; fundo z = -5.8 */
export const GAR = {ele: 20.3, viz: 24.5}, DOOR = {ele: 16.5, viz: 28.3}, GW = 1.5, GH = 2.35, HZ = -5.8, DW = 0.5, DH = 2.0;
export const CAR_ELE: V3 = [20.3, 0, 2.5], CAR_VIZ: V3 = [24.5, 0, -2.7], NOSE = 2.24;   // carro com o nariz para a rua (ry = -PI/2)
export const BOX_ELE: V3 = [21.3, 0, 7.6], BOX_VIZ: V3 = [23.4, 0, 7.6];
export const TV: V3 = [26.5, 0, 0.5], TVY = 1.13;             // televisor sobre a mesinha
export const CCTV: V3 = [25.75, 2.12, -3.6];                    // câmera no fundo da garagem
export const RADARS = [-13.2, -1.7, 9.5], RADAR_T = [16.92, 18.27, 19.59], RADAR_Z = 7.75;
export const PILE: V3 = [16.85, 0, 1.4];
export const LANE = 11.7;
export function houseSolids(): Box[] {
  const o: Box[] = [];
  for (const [a, b, g, d] of [[14.6, 22.35, GAR.ele, DOOR.ele], [22.45, 30.2, GAR.viz, DOOR.viz]]) {
    const gl = g < d; const hx0 = gl ? g + GW + 0.35 : a, hx1 = gl ? b : g - GW - 0.35;
    o.push([hx0, d - DW, 0, 3.0, HZ, 0, 'casa'], [d + DW, hx1, 0, 3.0, HZ, 0, 'casa'], [d - DW, d + DW, 0, 3.0, HZ, -2.4, 'casa fundo'], [d - DW, d + DW, DH, 3.0, -2.4, 0, 'casa verga']);
    o.push([g - GW - 0.35, g - GW, 0, 3.0, HZ, 0, 'garagem parede'], [g + GW, g + GW + 0.35, 0, 3.0, HZ, 0, 'garagem parede'], [g - GW, g + GW, 0, 3.0, HZ, HZ + 0.15, 'garagem fundo'], [g - GW, g + GW, GH, 3.0, HZ, 0, 'garagem teto']);
    o.push([a - 0.25, b + 0.25 > 22.4 && b < 23 ? 22.4 : b + 0.25, 3.0, 4.9, HZ - 0.2, 0.45, 'telhado']);
  }
  for (const m of [BOX_ELE, BOX_VIZ]) o.push([m[0] - 0.22, m[0] + 0.22, 0, 1.35, m[2] - 0.3, m[2] + 0.3, 'caixa de correio']);
  o.push([TV[0] - 0.5, TV[0] + 0.5, 0, 1.65, TV[2] - 0.32, TV[2] + 0.32, 'televisor']);
  RADARS.forEach((x) => o.push([x - 0.1, x + 0.1, 0, 3.2, RADAR_Z - 0.1, RADAR_Z + 0.1, 'radar poste'], [x - 0.76, x + 0.76, 2.0, 3.35, RADAR_Z - 0.3, RADAR_Z + 0.4, 'radar']));
  return o;
}
export const storeSolids = (): Box[] => [
  [-4.1, -3.95, 0, 3.6, -14, 4.1, 'parede'], [3.95, 4.1, 0, 3.6, -14, 4.1, 'parede'], [-4, 4, 0, 3.6, -14.1, -13.9, 'parede'],
  [-4, -1.2, 0, 3.6, 3.93, 4.25, 'frente'], [1.2, 4, 0, 3.6, 3.93, 4.25, 'frente'], [-1.2, 1.2, 2.6, 4.6, 3.93, 4.25, 'frente'], [-4, 4, 3.4, 4.8, -14, 4.2, 'teto'],
  [-3.26, -1.54, 0, 1.05, 1.18, 2.02, 'balcao'], [-2.4, -2.0, 0, 0.5, -1.6, -1.2, 'latas'], [2.0, 2.4, 0, 0.5, -1.6, -1.2, 'latas'],
  [-1.9, -1.1, 0, 2.2, -12.1, -2.1, 'gondola'], [1.1, 1.9, 0, 2.2, -12.1, -2.1, 'gondola'], [3.3, 3.9, 0, 0.7, 3.25, 3.85, 'barril']];
