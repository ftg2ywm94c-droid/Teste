// Espinho · A ESQUINA: rua, calçadas, Secretaria de Trânsito (verde-água), prédios, arranha-céus, poste de PARE, semáforo, árvores,
// cones e barreira. Tudo desenhado em código com o Builder do kit (uma malha por material). Metros; câmera olhando para −z.
import * as THREE from "three";
import { Builder } from "../../kit/builder";
import { worldMat } from "../../kit/light";
import { CURB_H, ROAD_X, ROAD_C, type Shot } from "./layout";
import * as T from "./paint2d";

type V = [number, number, number];
const M = (c: string, shine = 0) => worldMat(c, { shine });
/** material de placa: textura com brilho próprio (as placas do estilo são levemente emissivas) e recorte por alfa */
export const signMat = (map: THREE.Texture, e = 0.35, side: THREE.Side = THREE.FrontSide) =>
  new THREE.MeshStandardMaterial({ map, emissiveMap: map, emissive: new THREE.Color("#ffffff"), emissiveIntensity: e, roughness: 0.45, metalness: 0.05, transparent: false, alphaTest: 0.4, side });
const plane = (w: number, h: number, m: THREE.Material, p: V, r: V = [0, 0, 0]) => { const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); me.position.set(...p); me.rotation.set(...r); me.receiveShadow = true; return me; };
const rep = (t: THREE.Texture, a: number, b: number) => { const q = t.clone(); q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(a, b); q.needsUpdate = true; return q; };

/** chão: asfalto, calçadas com placas de concreto, meio-fio claro, faixas de pedestre */
function ground(g: THREE.Group, off: { dx: number; dz: number }) {
  const asf = T.asphaltTex(), slab = T.slabTex();
  const road = plane(400, 400, worldMat("#ffffff", { map: rep(asf, 40, 40) }), [0, 0, -100], [-Math.PI / 2, 0, 0]); g.add(road);
  const B = new Builder(), curb = M("#c9c7c4"), roadA: [number, number] = [-41 + off.dz, -32 + off.dz];
  // quarteirões de calçada: [x0, x1, z0, z1]
  const blocks: [number, number, number, number][] = [
    [-60, -ROAD_X, ROAD_C[1], 30], [-60, -ROAD_X, roadA[1], ROAD_C[0]], [ROAD_X, 60, roadA[1], 30],
    [-60, -ROAD_X, -120, roadA[0]], [ROAD_X, 60, -120, roadA[0]]];
  for (const [x0, x1, z0, z1] of blocks) {
    const w = x1 - x0, d = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    B.box(w, CURB_H, d, curb, cx, CURB_H / 2, cz, 0.04);
    g.add(plane(w - 0.3, d - 0.3, worldMat("#ffffff", { map: rep(slab, (w - 0.3) / 1.55, (d - 0.3) / 1.55) }), [cx, CURB_H + 0.002, cz], [-Math.PI / 2, 0, 0]));
  }
  // faixas de pedestre (5 mm acima do asfalto)
  const zebra = M("#f2f1ee"), stripe = (x: number, z: number, w: number, d: number) => B.box(w, 0.01, d, zebra, x, 0.005, z, 0);
  for (let i = 0; i < 9; i++) stripe(-3.8 + i * 0.95, roadA[1] + 1.6, 0.5, 2.6);              // atravessando a rua B antes da rua A
  for (let i = 0; i < 6; i++) stripe(-6.4, ROAD_C[0] + 0.9 + i * 1.25, 2.6, 0.55);           // atravessando a rua C
  for (let i = 0; i < 9; i++) stripe(6.4, roadA[0] + 1.2 + i * 0.95, 2.6, 0.5);              // do outro lado da rua A
  // faixa central tracejada amarela e linha de retenção branca
  for (let z = 30; z > -120; z -= 6) if (z > roadA[1] + 4 || z < roadA[0]) B.box(0.14, 0.01, 3, M("#e7c23a"), 0, 0.005, z, 0);
  B.box(4.4, 0.01, 0.4, zebra, 2.3, 0.005, roadA[1] + 3.6, 0);
  g.add(B.done());
}

/** SECRETARIA DE TRÂNSITO: corpo verde-água, pilastras marrons, faixas brancas por andar, friso com letreiro, cornija larga,
 *  janelas com cortina (uma com bandeira), portas de vidro, placar "DIAS SEM ACIDENTE" com sacada, janelas na lateral esquerda */
