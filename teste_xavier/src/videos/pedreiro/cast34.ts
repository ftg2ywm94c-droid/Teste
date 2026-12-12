// Vídeo 34: quem está em cena. Ele (o personagem principal do canal: camiseta azul-marinho, capacete amarelo), o encarregado
// (camisa branca, colete laranja, capacete branco), o vizinho de andaime (camiseta vermelha, capacete laranja) e os 2 pedreiros
// que passam rindo. Rosto sempre de frente ou 3/4 (§15). Ninguém senta, deita ou encosta em nada.
import { Outfit, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import { V3, pedAt, encAt, vizAt, walkW, walkersOn, walkerExpr, bucket1At, bucket2At, nozzleAt, rollerAt, Pose, PED } from "./f34";

const o = (x: Outfit) => x;
const SKIN = "#e4ba94";
export const PED_O = o({ jacket: "#26324f", pants: "#6b6f78", boots: "#4a3a2e", hat: "hardhat", cap: "#f2c230", skin: SKIN, collar: true, pockets: true });
const ENC_O = o({ jacket: "#f2f0ea", pants: "#3a4258", boots: "#3a2f2a", hat: "hardhat", cap: "#f6f6f2", skin: "#d8a882", collar: true, vest: "#f07a1e", moustache: "#4a3020", build: "stout" });
const VIZ_O = o({ jacket: "#b8322e", pants: "#4a5060", boots: "#3a2f2a", hat: "hardhat", cap: "#f08a2c", skin: "#c99572" });
const W_O: Outfit[] = [
  o({ jacket: "#8a6a4a", pants: "#4c5568", boots: "#3a2f2a", hat: "hardhat", cap: "#f2c230", skin: "#9a6a4a" }),
  o({ jacket: "#3a7aa8", pants: "#5e5048", boots: "#3a2f2a", hat: "hardhat", cap: "#e8e4dc", skin: "#e8c09a", moustache: "#5a3a26" }),
];
const PEDW: Who = { i: 3401, o: PED_O, okey: "ped34" }, ENCW: Who = { i: 3402, o: ENC_O, okey: "enc34" }, VIZW: Who = { i: 3403, o: VIZ_O, okey: "viz34" };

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
/** fase do passo pela distância percorrida (pés plantados: 1 ciclo = 2 passos = cyc metros) e inclinação para o lado da tela */
const gait = (cam: CamInfo, pf: (t: number) => V3, t0: number, t: number, cyc = 1.2) => {
  let d = 0, a = pf(t0);
  for (let x = t0 + 1 / 60; x <= t + 1e-6; x += 1 / 60) { const b = pf(x); d += Math.hypot(b[0] - a[0], b[2] - a[2]); a = b; }
  const v0 = pf(t - 0.05), v1 = pf(t + 0.05), lat = ((v1[0] - v0[0]) * cam.right.x + (v1[2] - v0[2]) * cam.right.z) / 0.1;
  const lean = 4.5 * Math.max(-1, Math.min(1, lat / 0.35));
  return { phase: d / cyc, tilt: Math.max(-8, Math.min(8, 3.2 * lat + lean)) };
};
const bucketHands = (cam: CamInfo, x: number, y: number, z: number, b: V3) => hands(cam, x, y, z, [b[0] - 0.13, b[1] + 0.2, b[2]], [b[0] + 0.13, b[1] + 0.2, b[2]]);

const front = { side: false, mirror: false };
const place = (cam: CamInfo, out: Stage, who: Who, q: Pose, grip: Partial<FrontOpts>, t: number) => {
  const [x, y, z] = q.p, walking = q.mode === "walk" && !!q.path;
  const g = walking ? gait(cam, q.path!, q.walkT0!, t) : { phase: 0, tilt: 0 };
  const fo: FrontOpts = { mode: walking ? "walk" : "stand", phase: g.phase, tilt: g.tilt + q.tilt, headTilt: q.headTilt, expr: q.expr, look: q.look,
    blink: lidAt(t, who.i), swingK: walking ? 1.45 : 1, ...grip };
  out.places.push(person(cam, who, x, y, z, front, fo, {}, 1)); blob(out, x, y, z);
};

export const ep34 = (cam: CamInfo, t: number, out: Stage) => {
  // ---- ele ----
  const pd = pedAt(t);
  if (pd) {
    const [x, y, z] = pd.p; let grip: Partial<FrontOpts> = {};
    if (pd.hands === "bucket") grip = bucketHands(cam, x, y, z, bucket1At(t).p);
    else if (pd.hands === "hose") { const n = nozzleAt(t).p; grip = hands(cam, x, y, z, [n[0] - 0.06, n[1] - 0.02, n[2] - 0.06], [n[0] + 0.05, n[1], n[2] + 0.05]); }
    else if (pd.hands === "wallTouch") grip = hand1(cam, x, y, z, [x + 0.5, 1.15, -1.45]);
    else if (pd.hands === "twoBuckets") { const a = bucket1At(t).p, b = bucket2At(t)?.p ?? a; grip = hands(cam, x, y, z, [a[0], a[1] + 0.22, a[2]], [b[0], b[1] + 0.22, b[2]]); }
    place(cam, out, PEDW, pd, grip, t);
  }
  // ---- o encarregado ----
  const ec = encAt(t);
  if (ec) {
    const [x, y, z] = ec.p; let grip: Partial<FrontOpts> = {};
    if (ec.expr === "laugh") grip = hand1(cam, x, y, z, [x - 0.05, 0.95, z + 0.2]);                       // a mão na barriga, gargalhando
    if (t >= 7.8 && t < 10.9) { const bd: V3 = [x - 0.25, 1.0, z + 0.25]; grip = hands(cam, x, y, z, t < 9.2 ? [x + 0.45, 1.85, z + 0.1] : [x - 0.12, 1.08, z + 0.3], bd); }   // aponta o sol / bate na prancheta
    if (ec.hands === "pocket") grip = hand1(cam, x, y, z, [PED[0] + 0.2, 0.9, PED[2] + 0.2]);           // o dedo no bolso dele
    if (ec.hands === "bucket") { const b = bucket2At(t); if (b && b.held === "enc") grip = hand1(cam, x, y, z, [b.p[0], b.p[1] + 0.22, b.p[2]]); }
    place(cam, out, ENCW, ec, grip, t);
  }
  // ---- o vizinho ----
  const vz = vizAt(t);
  if (vz) {
    const [x, y, z] = vz.p; let grip: Partial<FrontOpts> = {};
    if (vz.roller) { const r = rollerAt(t); grip = hands(cam, x, y, z, r.hand, [r.hand[0] - 0.1, r.hand[1] + 0.32, r.hand[2] - 0.12]); }
    else if (t >= 26.9 && t < 31.15) grip = hand1(cam, x, y, z, [x + 0.35, 1.45, z + 0.2]);              // joinha
    place(cam, out, VIZW, vz, grip, t);
  }
  // ---- os 2 pedreiros que passam ----
  if (walkersOn(t)) for (const k of [0, 1] as const) {
    const p = walkW(k, t), who: Who = { i: 3404 + k, o: W_O[k], okey: `w34_${k}` };
    let grip: Partial<FrontOpts> = {};
    if (k === 0) grip = hands(cam, p[0], 0, p[2], [p[0] + 0.32, 0.72, p[2] - 0.22], [p[0] + 0.32, 0.72, p[2] + 0.22]);   // as alças do carrinho de mão
    else grip = t > 17.1 ? hand1(cam, p[0], 0, p[2], [p[0] - 0.05, 0.95, p[2] + 0.2]) : {};                                   // a mão na barriga, rindo
    const q: Pose = { p, mode: "walk", expr: walkerExpr(k, t), look: -0.5, hands: "none", tilt: 0, headTilt: 0, walkT0: 15.4, path: (s) => walkW(k, s) };
    place(cam, out, who, q, grip, t);
  }
};
