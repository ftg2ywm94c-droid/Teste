// Vídeo 33: quem está em cena. O médico (o personagem principal do canal: jaleco branco, colete e gravata vinho = cor do episódio)
// e a plateia de médicos (congresso: rindo; Nobel: aplaudindo de pé). Rosto sempre de frente ou 3/4 (§15).
// Regra do V33: ninguém senta em móvel nem deita. A plateia sentada fica na BORDA da frente do assento (o cartão a 3 cm à frente do
// estofado, as pernas caem na frente dele): nada atravessa a poltrona. De pé, sempre no meio do vão entre as fileiras (≥ 30 cm de folga).
import { Outfit, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import { V3, docAt, glassAt, crowdAt, ROWS, STAGE, PODIUM, MICRO, W, walkC, N } from "./f33";

const o = (x: Outfit) => x;
const COAT = "#f2f1ec";
export const DOC_O = o({ jacket: COAT, pants: "#59647a", boots: "#3a2f2a", hat: "hair", hair: "#3a2a20", skin: "#e4ba94", collar: true, vest: "#7a2638", tie: "#7a2638", pockets: true });
const DOC_GREY = o({ ...DOC_O, hair: "#b9b4ae" });
const DOC_HOME = o({ jacket: "#7a2638", pants: "#59647a", boots: "#3a2f2a", hat: "hair", hair: "#3a2a20", skin: "#e4ba94", collar: true });   // em casa: sem jaleco
const DOC: Who = { i: 3301, o: DOC_O, okey: "med33" };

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
const gait = (cam: CamInfo, pf: (t: number) => V3, t0: number, t: number, cyc = 1.2) => {
  let d = 0, a = pf(t0);
  for (let x = t0 + 1 / 60; x <= t + 1e-6; x += 1 / 60) { const b = pf(x); d += Math.hypot(b[0] - a[0], b[2] - a[2]); a = b; }
  const v0 = pf(t - 0.05), v1 = pf(t + 0.05), lat = ((v1[0] - v0[0]) * cam.right.x + (v1[2] - v0[2]) * cam.right.z) / 0.1;
  const lean = 4.5 * Math.max(-1, Math.min(1, lat / 0.35));
  return { phase: d / cyc, tilt: Math.max(-8, Math.min(8, 3.2 * lat + lean)) };
};

// ---- a plateia ----
const CROWD_O: Outfit[] = [
  o({ jacket: COAT, pants: "#4c5568", boots: "#2e2a28", hat: "hair", hair: "#2a1d16", skin: "#e8c09a", collar: true, tie: "#3a5a8a" }),
  o({ jacket: COAT, pants: "#5e5048", boots: "#2e2a28", hat: "hair", hair: "#8a5a34", skin: "#c99572", collar: true, vest: "#3d4a6a" }),
  o({ jacket: COAT, pants: "#4c5568", boots: "#2e2a28", hat: "hair", hair: "#b8b0a8", skin: "#f0caa8", collar: true, tie: "#6a4a2a", moustache: "#b8b0a8" }),
  o({ jacket: COAT, pants: "#3e4458", boots: "#2e2a28", hat: "hair", hair: "#1e1612", skin: "#9a6a4a", collar: true, tie: "#8a6a2a" }),
  o({ jacket: COAT, pants: "#5a5a66", boots: "#2e2a28", hat: "hair", hair: "#5a3a26", skin: "#e2b48e", long: true, collar: true }),
  o({ jacket: COAT, pants: "#4c5568", boots: "#2e2a28", hat: "hair", hair: "#3a3a3e", skin: "#d8a882", collar: true, tie: "#2a6a6a" }),
];
const GALA_O: Outfit[] = CROWD_O.map((x, i) => ({ ...x, jacket: ["#2a2e3a", "#34303a", "#22262e", "#3a2e34", "#5a2a3a", "#2e343e"][i], tie: i === 4 ? undefined : "#e8e4dc", vest: undefined }));
/** quem está sentado onde (fileira, coluna); deixa o corredor do meio vazio */
const SEATS: [number, number][] = [];
for (let r = 0; r < 4; r++) for (let c = 0; c < ROWS.nx; c++) if (c !== 5 && ((r * 7 + c * 3) % 5 !== 0)) SEATS.push([r, c]);

export const ep33 = (cam: CamInfo, t: number, out: Stage) => {
  const front = { side: false, mirror: false };
  // ---- a plateia ----
  const cw = crowdAt(t);
  if (cw !== "none") {
    const gala = t > 49.0, standing = cw === "clap", set = "A" as const;
    SEATS.forEach(([r, c], k) => {
      const zr = ROWS.z0 + r * ROWS.dz, x = ROWS.x0 + c * ROWS.dx + 0.04 * Math.sin(k * 2.3), oi = (k * 5 + r) % 6, of = gala ? GALA_O[oi] : CROWD_O[oi];
      const who: Who = { i: 3310 + oi, o: of, okey: `pl33_${gala ? "g" : "c"}${oi}` };
      const ph = t * (cw === "laugh" ? 9 : 2.2) + k * 1.7;
      const expr = cw === "laugh" ? (k % 3 === 0 ? "grin" : "laugh") : cw === "clap" ? "smile" : k % 4 === 0 ? "neutral" : "stern";
      const nod = cw === "nod" ? Math.round(2 * Math.sin(ph)) / 2 * 0.06 : 0, shake = cw === "laugh" ? Math.round(3 * Math.sin(ph)) : 0;
      const p = W(set, [x, 0, standing ? zr + 0.575 : zr + 0.28]);
      let fo: FrontOpts;
      if (standing) {
        const clapK = Math.abs(Math.sin(t * 9 + k)) > 0.5 ? 0.04 : 0.13, cx = p[0], cy = 1.25, cz = p[2] + 0.18;
        fo = { mode: "stand", expr, blink: false, ...hands(cam, p[0], 0, p[2], [cx - clapK, cy, cz], [cx + clapK, cy, cz]) };
      } else fo = { mode: "sit", seatH: Math.round(ROWS.seat / SU), expr, blink: false, headTilt: nod, tilt: shake };
      out.places.push(person(cam, who, p[0], p[1], p[2], front, fo, {}, 1));
    });
  }

  // ---- o médico ----
  const d = docAt(t);
  if (!d) return;
  const [x, y, z] = d.p, blink = d.eyes === "closed" ? true : lidAt(t, DOC.i);
  const who: Who = d.set === "C" ? { i: 3302, o: DOC_HOME, okey: "med33casa" } : d.grey ? { i: 3303, o: DOC_GREY, okey: "med33gris" } : DOC;
  let grip: Partial<FrontOpts> = {};
  if (d.hands === "glass") { const g = glassAt(t).p; grip = hand1(cam, x, y, z, [g[0], g[1] + 0.05, g[2]]); }
  else if (d.hands === "micro") { const m = W("L", MICRO); grip = hands(cam, x, y, z, [m[0] - 0.12, 1.08, m[2] - 0.05], [m[0] + 0.12, 1.02, m[2] + 0.02]); }
  else if (d.hands === "podium") { const pd = W("A", PODIUM); grip = hands(cam, x, y, z, [pd[0] - 0.22, STAGE.y + 1.08, pd[2] - 0.05], [pd[0] + 0.22, STAGE.y + 1.08, pd[2] - 0.05]); }
  else if (d.hands === "mouth") grip = hand1(cam, x, y, z, [x + 0.03, 1.28, z + 0.14]);
  else if (d.hands === "medal") grip = hands(cam, x, y, z, [x - 0.1, y + 1.12, z + 0.1], [x + 0.1, y + 1.12, z + 0.1]);
  const walking = d.mode === "walk";
  const g = walking ? gait(cam, (s) => W("C", walkC(s)), 30.95, t) : { phase: 0, tilt: 0 };
  const fo: FrontOpts = { mode: walking ? "walk" : "stand", phase: g.phase, tilt: g.tilt + d.tilt, headTilt: d.headTilt, expr: d.expr, blink, swingK: walking ? 1.45 : 1, ...grip };
  out.places.push(person(cam, who, x, y, z, front, fo, {}, 1)); blob(out, x, y, z);
  void N;
};
