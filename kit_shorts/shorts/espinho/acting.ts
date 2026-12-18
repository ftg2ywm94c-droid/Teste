// Espinho · ATUAÇÃO: a pose do agente em cada quadro (função pura do quadro). Unidade D, no espaço do grupo dos personagens (calçada).
import { local, DIM, type Pose3, type V3, type Face } from "../../kit/character/skeleton";
import { blinkAt } from "../../kit/character/motion";
import { FELIZ, BRAVO } from "./cast";
import { SHOTS, m2D, D_SCALE, type ShotId } from "./layout";

export const HAND_R = DIM.hand * D_SCALE;
const dl = (turn: number, r: number, u: number, f: number): V3 => local([0, 0, 0], turn, r, u, f);
const FREE_TOE = 0.45, LIFT = DIM.foot * Math.sin(FREE_TOE);
type St = { at: [number, number]; turn: number; weight?: 1 | -1; open?: number; lean?: [number, number]; bend?: [number, number]; head?: Pose3["head"];
  handR: V3; handL: V3; handRAt?: V3; handLAt?: V3; elbowR?: V3; elbowL?: V3; face: Face };
function stance(o: St): Pose3 {
  const g = o.turn, w = o.weight ?? 1, c = local([o.at[0], 1.21, o.at[1]], g, 0.1 * w, 0, 0), floor: V3 = [o.at[0], 0.034, o.at[1]];
  const support = { p: local(floor, g, 0.3 * w, 0, 0), heading: g - 0.6 * w }, free = { p: local(floor, g, -(0.36 + (o.open ?? 0)) * w, LIFT, 0.22), heading: g + 0.55 * w, toe: FREE_TOE };
  const kA = dl(g, 0.9 * w, 0, 0.45), kB = dl(g, -0.25 * w, 0, 1);
  return { hips: c, turn: g, lean: o.lean, bend: o.bend, head: o.head, footR: w > 0 ? support : free, footL: w > 0 ? free : support, kneePoleR: w > 0 ? kA : kB, kneePoleL: w > 0 ? kB : kA,
    handR: o.handRAt ?? local(c, g, ...o.handR), handL: o.handLAt ?? local(c, g, ...o.handL), elbowPoleR: o.elbowR, elbowPoleL: o.elbowL, face: o.face };
}
const towards = (p: [number, number], q: [number, number]) => Math.atan2(q[0] - p[0], q[1] - p[1]);

export function agentPose(id: ShotId, f: number): Pose3 {
  const s = SHOTS[id], at: [number, number] = [m2D(s.agent[0]), m2D(s.agent[1])], cam: [number, number] = [m2D(s.pos[0]), m2D(s.pos[2])];
  const blink = blinkAt(f, [22, 68]), breathe = 0.012 * Math.sin(f * 0.21);
  if (id === "q11") {
    // debochado, de frente para a câmera: braço direito aberto para o lado (sobre o carro, como na referência), mão esquerda no cinto
    const turn = towards(at, cam) - 0.1;
    return stance({ at, turn, weight: -1, open: 0.05, lean: [0.03, -0.02], bend: [0.03, 0], head: { turn: 0.05, tilt: 0.06, dy: breathe },
      handR: [0.95, 0.72, 0.05], handL: [-0.26, 0.08, 0.32], elbowR: dl(turn, 1, -0.6, -0.3), elbowL: dl(turn, -1, -0.2, -0.3), face: { ...FELIZ, blink } });
  }
  // 8 s: de pé, bravo, mão na cintura, olhando de lado para a câmera
  const turn = towards(at, cam) - 0.2;
  return stance({ at, turn, weight: 1, open: 0.0, lean: [-0.02, 0], head: { turn: 0.15, tilt: -0.04, dy: breathe },
    handR: [0.92, 0.66, 0.1], handL: [-0.3, 0.12, 0.3], elbowR: dl(turn, 1, -0.6, -0.3), elbowL: dl(turn, -1, -0.2, -0.3), face: { ...BRAVO, blink } });
}
