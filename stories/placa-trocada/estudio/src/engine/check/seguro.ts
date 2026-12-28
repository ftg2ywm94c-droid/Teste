// Objeto na mão contra a cabeça de qualquer personagem (inclusive o dono), em TODOS os quadros: sobreposição na tela + profundidade < 25 cm.
import * as THREE from 'three';
import {TOTAL, oldF} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, charPts} from '../camera/camera';
const cam = new THREE.PerspectiveCamera(), R: Record<string, [number, number, number]> = {}; let n = 0;
const ALT: Record<string, number[]> = {chave: [0, 0.09, 0.18, 0.28, 0.36], dinheiro: [0, 0.08, 0.16], caneca: [0.03], cartaz: [0.1, 0.4], livro: [0], cheque: [0, 0.1, 0.2], moldura: [-0.1, 0.05, 0.2], talao: [0, 0.1, 0.2], carteira: [0, 0.13]};
for (let f = 0; f < TOTAL; f++) { const c = camAt(f / 30), o = oldF(f / 30), st = stage(o) as any, vel = velocities(o, st); cam.position.copy(c.p); cam.lookAt(c.l); cam.fov = c.fov; cam.aspect = 540 / 960; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const Q = st.people.map((p: any, i: number) => charPts(p, o, c.p, vel[i])), px = (v: THREE.Vector3) => { const q = v.clone().project(cam); return [q.x * 270, q.y * 480, q.z]; };
  for (const h of st.w?.held ?? []) { const i = st.people.findIndex((p: any) => p.who === h.who); if (i < 0 || !ALT[h.kind]) continue; const a = h.hand === 'LR' ? Q[i].handL.clone().lerp(Q[i].handR, 0.5) : h.hand === 'L' ? Q[i].handL : Q[i].handR;
    for (const y of ALT[h.kind]) { const b = a.clone(); b.y += y * (h.k ?? 1); const u = px(b); if (u[2] > 1 || Math.abs(u[0]) > 290 || Math.abs(u[1]) > 500) continue;
      Q.forEach((q: any, j: number) => { if (st.people[j].inCar) return; const v = px(q.head), r = Math.abs(px(q.head.clone().add(new THREE.Vector3(0, 0.27, 0)))[1] - v[1]), d = Math.hypot(u[0] - v[0], u[1] - v[1]), dz = Math.abs(b.distanceTo(c.p) - q.head.distanceTo(c.p)); n++;
        if (d < r && dz < 0.25) { const k = `${c.shot}: ${h.kind} de ${h.who} x cabeça de ${st.people[j].who}`, e = R[k] ?? [f, f, 0]; R[k] = [e[0], f, e[2] + 1]; } }); } } }
console.log(`objeto x cabeça: ${n} medidas, ${Object.keys(R).length} casos`); for (const k in R) console.log(`  ${k} f${R[k][0]}-${R[k][1]}`);
