// Espinho · ATUAÇÃO: quem está em cada plano e a pose de cada um, como função pura do quadro.
// Cada ator tem um grupo próprio: de pé, o grupo fica no chão do lugar (calçada, rua, escritório) com a pose em D no espaço do mundo;
// sentado num carro, o grupo segue o carro (posição e giro) e a pose fica em D no espaço do carro, numa escala menor (cabe sob o teto).
import { local, DIM, type Pose3, type V3, type Face, type Foot } from "../../kit/character/skeleton";
import { blinkAt, stepWalk, talk, faceChange, ramp, mix3, type StepPlan } from "../../kit/character/motion";
import type { Style3 } from "../../kit/character/build";
import { AGENTE, MOTORISTA, TAXISTA, REPORTER, VELHINHA, MULTIDAO, FELIZ, BRAVO, SERIO, SUSTO, SUANDO, RINDO, DUVIDA, CONFIANTE } from "./cast";
import { CHIEF_AT, CHIEF_TAXI, TAXISTA_AT, CROWD_TAXI, CROWD_SEC, CHIEF_PLACAR, REPORTER_AT, CHIEF_OFFICE, OLD_LADY, CROSSWALK_Z, CART_WALK, POLE, BLITZ,
  SEDAN, OFFICE, CURB_H, D_SCALE, WORDS, TAXI_AT, MARQUISE, CHAIR, DRILL, carToWorld, shotAt, carOf, cartAt, camAt, dissolveAt, toCar, type CarPose, type Shot } from "./layout";

export const HAND_R = DIM.hand * D_SCALE;
/** escala de quem está sentado no carro (m por D): a cabeça cabe sob o forro do teto (1,46 m) */
export const SEAT_SCALE = 0.36;
const dl = (turn: number, r: number, u: number, f: number): V3 => local([0, 0, 0], turn, r, u, f);
const FREE_TOE = 0.45, LIFT = DIM.foot * Math.sin(FREE_TOE);
const D2 = (p: [number, number]): [number, number] => [p[0] / D_SCALE, p[1] / D_SCALE];
const towards = (p: [number, number], q: [number, number]) => Math.atan2(q[0] - p[0], q[1] - p[1]);
const speaking = (base: Face, f: number, f0: number, f1: number): Face => { const s = talk(f, WORDS.filter((w) => w.f0 >= f0 && w.f0 < f1));
  return s.talking ? { ...base, mouth: "talk", talk: s.mouth } : base; };

type St = { at: [number, number]; turn: number; weight?: 1 | -1; open?: number; lean?: [number, number]; bend?: [number, number]; head?: Pose3["head"]; hipsY?: number;
  handR: V3; handL: V3; handRAt?: V3; handLAt?: V3; elbowR?: V3; elbowL?: V3; face: Face };
/** de pé, peso numa perna, o pé livre na ponta (o padrão do exemplo do kit). head.turn aqui é RELATIVO ao corpo (no kit é absoluto) */
export function stance(o: St): Pose3 {
  const g = o.turn, w = o.weight ?? 1, c = local([o.at[0], o.hipsY ?? 1.21, o.at[1]], g, 0.1 * w, 0, 0), floor: V3 = [o.at[0], 0.034, o.at[1]];
  const support = { p: local(floor, g, 0.3 * w, 0, 0), heading: g - 0.6 * w }, free = { p: local(floor, g, -(0.36 + (o.open ?? 0)) * w, LIFT, 0.22), heading: g + 0.55 * w, toe: FREE_TOE };
  const kA = dl(g, 0.9 * w, 0, 0.45), kB = dl(g, -0.25 * w, 0, 1);
  return { hips: c, turn: g, lean: o.lean, bend: o.bend, head: o.head && { ...o.head, turn: g + (o.head.turn ?? 0) }, footR: w > 0 ? support : free, footL: w > 0 ? free : support, kneePoleR: w > 0 ? kA : kB, kneePoleL: w > 0 ? kB : kA,
    handR: o.handRAt ?? local(c, g, ...o.handR), handL: o.handLAt ?? local(c, g, ...o.handL), elbowPoleR: o.elbowR, elbowPoleL: o.elbowL, face: o.face };
}

