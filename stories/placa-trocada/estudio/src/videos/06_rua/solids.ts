import {shotAt} from '../../engine/core/clock';
import {LOJA, VAO, PREF, GUI, FZ, GUA, GW, GD, GH, PORTA_P, SOIS, type Box} from './world';
import {SHOT_REAL as R} from './timeline'; import {T} from '../../engine/core/clock';
const [g0, g1] = GUI, zf = FZ - 0.25;
export const SOLIDS: Box[] = [[LOJA[0], VAO[0], 0, 3.1, zf, FZ, 'loja'], [VAO[1], LOJA[1], 0, 3.1, zf, FZ + 0.1, 'loja'], [LOJA[0], LOJA[1], 3.1, 7.6, -1.6, FZ + 0.15, 'sobrado'], [LOJA[0], LOJA[1], 0, 3.1, -1.6, -1.4, 'fundo da loja'], [-1.8, 1.65, 0, 0.95, 2.5, 3.35, 'balcão'],
  [-9.6, -4.1, 0, 8, -2, FZ, 'padaria'], [4.1, 9.6, 0, 8, -2, FZ, 'tecidos'], [9.6, 14.4, 0, 11, -2, FZ, 'jornal'], [PREF[0], g0, 0, 6, -2, FZ, 'prefeitura'], [g1, PREF[1], 0, 6, -2, FZ, 'prefeitura'], [g0, g1, 0, 0.8, zf, FZ + 0.1, 'guichê'], [g0, g1, 2.5, 6, -2, FZ, 'prefeitura'], [g0, g1, 0, 2.6, 1.4, 1.5, 'fundo da prefeitura'],
  ...[-1.95, -1.05, 1.05, 1.95].map((d): Box => [PORTA_P + d - 0.22, PORTA_P + d + 0.22, 0, 4.2, FZ + 0.27, FZ + 0.73, 'coluna'])];
const COM_GUARITA: Box[] = [...SOLIDS, [GUA[0] - GW / 2, GUA[0] + GW / 2, 0, GH, GUA[2] - GD / 2, GUA[2] + GD / 2, 'guarita']];
export const PRAIA: Box[] = SOIS.map(([x, z, k]): Box => [x - 0.04, x + 0.04, 0, 1.85 * k, z - 0.04, z + 0.04, 'guarda-sol']);
export const solidsAt = (f: number): Box[] => (['praia', 'placa'].includes(shotAt(f).name) ? PRAIA : f / 30 >= Math.min(R.prefeito, T('guarita', 'guarita.')) ? COM_GUARITA : SOLIDS);
export const LOGIC_SOLIDS: Box[] = SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
