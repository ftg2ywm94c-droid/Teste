// Teste automático de penetração do V35 (regra permanente de física de contato, CLAUDE.md §15).
// Cada personagem é o cartão 2D desenhado no mundo: a silhueta (cabeça, tronco, coxas, canelas, pés, mãos) sai das
// mesmas medidas do toon.ts (unidade de desenho × SU = metros) e é posta no plano do cartão como o world35 põe
// (posição, giro para a câmera, rolagem, escala). Os obstáculos são as caixas/cilindros dos modelos (cadeiras e
// bagageiros do blender/aviao35.py, casco da cabine, troncos, cabana, tora, barco, entulho da queda).
// Para cada quadro (30 fps): penetração de cada ponto da silhueta (folga de 2 cm) em cada obstáculo, e o corte
// entre cartões de personagens diferentes (os dois planos se cruzando dentro das duas silhuetas).
// Uso: npx esbuild scripts/contato35.ts --bundle --platform=node --outfile=<tmp>/c.js && node <tmp>/c.js [relatorio.md]
import * as THREE from "three";
import {
  julAt, maeAt, paiAt, lenAt, PAX, paxOn, cam35, rollAt, shotAt, SETS, TOTAL35, HER_ROW, ROW_L, ROW_R, rowZ, PITCH, herRowC, tearAt,
  seatS, BREAK, N, riverH, FALL_HOLE, LAYERS, leafY, rx, HUT, STEP, PAI, SLEEP, LAND, boatAt, type Pose, type V3, type SetId,
} from "../src/videos/juliane/f35";
import { writeFileSync } from "fs";
import { cardPose, separatePair, silhouette, toLocal, type CardPose } from "../src/videos/juliane/contato";

const TAU = Math.PI * 2;
const hash = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

// ---------------- câmera e cartões no mundo (igual ao world35 + cast35) ----------------
type Card = { who: string; set: SetId; pts: THREE.Vector3[]; feet: THREE.Vector3[]; n: THREE.Vector3; o: THREE.Vector3; mode: string };
const cameraAt = (t: number) => {
  const c = cam35(t), cam = new THREE.PerspectiveCamera(c.fov, 9 / 16, 0.03, 5000);
  cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(rollAt(t)); cam.updateMatrixWorld();
  return { cam, right: V().setFromMatrixColumn(cam.matrixWorld, 0) };
};
const cardOf = (who: string, q: Pose & { yaw?: number }, cam: THREE.Camera, right: THREE.Vector3, headK = 1, cpIn?: CardPose, long = false): Card => {
  const cp = cpIn ?? cardPose(q, { pos: cam.position, right }, headK);
  const m = new THREE.Object3D(); m.rotation.order = "YXZ"; m.position.set(cp.X, cp.Y, cp.Z);
  if (cp.quat) m.quaternion.set(...cp.quat); else m.rotation.set(0, cp.yaw, cp.roll);
  m.updateMatrixWorld();
  const sil = silhouette({ ...q, tilt: cp.tilt }, headK, long), tw = (p: [number, number]) => { const [x, y] = toLocal(p); return V(x, y, 0).applyMatrix4(m.matrixWorld); };
  return { who, set: q.set, pts: sil.body.map(tw), feet: sil.feet.map(tw), n: V(0, 0, 1).applyQuaternion(m.quaternion), o: m.position.clone(),
    mode: q.flat !== undefined ? "deitada" : q.roll ? "rolada" : q.mode };
};

