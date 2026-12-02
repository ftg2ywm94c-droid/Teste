// Vídeo 25: quem está em cena e o que faz, pelo tempo do vídeo. A mão desenhada vai até o fone 3D (handPt: raio câmera ->
// ponto 3D no plano do cartão), como o relógio do vídeo 24.
import { Outfit, FrontOpts, Expr } from "./toon";
import { CamInfo, Stage, Who, person, blob, lidAt, SU } from "./cast";
import { PETROV, PHONE, OPS, BOSS, LOGBOOK, handsetAt, hoverAt, bossOn, inOrbit, alarmOn, E, sm } from "./f25";

type V3 = [number, number, number];
const o = (x: Outfit) => x;
const SK = ["#fbefdc", "#f8ead6", "#fcf1e0"];
const PETROV_W: Who = { i: 2501, o: o({ jacket: "#5d6a48", pants: "#4a553a", boots: "#1e1c1e", hat: "cap", cap: "#4c573a", buttons: "#e2c15a", skin: SK[0], collar: true, tie: "#3a3d2c", pockets: true }), okey: "petrov" };
const OPER: Who[] = [0, 1].map((k) => ({ i: 2510 + k, o: o({ jacket: k ? "#6f7a58" : "#66724f", pants: "#4a553a", boots: "#1e1c1e", hat: "cap", cap: "#56613f", buttons: "#d6b85a", skin: SK[k + 1], collar: true, tie: "#3a3d2c" }), okey: `oper${k}` }));
const CHEFE_W: Who = { i: 2520, o: o({ jacket: "#4a5640", pants: "#3a4330", boots: "#1a1618", hat: "cap", cap: "#3b4530", buttons: "#e9c95a", moustache: "#9a958c", skin: SK[2], collar: true, tie: "#2a2c22", pockets: true }), okey: "superior" };
export const CAST25 = (): Who[] => [PETROV_W, ...OPER, CHEFE_W];

const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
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

// ---------------- o fone, pelo tempo ----------------
/** onde o fone (3D) está: no gancho, ou na orelha dele (lado do telefone) */
/** a orelha fica na borda da cabeça do cartão, do lado do telefone na tela (o cartão olha para a câmera): pente fino v25b,
 *  antes o fone ficava na frente da testa */
export const earOf = (right: { x: number; z: number }): V3 => { const s = (PHONE[0] - PETROV[0]) * right.x + (PHONE[2] - PETROV[2]) * right.z > 0 ? 1 : -1;
  return [PETROV[0] + s * 0.3 * right.x, PETROV[1] + 1.5, PETROV[2] + s * 0.3 * right.z - 0.04]; };
const REST: V3 = [PHONE[0], PHONE[1] + 0.1, PHONE[2]];
export const handsetPos = (t: number, right: { x: number; z: number }): V3 => lerp3(REST, earOf(right), handsetAt(t));
/** a mão dele: parada perto do corpo, hesita perto do fone, pega o fone */
const HOVER: V3 = [PHONE[0] - 0.05, PHONE[1] + 0.28, PHONE[2] - 0.1];
const handTarget = (t: number, right: { x: number; z: number }): V3 | null => {
  const h = handsetAt(t); if (h > 0) { const p = handsetPos(t, right); return [p[0], p[1] - 0.07, p[2]]; }
  const k = hoverAt(t); return k > 0.02 ? lerp3([PETROV[0] + 0.32, PETROV[1] + 0.9, PETROV[2] + 0.1], HOVER, k) : null;
};

export const ep25 = (cam: CamInfo, t: number, out: Stage) => {
  if (inOrbit(t)) return;
  const front = (w: Who, x: number, y: number, z: number, fo: FrontOpts) => {
    out.places.push(person(cam, w, x, y, z, { side: false, mirror: false }, { mode: "stand", blink: lidAt(t, w.i), ...fo }, {}));
    blob(out, x, y, z);
  };
  const reachTo = (x: number, y: number, z: number, P: V3 | null) => {
    if (!P) return {};
    const h = handPt(cam, x, y, z, P);
    return sideOn(cam, x, z, P) === "R" ? { reachR: h } : { reachL: h };
  };
  // ---- o oficial de serviço ----
  const pe: Expr = t < E.tela ? "stern" : t < E.botao ? "shock" : t < E.mas ? "nervous" : t < E.segundos ? "stern" : t < E.petrov ? "nervous"
    : t < 42.6 ? "stern" : t < E.premio ? "relief" : t < E.historia ? "dazed" : t < E.voce ? "neutral" : alarmOn(t) ? "shock" : "stern";
  const talking = t > 38.0 && t < 41.5 ? 0.25 + 0.25 * Math.abs(Math.sin(t * 11)) : 0;
  front(PETROV_W, PETROV[0], PETROV[1], PETROV[2], { expr: pe, look: t < 14.7 || t > 55 ? 0 : 1, talk: talking, ...reachTo(PETROV[0], PETROV[1], PETROV[2], handTarget(t, cam.right)) });
  // ---- os operadores (nível de baixo) ----
  OPS.forEach((p, k) => front(OPER[k], p[0], p[1], p[2], { expr: alarmOn(t) ? (k ? "shock" : "nervous") : "neutral", look: k ? -1 : 1 }));
  // ---- o superior: a bronca, apontando o diário de bordo ----
  if (bossOn(t)) {
    const pt: V3 | null = t > E.bronca - 0.3 && t < 50.4 ? [LOGBOOK[0], LOGBOOK[1] + 0.04, LOGBOOK[2]] : null;
    front(CHEFE_W, BOSS[0], BOSS[1], BOSS[2], { expr: t < 50.4 ? "stern" : "neutral", look: 1, talk: t > 47.0 && t < 49.6 ? 0.3 + 0.3 * Math.abs(Math.sin(t * 9)) : 0, ...reachTo(BOSS[0], BOSS[1], BOSS[2], pt) });
  }
  void sm;
};
