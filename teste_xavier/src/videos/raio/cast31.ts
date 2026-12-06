// Vídeo 31: quem está em cena, pelo tempo. O guarda-parque (uniforme cáqui/caramelo, chapéu de abas largas, lenço
// amarelo, bolsos no peito). Rosto sempre de frente (§15); dentro do carro ele aparece pela janela, mãos no volante.
import { Outfit } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import type { Place } from "./cast";
import { A, C, V3, sceneAt, ranger1, RANGER1, carPos, DRIVER, N, clamp01 } from "./f31";

const o = (x: Outfit) => x;
export const RANGER_O = o({ jacket: "#c4995c", pants: "#6b5434", boots: "#3a2618", hat: "ranger", cap: "#9a7444", buttons: "#e8c45a", scarf: "#f2c230", pockets: true, collar: true, skin: "#e6be98" });
/** dentro do carro: mesma escala e banco do motorista do V29 (o piso do carro em y 0,3) */
const SC7 = 0.64;
const RANGER: Who = { i: 3101, o: RANGER_O, okey: "guarda31" };

const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3, sc: number): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / (SU * sc)), Math.round(975 - ly / (SU * sc))];
};
const hands = (cam: CamInfo, x: number, y: number, z: number, a: V3, b: V3, sc = 1) => {
  const pa = handPt(cam, x, y, z, a, sc), pb = handPt(cam, x, y, z, b, sc);
  const ra = (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z, rb = (b[0] - x) * cam.right.x + (b[2] - z) * cam.right.z;
  return ra > rb ? { reachR: pa, reachL: pb } : { reachR: pb, reachL: pa };
};
const put = (out: Stage, pl: Place, xyz: V3, shadow = true) => { out.places.push(pl); if (shadow) blob(out, xyz[0], xyz[1], xyz[2]); };

/** o carro anda: ponto do referencial do carro -> local do cenário C */
export const carL = (t: number, p: V3): V3 => { const c = carPos(t); return [c[0] + p[0], c[1] + p[1], c[2] + p[2]]; };

export const ep31 = (cam: CamInfo, t: number, out: Stage) => {
  const sc = sceneAt(t), front = { side: false, mirror: false };
  if (sc === 1) {
    const s = ranger1(t), q = A(RANGER1);
    const fo = { mode: s.mode, expr: s.expr, blink: lidAt(t, RANGER.i), look: s.look, tilt: s.tilt, ...(s.mode === "sit" ? { seatH: Math.round(0.05 / SU) } : {}),
      ...(t >= N.caiu && t < 1.3 ? { reachR: [560, 520] as [number, number], reachL: [40, 540] as [number, number] } : {}) };
    put(out, person(cam, RANGER, q[0], q[1], q[2], front, fo, {}, 1), q);
    return;
  }
  if (sc === 7) {
    // no banco do motorista: as mãos no volante (até apagar, 30,1 s); depois o braço esquerdo cai sobre a porta (o relógio fica no quadro) e o direito no colo; a cabeça pende
    const q = C(carL(t, DRIVER)), out1 = clamp01((t - N.apagou) / 0.35), hit = t >= N.ele;
    const wl = C(carL(t, [-0.58, 0.95, -0.32])), wr = C(carL(t, [-0.22, 0.95, -0.32])), ll = C(carL(t, [-0.76, 0.99, -0.05])), lr = C(carL(t, [-0.2, 0.62, 0.35]));
    const hl: V3 = [wl[0] + (ll[0] - wl[0]) * out1, wl[1] + (ll[1] - wl[1]) * out1, wl[2] + (ll[2] - wl[2]) * out1];
    const hr: V3 = [wr[0] + (lr[0] - wr[0]) * out1, wr[1] + (lr[1] - wr[1]) * out1, wr[2] + (lr[2] - wr[2]) * out1];
    const expr = !hit ? "stern" : t < N.ele + 0.25 ? "shock" : "dazed";
    out.places.push(person(cam, RANGER, q[0], q[1], q[2], front, { mode: "sit", seatH: Math.round(0.22 / (SU * SC7)), expr, blink: hit ? false : lidAt(t, RANGER.i), tilt: hit ? 0.05 + 0.2 * out1 : 0, ...hands(cam, q[0], q[1], q[2], hl, hr, SC7) }, {}, SC7));
    return;
  }
};
/** o pulso esquerdo (relógio) do motorista, para a fumaça (local do cenário C) */
export const watch7 = (t: number): V3 => { const k = clamp01((t - N.apagou) / 0.35); return carL(t, [-0.58 + (-0.76 + 0.58) * k, 0.95 + (0.99 - 0.95) * k, -0.32 + (-0.05 + 0.32) * k]); };
