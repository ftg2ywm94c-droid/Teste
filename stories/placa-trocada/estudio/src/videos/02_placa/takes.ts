// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada.
// at = hora em que CHEGA (palavra importante); esc = escala relativa ao começo do take (1.00).
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import {encadeia, type NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {CARX, stage} from './stage';
import {LANE, TV, TVY} from './world';
void stage;
export const PROPS: Props = {placaV: [[24.5, 0.6, -0.45], [0.46, 0.17, 0.05]], placaE: [[20.3, 0.6, 4.75], [0.46, 0.17, 0.05]], tela: [[TV[0], TVY, 0.75], [0.43, 0.32, 0.02]], cartaV: [[23.4, 0.95, 7.9], [0.3, 0.3, 0.2]], monte: [[16.95, 0.2, 1.35], [0.5, 0.2, 0.4]], carta: [[21.3, 0.95, 7.9], [0.25, 0.25, 0.2]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'troca', t0: 0, poses: [
    {at: 0, dur: 0, look: [22.3, 0.58, 5.25], az: 2, el: 12, d: 6.1, fov: 40, sub: ['youngman'], size: 'FS'},
    {at: 1.7, dur: 2.2, curve: 'suave', look: [22.3, 0.6, 5.25], az: -2, el: 12, d: 5.7, sub: ['youngman'], size: 'FS'},
    {at: 3.1, dur: 2.3, curve: 'suave', look: [20.8, 0.62, 5.0], az: -10, el: 13, d: 6.3, sub: ['youngman', 'prop:placaE'], size: 'FS'},
    {at: T('troca', 'multa') + 0.1, dur: 1.91, curve: 'suave', look: [20.8, 0.68, 5.0], az: -7, el: 12, d: 5.7, sub: ['youngman', 'prop:placaE'], size: 'FS'}]},
  {name: 'riso', t0: R.riso, poses: [
    {at: R.riso, dur: 0, look: [0, 0.78, 0.2], az: -11, el: 14, d: 3.23, fov: 39, sub: ['youngman'], size: 'MS'},
    {at: T('riso', 'risada.'), dur: 1.61, curve: 'pico', look: [0, 0.62, -0.25], az: 13, el: 9, d: 4.31, fov: 58, sub: ['youngman', 'baker', 'grandma'], size: 'FS'},
    {at: T('riso', 'errado!",'), dur: 3.04, curve: 'suave', look: [-0.36, 0.7, 0.1], az: 13, el: 9, d: 4.14, fov: 47, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('ombros', 'ombros.'), dur: 4.06, curve: 'pico', look: [0, 0.72, 0.5], az: -11, el: 15, d: 3.09, fov: 47, sub: ['youngman'], size: 'FS'},
    {at: T('ombros', 'quem?"'), dur: 2.73, curve: 'suave', look: [0, 0.8, 0.5], az: -11, el: 15, d: 3.06, fov: 42, sub: ['youngman'], size: 'MS'},
    {at: T('ombros', 'dele."'), dur: 2.82, curve: 'suave', look: [0.03, 0.84, 0.5], az: -17, el: 9, d: 2.85, fov: 39, sub: ['youngman'], size: 'MS'}]},
  {name: 'radares', t0: R.radares, follow: (t) => [CARX(t), 0, LANE], poses: [
    {at: R.radares, dur: 0, look: [0.1, 1.2, 0], az: 22, el: 9, d: 6.0, fov: 47, sub: ['youngman'], size: 'FS'},
    {at: T('radares', 'primeiro') + 0.1, dur: 3.4, curve: 'freio', look: [0.25, 1.15, 0], az: 34, el: 8, d: 5.6, fov: 47, sub: ['youngman'], size: 'FS'},
    {at: T('radares', 'segundo.') + 0.1, dur: 2.8, curve: 'suave', look: [0.0, 1.2, 0], az: 20, el: 10, d: 5.8, fov: 47, sub: ['youngman'], size: 'FS'},
    {at: T('radares', 'todos.') + 0.1, dur: 2.6, curve: 'suave', look: [-0.1, 1.05, 0], az: 33, el: 9, d: 4.7, fov: 45, sub: ['youngman'], size: 'FS'}]},
  {name: 'correio', t0: R.correio, poses: [
    {at: R.correio, dur: 0, look: [20.98, 0.66, 7.7], az: 17, el: 10, d: 5.48, fov: 40, sub: ['youngman', 'prop:carta'], size: 'FS'},
    {at: T('correio', 'dele,'), dur: 1.54, curve: 'suave', look: [20.98, 0.7, 7.7], az: 5, el: 10, d: 5.66, sub: ['youngman', 'prop:carta'], size: 'FS'},
    {at: T('correio', 'vizinho,'), dur: 2.61, curve: 'suave', look: [22.95, 0.66, 7.8], az: 3, el: 11, d: 5.46, sub: ['prop:cartaV'], size: 'FS'},
    {at: T('correio', 'nenhuma', 2), dur: 2.81, curve: 'suave', look: [23.4, 0.72, 7.85], az: -12, el: 19, d: 3.25, sub: ['prop:cartaV'], size: 'FS'}]},
  {name: 'policia', t0: R.policia, poses: [
    {at: R.policia, dur: 0, look: [27.75, 0.64, 0.6], az: -14, el: 13, d: 5.97, fov: 40, sub: ['cop'], size: 'FS'},
    {at: T('policia', 'bateu') + 0.05, dur: 2.15, curve: 'suave', look: [27.85, 0.66, 0.6], az: -9, el: 11, d: 5.92, sub: ['cop'], size: 'FS'},
    {at: T('policia', '"Quarenta') + 0.3, dur: 2.64, curve: 'suave', look: [27.92, 0.7, 0.65], az: 2, el: 12, d: 4.17, sub: ['cop', 'oldman'], size: 'FS'},
    {at: T('policia', 'seu?"') + 0.5, dur: 2.88, curve: 'suave', look: [27.93, 0.76, 0.65], az: 6, el: 15, d: 4.51, sub: ['cop', 'oldman'], size: 'FS'},
    {at: T('garagem', 'sai') + 0.15, dur: 2.03, curve: 'suave', look: [27.1, 0.74, 1.2], az: 7, el: 15, d: 5.49, sub: ['oldman'], size: 'FS'},
    {at: T('garagem', 'garagem') + 1.0, dur: 2.08, curve: 'suave', look: [25.5, 0.74, 1.0], az: 13, el: 17, d: 6.01, sub: ['prop:placaV'], size: 'WS'},
    {at: T('placa', 'olhou') + 0.3, dur: 2.85, curve: 'suave', look: [25.6, 0.7, 0.8], az: 11, el: 8, d: 5.95, sub: ['cop', 'prop:placaV'], size: 'WS'},
    {at: T('placa', 'placa') + 0.1, dur: 2.32, curve: 'suave', look: [24.5, 0.55, -0.45], az: -11, el: 14, d: 4.38, sub: ['prop:placaV'], size: 'FS'},
    {at: T('placa', 'homem') - 0.1, dur: 3.05, curve: 'suave', look: [24.6, 0.7, 1.0], az: -17, el: 19, d: 7, sub: ['cop'], size: 'WS'},
    {at: T('placa', 'lado.') + 0.2, dur: 2.24, curve: 'suave', arc: 0.8, look: [16.7, 0.72, 0.3], az: 2, el: 10, d: 4.95, sub: ['youngman'], size: 'FS'}]},
  {name: 'camera', t0: R.camera, poses: [
    {at: R.camera, dur: 0, look: [TV[0], TVY - 0.06, 0.75], az: 11, el: 1, d: 2.3, fov: 40, sub: ['prop:tela'], size: 'FS'},
    {at: T('camera', 'câmera'), dur: 2.12, curve: 'pico', look: [26.5, 0.72, 1.0], az: 1, el: 12, d: 6.09, sub: ['cop', 'oldman'], size: 'FS'},
    {at: T('camera', 'manhã,'), dur: 2.15, curve: 'suave', look: [26.5, 0.8, 1.0], az: -4, el: 12, d: 5.94, sub: ['cop', 'oldman'], size: 'FS'},
    {at: T('camera', 'mão,') + 0.1, dur: 2.89, curve: 'suave', look: [26.5, 1.0, 0.8], az: -1, el: 3, d: 3.13, sub: ['prop:tela'], size: 'FS'},
    {at: T('camera', 'sorrindo.') + 0.15, dur: 2.45, curve: 'suave', look: [TV[0], TVY - 0.1, 0.75], az: -1, el: 3, d: 2.8, sub: ['prop:tela'], size: 'FS'}]},
  {name: 'virada', t0: R.virada, poses: [
    {at: R.virada, dur: 0, look: [25.1, 0.52, 2.35], az: 10, el: 11, d: 6.94, fov: 40, sub: ['cop'], size: 'FS'},
    {at: T('virada', 'placa,'), dur: 2.34, curve: 'suave', look: [25.05, 0.56, 2.35], az: 6, el: 11, d: 4.95, sub: ['cop'], size: 'FS'},
    {at: T('virada', 'dele.'), dur: 3.1, curve: 'suave', look: [25.1, 0.6, 2.4], az: 5, el: 11, d: 5.17, sub: ['cop'], size: 'FS'},
    {at: T('virada', 'próprio'), dur: 2.49, curve: 'suave', look: [25.28, 0.58, 2.4], az: -10, el: 10, d: 4.59, sub: ['cop'], size: 'FS'}]},
  {name: 'multas', t0: R.multas, poses: [
    {at: R.multas, dur: 0, look: [16.95, 0.62, 1.2], az: 17, el: 17, d: 6.8, fov: 40, sub: ['youngman', 'prop:monte'], size: 'FS'},
    {at: T('multas', 'todas') + 0.15, dur: 2.27, curve: 'suave', look: [16.85, 0.6, 1.2], az: -8, el: 11, d: 6.06, sub: ['youngman', 'prop:monte'], size: 'FS'},
    {at: T('multas', 'trocar'), dur: 2.37, curve: 'suave', look: [16.6, 0.6, 1.1], az: -8, el: 15, d: 6.17, sub: ['youngman', 'prop:monte'], size: 'FS'},
    {at: T('multas', 'seis') + 0.2, dur: 2.72, curve: 'suave', look: [16.35, 0.7, 1.0], az: 3, el: 12, d: 3.76, sub: ['youngman'], size: 'FS'},
    {at: 57.6, dur: 2.07, curve: 'suave', look: [16.16, 0.78, 0.9], az: 4, el: 12, d: 3.65, sub: ['youngman'], size: 'FS'}]},
  {name: 'fim', t0: R.fim, poses: [
    {at: R.fim, dur: 0, look: [-1.55, 0.9, 1.3], az: 25, el: 17, d: 2.61, fov: 62, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('fim', 'uma', 2), dur: 1.45, curve: 'suave', look: [-1.55, 0.95, 1.3], az: 23, el: 20, d: 2.69, fov: 57, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('fim', 'riu.') + 0.25, dur: 2.12, curve: 'suave', look: [-1.0, 0.78, 0.6], az: -6, el: 12, d: 3, fov: 66, sub: ['youngman', 'grandma'], size: 'MS'},
    {at: T('fim', 'padeira') + 0.2, dur: 3.17, curve: 'suave', look: [-1.85, 1.08, 1.0], az: -11, el: 10, d: 2.91, fov: 48, sub: ['baker'], size: 'MS'},
    {at: T('fim', 'quem', 2), dur: 3.06, curve: 'suave', look: [-1.95, 1.18, 0.9], az: -3, el: 13, d: 2.52, fov: 40, sub: ['baker'], size: 'MS'}]},
];
export const NUM = N0;
export const KICKS: Kick[] = [{t: T('multas', 'chegaram'), a: 0.5, z: 0.004}];
export const WHIPS: Whip[] = [{t: R.radares, s: 1}, {t: R.correio, s: 1}];
export const FLASHES: Flash[] = [];
