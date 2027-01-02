// Câmera NUMÉRICA: cada movimento tem chegada (s), duração (s), curva nomeada e a pose de chegada.
import type {Take, Kick, Whip, Flash, Props} from '../../engine/camera/takes_api';
import {encadeia, type NTake} from '../../engine/camera/numcam';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {lojaS: [[0, 1.8, 4.2], [2.4, 1.8, 0.1]], lojaC: [[0, 1.8, 13.9], [2.4, 1.8, 0.1]], fabrica: [[0, 3, 0], [4, 3, 0.1]], vale: [[-0.75, 0.98, 6.26], [0.2, 0.15, 0.02]], carro: [[-0.6, 0.6, 10.25], [2, 0.6, 0.7]]};
export const TAKES: Take[] = [];
export const N0: NTake[] = [
  {name: 'sol', t0: 0, poses: [
    {at: 0, dur: 0, look: [0.1, 1.55, 5.9], az: -12, el: 11, d: 6.1, fov: 48, sub: ['sol'], size: 'WS'},
    {at: T('sol', 'sol.') + 0.1, dur: 1.9, curve: 'suave', look: [0.15, 1.2, 6.0], az: 4, el: 10, d: 4.3, fov: 46, sub: ['sol'], size: 'FS'},
    {at: T('sol', 'loja.') + 0.1, dur: 2.9, curve: 'suave', look: [0.1, 1.3, 4.8], az: 10, el: 8, d: 4.6, fov: 46, sub: ['sol'], size: 'FS'}]},
  {name: 'riso', t0: R.riso, poses: [
    {at: R.riso, dur: 0, look: [-0.35, 1.15, 6.1], az: 20, el: 13, d: 5.9, fov: 46, sub: ['cop', 'sol'], size: 'WS'},
    {at: T('riso', 'moeda,'), dur: 2.2, curve: 'suave', look: [-0.08, 1.02, 5.8], az: 8, el: 11, d: 3.3, fov: 44, sub: ['sol', 'woman'], size: 'MS'},
    {at: T('riso', 'sorria.'), dur: 2.0, curve: 'suave', look: [0.25, 1.2, 5.4], az: -3, el: 8, d: 2.9, fov: 42, sub: ['sol'], size: 'MS'}]},
  {name: 'rival', t0: R.rival, poses: [
    {at: R.rival, dur: 0, look: [0.3, 1.25, 5.3], az: 14, el: 11, d: 3.6, fov: 46, sub: ['sol'], size: 'FS'},
    {at: T('rival', 'rival') + 0.3, dur: 1.75, curve: 'pico', arc: -0.45, look: [0.1, 1.55, 12.9], az: 168, el: 10, d: 5.3, fov: 46, sub: ['rival'], size: 'FS'},
    {at: T('rival', 'dez.'), dur: 3.2, curve: 'suave', look: [0.12, 1.2, 13.0], az: 184, el: 8, d: 3.5, fov: 44, sub: ['rival'], size: 'MS'}]},
  {name: 'rico', t0: R.rico, poses: [
    {at: R.rico, dur: 0, look: [-0.5, 1.15, 12.5], az: 160, el: 14, d: 5.0, fov: 46, sub: ['rival', 'woman'], size: 'FS'},
    {at: T('rico', 'fila.') + 0.3, dur: 1.9, curve: 'suave', look: [-1.3, 0.95, 12.2], az: 140, el: 16, d: 6.6, fov: 46, sub: ['woman', 'cop'], size: 'FS'}]},
  {name: 'luxo', t0: T('rico', 'trocou') - 0.1, poses: [
    {at: T('rico', 'trocou') - 0.1, dur: 0, look: [0.05, 1.05, 9.3], az: 158, el: 9, d: 3.3, fov: 50, sub: ['rival'], size: 'FS'},
    {at: T('rico', 'carro') + 0.2, dur: 1.5, curve: 'suave', look: [-0.3, 0.98, 9.45], az: 150, el: 11, d: 3.95, fov: 54, sub: ['rival2'], size: 'FS'},
    {at: T('rico', 'dentes.') + 0.35, dur: 0.75, curve: 'pico', look: [0, 1.15, 9.3], az: 174, el: 7, d: 2.0, fov: 42, sub: ['rival2'], size: 'CU'}]},
  {name: 'provoca', t0: R.provoca, poses: [
    {at: R.provoca, dur: 0, look: [0.05, 1.35, 13.0], az: 196, el: 9, d: 4.6, fov: 46, sub: ['rival2'], size: 'FS'},
    {at: T('provoca', '"Aprende,') + 0.1, dur: 1.5, curve: 'suave', look: [0.1, 1.3, 12.95], az: 184, el: 8, d: 2.9, fov: 44, sub: ['rival2'], size: 'MS'},
    {at: T('provoca', 'Guarda-chuva') + 0.5, dur: 1.5, curve: 'pico', arc: -0.45, look: [-0.9, 1.05, 4.9], az: 12, el: 10, d: 3.3, fov: 44, sub: ['sol'], size: 'MS'},
    {at: R.mes, dur: 1.9, curve: 'suave', look: [-0.98, 1.05, 4.9], az: 2, el: 9, d: 2.7, fov: 44, sub: ['sol'], size: 'MS'}]},
  {name: 'mes', t0: R.mes, poses: [
    {at: R.mes, dur: 0, look: [-0.3, 1.2, 12.5], az: 166, el: 13, d: 5.0, fov: 46, sub: ['rival2', 'woman'], size: 'FS'},
    {at: T('mes', 'dia.'), dur: 2.0, curve: 'suave', look: [-1.0, 0.9, 12.0], az: 146, el: 17, d: 6.0, fov: 46, sub: ['woman', 'cop'], size: 'FS'},
    {at: T('mes', 'mês.') + 0.2, dur: 1.9, curve: 'suave', look: [-0.5, 0.75, 9.8], az: 142, el: 20, d: 5.6, fov: 48, sub: ['woman'], size: 'WS'}]},
  {name: 'acaba', t0: R.acaba, poses: [
    {at: R.acaba, dur: 0, look: [0, 1.3, 13.0], az: 172, el: 10, d: 4.5, fov: 46, sub: ['rival2'], size: 'FS'},
    {at: T('acaba', 'acabou.') + 0.2, dur: 1.2, curve: 'pico', look: [0, 1.2, 13.0], az: 182, el: 8, d: 3.3, fov: 46, sub: ['rival2'], size: 'MS'}]},
  {name: 'fabrica', t0: R.fabrica, poses: [
    {at: R.fabrica, dur: 0, look: [-0.2, 2.1, 2.2], az: 14, el: 7, d: 7.6, fov: 48, sub: ['mechanic'], size: 'FS'},
    {at: T('fabrica', 'parou.') + 0.2, dur: 2.0, curve: 'suave', look: [0, 3.3, 0.6], az: 3, el: 9, d: 11.6, fov: 48, sub: ['prop:fabrica'], size: 'WS'}]},
  {name: 'abre', t0: R.abre, poses: [
    {at: R.abre, dur: 0, look: [0, 1.5, 5.0], az: -14, el: 11, d: 5.6, fov: 48, sub: ['prop:lojaS'], size: 'WS'},
    {at: T('abre', 'abriu.') + 0.5, dur: 1.5, curve: 'suave', look: [0.2, 1.3, 4.8], az: -2, el: 9, d: 4.4, fov: 46, sub: ['sol'], size: 'FS'},
    {at: T('abre', 'entregou.') + 0.1, dur: 2.6, curve: 'suave', look: [-0.4, 1.15, 5.6], az: 9, el: 9, d: 4.1, fov: 46, sub: ['sol', 'woman'], size: 'MS'}]},
  {name: 'papel', t0: R.papel, poses: [
    {at: R.papel, dur: 0, look: [-0.75, 0.98, 6.15], az: 9, el: 6, d: 2.3, fov: 42, sub: ['woman', 'prop:vale'], size: 'CU'},
    {at: T('papel', '"Vale') + 0.1, dur: 1.9, curve: 'suave', look: [-0.75, 0.84, 6.25], az: 1, el: 4, d: 1.45, fov: 40, sub: ['prop:vale'], size: 'ECU'},
    {at: T('papel', 'faltar."') + 0.5, dur: 1.5, curve: 'pico', look: [0.05, 1.35, 5.8], az: -3, el: 9, d: 6.0, fov: 52, sub: ['sol', 'woman'], size: 'WS'}]},
  {name: 'carroca', t0: R.carroca, poses: [
    {at: R.carroca, dur: 0, look: [1.0, 1.35, 2.5], az: -10, el: 10, d: 7.0, fov: 48, sub: ['sol'], size: 'WS'},
    {at: T('carroca', 'guarda-chuva.') + 0.1, dur: 2.2, curve: 'suave', look: [0.75, 1.1, 2.6], az: -3, el: 11, d: 6.6, fov: 46, sub: ['sol'], size: 'FS'},
    {at: R.porao, dur: 2.2, curve: 'suave', look: [-0.35, 1.05, 2.6], az: 6, el: 10, d: 6.3, fov: 46, sub: ['sol'], size: 'FS'}]},
  {name: 'porao', t0: R.porao, poses: [
    {at: R.porao, dur: 0, look: [0.4, 1.15, 0], az: -12, el: 7, d: 3.0, fov: 46, sub: ['sol'], size: 'FS'},
    {at: T('porao', 'porão.') + 0.15, dur: 1.7, curve: 'suave', look: [0.35, 1.2, -0.3], az: 7, el: 10, d: 4.1, fov: 52, sub: ['sol'], size: 'FS'}]},
  {name: 'fim', t0: R.fim, poses: [
    {at: R.fim, dur: 0, look: [-0.3, 1.15, 7.2], az: 42, el: 14, d: 6.0, fov: 48, sub: ['rival2', 'sol'], size: 'WS'},
    {at: T('fim', '"Me'), dur: 2.3, curve: 'suave', look: [-0.2, 1.1, 5.7], az: 22, el: 9, d: 4.5, fov: 46, sub: ['rival2', 'sol'], size: 'MS'},
    {at: T('fim', 'céu:') + 0.1, dur: 1.7, curve: 'suave', look: [-0.7, 1.15, 5.1], az: 8, el: 5, d: 3.0, fov: 44, sub: ['sol'], size: 'MS'},
    {at: T('fim', 'sol."') + 0.2, dur: 2.2, curve: 'suave', look: [-0.14, 1.1, 5.5], az: 1, el: 8, d: 5.0, fov: 46, sub: ['rival2', 'sol'], size: 'MS'}]},
];
export const NUM = N0.map((k) => encadeia([k], k.name === 'papel' ? 1.8 : k.name === 'luxo' ? 1.0 : 1.4)[0]);
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