// ---------------- obstáculos ----------------
type Obb = { name: string; inv: THREE.Matrix4; h: THREE.Vector3 };   // caixa: inverso da matriz mundo + meia-medida
type Cyl = { name: string; x: number; z: number; r: number; y0: number; y1: number };
const obb = (name: string, mw: THREE.Matrix4, c: V3, half: V3): Obb => {
  const m = mw.clone().multiply(new THREE.Matrix4().makeTranslation(...c));
  return { name, inv: m.invert(), h: V(...half) };
};
const penObb = (b: Obb, p: THREE.Vector3) => {   // profundidade dentro da caixa (≤ 0 = fora)
  const l = p.clone().applyMatrix4(b.inv);
  return Math.min(b.h.x - Math.abs(l.x), b.h.y - Math.abs(l.y), b.h.z - Math.abs(l.z));
};
const penCyl = (c: Cyl, p: THREE.Vector3) => (p.y < c.y0 || p.y > c.y1 ? -1 : c.r - Math.hypot(p.x - c.x, p.z - c.z));
const box = (name: string, mw: THREE.Matrix4, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) =>
  obb(name, mw, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2]);
/** fileira de n cadeiras (blender/aviao35.py seat_row), no espaço da fileira: frente em −z, alto em +y, origem no chão no centro */
const rowBoxes = (tag: string, n: number, mw: THREE.Matrix4): Obb[] => {
  const out: Obb[] = [], W = 0.5, X0 = (-W * n) / 2;
  for (let i = 0; i < n; i++) {
    const x = X0 + W * (i + 0.5);
    out.push(box(`${tag} almofada`, mw, x - 0.22, x + 0.22, 0.38, 0.5, -0.26, 0.2));
    // encosto: caixa inclinada 10° para trás (gira em volta da base)
    const m = mw.clone().multiply(new THREE.Matrix4().makeTranslation(x, 0.48, 0.24)).multiply(new THREE.Matrix4().makeRotationX(-0.1745));
    out.push(obb(`${tag} encosto`, m, [0, 0.32, 0], [0.22, 0.32, 0.06]));
  }
  for (let i = 0; i <= n; i++) { const x = X0 + W * i; out.push(box(`${tag} braço`, mw, x - 0.03, x + 0.03, 0.55, 0.64, -0.24, 0.18)); }
  out.push(box(`${tag} trilho`, mw, X0 + 0.05, -X0 - 0.05, 0.3, 0.36, -0.2, 0.15));
  return out;
};
const M = (x: number, y: number, z: number, e?: THREE.Euler, extra?: (o: THREE.Object3D) => void) => {
  const o = new THREE.Object3D(); o.position.set(x, y, z); if (e) o.rotation.copy(e); extra?.(o); o.updateMatrixWorld(); return o.matrixWorld.clone();
};
const faceRowM = (seat: V3, cam: THREE.Camera, wob: number, t: number) => {
  const yaw = Math.atan2(-(cam.position.x - seat[0]), -(cam.position.z - seat[2]));
  return M(0, 0, 0, undefined, (o) => { o.rotation.set(0, yaw, 0); o.rotateZ(wob * Math.sin(t * 2.3)); o.rotateX(wob * 0.5 * Math.sin(t * 1.7 + 1));
    const off = V(0.5, 0, 0).applyEuler(new THREE.Euler(0, yaw, 0)); o.position.set(seat[0] + off.x, seat[1], seat[2] + off.z); });
};
// troncos (as mesmas fórmulas do world35)
const trF: Cyl[] = [], crF: [number, number, number, number][] = [];
const crownF = (x: number, z: number, rad: number, h: number) => { if (rad > 0.4 && Math.hypot(x - FALL_HOLE[0], z - FALL_HOLE[1]) > FALL_HOLE[2] + 1.15 * (4 + rad * 4)) crF.push([SETS.F[0] + x, h - 2, z, 4 + rad * 4]); };
for (let k = 0; k < 70; k++) { const a = hash(k * 1.7) * TAU, d = 3.2 + 40 * hash(k * 2.9) ** 1.3, x = d * Math.cos(a), z = d * Math.sin(a);
  if (Math.hypot(x - 0.1, z - 1.5) < 2.4 || Math.hypot(x - 1.2, z - 4.3) < 2 || Math.hypot(x - 1.7, z - 6.2) < 2) continue; const r = 0.25 + 1.0 * hash(k * 3.3) ** 2; trF.push({ name: "tronco", x: SETS.F[0] + x, z, r, y0: -1, y1: 40 }); crownF(x, z, r, 26 + 12 * hash(k)); }
