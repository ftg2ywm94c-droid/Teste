import {townSolids} from '../../engine/kits/downtown/townData';
import {houseSolids, storeSolids, type Box} from './world';
export const SOLIDS: Box[] = [...townSolids(), ...houseSolids(), ...storeSolids()];
export const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0 && !b[6].startsWith('far car'));
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
