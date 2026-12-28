// Luz: dia, padaria, dia, tempestade até a virada, pôr do sol no fim. Toda troca cai no quadro do corte.
import type {Tod} from '../../engine/look/look';
import {SHOT_REAL as R} from './timeline';
const Q = (t: number) => Math.round(t * 30) / 30;
export const TOD: [number, Tod][] = [[0, 'day'], [Q(R.padeira), 'indoor'], [Q(R.molduras), 'day'], [Q(R.tempestade), 'storm'], [Q(R.queda), 'golden']];
export const INTERIOR = {shots: [] as string[], centre: [0, 0] as [number, number], pool: [0, 0, 0] as [number, number, number],
  lamp: [0, 2.3, 0] as [number, number, number], lampPt: [0, 2.25, 0] as [number, number, number], cool: [0, 2.2, 0] as [number, number, number], warm: [0, 2.7, 0] as [number, number, number]};
export const MOOD = (_f: number) => 0;
