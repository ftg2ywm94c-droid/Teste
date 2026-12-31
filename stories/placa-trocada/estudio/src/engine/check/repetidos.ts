// ninguém aparece duas vezes no mesmo quadro
import {stage, TOTAL} from '@story/stage'; const m = new Map<string, number[]>();
for (let f = 0; f < TOTAL; f++) { const s = new Set<string>(); for (const p of stage(f).people) { if (s.has(p.who)) m.set(p.who, [...(m.get(p.who) ?? []), f]); s.add(p.who); } }
console.log('pessoas repetidas:', m.size ? [...m].map(([w, F]) => `${w} f${F[0]}-${F[F.length - 1]}`).join(', ') : 'nenhuma'); process.exit(0);