for (const [x, z, r, h] of [[-3.4, -2.6, 1.1, 34], [2.9, -3.8, 0.8, 32], [-4.2, 3.2, 0.5, 28], [4.6, 1.0, 0.45, 26]]) { trF.push({ name: "tronco", x: SETS.F[0] + x, z, r, y0: -1, y1: 40 }); crownF(x, z, r, h); }
const trR: Cyl[] = [];
for (let k = 0; k < 120; k++) { const z = -40 + 90 * hash(k * 1.9), side = k % 2 ? 1 : -1, d = 3.4 + 22 * hash(k * 2.7) ** 1.4, x = rx(z) + side * d;
  if (Math.hypot(x - HUT[0], z - HUT[2]) < 4.5 || Math.hypot(x - PAI[0], z - PAI[2]) < 1.8 || Math.hypot(x - SLEEP[0], z - SLEEP[2]) < 1.6) continue; trR.push({ name: "tronco", x: SETS.R[0] + x, z, r: 0.22 + 0.9 * hash(k * 3.1) ** 2, y0: -2, y1: 40 }); }
const ID = new THREE.Matrix4();
const hutR: (Obb | Cyl)[] = (() => {
  const [hx, , hz] = HUT, X = SETS.R[0] + hx, out: (Obb | Cyl)[] = [];
  for (const dx of [-2.2, 0, 2.2]) for (const dz of [-1.6, 1.6]) out.push({ name: "estaca da cabana", x: X + dx, z: hz + dz, r: 0.11, y0: -0.35, y1: 1.55 });
  out.push(box("piso da cabana", ID, X - 2.4, X + 2.4, 1.4, 1.52, hz - 1.8, hz + 1.8));
  out.push(box("parede da cabana", ID, X - 2.4, X + 2.4, 1.52, 3.1, hz - 1.8, hz - 1.7), box("parede da cabana", ID, X - 2.4, X - 2.3, 1.52, 3.1, hz - 1.8, hz + 1.8), box("parede da cabana", ID, X - 2.4, X - 0.4, 1.52, 3.1, hz + 1.7, hz + 1.8));
  out.push({ name: "tambor", x: X + 1.4, z: hz - 1.0, r: 0.28, y0: 1.52, y1: 2.38 });
  return out;
})();
const STEP_BOX = box("tora-degrau", ID, SETS.R[0] + STEP[0] - 0.5, SETS.R[0] + STEP[0] + 0.5, STEP[1] - 0.25, STEP[1] + 0.35, STEP[2] - 0.22, STEP[2] + 0.22);

