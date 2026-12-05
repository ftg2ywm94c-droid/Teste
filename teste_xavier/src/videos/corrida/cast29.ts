// Vídeo 29: quem está em cena, pelo tempo do vídeo. Você (no banco de trás, à direita; depois em pé no posto, com o celular),
// o motorista (boné, mãos no volante) e dois convidados no portão da festa. O motorista do carro prata nunca aparece.
// As mãos vão até objetos 3D (volante, celular) pelo raio da câmera até o plano do cartão (handPt, como nos vídeos 26/27).
import { Outfit, Expr } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import { E, V3, WHEEL, SEAT_D, SEAT_P, PHONE_IN, PHONE_OUT, YOU_OUT, lookBackAt, driverTalkAt, toWorld, roadSide, CURB_R, WALK, buzzAt, TN } from "./f29";
import type { Place } from "./cast";
/** storyboard: o motorista nunca com o rosto claro: o cartão inteiro em sombra azul-escura, com um fio de luz azul na borda */
const shadowed = <T extends Place>(pl: T): T => ({ ...pl, key: pl.key + "|sil", draw: (p) => { pl.draw(p); const g = p.g; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = "source-atop";
  const W = g.canvas.width, H = g.canvas.height, gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, "rgba(120,160,255,0.7)"); gr.addColorStop(0.09, "rgba(18,21,36,0.86)"); gr.addColorStop(1, "rgba(14,16,28,0.9)");
  g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore(); } });
const T_OUT_N = 50.3, T_STAND_N = 50.95;   // tempo novo: sai do carro em "Desce", em pé na calçada do posto

const o = (x: Outfit) => x;
const YOU_W: Who = { i: 2901, o: o({ jacket: "#2b3346", pants: "#1f2229", boots: "#e8e6e0", hat: "hair", hair: "#2a1d16", skin: "#e9c9a8", collar: true, long: true }), okey: "voce29" };
const DRV_W: Who = { i: 2902, o: o({ jacket: "#2b2d30", pants: "#24262b", boots: "#1d1b1e", hat: "cap", cap: "#1b1c20", skin: "#b98a64", collar: true }), okey: "motorista29" };
const G1: Who = { i: 2903, o: o({ jacket: "#c2456a", pants: "#2b2d3a", boots: "#f0eee8", hat: "hair", hair: "#3a2416", skin: "#f1d3b4" }), okey: "festa29a" };
const G2: Who = { i: 2904, o: o({ jacket: "#e8b23a", pants: "#3a3f52", boots: "#1d1b1e", hat: "hair", hair: "#111014", skin: "#8a5c3e" }), okey: "festa29b" };
export const CAST29 = (): Who[] => [YOU_W, DRV_W, G1, G2];

