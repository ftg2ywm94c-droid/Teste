// varre só as durações de um plano (TK) para a velocidade mínima entre picos passar de 10 %, mudando o mínimo
import {N0} from '@story/takes'; import {END_REAL} from '@story/timeline'; import {razao} from './afina';
const i = N0.findIndex((k) => k.name === process.env.TK), k = N0[i], t1 = i + 1 < N0.length ? N0[i + 1].t0 : END_REAL, d0 = k.poses.map((p) => p.dur); let s = 11; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
const mk = (d: number[]) => ({...k, poses: k.poses.map((p, j) => ({...p, dur: d[j]}))}), cu = (d: number[]) => { const m = Math.min(razao(mk(d), t1).m, 0.14); return m * 10 - 0.35 * d.reduce((a, x, j) => a + Math.abs(x - d0[j]), 0); };
let b = d0, B = cu(b); for (let n = 0; n < 5000; n++) { const c = b.slice(), j = 1 + Math.floor(r() * (c.length - 1)); c[j] = Math.max(1.4, +(c[j] + (r() - 0.5) * 0.8).toFixed(2)); const v = cu(c); if (v > B) { B = v; b = c; } }
console.log(JSON.stringify({m: razao(mk(b), t1).m, d: b})); process.exit(0);
