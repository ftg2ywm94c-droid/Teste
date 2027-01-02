// Câmera NUMÉRICA. Altura da lente sempre entre 2,2 e 3,5 m, mirando para baixo (pedido do Bruno para o promo).
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import {encadeia, type NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {HEROI} from './stage';
export const PROPS: Props = {abelha: [[0, 0.6, 0.3], [0.5, 0.5, 0.9]], armadura: [[0, 1.2, -0.7], [0.5, 1.2, 0.3]], chat: [[0.1, 1.2, -1.2], [1.1, 1.1, 0.1]], tel: [[0.68, 0.64, 0.5], [0.34, 0.64, 0.05]]};
export const TAKES: Take[] = [];
const H = [HEROI as any];
export const N0: NTake[] = [
  {name: 'gancho', t0: 0, poses: [
    {at: 0, dur: 0, look: [0.3, 1.06, 0.5], az: -9, el: 19, d: 4.7, fov: 48, sub: H, size: 'FS'},
    {at: T('gancho', 'celular.') + 0.2, dur: 3.2, curve: 'suave', look: [0.32, 1.02, 0.5], az: 5, el: 21.5, d: 3.55, fov: 47, sub: H, size: 'MS'}]},
  {name: 'problema', t0: R.problema, poses: [
    {at: R.problema, dur: 0, look: [0, 0.92, 0.3], az: -12, el: 18, d: 5.7, fov: 48, sub: H, size: 'FS'},
    {at: T('problema', 'animar.') + 0.3, dur: 3.6, curve: 'suave', look: [0, 0.9, 0.4], az: 11, el: 19, d: 4.9, fov: 47, sub: H, size: 'FS'}]},
  {name: 'solucao', t0: R.solucao, poses: [
    {at: R.solucao, dur: 0, look: [0.16, 0.98, 0.9], az: 14, el: 18, d: 4.3, fov: 48, sub: H, size: 'FS'},
    {at: T('solucao', 'Claude,') + 0.1, dur: 1.6, curve: 'suave', look: [0.1, 1.05, 0.2], az: 8, el: 16, d: 5.6, fov: 48, sub: H, size: 'WS'},
    {at: T('solucao', 'legenda.') + 0.35, dur: 3.4, curve: 'suave', look: [0, 0.86, 0.85], az: -4, el: 20.5, d: 4.2, fov: 47, sub: H, size: 'FS'}]},
  {name: 'rua', t0: R.rua, poses: [{at: R.rua, dur: 0, look: [3.3, 1.15, 9.0], az: 84, el: 15, d: 5.2, fov: 44, sub: ['woman'], size: 'FS'}, {at: R.abelha, dur: 0.95, curve: 'suave', look: [3.6, 1.12, 9.0], az: 88, el: 16, d: 4.5, fov: 44, sub: ['woman'], size: 'FS'}]},
  {name: 'abelha', t0: R.abelha, poses: [{at: R.abelha, dur: 0, look: [0, 0.62, 0.3], az: 12, el: 24, d: 4.6, fov: 44, sub: ['prop:abelha'], size: 'FS'}, {at: R.baleia, dur: 0.95, curve: 'suave', look: [0, 0.6, 0.35], az: 2, el: 25, d: 4.0, fov: 42, sub: ['prop:abelha'], size: 'MS'}]},
  {name: 'baleia', t0: R.baleia, poses: [{at: R.baleia, dur: 0, look: [0, 1.15, 0], az: -8, el: 11.5, d: 7.6, fov: 48, sub: ['pescador'], size: 'WS'}, {at: R.armadura, dur: 0.95, curve: 'suave', look: [0, 1.28, 0], az: 1, el: 10, d: 6.8, fov: 48, sub: ['pescador'], size: 'WS'}]},
  {name: 'armadura', t0: R.armadura, poses: [{at: R.armadura, dur: 0, look: [0.1, 1.1, 0], az: 12, el: 16, d: 5.3, fov: 46, sub: ['prop:armadura'], size: 'FS'}, {at: R.cta, dur: 0.95, curve: 'suave', look: [0.1, 1.12, 0], az: 3, el: 17, d: 4.6, fov: 46, sub: ['prop:armadura'], size: 'FS'}]},
  {name: 'cta', t0: R.cta, poses: [
    {at: R.cta, dur: 0, look: [0.05, 1.06, 0.9], az: 10, el: 15, d: 5.0, fov: 48, sub: H, size: 'FS'},
    {at: T('cta', 'link') + 0.2, dur: 2.0, curve: 'suave', look: [0.02, 1.04, 0.95], az: 2, el: 17, d: 4.3, fov: 47, sub: H, size: 'FS'},
    {at: 29, dur: 3.6, curve: 'suave', look: [0.04, 1.0, 0.95], az: -6, el: 19, d: 3.95, fov: 46, sub: H, size: 'FS'}]},
];
export const NUM = N0.map((k) => encadeia([k], ['rua', 'abelha', 'baleia', 'armadura'].includes(k.name) ? 0 : 1.4)[0]);
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