const obstaclesAt = (t: number, set: SetId, cam: THREE.Camera): { obb: Obb[]; cyl: Cyl[]; special: ((p: THREE.Vector3) => [string, number] | null)[] } => {
  const obbs: Obb[] = [], cyls: Cyl[] = [], special: ((p: THREE.Vector3) => [string, number] | null)[] = [];
  const o = SETS[set];
  if (set === "C") {
    for (let k = 0; k <= HER_ROW; k++) {
      const herRow = k === HER_ROW;
      const r9 = herRowC(t);
      const mwL = herRow ? M(o[0] + r9.p[0], r9.p[1], r9.p[2], new THREE.Euler(0, r9.rotY, r9.rotZ)) : M(o[0] + ROW_L, 0, rowZ(k));
      obbs.push(...rowBoxes(herRow ? "fileira dela" : `fileira ${k}`, 3, mwL), ...rowBoxes(`fileira ${k} (direita)`, 2, M(o[0] + ROW_R, 0, rowZ(k))));
    }
    const NP = Math.floor(12 / PITCH);
    for (let k = 0; k < NP; k++) for (const s of [-1, 1]) {
      const zc = rowZ(k), torn = s < 0 && (k === HER_ROW || k === HER_ROW + 1) && tearAt(t) > 0.5, open = (k === 7 || k === 8) && t >= 11.9;
      if (!torn) obbs.push(box("bagageiro", ID, o[0] + (s > 0 ? 0.55 : -1.42), o[0] + (s > 0 ? 1.42 : -0.55), 1.94, 2.24, zc - 0.42, zc + 0.42));
      if (!torn && !open) obbs.push(box("porta do bagageiro", ID, o[0] + (s > 0 ? 0.55 : -0.57), o[0] + (s > 0 ? 0.57 : -0.55), 1.88, 2.16, zc - 0.41, zc + 0.41));
    }
    special.push((p) => {   // casco: círculo de raio 1,73 com centro a 0,9 m do piso; o rasgo da fileira dela abre a parede esquerda
      const x = p.x - o[0], r = Math.hypot(x, p.y - 0.9), zc = rowZ(HER_ROW);
      if (x < 0 && tearAt(t) > 0.5 && p.z > rowZ(HER_ROW + 1) - 0.43 && p.z < zc + 0.43) return null;   // o rasgo: painel dela e o da frente
      if (p.y < -0.5 || p.y > 3) return null;
      return r > 1.73 && r < 1.9 ? ["parede da cabine", r - 1.73] : null;
    });
    special.push((p) => (Math.abs(p.x - o[0]) < 1.7 && p.y < -0.0 && p.y > -1 ? ["piso da cabine", -p.y] : null));
  }
  if (set === "S") {
    const jul = julAt(t);
    const sOn = (t >= 2.27 && t < 5.02) || (t >= 17.2 && t < 28.0);
    if (sOn && jul) obbs.push(...rowBoxes("fileira dela", 3, faceRowM([o[0] + jul.p[0], jul.p[1], jul.p[2]], cam, t < 5.02 ? 0.25 : t < 23.17 ? 0.2 : 0.1, t)));
    if (sOn && t < 23.17) for (let k = 0; k < 3; k++) {
      const s0 = seatS(t), u = t - (t < 5.02 ? 2.27 : 17.2);
      const mw = M(s0[0] + [-9, 12, -4][k] - [3, -2, 1][k] * u, s0[1] + [6, -4, 14][k] + [2.5, -1.5, 3.5][k] * u, s0[2] + [-14, -9, 11][k] + [0.8, -0.6, 0.5][k] * u,
        new THREE.Euler(t * [1.3, 0.9, 1.7][k], t * [0.7, 1.5, 0.4][k], t * [0.4, 1.1, 0.9][k]));
      obbs.push(...rowBoxes("fileira solta", 3, mw));
    }
    for (let k = 0; k < 34; k++) {
      let mw: THREE.Matrix4 | null = null;
      if (t >= N.meio && t < 5.02) { const u = t - N.meio, p = BREAK; mw = M(p[0] + (hash(k) - 0.5) * 30 * u - 2.2 * u, p[1] + (hash(k + 1) - 0.5) * 18 * u - 5 * u * u, p[2] + (hash(k + 2) - 0.6) * 30 * u, new THREE.Euler(t * (2 + hash(k) * 6), t * 3 + k, t * (1 + hash(k + 4) * 5))); }
      else if (t >= 17.2 && t < 23.17 && k < 14) { const s0 = seatS(t); mw = M(s0[0] + (hash(k) - 0.5) * 22, s0[1] + (hash(k + 1) - 0.5) * 16 + ((t * 4 + k) % 10) - 5, s0[2] + (hash(k + 2) - 0.5) * 22, new THREE.Euler(t * 3 + k, t * 2, t * (1 + hash(k) * 4))); }
      if (mw) obbs.push(obb("pedaço do avião", mw, [0, 0, 0], [(0.3 + hash(k) * 1.4) / 2, 0.02, (0.2 + hash(k + 3) * 0.9) / 2]));
    }
  }
  if (set === "F") {
    cyls.push(...trF);
    const jul = julAt(t), parar = N.parar;
    if (t >= 28.0 && t < parar + 0.4 && jul) obbs.push(...rowBoxes("fileira dela", 3, faceRowM([o[0] + jul.p[0], jul.p[1], jul.p[2]], cam, t < parar ? 0.15 : 0, t)));
    else if (t >= parar + 0.4) obbs.push(...rowBoxes("fileira tombada", 3, M(o[0] + LAND[0] + 0.3, 0.74, LAND[2] - 0.2, new THREE.Euler(0, -0.9, 1.35))));
    obbs.push(box("tronco caído", ID, o[0] - 2.6 - 0.9, o[0] - 2.6 + 0.9, 0, 0.5, -2.4 - 0.3, -2.4 + 0.3));
    special.push((p) => (p.y < -0.0 ? ["chão da mata", -p.y] : null));
    special.push((p) => {   // camadas de folhas: lâmina de 10 cm; atravessar = estar dentro dela fora do vão (profundidade = quanto passou da borda do vão)
      const x = p.x - o[0], d = Math.hypot(x - FALL_HOLE[0], p.z - FALL_HOLE[1]) - FALL_HOLE[2];
      if (d <= 0) return null;
      for (let i = 0; i < LAYERS.length; i++) if (Math.abs(p.y - leafY(LAYERS[i], 11 + i, x, p.z)) < 0.1) return ["camada de folhas", d];
      return null;
    });
    special.push((p) => {   // copas: elipsoide conservador (1,15 r na horizontal, 0,72 r para cima, 0,45 r para baixo)
      for (const [cx, cy, cz, r] of crF) { const dy = p.y - cy, nx = (p.x - cx) / (1.15 * r), nz = (p.z - cz) / (1.15 * r), ny = dy / ((dy > 0 ? 0.72 : 0.45) * r), n = Math.hypot(nx, ny, nz);
        if (n < 1) return ["copa", (1 - n) * 0.45 * r]; }
      return null;
    });
  }
  if (set === "R") {
    cyls.push(...trR);
    for (const h of hutR) ("inv" in h ? obbs : cyls).push(h as never);
    obbs.push(STEP_BOX);
    const bOn = t >= 55.69 && t < 61.75;
    if (bOn) { const b = boatAt(t), bx = o[0] + b[0];
      special.push((p) => {   // casco do barco: meio cilindro r 0,55 achatado 0,6, 5,2 m, fundo em y = b + 0,33 − 0,6·√(0,55² − dx²)
        const dx = p.x - bx, dz = p.z - b[2]; if (Math.abs(dz) > 2.6 || Math.abs(dx) > 0.55) return null;
        const yb = b[1] + 0.33 - 0.6 * Math.sqrt(0.55 * 0.55 - dx * dx); return p.y < yb && p.y > yb - 0.3 ? ["casco do barco", yb - p.y] : null; });
    }
    special.push((p) => { const g = riverH(p.x - o[0], p.z); return p.y < g ? ["chão/fundo do riacho", g - p.y] : null; });
  }
  return { obb: obbs, cyl: cyls, special };
};

