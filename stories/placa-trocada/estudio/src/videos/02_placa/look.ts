// Luz da história: noite (abertura), dia, pôr do sol (virada até o fim).
import type {Tod} from '../../engine/look/look';
import {SHOT_REAL as R} from './timeline';
/** início da cena arredondado ao quadro do corte da câmera */
const Q = (t: number) => Math.round(t * 30) / 30;
export const TOD: [number, Tod][] = [[0, 'day'], [Q(R.riso), 'indoor'], [Q(R.radares), 'day'], [Q(R.virada), 'golden']];
export const INTERIOR = {shots: [] as string[], centre: [0, 0] as [number, number], pool: [0, 0, 0] as [number, number, number],
  lamp: [0, 2.3, 0] as [number, number, number], lampPt: [0, 2.25, 0] as [number, number, number], cool: [0, 2.2, 0] as [number, number, number], warm: [0, 2.7, 0] as [number, number, number]};
/** noite 0..1 */
export const MOOD = (f: number) => (f < Math.round(R.riso * 30) ? 1 : 0);   // muda no mesmo quadro do corte (antes sobrava 1 quadro azul na mercearia)
