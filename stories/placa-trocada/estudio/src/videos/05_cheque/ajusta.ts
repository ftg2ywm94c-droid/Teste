// varre só durações do plano da tempestade: razão mínima entre picos (reprova < 10 %)
import {N0} from './takes'; import {SHOT_REAL as R} from './timeline';
import {razao} from '../../engine/check/afina';
const k = N0.find((x) => x.name === 'tempestade')!;
for (const a of [2.2, 2.4, 2.6]) for (const b of [3.4, 3.6, 3.8]) for (const c of [2.3, 2.5]) { const t = {...k, poses: k.poses.map((p, i) => ({...p, dur: i === 2 ? a : i === 3 ? b : i === 4 ? c : p.dur}))}; console.log(a, b, c, razao(t, R.virada).m.toFixed(3)); }
process.exit(0);
