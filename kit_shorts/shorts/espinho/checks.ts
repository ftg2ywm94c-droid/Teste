// Espinho · CHECAGENS SEM RENDER (padrão do kit): câmera dos dois quadros e contatos do agente, quadro a quadro.
//   npx esbuild shorts/espinho/checks.ts --bundle --platform=node --outfile=out/checks_espinho.cjs --log-level=error && node out/checks_espinho.cjs
// Só mede e avisa. Saída 0 = tudo PASS.
import * as THREE from "three";
import { checkCamera } from "../../checkers/camera_check";
import { checkContacts, capsuleAir, plane, type P3 } from "../../checkers/contacts";
import { DIM, solvePose, type Pose3, type V3 } from "../../kit/character/skeleton";
import { SHOTS, FRAMES, HEIGHT, D_SCALE, CURB_H, CAR, camAt, type ShotId } from "./layout";
import { agentPose } from "./acting";
import { AGENTE } from "./cast";

type Cap = { x: number; z: number; y0: number; y1: number; r: number };
const m = (p: V3 | THREE.Vector3): P3 => (Array.isArray(p) ? [p[0] * D_SCALE, p[1] * D_SCALE + CURB_H, p[2] * D_SCALE] : [p.x * D_SCALE, p.y * D_SCALE + CURB_H, p.z * D_SCALE]);
/** o agente visto de cima: tronco e cabeça (mais larga que o tronco), em metros no mundo */
const body = (pose: Pose3): Cap[] => { const x = pose.hips[0] * D_SCALE, z = pose.hips[2] * D_SCALE, y = pose.hips[1], hr = DIM.headR + DIM.inkHead, w = AGENTE.width ?? 1;
  return [{ x, z, y0: y * D_SCALE + CURB_H, y1: (y + 1.3) * D_SCALE + CURB_H, r: 0.365 * w * D_SCALE }, { x, z, y0: (y + 1.5) * D_SCALE + CURB_H, y1: (y + 2.2 - hr) * D_SCALE + CURB_H, r: hr * D_SCALE }]; };
const air = (A: Cap[], B: Cap[]) => { let w = Infinity; for (const a of A) for (const b of B) w = Math.min(w, capsuleAir(a, b)); return w; };
/** carro (nariz para −z) como fileira de cápsulas da largura da lataria */
const car = (c: { x: number; z: number }, len = 5.3): Cap[] => Array.from({ length: 7 }, (_, i) => ({ x: c.x, z: c.z - len / 2 + 0.5 + i * (len - 1) / 6, y0: 0.3, y1: 1.0, r: CAR.wid / 2 }));
const ANKLE = 0.034 * D_SCALE + CURB_H;
/** pé de apoio: em q11 o peso está na perna esquerda (weight −1), em q08 na direita */
const sup = (id: ShotId, p: Pose3) => (id === "q11" ? p.footL : p.footR);
/** esqueleto resolvido com a mesma direção de vista do render (câmera no espaço do grupo, em D) */
const joints = (pose: Pose3, cam: [number, number, number]) => { const c = [cam[0] / D_SCALE, (cam[1] - CURB_H) / D_SCALE, cam[2] / D_SCALE];
  return solvePose(pose, new THREE.Vector3(c[0] - pose.hips[0], c[1] - pose.hips[1] - 1.5, c[2] - pose.hips[2]).normalize()); };

let ok = true; const out: string[] = [];
for (const id of ["q11", "q08"] as ShotId[]) {
  const s = SHOTS[id], P = (F: number) => agentPose(id, F);
  const pole: Cap[] = [{ x: s.pole[0], z: s.pole[1], y0: 0, y1: 4.5, r: 0.05 }, { x: s.pole[0], z: s.pole[1], y0: 1.0, y1: 1.5, r: 0.48 }, { x: s.pole[0], z: s.pole[1], y0: 1.8, y1: 4.0, r: 0.42 }];
  const cam = checkCamera({ frames: FRAMES, height: HEIGHT, shot: (F) => camAt(s, F), cuts: [], limits: { maxCuts: 0, maxFov: 112 } });
  const con = checkContacts({ frames: FRAMES,
    // pé de apoio plantado; o pé livre descansa na PONTA: a ponta é que tem de tocar a calçada
    feet: [{ name: `${id} pé de apoio do agente`, foot: (F) => m(sup(id, P(F)).p), ground: ANKLE }],
    touches: [{ name: `${id} ponta do pé livre na calçada`, point: (F) => { const j = joints(P(F), camAt(s, F).pos); return m(id === "q11" ? j.toeR : j.toeL); }, surface: plane(CURB_H + 0.034 * D_SCALE), maxGap: 0.01 }],
    clear: [{ name: `${id} agente ↔ carro`, air: (F) => air(body(P(F)), car(s.car)) }, { name: `${id} agente ↔ poste e placas`, air: (F) => air(body(P(F)), pole) },
    ] });
  // fov mínimo do estilo (look_and_light §3: nunca abaixo de 70°)
  const fovOk = camAt(s, 0).fov >= 70; out.push(`FOV ${id}: ${camAt(s, 0).fov}° (≥ 70) → ${fovOk ? "PASS" : "FAIL"}`);
  out.push(`CÂMERA ${id}`, ...cam.lines, `CONTATOS ${id}`, ...con.lines, "");
  ok = ok && cam.pass && con.pass && fovOk;
}
console.log([...out, `RESULT: ${ok ? "PASS" : "FAIL"}`].join("\n"));
process.exit(ok ? 0 : 1);
