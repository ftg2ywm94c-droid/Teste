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
    {at: 0, dur: 0, look: [-4.3, 1.0, 0.4], az: -33, el: 16, d: 4.7, fov: 46, sub: ['heroi'], size: 'WS'},
    {at: T('mesa', 'contratou') + 0.1, dur: 2.7, curve: 'suave', look: [-4.45, 0.98, 0.5], az: -24, el: 12, d: 3.5, fov: 46, sub: ['heroi'], size: 'MS'},
    {at: R.chuva, dur: 1.6, curve: 'suave', look: [-4.5, 0.96, 0.5], az: -20, el: 12, d: 3.3, fov: 46, sub: ['heroi'], size: 'MS'}]},
  {name: 'chuva', t0: R.chuva, poses: [
    {at: R.chuva, dur: 0, look: [-7.3, 1.1, -1.8], az: 23, el: 13, d: 6.74, fov: 44, sub: ['heroi'], size: 'WS'},
    {at: T('chuva', 'falar.') + 0.1, dur: 3.75, curve: 'suave', look: [-6.7, 1.02, 0.1], az: -8, el: 14, d: 4.38, fov: 44, sub: ['heroi'], size: 'FS'},
    {at: T('chuva', 'atrasado!"'), dur: 4.49, curve: 'suave', look: [-6.27, 0.98, 0.1], az: -4, el: 13, d: 3.94, fov: 44, sub: ['heroi', 'chefe'], size: 'MS'},
    {at: T('chuva', 'olhou') + 0.5, dur: 3.01, curve: 'suave', look: [-6.45, 1.0, 0.15], az: 8, el: 9, d: 3.28, fov: 44, sub: ['heroi'], size: 'MS'},
    {at: T('chuva', 'sentou.') + 0.3, dur: 2.52, curve: 'suave', look: [-4.75, 0.92, 0.6], az: 13, el: 18, d: 3.7, fov: 44, sub: ['heroi'], size: 'FS'},
    {at: R.anos, dur: 2, curve: 'suave', look: [-4.7, 0.92, 0.6], az: -3, el: 14, d: 3.25, fov: 44, sub: ['heroi'], size: 'FS'}]},
  {name: 'anos', t0: R.anos, poses: [
    {at: R.anos, dur: 0, look: [-4.5, 1.05, 0.5], az: 10, el: 13, d: 4.81, fov: 44, sub: ['heroi'], size: 'FS'},
    {at: T('anos', 'mesa.') + 0.1, dur: 2.78, curve: 'suave', look: [-4.5, 1.0, 0.6], az: 3, el: 12, d: 4.18, fov: 44, sub: ['heroi'], size: 'FS'},
    {at: T('anos', 'crachá.') + 0.1, dur: 3.15, curve: 'suave', look: [-4.5, 0.95, 0.6], az: -2, el: 9, d: 3.86, fov: 44, sub: ['heroi'], size: 'MS'},
    {at: T('anos', 'aniversário.') + 0.2, dur: 3.32, curve: 'suave', look: [-4.55, 0.95, 0.6], az: -1, el: 14, d: 5.48, fov: 44, sub: ['heroi2'], size: 'FS'},
    {at: T('cafe', 'aqui?"'), dur: 4.75, curve: 'suave', look: [-3.9, 0.92, 1.1], az: -4, el: 16, d: 6, fov: 44, sub: ['heroi2', 'woman'], size: 'FS'},
    {at: T('cafe', 'fazer."') + 0.1, dur: 3.3, curve: 'suave', look: [-4.3, 0.95, 0.9], az: -4, el: 15, d: 5.02, fov: 44, sub: ['heroi2'], size: 'MS'},
    {at: R.faztudo, dur: 1.6, curve: 'suave', look: [-4.35, 0.95, 0.9], az: -7, el: 13, d: 4.5, fov: 44, sub: ['heroi2'], size: 'MS'}]},
  {name: 'faztudo', t0: R.faztudo, poses: [
    {at: R.faztudo, dur: 0, look: [-1.95, 0.95, 1.0], az: 24, el: 15, d: 5.3, fov: 44, sub: ['heroi2'], size: 'FS'},
    {at: T('faztudo', 'máquina,'), dur: 1.9, curve: 'suave', look: [-2.0, 0.92, 1.0], az: 17, el: 11, d: 4.43, fov: 44, sub: ['heroi2'], size: 'FS'}]},
  {name: 'papel', t0: T('faztudo', 'achava') - 0.16, poses: [
    {at: T('faztudo', 'achava') - 0.16, dur: 0, look: [0.55, 0.9, 1.2], az: -12, el: 15, d: 4.9, fov: 44, sub: ['heroi2'], size: 'FS'},
    {at: T('faztudo', 'perdido,') + 0.15, dur: 2.06, curve: 'pico', look: [0.55, 0.95, 1.3], az: -5, el: 11, d: 3.9, fov: 44, sub: ['heroi2'], size: 'FS'}]},
  {name: 'cliente', t0: T('faztudo', 'acalmava') - 0.12, poses: [
    {at: T('faztudo', 'acalmava') - 0.12, dur: 0, look: [4.1, 0.98, 1.2], az: 19, el: 15, d: 5.6, fov: 44, sub: ['heroi2', 'rancher'], size: 'FS'},
    {at: T('faztudo', 'furioso.') + 0.2, dur: 1.59, curve: 'pico', look: [4.1, 0.98, 1.2], az: -4, el: 8, d: 4.18, fov: 44, sub: ['heroi2', 'rancher'], size: 'FS'}]},
  {name: 'diretor', t0: R.diretor, poses: [
    {at: R.diretor, dur: 0, look: [3.3, 1.05, 0.3], az: -10, el: 15, d: 6.08, fov: 46, sub: ['heroi2', 'chefe'], size: 'WS'},
    {at: T('diretor', 'diretor.'), dur: 3.07, curve: 'suave', look: [3.75, 1.02, 0.8], az: -14, el: 13, d: 4.48, fov: 44, sub: ['heroi2', 'chefe'], size: 'MS'},
    {at: T('diretor', 'Abriram') - 0.08, dur: 2.4, curve: 'suave', look: [3.78, 1.0, 0.85], az: -6, el: 10, d: 4.15, fov: 44, sub: ['heroi2', 'chefe'], size: 'MS'}]},
  {name: 'arquivo', t0: T('diretor', 'Abriram') - 0.08, poses: [
    {at: T('diretor', 'Abriram') - 0.08, dur: 0, look: [6.25, 1.0, -2.2], az: -18, el: 28, d: 7.06, fov: 44, sub: ['professora', 'prop:arquivo'], size: 'FS'},
    {at: T('diretor', 'Nada.') + 0.1, dur: 2.83, curve: 'suave', look: [6.3, 1.0, -2.2], az: -6, el: 38, d: 6.38, fov: 44, sub: ['professora', 'prop:arquivo'], size: 'FS'},
    {at: T('diretor', 'inteiro.') + 0.5, dur: 2.99, curve: 'suave', look: [6.35, 0.95, -2.2], az: -2, el: 44, d: 6.28, fov: 44, sub: ['professora', 'prop:arquivo'], size: 'FS'},
    {at: T('pergunta', 'sem') + 0.35, dur: 2.95, curve: 'suave', look: [4.5, 1.0, 0.1], az: -1, el: 10, d: 4.78, fov: 46, sub: ['heroi2', 'professora'], size: 'WS'},
    {at: T('chave', 'chave') + 0.1, dur: 4.46, curve: 'suave', look: [4.05, 0.98, 1.0], az: 1, el: 5, d: 3.38, fov: 44, sub: ['heroi2'], size: 'CU'},
    {at: R.predio, dur: 3, curve: 'suave', look: [4.02, 1.0, 1.0], az: -1, el: 9, d: 2.79, fov: 44, sub: ['heroi2'], size: 'CU'}]},
  {name: 'predio', t0: R.predio, poses: [
    {at: R.predio, dur: 0, look: [0.1, 1.15, 6.4], az: -4, el: 7, d: 3.6, fov: 46, sub: ['heroi'], size: 'MS'},
    {at: T('predio', 'chuva,') + 0.2, dur: 2.2, curve: 'suave', look: [0.05, 2.25, 6.2], az: 5, el: 5, d: 10.6, fov: 50, sub: ['prop:predio'], size: 'WS'},
    {at: R.casa, dur: 2.9, curve: 'suave', look: [0.05, 2.55, 6.2], az: 9, el: 6, d: 12.2, fov: 50, sub: ['prop:predio'], size: 'WS'}]},
  {name: 'casa', t0: R.casa, poses: [
    {at: R.casa, dur: 0, look: [0.1, 1.0, 0.1], az: -14, el: 13, d: 4.9, fov: 44, sub: ['heroi'], size: 'WS'},
    {at: T('casa', 'ele.'), dur: 2.3, curve: 'suave', look: [0.05, 0.92, 0.15], az: -5, el: 12, d: 3.9, fov: 44, sub: ['heroi'], size: 'FS'}]},
  {name: 'ali', t0: R.ali, poses: [
    {at: R.ali, dur: 0, look: [-4.5, 0.98, 0.5], az: -14, el: 12, d: 3.5, fov: 46, sub: ['heroi2'], size: 'MS'},
    {at: R.fim, dur: 2.9, curve: 'suave', look: [-3.95, 1.0, 0.4], az: -22, el: 15, d: 5.2, fov: 46, sub: ['heroi2'], size: 'FS'}]},
  {name: 'fim', t0: R.fim, poses: [
    {at: R.fim, dur: 0, look: [-7.2, 1.1, -1.7], az: 19, el: 14, d: 6.42, fov: 44, sub: ['youngman'], size: 'WS'},
    {at: T('fim', 'velho') + 0.1, dur: 3.62, curve: 'suave', look: [-6.5, 1.02, 0.1], az: 7, el: 14, d: 4.38, fov: 44, sub: ['youngman'], size: 'FS'},
    {at: T('fim', 'dele:') + 0.2, dur: 2.53, curve: 'suave', look: [-6.27, 0.98, 0.1], az: 4, el: 14, d: 4.37, fov: 44, sub: ['youngman', 'heroi3'], size: 'MS'},
    {at: 63.62, dur: 2.87, curve: 'suave', look: [-6.27, 0.98, 0.1], az: -12, el: 9, d: 3.89, fov: 44, sub: ['youngman', 'heroi3'], size: 'MS'}]},
];
export const NUM = N0;
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
