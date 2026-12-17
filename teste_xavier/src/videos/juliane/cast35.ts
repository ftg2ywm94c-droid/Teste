// Vídeo 35: quem está em cena. Juliane (17 anos: cabelo castanho comprido, vestido amarelo-claro sem manga), a mãe (só dentro do avião,
// antes do rasgo), os passageiros das outras fileiras, o pai (só na lembrança) e os 3 lenhadores no barco. Rosto sempre de frente (§15).
import * as THREE from "three";
import { Outfit, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import { cardPose, separatePair, type CardPose } from "./contato";
import { SEAT_EDGE, V3, SETS, Pose, julAt, maeAt, paiAt, lenAt, PAX, paxOn, JUL_C, boatAt, type SetId } from "./f35";

const o = (x: Outfit) => x;
export const JUL_O = o({ jacket: "#f3d870", pants: "#f0c6a4", boots: "#8a5a3a", hat: "hair", hair: "#5a3824", long: true, dress: "#f3d870", skin: "#f2cdb0" });
const MAE_O = o({ jacket: "#8a2f4a", pants: "#3a3446", boots: "#3a2a22", hat: "cap", cap: "#24180f", skin: "#efc9a8", collar: true, head: 0.96 });
const PAI_O = o({ jacket: "#b89a6a", pants: "#5a4a3a", boots: "#3a2a22", hat: "cap", cap: "#d8c49a", skin: "#e8bf9c", moustache: "#6a4a32", pockets: true });
const LEN_O: Outfit[] = [
  o({ jacket: "#b8443a", pants: "#3a3f52", boots: "#2a2220", hat: "cap", cap: "#e8dcc0", skin: "#b07a52", moustache: "#2a1a12" }),
  o({ jacket: "#3a5a8a", pants: "#4a4038", boots: "#2a2220", hat: "hair", hair: "#1e1814", skin: "#9a6a48" }),
  o({ jacket: "#8a6a3a", pants: "#3a3f52", boots: "#2a2220", hat: "cap", cap: "#d0703a", skin: "#c08a60" }),
];
const PAX_O = (v: number): Outfit => ({ jacket: ["#4a5a7a", "#7a4a3a", "#3a6a5a", "#8a7a5a", "#5a4a6a", "#a8a49a"][v % 6], pants: "#3a3a44", boots: "#2a2420", hat: "hair",
  hair: ["#2a201a", "#5a3a24", "#9a8a7a", "#1a1614", "#7a5232"][v % 5], long: v % 3 === 1, skin: ["#f0c9a5", "#d9a47c", "#b07a52", "#e8bf9c"][v % 4] });
const JUL: Who = { i: 3501, o: JUL_O, okey: "jul35" }, MAE: Who = { i: 3502, o: MAE_O, okey: "mae35" }, PAI: Who = { i: 3503, o: PAI_O, okey: "pai35" };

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
const hand1 = (cam: CamInfo, x: number, y: number, z: number, a: V3, sc = 1) => {
  const pa = handPt(cam, x, y, z, a, sc), r = (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z;
  return r > 0 ? { reachR: pa } : { reachL: pa };
};
/** fase do passo pela distância percorrida (pés plantados) e inclinação para o lado da tela */
const gait = (cam: CamInfo, pf: (t: number) => V3, t0: number, t: number, cyc = 1.0) => {
  let d = 0, a = pf(t0);
  for (let x = t0 + 1 / 60; x <= t + 1e-6; x += 1 / 60) { const b = pf(x); d += Math.hypot(b[0] - a[0], b[2] - a[2]); a = b; }
  const v0 = pf(t - 0.05), v1 = pf(t + 0.05), lat = ((v1[0] - v0[0]) * cam.right.x + (v1[2] - v0[2]) * cam.right.z) / 0.1;
  return { phase: d / cyc, tilt: Math.max(-7, Math.min(7, 3.0 * lat)) };
};
const tc = new THREE.Vector3();
/** os pontos das mãos (no mundo) para cada gesto */
const gripOf = (cam: CamInfo, q: Pose, X: number, Y: number, Z: number, t: number): Partial<FrontOpts> => {
  const r = cam.right, toC = tc.set(cam.pos.x - X, 0, cam.pos.z - Z).normalize();
  const at = (side: number, up: number, fwd: number): V3 => [X + r.x * side + toC.x * fwd, Y + up, Z + r.z * side + toC.z * fwd];
  switch (q.hands) {
    case "gift": return hands(cam, X, Y, Z, at(-0.11, 0.66, 0.2), at(0.11, 0.66, 0.2));
    case "armrest": return hands(cam, X, Y, Z, at(-0.27, 0.62, 0.05), at(0.27, 0.62, 0.05));
    case "hair": return hand1(cam, X, Y, Z, [SETS.C[0] + JUL_C[0] + 0.1, 1.18, SETS.C[2] + JUL_C[2] - SEAT_EDGE]);
    case "shoulder": return hand1(cam, X, Y, Z, at(-0.12, 1.22, 0.08));
    case "mouth": return hands(cam, X, Y, Z, at(-0.07, 1.44, 0.16), at(0.07, 1.44, 0.16));
    case "wave": { const w = 0.12 * Math.sin(t * 9); return hand1(cam, X, Y, Z, at(0.32 + w, 1.95, 0.05)); }
    case "ground": { const k = Math.min(1, Math.max(0, (t - 33.05) / 1.2)); return hands(cam, X, Y, Z, at(-0.35, 0.1 + 0.6 * k, 0.1), at(0.35, 0.1 + 0.6 * k, 0.1)); }
    case "paddle": return hands(cam, X, Y, Z, at(0.22, 1.2, 0.1), at(0.3, 0.75, 0.15));
    case "point": return hand1(cam, X, Y, Z, at(-0.55, 1.05, 0.35));
    default: return {};
  }
};
const place = (cam: CamInfo, out: Stage, who: Who, q: Pose & { yaw?: number }, t: number, opts: { shadow?: boolean; headK?: number; cp?: CardPose } = {}) => {
  // regra de contato (CLAUDE.md §15): a posição do cartão vem de contato.ts (a mesma que o teste de penetração mede)
  const cp = opts.cp ?? cardPose(q, cam, opts.headK ?? 1), { X, Y, Z, fwd, sx, sz } = cp;
  const walking = q.mode === "walk" && !!q.path;
  const g = walking ? gait(cam, (s) => q.path!(s), q.walkT0!, t) : { phase: 0, tilt: 0 };
  const fo: FrontOpts = { mode: walking ? "walk" : q.mode === "sit" ? "sit" : "stand", phase: g.phase, tilt: g.tilt + cp.tilt, headTilt: q.headTilt, expr: q.expr as FrontOpts["expr"],
    look: q.look, blink: q.blink ?? lidAt(t, who.i), swingK: walking ? 1.4 : 1, seatH: q.seatH, back: q.back,
    ...(q.mode === "sit" && q.hands === "armrest"   // mãos travadas em cima dos braços da cadeira (topo a 0,64 m, frente a 0,24 m do centro do assento)
      ? hands(cam, X, Y, Z, [sx + 0.2 * fwd[0] + 0.25 * fwd[1], Y + 0.665, sz + 0.2 * fwd[1] - 0.25 * fwd[0]], [sx + 0.2 * fwd[0] - 0.25 * fwd[1], Y + 0.665, sz + 0.2 * fwd[1] + 0.25 * fwd[0]])
      : gripOf(cam, q, X, Y, Z, t)) };
  const pl = person(cam, who, X, Y, Z, { side: false, mirror: false }, fo, {}, 1);
  if (cp.quat) { pl.quat = cp.quat; out.places.push(pl); return; }
  pl.yaw = cp.yaw; if (cp.roll) pl.roll = cp.roll;
  out.places.push(pl);
  if (opts.shadow !== false && !q.roll && q.mode !== "sit") blob(out, X, Y, Z);
};
/** quem aparece em cada lugar neste instante */
export const ep35 = (cam: CamInfo, t: number, set: SetId, out: Stage) => {
  const j = julAt(t), m = maeAt(t);
  const cj = j && j.set === set ? cardPose(j, cam, 1, true) : undefined, cm = m && m.set === set ? cardPose(m, cam, 0.96) : undefined;
  if (cj && cm) separatePair(cj, cm);   // as duas lado a lado: nunca no mesmo plano
  if (j && cj) place(cam, out, JUL, j, t, { shadow: j.set !== "S" && j.p[1] > -0.1, cp: cj });
  if (m && cm) place(cam, out, MAE, m, t, { headK: 0.96, cp: cm });
  const p = paiAt(t); if (p && p.set === set) place(cam, out, PAI, p, t);
  lenAt(t).forEach((q, k) => { if (q.set === set) place(cam, out, { i: 3510 + k, o: LEN_O[k], okey: `len35_${k}` }, q, t, { shadow: false }); });
  if (set === "C" && paxOn(t)) for (const px of PAX) {
    const camBehind = cam.pos.z - SETS.C[2] > px.p[2] + 0.2;
    place(cam, out, { i: 3600 + px.v, o: PAX_O(px.v), okey: `pax35_${px.v}` }, { set: "C", p: px.p, seatFwd: [0, -1], mode: "sit", seatH: 232, expr: px.v % 3 ? "neutral" : "smile", back: camBehind, look: (px.v % 5) / 5 - 0.4, yaw: camBehind ? 0 : Math.PI }, t);
  }
  void boatAt;
};
