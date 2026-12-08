// Vídeo 32: quem está em cena. Só você (o personagem principal do canal, moletom terracota = cor do episódio, calça
// azul-acinzentada). O golpista nunca é desenhado: só a sombra na parede e as mensagens (o mundo cuida disso).
// Rosto sempre de frente ou 3/4 (§15); de costas quando a câmera passa por trás (a nuca). Deitado na cama: o cartão deita
// sobre o colchão, virado para cima e um pouco para a câmera, com o cobertor 3D por cima das pernas.
import * as THREE from "three";
import { Outfit, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import type { Place } from "./cast";
import { V3, youAt, phonePose, N, SEAT, SEAT_H, PHONE_W, walkZ, R, buzzAt } from "./f32";

const o = (x: Outfit) => x;
export const YOU_O = o({ jacket: "#c4623c", pants: "#5b6878", boots: "#f0eee8", hat: "hair", hair: "#2a1d16", skin: "#e4ba94", collar: true });
const YOU: Who = { i: 3201, o: YOU_O, okey: "voce32" };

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
/** uma mão só (a outra livre, balançando em oposição às pernas) */
const hand1 = (cam: CamInfo, x: number, y: number, z: number, a: V3, sc = 1) => {
  const pa = handPt(cam, x, y, z, a, sc), r = (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z;
  return r > 0 ? { reachR: pa } : { reachL: pa };
};
/** ciclo de andar amarrado à distância percorrida (pé plantado sem deslizar) + inclinação para o lado em que anda na tela */
const gait = (cam: CamInfo, pf: (t: number) => V3, t0: number, t: number, cyc = 1.2) => {
  let d = 0, a = pf(t0);
  for (let x = t0 + 1 / 60; x <= t + 1e-6; x += 1 / 60) { const b = pf(x); d += Math.hypot(b[0] - a[0], b[2] - a[2]); a = b; }
  const v0 = pf(t - 0.05), v1 = pf(t + 0.05), lat = ((v1[0] - v0[0]) * cam.right.x + (v1[2] - v0[2]) * cam.right.z) / 0.1;
  // inclina o corpo para o lado em que anda na tela (peso para a frente), além do balanço do passo
  const lean = 4.5 * Math.max(-1, Math.min(1, lat / 0.35));
  return { phase: d / cyc, tilt: Math.max(-8, Math.min(8, 3.2 * lat + lean)) };
};
/** a câmera está atrás de você? (você olha para f) */
const behind = (cam: CamInfo, p: V3, f: V3) => { const dx = cam.pos.x - p[0], dz = cam.pos.z - p[2], al = dx * f[0] + dz * f[2], side = Math.abs(dx * f[2] - dz * f[0]); return al < -0.15 && -al > 0.7 * side; };

const tq = new THREE.Quaternion(), tm = new THREE.Matrix4();
export const ep32 = (cam: CamInfo, t: number, out: Stage) => {
  const y = youAt(t), [x, yy, z] = y.p, front = { side: false, mirror: false };
  const blink = y.eyes === "closed" ? true : lidAt(t, YOU.i);
  if (y.mode === "lie") {
    // deitado: cabeça para -z (travesseiro); o cartão olha para cima e um pouco para a câmera
    // a cabeça sobe do travesseiro (o cartão inclina ~11°): o rosto fica fora da fronha, virado para a câmera
    const sc = 0.86, head: V3 = [0, 0.191, -0.982], hx = cam.pos.x - x, hz = cam.pos.z - z, hl = Math.hypot(hx, hz) || 1;
    const nn = new THREE.Vector3(0.62 * (hx / hl), 0.8, 0.62 * (hz / hl)); nn.addScaledVector(new THREE.Vector3(...head), -nn.dot(new THREE.Vector3(...head))).normalize();
    const Y = new THREE.Vector3(...head), Z = nn, X = new THREE.Vector3().crossVectors(Y, Z).normalize();
    tm.makeBasis(X, Y, Z); tq.setFromRotationMatrix(tm);
    const feet: V3 = [x, yy + 0.02, z + 0.95];
    const pl: Place = person(cam, YOU, feet[0], feet[1], feet[2], front, { mode: "stand", expr: y.expr, blink, look: 0 }, {}, sc);
    out.places.push({ ...pl, quat: [tq.x, tq.y, tq.z, tq.w] });
    return;
  }
  if (y.mode === "sit") {
    const f: V3 = [-1, 0, 0], ph = phonePose(t), bz = buzzAt(t);
    const pa: V3 = [ph.p[0] + 0.02, ph.p[1] - 0.06, ph.p[2] - 0.045 + bz], pb: V3 = [ph.p[0] + 0.02, ph.p[1] - 0.06, ph.p[2] + 0.045 + bz];
    const fo: FrontOpts = { mode: "sit", seatH: Math.round(SEAT_H / SU), expr: y.expr, blink, back: behind(cam, y.p, f), ...(y.hands ? hands(cam, x, yy, z, pa, pb) : {}) };
    out.places.push(person(cam, YOU, x, yy, z, front, fo, {}, 1)); blob(out, x, yy, z);
    return;
  }
  // na rua: andando (+z) ou parado na faixa, o celular na mão direita na frente do peito
  const f: V3 = [0, 0, 1], ph = phonePose(t);
  const pa: V3 = [ph.p[0] - 0.035, ph.p[1] - 0.06, ph.p[2] - 0.02], pb: V3 = [ph.p[0] + 0.035, ph.p[1] - 0.06, ph.p[2] - 0.02];
  const walking = y.mode === "walk" && t < 22.05;
  const g = walking ? gait(cam, (s) => R([0, 0.15, walkZ(s)]), 13.7, t) : { phase: 0, tilt: 0 };
  const grip = walking ? hand1(cam, x, yy, z, [ph.p[0], ph.p[1] - 0.06, ph.p[2] - 0.02]) : hands(cam, x, yy, z, pa, pb);
  const fo: FrontOpts = { mode: walking ? "walk" : "stand", phase: g.phase, tilt: g.tilt, swingK: walking ? 1.45 : 1, expr: y.expr, blink, back: behind(cam, y.p, f), ...grip };
  out.places.push(person(cam, YOU, x, yy, z, front, fo, {}, 1)); blob(out, x, yy, z);
  void N; void SEAT; void PHONE_W;
};
