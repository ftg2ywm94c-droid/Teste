// LEGENDA x ROSTO: em todos os quadros, o rosto de quem está em cena não pode cair na faixa da legenda (76,5 a 83,5 % da altura, 18 a 82 % da largura).
import * as THREE from 'three'; import {TOTAL, oldF} from '../core/clock'; import {stage, velocities} from '../core/staging'; import {camAt, charPts} from '../camera/camera';
const cam = new THREE.PerspectiveCamera(), R: Record<string, number[]> = {};
for (let f = 0; f < TOTAL; f++) { const c = camAt(f / 30), o = oldF(f / 30), st = stage(o), vel = velocities(o, st); cam.position.copy(c.p); cam.lookAt(c.l); cam.fov = c.fov; cam.aspect = 9 / 16; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  st.people.forEach((p, i) => { const q = charPts(p, o, c.p, vel[i]) as any, P = ['top', 'chin', 'cheekL', 'cheekR'].map((k) => q[k]).filter(Boolean).map((v: THREE.Vector3) => v.clone().project(cam)); if (P.length < 4) throw Error(Object.keys(q).join()); if (P.some((v) => v.z > 1)) return;
    const y = P.map((v) => 0.5 - v.y / 2), x = P.map((v) => v.x / 2 + 0.5); if (Math.max(...y) > 0.765 && Math.min(...y) < 0.835 && Math.max(...x) > 0.18 && Math.min(...x) < 0.82) (R[`${c.shot} ${p.who}`] ??= []).push(f); }); }
const k = Object.keys(R); console.log(`legenda sobre rosto: ${k.length ? k.map((n) => `${n} f${R[n][0]}-${R[n].at(-1)} (${R[n].length})`).join('; ') : 'nenhum quadro'}`);
