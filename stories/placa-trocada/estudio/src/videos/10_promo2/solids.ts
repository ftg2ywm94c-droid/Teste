import {FZ, FL} from '../08_guardachuva/world';
import type {Box} from './world';
const RUA: Box[] = [[-40, 40, 0, 8, 0, FZ, 'prédio'], [-40, 40, 0, 8, FL, 18, 'prédio']];
export const solidsAt = (_f: number): Box[] => RUA;
export const SOLIDS: Box[] = [];
export const LOGIC_SOLIDS: Box[] = [];
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
