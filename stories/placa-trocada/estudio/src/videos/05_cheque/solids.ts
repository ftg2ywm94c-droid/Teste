import {shotAt} from '../../engine/core/clock';
import {storeSolids} from '../02_placa/world';
import {REST, VAO, FZ, MUR, LOJA, BANCO, PORTA_B, MESA, PAR, type Box} from './world';
export const SOLIDS: Box[] = [...storeSolids()];
export const RUA_SOLIDS: Box[] = [[REST[0], VAO[0], 0, PAR, -5.5, FZ, 'parede'], [VAO[1], REST[1], 0, PAR, FZ - 0.25, FZ, 'frente'], [REST[1] - 0.12, REST[1], 0, PAR, -5.5, FZ, 'parede'], [-3.6, 3.9, 0, PAR, -5.6, -5.4, 'fundo'],
  [MESA[0] - 0.6, MESA[0] + 0.6, 0, 0.56, MESA[2] - 0.6, MESA[2] + 0.6, 'mesa'], [4.1, 9.6, 0, 8, -2, FZ, 'alfaiate'], [MUR[0], MUR[1], 0, 6, -2, FZ, 'parede dos gatos'], [LOJA[0], LOJA[1], 0, 5, FZ - 0.2, FZ, 'vitrine'], [BANCO[0], BANCO[1], 0, 6, -14, FZ, 'banco'],
  ...[-2.9, -1.35, 1.35, 2.9].map((d): Box => [PORTA_B + d - 0.24, PORTA_B + d + 0.24, 0, 4.2, FZ + 0.25, FZ + 0.75, 'coluna']), [-9.6, -4.1, 0, 8, -2, FZ, 'padaria']];
/** padaria (interior) e rua usam o mesmo lugar do mundo: cada quadro vê só os sólidos do seu cenário */
export const solidsAt = (f: number): Box[] => (['padeira', 'talao', 'fim'].includes(shotAt(f).name) ? SOLIDS : RUA_SOLIDS);
export const LOGIC_SOLIDS: Box[] = SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