/** ponto 3D -> ponto no canvas do cartão em (x, y, z), pelo raio da câmera */
const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3, sc: number): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / (SU * sc)), Math.round(975 - ly / (SU * sc))];
};
/** duas mãos em dois pontos do mundo, cada uma do lado certo do desenho */
const hands = (cam: CamInfo, x: number, y: number, z: number, a: V3, b: V3, sc: number) => {
  const pa = handPt(cam, x, y, z, a, sc), pb = handPt(cam, x, y, z, b, sc);
  const ra = (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z, rb = (b[0] - x) * cam.right.x + (b[2] - z) * cam.right.z;
  return ra > rb ? { reachR: pa, reachL: pb } : { reachR: pb, reachL: pa };
};
/** visto por trás? (a câmera atrás do ponto, no sentido +z do carro) */
const behind = (cam: CamInfo, p: V3, t: number) => { const q = toWorld([p[0], p[1], p[2] + 1], t), w = toWorld(p, t);
  const fx = q[0] - w[0], fz = q[2] - w[2], dx = cam.pos.x - w[0], dz = cam.pos.z - w[2], along = dx * fx + dz * fz, side = Math.abs(dx * fz - dz * fx);
  return along > 0.3 && along > 0.8 * side; };

/** altura do assento acima do chão do carro (m) e a escala do cartão dentro do carro (cabeça de ~0,53 m) */
const SEAT_H = 0.22, SEAT_HB = 0.25, SC = 0.72;

export const ep29 = (cam: CamInfo, t: number, out: Stage) => {
  // ---- o motorista ----
  { const [x, y, z] = toWorld(SEAT_D, t);
    const ex: Expr = t < E.retrovisor ? "neutral" : t < E.acelera ? "stern" : t < E.destrava ? "stern" : t < E.placa ? "neutral" : "stern";
    const wl = toWorld([WHEEL[0] - 0.15, WHEEL[1] + 0.08, WHEEL[2] + 0.03], t), wr = toWorld([WHEEL[0] + 0.15, WHEEL[1] + 0.08, WHEEL[2] + 0.03], t);
    const talk = driverTalkAt(t) ? 0.35 + 0.35 * Math.abs(Math.sin(t * 17)) : 0;
    out.places.push(shadowed(person(cam, DRV_W, x, y, z, { side: false, mirror: false },
      { mode: "sit", seatH: Math.round(SEAT_H / (SU * SC)), expr: ex, blink: lidAt(t, DRV_W.i), back: behind(cam, SEAT_D, t), talk, ...hands(cam, x, y, z, wl, wr, SC) }, {}, SC))); }
  // ---- você ----
  if (TN < T_OUT_N) {
    const [x, y, z] = toWorld(SEAT_P, t), b = buzzAt(t);
    const ex: Expr = t < E.entao ? "neutral" : t < E.travas ? "nervous" : t < E.retrovisor ? "shock" : t < E.destrava ? "nervous" : "relief";
    const pa = toWorld([PHONE_IN[0] - 0.04 + b, PHONE_IN[1] - 0.03, PHONE_IN[2]], t), pb = toWorld([PHONE_IN[0] + 0.04 + b, PHONE_IN[1] - 0.03, PHONE_IN[2]], t);
    out.places.push(person(cam, YOU_W, x, y, z, { side: false, mirror: false },
      { mode: "sit", seatH: Math.round(SEAT_HB / (SU * SC)), expr: ex, blink: lidAt(t, YOU_W.i), look: lookBackAt(t) ? 1 : 0, back: behind(cam, SEAT_P, t), ...hands(cam, x, y, z, pa, pb, SC) }, {}, SC));
  } else {
    // storyboard cenas 10 a 12: desce pela porta aberta (pés na calçada), respira de olhos fechados, olha o celular, congela para o outro lado da rua
    const k = Math.min(1, (TN - T_OUT_N) / (T_STAND_N - T_OUT_N)), from: V3 = [1.05, 0, 1.22];
    const P: V3 = [from[0] + (YOU_OUT[0] - from[0]) * k, 0, from[2] + (YOU_OUT[2] - from[2]) * k];
    const [x, y, z] = toWorld(P, t), b = buzzAt(t), walking = k < 1;
    const ex: Expr = TN < 52.15 ? "relief" : TN < 54.3 ? "nervous" : "shock";
    const pa = toWorld([PHONE_OUT[0] - 0.04 + b, PHONE_OUT[1] - 0.03, PHONE_OUT[2]], t), pb = toWorld([PHONE_OUT[0] + 0.04 + b, PHONE_OUT[1] - 0.03, PHONE_OUT[2]], t);
    out.places.push(person(cam, YOU_W, x, y, z, { side: false, mirror: false },
      walking ? { mode: "stroll", phase: k * 1.6, expr: "nervous", blink: lidAt(t, YOU_W.i + 7), back: behind(cam, P, t) }
        : { mode: "stand", expr: ex, blink: lidAt(t, YOU_W.i + 7), look: TN > 54.3 ? -1 : 0, back: behind(cam, YOU_OUT, t), ...hands(cam, x, y, z, pa, pb, 1) }, {}, 1));
    blob(out, x, y, z);   // sombra de contato: ninguém flutua no chão do posto
  }
  // ---- os convidados no portão da festa (só no começo) ----
  if (t < 12) for (const [w, s, d, look] of [[G1, -12.5, CURB_R + WALK - 0.4, 1], [G2, -13.4, CURB_R + WALK - 0.2, -1]] as [Who, number, number, number][]) {
    const [x, y, z] = roadSide(s, d);
    out.places.push(person(cam, w, x, y, z, { side: false, mirror: false }, { mode: "stand", expr: "grin", blink: lidAt(t, w.i), look, wave: w === G1 && t > E.janela && t < 8.4 ? 0.6 + 0.4 * Math.sin(t * 9) : undefined }, {}, 1));
    blob(out, x, y, z);
  }
};
