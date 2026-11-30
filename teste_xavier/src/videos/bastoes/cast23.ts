// Vídeo 23: quem está em cena e o que faz, pelo tempo do vídeo (não por plano). As mãos desenhadas vão até o bastão 3D:
// handPt() intersecta o raio câmera -> ponto 3D com o plano do cartão e devolve o ponto no canvas (reachL / reachR).
import { Outfit, FrontOpts, Expr } from "./toon";
import { CamInfo, Stage, Who, person, blob, lidAt, viewOf, SU } from "./cast";
import { E, MOL, COB, STICK, TABLE, CELLAR_Y, FURN, cobX, walkAt, fitAt, cartAt, shovelAt, sm } from "./f23";

type V3 = [number, number, number];
const SK = ["#fdf3e3", "#fbefdc", "#f8ead6", "#fcf1e0", "#f9ecd9"];
const MOLEIRA: Who = { i: 2301, o: { jacket: "#c98d5a", pants: "#4a3a30", boots: "#4a3426", hat: "bonnet", dress: "#7d4f86", apron: "#f2ece0", skin: SK[0], collar: true }, okey: "moleira" };
const COBRADOR: Who = { i: 2302, o: { jacket: "#3f6a8c", pants: "#5a4a3a", boots: "#3a2a20", hat: "medieval", cap: "#a8352f", feather: "#f2d04a", belt: "#6b4a2b", buttons: "#d9b24a", moustache: "#4a3020", skin: SK[2], collar: true }, okey: "cobrador" };
const ESCRIVAO: Who = { i: 2303, o: { jacket: "#4b3b5e", pants: "#2e2838", boots: "#2a2228", hat: "medieval", cap: "#2a2a36", skin: SK[1], collar: true, buttons: "#c9b07a" }, okey: "escrivao" };
const FUNC1826: Who[] = [0, 1].map((k) => ({ i: 2310 + k, o: { jacket: ["#2f2f3a", "#3a3046"][k], pants: "#2b2b34", boots: "#1d1a22", hat: "tophat", vest: ["#7a2f2f", "#4a5a3a"][k], tie: "#f0ece4", moustache: k ? undefined : "#3a2418", skin: SK[3 + k], collar: true }, okey: `func${k}` }));
const FOGUISTA: Who = { i: 2320, o: { jacket: "#6a5a48", pants: "#3e3a34", boots: "#2a2420", hat: "cap", cap: "#4a4038", skin: SK[1], scarf: "#8a3a2a", collar: true }, okey: "foguista" };
const CURIOSOS: Who[] = [0, 1, 2].map((k) => ({ i: 2330 + k, o: k === 1 ? { jacket: "#8c3b4a", pants: "#3b3f52", boots: "#4a3426", hat: "bonnet", dress: "#5a8fc2", skin: SK[k] } :
  { jacket: ["#3f5d8a", "", "#5d7a3a"][k], pants: "#3b3f52", boots: "#2a2228", hat: "tophat", skin: SK[k + 1], tie: "#e8e4da", collar: true, moustache: k === 2 ? "#4a3020" : undefined }, okey: `curioso${k}` }));
export const CAST23 = (): Who[] => [MOLEIRA, COBRADOR, ESCRIVAO, FUNC1826[0], FOGUISTA, CURIOSOS[1]];

const c01 = (x: number) => Math.max(0, Math.min(1, x));
const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
const HALF = 0.31;   // meio comprimento do bastão (world23 ST.L / 2)

