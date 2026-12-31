// nó de carros: menor folga entre as caixas (4,2 x 2,06 m), em planta
import {NO} from './stage';
const q = (c: any) => { const [x, z, r] = c, o: number[][] = []; for (const [a, b] of [[2.14, 1.03], [2.14, -1.03], [-2.14, -1.03], [-2.14, 1.03]]) o.push([x + a * Math.cos(r) + b * Math.sin(r), z - a * Math.sin(r) + b * Math.cos(r)]); return o; };
NO.forEach((a, i) => NO.slice(i + 1).forEach((b, j) => { let g = -9; for (const r of [a[2], b[2]]) for (const [ux, uz] of [[Math.cos(r), -Math.sin(r)], [Math.sin(r), Math.cos(r)]]) { const A = q(a).map((p) => p[0] * ux + p[1] * uz), B = q(b).map((p) => p[0] * ux + p[1] * uz); g = Math.max(g, Math.min(...B) - Math.max(...A), Math.min(...A) - Math.max(...B)); } if (g < 0.06) console.log('encosta', i, i + 1 + j, g.toFixed(2)); }));
