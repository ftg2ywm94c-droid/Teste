// TEXTO ESPELHADO (1/2, geometria): em TODOS os quadros, projeta cada placa, letreiro e recibo e confere que a borda esquerda do texto
// cai à esquerda da direita na tela, com a face pintada virada para a câmera. Grava os cantos em ESP_JSON para o teste de imagem (espelhado.py).
import * as THREE from 'three'; import fs from 'fs';
import {TOTAL, oldF} from '../core/clock'; import {stage} from '@story/stage'; import {camAt} from '../camera/camera';
import {FZ, FL} from '@story/world';
type S = {n: string; t: string[]; m: THREE.Matrix4; w: number; h: number; dupla?: boolean};
const M = (p: number[], ry = 0, rz = 0, k = 1) => new THREE.Matrix4().compose(new THREE.Vector3(...(p as [number, number, number])), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, rz)), new THREE.Vector3(k, k, k)), T = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(x, y, z);
const LSol: S = {n: 'loja dele', t: ['GUARDA-CHUVAS'], m: M([0, 3.62, FZ + 0.125]), w: 3.75, h: 0.67}, LChu: S = {n: 'loja rival', t: ['SÓ NA CHUVA'], m: M([0, 3.62, FL - 0.125], Math.PI), w: 3.75, h: 0.67}, fab: S = {n: 'fábrica', t: ['FÁBRICA DE', 'GUARDA-CHUVAS'], m: M([0, 4.75, 0.155]), w: 5.95, h: 0.99};
const cam = new THREE.PerspectiveCamera(), out: any[] = [], bad: string[] = []; let n = 0;
for (let f = 0; f < TOTAL; f++) { const c = camAt(f / 30), w = (stage(oldF(f / 30)) as any).w; cam.position.copy(c.p); cam.lookAt(c.l); cam.fov = c.fov; cam.aspect = 9 / 16; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const L: S[] = w.lugar === 'rua' ? [LSol, LChu, ...w.vales.filter((v: any) => v.aberto).map((v: any): S => ({n: 'vale', t: ['VALE UM GUARDA-CHUVA NO DIA EM QUE FALTAR'], m: M(v.p, v.r?.[1] ?? 0, 0, v.k), w: 0.34, h: 0.2523}))] : w.lugar === 'fabrica' ? [fab] : [];
  for (const s of L) { const P = [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([a, b]) => new THREE.Vector3(a * s.w / 2, b * s.h / 2, 0).applyMatrix4(s.m)), nn = new THREE.Vector3(0, 0, 1).transformDirection(s.m), frente = nn.dot(c.p.clone().sub(P[0])) > 0, q = P.map((v) => v.clone().project(cam));
    if (q.some((v) => v.z > 1) || q.every((v) => Math.abs(v.x) > 1) || q.every((v) => Math.abs(v.y) > 1)) continue; if (!frente) { if (!s.dupla) void 0; continue; }
    n++; if (q[1].x <= q[0].x || q[2].x <= q[3].x) bad.push(`f${f} ${s.n}: espelhado`); out.push([f, s.n, s.t, q.map((v) => [+(v.x / 2 + 0.5).toFixed(5), +(0.5 - v.y / 2).toFixed(5)])]); } }
if (process.env.ESP_JSON) fs.writeFileSync(process.env.ESP_JSON, JSON.stringify(out));
console.log(`texto espelhado (geometria): ${n} placas medidas em ${TOTAL} quadros, ${bad.length} espelhadas`); bad.slice(0, 20).forEach((b) => console.log('  ' + b)); process.exit(bad.length ? 1 : 0);
