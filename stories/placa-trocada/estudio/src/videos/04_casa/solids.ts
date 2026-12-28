import {houseSolids, storeSolids} from '../02_placa/world';
import {PX, PW2, R0, R1, CAIS, type Box} from './world';
const fora = houseSolids().filter((b) => !/correio|televisor|radar/.test(b[6]));
const rio: Box[] = [[-75, PX - PW2, -2, -0.05, R0, R1, 'rio'], [PX + PW2, 108, -2, -0.05, R0, R1, 'rio']];
const novo: Box[] = [[PX - PW2 - 0.05, PX - PW2 + 0.12, 0, 0.75, R0, R1, 'guarda-corpo'], [PX + PW2 - 0.12, PX + PW2 + 0.05, 0, 0.75, R0, R1, 'guarda-corpo'],
  [2.6, 6.2, 0, 3.8, -1.2, 2.1, 'casinha'], [33.2, 36.8, 0, 3.8, -2.2, 1.1, 'casinha'], [23.7, 27.3, 0, 3.8, 32.3, 35.7, 'casinha'], [5.2, 8.8, 0, 3.8, 33.3, 36.7, 'casinha'],
  ...([[4, 30, 1.2], [9.5, 27, 1], [23, 26, 1.1], [29, 31, 1.35], [6.6, 3, 0.9], [36, 27, 1.2], [12, 38, 1.4], [21.5, 38, 1.5], [11.5, -3, 1.3]] as [number, number, number][]).map(([x, z, s]): Box => [x - 0.9 * s, x + 0.9 * s, 0, 3 * s, z - 0.8 * s, z + 0.8 * s, 'árvore'])];
export const SOLIDS: Box[] = [[22.16, 22.64, 0, 0.56, 0.44, 3.76, 'cerca viva'], [29.64, 30.36, 0, 0.72, 0.7, 3.9, 'cerca viva'], ...fora, ...storeSolids(), ...novo];
export const LOGIC_SOLIDS: Box[] = [...SOLIDS.filter((b) => b[2] < 1), ...rio.map((b): Box => [b[0], b[1], b[2], b[3], b[4], b[5], b[6]])].filter((b) => b[6] !== 'rio').concat([[-75, CAIS[0], -2, 0, R0, R1, 'rio'], [CAIS[1], PX - PW2, -2, 0, R0, R1, 'rio'], [PX + PW2, 108, -2, 0, R0, R1, 'rio']]);
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
