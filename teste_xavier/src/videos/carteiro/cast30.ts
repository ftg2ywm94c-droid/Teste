// Vídeo 30: o carteiro (uniforme azul-marinho, quepe, alça de couro da bolsa, bigode). Rosto sempre de frente (§15).
// As mãos vão até a pedra 3D pelo raio da câmera até o plano do cartão (handPt, como nos vídeos 26/27/29).
import { Outfit } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import { N, A, B, V3, postman1, stone1, POSTMAN9, PILE, WALL_Z, lay9, sceneAt, smooth } from "./f30";

const o = (x: Outfit) => x;
const CARTEIRO: Who = { i: 3001, o: o({ jacket: "#22325a", pants: "#1c2640", boots: "#2a1d16", hat: "shako", cap: "#1d2944", buttons: "#d9b45a", moustache: "#3a2418", skin: "#e6be98", collar: true, sash: "#7a4a26" }), okey: "carteiro30" };

const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3, sc: number): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / (SU * sc)), Math.round(975 - ly / (SU * sc))];
};
const hands = (cam: CamInfo, x: number, y: number, z: number, a: V3, b: V3) => {
  const pa = handPt(cam, x, y, z, a, 1), pb = handPt(cam, x, y, z, b, 1);
  const ra = (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z, rb = (b[0] - x) * cam.right.x + (b[2] - z) * cam.right.z;
  return ra > rb ? { reachR: pa, reachL: pb } : { reachR: pb, reachL: pa };
};

export const ep30 = (cam: CamInfo, t: number, out: Stage) => {
  if (sceneAt(t) === 1) {
    const s = postman1(t), [x, y, z] = A(s.p);
    const ex = t < N.pedra ? "whistle" : t < 1.75 ? "shock" : t < N.castelo ? "dazed" : "grin";
    const st = stone1(t), hold = t > 2.05, trip = t >= N.pedra && t < 1.55;
    const flail = trip ? { reachR: [545 + 25 * Math.sin(t * 30), 470] as [number, number], reachL: [45, 610 + 25 * Math.sin(t * 30 + 1)] as [number, number] } : {};
    const sp = st.p, l = A([sp[0] - 0.09, sp[1] + 0.02, sp[2]]), r = A([sp[0] + 0.09, sp[1] + 0.02, sp[2]]);
    out.places.push(person(cam, CARTEIRO, x, y, z, { side: false, mirror: false },
      { mode: s.mode, phase: s.phase, tilt: s.tilt, expr: ex, blink: lidAt(t, CARTEIRO.i), look: t > 1.55 && t < 2.1 ? 1 : 0, ...(hold ? hands(cam, x, y, z, l, r) : flail) }, {}, 1));
    blob(out, x, y, z);
    return;
  }
  // cena 9: pega a pedra no monte (u 0..0,35), levanta (0,35..0,7), assenta no muro (0,7..1)
  const [x, y, z] = B(POSTMAN9), { u } = lay9(t);
  const top = wallTop9(t), dst: V3 = [POSTMAN9[0] + 0.62, top + 0.1, WALL_Z + 0.05];
  const k = smooth((u - 0.3) / 0.45), hp: V3 = u < 0.3 ? [PILE[0], PILE[1] + 0.05, PILE[2]] : [PILE[0] + (dst[0] - PILE[0]) * k, PILE[1] + 0.05 + (dst[1] - PILE[1]) * k + 0.25 * Math.sin(Math.PI * k), PILE[2] + (dst[2] - PILE[2]) * k];
  const l = B([hp[0] - 0.1, hp[1], hp[2]]), r = B([hp[0] + 0.1, hp[1], hp[2]]);
  out.places.push(person(cam, CARTEIRO, x, y, z, { side: false, mirror: false },
    { mode: "stand", expr: "stern", blink: lidAt(t, CARTEIRO.i + 3), tilt: u < 0.3 ? 0.12 * Math.sin(Math.PI * u / 0.3) : 0, ...hands(cam, x, y, z, l, r) }, {}, 1));
  blob(out, x, y, z);
};

/** altura do topo do muro em construção atrás dele (m), cresce uma camada a cada ~4 pedras */
export const wallTop9 = (t: number) => 0.55 + 0.045 * Math.min(8, lay9(t).n);
/** a pedra que está nas mãos (local B) */
export const handStone9 = (t: number): V3 => {
  const { u } = lay9(t), top = wallTop9(t), dst: V3 = [POSTMAN9[0] + 0.62, top + 0.1, WALL_Z + 0.05];
  const k = smooth((u - 0.3) / 0.45);
  if (u < 0.3) return [PILE[0], PILE[1] + 0.05 * smooth(u / 0.3), PILE[2]];
  return [PILE[0] + (dst[0] - PILE[0]) * k, PILE[1] + 0.05 + (dst[1] - PILE[1]) * k + 0.25 * Math.sin(Math.PI * k), PILE[2] + (dst[2] - PILE[2]) * k];
};