function secretaria(g: THREE.Group, x0: number, zf: number) {
  const W = 21.6, D = 16, FL = 3.7, NF = 3, HF = 1.3, H = NF * FL + HF, cx = x0 + W / 2, zc = zf - D / 2;
  const B = new Builder(), teal = worldMat("#17b9a6", { shine: 0.15 }), tealSide = worldMat("#1fa8a0", { shine: 0.1 }), brown = M("#6e4b3c"), white = M("#f2efe8", 0.1), reboco = M("#ece6da");
  B.box(W, H, D, teal, cx, H / 2, zc, 0.05);
  // lateral esquerda um pouco mais clara/azulada (pintura com brilho diferente)
  B.box(0.06, H - 0.2, D - 0.2, tealSide, x0 - 0.02, H / 2, zc, 0);
  // base de pedra escura
  B.box(W + 0.2, 0.7, D + 0.2, M("#4a4c55"), cx, 0.35, zc, 0.03);
  // pilastras marrons salientes na frente (7) e faixas brancas de andar
  const nP = 7; for (let i = 0; i < nP; i++) { const px = x0 + 0.35 + (i * (W - 0.7)) / (nP - 1); B.box(0.55, NF * FL, 0.3, brown, px, (NF * FL) / 2, zf + 0.12, 0.03); }
  for (let f = 1; f <= NF; f++) B.box(W + 0.15, 0.32, 0.4, white, cx, f * FL - 0.1, zf + 0.15, 0.03);
  for (let f = 1; f <= NF; f++) B.box(0.4, 0.32, D + 0.15, white, x0 - 0.12, f * FL - 0.1, zc, 0.03);
  // friso (reboco) + cornija larga
  B.box(W + 0.3, HF, D + 0.3, reboco, cx, NF * FL + HF / 2, zc, 0.03);
  B.box(W + 1.2, 0.35, D + 1.2, white, cx, H + 0.15, zc, 0.06);
  B.box(W + 0.7, 0.2, D + 0.7, white, cx, NF * FL + 0.1, zc, 0.03);
  g.add(B.done());
  // letreiro do friso
  g.add(plane(W - 1.0, 0.9, worldMat("#ffffff", { map: T.friezeTex("SECRETARIA DE TRÂNSITO DE BATIDÓPOLIS") }), [cx, NF * FL + HF / 2, zf + 0.16]));
  // janelas: 2 por vão entre pilastras, andares 2 e 3; no térreo, portas no centro e janelas
  const win = worldMat("#ffffff", { shine: 0.6, map: T.windowTex() }), flag = worldMat("#ffffff", { shine: 0.6, map: T.windowTex(true) }), frame = M("#f7f5f0");
  const F = new Builder(); const bays = nP - 1, bw = (W - 0.7) / bays;
  for (let f = 0; f < NF; f++) for (let b = 0; b < bays; b++) {
    const bx = x0 + 0.35 + bw * (b + 0.5);
    if (f === 0 && (b === 2 || b === 3)) continue;
    for (const s of [-1, 1]) { const wx = bx + s * bw * 0.22, wy = f * FL + 1.85, isFlag = f === 2 && b === 1 && s < 0;
      g.add(plane(1.05, 1.6, isFlag ? flag : win, [wx, wy, zf + 0.02]));
      F.box(1.25, 0.14, 0.22, frame, wx, wy - 0.86, zf + 0.08, 0.02); F.box(1.2, 0.08, 0.1, frame, wx, wy + 0.84, zf + 0.04, 0.01); }
  }
  // portas de vidro + marquise
  const door = worldMat("#ffffff", { shine: 0.7, map: T.doorTex() }), dx = x0 + 0.35 + bw * 3;
  g.add(plane(3.4, 2.6, door, [dx, 2.0, zf + 0.02])); F.box(4.6, 0.18, 1.3, M("#e9e5dc"), dx, 3.45, zf + 0.6, 0.03);
  // placar com sacada (2º andar, à direita do centro)
  const px = x0 + 0.35 + bw * 4.0, py = FL + 1.95;
  F.box(3.0, 2.0, 0.35, M("#1f6e45"), px, py, zf + 0.35, 0.04);
  g.add(plane(2.7, 1.68, signMat(T.scoreTex("00"), 0.25), [px, py, zf + 0.535]));
  F.box(3.6, 0.15, 1.0, M("#e8e4dc"), px, FL + 0.55, zf + 0.5, 0.02);
  for (let i = 0; i < 9; i++) F.cyl(0.025, 0.8, M("#2f3a40", 0.4), px - 1.7 + i * 0.425, FL + 1.0, zf + 0.95);
  F.box(3.6, 0.05, 0.05, M("#2f3a40", 0.4), px, FL + 1.4, zf + 0.95, 0);
  // janelas da lateral esquerda
  for (let f = 0; f < NF; f++) for (let k = 0; k < 4; k++) g.add(plane(1.05, 1.6, win, [x0 - 0.06, f * FL + 1.85, zf - 2.2 - k * 3.6], [0, -Math.PI / 2, 0]));
  // mastro com bandeira na cobertura
  F.cyl(0.04, 4, M("#d8dadf", 0.6), x0 + 2.5, H + 2.2, zf - 1.5);
  g.add(F.done());
}

