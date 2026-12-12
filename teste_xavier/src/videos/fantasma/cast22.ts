// Vídeo 22 "O Exército Fantasma": quem está em cena e o que faz, pelo tempo do vídeo (não por plano).
import { Outfit, Pen, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, blob, lidAt, fxGlow } from "./cast";
import { E, TENT, FLAT, LIFT, TRUCK, RADIO, BRIDGE_X, VETS, GLINT, liftAt, soundOn, glintAt, crossZ, medalAt, inflateAt } from "./f22";

const OD = "#6b7046", ODP = "#565a3a", BOOT = "#3b2a20", WEB = "#8a7a52";
const GI = (skin: string, extra: Partial<Outfit> = {}): Outfit => ({ jacket: OD, pants: ODP, boots: BOOT, hat: "helmet", cap: "#5f6b3c", belt: WEB, buttons: "#4a4e30", skin, pockets: true, collar: true, ...extra });
const SK = ["#fdf3e3", "#fbefdc", "#f8ead6", "#fcf1e0", "#f9ecd9"];   // vídeo 22: pele clara e cremosa (visual de referência)
export const CAST22 = (): Who[] => [PAINTER, SKETCH, LIFTERS[1], RADIOMAN, FR_M, FR_W, VET[1]];
const PAINTER: Who = { i: 2201, o: GI(SK[0], { hat: "cap", cap: "#5d6740" }), okey: "painter" };
const SKETCH: Who = { i: 2202, o: GI(SK[2], { hat: "hair", hair: "#2a1d16" }), okey: "sketch" };
const PUMP: Who = { i: 2203, o: GI(SK[1]), okey: "pump" };
const LIFTERS: Who[] = [0, 1, 2, 3].map((k) => ({ i: 2210 + k, o: GI(SK[[3, 4, 1, 0][k]], k === 0 ? { moustache: "#5a3b2a" } : {}), okey: `lift${k}` }));
const FR_M: Who = { i: 2220, o: { jacket: "#f0e6d0", pants: "#3b3f52", boots: "#3a2a22", hat: "beret", cap: "#2c2f3d", skin: SK[1], moustache: "#3a2418", vest: "#6a4a32", scarf: "#c0353a", collar: true }, okey: "frm" };
const FR_W: Who = { i: 2221, o: { jacket: "#e0c08a", pants: "#46405a", boots: "#4a3426", hat: "hair", hair: "#4a2c1c", long: true, dress: "#b84a62", skin: SK[0], scarf: "#3d6fc0" }, okey: "frw" };
const SOUND: Who = { i: 2230, o: GI(SK[3]), okey: "sound" };
const RADIOMAN: Who = { i: 2231, o: GI(SK[1], { hat: "hair", hair: "#3a2a22" }), okey: "radio" };
const MARCH: Who[] = [0, 1, 2].map((k) => ({ i: 2240 + k, o: GI(SK[k]), okey: `march${k}` }));
const VET: Who[] = [0, 1, 2].map((k) => ({ i: 2250 + k, o: { jacket: ["#2b3550", "#3a3346", "#2e3b3a"][k], pants: "#2b2e3a", boots: "#1d1a22", hat: "hair", hair: ["#e8e8ee", "#d9d6d0", "#c9c9d2"][k], skin: SK[[0, 2, 1][k]], moustache: k === 1 ? "#e0ddd6" : undefined, buttons: "#c9a24e", collar: true, tie: ["#a83232", "#2f4f9a", "#c9a24e"][k] }, okey: `vet${k}` }));

const q = (x: number, n = 20) => Math.round(Math.max(0, Math.min(1, x)) * n) / n;

/** ondas de som saindo do alto-falante: arcos amarelos */
const fxWaves = (p: Pen, u: number) => { const g = p.g; g.lineCap = "round";
  for (let k = 0; k < 3; k++) { const r = 40 + ((u + k / 3) % 1) * 200, a = 1 - ((u + k / 3) % 1);
    g.strokeStyle = `rgba(255,214,10,${0.85 * a})`; g.lineWidth = 14; g.beginPath(); g.arc(30, 256, r, -0.7, 0.7); g.stroke();
    g.strokeStyle = `rgba(36,23,38,${0.6 * a})`; g.lineWidth = 3; g.beginPath(); g.arc(30, 256, r + 9, -0.7, 0.7); g.stroke(); } };
/** medalha genérica (disco dourado com fita), sem reproduzir a medalha real */
const fxMedal = (p: Pen, k: number) => { const g = p.g;
  g.fillStyle = "#2f4f9a"; g.beginPath(); g.moveTo(40, 0); g.lineTo(88, 0); g.lineTo(76, 60); g.lineTo(52, 60); g.closePath(); g.fill();
  g.fillStyle = "#ffd60a"; g.strokeStyle = "#241726"; g.lineWidth = 5; g.beginPath(); g.arc(64, 92, 30, 0, 7); g.fill(); g.stroke();
  g.fillStyle = `rgba(255,255,230,${0.4 + 0.5 * k})`; g.beginPath(); g.arc(56, 84, 9, 0, 7); g.fill(); };

