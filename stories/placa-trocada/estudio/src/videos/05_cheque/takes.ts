// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada. (primeira passada: poses para os quadros de teste)
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import type {NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {MESA, CARRO, PORTA_B} from './world';
export const PROPS: Props = {cheque: [[MESA[0], 0.57, MESA[2] - 0.3], [0.25, 0.02, 0.13]], mural: [[12, 3, 4.2], [2.2, 2.2, 0.1]], casa: [[0, 2.4, 4.3], [4, 2.4, 0.2]], fila: [[30.6, 0.8, 4.5], [2, 0.6, 3]], lado: [[31.35, 0.8, -4], [0.4, 0.6, 1.5]], canto: [[31.35, 0.8, 2.6], [0.4, 0.6, 1.5]], loja: [[16.2, 1.6, 4], [0.6, 0.4, 0.1]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'almoco', t0: 0, poses: [
    {at: 0, dur: 0, look: [-0.42, 0.74, 1.4], az: 4, el: 15, d: 4.3, fov: 44, sub: ['youngman', 'man'], size: 'FS'},
    {at: T('almoco', 'centavo.'), dur: 4.0, curve: 'suave', look: [-1.0, 0.82, 1.3], az: -3, el: 13, d: 2.9, fov: 42, sub: ['youngman'], size: 'MS'}]},
  {name: 'gato', t0: R.gato, poses: [
    {at: R.gato, dur: 0, look: [MESA[0], 0.56, MESA[2] - 0.24], az: 177, el: 60, d: 1.5, fov: 40, sub: ['prop:cheque'], size: 'CU'},
    {at: T('gato', 'gato.') + 0.2, dur: 3.0, curve: 'suave', look: [MESA[0] - 0.01, 0.56, MESA[2] - 0.28], az: 182, el: 58, d: 1.24, fov: 40, sub: ['prop:cheque'], size: 'CU'}]},
  {name: 'padeira', t0: R.padeira, poses: [
    {at: R.padeira, dur: 0, look: [-1.27, 0.95, 1.2], az: 12, el: 12, d: 2.65, fov: 60, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('padeira', 'arte."'), dur: 3.5, curve: 'suave', look: [-1.0, 0.85, 1.6], az: 0, el: 10, d: 2.2, fov: 44, sub: ['youngman'], size: 'MS'}]},
  {name: 'molduras', t0: R.molduras, poses: [
    {at: R.molduras, dur: 0, look: [2.35, 1.2, 4.5], az: -3, el: 9, d: 5.15, fov: 44, sub: ['man'], size: 'FS'},
    {at: T('molduras', 'emoldurou.'), dur: 2.6, curve: 'suave', look: [2.4, 1.2, 4.5], az: 1, el: 10, d: 4.0, fov: 44, sub: ['man'], size: 'FS'},
    {at: T('molduras', 'também.'), dur: 1.9, curve: 'suave', look: [7.85, 1.1, 4.5], az: -3, el: 9, d: 4.6, fov: 44, sub: ['oldman'], size: 'FS'},
    {at: T('molduras', 'pendurou') + 0.55, dur: 2.85, curve: 'suave', look: [15.8, 1.25, 4.4], az: -3, el: 9, d: 4.4, fov: 44, sub: ['woman'], size: 'FS'},
    {at: T('luxo', 'Carro') + 0.2, dur: 3.3, curve: 'suave', look: [18.45, 0.95, 10.9], az: -5, el: 14, d: 3.8, fov: 44, sub: ['youngterno'], size: 'FS'}]},
  {name: 'parede', t0: R.parede, poses: [
    {at: R.parede, dur: 0, look: [12.0, 2.95, 4.2], az: 4, el: 8, d: 1.9, fov: 40, sub: ['prop:mural'], size: 'CU'},
    {at: T('parede', 'gatos'), dur: 3.0, curve: 'pico', look: [12.0, 3.0, 4.2], az: -4, el: 8, d: 11.2, fov: 46, sub: ['prop:mural'], size: 'WS'}]},
  {name: 'tempestade', t0: R.tempestade, poses: [   // um só plano: restaurante -> dono -> alfaiate -> loja de carros -> grua sobre a fila -> ele no carro
    {at: R.tempestade, dur: 0, look: [-0.2, 3.2, 4.0], az: 4, el: 10, d: 11.4, fov: 48, sub: ['prop:casa'], size: 'WS'},
    {at: T('tempestade', 'telhado') + 0.6, dur: 3.1, curve: 'suave', look: [0.3, 3.75, 4.0], az: 0, el: 8, d: 11.6, fov: 50, sub: ['prop:casa'], size: 'WS'},
    {at: T('tempestade', 'moldura'), dur: 2.4, curve: 'suave', look: [2.6, 0.9, 4.8], az: -7, el: 9, d: 4.34, fov: 44, sub: ['man'], size: 'FS'},
    {at: T('fila', 'viu.') - 0.1, dur: 3.8, curve: 'suave', look: [7.6, 1.05, 4.9], az: -3, el: 10, d: 4.37, fov: 44, sub: ['oldman'], size: 'FS'},
    {at: T('fila', 'viu.', 2) + 0.05, dur: 2.5, curve: 'suave', look: [15.6, 1.1, 4.9], az: 3, el: 13, d: 4.37, fov: 44, sub: ['woman'], size: 'FS'},
    {at: T('fila', 'esquina.') - 0.1, dur: 3.4, curve: 'suave', look: [30.0, 0.2, 3.4], az: 34, el: 39, d: 14.72, fov: 46, sub: ['prop:fila'], size: 'WS'},
    {at: T('fila', 'cheques.') + 0.1, dur: 3.08, curve: 'suave', look: [29.2, 0.3, 4.6], az: 27, el: 36, d: 13.87, fov: 46, sub: ['prop:fila'], size: 'WS'},
    {at: T('fila', 'conta.') + 0.1, dur: 2.52, curve: 'suave', look: [26.8, 0.95, 9.9], az: 6, el: 10, d: 4.41, fov: 44, sub: ['youngterno'], size: 'FS'}]},
  {name: 'virada', t0: R.virada, poses: [
    {at: R.virada, dur: 0, look: [31.3, 0.72, -4.0], az: 69, el: 12, d: 3.8, fov: 46, sub: ['prop:lado'], size: 'FS'},
    {at: T('virada', 'graça.'), dur: 1.93, curve: 'suave', look: [31.3, 0.72, 2.6], az: 49, el: 14, d: 5.2, fov: 46, sub: ['prop:canto'], size: 'FS'},
    {at: T('virada', 'dia.'), dur: 4.48, curve: 'suave', look: [26.85, 1.0, 9.9], az: 31, el: 14, d: 4.48, fov: 44, sub: ['youngterno'], size: 'MS'}]},
  {name: 'queda', t0: R.queda, poses: [
    {at: R.queda, dur: 0, look: [18.1, 0.8, 7.4], az: -8, el: 13, d: 5.6, fov: 44, sub: ['youngman'], size: 'FS'},
    {at: R.talao, dur: 1.5, curve: 'suave', look: [17.6, 0.85, 7.3], az: -2, el: 12, d: 4.8, fov: 44, sub: ['youngman'], size: 'FS'}]},
  {name: 'talao', t0: R.talao, poses: [
    {at: R.talao, dur: 0, look: [-0.25, 0.8, 1.35], az: 11, el: 15, d: 3.25, fov: 58, sub: ['youngman'], size: 'FS'},
    {at: T('talao', 'puxou') + 0.1, dur: 2.37, curve: 'suave', look: [-1.32, 0.9, 1.05], az: 15, el: 11, d: 2.65, fov: 64, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('fim', 'Silêncio.') + 0.1, dur: 2.9, curve: 'suave', look: [-1.3, 0.95, 1.15], az: 7, el: 10, d: 2.45, fov: 64, sub: ['youngman', 'baker'], size: 'MS'},
    {at: T('fim', 'gato."'), dur: 4.6, curve: 'suave', look: [-1.93, 1.08, 0.95], az: -7, el: 11, d: 2.5, fov: 46, sub: ['baker'], size: 'MS'}]},
];
export const NUM = N0;
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
