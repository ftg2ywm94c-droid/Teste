// Espinho · QUEPE do agente: volume pintado (2-3 tons) com casca de tinta, no mesmo método dos chapéus do kit (kit/character/hats.ts),
// montado no espaço da cabeça (origem no centro, +y para cima, +z o rosto, unidade D). Topo branco largo, faixa preta, friso dourado,
// pala preta e distintivo dourado na frente.
import * as THREE from "three";
import { paintMat, inkMat, INK } from "../../kit/character/paint";
import type { V3 } from "../../kit/character/skeleton";

type P2 = [number, number];
const lathe = (pr: P2[], seg: number) => new THREE.LatheGeometry(pr.map(([r, y]) => new THREE.Vector2(r, y)), seg);
const inflate = (p: P2[], T: number): P2[] => p.map((q, i) => { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)]; let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l; return [Math.max(0, q[0] + ty * T), q[1] - tx * T] as P2; });
// copa: sobe da faixa e abre num topo largo e achatado (de baixo para cima)
const COPA: P2[] = [[0.47, 0.0], [0.5, 0.06], [0.58, 0.14], [0.64, 0.2], [0.65, 0.235], [0.6, 0.26], [0.42, 0.275], [0.2, 0.28], [0.0, 0.28]];

export function makeQuepe(light: V3): THREE.Object3D {
  const g = new THREE.Group(), inner = inkMat(INK, THREE.BackSide), ink = inkMat(INK);
  const pm = (c: string, sh: [number, number, number] = [0.8, 0.76, 0.9]) => paintMat({ color: c, shade: sh, bright: 0.04, rim: 0.1, sheen: 0.5, paint: 1, light, side: THREE.DoubleSide });
  const copa = new THREE.Group(); copa.position.y = 0.13;
  copa.add(new THREE.Mesh(lathe(COPA, 64), pm("#FBFBF8", [0.84, 0.82, 0.93])), new THREE.Mesh(lathe(inflate(COPA, 0.035), 64), inner));
  g.add(copa);
  // faixa preta e friso dourado
  const faixa = new THREE.Mesh(new THREE.CylinderGeometry(0.475, 0.465, 0.15, 56, 1, true), pm("#1C1E28", [0.7, 0.7, 0.8])); faixa.position.y = 0.06; g.add(faixa);
  const fi = new THREE.Mesh(new THREE.CylinderGeometry(0.505, 0.495, 0.17, 56, 1, true), inner); fi.position.y = 0.06; g.add(fi);
  const ouro = new THREE.Mesh(new THREE.TorusGeometry(0.478, 0.012, 6, 64).rotateX(Math.PI / 2), pm("#E8B830", [0.8, 0.62, 0.45])); ouro.position.y = 0.105; g.add(ouro);
  // pala: meia elipse inclinada para baixo, na frente
  const s = new THREE.Shape(); s.absellipse(0, 0, 0.46, 0.2, Math.PI, 2 * Math.PI, false, 0);
  const pala = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.035, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.01, bevelSegments: 2 }).rotateX(Math.PI / 2), pm("#15161D", [0.7, 0.7, 0.8]));
  pala.position.set(0, -0.005, 0.38); pala.rotation.x = 0.32; g.add(pala);
  const palaInk = new THREE.Mesh(pala.geometry, inner); palaInk.position.copy(pala.position); palaInk.rotation.copy(pala.rotation); palaInk.scale.setScalar(1.06); g.add(palaInk);
  // distintivo dourado (escudo) na frente da faixa
  const e = new THREE.Shape(); e.moveTo(0, 0.07); e.lineTo(0.055, 0.045); e.lineTo(0.045, -0.03); e.lineTo(0, -0.07); e.lineTo(-0.045, -0.03); e.lineTo(-0.055, 0.045); e.closePath();
  const esc = new THREE.Mesh(new THREE.ExtrudeGeometry(e, { depth: 0.015, bevelEnabled: false }), pm("#F2C23A", [0.8, 0.6, 0.4])); esc.position.set(0, 0.06, 0.47); g.add(esc);
  const escInk = new THREE.Mesh(new THREE.ShapeGeometry(e), ink); escInk.scale.setScalar(1.25); escInk.position.set(0, 0.06, 0.468); g.add(escInk);
  g.position.y = 0.27; g.rotation.x = -0.12;
  return g;
}