export const ep22 = (cam: CamInfo, t: number, out: Stage) => {
  const front = (w: Who, x: number, z: number, fo: FrontOpts, y = 0) => {
    out.places.push(person(cam, w, x, y, z, { side: false, mirror: false }, { mode: "stand", blink: lidAt(t, w.i), ...fo }, {}));
    blob(out, x, y, z);
  };
  // barraca dos artistas
  if (t < 17) {
    front(PAINTER, TENT[0] - 0.6, TENT[2] - 0.8, { expr: t > E.artistas + 1.2 ? "grin" : "whistle", look: 1, wave: 0.2 + 0.3 * Math.sin(t * 5) });
    front(SKETCH, TENT[0] + 0.75, TENT[2] - 0.6, { expr: "neutral", look: -1 });
  }
  // o tanque murcho: o soldado da bomba de ar
  if (t > 12 && t < 27) front(PUMP, FLAT[0] - 2.4, FLAT[2] - 0.2, { expr: inflateAt(t) > 0.6 ? "grin" : "neutral", look: 1 });
  // a estrada: 4 soldados levantam o tanque; os franceses olham
  if (t > 22 && t < 37.5) {
    const L = liftAt(t), c = Math.cos(L.yaw), s = Math.sin(L.yaw), k = q(L.y / 2.05);
    const corners: [number, number][] = [[-1.75, -2.0], [1.75, -2.0], [-1.75, 2.0], [1.75, 2.0]];
    corners.forEach(([lx, lz], i) => {
      const x = LIFT[0] + lx * c + lz * s, z = LIFT[2] - lx * s + lz * c;
      const hero = i === 1, ans = hero && t > E.respondeu - 0.1;
      const fo = ans ? { expr: "grin" as const, look: 1, flex: q((t - (E.fortes - 0.4)) / 0.5) } : { expr: k > 0.5 ? "grin" as const : "nervous" as const, look: 0, liftArms: k };
      out.places.push(person(cam, LIFTERS[i], x, 0, z, { side: false, mirror: false }, { mode: "stand", blink: lidAt(t, LIFTERS[i].i), ...fo }, {}));
      blob(out, x, 0, z);
    });
    const shock = t > E.levanta + 0.4;
    front(FR_M, LIFT[0] - 4.4, LIFT[2] - 2.6, { expr: shock ? "shock" : "neutral", look: 1 });
    front(FR_W, LIFT[0] - 5.3, LIFT[2] - 1.8, { expr: shock ? "shock" : "neutral", look: 1 });
  }
  // de noite: o caminhão do alto-falante
  if (t > 34 && t < 47) {
    front(SOUND, TRUCK[0] - 1.9, TRUCK[2] - 0.6, { expr: "whistle", look: 1 });
    const u = soundOn(t);
    if (u > 0.01) out.fx.push({ key: `waves|${q((t * 0.9) % 1, 24)}|${q(u, 6)}`, cw: 512, ch: 512, draw: (pp) => fxWaves(pp, (t * 0.9) % 1), soft: true,
      x: TRUCK[0], y: 3.6, z: TRUCK[2] + 3.4, w: 6 * u, h: 6 * u });
  }
  // a barraca de rádio
  if (t > 40 && t < 48) front(RADIOMAN, RADIO[0] + 0.5, RADIO[2] + 1.0, { expr: "stern", look: -1 });
  // os binóculos: o brilho da lente
  const gl = glintAt(t);
  if (gl > 0.02) for (const dx of [-0.35, 0.35])
    out.fx.push({ key: `glint|${q(gl, 8)}`, cw: 256, ch: 256, draw: (pp) => fxGlow(pp, `rgba(235,245,255,${0.95 * Math.min(1, gl)})`), soft: true, x: GLINT[0] + dx, y: GLINT[1], z: GLINT[2], w: 1.4, h: 1.4 });
  // o exército de verdade cruzando a ponte em fila
  if (t > 55 && t < 64.5) for (let k = 0; k < 14; k++) {
    const z = crossZ(t) - k * 2.4, x = BRIDGE_X + (k % 2 ? 0.45 : -0.45);
    if (z < 40 || z > 100) continue;
    const w = MARCH[k % 3], ph = (t * 1.8 + k * 0.37) % 1;
    out.places.push(person(cam, w, x, 0.55, z, { side: true, mirror: false }, {}, { mode: "march", phase: ph, stride: 0.6, blink: 0 }));
  }
  // 2024: os veteranos, ao amanhecer, com a medalha
  if (t > 62) {
    const m = medalAt(t);
    VET.forEach((w, i) => {
      const x = VETS[0] + (i - 1) * 1.15, z = VETS[2] + (i === 1 ? 0.25 : 0);
      front(w, x, z, { expr: m > 0.5 ? (i === 1 ? "grin" : "relief") : "neutral", look: i === 0 ? 1 : i === 2 ? -1 : 0 });
      if (m > 0.02) out.fx.push({ key: `medal|${q(m, 6)}`, cw: 128, ch: 128, draw: (pp) => fxMedal(pp, m), x: x + 0.04, y: 1.12, z: z - 0.25, w: 0.3 * m, h: 0.3 * m });
    });
  }
};