export type Actor = { name: string; style: Style3; pose: Pose3;
  /** origem do grupo (m, mundo) e giro em torno de y; escala em m por D */
  origin: V3; yaw: number; scale: number;
  /** sentado no carro: a pose está no espaço do carro */ car?: CarPose;
  kind: "stand" | "walk" | "seat" | "crouch" | "chair";
  quepe?: boolean; mug?: boolean; mic?: boolean; glasses?: number; sweat?: boolean; belt?: boolean; drill?: boolean };

/** a câmera do MEIO do plano (o corpo não gira acompanhando a câmera: o pé de apoio não escorrega) */
/** o plano que está sendo montado (no dissolve, a imagem que entra é de outro plano) */
let CUR: Shot | undefined;
const camD = (F: number, ground: number): [number, number] => { const s = CUR ?? shotAt(F), c = s.cam((s.f0 + s.f1) / 2); void ground; return [c.pos[0] / D_SCALE, c.pos[2] / D_SCALE]; };
const stand = (name: string, style: Style3, ground: number, pose: Pose3, extra: Partial<Actor> = {}): Actor =>
  ({ name, style, pose, origin: [0, ground, 0], yaw: 0, scale: D_SCALE, kind: "stand", ...extra });

// ---------- o chefe na calçada (planos 4-6) ----------
export function chiefStreet(F: number): Pose3 {
  const at = D2(CHIEF_AT), cam = camD(F, CURB_H), turn = towards(at, cam) - 0.15;
  const blink = blinkAt(F, [270, 300, 333, 372, 410, 440]), breathe = 0.012 * Math.sin(F * 0.21);
  // aponta: placas (PARE 318, POR FAVOR 352), barreira 372; antecipação, golpe, segura, volta
  const toSign = (target: V3, f0: number, f1: number) => ramp(F, f0 - 6, f0 + 2) * (1 - ramp(F, f1 - 4, f1 + 6));
  const pole: V3 = [POLE[0] / D_SCALE, 2.6, POLE[1] / D_SCALE], low: V3 = [POLE[0] / D_SCALE, 1.75, POLE[1] / D_SCALE], blitz: V3 = [BLITZ[0] / D_SCALE, 1.6, BLITZ[1] / D_SCALE];
  const hips: V3 = [at[0], 1.21, at[1]], reach = (t: V3, k = 1.0): V3 => { const d = [t[0] - hips[0], t[1] - 2.0, t[2] - hips[2]], l = Math.hypot(d[0], d[1], d[2]);
    return [hips[0] + (d[0] / l) * k, 2.05 + (d[1] / l) * k, hips[2] + (d[2] / l) * k]; };
  const rest: V3 = local(hips, turn, 0.46, 0.08, 0.16), restL: V3 = local(hips, turn, -0.46, 0.08, 0.16);
  const a = toSign(pole, 318, 348), b = toSign(low, 352, 368), c = toSign(blitz, 374, 398);
  let hR = mix3(rest, reach(pole), a); hR = mix3(hR, reach(low, 0.95), b);
  const hL = mix3(restL, reach(blitz), c);
  const scare = ramp(F, 420, 424) * (1 - ramp(F, 446, 454));
  let face: Face = F < 312 ? BRAVO : F < 397 ? FELIZ : SUSTO;
  if (F >= 397 && F < 420) face = FELIZ;
  if (F >= 424) face = faceChange(SUSTO, BRAVO, ramp(F, 440, 452));
  return stance({ at, turn, weight: 1, open: 0.02, lean: [-0.02, 0.06 * scare], bend: [0.02, 0], head: { turn: 0.12 - turn - 0.5 * scare, tilt: -0.03 + 0.08 * scare, dy: breathe + 0.06 * scare },
    handR: [0, 0, 0], handL: [0, 0, 0], handRAt: hR, handLAt: mix3(hL, local(hips, turn, -0.62, 0.9, 0.2), scare), elbowR: dl(turn, 1, -0.6, -0.3), elbowL: dl(turn, -1, -0.2, -0.3),
    face: { ...face, blink } });
}