// ---------------- o bastão pelo tempo ----------------
// O bastão fica EM PÉ (roll 90°): cabe no quadro 9:16 com os cortes e as mãos. Eixo local x = comprimento (vira o y do
// mundo), a metade "de cima" (local +y, a do rei/cobrador) fica no lado -x do mundo (o lado dele), a "de baixo" no lado dela.
export type StickPose = {
  visible: boolean; whole: boolean; pos: V3; yaw: number; roll: number; top: V3; bot: V3; showTop: boolean; showBot: boolean; together: boolean;
  knife: { pos: V3; yaw: number; roll: number; handle: V3 } | null; coinHand: V3 | null;
  /** centros das metades no mundo (para as mãos) */ cTop: V3; cBot: V3;
};
const UP = Math.PI / 2;
const COIN_HAND: V3 = [-1.4, 1.0, 0.18], DROP_HAND: V3 = [-1.34, 1.18, 0.18];
const HIS_SPOT: V3 = [-1.6, 1.2, 0.2], HER_SPOT: V3 = [-0.82, 1.15, 0.24];
const SHOW_SPOT: V3 = [-1.45, 1.25, 0.1];   // ele mostra a metade dele: "Aqui diz treze moedas"
const APRON: V3 = [-0.62, 0.72, 0.5], BELT: V3 = [-1.72, 0.8, 0.3];
const ON_TABLE: V3 = [TABLE[0] + 0.27, 1.2, 0.45];   // v23d: ao lado do rosto do escrivão (antes ficava na frente do rosto por 12 s)
const MOL_T: V3 = [9.62, 1.12, 0.62], COB_T: V3 = [10.78, 1.14, 0.6];   // as metades nas mãos deles, chegando à mesa
const toLocal = (w: V3, c: V3): V3 => { const dx = w[0] - c[0], dy = w[1] - c[1]; return [dx * Math.cos(UP) + dy * Math.sin(UP), -dx * Math.sin(UP) + dy * Math.cos(UP), w[2] - c[2]]; };
const base = (pos: V3): StickPose => ({ visible: true, whole: false, pos, yaw: 0, roll: UP, top: [0, 0, 0], bot: [0, 0, 0], showTop: true, showBot: true, together: true, knife: null, coinHand: null, cTop: pos, cBot: pos });
const halves = (pos: V3, top: V3, bot: V3, extra: Partial<StickPose> = {}): StickPose => ({ ...base(pos), top: toLocal(top, pos), bot: toLocal(bot, pos), cTop: top, cBot: bot, together: false, ...extra });
export const stickPose = (t: number): StickPose => {
  const none: StickPose = { ...base(STICK), visible: false };
  if (t < 4.35) return { ...none, coinHand: t < 4.3 ? COIN_HAND : null };
  if (t < 13.1) {   // ele tira do cinto e mostra; ela segura embaixo; ele corta os 10 cortes e racha de cima a baixo
    const u = sm((t - 4.55) / 1.2), pos = lerp3(BELT, STICK, u);
    let knife: StickPose["knife"] = null;
    const nc = (t - (E.corte + 0.15)) / 1.6, zf = STICK[2] - 0.025;
    if (t > 7.6 && t < 9.7) { const n = Math.min(9, Math.max(0, Math.floor(nc * 10))), saw = 0.008 * Math.sin(t * 55);
      const p: V3 = [STICK[0] + 0.004, STICK[1] - 0.25 + n * 0.04, zf - 0.1 + saw]; knife = { pos: p, yaw: -UP, roll: 0, handle: [p[0], p[1], p[2] - 0.06] }; }
    if (t > 10.5 && t < 12.9) { const sp = c01((t - (E.rachado - 0.3)) / 1.7), p: V3 = [STICK[0], STICK[1] + HALF - 2 * HALF * sp, zf - 0.1];
      knife = { pos: p, yaw: -UP, roll: 0, handle: [p[0], p[1], p[2] - 0.06] }; }
    return { ...base(pos), whole: t < E.rachado - 0.3, knife };
  }
  if (t < 14.75) {   // uma metade para cada um, e guardam (ela no avental, ele no cinto)
    const u = sm((t - 13.15) / 0.75), d = sm((t - 14.2) / 0.5);
    return halves(STICK, lerp3(lerp3(STICK, HIS_SPOT, u), BELT, d), lerp3(lerp3(STICK, HER_SPOT, u), APRON, d));
  }
  if (t < 17.2) return none;
  if (t < 25.0) {
    const top = lerp3(BELT, SHOW_SPOT, sm((t - 17.2) / 0.7)), bot = lerp3(APRON, HER_SPOT, sm((t - 23.95) / 0.8));
    return halves(STICK, top, bot, { showBot: t > 23.95 });
  }
  if (t < 28.3) return none;   // andando até o Tesouro: cada um leva a sua (no cinto e no avental)
  // na mesa: os dois entregam as metades ao escrivão, que segura as duas em pé e aperta uma contra a outra
  const h = sm((t - 28.35) / 0.55), f = fitAt(t), gap = 0.05 * (1 - f), dy = 0.03 * (1 - f);
  const top = lerp3(COB_T, [ON_TABLE[0] - gap, ON_TABLE[1] + dy, ON_TABLE[2]], h), bot = lerp3(MOL_T, [ON_TABLE[0] + gap, ON_TABLE[1], ON_TABLE[2]], h);
  return f > 0.98 ? { ...base(ON_TABLE), together: true } : halves(ON_TABLE, top, bot);
};
/** pontos de pegar: a ponta de baixo de cada metade (ou do bastão inteiro), e a lateral de cada metade (a mesa) */
const lowEnd = (c: V3): V3 => [c[0], c[1] - HALF + 0.04, c[2]];
const sideOf = (c: V3, sx: number): V3 => [c[0] + sx * 0.03, c[1] - 0.08, c[2]];

