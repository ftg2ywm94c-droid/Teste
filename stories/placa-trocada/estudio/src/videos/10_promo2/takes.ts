// Câmera NUMÉRICA: UMA tomada contínua de 40,5 s (sem corte). Lente entre 2,2 e 3,5 m, mirando para baixo. A última pose é igual à primeira.
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import {encadeia, type NPose, type NTake} from '../../engine/camera/numcam';
import {SHOT_REAL as R, END_REAL} from './timeline';
import {HEROI, MARCAS as M} from './stage';
export const PROPS: Props = {carro: [[-3.4, 0.8, 8.5], [1.4, 0.8, 1.0]], chat: [[-1.5, 1.2, 9.1], [0.1, 1.1, 1.1]]};
export const TAKES: Take[] = [];
const H = [HEROI as any], W = ['woman'];
const INI = {look: [0.1, 1.04, 9.3] as [number, number, number], az: 84, el: 15, d: 4.9, fov: 48};
const POSES: NPose[] = [
  {at: 0, dur: 0, ...INI, sub: H, size: 'FS'},
  {at: M.PAUSA, dur: 3.0, curve: 'suave', look: [0.1, 1.0, 9.14], az: 86, el: 17, d: 4.45, fov: 47, sub: H, size: 'MS'},
  {at: 6.1, dur: 2.0, curve: 'suave', look: [0.1, 1.02, 9.5], az: 79, el: 16.5, d: 4.5, fov: 47, sub: H, size: 'FS'},
  {at: M.ABRE + 0.15, dur: 1.5, curve: 'suave', look: [-1.5, 1.05, 8.78], az: 84, el: 10.5, d: 8.5, fov: 49, sub: ['prop:carro'], size: 'WS'},
  {at: M.AZUL, dur: 3.5, curve: 'suave', look: [-1.6, 1.0, 9.0], az: 79, el: 11.5, d: 7.1, fov: 47, sub: ['prop:carro'], size: 'FS'},
  {at: M.COD + 0.2, dur: 2.2, curve: 'suave', look: [-0.2, 1.3, 9.2], az: 88, el: 11, d: 6.3, fov: 48, sub: H, size: 'FS'},
  {at: M.PC1 + 0.2, dur: 2.6, curve: 'suave', look: [0, 1.1, 9.2], az: 91, el: 13.5, d: 5.7, fov: 47, sub: H, size: 'FS'},
  {at: M.CI1 + 0.1, dur: 2.6, curve: 'suave', look: [0, 1.06, 9.2], az: 86, el: 14, d: 5.5, fov: 47, sub: H, size: 'FS'},
  {at: M.CHE + 0.1, dur: 2.2, curve: 'suave', look: [0, 1.06, 9.15], az: 97, el: 13, d: 6.0, fov: 48, sub: H, size: 'WS'},
  {at: M.COR - 0.1, dur: 1.7, curve: 'suave', look: [0.6, 0.96, 9.1], az: 82, el: 16.5, d: 4.9, fov: 47, sub: W, size: 'FS'},
  {at: 26.35, dur: 1.15, curve: 'pico', look: [0.8, 1.0, 8.85], az: 24, el: 19, d: 4.0, fov: 50, sub: W, size: 'FS'},
  {at: 27.7, dur: 1.5, curve: 'suave', look: [0.8, 1.02, 8.85], az: 14, el: 19, d: 3.9, fov: 50, sub: W, size: 'FS'},
  {at: 29.2, dur: 1.5, curve: 'suave', look: [0.3, 1.0, 9.1], az: 80, el: 16, d: 5.0, fov: 48, sub: H, size: 'FS'},
  {at: M.SOLP + 0.25, dur: 2.2, curve: 'suave', look: [-0.2, 1.3, 9.25], az: 88, el: 9.5, d: 6.6, fov: 48, sub: H, size: 'FS'},
  {at: M.LINK, dur: 2.4, curve: 'suave', look: [0.2, 1.14, 10.1], az: 80, el: 14.5, d: 4.9, fov: 47, sub: H, size: 'FS'},
  {at: M.EEE + 0.3, dur: 3.2, curve: 'suave', look: [0.25, 1.06, 9.95], az: 88, el: 17, d: 4.4, fov: 47, sub: H, size: 'FS'},
  {at: END_REAL, dur: 2.6, curve: 'suave', ...INI, sub: H, size: 'FS'},
];
const TOMADA = encadeia([{name: 'x', t0: 0, poses: POSES, drift: 1.0}], 0.9)[0];
export const N0: NTake[] = [TOMADA];
// a mesma tomada, fatiada por cena (render retomável): a câmera não percebe a divisa
export const NUM: NTake[] = Object.entries(R).map(([name, t0]) => ({...TOMADA, name, t0, ini: 0, fim: END_REAL}));
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [{t: M.PLAY, a: 0.85}];