/** prédio com fachada pintada em textura (frente + lateral esquerda) */
function predio(g: THREE.Group, x0: number, x1: number, zf: number, h: number, d: number, tex: THREE.Texture, side: THREE.Texture, wall: string, cornice?: string) {
  const w = x1 - x0, cx = (x0 + x1) / 2;
  const me = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [worldMat(wall), worldMat("#ffffff", { map: side }), worldMat(wall), worldMat(wall), worldMat("#ffffff", { map: tex }), worldMat(wall)]);
  me.position.set(cx, h / 2, zf - d / 2); me.castShadow = me.receiveShadow = true; g.add(me);
  if (cornice) { const B = new Builder(); B.box(w + 0.8, 0.5, d + 0.8, M(cornice), cx, h + 0.2, zf - d / 2, 0.05); g.add(B.done()); }
}

/** arranha-céus do fundo (névoa azul pela distância) */
function torres(g: THREE.Group) {
  const L: [number, number, number, number, number, string, boolean?][] = [
    [-10, -152, 22, 22, 80, "#c9cdd6"], [68, -234, 16, 16, 66, "#b9c2d4", true], [99, -217, 16, 16, 80, "#d2d4d8"], [140, -280, 18, 14, 95, "#bfc8d6"],
    [30, -280, 20, 18, 110, "#cdd3dc"], [190, -320, 16, 16, 120, "#c4cad4"], [-30, -330, 22, 20, 100, "#9fb3cf"], [240, -360, 20, 20, 130, "#c9ced6"]];
  for (const [x, z, w, d, h, c, pyr] of L) {
    const t = T.towerTex({ wall: c, glass: "#7d93b8", rows: Math.round(h / 3.4), cols: 6 });
    const m = worldMat("#ffffff", { map: t, shine: 0.3 }), me = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); me.position.set(x, h / 2, z); g.add(me);
    if (pyr) { const p = new THREE.Mesh(new THREE.ConeGeometry(w * 0.72, 16, 4), worldMat("#3c5fb0", { shine: 0.4 })); p.rotation.y = Math.PI / 4; p.position.set(x, h + 8, z); g.add(p); }
  }
}

/** árvore: tronco + 4-5 copas de bolas verdes com variação */
function arvore(B: Builder, x: number, z: number, s = 1, y0 = CURB_H) {
  const trunk = M("#6b4a34"), leaf = [M("#4f9a3a"), M("#62ad44"), M("#3f8a36")];
  B.cyl(0.13 * s, 2.6 * s, trunk, x, y0 + 1.3 * s, z, [0, 0, 0], 8, 0.09 * s);
  const P: V[] = [[0, 3.1, 0], [0.7, 2.8, 0.2], [-0.6, 2.9, -0.2], [0.2, 3.6, -0.3], [-0.2, 2.7, 0.6]];
  P.forEach((p, i) => B.ball((0.95 - 0.1 * (i % 3)) * s, leaf[i % 3], x + p[0] * s, y0 + p[1] * s, z + p[2] * s, [1, 0.82, 1]));
}

