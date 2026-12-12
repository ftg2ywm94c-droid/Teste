// Vídeo 30: quem está em cena, pelo tempo. O carteiro (uniforme azul-marinho, quepe, alça de couro da bolsa, bigode),
// o carteiro velho (bigode branco), os dois vizinhos (moços na cena 7, velhos na 11), os visitantes de hoje e quem
// passa na janela (silhueta). Rosto sempre de frente; de costas só a nuca (§15).
// As mãos vão até objetos 3D (pedra, cesto, carrinho, papel) pelo raio da câmera até o plano do cartão (handPt).
import { Outfit, Expr, FrontOpts } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU, blob } from "./cast";
import type { Place } from "./cast";
import {
  N, A, B, C, D, V3, postman1, stone1, t1Of, postman2, postman6a, postman6b, postman6c, postman8, POSTMAN9, PILE, WALL_Z, lay9, sceneAt, smooth, clamp01,
  postman7, NEIGH, POSTMAN10, BAG10, ARCH, VISIT, OLD_NEIGH, OLD11, SEAT4, PAPER4, coverAt, passerX, OLD12, LAST_STONE, lastStoneAt, lerp3,
} from "./f30";

const o = (x: Outfit) => x;
const UNI = { jacket: "#22325a", pants: "#1c2640", boots: "#2a1d16", hat: "shako", cap: "#1d2944", buttons: "#d9b45a", collar: true, sash: "#7a4a26" };
const CARTEIRO: Who = { i: 3001, o: o({ ...UNI, moustache: "#3a2418", skin: "#e6be98" }), okey: "carteiro30" };
const VELHO: Who = { i: 3002, o: o({ ...UNI, jacket: "#2a3554", moustache: "#ece8e0", skin: "#e2b893" }), okey: "carteiro30v" };
const VIZ1: Who = { i: 3003, o: o({ jacket: "#8a3b2a", pants: "#3a2a22", boots: "#2a1d16", hat: "beret", cap: "#2b2622", moustache: "#2a1a12", skin: "#d9a882", collar: true }), okey: "viz30a" };
const VIZ2: Who = { i: 3004, o: o({ jacket: "#6b5a3a", pants: "#3b3328", boots: "#2a1d16", hat: "bonnet", cap: "#e8e0cc", dress: "#7a6a4a", apron: "#e8e2d2", skin: "#e8c4a0" }), okey: "viz30b" };
const VIZ1V: Who = { i: 3005, o: o({ ...VIZ1.o, moustache: "#e4e0d8", skin: "#d4a37e" }), okey: "viz30av" };
const VIZ2V: Who = { i: 3006, o: o({ ...VIZ2.o, cap: "#f2f0ea", skin: "#e2bc98" }), okey: "viz30bv" };
const TOUR: Who[] = [
  { i: 3010, o: o({ jacket: "#e8b23a", pants: "#3a3f52", boots: "#f0eee8", hat: "hair", hair: "#2a1d16", skin: "#f1d3b4" }), okey: "tur30a" },
  { i: 3011, o: o({ jacket: "#2f7fbf", pants: "#2b2d3a", boots: "#1d1b1e", hat: "cap", cap: "#c2456a", skin: "#8a5c3e" }), okey: "tur30b" },
  { i: 3012, o: o({ jacket: "#c2456a", pants: "#e8e4dc", boots: "#f0eee8", hat: "hair", hair: "#111014", skin: "#e9c9a8", long: true }), okey: "tur30c" },
  { i: 3013, o: o({ jacket: "#f0eee8", pants: "#2b3346", boots: "#1d1b1e", hat: "hair", hair: "#a87a4a", skin: "#f1d3b4" }), okey: "tur30d" },
  { i: 3014, o: o({ jacket: "#3a8a5a", pants: "#3a3f52", boots: "#f0eee8", hat: "hair", hair: "#3a2416", skin: "#b98a64", long: true }), okey: "tur30e" },
  { i: 3015, o: o({ jacket: "#e06a3a", pants: "#24262b", boots: "#1d1b1e", hat: "cap", cap: "#2b2d30", skin: "#f1d3b4" }), okey: "tur30f" },
  { i: 3016, o: o({ jacket: "#7a5ac2", pants: "#2b2d3a", boots: "#f0eee8", hat: "hair", hair: "#e8d8a8", skin: "#f1d3b4", long: true }), okey: "tur30g" },
  { i: 3017, o: o({ jacket: "#2b3346", pants: "#5a4a3a", boots: "#1d1b1e", hat: "hair", hair: "#111014", skin: "#6a4430" }), okey: "tur30h" },
];
const PASSER: Who = { i: 3020, o: o({ jacket: "#3a3430", pants: "#2a2622", boots: "#1a1614", hat: "beret", cap: "#2a2622", skin: "#c49a78" }), okey: "passa30" };

