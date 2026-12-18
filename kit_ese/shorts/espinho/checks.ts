// Espinho · CHECAGENS SEM RENDER (padrão do kit): câmera de cada plano e contatos de cada personagem, quadro a quadro.
//   npx esbuild shorts/espinho/checks.ts --bundle --platform=node --outfile=out/checks_espinho.cjs --log-level=error && node out/checks_espinho.cjs
// Só mede e avisa. Saída 0 = tudo PASS.
import * as THREE from "three";
import { checkCamera } from "../../checkers/camera_check";
import { checkContacts, capsuleAir, plane, type P3 } from "../../checkers/contacts";
import { DIM, solvePose, type Pose3, type V3 } from "../../kit/character/skeleton";
import { SHOTS, HEIGHT, D_SCALE, CURB_H, POLE, RED_CAR, GREEN_CAR, CHIEF_AT, CONES, STANDS, redCarZ } from "./layout";
import { chiefPose } from "./acting";
import { AGENTE } from "./cast";

type Cap = { x: number; z: number; y0: number; y1: number; r: number };
const m = (p: V3 | THREE.Vector3): P3 => (Array.isArray(p) ? [p[0] * D_SCALE, p[1] * D_SCALE + CURB_H, p[2] * D_SCALE] : [p.x * D_SCALE, p.y * D_SCALE + CURB_H, p.z * D_SCALE]);
const body = (pose: Pose3): Cap[] => { const x = pose.hips[0] * D_SCALE, z = pose.hips[2] * D_SCALE, y = pose.hips[1], hr = DIM.headR + DIM.inkHead, w = AGENTE.width ?? 1;
  return [{ x, z, y0: CURB_H, y1: y * D_SCALE + CURB_H, r: 0.3 * D_SCALE }, { x, z, y0: y * D_SCALE + CURB_H, y1: (y + 1.3) * D_SCALE + CURB_H, r: 0.365 * w * D_SCALE }, { x, z, y0: (y + 1.5) * D_SCALE + CURB_H, y1: (y + 2.2 - hr) * D_SCALE + CURB_H, r: hr * D_SCALE }]; };
const air = (A: Cap[], B: Cap[]) => { let w = Infinity; for (const a of A) for (const b of B) w = Math.min(w, capsuleAir(a, b)); return w; };
const car = (c: { x: number; z: number }, len: number): Cap[] => Array.from({ length: 7 }, (_, i) => ({ x: c.x, z: c.z - len / 2 + 0.5 + i * (len - 1) / 6, y0: 0.3, y1: 1.0, r: 0.92 }));
const ANKLE = 0.034 * D_SCALE + CURB_H;
const joints = (pose: Pose3, cam: V3) => { const c = [cam[0] / D_SCALE, (cam[1] - CURB_H) / D_SCALE, cam[2] / D_SCALE];
  return solvePose(pose, new THREE.Vector3(c[0] - pose.hips[0], c[1] - pose.hips[1] - 1.5, c[2] - pose.hips[2]).normalize()); };
const pole: Cap[] = [{ x: POLE[0], z: POLE[1], y0: 0, y1: 4.5, r: 0.05 }, { x: POLE[0], z: POLE[1], y0: 1.0, y1: 1.5, r: 0.48 }, { x: POLE[0], z: POLE[1], y0: 1.8, y1: 4.0, r: 0.42 }];

let ok = true; const out: string[] = [];
for (const s of SHOTS) {
  const n = s.f1 - s.f0 + 1, at = (i: number) => s.f0 + i, P = (i: number) => chiefPose(at(i));
  const cam = checkCamera({ frames: n, height: HEIGHT, shot: (i) => s.cam(at(i)), cuts: [], limits: { maxCuts: 0, maxFov: 112 } });
  const con = s.place !== "cidade" ? { lines: [], pass: true } : checkContacts({ frames: n,
    feet: [{ name: `${s.id} pé de apoio do chefe`, foot: (i) => m(P(i).footR.p), ground: ANKLE }],
    touches: [{ name: `${s.id} ponta do pé livre na calçada`, point: (i) => m(joints(P(i), s.cam(at(i)).pos).toeL), surface: plane(ANKLE), maxGap: 0.01 }],
    clear: [{ name: `${s.id} chefe ↔ carro vermelho`, air: (i) => air(body(P(i)), car({ x: RED_CAR.x, z: redCarZ(at(i)) }, RED_CAR.len)) },
      { name: `${s.id} chefe ↔ carro verde`, air: (i) => air(body(P(i)), car(GREEN_CAR, GREEN_CAR.len)) },
      { name: `${s.id} carro vermelho ↔ cones`, air: (i) => air(car({ x: RED_CAR.x, z: redCarZ(at(i)) }, RED_CAR.len), CONES.map(([x, z]) => ({ x, z, y0: 0, y1: 0.7, r: 0.2 }))) },
      { name: `${s.id} chefe ↔ cones`, air: (i) => air(body(P(i)), CONES.map(([x, z]) => ({ x, z, y0: 0, y1: 0.7, r: 0.2 }))) },
      { name: `${s.id} chefe ↔ cavaletes`, air: (i) => air(body(P(i)), STANDS.map(([x, z]) => ({ x, z, y0: 0, y1: 1.9, r: 0.55 }))) },
      { name: `${s.id} carro vermelho ↔ cavaletes`, air: (i) => air(car({ x: RED_CAR.x, z: redCarZ(at(i)) }, RED_CAR.len), STANDS.map(([x, z]) => ({ x, z, y0: 0, y1: 1.9, r: 0.55 }))) },
      { name: `${s.id} cavaletes ↔ cones`, air: () => air(STANDS.map(([x, z]) => ({ x, z, y0: 0, y1: 1.9, r: 0.55 })), CONES.map(([x, z]) => ({ x, z, y0: 0, y1: 0.7, r: 0.2 }))) },
      { name: `${s.id} chefe ↔ poste e placas`, air: (i) => air(body(P(i)), pole) },
      // o chefe fica na calçada, longe do meio-fio (rua B: |x| < 4.6)
      { name: `${s.id} chefe na calçada`, air: () => Math.abs(CHIEF_AT[0]) - 4.6 - 0.2 }] });
  // regra 11: lente e altura da câmera medidas na referência (plano do chefe na calçada)
  if (s.id === "s04") { const c0 = s.cam(s.f0), c1 = s.cam(s.f1), okL = Math.min(c0.fov, c1.fov) >= 40 && Math.max(c0.fov, c1.fov) <= 47, okH = Math.min(c0.pos[1], c1.pos[1]) >= 1.1 && Math.max(c0.pos[1], c1.pos[1]) <= 1.4;
    out.push(`REFERÊNCIA ${s.id}: lente ${c1.fov}-${c0.fov}° (40-47) · altura ${c0.pos[1]}-${c1.pos[1]} m (1,1-1,4) → ${okL && okH ? "PASS" : "FAIL"}`); ok = ok && okL && okH; }
  out.push(`CÂMERA ${s.id}`, ...cam.lines, `CONTATOS ${s.id}`, ...con.lines, "");
  ok = ok && cam.pass && con.pass;
}
console.log([...out, `RESULT: ${ok ? "PASS" : "FAIL"}`].join("\n"));
process.exit(ok ? 0 : 1);
