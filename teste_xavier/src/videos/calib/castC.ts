// C1 (NÃO POSTAR): quem está em cena. Rosto sempre de frente (ESTILO.md §15), contorno grosso do toon.ts, expressão só de olho e boca.
// Ninguém repetido: cada figurante tem roupa, cabelo, pele, corpo e gesto próprios (CLAUDE.md §16).
import * as THREE from "three";
import { Outfit, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob, Place } from "./cast";
import { cardPose, type CardPose } from "./contato";
import { V3, Pose, SetId, SETS, N, W, clamp01, smooth, hash, lerp, shotAt, DEL_R, CROWD_R, MEET, DEL_M, MECH_O as MECH_P, CAR_O, STEER, STEER_TILT, SEAT_D, DRIVER_SEAT_H,
  driveAt, velhinhaAt, motoAt, taxiAt, trafficAt, TRAFFIC, spikePull, BOARD_M, HERO_CAR_R, WALK_Y } from "./fC";

const o = (x: Outfit) => x;
export const DEL_O = o({ jacket: "#22406e", pants: "#1c2436", boots: "#141414", hat: "cap", cap: "#16243c", skin: "#d6a47c", moustache: "#5a5048", pockets: true, tie: "#a8262a", collar: true });
const MECH_O = o({ jacket: "#2f6aa8", pants: "#2f6aa8", boots: "#3a2a22", hat: "cap", cap: "#c83a2a", skin: "#a8724e", moustache: "#1e1610", apron: "#24507e" });
const DRV_O = o({ jacket: "#e8e4da", pants: "#3a4258", boots: "#2a2220", hat: "hair", hair: "#4a2e1c", skin: "#f0c9a5", collar: true });
const COL_O: Outfit[] = [
  o({ jacket: "#5a6a7a", pants: "#2a2a34", boots: "#1a1a1a", hat: "hair", hair: "#1a1410", skin: "#8a5a3e", tie: "#3a6ab0", collar: true }),
  o({ jacket: "#9a3a5a", pants: "#2a2a34", boots: "#1a1a1a", hat: "hair", hair: "#c8a050", long: true, skin: "#f2d0b4" }),
  o({ jacket: "#3a5a3a", pants: "#4a4038", boots: "#1a1a1a", hat: "hair", hair: "#9a9490", skin: "#e8bf9c", moustache: "#9a9490", build: "stout" }),
  o({ jacket: "#e0b23a", pants: "#2a3044", boots: "#1a1a1a", hat: "cap", cap: "#2a2a2a", skin: "#c08a60" }),
];
/** a turma da calçada: 8 pessoas diferentes */
const RUA_O: Outfit[] = [
  o({ jacket: "#ffffff", pants: "#4a4a52", boots: "#3a2a22", hat: "cap", cap: "#f4f0e6", skin: "#e8bf9c", apron: "#f6f2ea", build: "stout" }),   // o padeiro
  o({ jacket: "#2f7a5a", pants: "#2a2a34", boots: "#5a3a2a", hat: "hair", hair: "#1a1410", long: true, skin: "#8a5a3e" }),
  o({ jacket: "#e07a3a", pants: "#3a4a6a", boots: "#2a2220", hat: "hair", hair: "#7a7470", skin: "#f0c9a5", moustache: "#8a8480" }),
  o({ jacket: "#c23a4a", pants: "#2a3044", boots: "#ffffff", hat: "cap", cap: "#2a2a2a", skin: "#b07a52" }),
  o({ jacket: "#7a5ab0", pants: "#5a4a3a", boots: "#2a2220", hat: "hair", hair: "#b8602a", long: true, skin: "#f2d0b4", build: "kid" }),
  o({ jacket: "#3a6ab0", pants: "#c8b490", boots: "#3a2a22", hat: "hair", hair: "#3a2a1a", skin: "#d9a47c", tie: "#c23a3a", collar: true }),
  o({ jacket: "#f0d8e0", pants: "#6a4a6a", boots: "#2a2220", hat: "hair", hair: "#2a1a12", long: true, skin: "#c08a60", scarf: "#d84a7a" }),
  o({ jacket: "#5a4a32", pants: "#2a2a2a", boots: "#2a2220", hat: "hair", hair: "#e8e4dc", skin: "#9a6a48", build: "stout", vest: "#8a2a2a" }),
];
const VELHA_O = o({ jacket: "#a888c8", pants: "#a888c8", boots: "#4a3a3a", hat: "hair", hair: "#e4e0da", long: false, skin: "#f0cfb4", dress: "#a888c8", scarf: "#e8d8a8" });
const MOTO_O = o({ jacket: "#1a1a1a", pants: "#3a3a44", boots: "#1a1a1a", hat: "cap", cap: "#d8262a", skin: "#c99068" });
const TAXI_O = o({ jacket: "#f2f2ec", pants: "#2a2a34", boots: "#1a1a1a", hat: "hair", hair: "#2a1a12", skin: "#b07a52", moustache: "#1a1410" });
const TRAF_O = (k: number): Outfit => ({ jacket: ["#4a7aa8", "#a84a4a", "#6a8a4a", "#8a6aa8", "#c8a040"][k % 5], pants: "#2a2a34", boots: "#1a1a1a", hat: k % 2 ? "cap" : "hair",
  cap: ["#2a2a2a", "#e8e8e8", "#3a5a8a"][k % 3], hair: ["#2a1a12", "#8a6a4a", "#1a1410", "#c8a060", "#5a3a24"][k % 5], long: k === 3, skin: ["#f0c9a5", "#8a5a3e", "#d9a47c", "#f2d0b4", "#b07a52"][k % 5] });

