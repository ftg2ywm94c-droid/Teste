import {shotAt} from '../../engine/core/clock';
import {FZ, FL, LX, VX, VH, LH, DZ, FAB, POR, type Box} from './world';
const TV = 2.3;   // altura da barra do toldo
/** loja espelhada para o lado longe */
const loja = (s: 1 | -1, z: number): Box[] => { const b = (x0: number, x1: number, y0: number, y1: number, d0: number, d1: number, n: string): Box => [x0, x1, y0, y1, Math.min(z + s * d0, z + s * d1), Math.max(z + s * d0, z + s * d1), n]; const q = s > 0 ? 'loja dele' : 'loja rival';
  return [b(-LX, -VX, 0, LH, -0.25, 0.1, q), b(VX, LX, 0, LH, -0.25, 0.1, q), b(-VX, VX, VH, LH, -0.25, 0.15, q), b(-LX, LX, 0, LH, -3, -2.85, q), b(-LX, LX, TV, 3.0, 0, DZ + 0.2, 'toldo ' + q)]; };
export const SOLIDS: Box[] = [...loja(1, FZ), ...loja(-1, FL), [-9.6, -LX, 0, 8, 0, FZ, 'vizinho'], [LX, 9.6, 0, 8, 0, FZ, 'vizinho'], [-9.6, -LX, 0, 8, FL, 18, 'vizinho'], [LX, 9.6, 0, 8, FL, 18, 'vizinho']];
const FABRICA: Box[] = [[FAB.x0, FAB.x1, 0, FAB.h, -4, 0.1, 'fábrica']];
const PORAO: Box[] = [[POR.x0 - 0.2, POR.x0, 0, POR.h, POR.z0, 4, 'parede'], [POR.x1, POR.x1 + 0.2, 0, POR.h, POR.z0, 4, 'parede'], [POR.x0, POR.x1, 0, POR.h, POR.z0 - 0.2, POR.z0 + 0.5, 'estante'], [POR.x0, POR.x1, POR.h - 0.22, POR.h, POR.z0, 4, 'teto']];
export const solidsAt = (f: number): Box[] => { const n = shotAt(f).name; return n === 'porao' ? PORAO : n === 'fabrica' || n === 'carroca' ? FABRICA : SOLIDS; };   // estrado: piso, não parede (altura conferida por `on`)
export const LOGIC_SOLIDS: Box[] = SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
