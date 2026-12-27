// PLACA: busca só nos números livres (azimute ±7°, elevação ±2°, sobreposição 0,3-1,3 s) para a câmera nunca parar. Enquadramento (ponto, distância, fov) não muda.
import {numPose} from '../camera/numcam';
import * as STK from '@story/takes';
import {stage} from '@story/stage';
import {END_REAL} from '@story/timeline';
const N0 = (STK as any).N0 as any[], R = Math.PI / 180; let seed = Number(process.env.SEED ?? 7); const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
export function razao(tk: any, t1: number, h = 1 / 30) { const q = (t: number) => { const z = numPose(tk, t, t1), F = tk.follow?.(t) ?? [0, 0, 0]; return [z.look[0] - F[0], z.look[1] - F[1], z.look[2] - F[2], z.az * R, z.el * R, Math.log(z.d), Math.log(Math.tan(z.fov * R / 2))]; };
  const v: number[] = []; let a = q(tk.t0 + h / 2); for (let t = tk.t0 + h; t < t1 - h; t += h) { const b = q(t + h / 2); v.push(Math.hypot(...a.map((x, k) => (x - b[k]) / (k < 3 ? Math.exp(b[5]) : 1))) / h); a = b; }
  const pk: number[] = []; for (let j = 2; j < v.length - 2; j++) if (v[j] >= v[j - 1] && v[j] >= v[j + 1] && v[j] > 0.12) pk.push(j); let m = 9; const all: number[] = [];
  for (let j = 0; j + 1 < pk.length; j++) { if ((pk[j + 1] - pk[j]) * h < 0.4) continue; const r = Math.min(...v.slice(pk[j], pk[j + 1])) / Math.min(v[pk[j]], v[pk[j + 1]]); all.push(r); m = Math.min(m, r); }
  return {m, s: m + 0.05 * all.reduce((x, y) => x + Math.min(y, 0.2), 0) + 0.3 * Math.min(0.05, Math.min(...v))}; }
// VIS=quem,ini,fim: quem fala tem de ficar dentro do quadro (|x| < 0,7 da meia largura) enquanto fala
const VIS = process.env.VIS?.split(','), alvo: [number, number, number][] = [];
if (VIS) for (let t = +VIS[1]; t <= +VIS[2]; t += 0.1) { const c = stage(t * 30).people.find((p: any) => p.who === VIS[0]); if (c) alvo.push([t, c.p[0], c.p[2]]); }
const fora = (tk: any, t1: number) => { let m = 0; for (const [t, x, z] of alvo) { const q = numPose(tk, t, t1), a = q.az * R, dx = x - q.look[0], dz = z - q.look[2], pr = q.d - (dx * Math.sin(a) + dz * Math.cos(a)); m = Math.max(m, Math.abs((dx * Math.cos(a) - dz * Math.sin(a)) / (pr * Math.tan(q.fov * R / 2) * 9 / 16))); } return m; };
const nota = (tk: any, t1: number) => { const r = razao(tk, t1), f = fora(tk, t1); return {m: r.m, f, s: r.s - 2 * Math.max(0, f - 0.7)}; };
const IT = Number(process.env.IT ?? 6000), only = process.env.TK;
N0.forEach((k, i) => { if (only && k.name !== only) return; const t1 = i + 1 < N0.length ? N0[i + 1].t0 : END_REAL;
  const mk = (g: number[]) => ({...k, poses: k.poses.map((p: any, j: number) => ({...p, az: Math.round(p.az + g[j * 3]), el: Math.round(p.el + g[j * 3 + 1]), dur: j ? +(p.at - k.poses[j - 1].at + g[j * 3 + 2]).toFixed(2) : 0, d: +(p.d * (1 + (g[k.poses.length * 3 + j] ?? 0))).toFixed(2)}))});
  let g = k.poses.flatMap(() => [0, 0, 1.1]).concat(k.poses.map(() => 0)), best = nota(mk(g), t1);
  for (let it = 0; it < IT; it++) { const c = g.slice(); for (let r = 0; r < 1 + 2 * rnd(); r++) { const j = Math.floor(rnd() * k.poses.length), w = Math.floor(rnd() * 4), e = it < IT / 2 ? 1 : 0.35; if (w === 0) c[j * 3] = Math.max(-7, Math.min(7, c[j * 3] + (rnd() - 0.5) * 9 * e)); if (w === 1) c[j * 3 + 1] = Math.max(-2, Math.min(2, c[j * 3 + 1] + (rnd() - 0.5) * 3 * e)); if (w === 3) { const q = k.poses.length * 3 + j; c[q] = Math.max(-0.05, Math.min(0.12, c[q] + (rnd() - 0.5) * 0.12 * e)); } if (w === 2) c[j * 3 + 2] = Math.max(0.3, Math.min(1.3, c[j * 3 + 2] + (rnd() - 0.5) * e)); }
    const s = nota(mk(c), t1); if (s.s > best.s) { best = s; g = c; } }
  console.log(JSON.stringify({name: k.name, m: +(best.m).toFixed(3), fora: +best.f.toFixed(2), poses: mk(g).poses.map((p: any) => [p.az, p.el, p.dur, p.d])})); });