const DEL: Who = { i: 3701, o: DEL_O, okey: "delC" }, MECH: Who = { i: 3702, o: MECH_O, okey: "mecC" }, DRV: Who = { i: 3703, o: DRV_O, okey: "motC" };

// ---------------- mãos ----------------
const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3, sc: number): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / (SU * sc)), Math.round(975 - ly / (SU * sc))];
};
const side = (cam: CamInfo, x: number, z: number, a: V3) => (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z;
const hands = (cam: CamInfo, x: number, y: number, z: number, a: V3, b: V3, sc = 1) => {
  const pa = handPt(cam, x, y, z, a, sc), pb = handPt(cam, x, y, z, b, sc);
  return side(cam, x, z, a) > side(cam, x, z, b) ? { reachR: pa, reachL: pb } : { reachR: pb, reachL: pa };
};
const hand1 = (cam: CamInfo, x: number, y: number, z: number, a: V3, sc = 1) => { const pa = handPt(cam, x, y, z, a, sc); return side(cam, x, z, a) > 0 ? { reachR: pa } : { reachL: pa }; };
const tc = new THREE.Vector3();
/** pontos do volante do carro (mundo): centro e aro às 10 e às 2 horas; ponta do espinho */
export const steerPts = (car: { p: V3; yaw: number }) => {
  const c = Math.cos(car.yaw), s = Math.sin(car.yaw), L = (l: V3): V3 => [car.p[0] + l[0] * c + l[2] * s, car.p[1] + l[1], car.p[2] - l[0] * s + l[2] * c];
  const n: V3 = [0, Math.sin(STEER_TILT), Math.cos(STEER_TILT)];      // o eixo do volante, para o motorista (carC: rotation.x = π/2 − tilt)
  const up: V3 = [0, Math.cos(STEER_TILT), -Math.sin(STEER_TILT)];    // "12 horas" no plano do aro
  const rim = (deg: number): V3 => { const a = (deg * Math.PI) / 180, r = 0.205; return L([STEER[0] + r * Math.sin(a), STEER[1] + r * Math.cos(a) * up[1], STEER[2] + r * Math.cos(a) * up[2]]); };
  return { c: L(STEER), l10: rim(-58), r2: rim(58), tip: L([STEER[0], STEER[1] + n[1] * 0.215, STEER[2] + n[2] * 0.215]), n };
};
/** a porta do motorista aberta (carC: dobradiça em x = −0,93, z = −0,92; abre 1,15 rad): ponto a uma distância d da dobradiça, no alto */
export const doorPt = (car: { p: V3 }, d: number, y = 0.98): V3 => [car.p[0] - 1.22 - d * Math.sin(1.15), y, car.p[2] - 1.02 + d * Math.cos(1.15)];   // carro de verdade (carC.HI.hinge)

type Ex = { shades?: number; belt?: boolean; sweat?: boolean; sq?: number };
export type PlaceC = Place & Ex & { cp?: CardPose; headY?: number; q?: Pose; long?: boolean; whoName?: string };
const gripOf = (cam: CamInfo, q: Pose, X: number, Y: number, Z: number, t: number, sc: number, seed: number, aux?: { a?: V3; b?: V3 }): Partial<FrontOpts> => {
  const r = cam.right, toC = tc.set(cam.pos.x - X, 0, cam.pos.z - Z).normalize();
  const at = (sd: number, up: number, fwd: number): V3 => [X + r.x * sd + toC.x * fwd, Y + up * sc, Z + r.z * sd + toC.z * fwd];
  const shake = 0.025 * Math.sin(t * 17 + seed);
  switch (q.hands) {
    case "point": return aux?.a ? hand1(cam, X, Y, Z, aux.a, sc) : hand1(cam, X, Y, Z, at(0.5, 1.15, 0.3), sc);
    case "belly": return hands(cam, X, Y, Z, at(-0.16 * sc, 0.62 + shake, 0.18), at(0.16 * sc, 0.62 - shake, 0.18), sc);
    case "mouth": return hands(cam, X, Y, Z, at(-0.1 * sc, 1.25 + shake, 0.16), at(0.1 * sc, 1.25 + shake, 0.16), sc);
    case "clap": { const g = 0.03 + 0.09 * Math.abs(Math.sin(t * 8 + seed)); return hands(cam, X, Y, Z, at(-g, 1.0, 0.25), at(g, 1.0, 0.25), sc); }
    case "cheer": { const w = 0.06 * Math.sin(t * 7 + seed); return hands(cam, X, Y, Z, at(-0.34 + w, 1.95, 0.05), at(0.34 - w, 1.95, 0.05), sc); }
    case "wave": { const w = 0.12 * Math.sin(t * 9 + seed); return hand1(cam, X, Y, Z, at(0.32 + w, 1.95, 0.05), sc); }
    case "up": { const tr = 0.012 * Math.sin(t * 31 + seed); return hands(cam, X, Y, Z, at(-0.2 + tr, 1.02 + tr, 0.12), at(0.2 - tr, 1.04, 0.12), sc); }   // mãos tremendo, longe do volante
    case "cane": return hand1(cam, X, Y, Z, at(0.28, 0.6, 0.1), sc);
    case "money": return hand1(cam, X, Y, Z, aux?.a ?? at(0.25, 0.82, 0.35), sc);
    case "chart": return aux?.a ? hand1(cam, X, Y, Z, aux.a, sc) : {};
    case "wheel": case "screw": case "pull": case "bars": return aux?.a && aux?.b ? hands(cam, X, Y, Z, aux.a, aux.b, sc) : aux?.a ? hand1(cam, X, Y, Z, aux.a, sc) : {};
    default: return {};
  }
};
const place = (cam: CamInfo, out: Stage, who: Who, q: Pose, t: number, o2: { sc?: number; seed?: number; speed?: number; aux?: { a?: V3; b?: V3 }; shadow?: boolean; ex?: Ex } = {}) => {
  // regra de contato (CLAUDE.md §15): a posição do cartão vem de contato.ts (a mesma que o teste de penetração mede)
  const sc = o2.sc ?? 1, cp = cardPose(q, cam, 1, !!who.o.long), { X, Y, Z } = cp;
  const fo: FrontOpts = { mode: q.mode === "sit" ? "sit" : q.mode === "walk" ? "walk" : "stand", phase: q.mode === "walk" ? (o2.speed ?? 0.6) * t + (o2.seed ?? 0) : 0, tilt: cp.tilt, headTilt: q.headTilt, expr: q.expr as FrontOpts["expr"],
    look: q.look, blink: q.blink ?? lidAt(t, who.i), swingK: 1, seatH: q.seatH, back: q.back, ...gripOf(cam, q, X, Y, Z, t, sc, o2.seed ?? 0, o2.aux) };
  const pl = person(cam, who, X, Y, Z, { side: false, mirror: false }, fo, {}, sc) as PlaceC;
  pl.yaw = cp.yaw; if (cp.roll) pl.roll = cp.roll; pl.cp = cp; pl.q = q; pl.long = !!who.o.long; pl.whoName = who.okey;
  Object.assign(pl, o2.ex ?? {});
  out.places.push(pl);
  if (o2.shadow !== false && q.mode !== "sit") blob(out, X, Y, Z, sc);   // sombra de contato macia, nunca preta
};
const R = (p: V3): Pose["p"] => p;

// ---------------- quem está em cada tomada ----------------
/** dentro do carro (teto a 1,38 m, assento a 0,5 m): o cartão sentado mede 1,24 m do assento ao alto da cabeça, então entra em escala 0,68
 *  (topo a 1,34 m, 4 cm de folga) com o quadril no assento (CLAUDE.md §15: nada atravessa o teto) */
const IN_SC = 0.56, IN_H = (DRIVER_SEAT_H - SEAT_D[1]) / SU / IN_SC;
export const epC = (cam: CamInfo, t: number, set: SetId, out: Stage, stT: number) => {
  const sh = shotAt(t), name = sh.name;
  // ===== a rua =====
  if (set === "R" && !sh.inCar) {
    if (name.startsWith("A")) {
      const dp: V3 = [1.05, 0, -1.8];
      const doorTop = doorPt({ p: HERO_CAR_R }, 0.9);   // a mão apoiada no alto da porta aberta (encosta e fica)
      place(cam, out, DEL, { set: "R", p: dp, mode: "stand", expr: t < 4.95 ? "grin" : "grin", look: t < 4.95 ? -0.3 : 0.2, headTilt: 3 * Math.sin(t * 1.1), hands: "point" }, t, { aux: { a: doorTop }, ex: { sq: 0.02 * Math.sin(t * 2.2) } });
      CROWD_R.forEach((p, k) => {
        const L = smooth((t - 4.75) / 0.3), bob = Math.sin(t * 11 + k * 1.7);
        place(cam, out, { i: 3710 + k, o: RUA_O[k], okey: `ruaC_${k}` }, { set: "R", p: R(p), mode: "stand", expr: L > 0.5 ? (k % 3 === 1 ? "grin" : "laugh") : "neutral", look: -0.5, tilt: L * (3 * bob + (k % 2 ? 4 : -3)), headTilt: L * 6 * bob,
          hands: L > 0.3 ? (["point", "belly", "mouth", "point", "clap", "belly", "mouth", "point"][k] as Pose["hands"]) : "none" }, t, { seed: k * 2.1, aux: { a: [dp[0], 1.3, dp[2]] }, ex: { sq: L * 0.05 * Math.abs(bob) } });
      });
    }
    if (name.startsWith("E")) {
      // a velhinha na faixa
      const vp = velhinhaAt(t); place(cam, out, { i: 3730, o: VELHA_O, okey: "velhaC" }, { set: "R", p: vp, mode: "walk", expr: "relief", look: 0.4, hands: "cane", tilt: 2 }, t, { seed: 1, speed: 0.9 });
      // o entregador na moto
      const mp = motoAt(t); place(cam, out, { i: 3731, o: MOTO_O, okey: "motoC" }, { set: "R", p: [mp[0], 0, mp[2]], mode: "sit", seatH: 300, expr: "relief", look: 0.2, seatFwd: [0, 1], hands: "bars", noGround: true }, t,
        { aux: { a: [mp[0] - 0.28, 1.0, mp[2] + 0.55], b: [mp[0] + 0.28, 1.0, mp[2] + 0.55] }, shadow: false });
      // o taxista e os motoristas do trânsito (sentados, vistos pelo vidro)
      const tx = taxiAt(t); place(cam, out, { i: 3732, o: TAXI_O, okey: "taxistaC" }, { set: "R", p: [tx[0] + SEAT_D[0], SEAT_D[1], tx[2] + SEAT_D[2]], mode: "sit", seatH: IN_H, expr: "relief", look: -0.3, seatFwd: [0, -1], hands: "none" }, t, { sc: IN_SC, shadow: false });
      TRAFFIC.forEach((c, k) => { const p = trafficAt(k, t), dir = c.v > 0 ? -1 : 1;
        place(cam, out, { i: 3740 + k, o: TRAF_O(k), okey: `trafC_${k}` }, { set: "R", p: [p[0] + (dir < 0 ? SEAT_D[0] : -SEAT_D[0]), SEAT_D[1], p[2] - dir * SEAT_D[2]], mode: "sit", seatH: IN_H, expr: k % 2 ? "relief" : "neutral", seatFwd: [0, dir], hands: "none" }, t, { sc: IN_SC, shadow: false }); });
      // pedestres tranquilos na calçada (sem repetir ninguém da turma: cores trocadas)
      for (let k = 0; k < 4; k++) { const z0 = [10, 30, -6, 18][k], x0 = [5.4, -5.6, -5.2, 6.0][k], v = [0.6, -0.5, 0.55, -0.6][k];
        place(cam, out, { i: 3750 + k, o: { ...TRAF_O(k + 5), jacket: ["#d8a8a8", "#a8c8d8", "#c8d8a8", "#e8c8a0"][k] }, okey: `pedC_${k}` }, { set: "R", p: [x0, WALK_Y, z0 + v * (t - 28.75)], mode: "walk", expr: k % 2 ? "relief" : "neutral", look: 0.1 }, t, { seed: k + 3, speed: Math.abs(v) }); }
    }
    if (name.startsWith("F")) {
      const d = stT;   // o delegado parado ao lado do placar (o cenário troca em volta dele nos dissolves)
      place(cam, out, DEL, { set: "R", p: DEL_R, mode: "stand", expr: d < N.um - 0.15 ? "neutral" : d < N.trinta - 0.15 ? "relief" : "grin", look: 0.5, headTilt: 2 * Math.sin(t * 0.9), hands: "none" }, t);
      if (name === "F1_delegacia") for (let k = 0; k < 3; k++) place(cam, out, { i: 3760 + k, o: { ...RUA_O[k + 3], jacket: ["#4a8a8a", "#c88a4a", "#8a4a8a"][k] }, okey: `pedF_${k}` }, { set: "R", p: [[5.0, -5.4, 4.6][k], WALK_Y, [2 + 0.6 * (t - 37), -8 - 0.5 * (t - 37), 8][k]], mode: [0, 1].includes(k) ? "walk" : "stand", expr: "relief" }, t, { seed: k, speed: 0.55 });
    }
    if (name === "H1_aplauso") {
      place(cam, out, DEL, { set: "R", p: DEL_R, mode: "stand", expr: t < 59.6 ? "grin" : "relief", look: -0.2, headTilt: 4 * Math.sin(t * 1.2), hands: "wave" }, t, { ex: { sq: 0.03 * Math.sin(t * 3) } });
      // em arco dos dois lados da linha câmera → delegado (ninguém na frente dele)
      const P: V3[] = [[5.08, WALK_Y, -2.78], [3.9, 0, -3.98], [4.46, WALK_Y, -1.97], [3.14, 0, -3.47], [3.84, 0, -1.16], [2.26, 0, -2.96], [5.78, WALK_Y, -2.73], [4.06, WALK_Y, -4.69]];
      P.forEach((p, k) => { const bob = Math.sin(t * 9 + k);
        const banner = k === 2 || k === 4, sign = k === 5 || k === 6;
        place(cam, out, { i: 3710 + k, o: RUA_O[k], okey: `ruaC_${k}` }, { set: "R", p, mode: "stand", expr: k % 3 === 2 ? "grin" : "laugh", look: 0.6, tilt: 2.5 * bob, headTilt: 4 * bob, hands: banner || sign ? "cheer" : "clap" }, t,
          { seed: k * 1.3, ex: { sq: 0.04 * Math.abs(bob) } });
      });
    }
  }
  // ===== dentro do carro (rua) =====
  if (set === "R" && sh.inCar) {
    const car = driveAt(t), S = steerPts(car), sp = [car.p[0] + SEAT_D[0], car.p[1] + SEAT_D[1], car.p[2] + SEAT_D[2]] as V3;
    const g3 = name === "G3_oculos", sh01 = g3 ? smooth((t - 53.0) / 0.9) : 0;
    place(cam, out, DRV, { set: "R", p: sp, mode: "sit", seatH: IN_H, seatEdge: 0.36, seatFwd: [0, -1], expr: g3 ? (t < 53.2 ? "neutral" : "grin") : t < N.ponta ? "nervous" : "shock", look: g3 ? 0.0 : -0.2,
      tilt: g3 ? 0 : 0.8 * Math.sin(t * 23), hands: g3 ? "wheel" : "up", noGround: true }, t,
      { sc: IN_SC, aux: g3 ? { a: S.l10, b: S.r2 } : undefined, shadow: false, ex: { belt: true, sweat: !g3, shades: g3 ? sh01 : undefined } });
  }
  // ===== a sala =====
  if (set === "M") {
    const g2 = name === "G2_colegas", o0 = SETS.M;
    const chartPt: V3 = W("M", [BOARD_M[0] - 0.6, 1.5, BOARD_M[2] + 0.08]);
    if (!g2) place(cam, out, DEL, { set: "M", p: DEL_M, mode: "stand", expr: t < 12 ? "stern" : "grin", look: 0.3, headTilt: 2 * Math.sin(t), hands: t < 12 ? "chart" : "none" }, t, { aux: { a: chartPt } });
    MEET.forEach((m, k) => {
      if (g2) {   // de pé na janela, esperando a primeira batida (olhando para fora)
        const p: V3 = [2.25 - 0.3 * (k % 2), 0, -1.25 + k * 0.85];
        place(cam, out, { i: 3770 + k, o: COL_O[k], okey: `colC_${k}` }, { set: "M", p, mode: "stand", expr: t < N.batida + 0.4 ? "nervous" : t < N.nunca ? "nervous" : "shock", look: 0.8, headTilt: 3 * Math.sin(t * 0.7 + k), hands: k === 1 ? "mouth" : "none" }, t, { seed: k });
        return;
      }
      const L = name === "B2_aposta" ? smooth((t - 13.1) / 0.3) : name === "B1_grafico" && t > 11.3 ? 0.4 : 0, bob = Math.sin(t * 10 + k * 1.4);
      const tableHand: V3 = [o0[0] + m.p[0] + (k === 3 ? -0.45 : 0.1), 0.79, o0[2] + m.p[2] + (k === 3 ? 0 : -0.45)];
      place(cam, out, { i: 3770 + k, o: COL_O[k], okey: `colC_${k}` }, { set: "M", p: m.p, mode: "sit", seatH: 0.49 / SU, seatFwd: k === 3 ? [-1, 0] : [0, -1], expr: L > 0.5 ? (k === 2 ? "grin" : "laugh") : "neutral", look: k === 3 ? -0.4 : 0.3, tilt: L * 3 * bob, headTilt: L * 5 * bob,
        hands: L > 0.5 ? (k === 0 || k === 3 ? "money" : k === 1 ? "mouth" : "belly") : "none" }, t, { seed: k * 1.9, aux: { a: tableHand }, ex: { sq: L * 0.04 * Math.abs(bob) } });
    });
  }
  // ===== a oficina =====
  if (set === "O") {
    const car = { p: W("O", CAR_O), yaw: 0 }, S = steerPts(car), mp = W("O", MECH_P);
    if (name === "C1_caixa") place(cam, out, MECH, { set: "O", p: [2.15, 0, -0.9], mode: "stand", expr: "grin", look: -0.3, hands: "point" }, t, { aux: { a: W("O", [3.4, 1.15, -1.3]) } });
    if (name === "C2_parafusa" || name === "G1_tirar") {
      const pull = spikePull(t), tip = S.tip;
      const hold: V3 = name === "G1_tirar" ? [lerp(S.c[0], mp[0] + 0.2, pull), lerp(S.c[1] + 0.06, 1.2, pull), lerp(S.c[2] + 0.12, mp[2] - 0.15, pull)] : [tip[0], tip[1] - 0.04, tip[2] - 0.05];
      place(cam, out, MECH, { set: "O", p: MECH_P, mode: "stand", expr: name === "G1_tirar" ? (pull > 0.5 ? "relief" : "stern") : "grin", look: 0.6, hands: "screw" }, t, { aux: name === "G1_tirar" ? { a: hold } : { a: hold, b: S.l10 } });
    }
  }
  void o; void clamp01; void hash; void MECH_P; void BOARD_M;
};
