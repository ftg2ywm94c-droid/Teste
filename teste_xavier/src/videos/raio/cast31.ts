// Vídeo 31: quem está em cena, pelo tempo. O guarda-parque (uniforme cáqui/caramelo, chapéu de abas largas, lenço
// amarelo, bolsos no peito). Rosto sempre de frente (§15); de costas só subindo a escada da torre e pescando visto por trás.
// Os objetos na mão (lata d'água, vara de pesca, o chapéu tirado) são 3D: o cast escolhe onde fica a mão no mundo, a mão do
// desenho vai até esse ponto e o mundo põe o objeto ali (PROPS31).
import { Outfit, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import type { Place } from "./cast";
import {
  A, B, C, D, E, V3, sceneAt, ranger1, RANGER1, carPos, DRIVER, N, clamp01, smooth,
  ranger2, ranger3, HUT, ranger6, ranger8b, ranger9, FISH, ROCK_TOP, TRAIL_Z,
} from "./f31";

const o = (x: Outfit) => x;
export const RANGER_O = o({ jacket: "#c4995c", pants: "#6b5434", boots: "#3a2618", hat: "ranger", cap: "#9a7444", buttons: "#e8c45a", scarf: "#f2c230", pockets: true, collar: true, skin: "#e6be98" });
const RANGER: Who = { i: 3101, o: RANGER_O, okey: "guarda31" };
/** sem o chapéu (dentro da guarita, e quando tira o chapéu no lago): cabelo castanho */
const RANGER_H: Who = { i: 3101, o: { ...RANGER_O, hat: "hair", hair: "#5a3a22" }, okey: "guarda31h" };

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
/** uma mão só (a outra pendurada): R ou L conforme o lado da tela */
const hand1 = (cam: CamInfo, x: number, y: number, z: number, a: V3, sc = 1) => {
  const pa = handPt(cam, x, y, z, a, sc), r = (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z;
  return r > 0 ? { reachR: pa } : { reachL: pa };
};
/** vídeo 31: ciclo de andar amarrado à distância percorrida (pé plantado sem deslizar) e inclinação para o lado em que ele
 *  anda na tela. pf: posição no mundo por tempo; t0: início do trecho; cyc: metros por ciclo (2 passos). */
const gait = (cam: CamInfo, pf: (t: number) => V3, t0: number, t: number, cyc = 1.2) => {
  let d = 0, a = pf(t0);
  for (let x = t0 + 1 / 60; x <= t + 1e-6; x += 1 / 60) { const b = pf(x); d += Math.hypot(b[0] - a[0], b[2] - a[2]); a = b; }
  const v0 = pf(t - 0.05), v1 = pf(t + 0.05), lat = ((v1[0] - v0[0]) * cam.right.x + (v1[2] - v0[2]) * cam.right.z) / 0.1;
  return { phase: d / cyc, tilt: Math.max(-6, Math.min(6, 3.2 * lat)) };
};
const put = (out: Stage, pl: Place, xyz: V3, shadow = true) => { out.places.push(pl); if (shadow) blob(out, xyz[0], xyz[1], xyz[2]); };
const add3 = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mix3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];

/** o carro anda: ponto do referencial do carro -> local do cenário C */
export const carL = (t: number, p: V3): V3 => { const c = carPos(t); return [c[0] + p[0], c[1] + p[1], c[2] + p[2]]; };

/** objetos 3D por quadro (mundo): a lata (alça na mão), a vara (da mão à ponta), a linha (ponta -> água), o chapéu na mão */
export type Props31 = { can?: { p: V3; tilt: number }; rod?: { a: V3; b: V3 }; line?: { a: V3; b: V3 }; hat?: { p: V3; tilt: number }; pour?: { a: V3; b: V3 } };
export const PROPS31: Props31 = {};
/** pontos para o mundo pôr fogo/fumaça (mundo) */
export const SPOTS31: { head?: V3; hat?: V3; legs?: V3; mouth?: V3; chest?: V3 } = {};

export const ep31 = (cam: CamInfo, t: number, out: Stage) => {
  const sc = sceneAt(t), front = { side: false, mirror: false };
  for (const k of Object.keys(PROPS31)) delete (PROPS31 as Record<string, unknown>)[k];
  for (const k of Object.keys(SPOTS31)) delete (SPOTS31 as Record<string, unknown>)[k];
  const P = (who: Who, q: V3, fo: FrontOpts, shadow = true, scale = 1) => put(out, person(cam, who, q[0], q[1], q[2], front, fo, {}, scale), q, shadow);
  const blinkR = (k = RANGER.i) => lidAt(t, k);

  if (sc === 1) {
    const s = ranger1(t), q = A(RANGER1);
    const fo = { mode: s.mode, expr: s.expr, blink: blinkR(), look: s.look, tilt: s.tilt, ...(s.mode === "sit" ? { seatH: Math.round(0.05 / SU) } : {}),
      ...(t >= N.caiu && t < 1.3 ? { reachR: [560, 520] as [number, number], reachL: [40, 540] as [number, number] } : {}) };
    put(out, person(cam, RANGER, q[0], q[1], q[2], front, fo, {}, 1), q);
    return;
  }
  if (sc === 2) { const q = E(ranger2(t)); P(RANGER, q, { mode: "walk", ...gait(cam, (x) => E(ranger2(x)), 4.17, t), expr: "smile", blink: blinkR() }); return; }
  if (sc === 3) {
    const q = A(ranger3(t)), wet = t > N.chuva;
    P(RANGER, q, { mode: "walk", ...gait(cam, (x) => A(ranger3(x)), 6.8, t), expr: wet ? "nervous" : "smile", blink: blinkR() }); return;
  }
  if (sc === 4) {
    const q = A(ranger3(t)), walking = t < 10.6;
    P(RANGER, q, { mode: walking ? "walk" : "stand", ...gait(cam, (x) => A(ranger3(x)), 6.8, t), expr: t < N.sete ? "nervous" : "shock", blink: t < N.sete ? blinkR() : false, headTilt: -0.12 * smooth((t - 10.5) / 0.6) }); return;
  }
  if (sc === 5) {
    // na porta da guarita, chapéu na mão (do lado de fora da porta), olhando a tempestade
    const q = B([HUT[0], 0, HUT[2] + 1.35]), hp: V3 = B([HUT[0] + 0.38, 0.88, HUT[2] + 1.42]);
    PROPS31.hat = { p: hp, tilt: 0.5 };
    P(RANGER_H, q, { mode: "stand", expr: t < N.b ? "stern" : "nervous", blink: blinkR(), ...hand1(cam, q[0], q[1], q[2], add3(hp, [0, 0.1, 0])) }); return;
  }
  if (sc === 6) {
    const s = ranger6(t), q = B(add3(s.p, [0, s.jump, 0]));
    const ex = t < N.incendiou - 0.25 ? "nervous" : t < N.correu ? "shock" : t < 26.85 ? "nervous" : "shock";
    const g = gait(cam, (x) => B(ranger6(x).p), Math.max(26.3, t - 0.2), t);
    P(RANGER, q, { mode: s.walk > 0 ? (s.run ? "run" : "walk") : "stand", phase: s.phase, rise: Math.round(s.rise / SU), tilt: t > 26.3 ? g.tilt : 0, back: s.back, expr: ex, blink: s.back ? false : blinkR() }, s.jump < 0.05);
    if (t > 26.9) SPOTS31.legs = B(add3(s.p, [0.05, 0.35 + s.jump, 0.1]));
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
  if (sc === 8) {
    if (t < 35.0) {
      // dentro da guarita sem o chapéu: o cabelo pega fogo (33,19 s); as mãos batem na cabeça até apagar (34,6 s)
      const q = B([HUT[0] - 0.3, 0, HUT[2] - 0.5]), pat = t > 33.4 && t < 34.7, w = 0.05 * Math.sin(t * 22);
      SPOTS31.head = B([HUT[0] - 0.3, 1.72, HUT[2] - 0.5]);
      P(RANGER_H, q, { mode: "stand", expr: t < N.cabelo ? "neutral" : t < 34.7 ? "shock" : "relief", blink: t < N.cabelo ? blinkR() : false,
        ...(pat ? hands(cam, q[0], q[1], q[2], B([HUT[0] - 0.62, 1.6 + w, HUT[2] - 0.4]), B([HUT[0] + 0.02, 1.6 - w, HUT[2] - 0.4])) : {}) });
      return;
    }
    if (t < 37.4) {
      // sai pela porta com a lata d'água pendurada na mão
      const p = ranger8b(t), q = B(p), hp = B(add3(p, [0.34, 0.62, 0.1]));
      PROPS31.can = { p: hp, tilt: 0.06 * Math.sin(t * 3.2) };
      P(RANGER, q, { mode: "walk", ...gait(cam, (x) => B(ranger8b(x)), 35.0, t), expr: "stern", blink: blinkR(), ...hand1(cam, q[0], q[1], q[2], hp) });
      return;
    }
    return;   // 8c: só a caminhonete e a nuvem
  }
  if (sc === 9) {
    const p = ranger9(t), q = A(p), fix = t > 43.8 && t < 44.5;
    P(RANGER, q, { mode: "walk", ...gait(cam, (x) => A(ranger9(x)), 38.47, t), expr: t < N.parar ? "nervous" : "stern", blink: blinkR(),
      ...(fix ? hand1(cam, q[0], q[1], q[2], A(add3(p, [0.12, 1.78, 0.18]))) : {}) });
    return;
  }
  if (sc >= 10) {
    const rk = D([FISH[0], ROCK_TOP, FISH[2]]);
    // vara e lata: a vara aponta para a água (-z) e para a direita; a lata na pedra ao lado
    const canRock: V3 = D([0.55, ROCK_TOP, 0.15]);
    if (sc === 10 || (sc === 11 && t < 52.8)) {
      const behind = (cam.pos.z - rk[2]) > 0.6;   // a câmera atrás dele (ele olha para a água, -z)
      const h1 = D([0.1, 0.86, -0.28]), h2 = D([0.24, 0.98, -0.4]);
      PROPS31.rod = { a: D([-0.05, 0.75, -0.12]), b: D([1.9, 1.95, -2.4]) }; PROPS31.line = { a: D([1.9, 1.95, -2.4]), b: D([2.1, -0.25, -2.9]) };
      PROPS31.can = { p: add3(canRock, [0, 0.33, 0]), tilt: 0 };
      const struck = t >= 48.45 && t < 51.38, ex = t < 48.45 ? "neutral" : t < 49.2 ? "shock" : t < 51.38 ? "dazed" : "relief_open";
      SPOTS31.hat = D([0, 1.72, 0]); SPOTS31.chest = D([0, 1.05, -0.08]); SPOTS31.mouth = D([0.02, 1.38, -0.15]);
      P(RANGER, D([0, ROCK_TOP, 0]), { mode: "sit", seatH: Math.round(0.42 / SU), back: behind, expr: ex, blink: struck ? false : blinkR(), tilt: struck ? 0 : 0.02 * Math.sin(t * 1.3),
        ...hands(cam, rk[0], rk[1], rk[2], h1, h2) });
      return;
    }
    if (sc === 11) {
      // tira o chapéu (mão esquerda), a lata na direita derrama a água em cima (53,0–54,2), põe o chapéu de volta (54,4), sorri
      const on = t >= 54.4, hatP = D([-0.32, 0.92, -0.25]), lift = smooth((t - 52.8) / 0.4) * (1 - smooth((t - 54.2) / 0.3));
      const canP = mix3(add3(canRock, [0, 0.33, 0]), D([-0.05, 1.32, -0.3]), lift);
      PROPS31.can = { p: canP, tilt: lift * 1.9 * smooth((t - 52.95) / 0.3) };
      if (!on) PROPS31.hat = { p: hatP, tilt: 0.2 };
      if (t > 53.0 && t < 54.2) PROPS31.pour = { a: add3(canP, [-0.12, -0.04, 0.02]), b: add3(hatP, [0, 0.06, 0]) };
      PROPS31.rod = { a: D([0.55, 0.0, 0.35]), b: D([1.5, 1.9, -1.3]) };   // encostada na pedra
      if (!on) SPOTS31.hat = hatP;
      const ex = t < 54.4 ? "stern" : t < 54.9 ? "neutral" : "grin";
      P(on ? RANGER : RANGER_H, D([0, ROCK_TOP, 0]), { mode: "sit", seatH: Math.round(0.42 / SU), expr: ex, blink: blinkR(),
        ...(on ? (t < 54.8 ? hand1(cam, rk[0], rk[1], rk[2], D([-0.1, 1.85, -0.1])) : {}) : hands(cam, rk[0], rk[1], rk[2], add3(hatP, [0, 0.08, 0]), canP)) });
      return;
    }
    // 12: de pé na pedra, a vara no ombro e a lata na mão
    const q = D([0, ROCK_TOP, 0]), hr = D([0.27, ROCK_TOP + 1.22, -0.08]), hl = D([-0.33, ROCK_TOP + 0.6, -0.05]);
    PROPS31.rod = { a: add3(hr, D([-0.05, -0.08, 0.05]).map((v, i) => v - D([0, 0, 0])[i]) as V3), b: add3(hr, [0.9, 1.7, 1.6]) };
    PROPS31.can = { p: hl, tilt: 0.04 * Math.sin(t * 2) };
    P(RANGER, q, { mode: "stand", expr: "smile", blink: blinkR(), ...hands(cam, q[0], q[1], q[2], hr, hl) });
    return;
  }
  void TRAIL_Z;
};
/** dentro do carro: mesma escala e banco do motorista do V29 (o piso do carro em y 0,3) */
const SC7 = 0.64;
/** o pulso esquerdo (relógio) do motorista, para a fumaça (local do cenário C) */
export const watch7 = (t: number): V3 => { const k = clamp01((t - N.apagou) / 0.35); return carL(t, [-0.58 + (-0.76 + 0.58) * k, 0.95 + (0.99 - 0.95) * k, -0.32 + (-0.05 + 0.32) * k]); };
