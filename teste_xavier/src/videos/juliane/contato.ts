// Física de contato do V35 (CLAUDE.md §15): onde o cartão de cada personagem fica no mundo.
// Usado pelo elenco (cast35) para pôr o cartão e pelo teste automático de penetração (scripts/contato35.ts),
// então o teste mede exatamente o que é renderizado.
import * as THREE from "three";
import { SETS, SEAT_EDGE, riverH, type Pose, type SetId, type V3 } from "./f35";

export const SU = 0.00216;   // metros por unidade de desenho (cast.ts)
export type P2 = [number, number];
const ADULT = { a: 150, torso: 0.98, legs: 0.85, tw: 0.92 };   // toon.ts BUILD.adult

/** a silhueta desenhada pelo toon.ts (unidades de desenho 600 × 1000, sola em y = 975): pontos do corpo e da sola */
export const silhouette = (q: Pick<Pose, "mode" | "seatH" | "tilt">, headK = 1, long = false): { body: P2[]; feet: P2[] } => {
  const H = { a: ADULT.a, b: ADULT.a * 0.97 }, W = 2 * H.a, HH = 2 * H.b, u = W / 100, sole = 975, sit = q.mode === "sit";
  const torsoBot = sit ? sole - (q.seatH ?? 0.2 * HH) : sole - ADULT.legs * HH;
  const chin = torsoBot - ADULT.torso * HH, hipY = torsoBot - 0.12 * HH;
  const Ta = ((ADULT.tw / 2) * W) / 1.06, Tb = 0.5 * (torsoBot - (chin - 0.25 * HH)), tcy = torsoBot - Tb;
  const ha = H.a * headK, hb = H.b * headK, hc = chin - hb;
  const body: P2[] = [], feet: P2[] = [];
  const ell = (out: P2[], cx: number, cy: number, a: number, b: number, step = 12) => { for (let y = cy - b; y <= cy + b; y += step) for (let x = cx - a; x <= cx + a; x += step) if (((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 <= 1) out.push([x, y]); for (let k = 0; k < 48; k++) out.push([cx + a * Math.cos((k / 48) * 2 * Math.PI), cy + b * Math.sin((k / 48) * 2 * Math.PI)]); };
  const line = (out: P2[], a: P2, b: P2, w: number) => { const n = Math.max(2, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 8)); for (let i = 0; i <= n; i++) { const s = i / n; for (const o of [-w / 2, 0, w / 2]) out.push([a[0] + (b[0] - a[0]) * s + o, a[1] + (b[1] - a[1]) * s]); } };
  const up: P2[] = [];
  const ink = 3 * u;   // o contorno preto também é corpo
  ell(up, 300, tcy, Ta + ink, Tb + ink); ell(up, 300, hc, ha + ink, hb + ink);
  if (long) {   // cabelo comprido (toon.ts): massa de 1,12 × a de meia-largura, do topo da cabeça até 1,32 b abaixo do centro dela
    const la = ADULT.a * 1.1 * 1.02 + ink, top = hc - H.b * 1.02 - ink, bot = hc + H.b * 1.32 + 5 * (ADULT.a / 50) + ink;
    for (let y = top; y <= bot; y += 12) for (let x = 300 - la; x <= 300 + la; x += 12) if (y >= hc || ((x - 300) / la) ** 2 + ((y - hc) / (hc - top)) ** 2 <= 1) up.push([x, y]);
    for (let y = hc; y <= bot; y += 6) up.push([300 - la, y], [300 + la, y]);
    for (let x = 300 - la; x <= 300 + la; x += 6) up.push([x, bot]);
    for (let k = 0; k <= 24; k++) { const th = Math.PI + (k / 24) * Math.PI; up.push([300 + la * Math.cos(th), hc + (hc - top) * Math.sin(th)]); }
  }
  if (!sit) for (const side of [-1, 1]) {   // braços caídos ao lado do corpo (hang do toon.ts), com o contorno
    const S: P2 = [300 + side * 0.85 * Ta, chin + 0.12 * HH], E: P2 = [300 + side * (1.12 * Ta + 7 * u), S[1] + 0.45 * HH], Hd: P2 = [300 + side * (1.12 * Ta + 7 * u), torsoBot + 0.02 * HH];
    line(up, S, E, 12 * u); line(up, E, Hd, 12 * u); ell(up, Hd[0], Hd[1], 8 * u, 8 * u, 4);
  }
  const A = ((q.tilt ?? 0) * Math.PI) / 180, c = Math.cos(A), s = Math.sin(A);
  for (const [x, y] of up) { const dx = x - 300, dy = y - hipY; body.push([300 + dx * c - dy * s, hipY + dx * s + dy * c]); }
  const legW = 8.5 * u;
  for (const side of [-1, 1]) {
    if (sit) { const h: P2 = [300 + side * 15 * u, hipY], k: P2 = [300 + side * 40 * u, torsoBot + 0.1 * HH], f: P2 = [300 + side * 36 * u, sole - 14 * u]; line(body, h, k, legW); line(body, k, f, legW); }
    else line(body, [300 + side * 12 * u, hipY], [300 + side * 12 * u, sole - 12 * u], legW);
    const fx = 300 + side * (sit ? 36 : 14) * u; line(feet, [fx - 11 * u, sole - 1 * u], [fx + 11 * u, sole - 1 * u], 2 * u);   // a linha da sola (o fundo do sapato fica em y = 975)   // pé: ~22 u de comprimento centrado na canela
  }
  return { body, feet };
};
export const toLocal = (p: P2): [number, number] => [(p[0] - 300) * SU, (975 - p[1]) * SU];

/** chão de cada lugar (y do mundo), para plantar pés e deitar */
export const groundAt = (set: SetId, x: number, z: number) => (set === "R" ? riverH(x - SETS.R[0], z - SETS.R[2]) : 0);

export type CardPose = { tilt: number; X: number; Y: number; Z: number; yaw: number; roll: number; quat?: [number, number, number, number]; fwd: [number, number]; sx: number; sz: number };
type CamLite = { pos: { x: number; y: number; z: number }; right: { x: number; y: number; z: number } };

/** onde o cartão fica: sentado na beira do assento; deitado de lado com o ponto mais baixo encostando no chão;
 *  em pé/andando com a sola apoiada no chão mais alto que está embaixo dos pés (nenhum pé entra no chão) */
export const cardPose = (q: Pose & { yaw?: number }, cam: CamLite, headK = 1, long = false): CardPose => {
  const o0 = SETS[q.set], rr = ((q.roll ?? 0) * Math.PI) / 180, sh = 0.8 * Math.sin(rr);
  const tilt = (q.tilt ?? 0) + (q.leanX ?? 0) * Math.sign(cam.right.x || 1);   // canvas: tilt + gira o topo para a direita da tela
  const sx = o0[0] + q.p[0], sz = o0[2] + q.p[2];
  let fwd: [number, number] = [0, 0];
  if (q.mode === "sit") { if (q.seatFwd) fwd = q.seatFwd; else if (q.seatAxisZ) fwd = [0, cam.pos.z >= sz ? 1 : -1]; else { const dx = cam.pos.x - sx, dz = cam.pos.z - sz, n = Math.hypot(dx, dz) || 1; fwd = [dx / n, dz / n]; } }
  const E = q.seatEdge ?? SEAT_EDGE, X = sx + E * fwd[0] + sh * cam.right.x, Z = sz + E * fwd[1] + sh * cam.right.z;
  let Y = o0[1] + q.p[1];
  if (q.flat !== undefined) {
    const dx = -Math.sin(q.flat), dz = -Math.cos(q.flat), fl = q.flat;
    const qq = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, fl, 0, "YXZ")), quat: [number, number, number, number] = [qq.x, qq.y, qq.z, qq.w];
    return { tilt, X: sx - 0.8 * dx, Y, Z: sz - 0.8 * dz, yaw: 0, roll: 0, quat, fwd, sx, sz };
  }
  const ref = q.yawFrom ? [o0[0] + q.yawFrom[0], o0[2] + q.yawFrom[2]] : [X, Z];
  let yaw = q.yaw ?? Math.atan2(cam.pos.x - ref[0], cam.pos.z - ref[1]);
  if (q.mode === "sit" && q.yaw === undefined) {   // sentado: o cartão gira para a câmera no máximo 24° fora da frente do assento (senão a borda dele entra na almofada)
    const y0 = Math.atan2(fwd[0], fwd[1]); let d = yaw - y0; d = Math.atan2(Math.sin(d), Math.cos(d)); yaw = y0 + Math.max(-0.42, Math.min(0.42, d));
  }
  const roll = q.roll ? rr : 0;
  if (!q.noGround && (q.set === "R" || q.set === "F") && q.mode !== "sit") {
    const sil = silhouette({ ...q, tilt }, headK, long), cr = Math.cos(roll), sr = Math.sin(roll), cyw = Math.cos(yaw), syw = Math.sin(yaw);
    const pts = roll ? [...sil.body, ...sil.feet] : sil.feet;
    let need = -Infinity;
    for (const p of pts) {
      const [lx, ly] = toLocal(p), rx = lx * cr - ly * sr, ry = lx * sr + ly * cr;
      const wx = X + rx * cyw, wz = Z - rx * syw;
      need = Math.max(need, groundAt(q.set, wx, wz) - ry);
    }
    Y = need;   // o ponto mais baixo encosta no chão mais alto embaixo dele
  }
  return { tilt, X, Y, Z, yaw, roll, fwd, sx, sz };
};
/** dois cartões paralelos lado a lado (mesmo yawFrom): se ficarem no mesmo plano (a câmera olhando ao longo da linha entre eles),
 *  o de trás recua até 3 cm, para nunca se fundirem nem piscarem */
export const separatePair = (a: CardPose, b: CardPose) => {
  if (a.quat || b.quat || Math.abs(a.yaw - b.yaw) > 1e-6) return;
  const nx = Math.sin(a.yaw), nz = Math.cos(a.yaw), s = (b.X - a.X) * nx + (b.Z - a.Z) * nz, need = 0.03;
  if (Math.abs(s) >= need) return;
  const back = s >= 0 ? a : b, d = need - Math.abs(s); back.X -= d * nx; back.Z -= d * nz;
};
export type { V3 };