/** poste de PARE do agente: 2-3 octógonos, TODOS OS SENTIDOS, POR FAVOR (amarelo, escrito à mão) */
function postePare(g: THREE.Group, x: number, z: number, yaw: number, extra: boolean) {
  const P = new THREE.Group(); P.position.set(x, CURB_H, z); P.rotation.y = yaw; g.add(P);
  const B = new Builder(), metal = worldMat("#c7cbd2", { shine: 0.7 });
  B.cyl(0.045, 4.45, metal, 0, 2.225, 0); B.ball(0.06, metal, 0, 4.47, 0); B.cyl(0.18, 0.04, M("#8d9096"), 0, 0.02, 0);
  P.add(B.done());
  const pare = signMat(T.pareTex("PARE"), 0.35), back = signMat(T.pareBackTex(), 0.05);
  const oct = (y: number, r = 0.4, dz = 0.06, rz = 0, ry = 0, m = pare) => { const me = plane(2 * r, 2 * r, m, [0, y, dz], [0, ry, rz]); me.castShadow = true; P.add(me); };
  oct(3.55); oct(2.2);
  if (extra) { oct(2.95, 0.4, -0.04, 0, 0, back); const t = plane(0.8, 0.8, pare, [0.62, 3.9, 0.1], [0, 0, -0.18]); t.castShadow = true; P.add(t); }
  P.add(plane(0.72, 0.17, signMat(T.plaqueTex(["TODOS OS SENTIDOS"], { bg: "#c8202a", fg: "#ffffff", border: "#ffffff", w: 512, h: 120, px: 54 }), 0.3), [0, 1.66, 0.06]));
  const pf = plane(0.95, 0.46, signMat(T.plaqueTex(["POR FAVOR"], { bg: "#f2d690", fg: "#c4161c", w: 512, h: 248, px: 96, font: "italic 900 96px Georgia, serif", jitter: true }), 0.25), [0, 1.25, 0.07]);
  pf.castShadow = true; P.add(pf);
  // placa PARE caída no chão (piada)
  if (!extra) { const fall = plane(0.7, 0.7, pare, [0.1, 0.012, 0.9], [-Math.PI / 2, 0, 0.5]); P.add(fall); }
}

/** semáforo com braço sobre a rua (poste na calçada da direita) e poste de luz */
function semaforo(g: THREE.Group, x: number, z: number, arm: number) {
  const B = new Builder(), metal = worldMat("#4b5560", { shine: 0.5 }), head = M("#2a2d33", 0.3);
  B.cyl(0.13, 6.6, metal, x, CURB_H + 3.3, z, [0, 0, 0], 12, 0.1); B.cyl(0.07, arm, metal, x - arm / 2, 6.3, z, [0, 0, Math.PI / 2]);
  for (const k of [0.45, 0.85]) { const hx = x - arm * k; B.box(0.38, 1.1, 0.32, head, hx, 5.6, z + 0.05, 0.04); B.box(0.5, 1.25, 0.04, head, hx, 5.6, z - 0.13, 0.01);
    B.ball(0.11, worldMat("#3a1010"), hx, 5.95, z + 0.22); B.ball(0.11, worldMat("#3a2a10"), hx, 5.6, z + 0.22); B.ball(0.11, worldMat("#40ff80", { emissive: "#40ff80", e: 2.2 }), hx, 5.25, z + 0.22); }
  B.box(0.38, 1.1, 0.32, head, x - 0.3, 3.2, z + 0.1, 0.04); B.ball(0.11, worldMat("#40ff80", { emissive: "#40ff80", e: 2.2 }), x - 0.3, 2.85, z + 0.27);
  g.add(B.done());
  g.add(plane(1.6, 0.3, signMat(T.streetTex("AV. DO CINTO"), 0.3), [x - arm * 0.65, 6.65, z + 0.02]));
}
function posteLuz(B: Builder, x: number, z: number, dir = -1) {
  const metal = worldMat("#8a9099", { shine: 0.5 });
  B.cyl(0.09, 7.5, metal, x, CURB_H + 3.75, z, [0, 0, 0], 10, 0.06); B.cyl(0.05, 2.2, metal, x + dir * 1.0, 7.6, z, [0, 0, Math.PI / 2 - 0.15]);
  B.box(0.7, 0.14, 0.32, M("#d8dbe0", 0.5), x + dir * 2.1, 7.45, z, 0.03);
}