// ---------- agachado na roda traseira do táxi (plano 7) e de pé ao lado (plano 8) ----------
/** o ponto da roda traseira (lado da calçada) onde as mãos trabalham, em D no grupo da calçada */
export const TIRE_GRIP = (side: 1 | -1, F: number): V3 => { const a = (F - 455) * 0.35 * (F >= 497 && F < 515 ? 1 : 0.15);
  const c: V3 = [TAXI_AT[0] + SEDAN.W / 2 + 0.04, 0.5, TAXI_AT[1] + 1.4];
  return [c[0] / D_SCALE, (c[1] + 0.07 * Math.sin(a + side * 1.2) - CURB_H) / D_SCALE, (c[2] + 0.1 * side + 0.05 * Math.cos(a + side * 1.2)) / D_SCALE]; };
export function chiefTire(F: number): Pose3 {
  // rodada 2: ajoelhado (joelho esquerdo no chão, pé direito plantado à frente), tronco quase em pé e um pouco inclinado para a roda
  const at = D2([CHIEF_TAXI[0] - 0.42, CHIEF_TAXI[1]]), turn = -Math.PI / 2, hipsY = 0.76, h: V3 = [at[0], hipsY, at[1]];
  const footR: Foot = { p: [at[0] - 0.12, 0.034, at[1] - 0.42], heading: turn }, footL: Foot = { p: [at[0] + 0.55, 0.034, at[1] + 0.2], heading: turn + 0.2, toe: 1.1 };
  const look = F >= 520 && F < 536 ? ramp(F, 520, 526) : 0, work = 0.03 * Math.sin(F * 0.5);
  return { hips: h, turn, lean: [-0.6 + work, 0], bend: [-0.06, 0], head: { turn: turn + 0.5 * (1 - look) + 0.9 * look, tilt: 0.04, dy: 0 }, footR, footL,
    kneePoleR: dl(turn, 0.2, 0.7, 1), kneePoleL: dl(turn, -0.2, -0.6, 0.4), handR: TIRE_GRIP(1, F), handL: TIRE_GRIP(-1, F),
    elbowPoleR: dl(turn, 1, -0.3, 0), elbowPoleL: dl(turn, -1, -0.3, 0), face: { ...(F < 520 ? SERIO : CONFIANTE), blink: blinkAt(F, [470, 505, 530]) } };
}
export function chiefBesideTaxi(F: number): Pose3 {
  const at = D2([CHIEF_TAXI[0] + 0.25, CHIEF_TAXI[1] + 0.6]), turn = towards(at, camD(F, CURB_H)) - 0.4, hips: V3 = [at[0], 1.21, at[1]];
  const s = ramp(F, 590, 594) * (1 - ramp(F, 604, 611));
  const face = F < 556 ? CONFIANTE : F < 590 ? faceChange(CONFIANTE, BRAVO, ramp(F, 556, 566)) : SUSTO;
  return stance({ at, turn, weight: -1, open: 0.05, head: { turn: -0.5 * s, tilt: 0.05 * s, dy: 0.05 * s }, lean: [0, 0.05 * s],
    handR: [0.46, 0.08, 0.16], handL: [-0.46, 0.08, 0.16], handRAt: mix3(local(hips, turn, 0.46, 0.08, 0.16), local(hips, turn, 0.62, 0.95, 0.2), s),
    elbowR: dl(turn, 1, -0.6, -0.3), elbowL: dl(turn, -1, -0.2, -0.3), face: { ...face, blink: blinkAt(F, [548, 575]) } });
}
export function taxistaStand(F: number): Pose3 {
  const at = D2(TAXISTA_AT), turn = towards(at, camD(F, CURB_H)) + 0.5;
  return stance({ at, turn, weight: 1, open: 0.04, head: { turn: -0.4, tilt: 0.06, dy: 0.01 * Math.sin(F * 0.2) },
    handR: [0.32, 0.55, 0.32], handL: [-0.32, 0.5, 0.34], elbowR: dl(turn, 1, -0.4, 0.2), elbowL: dl(turn, -1, -0.4, 0.2),
    face: { ...(F < 500 ? DUVIDA : RINDO), blink: blinkAt(F, [480, 515]) } });
}

