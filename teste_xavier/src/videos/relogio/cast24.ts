// Vídeo 24: quem está em cena e o que faz, pelo tempo do vídeo (não por plano). As mãos desenhadas vão até o relógio 3D
// e até o ponteiro do relógio da estação: handPt() intersecta o raio câmera -> ponto 3D com o plano do cartão.
import { Outfit, FrontOpts, Expr } from "./toon";
import { CamInfo, Stage, Who, person, blob, lidAt, viewOf, SU } from "./cast";
import { E, PLAT_Y, MILKMAN, CONDUCTOR, COND_ON, xT1, xT3, CONSIST, coachFront, wrecked, is1883, WATCH_GRAVEL, PHOTOG, ASTRO,
  OLDMILK, CLOCK_C, ST_C, clockC, sm } from "./f24";

type V3 = [number, number, number];
const SK = ["#fdf3e3", "#fbefdc", "#f8ead6", "#fcf1e0", "#f9ecd9"];
const o = (x: Outfit) => x;
const LEITEIRO: Who = { i: 2401, o: o({ jacket: "#f1ede2", pants: "#5d6070", boots: "#3a2a20", hat: "cap", cap: "#e9e3d2", skin: SK[0], collar: true, scarf: "#4f7fb0" }), okey: "leiteiro" };
const CONDUTOR: Who = { i: 2402, o: o({ jacket: "#24345a", pants: "#1e2638", boots: "#1a1620", hat: "cap", cap: "#1d2944", buttons: "#e2c15a", moustache: "#3a2418", skin: SK[2], collar: true, tie: "#e8e2d2" }), okey: "condutor" };
const MAQUINISTA: Who = { i: 2403, o: o({ jacket: "#5b6b80", pants: "#3e4a5c", boots: "#2a2420", hat: "cap", cap: "#4a5566", skin: SK[1], scarf: "#b5452f" }), okey: "maquinista" };
const PASSAG: Who[] = [0, 1, 2].map((k) => ({ i: 2410 + k, o: k === 1 ? o({ jacket: "#8c3b4a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#5a8fc2", skin: SK[k] }) :
  o({ jacket: ["#3f5d8a", "", "#6a5a3a"][k], pants: "#3b3f52", boots: "#2a2228", hat: "tophat", skin: SK[k + 1], tie: "#e8e4da", collar: true, moustache: k === 2 ? "#4a3020" : undefined }), okey: `passag${k}` }));
const FOTOGRAFO: Who = { i: 2420, o: o({ jacket: "#2a2a30", pants: "#2b2b34", boots: "#1d1a22", hat: "tophat", vest: "#6a4a2a", tie: "#f0ece4", moustache: "#2a1a10", skin: SK[3], collar: true }), okey: "fotografo" };
const CURIOSOS: Who[] = [0, 1, 2, 3].map((k) => ({ i: 2430 + k, o: k % 2 ? o({ jacket: ["", "#7a4a6a", "", "#4a6a8a"][k], pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: ["", "#c9a45a", "", "#7a9a5a"][k], skin: SK[k] }) :
  o({ jacket: ["#4a4038", "", "#38485a", ""][k], pants: "#3b3a3a", boots: "#2a2228", hat: k ? "tophat" : "cap", cap: "#5a4a3a", skin: SK[k + 1], collar: true }), okey: `curioso${k}` }));
const CHEFE: Who = { i: 2440, o: o({ jacket: "#2f4a3a", pants: "#2a2e30", boots: "#1d1a22", hat: "cap", cap: "#24382c", buttons: "#e2c15a", vest: "#8a3a2a", tie: "#f0ece4", moustache: "#5a3a20", skin: SK[1], collar: true }), okey: "chefe" };
const POVO: Who[] = [0, 1, 2].map((k) => ({ i: 2450 + k, o: k === 1 ? o({ jacket: "#5a3a6a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#c25a7a", skin: SK[k + 1] }) :
  o({ jacket: ["#6a4a2a", "", "#3a4a6a"][k], pants: "#333238", boots: "#2a2228", hat: "tophat", vest: ["#c9a45a", "", "#7a2f2f"][k], skin: SK[k], collar: true, moustache: k ? "#3a2418" : undefined }), okey: `povo${k}` }));
const ASTRONOMO: Who = { i: 2460, o: o({ jacket: "#3a2f4a", pants: "#2a2830", boots: "#1d1a22", hat: "tophat", moustache: "#e8e4dc", skin: SK[2], collar: true, tie: "#e8e4dc" }), okey: "astronomo" };
const LEITEIRO_VELHO: Who = { i: 2470, o: o({ ...LEITEIRO.o, moustache: "#ecebe6", scarf: "#a8452f" }), okey: "leiteiro_velho" };
export const CAST24 = (): Who[] => [LEITEIRO, CONDUTOR, FOTOGRAFO, CHEFE, POVO[0], ASTRONOMO, LEITEIRO_VELHO];

const c01 = (x: number) => Math.max(0, Math.min(1, x));
const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];