/** cone de trânsito (de pé ou caído) */
function cone(B: Builder, x: number, z: number, lying = 0, y0 = CURB_H) {
  const o = M("#f0641e", 0.3), w = M("#f6f4f0");
  // deitado: o eixo do cone fica na horizontal, apoiado na borda da base (centro a 0,13 m do chão)
  B.at([x, y0 + (lying ? 0.13 : 0.3), z], lying ? [0, lying, Math.PI / 2 - 0.12] : [0, 0, 0], 1, () => {
    B.box(0.3, 0.025, 0.3, o, 0, -0.285, 0, 0.008);
    B.cyl(0.13, 0.54, o, 0, 0, 0, [0, 0, 0], 16, 0.025); B.cyl(0.1, 0.09, w, 0, 0.04, 0, [0, 0, 0], 16, 0.08);
  });
}
/** barreira da blitz com placa BLITZ DO CINTO */
function blitz(g: THREE.Group, x: number, z: number) {
  const B = new Builder(), leg = M("#e8e8ea", 0.3), strip = worldMat("#ffffff", { map: T.barrierTex() });
  for (const s of [-1, 1]) B.box(0.08, 1.05, 0.5, leg, x + s * 1.3, 0.52, z, 0.02);
  for (const y of [0.62, 0.92]) g.add(plane(2.7, 0.22, strip, [x, y, z + 0.03]));
  B.cyl(0.035, 2.4, leg, x - 1.1, 1.2, z); g.add(B.done());
  g.add(plane(1.9, 1.1, signMat(T.plaqueTex(["BLITZ DO CINTO", "SECRETARIA DE TRÂNSITO"], { w: 640, h: 360, bg: "#f4f4f6", fg: "#1c2a6a", border: "#1c2a6a", px: 64 }), 0.3), [x + 0.3, 1.75, z + 0.05]));
}

export function buildCity(shot: Shot) {
  const g = new THREE.Group(), off = { dx: shot.secX - 14, dz: shot.secZ + 43.5 };
  ground(g, off);
  secretaria(g, 14 + off.dx, -43.5 + off.dz);
  predio(g, 44 + off.dx, 70 + off.dx, -70 + off.dz, 30.6, 20, T.facadeTex({ floors: 9, cols: 8, wall: "#c9ad9e", trim: "#ead9cc", arch: true, seed: 3 }), T.facadeTex({ floors: 9, cols: 6, wall: "#b79c8e", trim: "#dcc8ba", arch: true, seed: 4 }), "#c3a698", "#e6d6c8");
  predio(g, -4 + off.dx, 12.5 + off.dx, -66 + off.dz, 14.5, 14, T.facadeTex({ floors: 4, cols: 5, wall: "#efe3c8", trim: "#ffffff", band: "#e8c33a", seed: 8 }), T.facadeTex({ floors: 4, cols: 4, wall: "#e2d4b8", trim: "#ffffff", seed: 9 }), "#e9dcc0", "#f2e9d4");
  predio(g, -40, -14, -48 + off.dz, 10, 16, T.facadeTex({ floors: 3, cols: 8, wall: "#dcd2c4", trim: "#f6f2ea", seed: 12 }), T.facadeTex({ floors: 3, cols: 5, wall: "#d2c6b6", trim: "#f6f2ea", seed: 13 }), "#d8cebf", "#ece6dc");
  torres(g);
  const B = new Builder();
  for (const [x, z, s] of [[5.6, -21, 1], [5.6, -27.5, 0.9], [26 + off.dx, -43.5 + off.dz + 2, 1.1], [-12, -43 + off.dz, 1.0], [-16, -43.5 + off.dz, 1.15], [-9, -40 + off.dz, 0.9]] as V[]) arvore(B, x, z, s);
  posteLuz(B, 5.4, -24.5, -1); posteLuz(B, -6.2, -30 + off.dz, 1);
  // cones caídos junto ao poste e na rua
  cone(B, shot.pole[0] + 0.7, shot.pole[1] - 0.5, 0.9); cone(B, shot.pole[0] + 1.3, shot.pole[1] - 0.1, 1.3); cone(B, -2.2, shot.pole[1] - 3.5, 0, 0);
  g.add(B.done());
  semaforo(g, 12.5 + off.dx * 0.4, -26 + off.dz * 0.4, 7.5);
  postePare(g, shot.pole[0], shot.pole[1], shot.expr === "bravo" ? 0.35 : 0.55, shot.expr === "bravo");
  if (shot.expr === "bravo") blitz(g, -0.3, -3.6);
  g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.receiveShadow = true; if (m.castShadow === undefined) m.castShadow = true; } });
  return g;
}