/** ponto 3D -> ponto no canvas do cartão em (x, y, z), pelo raio da câmera (a mão desenhada cobre o ponto na tela) */
const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / SU), Math.round(975 - ly / SU)];
};

export const ep23 = (cam: CamInfo, t: number, out: Stage) => {
  const front = (w: Who, x: number, y: number, z: number, fo: FrontOpts, ground = true) => {
    out.places.push(person(cam, w, x, y, z, { side: false, mirror: false }, { mode: "stand", blink: lidAt(t, w.i), ...fo }, {}));
    if (ground) blob(out, x, y, z);
  };
  const walker = (w: Who, x: number, y: number, z: number, dx: number, dz: number, ph: number, expr: Expr) => {
    const v = viewOf(cam, x, z, dx, dz);
    out.places.push(person(cam, w, x, y, z, v, { mode: "march", phase: ph, expr, blink: lidAt(t, w.i), look: 0 }, { mode: "march", phase: ph, stride: 0.75 * Math.max(0.3, v.fs), blink: lidAt(t, w.i), expr }));
    blob(out, x, y, z);
  };
  const P = stickPose(t);
  const reach = (x: number, y: number, z: number, pt: V3 | null) => (pt ? handPt(cam, x, y, z, pt) : undefined);

  // ---- o moinho: a moleira e o cobrador ----
  if (t < 24.4) {
    const mx = MOL[0], mz = MOL[2];
    let mR: V3 | null = null;
    if (t < 3.75) mR = DROP_HAND;
    else if (t > 5.9 && t < 13.1) mR = lowEnd(P.pos);
    else if (t >= 13.1 && t < 14.6) mR = lowEnd(P.cBot);
    else if (t > 22.6 && t < 23.95) mR = APRON;
    else if (t >= 23.95) mR = lowEnd(P.cBot);
    const mE: Expr = t < 4.6 ? "neutral" : t < 7.0 ? "nervous" : t < 17.4 ? "neutral" : t < 22.6 ? "stern" : "smile_closed";
    front(MOLEIRA, mx, 0, mz, { expr: mE, look: 1, reachR: reach(mx, 0, mz, mR) });

    const cx = cobX(t), cz = COB[2], away = t > 14.9 && t < 17.4;
    if (away) { const back = t > 16.3, ph = (t * 1.9) % 1; walker(COBRADOR, cx, 0, cz, back ? 1 : -1, 0, ph, back ? "grin" : "neutral"); }
    else {
      let cL: V3 | null = null;
      if (t < 4.3) cL = COIN_HAND;
      else if (t < 7.6) cL = P.visible ? [P.pos[0] - 0.01, P.pos[1] - 0.12, P.pos[2]] : null;
      else if (P.knife) cL = P.knife.handle;
      else if (t >= 13.1 && t < 14.6) cL = lowEnd(P.cTop);
      else if (t > 17.2) cL = lowEnd(P.cTop);
      const cE: Expr = t < 4.6 ? "grin" : t < 17.4 ? "neutral" : t < 22.6 ? "grin" : "nervous";
      front(COBRADOR, cx, 0, cz, { expr: cE, look: -1, reachL: reach(cx, 0, cz, cL) });
    }
  }
  // ---- a caminhada até o Tesouro (de perfil, decididos) ----
  if (t >= 24.4 && t < 28.3) {
    const u = walkAt(t), ph = (t * 2.4) % 1;
    const path = (pts: [number, number][], k: number): [number, number, number, number] => {   // posição e direção ao longo da poligonal
      const L = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), tot = L.reduce((a, c) => a + c, 0);
      let d = k * tot; for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const f = Math.min(1, d / L[i]), a = pts[i], b = pts[i + 1];
        return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, (b[0] - a[0]) / L[i], (b[1] - a[1]) / L[i]]; } d -= L[i]; }
      return [pts[0][0], pts[0][1], 1, 0];
    };
    const m = path([[MOL[0], MOL[2]], [0.2, -0.3], [7.0, -0.3], [9.2, 1.15]], u), c = path([[COB[0], COB[2]], [-1.2, -0.9], [7.0, 0.3], [11.25, 1.05]], u);
    walker(MOLEIRA, m[0], 0, m[1], m[2], m[3], ph, "stern"); walker(COBRADOR, c[0], 0, c[1], c[2], c[3], (ph + 0.5) % 1, "nervous");
  }
  // ---- no Tesouro: o escrivão junta as metades ----
  if (t >= 26.5 && t < 43.0) {
    const [ex, , ez] = [TABLE[0], 0, 0.95];
    let eL: V3 | null = null, eR: V3 | null = null;   // a metade dela fica à esquerda na tela (+x), a dele à direita
    if (P.visible && t > 28.62) { eL = sideOf(P.cBot, 1); eR = sideOf(P.cTop, -1); }
    const eE: Expr = t < E.outros ? "neutral" : "stern";
    front(ESCRIVAO, ex, 0, ez, { expr: eE, look: t > E.outros ? -1 : 0, reachL: reach(ex, 0, ez, eL), reachR: reach(ex, 0, ez, eR) });
    if (t >= 28.3) {
      const give = P.visible && t < 28.95;   // entregando a metade
      front(MOLEIRA, 9.2, 0, 1.15, { expr: t < E.encaixou + 0.4 ? "stern" : t < E.outros ? "smile_closed" : "grin", look: -1, reachR: give ? reach(9.2, 0, 1.15, lowEnd(P.cBot)) : undefined });
      front(COBRADOR, 11.25, 0, 1.05, { expr: t < E.outros ? "neutral" : t < E.madeira ? "nervous" : "shock", look: 1, reachL: give ? reach(11.25, 0, 1.05, lowEnd(P.cTop)) : undefined });
    }
  }
  // ---- 1826: os funcionários empurram as carroças rampa abaixo ----
  if (t > 44.3 && t < 51.5) {
    const ramp = (x: number) => (x < 13 ? 0 : x < 19 ? (CELLAR_Y * (x - 13)) / 6 : CELLAR_Y);
    const ca = cartAt(t);
    [ca, Math.max(0, ca - 0.28)].forEach((u, k) => { const cx = 12.6 + 14.4 * u, px = cx - 1.75, pz = k ? 0.55 : -0.4, py = ramp(px);
      const v = viewOf(cam, px, pz, 1, 0), hand = handPt(cam, px, py, pz, [cx - 1.38, ramp(cx - 1.38) + 0.64, pz]);
      out.places.push(person(cam, FUNC1826[k], px, py, pz, v, { mode: "stand", expr: "stern", blink: lidAt(t, FUNC1826[k].i) },
        { mode: "push", pose: 1, hand: v.mirror ? [600 - hand[0], hand[1]] : hand, phase: (t * 1.6) % 1, stride: 0.3, blink: lidAt(t, FUNC1826[k].i), expr: "stern" }));
      blob(out, px, py, pz); });
  }
  // ---- 1834: o porão das fornalhas ----
  if (t > 50.0 && t < 57.0) {
    front(FUNC1826[0], 26.6, CELLAR_Y, 1.7, { expr: "stern", look: 1, wave: t > E.queimar - 0.3 && t < E.fornalhas + 0.8 ? 0.7 : undefined });
    const f0 = FURN[0], sh = shovelAt(t), px = f0[0] - 2.5, pz = f0[2];
    const v = viewOf(cam, px, pz, 1, 0), hand = handPt(cam, px, CELLAR_Y, pz, [f0[0] - 2.35 + 0.75 * sh, f0[1] + 0.82 + 0.12 * Math.sin(Math.PI * sh), pz]);
    out.places.push(person(cam, FOGUISTA, px, CELLAR_Y, pz, v, { mode: "stand", expr: "neutral", blink: lidAt(t, FOGUISTA.i) },
      { mode: "push", pose: sm(sh * 1.4), hand: v.mirror ? [600 - hand[0], hand[1]] : hand, phase: 0, stride: 0.2, blink: lidAt(t, FOGUISTA.i), expr: "neutral" }));
    blob(out, px, CELLAR_Y, pz);
  }
  // ---- a noite do incêndio: curiosos num barco no Tâmisa ----
  if (t > 61.0) CURIOSOS.forEach((w, k) => front(w, 16.9 + k * 0.5, -0.2, -25.9 + k * 0.75, { expr: k === 1 ? "shock" : t > E.sistema + 1 ? "shock" : "nervous", look: 1 }, false));
};
