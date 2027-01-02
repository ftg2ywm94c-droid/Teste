// Luz: dia no quarto; noite só na rua escura; tochas na armadura. Toda troca cai no quadro do corte.
import type {Tod} from '../../engine/look/look';
import {SHOT_REAL as R, SHOT_START as S} from './timeline';
const Q = (t: number) => Math.round(t * 30) / 30;
export const TOD: [number, Tod][] = [[0, 'day'], [Q(R.armadura), 'workshop'], [Q(R.cta), 'day']];
export const INTERIOR = {shots: ['armadura'] as string[], centre: [0, 1] as [number, number], pool: [0, 0.6, 0] as [number, number, number],
  lamp: [1.3, 3.6, 2.4] as [number, number, number], lampPt: [-1.5, 2.1, 0.2] as [number, number, number], cool: [-2.2, 2.8, 1.4] as [number, number, number], warm: [0, 2.7, 0.7] as [number, number, number]};
export const MOOD = (f: number) => (f >= S.rua && f < S.abelha ? 1 : 0);