/** ponto 3D -> ponto no canvas do cartão em (x, y, z), pelo raio da câmera (a mão desenhada cobre o ponto na tela) */
const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / SU), Math.round(975 - ly / SU)];
};
/** qual mão (a do lado do ponto na tela): R = lado direito da tela */
const sideOn = (cam: CamInfo, x: number, z: number, P: V3) => ((P[0] - x) * cam.right.x + (P[2] - z) * cam.right.z > 0 ? "R" : "L");

// ---------------- o relógio emprestado, pelo tempo ----------------
export type WatchPose = { visible: boolean; pos: V3; hang: V3 | null; flat: boolean; swing: number };
const H_MILK: V3 = [MILKMAN[0] + 0.48, PLAT_Y + 1.06, 2.6];                 // a mão do leiteiro estendida, segurando a corrente
const H_COND: V3 = [CONDUCTOR[0] - 0.42, PLAT_Y + 1.02, 2.6];                   // a mão do condutor
const H_OLD: V3 = [OLDMILK[0] + 0.42, OLDMILK[1] + 1.36, OLDMILK[2] - 0.38];
const condOnTrain = (t: number): V3 => [xT1(t) + COND_ON.dx, COND_ON.y, COND_ON.z];
const H_TRAIN = (t: number): V3 => { const c = condOnTrain(t); return [c[0] + 0.34, c[1] + 1.32, c[2] - 0.25]; };   // segura o relógio perto do rosto para ler
const CHAIN = 0.085;
export const watchPose = (t: number): WatchPose => {
  const none: WatchPose = { visible: false, pos: [0, -50, 0], hang: null, flat: false, swing: 0 };
  const hangFrom = (h: V3, sw: number): WatchPose => ({ visible: true, pos: [h[0], h[1] - CHAIN, h[2]], hang: h, flat: false, swing: sw });
  if (t < 3.7) return hangFrom(H_MILK, 0.12 * Math.sin(t * 2.4));
  if (t < 4.4) { const u = sm((t - 3.7) / 0.7); return hangFrom(lerp3(H_MILK, H_COND, u), 0.15 * Math.sin(t * 2.4)); }
  if (t < 8.2) return hangFrom(H_COND, 0.1 * Math.sin(t * 2.0));
  if (t < 21.9) return none;                                     // no bolso do colete
  if (t < 24.6) return hangFrom(H_TRAIN(t), 0.08 * Math.sin(t * 3.1));
  if (t < 39.0) return none;
  if (t < 46.8) return { visible: true, pos: WATCH_GRAVEL, hang: null, flat: true, swing: 0 };   // caído no cascalho
  if (t < 65.0) return none;
  return hangFrom(H_OLD, 0.1 * Math.sin(t * 2.2));
};
/** o povo da estação C com os relógios na mão (pontos das mãos, para os relógios pequenos 3D) */
export const POVO_AT: V3[] = [[236.4, PLAT_Y, 3.3], [237.6, PLAT_Y, 3.6], [240.9, PLAT_Y, 3.2]];
export const povoWatch = (k: number): V3 => { const p = POVO_AT[k]; return [p[0] + (k === 2 ? -0.32 : 0.32), p[1] + 1.02, p[2] - 0.22]; };
/** o chefe na escada, embaixo do relógio */
export const CHEFE_AT: V3 = [CLOCK_C[0] - 1.05, 4.35, ST_C.z0 - 0.42];   // ao lado do relógio (não na frente dele)