// ---------- multidão: cada um ri no seu tempo (planos 8, 11, 14, 15) ----------
export function crowdPose(i: number, at: [number, number], F: number, look: [number, number], face: Face, laugh: number): Pose3 {
  const a = D2(at), turn = towards(a, look) + ((i % 3) - 1) * 0.25, ph = i * 1.7, b = laugh * Math.abs(Math.sin(F * 0.42 + ph));
  const hips: V3 = [a[0], 1.21, a[1]], point = i % 4 === 0 && laugh > 0.5;
  return stance({ at: a, turn, weight: i % 2 ? 1 : -1, open: 0.03 * (i % 3), lean: [0, -0.06 * b], head: { turn: 0.15 * Math.sin(ph), tilt: -0.08 * b, dy: 0.03 * b },
    handR: [0.4, 0.1 + 0.25 * b, 0.25], handL: [-0.4, 0.1 + 0.25 * b, 0.25], handRAt: point ? local(hips, turn, 0.55, 1.2, 0.75) : undefined,
    elbowR: dl(turn, 1, -0.4, -0.2), elbowL: dl(turn, -1, -0.4, -0.2), face: { ...face, blink: blinkAt(F, [600 + i * 37, 900 + i * 41, 1100 + i * 29]) } });
}

// ---------- empurrando o carrinho de noite (plano 9) ----------
const CART_PLAN: StepPlan = CART_WALK;
export const CART_HANDLE = (F: number, side: 1 | -1): V3 => { const c = cartAt(F); return carToWorld(c, [side * 0.255, 1.12, -0.42]); };
export function chiefCart(F: number): Pose3 {
  const w = stepWalk(CART_PLAN, F), turn = Math.PI, toD = (p: V3): V3 => [p[0] / D_SCALE, (p[1] - CURB_H) / D_SCALE, p[2] / D_SCALE];
  const face = F < 650 ? SERIO : faceChange(SERIO, CONFIANTE, ramp(F, 650, 662));
  return { hips: w.hips, turn, lean: [0, -0.12], bend: [0, -0.05], head: { turn: turn + 0.5, tilt: 0.04, dy: 0 }, footR: w.footR, footL: w.footL,
    kneePoleR: dl(turn, 0.3, 0, 1), kneePoleL: dl(turn, -0.3, 0, 1), handR: toD(CART_HANDLE(F, 1)), handL: toD(CART_HANDLE(F, -1)),
    elbowPoleR: dl(turn, 1, -0.5, -0.2), elbowPoleL: dl(turn, -1, -0.5, -0.2), face: { ...face, blink: blinkAt(F, [630, 672]) } };
}

// ---------- sentado ao volante (planos 1, 10, 16-18, 21-22): pose no espaço do carro, em D da escala SEAT_SCALE ----------
const S = (p: V3): V3 => [p[0] / SEAT_SCALE, p[1] / SEAT_SCALE, p[2] / SEAT_SCALE];
/** onde a mão segura o aro do volante (m, carro): ±0,16 m do centro, 5 cm para o lado do motorista */
export const WHEEL_GRIP = (side: 1 | -1, wiggle = 0): V3 => [SEDAN.wheel[0] + side * 0.16, SEDAN.wheel[1] + 0.02 * wiggle, SEDAN.wheel[2] + 0.05];
export const SEAT_HIPS: V3 = [SEDAN.driverX, SEDAN.seatY, -0.1];
export function seated(F: number, face: Face, o: { lean?: number; head?: Pose3["head"]; handR?: V3; handL?: V3; wiggle?: number; x?: number } = {}): Pose3 {
  const turn = Math.PI, hips = S([o.x ?? SEAT_HIPS[0], SEAT_HIPS[1], SEAT_HIPS[2]]);
  const foot = (side: number): Foot => ({ p: S([(o.x ?? SEAT_HIPS[0]) + side * 0.09, 0.33, -0.46]), heading: turn });
  const hd = o.head ?? { turn: 0, tilt: 0, dy: 0.01 * Math.sin(F * 0.2) };
  return { hips, turn, lean: [0, -(o.lean ?? 0.16)], head: { ...hd, turn: turn + (hd.turn ?? 0) },
    footR: foot(1), footL: foot(-1), kneePoleR: dl(turn, 0.1, 1, 1), kneePoleL: dl(turn, -0.1, 1, 1),
    handR: S(o.handR ?? WHEEL_GRIP(1, o.wiggle ?? 0)), handL: S(o.handL ?? WHEEL_GRIP(-1, -(o.wiggle ?? 0))),
    elbowPoleR: dl(turn, 1, -1, 0), elbowPoleL: dl(turn, -1, -1, 0), face };
}
const seat = (name: string, style: Style3, car: CarPose, pose: Pose3, extra: Partial<Actor> = {}): Actor =>
  ({ name, style, pose, car, origin: [car.x, car.y, car.z], yaw: car.yaw, scale: SEAT_SCALE, kind: "seat", ...extra });

