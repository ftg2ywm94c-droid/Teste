// PROMO: altura da lente entre 2,2 e 3,5 m em todos os quadros, sempre mirando para baixo.
import {TOTAL} from '../core/clock'; import {camAt} from '../camera/camera';
const R: Record<string, [number, number]> = {}; let n = 0; for (let f = 0; f < TOTAL; f++) { const c = camAt(f / 30), r = R[c.shot] ??= [9, 0]; r[0] = Math.min(r[0], c.p.y); r[1] = Math.max(r[1], c.p.y); if (c.p.y < 2.2 || c.p.y > 3.5 || c.l.y >= c.p.y) n++; }
for (const k in R) console.log(`altura ${k.padEnd(9)} ${R[k][0].toFixed(2)}-${R[k][1].toFixed(2)} m`); console.log(n ? `FALHA altura: ${n} quadros` : 'altura: 0 falhas');
