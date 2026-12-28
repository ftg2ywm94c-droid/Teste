// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada. (primeira passada: poses para os quadros de teste)
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import type {NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {MESA, CARRO, PORTA_B} from './world';
export const PROPS: Props = {cheque: [[MESA[0], 0.57, MESA[2] - 0.3], [0.25, 0.02, 0.13]], mural: [[12, 3, 4.2], [2.2, 2.2, 0.1]], casa: [[0, 2.4, 3], [4, 2.4, 1]], fila: [[31, 0.8, 2], [1.5, 0.6, 3]], loja: [[16.2, 1.6, 4], [0.6, 0.4, 0.1]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'almoco', t0: 0, poses: [
    {at: 0, dur: 0, look: [-0.3, 0.68, 1.6], az: 7, el: 16, d: 4.4, fov: 44, sub: ['youngman', 'man'], size: 'FS'},
    {at: T('almoco', 'centavo.'), dur: 4.0, curve: 'suave', look: [-0.6, 0.76, 1.5], az: -4, el: 14, d: 3.3, fov: 42, sub: ['youngman'], size: 'MS'}]},
  {name: 'gato', t0: R.gato, poses: [
    {at: R.gato, dur: 0, look: [MESA[0], 0.56, MESA[2] - 0.24], az: 177, el: 60, d: 1.5, fov: 40, sub: ['prop:cheque'], size: 'CU'},
    {at: T('gato', 'gato.') + 0.2, dur: 3.0, curve: 'suave', look: [MESA[0] - 0.01, 0.56, MESA[2] - 0.28], az: 182, el: 58, d: 1.24, fov: 40, sub: ['prop:cheque'], size: 'CU'}]},
  {name: 'padeira', t0: R.padeira, poses: [
    {at: R.padeira, dur: 0, look: [-1.4, 0.95, 1.2], az: 16, el: 12, d: 2.9, fov: 52, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('padeira', 'arte."'), dur: 3.5, curve: 'suave', look: [-1.0, 0.85, 1.6], az: -4, el: 10, d: 2.5, fov: 44, sub: ['youngman'], size: 'MS'}]},
  {name: 'molduras', t0: R.molduras, poses: [
    {at: R.molduras, dur: 0, look: [2.35, 1.2, 4.5], az: -10, el: 11, d: 4.6, fov: 44, sub: ['man'], size: 'FS'},
    {at: T('molduras', 'também.'), dur: 2.4, curve: 'pico', look: [7.85, 1.1, 4.5], az: 4, el: 11, d: 4.6, fov: 44, sub: ['oldman'], size: 'FS'},
    {at: T('molduras', 'vitrine.'), dur: 2.6, curve: 'pico', look: [16.0, 1.25, 4.4], az: -8, el: 11, d: 4.4, fov: 44, sub: ['woman'], size: 'FS'},
    {at: T('luxo', 'Carro') + 0.2, dur: 2.0, curve: 'pico', look: [18.6, 0.8, 10.8], az: -12, el: 13, d: 5.0, fov: 44, sub: ['youngterno'], size: 'FS'}]},
  {name: 'parede', t0: R.parede, poses: [
    {at: R.parede, dur: 0, look: [12.0, 2.3, 4.2], az: 4, el: 8, d: 1.9, fov: 40, sub: ['prop:mural'], size: 'CU'},
    {at: T('parede', 'gatos'), dur: 3.0, curve: 'pico', look: [12.0, 3.0, 4.2], az: -4, el: 8, d: 11.2, fov: 46, sub: ['prop:mural'], size: 'WS'}]},
  {name: 'tempestade', t0: R.tempestade, poses: [
    {at: R.tempestade, dur: 0, look: [-0.2, 2.5, 4.0], az: 8, el: 11, d: 11.5, fov: 48, sub: ['prop:casa'], size: 'WS'},
    {at: T('tempestade', 'telhado') + 0.6, dur: 2.6, curve: 'suave', look: [0.3, 3.1, 4.0], az: 2, el: 9, d: 11.5, fov: 50, sub: ['prop:casa'], size: 'WS'},
    {at: T('tempestade', 'quebrou'), dur: 1.9, curve: 'suave', look: [2.5, 0.9, 4.8], az: -4, el: 11, d: 4.3, fov: 44, sub: ['man'], size: 'FS'}]},
  {name: 'fila', t0: R.fila, poses: [
    {at: R.fila, dur: 0, look: [PORTA_B + 0.6, 1.2, 5.6], az: -10, el: 14, d: 7.0, fov: 46, sub: ['man'], size: 'WS'},
    {at: T('fila', 'esquina.'), dur: 4.4, curve: 'pico', look: [30.0, 0.2, 3.4], az: 37, el: 41, d: 15.5, fov: 46, sub: ['prop:fila'], size: 'WS'},
    {at: T('fila', 'conta.') + 0.1, dur: 2.0, curve: 'pico', look: [27.0, 0.95, 9.9], az: 8, el: 12, d: 4.4, fov: 44, sub: ['youngterno'], size: 'FS'}]},
  {name: 'virada', t0: R.virada, poses: [
    {at: R.virada, dur: 0, look: [31.0, 0.6, -2.0], az: 20, el: 20, d: 5.0, fov: 46, sub: ['prop:fila'], size: 'FS'},
    {at: T('virada', 'dia.'), dur: 4.6, curve: 'suave', look: [27.0, 0.95, 9.9], az: 38, el: 12, d: 4.4, fov: 44, sub: ['youngterno'], size: 'MS'}]},
  {name: 'queda', t0: R.queda, poses: [{at: R.queda, dur: 0, look: [18.7, 0.75, 7.8], az: -8, el: 13, d: 7.6, fov: 44, sub: ['youngman'], size: 'FS'}, {at: R.talao, dur: 1.4, curve: 'suave', look: [18.2, 0.8, 7.6], az: -3, el: 12, d: 7.0, fov: 44, sub: ['youngman'], size: 'FS'}]},
  {name: 'talao', t0: R.talao, poses: [
    {at: R.talao, dur: 0, look: [-0.8, 0.85, 1.35], az: 14, el: 14, d: 2.8, fov: 58, sub: ['youngman'], size: 'FS'},
    {at: T('fim', 'gato."'), dur: 4.0, curve: 'suave', look: [-1.75, 1.05, 1.0], az: -8, el: 11, d: 2.7, fov: 46, sub: ['baker'], size: 'MS'}]},
];
export const NUM = N0;
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
