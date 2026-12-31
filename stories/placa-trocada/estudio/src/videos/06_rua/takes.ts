// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada.
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import type {NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {CAD, GUA, PCAD} from './world';
export const PROPS: Props = {cadeira: [[CAD[0], 0.55, CAD[2]], [0.3, 0.45, 0.25]], guarita: [[GUA[0], 1.1, GUA[2]], [0.6, 1.1, 0.5]], no: [[0.8, 0.7, 13], [4, 0.6, 3.5]], praia: [[0, 1, 1], [3.5, 1, 3]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'cadeira', t0: 0, poses: [
    {at: 0, dur: 0, look: [-0.05, 0.72, 7.6], az: 160, el: 13, d: 3.35, fov: 56, sub: ['guarda'], size: 'FS'},
    {at: T('cadeira', 'placa:') + 0.1, dur: 5.6, curve: 'suave', look: [-0.14, 0.78, 7.6], az: 166, el: 12, d: 3.25, fov: 48, sub: ['guarda'], size: 'FS'},
    {at: T('cadeira', 'pagou.') + 0.2, dur: 2.6, curve: 'suave', look: [0.7, 0.8, 7.55], az: 172, el: 12, d: 3.25, fov: 52, sub: ['guarda', 'shopper2'], size: 'FS'}]},
  {name: 'padeiro', t0: R.padeiro, poses: [
    {at: R.padeiro, dur: 0, look: [-1.3, 0.85, 7.4], az: -16, el: 12, d: 6.0, fov: 44, sub: ['padeiro', 'guarda'], size: 'FS'},
    {at: T('padeiro', 'rua?"'), dur: 2.0, curve: 'suave', look: [-0.5, 0.86, 7.65], az: -10, el: 12, d: 5.1, fov: 44, sub: ['padeiro', 'guarda'], size: 'MS'},
    {at: T('padeiro', 'cuida') + 0.2, dur: 2.2, curve: 'suave', look: [-0.12, 0.88, 7.8], az: -5, el: 11, d: 3.8, fov: 44, sub: ['guarda'], size: 'MS'},
    {at: T('cuida', 'calçada,') + 0.3, dur: 2.3, curve: 'suave', look: [1.35, 0.8, 7.6], az: -10, el: 13, d: 4.2, fov: 44, sub: ['guarda'], size: 'FS'},
    {at: T('cuida', 'vaga,') + 0.2, dur: 1.5, curve: 'suave', look: [3.2, 0.85, 7.8], az: -14, el: 14, d: 4.2, fov: 44, sub: ['guarda'], size: 'FS'},
    {at: T('cuida', 'cachorro.') + 0.1, dur: 1.75, curve: 'suave', look: [4.95, 0.72, 7.3], az: -4, el: 13, d: 4.1, fov: 44, sub: ['guarda'], size: 'FS'},
    {at: T('guarita', 'guarita.') + 0.35, dur: 1.9, curve: 'suave', look: [0.55, 1.12, 7.0], az: -14, el: 12, d: 5.4, fov: 46, sub: ['prop:guarita'], size: 'WS'},
    {at: R.prefeito + 0.1, dur: 2.2, curve: 'suave', look: [1.1, 1.05, 7.6], az: -20, el: 13, d: 5.9, fov: 46, sub: ['guarda', 'prop:guarita'], size: 'WS'}]},
  {name: 'prefeito', t0: R.prefeito, poses: [
    {at: R.prefeito, dur: 0, look: [1.0, 0.85, 9.6], az: -26, el: 17, d: 8.4, fov: 46, sub: ['guarda2'], size: 'WS'},
    {at: T('prefeito', 'prefeito.'), dur: 1.9, curve: 'suave', look: [0.15, 0.95, 9.4], az: -22, el: 13, d: 5.6, fov: 46, sub: ['prefeito', 'guarda2'], size: 'FS'},
    {at: T('prefeito', 'respiração.') + 0.2, dur: 2.0, curve: 'suave', look: [-0.35, 1.0, 9.0], az: -14, el: 12, d: 5.0, fov: 46, sub: ['prefeito', 'guarda2'], size: 'FS'},
    {at: T('prefeito', 'pagou.'), dur: 2.6, curve: 'pico', look: [-0.34, 1.12, 9.3], az: -12, el: 12, d: 3.5, fov: 44, sub: ['prefeito', 'guarda2'], size: 'MS'},
    {at: R.vazia, dur: 2.0, curve: 'suave', look: [-0.12, 1.08, 9.0], az: -16, el: 12, d: 3.5, fov: 44, sub: ['guarda2'], size: 'MS'}]},
  {name: 'vazia', t0: R.vazia, poses: [
    {at: R.vazia, dur: 0, look: [0.1, 0.72, 7.5], az: 10, el: 12, d: 3.1, fov: 44, sub: ['prop:cadeira'], size: 'FS'},
    {at: T('vazia', 'vazia.') + 0.1, dur: 3.2, curve: 'suave', look: [0.25, 0.66, 7.5], az: 2, el: 14, d: 2.75, fov: 44, sub: ['prop:cadeira'], size: 'FS'},
    {at: T('no', 'nó.') + 0.25, dur: 2.6, curve: 'suave', look: [0.9, 0.3, 11.4], az: -10, el: 40, d: 13.5, fov: 48, sub: ['prop:no'], size: 'WS'},
    {at: T('telefone', 'prefeitura:') + 0.2, dur: 1.9, curve: 'suave', look: [-2.0, 1.0, 3.4], az: 5, el: 10, d: 3.7, fov: 44, sub: ['woman'], size: 'MS'},
    {at: T('telefone', 'funcionário!"'), dur: 1.4, curve: 'suave', look: [-2.1, 1.05, 3.4], az: 0, el: 10, d: 3.0, fov: 44, sub: ['woman'], size: 'MS'},
    {at: T('telefone', '"Nosso?') + 0.05, dur: 2.3, curve: 'suave', look: [16.05, 1.16, 3.5], az: -5, el: 9, d: 3.3, fov: 44, sub: ['professora'], size: 'MS'},
    {at: R.virada, dur: 2.9, curve: 'suave', look: [16.0, 1.16, 3.5], az: 4, el: 9, d: 2.75, fov: 44, sub: ['professora'], size: 'MS'},
    {at: T('virada', 'deixou') + 0.3, dur: 2.4, curve: 'suave', look: [0.3, 0.92, 7.6], az: 5, el: 13, d: 7.0, fov: 46, sub: ['woman', 'prefeito'], size: 'FS'},
    {at: R.praia, dur: 2.6, curve: 'suave', look: [0.3, 0.88, 7.6], az: -3, el: 12, d: 6.2, fov: 46, sub: ['woman', 'prefeito'], size: 'FS'}]},
  {name: 'praia', t0: R.praia, poses: [
    {at: R.praia, dur: 0, look: [0.2, 1.0, 0.5], az: 10, el: 17, d: 12.5, fov: 46, sub: ['prop:praia'], size: 'WS'},
    {at: T('praia', 'velho') + 0.2, dur: 2.6, curve: 'suave', look: [-0.1, 1.0, 5.0], az: 2, el: 12, d: 4.8, fov: 44, sub: ['guarda3'], size: 'FS'},
    {at: T('placa', 'nova:'), dur: 2.6, curve: 'suave', look: [-0.58, 0.92, 5.2], az: -4, el: 11, d: 4.9, fov: 44, sub: ['guarda3'], size: 'FS'}]},
  {name: 'placa', t0: T('placa', '"Sombra,') - 0.2, poses: [
    {at: T('placa', '"Sombra,') - 0.2, dur: 0, look: [-0.5, 0.9, 5.2], az: 8, el: 13, d: 5.3, fov: 44, sub: ['guarda3'], size: 'FS'},
    {at: 58.07, dur: 1.9, curve: 'suave', look: [-0.52, 0.92, 5.2], az: 3, el: 11, d: 4.8, fov: 44, sub: ['guarda3'], size: 'FS'}]},
];
export const NUM = N0; void PCAD;
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
