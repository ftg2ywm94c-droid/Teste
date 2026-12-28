// PLACA: contato medido em TODOS os quadros + velocidade da câmera. Uso: npx tsx --tsconfig ... src/engine/check/contato.ts
import * as THREE from 'three';
import {TOTAL, oldF, realOf} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, charPts, viewOf} from '../camera/camera';
import {computePose} from '../chars/rig';
import {LOOKS, SK} from '../chars/charparts';
import {numPose} from '../camera/numcam';
import * as STK from '@story/takes';
import {SOLIDS} from '@story/solids';
import * as SLD from '@story/solids';
import {END_REAL} from '@story/timeline';
const cam = new THREE.PerspectiveCamera(), bad: string[] = []; let nh = 0, mh = 0, nf = 0, mf = 0, nc = 0; const far: Record<string, [number, number, number]> = {};
void realOf; type Ft = {x: number; z: number; y: number}[]; const prev = new Map<string, {f: number; ft: Ft; view: string; dir: number; yaw: number}>(); let no = 0;
for (let f = 0; f < TOTAL; f++) { const c = camAt(f / 30), o = oldF(f / 30), st = stage(o), vel = velocities(o, st); cam.position.copy(c.p); cam.lookAt(c.l); cam.fov = c.fov; cam.aspect = 540 / 960; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const px = (v: THREE.Vector3) => { const q = v.clone().project(cam); return new THREE.Vector2(q.x * 270, q.y * 480); };
  st.people.forEach((p, i) => { const S = LOOKS[p.who].scale ?? 1, r = p.reach;
    if (r) { const q = charPts(p, o, c.p, vel[i]); for (const [w, k, h] of [[r.L, r.kL ?? 1, q.handL], [r.R, r.kR ?? 1, q.handR]] as const) if (w && k > 0.98) { const t = new THREE.Vector3(...w), tela = h.clone().project(cam); if (tela.z > 1 || Math.abs(tela.x) > 1.1 || Math.abs(tela.y) > 1.1) continue; const d = px(h).distanceTo(px(t)); nh++; mh = Math.max(mh, d); const key = `${c.shot} ${p.who} ${h === q.handL ? 'E' : 'D'}`; if (d > 6) { const e = far[key] ?? [f, f, 0]; far[key] = [e[0], f, Math.max(e[2], d)]; } } }
    // pé de apoio: posição no mundo entre quadros vizinhos (vista lateral)
    const {view, dir, yaw} = viewOf(p, c.p, vel[i]); if (p.dist !== undefined) { const P = computePose(p, o, view, dir, c.p), sx = dir * S / Math.sqrt(P.sq); const ft = [P.lL, P.lR].map((l) => { const x = (P.x + SK.T * (1 - l[3]) * Math.sin(l[0]) + SK.S * Math.sin(l[0] + l[1])) * (view === 'side' ? sx : 0); return {x: p.p[0] + x * Math.cos(yaw), z: p.p[2] - x * Math.sin(yaw), y: Math.abs(l[1]) + l[3]}; });
      const a = prev.get(p.who); if (a && a.f === f - 1 && a.view === view && a.dir === dir && view === 'side') { const s = Math.min(...ft.map((q, j) => (q.y < 0.004 && a.ft[j].y < 0.004 ? (p.corre ? Math.abs((q.x - a.ft[j].x) * Math.cos(yaw) - (q.z - a.ft[j].z) * Math.sin(yaw)) : Math.hypot(q.x - a.ft[j].x, q.z - a.ft[j].z)) : 9))); if (s < 9) { nf++; mf = Math.max(mf, s); if (s > 0.02) bad.push(`pé f${f} ${p.who} ${(s * 100).toFixed(1)} cm`); } } prev.set(p.who, {f, ft, view, dir, yaw}); } });
  // câmera dentro de carro / sólido
  for (const k of st.cars) { const r = k.ry ?? 0, dx = c.p.x - k.p[0], dz = c.p.z - k.p[2], x = dx * Math.cos(r) - dz * Math.sin(r), z = dx * Math.sin(r) + dz * Math.cos(r); if (Math.abs(x) < 2.4 && Math.abs(z) < 1.1 && c.p.y < 1.75) { nc++; bad.push(`câmera dentro do carro f${f}`); } }
  for (const k of (st as any).w?.caminhoes ?? []) { const r = k.ry, dx = c.p.x - k.p[0], dz = c.p.z - k.p[2], x = dx * Math.cos(r) - dz * Math.sin(r), z = dx * Math.sin(r) + dz * Math.cos(r); if (Math.abs(x) < 2.7 && Math.abs(z) < 1.1 && c.p.y < 2.75) { nc++; bad.push(`câmera dentro do caminhão f${f}`); } }
  for (const b of ((SLD as any).solidsAt?.(o) ?? SOLIDS) as any[]) if (c.p.x > b[0] - 0.08 && c.p.x < b[1] + 0.08 && c.p.y > b[2] && c.p.y < b[3] && c.p.z > b[4] - 0.08 && c.p.z < b[5] + 0.08) { nc++; bad.push(`câmera em ${b[6]} f${f}`); }
}
console.log(`mãos: ${nh} medidas, maior erro ${mh.toFixed(1)} px (540x960)`); for (const k in far) console.log(`  > 6 px: ${k} f${far[k][0]}-${far[k][1]} até ${far[k][2].toFixed(1)} px`);
console.log(`pé de apoio: ${nf} medidas, maior deslize ${(mf * 100).toFixed(1)} cm/quadro`); console.log(`câmera dentro de algo: ${nc} quadros`); [...new Set(bad)].slice(0, 60).forEach((b) => console.log('  ' + b));
// velocidade: mínimo entre dois picos ÷ menor pico (reprova < 10 %)
const NUM = (STK as any).NUM; let pior = 9;
NUM.forEach((tk: any, i: number) => { const t1 = i + 1 < NUM.length ? NUM[i + 1].t0 : END_REAL, v: [number, number][] = [], h = 1 / 30, R = Math.PI / 180;
  const q = (t: number) => { const z = numPose(tk, t, t1), F = tk.follow?.(t) ?? [0, 0, 0]; return [z.look[0] - F[0], z.look[1] - F[1], z.look[2] - F[2], z.az * R, z.el * R, Math.log(z.d), Math.log(Math.tan(z.fov * R / 2))]; };
  for (let t = tk.t0 + h; t < t1 - h; t += h) { const a = q(t - h / 2), b = q(t + h / 2); v.push([t, Math.hypot(...a.map((x, k) => (x - b[k]) / (k < 3 ? Math.exp(b[5]) : 1))) / h]); }
  const pk = v.filter(([, s], j) => j > 1 && j < v.length - 2 && s >= v[j - 1][1] && s >= v[j + 1][1] && s > 0.12); let m = 9, mt = 0;
  for (let j = 0; j + 1 < pk.length; j++) { if (pk[j + 1][0] - pk[j][0] < 0.4) continue; const lo = v.filter(([t]) => t > pk[j][0] && t < pk[j + 1][0]).reduce((a, b) => (b[1] < a[1] ? b : a)); const r = lo[1] / Math.min(pk[j][1], pk[j + 1][1]); if (r < m) { m = r; mt = lo[0]; } }
  pior = Math.min(pior, m); console.log(`câmera ${tk.name.padEnd(8)} picos ${pk.length}  mínimo entre picos ${m > 8 ? 'um movimento' : (m * 100).toFixed(0) + ' %'} em ${mt.toFixed(2)} s  velocidade mínima ${Math.min(...v.map((x) => x[1])).toFixed(3)}/s ${m < 0.1 ? 'REPROVA' : 'ok'}`); });