const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3, sc: number): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / (SU * sc)), Math.round(975 - ly / (SU * sc))];
};
const hands = (cam: CamInfo, x: number, y: number, z: number, a: V3, b: V3) => {
  const pa = handPt(cam, x, y, z, a, 1), pb = handPt(cam, x, y, z, b, 1);
  const ra = (a[0] - x) * cam.right.x + (a[2] - z) * cam.right.z, rb = (b[0] - x) * cam.right.x + (b[2] - z) * cam.right.z;
  return ra > rb ? { reachR: pa, reachL: pb } : { reachR: pb, reachL: pa };
};
/** as duas mãos de cada lado de um objeto em p (local), afastadas de ±w no eixo x local */
const holdLocal = (cam: CamInfo, F: (p: V3) => V3, at: V3, p: V3, w: number) => { const [x, y, z] = F(at); return hands(cam, x, y, z, F([p[0] - w, p[1], p[2]]), F([p[0] + w, p[1], p[2]])); };
const put = (out: Stage, pl: Place, F: (p: V3) => V3, at: V3, shadow = true) => { out.places.push(pl); if (shadow) { const [x, y, z] = F(at); blob(out, x, y, z); } };

export const ep30 = (cam: CamInfo, t: number, out: Stage) => {
  const sc = sceneAt(t), front = { side: false, mirror: false };
  const P = (who: Who, F: (p: V3) => V3, at: V3, fo: FrontOpts, shadow = true) => { const [x, y, z] = F(at); put(out, person(cam, who, x, y, z, front, fo, {}, 1), F, at, shadow); };

  if (sc === 1 || sc === 5) {
    const tt = t1Of(t), s = postman1(tt);
    const ex: Expr = tt < N.pedra ? "whistle" : tt < 1.75 ? "shock" : tt < N.castelo ? "dazed" : "grin";
    const hold = tt > 2.05, trip = tt >= N.pedra && tt < 1.55;
    const flail = trip ? { reachR: [545 + 25 * Math.sin(tt * 30), 470] as [number, number], reachL: [45, 610 + 25 * Math.sin(tt * 30 + 1)] as [number, number] } : {};
    const sp = stone1(tt).p;
    const [x, y, z] = A(s.p);
    P(CARTEIRO, A, s.p, { mode: s.mode, phase: s.phase, tilt: s.tilt, expr: ex, blink: lidAt(t, CARTEIRO.i), look: tt > 1.55 && tt < 2.1 ? 1 : 0,
      ...(hold ? hands(cam, x, y, z, A([sp[0] - 0.09, sp[1] + 0.02, sp[2]]), A([sp[0] + 0.09, sp[1] + 0.02, sp[2]])) : flail) });
    return;
  }
  if (sc === 2) { const p = postman2(t); P(CARTEIRO, A, p, { mode: "stroll", phase: t * 1.55, expr: "whistle", blink: lidAt(t, CARTEIRO.i) }); return; }
  if (sc === 3) { P(CARTEIRO, B, [0.0, 0, 3.2], { mode: "stand", expr: "relief_open", blink: lidAt(t, CARTEIRO.i), look: -1 }); return; }
  if (sc === 4) {
    // de costas, sentado à mesa: a mão direita desenha no papel; quando alguém passa na janela, as duas mãos cobrem o papel
    const k = coverAt(t), dr: V3 = [PAPER4[0] + 0.08 + 0.05 * Math.sin(t * 7) * (1 - k), PAPER4[1], PAPER4[2] + 0.03 * Math.cos(t * 5) * (1 - k)];
    const l: V3 = lerp3([PAPER4[0] - 0.2, PAPER4[1], PAPER4[2] + 0.12], [PAPER4[0] - 0.08, PAPER4[1], PAPER4[2]], k), r: V3 = lerp3(dr, [PAPER4[0] + 0.08, PAPER4[1], PAPER4[2]], k);
    const [x, y, z] = C(SEAT4);
    P(CARTEIRO, C, SEAT4, { mode: "sit", seatH: Math.round(0.47 / SU), back: true, expr: "neutral", ...hands(cam, x, y, z, C(l), C(r)) }, false);
    // quem passa lá fora, atrás da janela (silhueta escura recortada pela luz)
    if (t > 10.9 && t < 12.4) P(PASSER, C, [passerX(t), 0, -3.4], { mode: "stroll", phase: t * 1.6, expr: "neutral" }, false);
    return;
  }
  if (sc === 6) {
    if (t < 21.95) {
      // a pedra na mão; no "bolso" as mãos vão para o lado direito do quadril
      const p = postman6a(t), k = smooth((t - 21.35) / 0.45), sp: V3 = lerp3([p[0] + 0.05, 1.0, p[2] + 0.3], [p[0] + 0.33, 0.78, p[2] + 0.12], k);
      P(CARTEIRO, A, p, { mode: "stroll", phase: t * 1.55, expr: "grin", blink: lidAt(t, CARTEIRO.i), ...holdLocal(cam, A, p, sp, 0.08 * (1 - k) + 0.02) });
    } else if (t < 23.3) {
      const p = postman6b(t); P(CARTEIRO, A, p, { mode: "stroll", phase: t * 1.4, back: true, expr: "neutral", tilt: 0.04 });
    } else {
      const p = postman6c(t), hl: V3 = [p[0] - 0.27, 0.72, p[2] + 0.42], hr: V3 = [p[0] + 0.27, 0.72, p[2] + 0.42];
      const [x, y, z] = A(p);
      P(CARTEIRO, A, p, { mode: "stroll", phase: t * 1.3, expr: "stern", blink: lidAt(t, CARTEIRO.i), tilt: 0.05, ...hands(cam, x, y, z, A(hl), A(hr)) });
    }
    return;
  }
  if (sc === 7) {
    // os vizinhos riem e apontam (para o lado do carteiro, à esquerda da tela); ele no fundo carrega uma pedra grande
    const pts: [Who, V3, number][] = [[VIZ1, NEIGH[0], 0], [VIZ2, NEIGH[1], 1]];
    for (const [w, p, k] of pts) { const shake = 0.02 * Math.sin(t * 14 + k * 2);
      P(w, B, [p[0], p[1], p[2]], { mode: "stand", expr: "laugh", blink: lidAt(t, w.i), tilt: shake, ...(k === 0 ? { reachL: [40, 470 + 20 * Math.sin(t * 6)] as [number, number] } : { reachR: [560, 600] as [number, number] }) }); }
    const p = postman7(t), sp: V3 = [p[0], 0.85, p[2] + 0.25];
    P(CARTEIRO, B, p, { mode: "stand", expr: "stern", blink: lidAt(t, CARTEIRO.i), tilt: 0.06, ...holdLocal(cam, B, p, sp, 0.12) });
    return;
  }
  if (sc === 8) { const p = postman8(t); P(CARTEIRO, A, p, { mode: "stroll", phase: t * 1.05, expr: "stern", blink: lidAt(t, CARTEIRO.i), tilt: 0.1 }); return; }
  if (sc === 9) {
    const { u } = lay9(t), top = wallTop9(t), dst: V3 = [POSTMAN9[0] + 0.62, top + 0.1, WALL_Z + 0.05];
    const k = smooth((u - 0.3) / 0.45), hp: V3 = u < 0.3 ? [PILE[0], PILE[1] + 0.05, PILE[2]] : [PILE[0] + (dst[0] - PILE[0]) * k, PILE[1] + 0.05 + (dst[1] - PILE[1]) * k + 0.25 * Math.sin(Math.PI * k), PILE[2] + (dst[2] - PILE[2]) * k];
    P(CARTEIRO, B, POSTMAN9, { mode: "stand", expr: "stern", blink: lidAt(t, CARTEIRO.i + 3), tilt: u < 0.3 ? 0.12 * Math.sin(Math.PI * u / 0.3) : 0, ...holdLocal(cam, B, POSTMAN9, hp, 0.1) });
    return;
  }
  if (sc === 10) {
    if (t < 39.1) { const open = smooth((t - 36.4) / 0.4); const [x, y, z] = B(POSTMAN10);
      P(CARTEIRO, B, POSTMAN10, { mode: "stand", expr: t < 36.7 ? "neutral" : "relief_open", blink: lidAt(t, CARTEIRO.i), look: 1, ...hands(cam, x, y, z, B([BAG10[0] - 0.05, BAG10[1] + 0.12 * open, BAG10[2]]), B([BAG10[0] + 0.12, BAG10[1] + 0.04, BAG10[2]])) }); }
    else if (t < 42.7) P(CARTEIRO, B, [5.0, 0, 3.0], { mode: "stand", expr: "relief_open", blink: lidAt(t, CARTEIRO.i), look: -1 });
    else P(CARTEIRO, B, [ARCH[0] + 1.75, 0, ARCH[2] - 0.2], { mode: "stand", expr: "grin", blink: lidAt(t, CARTEIRO.i), look: -1 });
    return;
  }
  if (sc === 11) {
    if (t < N.hoje) { P(VELHO, B, OLD11, { mode: "stand", expr: "relief", blink: lidAt(t, VELHO.i), look: 0 }); return; }
    if (t < 52.98) { for (const [x, z, k] of VISIT) P(TOUR[k], B, [x, 0, z], { mode: k % 3 === 0 ? "stroll" : "stand", phase: t * 1.4 + k, expr: k % 2 ? "grin" : "shock", blink: lidAt(t, TOUR[k].i), look: k % 2 ? 1 : -1, ...(k === 2 || k === 5 ? { reachR: [520, 420] as [number, number] } : {}) }); return; }
    if (t < 54.28) { P(VIZ1V, B, OLD_NEIGH[0], { mode: "stand", expr: "shock", blink: false, look: -1 }); P(VIZ2V, B, OLD_NEIGH[1], { mode: "stand", expr: "shock", blink: false, look: -1 }); return; }
    P(VELHO, B, OLD11, { mode: "stand", expr: t < N.naoDeixaram ? "relief" : "nervous", blink: lidAt(t, VELHO.i), look: 0 });
    return;
  }
  // 12: o túmulo. As mãos levam a última pedra até o topo
  const k = lastStoneAt(t), sp = lastStone12(t), [x, y, z] = D(OLD12);
  P(VELHO, D, OLD12, { mode: "stand", expr: k < 1 ? "stern" : "relief", blink: lidAt(t, VELHO.i), ...(k < 1 || t < 59.6 ? hands(cam, x, y, z, D([sp[0] - 0.1, sp[1], sp[2] + 0.05]), D([sp[0] + 0.1, sp[1], sp[2] + 0.05])) : {}) });
  void clamp01; void LAST_STONE;
};

/** altura do topo do muro em construção (cena 9) */
export const wallTop9 = (t: number) => 0.55 + 0.045 * Math.min(8, lay9(t).n);
export const handStone9 = (t: number): V3 => {
  const { u } = lay9(t), top = wallTop9(t), dst: V3 = [POSTMAN9[0] + 0.62, top + 0.1, WALL_Z + 0.05];
  const k = smooth((u - 0.3) / 0.45);
  if (u < 0.3) return [PILE[0], PILE[1] + 0.05 * smooth(u / 0.3), PILE[2]];
  return [PILE[0] + (dst[0] - PILE[0]) * k, PILE[1] + 0.05 + (dst[1] - PILE[1]) * k + 0.25 * Math.sin(Math.PI * k), PILE[2] + (dst[2] - PILE[2]) * k];
};
/** a última pedra do túmulo: da mão dele (no peito) até o topo, com um arco */
export const lastStone12 = (t: number): V3 => { const k = lastStoneAt(t), from: V3 = [OLD12[0] - 0.1, 1.05, OLD12[2] + 0.2];
  const p = lerp3(from, LAST_STONE, k); return [p[0], p[1] + 0.2 * Math.sin(Math.PI * k), p[2]]; };
