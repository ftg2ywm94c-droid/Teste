// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada.
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import type {NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {PX} from './world';
export const PROPS: Props = {ponte: [[PX, 0.35, 14], [1.2, 0.3, 1]], fila: [[PX, 0.8, 22], [1.0, 0.6, 0.3]], porta: [[PX, 1, 0], [0.45, 0.8, 0.05]], tranca: [[PX - 0.36, 0.98, 0.05], [0.1, 0.15, 0.02]], barco: [[7.0, -0.5, 14.6], [1.3, 0.3, 0.6]], caminhao: [[PX, 1.3, 15], [0.8, 1, 2]], livro: [[PX, 0.62, 4.2], [0.3, 0.2, 0.05]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'venda', t0: 0, poses: [
    {at: 0, dur: 0, look: [16.45, 0.86, 1.3], az: 6, el: 12, d: 5.3, fov: 47, sub: ['youngman'], size: 'FS'},
    {at: T('venda', 'casa'), dur: 2.0, curve: 'suave', look: [16.45, 0.86, 1.35], az: 0, el: 12, d: 4.6, fov: 47, sub: ['youngman'], size: 'FS'},
    {at: T('venda', 'ano,') + 0.1, dur: 2.9, curve: 'suave', look: [16.45, 0.88, 1.35], az: -7, el: 11, d: 5.0, fov: 47, sub: ['youngman'], size: 'FS'},
    {at: T('venda', 'dela.') + 0.2, dur: 2.3, curve: 'suave', look: [16.05, 0.95, 1.35], az: -1, el: 10, d: 3.9, fov: 45, sub: ['youngman'], size: 'MS'}]},
  {name: 'mercearia', t0: R.mercearia, poses: [
    {at: R.mercearia, dur: 0, look: [0, 0.82, 0.3], az: -11, el: 12, d: 3.1, fov: 40, sub: ['youngman'], size: 'MS'},
    {at: T('mercearia', 'boca') + 0.15, dur: 1.9, curve: 'pico', look: [0.05, 0.62, -0.1], az: 9, el: 11, d: 3.75, fov: 62, sub: ['youngman', 'baker', 'grandma'], size: 'FS'},
    {at: T('mercearia', 'morar!",'), dur: 2.7, curve: 'suave', look: [-0.36, 0.72, 0.2], az: 13, el: 10, d: 3.6, fov: 50, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('ombros', 'ombros:') + 0.1, dur: 3.2, curve: 'pico', look: [0, 0.72, 0.5], az: -8, el: 14, d: 3.3, fov: 46, sub: ['youngman'], size: 'FS'},
    {at: T('ombros', 'pronta."') + 0.1, dur: 2.9, curve: 'suave', look: [0, 0.84, 0.5], az: -14, el: 10, d: 2.8, fov: 40, sub: ['youngman'], size: 'MS'}]},
  {name: 'ponte', t0: R.ponte, poses: [
    {at: R.ponte, dur: 0, look: [PX - 0.3, 0, 12.2], az: 44, el: 23, d: 13.69, fov: 40, sub: ['prop:ponte'], size: 'WS'},
    {at: T('ponte', 'pronta.') + 0.1, dur: 2.9, curve: 'suave', look: [PX, 0, 14.5], az: 65, el: 22, d: 11.58, sub: ['prop:ponte'], size: 'WS'},
    {at: T('ponte', 'lado') + 0.2, dur: 3.58, curve: 'suave', look: [PX, 0.45, 21.6], az: 170, el: 13, d: 9.12, fov: 44, sub: ['prop:fila'], size: 'WS'},
    {at: T('chaves', 'Pagavam,') + 0.7, dur: 2.16, curve: 'suave', look: [PX + 0.9, 0.5, 21.8], az: 173, el: 13, d: 8.33, fov: 44, sub: ['prop:fila'], size: 'WS'},
    {at: T('chaves', 'chave') + 0.4, dur: 2.6, curve: 'suave', look: [PX - 0.8, 0.5, 21.8], az: 184, el: 13, d: 7.82, fov: 44, sub: ['prop:fila'], size: 'WS'},
    {at: T('riqueza', 'comprou') + 0.1, dur: 4.48, curve: 'suave', look: [14.3, 0.95, 6.65], az: 190, el: 14, d: 6.27, fov: 46, sub: ['youngman'], size: 'FS'}]},
  {name: 'barco', t0: T('riqueza', 'No', 2), poses: [
    {at: T('riqueza', 'No', 2), dur: 0, look: [7.75, -0.4, 14.9], az: 187, el: 21, d: 8.0, fov: 48, sub: ['youngman', 'prop:barco'], size: 'FS'},
    {at: T('riqueza', 'barco.') + 0.25, dur: 1.4, curve: 'suave', look: [7.0, -0.35, 14.6], az: 178, el: 17, d: 7.5, fov: 48, sub: ['youngman', 'prop:barco'], size: 'FS'}]},
  {name: 'buzinas', t0: R.buzinas, poses: [
    {at: R.buzinas, dur: 0, look: [PX, 0.82, 0.2], az: 1, el: 13, d: 4.46, fov: 40, sub: ['prop:porta'], size: 'FS'},
    {at: T('buzinas', 'buzinas.') + 0.1, dur: 2.25, curve: 'suave', look: [PX + 0.05, 0.84, 0.65], az: 3, el: 11, d: 4.27, sub: ['youngman'], size: 'MS'},
    {at: T('buzinas', 'pronta.') + 0.25, dur: 1.95, curve: 'pico', look: [PX, 0.7, 15.5], az: 155, el: 22, d: 16.31, fov: 46, sub: ['prop:caminhao'], size: 'WS'},
    {at: T('caminhoes', 'mudança.') + 0.2, dur: 2.8, curve: 'suave', look: [PX, 0.8, 15.5], az: 159, el: 19, d: 15.62, fov: 46, sub: ['prop:caminhao'], size: 'WS'}]},
  {name: 'familias', t0: T('caminhoes', 'Doze', 2), poses: [
    {at: T('caminhoes', 'Doze', 2), dur: 0, look: [PX, 0.45, 2.5], az: 13, el: 27, d: 8.28, fov: 47, sub: ['youngman'], size: 'WS'},
    {at: T('caminhoes', 'chaves.') + 0.15, dur: 2.1, curve: 'suave', look: [PX, 0.5, 2.1], az: 10, el: 27, d: 7.46, fov: 47, sub: ['youngman'], size: 'WS'},
    {at: T('caminhoes', 'fechadura.') + 0.2, dur: 1.69, curve: 'suave', look: [PX - 0.3, 0.98, 0.05], az: -20, el: 34, d: 2.28, fov: 40, sub: ['prop:tranca'], size: 'MS'},
    {at: T('caminhoes', 'minha!",') + 0.7, dur: 3.35, curve: 'suave', look: [PX, 0.45, 2.3], az: -16, el: 23, d: 7.13, fov: 47, sub: ['youngman'], size: 'WS'},
    {at: T('livro', 'livro') + 0.3, dur: 4.27, curve: 'suave', look: [PX, 0.68, 4.0], az: 11, el: 11, d: 3.92, fov: 40, sub: ['cop'], size: 'FS'},
    {at: T('livro', 'imposto.') + 0.2, dur: 3.6, curve: 'suave', look: [PX, 0.62, 4.05], az: -5, el: 10, d: 2.91, fov: 40, sub: ['prop:livro'], size: 'MS'},
    {at: T('livro', 'ponte.') + 0.2, dur: 3.2, curve: 'suave', look: [PX, 0.1, 13.4], az: 31, el: 28, d: 13.3, fov: 46, sub: ['prop:ponte'], size: 'WS'}]},
  {name: 'virada', t0: R.virada, poses: [
    {at: R.virada, dur: 0, look: [PX, 0.1, 17.4], az: 7, el: 26, d: 9.93, fov: 44, sub: ['prop:ponte'], size: 'WS'},
    {at: T('virada', 'construindo') + 0.1, dur: 2.63, curve: 'suave', look: [PX, 0.1, 10.5], az: -2, el: 19, d: 8.07, sub: ['prop:ponte'], size: 'WS'},
    {at: T('virada', 'porta.') + 0.1, dur: 2.81, curve: 'suave', look: [PX, 0.8, 0.8], az: -11, el: 9, d: 3.42, fov: 40, sub: ['youngman'], size: 'MS'},
    {at: T('queda', 'centavo,') + 0.2, dur: 3.25, curve: 'suave', look: [16.9, 0.78, 0.9], az: 1, el: 13, d: 5.09, fov: 44, sub: ['youngman'], size: 'FS'},
    {at: T('queda', 'casa') + 0.7, dur: 3.23, curve: 'suave', look: [16.5, 0.92, 0.6], az: 2, el: 14, d: 5.46, fov: 48, sub: ['youngman'], size: 'FS'},
    {at: T('queda', 'prisão.') + 0.1, dur: 2.88, curve: 'suave', look: [16.0, 0.86, 0.9], az: 6, el: 9, d: 4.37, fov: 46, sub: ['youngman', 'cop'], size: 'FS'}]},
  {name: 'fim', t0: R.fim, poses: [
    {at: R.fim, dur: 0, look: [-0.45, 0.85, 1.35], az: 14, el: 16, d: 2.5, fov: 64, sub: ['youngman'], size: 'FS'},
    {at: T('fim', 'mala.'), dur: 2.6, curve: 'suave', look: [-1.45, 0.9, 1.3], az: 24, el: 18, d: 2.65, fov: 62, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('fim', 'Silêncio.') + 0.2, dur: 2.8, curve: 'suave', look: [-1.0, 0.82, 0.7], az: -6, el: 12, d: 3.0, fov: 64, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('fim', 'sorriu:') + 0.2, dur: 2.3, curve: 'suave', look: [-1.8, 1.08, 1.0], az: -11, el: 10, d: 2.9, fov: 48, sub: ['baker'], size: 'MS'},
    {at: T('fim', 'doze'), dur: 2.9, curve: 'suave', look: [-1.92, 1.18, 0.9], az: 3, el: 12, d: 2.5, fov: 40, sub: ['baker'], size: 'MS'}]},
];
export const NUM = N0;
export const KICKS: Kick[] = [{t: T('queda', 'casa') + 0.55, a: 0.4, z: 0.004}];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
