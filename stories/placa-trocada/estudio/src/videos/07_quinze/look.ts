// Luz: dia no escritório, chuva na chegada e no prédio, entardecer na promoção, noite em casa (abajur). Toda troca cai no quadro do corte.
import type {Tod} from '../../engine/look/look';
import {SHOT_REAL as R} from './timeline';
const Q = (t: number) => Math.round(t * 30) / 30;
export const TOD: [number, Tod][] = [[0, 'day'], [Q(R.chuva), 'storm'], [Q(R.anos), 'day'], [Q(R.diretor), 'golden'], [Q(R.predio), 'storm'], [Q(R.casa), 'workshop'], [Q(R.ali), 'day'], [Q(R.fim), 'storm']];
export const INTERIOR = {shots: ['casa'] as string[], centre: [0, 1] as [number, number], pool: [0, 0, 0.4] as [number, number, number],
  lamp: [0, 2.3, 0.5] as [number, number, number], lampPt: [0, 2.1, 0.5] as [number, number, number], cool: [1.9, 2.0, -1.4] as [number, number, number], warm: [0, 2.3, 0.5] as [number, number, number]};
export const MOOD = (_f: number) => 0;
