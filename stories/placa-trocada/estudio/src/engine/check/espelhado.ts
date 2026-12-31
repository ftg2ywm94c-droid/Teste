// TEXTO ESPELHADO (1/2, geometria): em TODOS os quadros, projeta cada placa, letreiro e recibo e confere que a borda esquerda do texto
// cai à esquerda da direita na tela, com a face pintada virada para a câmera. Grava os cantos em ESP_JSON para o teste de imagem (espelhado.py).
import * as THREE from 'three'; import fs from 'fs';
import {TOTAL, oldF} from '../core/clock'; import {stage} from '@story/stage'; import {camAt} from '../camera/camera';
import {UNITS, NEAR_Z, FAR_Z} from '../kits/downtown/townData'; import {FZ, GUI, PORTA_P, GW, GD, GH} from '@story/world';
type S = {n: string; t: string[]; m: THREE.Matrix4; w: number; h: number; dupla?: boolean};
const M = (p: number[], ry = 0, rz = 0, k = 1) => new THREE.Matrix4().compose(new THREE.Vector3(...(p as [number, number, number])), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, rz)), new THREE.Vector3(k, k, k)), T = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(x, y, z);
const fix: S[] = [{n: 'loja', t: ['CHAPÉUS'], m: M([-0.8, 3.6, FZ + 0.095]), w: 1.7, h: 0.54}, {n: 'guichê', t: ['ATENDIMENTO'], m: M([(GUI[0] + GUI[1]) / 2, 2.86, FZ + 0.075]), w: 2, h: 0.31}, {n: 'prefeitura', t: ['PREFEITURA'], m: M([PORTA_P, 4.575, FZ + 0.905]), w: 4.2, h: 0.68},
  ...UNITS.map((u) => ({n: 'letreiro ' + u.sign, t: [u.sign], m: M([(u.x0 + u.x1) / 2, 3.62, u.side === 1 ? NEAR_Z + 0.105 : FAR_Z - 0.105], u.side === 1 ? 0 : Math.PI), w: u.x1 - u.x0 - 1.2, h: 0.74}))];
const cam = new THREE.PerspectiveCamera(), out: any[] = [], bad: string[] = []; let n = 0;
for (let f = 0; f < TOTAL; f++) { const c = camAt(f / 30), w = (stage(oldF(f / 30)) as any).w; cam.position.copy(c.p); cam.lookAt(c.l); cam.fov = c.fov; cam.aspect = 9 / 16; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const L: S[] = w.praia ? [] : fix.slice(); for (const q of w.placas) { const h = q.h ?? 1.02, m = M(q.p, q.ry ?? 0, q.rz ?? 0, q.k ?? 1); for (const s of [1, -1]) L.push({n: 'placa ' + q.t.join(' '), t: q.t, m: m.clone().multiply(T(0, h, s * 0.037)).multiply(M([0, 0, 0], s > 0 ? 0 : Math.PI)), w: 0.86, h: 0.86 / 1.55, dupla: true}); }
  if (w.guarita) L.push({n: 'guarita', t: ['ESTACIONAMENTO'], m: M(w.guarita.p).multiply(T(0, GH - 0.13, GD / 2 + 0.057)), w: GW - 0.05, h: 0.235});
  if (w.recibo) L.push({n: 'recibo', t: ['RECIBO', '1 MOEDA'], m: M(w.recibo.p, w.recibo.ry, 0, w.recibo.k).multiply(T(0, 0.12, 0.0045)), w: 0.25, h: 0.26});
  for (const s of L) { const P = [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([a, b]) => new THREE.Vector3(a * s.w / 2, b * s.h / 2, 0).applyMatrix4(s.m)), nn = new THREE.Vector3(0, 0, 1).transformDirection(s.m), frente = nn.dot(c.p.clone().sub(P[0])) > 0, q = P.map((v) => v.clone().project(cam));
    if (q.some((v) => v.z > 1) || q.every((v) => Math.abs(v.x) > 1) || q.every((v) => Math.abs(v.y) > 1)) continue; if (!frente) { if (!s.dupla) bad.push(`f${f} ${s.n}: vista pelas costas`); continue; }
    n++; if (q[1].x <= q[0].x || q[2].x <= q[3].x) bad.push(`f${f} ${s.n}: espelhado`); out.push([f, s.n, s.t, q.map((v) => [+(v.x / 2 + 0.5).toFixed(5), +(0.5 - v.y / 2).toFixed(5)])]); } }
if (process.env.ESP_JSON) fs.writeFileSync(process.env.ESP_JSON, JSON.stringify(out));
console.log(`texto espelhado (geometria): ${n} placas medidas em ${TOTAL} quadros, ${bad.length} espelhadas`); bad.slice(0, 20).forEach((b) => console.log('  ' + b)); process.exit(bad.length ? 1 : 0);
