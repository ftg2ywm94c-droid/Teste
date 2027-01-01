// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada.
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import type {NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {ARQ} from './world';
export const PROPS: Props = {arquivo: [[ARQ[0] + 0.62, 0.9, ARQ[2] + 0.3], [0.93, 0.9, 0.3]], predio: [[0, 4, 4.2], [4, 4, 0.1]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'mesa', t0: 0, poses: [
    {at: 0, dur: 0, look: [-3.75, 0.95, 0.1], az: -33, el: 17, d: 6.6, fov: 46, sub: ['heroi'], size: 'WS'},
    {at: T('mesa', 'contratou') + 0.1, dur: 2.7, curve: 'suave', look: [-4.45, 0.98, 0.5], az: -24, el: 12, d: 3.5, fov: 46, sub: ['heroi'], size: 'MS'},
    {at: R.chuva, dur: 1.6, curve: 'suave', look: [-4.5, 0.96, 0.5], az: -20, el: 12, d: 3.3, fov: 46, sub: ['heroi'], size: 'MS'}]},
  {name: 'chuva', t0: R.chuva, poses: [
    {at: R.chuva, dur: 0, look: [-7.3, 1.1, -1.8], az: 16, el: 12, d: 6.0, fov: 44, sub: ['heroi'], size: 'WS'},
    {at: T('chuva', 'falar.') + 0.1, dur: 2.9, curve: 'suave', look: [-6.7, 1.02, 0.1], az: 10, el: 12, d: 4.1, fov: 44, sub: ['heroi'], size: 'FS'},
    {at: T('chuva', 'atrasado!"'), dur: 3.2, curve: 'suave', look: [-6.27, 0.98, 0.1], az: 2, el: 12, d: 4.3, fov: 44, sub: ['heroi', 'chefe'], size: 'MS'},
    {at: T('chuva', 'sentou.') + 0.15, dur: 2.4, curve: 'suave', look: [-4.75, 0.92, 0.6], az: -6, el: 14, d: 4.1, fov: 44, sub: ['heroi'], size: 'FS'},
    {at: T('anos', 'mesa.') + 0.1, dur: 2.5, curve: 'suave', look: [-4.5, 1.0, 0.6], az: 2, el: 13, d: 4.5, fov: 44, sub: ['heroi'], size: 'FS'},
    {at: T('anos', 'crachá.') + 0.1, dur: 2.0, curve: 'suave', look: [-4.5, 0.95, 0.6], az: -7, el: 12, d: 3.7, fov: 44, sub: ['heroi'], size: 'MS'},
    {at: T('anos', 'aniversário.') + 0.2, dur: 2.5, curve: 'suave', look: [-4.55, 0.95, 0.6], az: 5, el: 13, d: 5.3, fov: 44, sub: ['heroi2'], size: 'FS'},
    {at: T('cafe', 'aqui?"'), dur: 3.6, curve: 'suave', look: [-3.9, 0.92, 1.1], az: -10, el: 13, d: 5.9, fov: 44, sub: ['heroi2', 'woman'], size: 'FS'},
    {at: T('cafe', 'fazer."') + 0.1, dur: 2.6, curve: 'suave', look: [-4.3, 0.95, 0.9], az: -4, el: 12, d: 4.0, fov: 44, sub: ['heroi2'], size: 'MS'},
    {at: T('faztudo', 'máquina,'), dur: 2.1, curve: 'suave', look: [-2.0, 0.92, 1.0], az: 6, el: 14, d: 4.9, fov: 44, sub: ['heroi2'], size: 'FS'},
    {at: T('faztudo', 'perdido,') + 0.1, dur: 1.7, curve: 'suave', look: [1.0, 0.95, 1.2], az: -2, el: 13, d: 4.5, fov: 44, sub: ['heroi2'], size: 'FS'},
    {at: T('faztudo', 'furioso.') + 0.2, dur: 1.9, curve: 'suave', look: [4.02, 0.98, 1.2], az: 7, el: 12, d: 4.9, fov: 44, sub: ['heroi2', 'rancher'], size: 'FS'}]},
  {name: 'diretor', t0: R.diretor, poses: [
    {at: R.diretor, dur: 0, look: [3.3, 1.05, 0.3], az: -16, el: 17, d: 6.4, fov: 46, sub: ['heroi2', 'chefe'], size: 'WS'},
    {at: T('diretor', 'diretor.'), dur: 2.9, curve: 'suave', look: [3.75, 1.02, 0.8], az: -8, el: 12, d: 4.0, fov: 44, sub: ['heroi2', 'chefe'], size: 'MS'},
    {at: T('diretor', 'gaveta.') + 0.1, dur: 2.6, curve: 'suave', look: [5.8, 0.88, -2.2], az: 3, el: 44, d: 3.9, fov: 44, sub: ['professora', 'prop:arquivo'], size: 'FS'},
    {at: T('diretor', 'inteiro.') + 0.3, dur: 2.5, curve: 'suave', look: [6.25, 0.85, -2.2], az: -3, el: 42, d: 6.0, fov: 44, sub: ['professora', 'prop:arquivo'], size: 'FS'},
    {at: T('pergunta', 'salário?') + 0.1, dur: 1.9, curve: 'suave', look: [4.5, 1.0, 0.1], az: -3, el: 14, d: 5.3, fov: 46, sub: ['heroi2', 'professora'], size: 'WS'},
    {at: T('chave', 'chave') + 0.1, dur: 2.3, curve: 'suave', look: [4.05, 0.98, 1.0], az: -6, el: 9, d: 2.7, fov: 44, sub: ['heroi2'], size: 'CU'},
    {at: R.predio, dur: 1.6, curve: 'suave', look: [4.02, 1.0, 1.0], az: -2, el: 9, d: 2.4, fov: 44, sub: ['heroi2'], size: 'CU'}]},
  {name: 'predio', t0: R.predio, poses: [
    {at: R.predio, dur: 0, look: [0.1, 1.15, 6.4], az: -4, el: 7, d: 3.6, fov: 46, sub: ['heroi'], size: 'MS'},
    {at: T('predio', 'chuva,') + 0.2, dur: 2.2, curve: 'suave', look: [0, 4.3, 5.0], az: 5, el: 6, d: 13.0, fov: 50, sub: ['prop:predio'], size: 'WS'},
    {at: R.casa, dur: 2.9, curve: 'suave', look: [0, 4.6, 5.0], az: 9, el: 8, d: 13.8, fov: 50, sub: ['prop:predio'], size: 'WS'}]},
  {name: 'casa', t0: R.casa, poses: [
    {at: R.casa, dur: 0, look: [0.1, 1.0, 0.1], az: -14, el: 13, d: 4.9, fov: 44, sub: ['heroi'], size: 'WS'},
    {at: T('casa', 'ele.'), dur: 2.3, curve: 'suave', look: [0.05, 0.92, 0.15], az: -5, el: 12, d: 3.9, fov: 44, sub: ['heroi'], size: 'FS'}]},
  {name: 'ali', t0: R.ali, poses: [
    {at: R.ali, dur: 0, look: [-4.5, 0.98, 0.5], az: -14, el: 12, d: 3.5, fov: 46, sub: ['heroi2'], size: 'MS'},
    {at: R.fim, dur: 2.9, curve: 'suave', look: [-3.95, 1.0, 0.4], az: -22, el: 15, d: 5.2, fov: 46, sub: ['heroi2'], size: 'FS'}]},
  {name: 'fim', t0: R.fim, poses: [
    {at: R.fim, dur: 0, look: [-7.2, 1.1, -1.7], az: 15, el: 12, d: 6.0, fov: 44, sub: ['youngman'], size: 'WS'},
    {at: T('fim', 'velho') + 0.1, dur: 2.7, curve: 'suave', look: [-6.5, 1.02, 0.1], az: 8, el: 12, d: 4.2, fov: 44, sub: ['youngman'], size: 'FS'},
    {at: T('fim', 'dele:') + 0.2, dur: 2.0, curve: 'suave', look: [-6.27, 0.98, 0.1], az: 0, el: 12, d: 4.4, fov: 44, sub: ['youngman', 'heroi3'], size: 'MS'},
    {at: 63.62, dur: 1.6, curve: 'suave', look: [-6.27, 0.98, 0.1], az: -5, el: 11, d: 4.1, fov: 44, sub: ['youngman', 'heroi3'], size: 'MS'}]},
];
export const NUM = N0;
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