// ---------------- varredura ----------------
type Hit = { t: number; f: number; who: string; what: string; depth: number };
const hits: Hit[] = [];
const feetLog: Hit[] = [];
const CLEAR = 0.02;   // folga: a silhueta pode encostar, não entrar
let maxAny = { d: 0, t: 0, who: "", what: "" };   // a maior penetração de todas, mesmo abaixo de 2 cm
const track = (d: number, t: number, who: string, what: string) => { if (d > maxAny.d) maxAny = { d, t, who, what }; };
const cardCross = (a: Card, b: Card): number => {   // os dois planos se cruzam dentro das duas silhuetas? retorna quanto (m) a silhueta de b fura o plano de a
  const sa = b.pts.map((p) => p.clone().sub(a.o).dot(a.n));
  const pos = sa.filter((d) => d > 0.005).length, neg = sa.filter((d) => d < -0.005).length;
  if (!pos || !neg) {   // no mesmo plano (cartões colados): conta se as silhuetas se sobrepõem
    if (pos || neg) return 0;
    for (const p of b.pts) for (const q of a.pts) if (p.distanceTo(q) < 0.03) return 0.05;
    return 0;
  }
  // a linha de cruzamento cai dentro da silhueta de a? (algum ponto de b perto do plano de a e perto de algum ponto de a)
  let best = 0;
  b.pts.forEach((p, i) => { if (Math.abs(sa[i]) < 0.03) for (const q of a.pts) if (p.distanceTo(q) < 0.03) { best = Math.max(best, Math.min(pos, neg) / b.pts.length); break; } });
  return best > 0 ? Math.min(Math.max(...sa), -Math.min(...sa)) : 0;
};
for (let f = 0; f < TOTAL35; f++) {
  const t = f / 30, shot = shotAt(t), set = shot.set, { cam, right } = cameraAt(t);
  const cards: Card[] = [];
  const add = (who: string, q: Pose | null, headK = 1, yaw?: number) => { if (q && q.set === set) cards.push(cardOf(who, { ...q, yaw }, cam, right, headK)); };
  { const j = julAt(t), m = maeAt(t), cl = { pos: cam.position, right };
    const cj = j && j.set === set ? cardPose(j, cl, 1, true) : undefined, cm = m && m.set === set ? cardPose(m, cl, 0.96) : undefined;
    if (cj && cm) separatePair(cj, cm);
    if (j && cj) cards.push(cardOf("Juliane", j, cam, right, 1, cj, true)); if (m && cm) cards.push(cardOf("mãe", m, cam, right, 0.96, cm)); }
  add("pai", paiAt(t));
  lenAt(t).forEach((q, k) => add(`lenhador ${k + 1}`, q));
  if (set === "C" && paxOn(t)) for (const px of PAX) { const behind = cam.position.z - SETS.C[2] > px.p[2] + 0.2; add(`passageiro ${px.v}`, { set: "C", p: px.p, seatFwd: [0, -1], mode: "sit", seatH: 232, expr: "neutral" }, 1, behind ? 0 : Math.PI); }
  const ob = obstaclesAt(t, set, cam);
  for (const c of cards) {
    let worst: Hit | null = null;
    for (const p of c.pts) {
      for (const b of ob.obb) { const d = penObb(b, p); track(d, t, c.who, b.name); if (d > CLEAR && (!worst || d > worst.depth)) worst = { t, f, who: c.who, what: b.name, depth: d }; }
      for (const y of ob.cyl) { const d = penCyl(y, p); track(d, t, c.who, y.name); if (d > CLEAR && (!worst || d > worst.depth)) worst = { t, f, who: c.who, what: y.name, depth: d }; }
      for (const sp of ob.special) { const r = sp(p); if (r) track(r[1], t, c.who, r[0]); if (r && r[1] > CLEAR && (!worst || r[1] > worst.depth)) worst = { t, f, who: c.who, what: r[0], depth: r[1] }; }
    }
    // pés: não podem entrar em nada (a sola pode encostar no chão)
    for (const p of c.feet) {
      for (const b of ob.obb) { const d = penObb(b, p); track(d, t, c.who, b.name); if (d > CLEAR && (!worst || d > worst.depth)) worst = { t, f, who: c.who, what: `${b.name} (pé)`, depth: d }; }
      for (const y of ob.cyl) { const d = penCyl(y, p); track(d, t, c.who, y.name); if (d > CLEAR && (!worst || d > worst.depth)) worst = { t, f, who: c.who, what: `${y.name} (pé)`, depth: d }; }
      for (const sp of ob.special) { const r = sp(p); if (r) track(r[1], t, c.who, r[0]); if (r && r[1] > CLEAR && (!worst || r[1] > worst.depth)) worst = { t, f, who: c.who, what: `${r[0]} (pé)`, depth: r[1] }; }
    }
    if (worst) hits.push(worst);
    // pé de quem está em pé/andando: pelo menos uma sola encostando (≤ 2 cm do chão/fundo do barco) — o pé que está no passo pode subir
    if (c.mode === "stand" || c.mode === "walk") {
      const b = boatAt(t);
      const gap = Math.min(...c.feet.map((p) => {
        const dx = p.x - SETS.R[0] - b[0], dz = p.z - b[2];
        const g = set === "R" ? (c.who.startsWith("lenhador") && Math.abs(dx) < 0.55 && Math.abs(dz) < 2.6 ? b[1] + 0.33 - 0.6 * Math.sqrt(0.55 * 0.55 - dx * dx) : riverH(p.x - SETS.R[0], p.z)) : 0;
        return p.y - g; }));
      if (gap > CLEAR) feetLog.push({ t, f, who: c.who, what: "pé no ar", depth: gap });
    }
  }
  for (let i = 0; i < cards.length; i++) for (let j = 0; j < cards.length; j++) if (i !== j) {
    const d = cardCross(cards[i], cards[j]); if (d > CLEAR) hits.push({ t, f, who: cards[j].who, what: `${cards[i].who} (cartões se cruzando)`, depth: d });
  }
}
// ---------------- relatório ----------------
const all = [...hits, ...feetLog];
const groups = new Map<string, Hit[]>();
for (const h of all) { const k = `${h.who} × ${h.what}`; if (!groups.has(k)) groups.set(k, []); groups.get(k)!.push(h); }
const lines: string[] = [];
const worst = all.reduce<Hit | null>((m, h) => (!m || h.depth > m.depth ? h : m), null);
lines.push(`# V35 — teste automático de penetração (${new Date().toISOString().slice(0, 10)})`, "",
  `Quadros testados: ${TOTAL35} (30 fps). Reprova: qualquer penetração acima de 2 cm (e pé que deveria estar no chão a mais de 2 cm dele).`, "",
  `Maior penetração medida em todo o vídeo (qualquer valor, mesmo abaixo do limite): **${(maxAny.d * 100).toFixed(1)} cm aos ${maxAny.t.toFixed(2)} s** (${maxAny.who || "—"} × ${maxAny.what || "—"}).`, "",
  worst ? `**Acima do limite de 2 cm: ${(worst.depth * 100).toFixed(1)} cm aos ${worst.t.toFixed(2)} s (quadro ${worst.f}) — ${worst.who} × ${worst.what}.**` : "**Acima do limite de 2 cm: nada. Nenhum contato atravessando, nenhum pé no ar.**", "");
if (groups.size) {
  lines.push("| quem | contra o quê | quadros | de | até | maior (cm) | no segundo |", "|---|---|---|---|---|---|---|");
  for (const [k, v] of [...groups.entries()].sort((a, b) => b[1].reduce((m, h) => Math.max(m, h.depth), 0) - a[1].reduce((m, h) => Math.max(m, h.depth), 0))) {
    const w = v.reduce((m, h) => (h.depth > m.depth ? h : m)); const [who, what] = k.split(" × ");
    lines.push(`| ${who} | ${what} | ${v.length} | ${v[0].t.toFixed(2)} s | ${v[v.length - 1].t.toFixed(2)} s | ${(w.depth * 100).toFixed(1)} | ${w.t.toFixed(2)} s |`);
  }
}
const out = lines.join("\n") + "\n";
process.stdout.write(out);
if (process.argv[2]) writeFileSync(process.argv[2], out);
process.exit(groups.size ? 1 : 0);
