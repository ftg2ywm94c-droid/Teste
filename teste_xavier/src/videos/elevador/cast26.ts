// Vídeo 26: quem está em cena e o que faz, pelo tempo do vídeo. Só você (o último a sair do escritório). A mão desenhada vai
// até o ponto 3D (botão, interruptor) pelo raio da câmera até o plano do cartão (handPt), como no vídeo 25.
import { Outfit, Expr } from "./toon";
import { CamInfo, Stage, Who, person, blob, lidAt, SU } from "./cast";
import { youAt, reachAt, cyAt, E, V3 } from "./f26";

const o = (x: Outfit) => x;
const YOU_W: Who = { i: 2601, o: o({ jacket: "#7ea3c8", pants: "#2f3440", boots: "#1d1b1e", hat: null, hair: "#3b2a22", skin: "#f6e6d2", collar: true, tie: "#8c2f2f" }), okey: "voce26" };
export const CAST26 = (): Who[] => [YOU_W];

/** ponto 3D -> ponto no canvas do cartão em (x, y, z), pelo raio da câmera */
const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / SU), Math.round(975 - ly / SU)];
};
const sideOn = (cam: CamInfo, x: number, z: number, P: V3) => ((P[0] - x) * cam.right.x + (P[2] - z) * cam.right.z > 0 ? "R" : "L");

export const ep26 = (cam: CamInfo, t: number, out: Stage) => {
  const y = youAt(t), cy = cyAt(t), [x, , z] = y.p;
  const ex: Expr = t < E.hora ? "nervous" : t < E.desce ? "dazed" : t < E.para ? "neutral" : t < E.porta ? "stern" : t < E.aperta2 ? "shock"
    : t < E.interfone ? "nervous" : t < E.mesmo ? "shock" : "nervous";
  const R = reachAt(t), P: V3 | null = R ? [R[0], R[1] + cy, R[2]] : null;
  const reach = P ? (sideOn(cam, x, z, P) === "R" ? { reachR: handPt(cam, x, cy, z, P) } : { reachL: handPt(cam, x, cy, z, P) }) : {};
  out.places.push(person(cam, YOU_W, x, cy, z, { side: false, mirror: false },
    { mode: y.walk ? "stroll" : "stand", phase: y.phase, expr: ex, blink: lidAt(t, YOU_W.i), look: t > E.aperta2 && t < E.interfone ? 1 : 0, ...reach }, {}));
  blob(out, x, cy, z);
};
