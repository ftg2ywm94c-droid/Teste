// Luz: dia na rua; `nub` (encenação) leva o sol até a tempestade sem corte. Porão com lâmpada.
import type {Tod} from '../../engine/look/look';
import {SHOT_REAL as R} from './timeline';
const Q = (t: number) => Math.round(t * 30) / 30;
export const TOD: [number, Tod][] = [[0, 'day'], [Q(R.porao), 'workshop'], [Q(R.fim), 'day']];
export const INTERIOR = {shots: ['porao'] as string[], centre: [0, 1] as [number, number], pool: [0, 0, 0.4] as [number, number, number],
  lamp: [0, 3.15, 1.9] as [number, number, number], lampPt: [0, 2.9, 1.2] as [number, number, number], cool: [-2.2, 2.8, -1.4] as [number, number, number], warm: [0, 2.7, 0.7] as [number, number, number]};
export const MOOD = (_f: number) => 0;
