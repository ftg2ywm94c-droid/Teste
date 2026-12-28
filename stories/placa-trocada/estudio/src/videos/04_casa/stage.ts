// QUADROS DE TESTE das peças novas (etapa 1 do plano). A encenação completa entra na etapa 2.
import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import type {PersonP} from '../../engine/chars/rig';
import type {Who} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {PX, R1, CORES, COMPRADORES, SEATT, VOLT, type V3} from './world';
export {TOTAL, shotAt};
export type Held = {who: Who; hand: 'L' | 'R' | 'LR'; kind: 'chave' | 'dinheiro' | 'livro' | 'mala'; n?: number; rz?: number; k?: number};
export type Cam = {p: V3; ry: number; col: string; spin: number; grip?: number[]};
export type World = {porta: number; ponte: number; acende: number; numeros: boolean; barco: boolean; caminhoes: Cam[]; vende: V3 | null; held: Held[]};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: (CarP & {plate?: string; grip?: number[]})[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; w: World};
/** ponto do caminhão (local) no mundo */
export const noCam = (c: Cam, l: V3): V3 => { const a = c.ry; return [c.p[0] + l[0] * Math.cos(a) + l[2] * Math.sin(a), c.p[1] + l[1], c.p[2] - l[0] * Math.sin(a) + l[2] * Math.cos(a)]; };
const aro = (c: Cam, a: number): V3 => noCam(c, [VOLT[0] + 0.18 * Math.cos(a) * 0.52, VOLT[1] + 0.18 * Math.cos(a) * 0.85, 0.18 * Math.sin(a)]);
export const GRIP = [-0.75, 0.75];
/** motorista: quadril no assento, mãos no aro */
export const motorista = (c: Cam, who: Who, view: 'side' | 'front', dir: 1 | -1 = 1): PersonP => { const q = noCam(c, [SEATT[0], SEATT[1] - 0.495, 0]); return {who, p: q, sit: true, inCar: true, view, dir, act: 'idle', expr: 'happy', reach: {L: aro(c, GRIP[0]), R: aro(c, GRIP[1])}} as PersonP; };
export function stage(f: number): Stage {
  const n = shotAt(f).name, P: PersonP[] = [];
  const w: World = {porta: 0, ponte: 12, acende: 0, numeros: false, barco: false, caminhoes: [], vende: null, held: []}; const cars: Stage['cars'] = [];
  if (n === 'venda') { w.ponte = 5; w.vende = [15.55, 0, 0.75]; w.porta = 1;
    P.push({who: 'youngman', p: [16.05, 0, 1.35], act: 'idle', expr: 'grin', gaze: 'cam', reach: {R: [16.5, 0.86, 1.6], L: [15.78, 0.62, 1.5]}}, {who: 'goldman', p: [17.25, 0, 1.4], act: 'idle', expr: 'happy', gaze: [16.05, 1, 1.35], reach: {L: [16.85, 0.62, 1.66]}});
    w.held.push({who: 'youngman', hand: 'R', kind: 'chave', n: 1, k: 1.25}, {who: 'goldman', hand: 'L', kind: 'dinheiro', n: 8}); }
  if (n === 'ponte' || n === 'chaves') { w.ponte = 6.0; COMPRADORES.slice(0, 7).forEach((who, i) => { const x = PX - 3.3 + i * 1.1, z = 21.6 + (i % 2) * 0.35; P.push({who, p: [x, 0, z], act: 'idle', expr: i % 3 ? 'happy' : 'neutral', gaze: 'cam', reach: {R: [x - 0.42, 0.62, z - 0.1]}}); w.held.push({who, hand: 'R', kind: 'chave', n: i + 1}); }); }
  if (n === 'riqueza') { w.ponte = 6; w.barco = true; P.push({who: 'youngman', p: [10.25, 0.05, 11.2], act: 'proud', expr: 'smug', gaze: 'cam'} as PersonP); }
  if (n === 'buzinas') { const c: Cam = {p: [PX, 0, 14.2], ry: 0, col: CORES[1], spin: 0, grip: GRIP}; c.p = [PX, 0, 6.6]; w.caminhoes.push(c); P.push(motorista(c, 'pescador', 'side')); }
  if (n === 'caminhoes') { w.porta = 1; for (let i = 0; i < 5; i++) { const c: Cam = {p: [PX, 0, 11.4 + i * 5.3], ry: Math.PI / 2, col: CORES[i], spin: 0, grip: GRIP}; w.caminhoes.push(c); P.push(motorista(c, COMPRADORES[i], 'front')); }
    P.push({who: 'youngman', p: [PX, 0, 0.75], act: 'idle', expr: 'shock', gaze: 'cam'}); }
  if (n === 'livro') { P.push({who: 'cop', p: [PX, 0, 2.2], act: 'idle', expr: 'neutral', gaze: 'cam', reach: {L: [PX - 0.3, 0.47, 2.3], R: [PX + 0.3, 0.47, 2.3]}}, {who: 'youngman', p: [PX + 1.2, 0, 1.6], act: 'idle', expr: 'worried', gaze: [PX, 0.8, 2.2], reach: {R: [PX + 1.62, 0.5, 1.7]}}); w.held.push({who: 'cop', hand: 'LR', kind: 'livro', n: 12, k: 0.6}, {who: 'youngman', hand: 'R', kind: 'mala'}); w.ponte = 12; w.numeros = true; w.acende = 12; }
  if (n === 'virada') { w.numeros = true; w.porta = 1; P.push({who: 'youngman', p: [PX, 0, 0.8], act: 'idle', expr: 'shock', gaze: 'cam'}); }
  void R1; autoGaze(P, []);
  return {people: P, carts: [], extra: [], cars, meters: [], things: {}, clock: 10, nStoryCars: 0, w};
}
