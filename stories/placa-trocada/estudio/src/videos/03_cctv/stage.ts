import {TOTAL, shotAt} from '../../engine/core/clock';
import {seq} from '../../engine/chars/rig';
import type {Stage} from '../02_placa/stage';
import {CAR_ELE, CAR_VIZ, RED, TEAL, P_VIZ} from '../02_placa/world';
export {TOTAL, shotAt}; export type {Stage};
const sm = (u: number) => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); }, L = (a: number, b: number, u: number) => a + (b - a) * u;
export function stage(f: number): Stage {
  const t = f / 30, u = sm(t / 1.6), x = L(21.9, 24.75, u), z = L(1.6, 0.42, u), dist = u * Math.hypot(2.85, 1.18), sol = sm((t - 1.7) / 0.4), tem = sm((t - 2.7) / 0.3), ch = sm((t - 3.35) / 0.3), z2 = 0.5;
  void z2; const work = 0.05 * Math.sin(t * 15) * sol * (1 - tem);
  return {people: [{who: 'youngman', p: [x, 0, z], dist, ...seq(f, [[0, 'walk', 'smirk'], [48, 'idle', 'neutral'], [84, 'idle', 'smirk'], [150, 'idle', 'grin']]), gaze: t < 3.2 ? [24.5, 0.6, -0.4] : 'cam',
    reach: {L: [x + 0.48, L(0.75 + work, 1.05, ch), z], R: [x - 0.14, L(0.5, 0.68, tem), z - 0.05]}}],
    carts: [], extra: [], meters: [], things: {}, clock: 2, nStoryCars: 2,
    cars: [{p: CAR_ELE, ry: -Math.PI / 2, col: RED, spin: 0}, {p: CAR_VIZ, ry: -Math.PI / 2, col: TEAL, spin: 0}],
    w: {open: 1, doorV: 0, doorE: 0, night: 1, boxE: 0, boxV: 0, env: [], flash: [0, 0, 0], visto: [], tv: -1, cash: 0, assina: 0,
      held: [{who: 'youngman', hand: 'L', kind: 'chave', rz: -0.35 * ch}, ...(t > 2.7 ? [{who: 'youngman' as const, hand: 'R' as const, kind: 'placa' as const, txt: P_VIZ}] : [])]}};
}