export const ep24 = (cam: CamInfo, t: number, out: Stage) => {
  const front = (w: Who, x: number, y: number, z: number, fo: FrontOpts, ground = true) => {
    out.places.push(person(cam, w, x, y, z, { side: false, mirror: false }, { mode: "stand", blink: lidAt(t, w.i), ...fo }, {}));
    if (ground) blob(out, x, y, z);
  };
  const walker = (w: Who, x: number, y: number, z: number, dx: number, dz: number, ph: number, expr: Expr) => {
    const v = viewOf(cam, x, z, dx, dz);
    out.places.push(person(cam, w, x, y, z, v, { mode: "march", phase: ph, expr, blink: lidAt(t, w.i), look: 0 }, { mode: "march", phase: ph, stride: 0.75 * Math.max(0.3, v.fs), blink: lidAt(t, w.i), expr }));
    blob(out, x, y, z);
  };
  const reachTo = (x: number, y: number, z: number, P: V3 | null) => {
    if (!P) return {};
    const h = handPt(cam, x, y, z, P);
    return sideOn(cam, x, z, P) === "R" ? { reachR: h } : { reachL: h };
  };
  const W = watchPose(t);

  // ---- 1853, estação A: o leiteiro empresta o relógio ao condutor ----
  if (t < 16.5) {
    const mE: Expr = t < 4.4 ? "grin" : "neutral";
    front(LEITEIRO, MILKMAN[0], MILKMAN[1], MILKMAN[2], { expr: mE, look: 1, ...reachTo(MILKMAN[0], MILKMAN[1], MILKMAN[2], t < 4.1 ? W.hang : null) });
    // o condutor: pega o relógio, olha, guarda e vai para o trem (sobe no 1º vagão)
    if (t < 8.9) {
      const cE: Expr = t < 5.6 ? "neutral" : t < 7.2 ? "stern" : "nervous";
      front(CONDUTOR, CONDUCTOR[0], CONDUCTOR[1], CONDUCTOR[2], { expr: cE, look: t < 5.6 ? -1 : 0, ...reachTo(CONDUCTOR[0], CONDUCTOR[1], CONDUCTOR[2], t > 3.75 && t < 8.2 ? W.hang : null) });
    } else if (t < 11.2) { const u = sm((t - 8.9) / 2.3); walker(CONDUTOR, CONDUCTOR[0] + (15.2 - CONDUCTOR[0]) * u, PLAT_Y, CONDUCTOR[2] - 0.5 * u, -1, -0.04, (t * 2.8) % 1, "nervous"); }   // corre até a cabine
    // passageiros entrando nos vagões
    PASSAG.forEach((w, k) => { const t0 = 5.2 + k * 0.9, u = sm((t - t0) / 3.2); if (t > t0 + 3.2) return;
      const x0 = 2 + k * 3.2, x1 = (k ? -4.6 : 7.4); walker(w, x0 + (x1 - x0) * u, PLAT_Y, 2.4 + 0.25 * k, x1 > x0 ? 1 : -1, -0.05, (t * 2.0 + k * 0.3) % 1, k === 1 ? "grin" : "neutral"); });
  }
  // ---- o condutor no trem (no degrau do 1º vagão) e o maquinista na cabine ----
  if (t >= 11.2 && t < 35.4) {
    const c = condOnTrain(t), chk = t > 21.9 && t < 24.6;
    const cE: Expr = t < 22.6 ? "nervous" : t < 25.0 ? "relief" : t < 30.4 ? "neutral" : "shock";
    front(CONDUTOR, c[0], c[1], c[2], { expr: cE, look: t > 25 ? -1 : 0, ...reachTo(c[0], c[1], c[2], chk ? W.hang : null) }, false);
    const m = xT1(t) - CONSIST.loco + 1.4; front(MAQUINISTA, m, 1.55, -0.55, { expr: t < 30.4 ? "neutral" : "shock", look: -1 }, false);
  }
  // ---- o encontro: o fotógrafo e os curiosos (a foto) ----
  if (wrecked(t)) {
    front(FOTOGRAFO, PHOTOG[0] - 0.55, 0, PHOTOG[2] - 0.15, { expr: "stern", look: 1, ...reachTo(PHOTOG[0] - 0.55, 0, PHOTOG[2] - 0.15, [PHOTOG[0] - 0.1, 1.45, PHOTOG[2] + 0.05]) });
    const spots: V3[] = [[219.6, 0, 5.6], [221.4, 0, 6.4], [229.8, 0, 5.2], [231.6, 0, 6.6]];
    CURIOSOS.forEach((w, k) => front(w, ...spots[k], { expr: k % 2 ? "shock" : "stern", look: k < 2 ? 1 : -1 }));
  }
  // ---- 1883, estação C: o chefe na escada, o povo com os relógios ----
  if (is1883(t) && t < 60.0) {
    const hand: V3 = (() => { const a = (clockC(t) / 60) * Math.PI * 2, r = 0.36; return [CLOCK_C[0] + r * Math.sin(a) * -1, CLOCK_C[1] + r * Math.cos(a), CLOCK_C[2] - 0.06]; })();
    const busy = t > 51.0 && t < 53.1;
    front(CHEFE, CHEFE_AT[0], CHEFE_AT[1], CHEFE_AT[2], { expr: busy ? "stern" : t > 56.2 ? "grin" : "neutral", look: 1, ...reachTo(CHEFE_AT[0], CHEFE_AT[1], CHEFE_AT[2], busy || (t > 49.3 && t < 51.0) ? hand : null) }, false);
    POVO_AT.forEach((p, k) => { const e: Expr = t < 54.0 ? "neutral" : t < 56.1 ? "nervous" : "shock";
      front(POVO[k], p[0], p[1], p[2], { expr: e, look: k === 2 ? -1 : 1, ...reachTo(p[0], p[1], p[2], povoWatch(k)) }); });
  }
  // ---- o maquinista do trem de 1883 ----
  if (is1883(t) && t < 67) { const m = xT3(t) + CONSIST.loco - 1.4; front(MAQUINISTA, m, 1.55, -0.55, { expr: "grin", look: 1 }, false); }
  // ---- o astrônomo com a luneta ----
  if (t > 59.0 && t < 67.5) front(ASTRONOMO, ASTRO[0], ASTRO[1], ASTRO[2], { expr: t < 64.2 ? "stern" : "shock", look: 1, ...reachTo(ASTRO[0], 0, ASTRO[2], [ASTRO[0] + 0.32, 1.25, ASTRO[2] + 0.1]) });
  // ---- o leiteiro, 30 anos depois, oferece o relógio ----
  if (t > 63.5) front(LEITEIRO_VELHO, OLDMILK[0], OLDMILK[1], OLDMILK[2], { expr: "grin", look: 1, ...reachTo(OLDMILK[0], OLDMILK[1], OLDMILK[2], t > 65.0 ? W.hang : null) });
  void E; void c01; void coachFront;
};
