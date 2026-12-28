import {FILA, stage} from './stage'; import {QUADROS, lugar, N} from './world';
const st = stage(1340); let m = 9; for (let i = 1; i < N; i++) m = Math.min(m, Math.hypot(lugar(i).p[0] - lugar(i - 1).p[0], lugar(i).p[2] - lugar(i - 1).p[2]));
console.log('fila', FILA.length, 'pessoas diferentes', new Set(FILA).size, '| cheques na mão', st.w.held.length, '| quadros na parede', QUADROS.length, '| menor distância na fila', m.toFixed(2), 'm');
