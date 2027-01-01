import {shotAt} from '../../engine/core/clock';
import {X0, X1, ZB, PD, PORTA, PH, MESAS, MW, MD, MH, ARQ, AW, AD, AN, AH, FZ, PRED, ALT, CMESA, type Box} from './world';
export const SOLIDS: Box[] = [[X0, PORTA[0], 0, PD, ZB - 0.2, ZB, 'parede'], [PORTA[1], X1, 0, PD, ZB - 0.2, ZB, 'parede'], [PORTA[0], PORTA[1], PH, PD, ZB - 0.2, ZB, 'parede'], [X0 - 0.2, X0, 0, PD, ZB, 5.5, 'parede'], [X1, X1 + 0.2, 0, PD, ZB, 5.5, 'parede'],
  ...MESAS.map(([x, z]): Box => [x - MW / 2, x + MW / 2, 0, MH, z - MD / 2, z + MD / 2, 'mesa']), [ARQ[0] - AW / 2, ARQ[0] + (AN - 0.5) * AW, 0, AH, ARQ[2] - AD / 2, ARQ[2] + AD / 2, 'arquivo']];
const RUA: Box[] = [[PRED[0], PRED[1], 0, ALT, -2, FZ, 'prédio'], [-9.6, -4.1, 0, 8, -2, FZ, 'vizinho'], [4.1, 9.6, 0, 8, -2, FZ, 'vizinho']];
const CASA: Box[] = [[-3, 3, 0, 3.6, -2.2, -2, 'parede'], [-3.2, -3, 0, 3.6, -2, 4, 'parede'], [3, 3.2, 0, 3.6, -2, 4, 'parede'], [CMESA[0] - 0.75, CMESA[0] + 0.75, 0, 0.74, CMESA[2] - 0.4, CMESA[2] + 0.4, 'mesa da casa']];
export const solidsAt = (f: number): Box[] => { const n = shotAt(f).name; return n === 'casa' ? CASA : n === 'predio' ? RUA : SOLIDS; };
export const LOGIC_SOLIDS: Box[] = SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [{key: 'chuva', kind: 'LOGIC', why: 'na chuva a mesa dele ainda não existe (cai em "ganhou uma mesa"); só a cadeira está ali'}];