// ---------- sentado na cadeira do escritório (planos 11 e 13), de frente para a mesa (para −z), a janela atrás ----------
export function chiefChair(F: number, sip: number, face: Face): Pose3 {
  const turn = Math.PI, hips: V3 = [CHAIR[0] / D_SCALE, 0.7 / D_SCALE, (CHAIR[1] + 0.06) / D_SCALE];
  // pernas curtas do personagem: os pés ficam no ar, à frente do assento (desenho)
  const foot = (sx: number): Foot => ({ p: [hips[0] + sx * 0.2, 0.62, hips[2] - 0.92], heading: turn });
  const rest: V3 = [(CHAIR[0] + 0.21) / D_SCALE, (OFFICE.y0 * 0 + 0.88) / D_SCALE, (CHAIR[1] - 0.37) / D_SCALE];
  const mouth: V3 = local(hips, turn, 0.34, 1.5, 0.42), cup = mix3(rest, mouth, sip);   // rodada 2: a caneca ao lado da boca, sem tapar o rosto
  return { hips, turn, lean: [0.06, 0], head: { turn: turn + 0.05 * Math.sin(F * 0.04), tilt: -0.1 * sip, dy: 0.01 * Math.sin(F * 0.2) },
    footR: foot(1), footL: foot(-1), kneePoleR: dl(turn, 0.15, 1, 1), kneePoleL: dl(turn, -0.15, 1, 1),
    handR: cup, handL: [(CHAIR[0] - 0.2) / D_SCALE, 0.83 / D_SCALE, (CHAIR[1] - 0.33) / D_SCALE], elbowPoleR: dl(turn, 1, -1, 0), elbowPoleL: dl(turn, -1, -1, 0),
    face: { ...face, blink: blinkAt(F, [850, 890, 965, 999]) } };
}

