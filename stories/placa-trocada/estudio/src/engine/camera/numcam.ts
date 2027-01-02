// PLACA: câmera numérica. Pose = ponto mirado + azimute + elevação + distância + fov. Os movimentos SOMAM (cada um pode começar
// antes de o anterior terminar), então a velocidade não zera entre eles. Curvas nomeadas do projeto (cubic-bezier).
import type {Size} from './takes_api';
type V3 = [number, number, number];
export type Curve = 'pico' | 'suave' | 'freio';
export const CURVES: Record<Curve, [number, number, number, number]> = {pico: [0.825, 0, 0.15, 1], suave: [0.695, 0, 0.29, 1], freio: [0.35, 0, 0, 1]};
export type NPose = {at: number; dur: number; curve?: Curve; /** arco (m): sobe e desce no meio do movimento */ arc?: number; /** recuo (m) no meio do movimento: a câmera se afasta da fachada e volta */ rec?: number; look: V3; az: number; el: number; d: number; fov?: number; sub: string[]; size: Size};
/** PLACA: sobreposição automática: começa `ov` s antes de o movimento anterior chegar; no início do take, já entra andando */
export const encadeia = (N: NTake[], ov = 1.0): NTake[] => N.map((k) => ({...k, poses: k.poses.map((p, i) => (i ? {...p, dur: Math.max(p.dur, p.at - k.poses[i - 1].at + ov)} : p))}));
export type NTake = {name: string; t0: number; poses: NPose[]; follow?: (t: number) => V3; drift?: number; /** PROMO 2: tomada contínua dividida em várias cenas: início e fim da tomada inteira */ ini?: number; fim?: number};
export function bez(c: Curve, x: number) { if (x <= 0) return 0; if (x >= 1) return 1; const [a, b, p, q] = CURVES[c]; let lo = 0, hi = 1, s = x;
  for (let i = 0; i < 40; i++) { s = (lo + hi) / 2; const X = 3 * (1 - s) * (1 - s) * s * a + 3 * (1 - s) * s * s * p + s * s * s; if (X < x) lo = s; else hi = s; } return 3 * (1 - s) * (1 - s) * s * b + 3 * (1 - s) * s * s * q + s * s * s; }
/** soma dos movimentos + deriva contínua (escala 1.00 -> drift ao longo do take; ritmo ondulado, nunca linear nem parado) */
export function numPose(tk: NTake, t: number, t1: number) {
  const P = tk.poses, p0 = P[0], v = [...p0.look, p0.az, p0.el, Math.log(p0.d), Math.log(Math.tan((p0.fov ?? 40) * Math.PI / 360))]; let lift = 0, rec = 0, f0 = p0.fov ?? 40, prev = [...v];
  for (let i = 1; i < P.length; i++) { const p = P[i], fv = p.fov ?? f0, q = [...p.look, p.az, p.el, Math.log(p.d), Math.log(Math.tan(fv * Math.PI / 360))], e = bez(p.curve ?? 'suave', (t - (p.at - p.dur)) / p.dur); for (let k = 0; k < 7; k++) v[k] += (q[k] - prev[k]) * e; lift += (p.arc ?? 0) * Math.sin(Math.PI * e) ** 2; rec += (p.rec ?? 0) * Math.abs(Math.sin(Math.PI * e)) ** 0.6; prev = q; f0 = fv; }
  t1 = tk.fim ?? t1; const t00 = tk.ini ?? tk.t0, T = Math.max(1, t1 - t00), u = (t - t00) / T, n = Math.max(1, Math.round(T / 2.6)), w = u + 0.35 * Math.sin(2 * Math.PI * n * u) / (2 * Math.PI * n);
  v[5] -= Math.log(tk.drift ?? 1.1) * (w - 0.5); if (tk.drift !== 1) v[3] += 2.2 * Math.sin(2 * Math.PI * (t - t00) / 7.3 + 0.8);
  if (tk.fim) { const w0 = 2 * Math.PI * (t - t00) / T; v[3] += 2.0 * Math.sin(6 * w0); v[5] += 0.035 * Math.sin(5 * w0); }   // deriva que fecha o laço
  const F = tk.follow?.(t) ?? [0, 0, 0], az = v[3] * Math.PI / 180, el = v[4] * Math.PI / 180, d = Math.exp(v[5]) + rec, look: V3 = [v[0] + F[0], v[1] + F[1], v[2] + F[2]];
  return {look, p: [look[0] + d * Math.sin(az) * Math.cos(el), look[1] + d * Math.sin(el) + lift, look[2] + d * Math.cos(az) * Math.cos(el)] as V3, az: v[3], el: v[4], d, fov: 2 * Math.atan(Math.exp(v[6])) * 180 / Math.PI};
}
/** pose ativa e se a câmera está no meio de um movimento (progresso 2 % .. 98 %) */
export function numState(tk: NTake, t: number) { let j = 0, moving = false; for (let i = 1; i < tk.poses.length; i++) { const p = tk.poses[i], e = bez(p.curve ?? 'suave', (t - (p.at - p.dur)) / p.dur); if (e > 0.02) { j = i; moving = e < 0.98; } } return {j, moving}; }
