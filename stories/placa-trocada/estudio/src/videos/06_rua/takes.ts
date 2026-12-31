// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada.
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import type {NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {CAD, GUA, PCAD} from './world';
export const PROPS: Props = {cadeira: [[CAD[0], 0.55, CAD[2]], [0.3, 0.45, 0.25]], guarita: [[GUA[0], 1.15, GUA[2] + 0.72], [0.5, 1.0, 0.05]], no: [[0.8, 0.7, 13], [4, 0.6, 3.5]], praia: [[0, 1, 1], [3.5, 1, 3]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'cadeira', t0: 0, poses: [
    {at: 0, dur: 0, look: [-0.05, 0.72, 7.6], az: 160, el: 13, d: 3.35, fov: 56, sub: ['guarda'], size: 'FS'},
    {at: T('cadeira', 'placa:') + 0.1, dur: 5.6, curve: 'suave', look: [-0.14, 0.78, 7.6], az: 166, el: 12, d: 3.25, fov: 48, sub: ['guarda'], size: 'FS'},
    {at: T('cadeira', 'pagou.') + 0.2, dur: 2.6, curve: 'suave', look: [0.7, 0.8, 7.55], az: 172, el: 12, d: 3.25, fov: 52, sub: ['guarda'], size: 'FS'}]},
  {name: 'padeiro', t0: R.padeiro, poses: [
    {at: R.padeiro, dur: 0, look: [-1.3, 0.85, 7.4], az: -13, el: 11, d: 5.7, fov: 44, sub: ['padeiro', 'guarda'], size: 'FS'},
    {at: T('padeiro', 'rua?"'), dur: 3.02, curve: 'suave', look: [-0.5, 0.86, 7.65], az: -5, el: 11, d: 4.95, fov: 44, sub: ['padeiro', 'guarda'], size: 'MS'},
    {at: T('padeiro', 'cuida') + 0.2, dur: 3.4, curve: 'suave', look: [-0.12, 0.88, 7.8], az: -11, el: 13, d: 4.26, fov: 44, sub: ['guarda'], size: 'MS'},
    {at: T('cuida', 'calçada,') + 0.3, dur: 3.2, curve: 'suave', look: [1.35, 0.8, 7.6], az: -3, el: 15, d: 3.99, fov: 44, sub: ['guarda'], size: 'FS'},
    {at: T('cuida', 'vaga,') + 0.2, dur: 2, curve: 'suave', look: [3.2, 0.85, 7.8], az: -7, el: 16, d: 3.99, fov: 44, sub: ['guarda'], size: 'FS'},
    {at: T('cuida', 'cachorro.') + 0.45, dur: 2.65, curve: 'suave', look: [4.95, 0.72, 7.3], az: -11, el: 12, d: 4.59, fov: 44, sub: ['guarda'], size: 'FS'},
    {at: T('guarita', 'guarita.') + 0.35, dur: 2.42, curve: 'suave', look: [0.55, 1.12, 7.0], az: -21, el: 10, d: 6.05, fov: 46, sub: ['prop:guarita'], size: 'WS'},
    {at: R.prefeito + 0.1, dur: 3.64, curve: 'suave', look: [1.1, 1.05, 7.6], az: -20, el: 15, d: 5.61, fov: 46, sub: ['guarda', 'prop:guarita'], size: 'WS'}]},
  {name: 'prefeito', t0: R.prefeito, poses: [
    {at: R.prefeito, dur: 0, look: [1.0, 0.85, 9.6], az: -22, el: 16, d: 9.07, fov: 46, sub: ['guarda2'], size: 'WS'},
    {at: T('prefeito', 'prefeito.'), dur: 3.21, curve: 'suave', look: [0.15, 0.95, 9.4], az: -20, el: 14, d: 5.81, fov: 46, sub: ['prefeito', 'guarda2'], size: 'FS'},
    {at: T('prefeito', 'respiração.') + 0.2, dur: 3.51, curve: 'suave', look: [-0.35, 1.0, 9.0], az: -20, el: 14, d: 5.6, fov: 46, sub: ['prefeito', 'guarda2'], size: 'FS'},
    {at: T('prefeito', 'pagou.'), dur: 4.2, curve: 'pico', look: [-0.42, 1.12, 9.3], az: -19, el: 10, d: 3.7, fov: 44, sub: ['prefeito', 'guarda2'], size: 'MS'},
    {at: R.vazia, dur: 3.49, curve: 'suave', look: [-0.46, 1.12, 9.2], az: -15, el: 11, d: 3.85, fov: 44, sub: ['prefeito', 'guarda2'], size: 'MS'}]},
  {name: 'vazia', t0: R.vazia, poses: [
    {at: R.vazia, dur: 0, look: [0.1, 0.72, 7.5], az: -7, el: 12, d: 3.1, fov: 44, sub: ['prop:cadeira'], size: 'FS'},
    {at: T('vazia', 'vazia.') + 0.1, dur: 4.3, curve: 'suave', look: [0.25, 0.66, 7.5], az: -9, el: 16, d: 3.0, fov: 44, sub: ['prop:cadeira'], size: 'FS'},
    {at: T('no', 'virou') + 0.15, dur: 2.2, curve: 'suave', arc: 3.4, look: [0.9, 0.3, 11.4], az: -6, el: 37, d: 12.4, fov: 48, sub: ['prop:no'], size: 'WS'},
    {at: T('no', 'nó.') + 0.45, dur: 2.0, curve: 'suave', look: [0.5, 0.3, 11.0], az: 3, el: 35, d: 11.2, fov: 48, sub: ['prop:no'], size: 'WS'},
    {at: T('telefone', '"Mandem') - 0.1, dur: 2.3, curve: 'suave', look: [-2.0, 1.0, 3.4], az: 6, el: 10, d: 4.6, fov: 44, sub: ['woman'], size: 'MS'},
    {at: T('telefone', 'funcionário!"') + 0.35, dur: 1.8, curve: 'suave', look: [-2.22, 1.05, 3.4], az: 0, el: 9, d: 4.2, fov: 32, sub: ['woman'], size: 'MS'},
    {at: T('telefone', 'respondeu:') + 0.45, dur: 2.2, curve: 'suave', arc: 1.7, rec: 6.5, look: [16.05, 1.16, 3.5], az: -2, el: 9, d: 4.35, fov: 34, sub: ['professora'], size: 'MS'},
    {at: T('telefone', 'Silêncio.') + 0.15, dur: 3.1, curve: 'suave', look: [16.1, 1.16, 3.5], az: 4, el: 11, d: 4.0, fov: 32, sub: ['professora'], size: 'MS'},
    {at: T('virada', 'mentiu.') + 0.35, dur: 2.5, curve: 'suave', arc: 1.4, rec: 4.5, look: [0.3, 0.92, 7.6], az: 4, el: 14, d: 7.6, fov: 46, sub: ['woman', 'prefeito'], size: 'FS'},
    {at: R.praia, dur: 4.2, curve: 'suave', look: [0.3, 0.88, 7.6], az: -5, el: 12, d: 6.9, fov: 46, sub: ['woman', 'prefeito'], size: 'FS'}]},
  {name: 'praia', t0: R.praia, poses: [
    {at: R.praia, dur: 0, look: [0.2, 1.0, 0.5], az: 10, el: 17, d: 12.5, fov: 46, sub: ['prop:praia'], size: 'WS'},
    {at: T('praia', 'velho') + 0.2, dur: 2.6, curve: 'suave', look: [-0.45, 1.0, 5.0], az: 2, el: 12, d: 5.5, fov: 44, sub: ['guarda3'], size: 'FS'},
    {at: T('placa', 'nova:'), dur: 2.6, curve: 'suave', look: [-0.62, 0.92, 5.2], az: -4, el: 11, d: 5.0, fov: 44, sub: ['guarda3'], size: 'FS'}]},
  {name: 'placa', t0: T('placa', '"Sombra,') - 0.2, poses: [
    {at: T('placa', '"Sombra,') - 0.2, dur: 0, look: [-0.5, 0.9, 5.2], az: 8, el: 13, d: 5.3, fov: 44, sub: ['guarda3'], size: 'FS'},
    {at: 58.07, dur: 1.9, curve: 'suave', look: [-0.52, 0.92, 5.2], az: 3, el: 11, d: 4.8, fov: 44, sub: ['guarda3'], size: 'FS'}]},
];
export const NUM = N0; void PCAD;
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