// ---------- o elenco de cada plano ----------
export function castAt(F: number, shot?: Shot): Actor[] {
  const s = shot ?? shotAt(F); CUR = s; const out: Actor[] = [], car = (m: string) => carOf(s, m, F);
  const shake = (a: number) => 0.02 * Math.sin(F * 1.7) * a;
  switch (s.id) {
    case "s01a": case "s01b": { const c = car("carro_seda_azul_int"); if (c) out.push(seat("motorista", MOTORISTA, c,
      seated(F, { ...SUANDO, blink: blinkAt(F, [30, 70]) }, { wiggle: Math.sin(F * 0.9), head: { turn: 0.1 * Math.sin(F * 0.3), tilt: 0, dy: shake(1) } }), { sweat: true, belt: true })); break; }
    case "s02": case "s04": case "s05": case "s06": out.push(stand("chefe", AGENTE, CURB_H, chiefStreet(F), { quepe: true })); break;
    case "s07": out.push(stand("chefe", AGENTE, CURB_H, chiefTire(F), { quepe: true, kind: "crouch" }), stand("taxista", TAXISTA, CURB_H, taxistaStand(F))); break;
    case "s08": {
      out.push(stand("chefe", AGENTE, CURB_H, chiefBesideTaxi(F), { quepe: true }));
      CROWD_TAXI.forEach((p, i) => out.push(stand("multidao" + i, MULTIDAO[i], CURB_H, crowdPose(i, p, F, D2([TAXI_AT[0], 10]), F < 590 ? RINDO : SUSTO, F < 590 ? 1 : 0))));
      const t = car("carro_seda_amarelo_taxi_int"); if (t) out.push(seat("taxista", TAXISTA, t, seated(F, F < 586 ? CONFIANTE : SUSTO, { wiggle: 0 })));
      break; }
    case "s09": out.push(stand("chefe", AGENTE, CURB_H, chiefCart(F), { quepe: true, kind: "walk" })); break;
    case "s10": { const c = car("carro_seda_azul_int")!; const face = F < 760 ? SUANDO : F < 788 ? faceChange(SUANDO, FELIZ, ramp(F, 776, 788)) : FELIZ;
      // a mão direita segura a furadeira (cabo), a esquerda no aro do volante
      out.push(seat("chefe", AGENTE, c, seated(F, { ...face, blink: blinkAt(F, [720, 770, 810]) }, { head: { turn: 0.05, tilt: 0.04, dy: 0 }, handR: DRILL(F).grip }), { quepe: true, sweat: F < 785, drill: true })); break; }
    case "s11": out.push(stand("chefe", AGENTE, OFFICE.y0, chiefChair(F, 0, CONFIANTE), { quepe: true, mug: true, kind: "chair" as const }));
      // a multidão na calçada da Secretaria; no plano de dentro ela aparece pela persiana (fundo pintado da janela, ver world.ts)
      CROWD_SEC.forEach((p, i) => { const q = p;
        out.push(stand("multidao" + i, MULTIDAO[i], CURB_H, crowdPose(i, q, F, D2([27.8, -28.4]), i % 3 ? RINDO : BRAVO, i % 3 ? 1 : 0.3))); }); break;
    case "s12": { const at = D2(REPORTER_AT), turn = Math.PI / 2 + 0.35, hips: V3 = [at[0], 1.21, at[1]];
      out.push(stand("reporter", REPORTER, OFFICE.y0, stance({ at, turn, weight: -1, open: 0.04, lean: [0.04, 0], head: { turn: 0.1, tilt: 0.04 * Math.sin(F * 0.5), dy: 0 },
        handR: [0.3, 0.95, 0.42], handL: [-0.45, 0.1, 0.1], handRAt: local(hips, turn, 0.3, 0.95, 0.42), elbowR: dl(turn, 1, -0.6, -0.1), elbowL: dl(turn, -1, -0.3, -0.3),
        face: speaking({ ...DUVIDA, eyes: "O", blink: blinkAt(F, [940]) }, F, 925, 960) }), { mic: true })); break; }
    case "s13": { const sip = ramp(F, 950, 957) * (1 - ramp(F, 966, 974));
      out.push(stand("chefe", AGENTE, OFFICE.y0, chiefChair(F, sip, sip > 0.3 ? { ...CONFIANTE, eyes: "line" as const } : CONFIANTE), { quepe: true, mug: true, kind: "chair" as const })); break; }
    case "s14": case "s15": {
      // rodada 2: na marquise, ao lado do número; a cara muda a cada número (0 sério, 1 desconfiado, 15 feliz, 30 rindo)
      const at = D2([MARQUISE.x, MARQUISE.z]), turn = towards(at, camD(F, MARQUISE.y)) - 0.35, hips: V3 = [at[0], 1.21, at[1]];
      const pt = ramp(F, 1150, 1157) * (1 - ramp(F, 1214, 1220)), toBoard: V3 = local(hips, turn, -0.5, 1.15, 0.45);
      const face = F < 1157 ? SERIO : F < 1181 ? faceChange(SERIO, DUVIDA, ramp(F, 1157, 1163)) : F < 1209 ? faceChange(DUVIDA, FELIZ, ramp(F, 1181, 1187)) : faceChange(FELIZ, RINDO, ramp(F, 1209, 1215));
      out.push(stand("chefe", AGENTE, MARQUISE.y, stance({ at, turn, weight: 1, open: 0.02, head: { turn: -0.25 - 0.25 * pt, tilt: -0.08 + 0.1 * pt, dy: 0.02 * Math.sin(F * 0.3) },
        handR: [0.46, 0.08, 0.16], handL: [-0.46, 0.08, 0.16], handLAt: mix3(local(hips, turn, -0.46, 0.08, 0.16), toBoard, pt), elbowR: dl(turn, 1, -0.6, -0.3), elbowL: dl(turn, -1, -0.2, -0.3),
        face: { ...face, blink: blinkAt(F, [1020, 1080, 1130, 1195]) } }), { quepe: true }));
      break; }
    case "s16": case "s17": case "s18": { const c = car("carro_seda_azul_int")!;
      const face = F < 1266 ? DUVIDA : F < 1302 ? SUSTO : CONFIANTE, hit = ramp(F, 1266, 1269) * (1 - ramp(F, 1290, 1306));
      out.push(seat("motorista", MOTORISTA, c, seated(F, { ...face, blink: blinkAt(F, [1235, 1320, 1360, 1420]) }, { lean: 0.16 - 0.08 * hit,
        head: { turn: 0.08 * Math.sin(F * 0.05), tilt: 0.12 * hit, dy: 0.01 * Math.sin(F * 0.2) } }),
        { glasses: s.id === "s18" ? ramp(F, 1350, 1385) : undefined, belt: true })); break; }
    case "s20": { const w = stepWalk({ f0: OLD_LADY.f0 + 18, origin: D2(OLD_LADY.from), heading: Math.PI / 2, L: OLD_LADY.L, width: 0.16, steps: OLD_LADY.steps, height: 1.15, drop: 0.06 }, F);
      const turn = Math.PI / 2;
      out.push({ ...stand("velhinha", VELHINHA, 0, { hips: w.hips, turn, lean: [0.08, 0], head: { turn: turn - 0.6, tilt: 0.05, dy: 0 }, footR: w.footR, footL: w.footL,
        kneePoleR: dl(turn, 0.2, 0, 1), kneePoleL: dl(turn, -0.2, 0, 1), handR: local(w.hips, turn, 0.42, 0.2 + 0.05 * w.forwardR, 0.2 + 0.15 * w.forwardR),
        handL: local(w.hips, turn, -0.42, 0.2, 0.2 - 0.15 * w.forwardR), elbowPoleR: dl(turn, 1, -0.4, -0.3), elbowPoleL: dl(turn, -1, -0.4, -0.3),
        face: { ...FELIZ, mouth: "smile", blink: blinkAt(F, [1540, 1590, 1620]) } }), kind: "walk" });
      break; }
    case "s21": case "s22": { const c = car("carro_seda_azul_int")!; const angry = ramp(F, 1748, 1758);
      out.push(seat("motorista", MOTORISTA, c, seated(F, { ...faceChange(SUANDO, BRAVO, angry), blink: blinkAt(F, [1650, 1700, 1740, 1790]) },
        { wiggle: 0.3 * Math.sin(F * 0.6), head: { turn: s.id === "s21" ? 0.35 : 0.05, tilt: 0.03, dy: 0.01 * Math.sin(F * 0.25) } }), { sweat: true, belt: true })); break; }
  }
  // regra do kit: o rosto sempre para a câmera; quem está sentado no carro vira a cabeça para a câmera real do quadro (sem isso, do banco do passageiro só se via a nuca)
  const d = dissolveAt(F), cam = d ? (s === d.to ? d.camB(F) : d.camA(F)) : camAt(F);
  for (const a of out) if (a.kind === "seat" && a.car && a.pose.head) { const c = toCar(a.car, cam.pos), h = a.pose.hips, k = a.scale;
    const want = Math.atan2(c[0] / k - h[0], c[2] / k - h[2]), extra = (a.pose.head.turn ?? a.pose.turn) - a.pose.turn;
    a.pose = { ...a.pose, head: { ...a.pose.head, turn: want + 0.4 * extra } }; }
  CUR = undefined; return out;
}
export { CROSSWALK_Z };
