// Luz: `nub` leva do temporal ao sol e MOOD leva à noite, tudo sem corte.
import type {Tod} from '../../engine/look/look';
import {T} from '../../engine/core/clock';
export const TOD: [number, Tod][] = [[0, 'day']];
export const INTERIOR = {shots: [] as string[], centre: [0, 1] as [number, number], pool: [0, 0.6, 0] as [number, number, number], lamp: [1.3, 3.6, 2.4] as [number, number, number], lampPt: [-1.5, 2.1, 0.2] as [number, number, number], cool: [-2.2, 2.8, 1.4] as [number, number, number], warm: [0, 2.7, 0.7] as [number, number, number]};
const sm = (u: number) => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
export const MOOD = (f: number) => { const t = f / 30, a = T('troca', 'luz?') - 0.05, b = T('sol', 'E'); return sm((t - a) / 0.3) * (1 - sm((t - b) / 0.7)); };
