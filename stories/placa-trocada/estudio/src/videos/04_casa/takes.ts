import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import {encadeia, type NTake} from '../../engine/camera/numcam';
import {SHOT_REAL as R} from './timeline';
import {PX} from './world';
export const PROPS: Props = {alvo: [[PX, 0.8, 3], [0.5, 0.5, 0.5]]};
export const TAKES: Take[] = [];
const Q = (name: string, a: [number, number, number, number, number, number], b = a): NTake => ({name, t0: R[name], poses: [{at: R[name], dur: 0, look: [a[0], a[1], a[2]], az: a[3], el: a[4], d: a[5], fov: 40, sub: ['prop:alvo'], size: 'WS'}, {at: R[name] + 2.6, dur: 2.4, curve: 'suave', look: [b[0], b[1], b[2]], az: b[3], el: b[4], d: b[5], sub: ['prop:alvo'], size: 'WS'}]});
export const N0: NTake[] = [
  Q('venda', [16.22, 0.8, 1.3, 0, 10, 6.6]), Q('ponte', [PX, 0, 14, 48, 24, 15], [PX, 0.45, 21.6, 180, 12, 9.5]), Q('riqueza', [9.3, 0.0, 11.2, 25, 30, 8.5], [9.3, 0.0, 11.2, 205, 16, 7.5]),
  Q('buzinas', [PX + 0.2, 1.0, 6.6, 0, 9, 12], [PX + 1.3, 1.6, 6.6, 0, 8, 4.2]), Q('caminhoes', [PX, 1.4, 14, 150, 26, 15], [PX, 1.3, 11, 180, 10, 8.5]),
  Q('livro', [PX + 0.5, 0.75, 2.2, 0, 12, 5], [PX, 0.62, 2.3, 0, 14, 2.6]), Q('virada', [PX, 0.2, 11, 0, 38, 19], [PX, 0.3, 6, 0, 28, 13])];
export const NUM = N0;
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
export {encadeia};
