// Vídeo 31 "O homem atingido por um raio 7 vezes": o mundo 3D (§14: PBR com texturas CC0 do Poly Haven, HDRIs de céu,
// árvores por impostores; só os personagens são desenhados).
//   A: a clareira e a trilha na mata da montanha, com as cristas azuis ao fundo (cena 1)
//   C: a estrada de montanha à noite, na chuva, a árvore atingida e o carro do parque (o sedã do V27/V29, sem logo) (cena 7)
// O raio: traço ramificado (núcleo emissivo + halo) que aparece só 2 quadros, e o flash é LUZ na cena (ponto de luz +
// céu mais claro) que cai em 5 quadros: a tela nunca vira um véu branco. Tempestade: céu azul-roxo, preenchimento azul
// constante no personagem (nunca some no escuro), sombras nunca pretas.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { Kit, V, Batch, boxGeo } from "./build";
import { ctex, rng } from "./paint";
import { CHAR, CLOUD } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage, fxGlow, fxWisp } from "./cast";
import { ep31, carL, watch7, PROPS31, SPOTS31 } from "./cast31";
import { FPS, SETS, SetId, W, A, B, C, D, E, shotAt, cam31, boltAt, boltVisible, BOLTS31, Bolt, FLASH_ENV, carPos, carPos8, TREE7, N, smooth, clamp01, hatSmoke1, cloudGlow1, hA, TRAIL_Z, HUT, TOWER, ROCK_TOP, type V3, type LightName } from "./f31";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
type HdrName = "storm" | "night" | "day" | "overcast" | "dusk";
let ASSETS: { imp: Record<string, Imp>; tex: Record<string, Tex>; hdr: Record<HdrName, THREE.Texture>; storm: THREE.Texture; night: THREE.Texture } | null = null;
const TEXS: [string, string][] = [["forest_ground_04", "raio"], ["asphalt_02", "raio"], ["mossy_rock", "raio"], ["brown_planks_04", "raio"], ["aerial_grass_rock", "carteiro"], ["rock_face_03", "carteiro"]];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const tl = new THREE.TextureLoader(), hl = new HDRLoader(), gl = new GLTFLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const hdr = (f: string) => hl.loadAsync(staticFile(f)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; });
    kitP = Promise.all([
      gl.loadAsync(staticFile("gps/carro27.glb")),
      fetch(staticFile("gps/env/impostores.json")).then((r) => r.json() as Promise<Record<string, { w: number; h: number; base: number }>>).then((meta) =>
        Promise.all(Object.entries(meta).filter(([n]) => ["fir_tree_01", "shrub_01", "shrub_03", "grass_medium_02", "tree_small_02"].includes(n)).map(([n, m]) =>
          tl.loadAsync(staticFile(`gps/env/${n}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [n, { tex: t, ...m }] as const; })))),
      Promise.all(TEXS.map(([n, d]) => Promise.all([tex(`${d}/ph/${n}/${n}_diff_1k.jpg`, true), tex(`${d}/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`${d}/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hdr("raio/ph/approaching_storm/approaching_storm_2k.hdr"),
      hdr("carteiro/ph/qwantani_night_puresky/qwantani_night_puresky_2k.hdr"),
      hdr("carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
      hdr("raio/ph/kloofendal_overcast_puresky/kloofendal_overcast_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_dusk_2_puresky/qwantani_dusk_2_puresky_2k.hdr"),
    ]).then(([car, ms, ts, storm, night, day, overcast, dusk]) => {
      ASSETS = { imp: Object.fromEntries(ms), tex: Object.fromEntries(ts), hdr: { storm, night, day, overcast, dusk }, storm, night };
      const k: Kit = {}; car.scene.traverse((o) => { if (o.name === "carro" || o.name === "roda") k[o.name] = o; }); return k; });
  }
  return kitP;
};

const M = (id: SetId, x: number, y: number, z: number, ry = 0, s: [number, number, number] = [1, 1, 1]) => {
  const { o, yaw } = SETS[id], c = Math.cos(yaw), sn = Math.sin(yaw);
  return new THREE.Matrix4().compose(V(o[0] + c * x + sn * z, o[1] + y, o[2] - sn * x + c * z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), yaw + ry), V(...s));
};
const rockGeo = (seed: number, r0: number, sq: [number, number, number] = [1, 0.7, 0.9], amp = 0.28) => {
  const g = new THREE.IcosahedronGeometry(r0, 2), p = g.attributes.position, R = rng(seed), ph = [R() * 9, R() * 9, R() * 9];
  for (let i = 0; i < p.count; i++) { const n = V(p.getX(i), p.getY(i), p.getZ(i)).normalize();
    const k = 1 + amp * (0.6 * Math.sin(3.1 * n.x + ph[0]) * Math.sin(2.7 * n.y + ph[1]) + 0.4 * Math.sin(6.3 * n.z + ph[2]));
    const v = n.multiplyScalar(r0 * k); v.x *= sq[0]; v.y *= sq[1]; v.z *= sq[2]; if (v.y < -0.4 * r0) v.y = -0.4 * r0; p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g;
};
/** o raio desenhado como um raio de verdade: canal principal fractal (zigue-zague em várias escalas, deslocamento do ponto
 *  médio), galhos que afinam e apagam (com sub-galhos), núcleo branco fino + brilho violeta em duas camadas desfocadas;
 *  o topo some dentro da nuvem. "full" = líder com galhos (1º quadro); sem "full" = só o canal da descarga de retorno (2º quadro).
 *  A textura vai num cartão que gira no eixo do raio para olhar a câmera (cada lado tem 1/4 do comprimento). */
const BW = 512, BH = 2048;
const boltTex = (seed: number, full: boolean, short: boolean) => {
  const t = ctex(`raio31_${seed}_${full ? "f" : "c"}`, BW, BH, (g) => {
    g.clearRect(0, 0, BW, BH); const R = rng(seed);
    type P = [number, number];
    const frac = (a: P, b: P, rough: number, minLen: number): P[] => {
      const out: P[] = [a];
      const rec = (p: P, q: P, d: number) => { const dx = q[0] - p[0], dy = q[1] - p[1], L = Math.hypot(dx, dy); if (L < minLen || d > 12) { out.push(q); return; }
        const off = (R() - 0.5) * L * rough, m: P = [(p[0] + q[0]) / 2 - (dy / L) * off, (p[1] + q[1]) / 2 + (dx / L) * off];
        m[0] = Math.max(BW * 0.06, Math.min(BW * 0.94, m[0])); rec(p, m, d + 1); rec(m, q, d + 1); };
      rec(a, b, 0); return out;
    };
    // o canal principal: um desvio grande e lento + o zigue-zague fino
    const x0 = BW * (0.42 + 0.16 * R()), x1 = BW * (0.44 + 0.12 * R());
    const knots: P[] = [[x0, -20]]; for (let i = 1; i < 6; i++) knots.push([BW * (0.3 + 0.4 * R()), (BH * i) / 6]); knots.push([x1, BH]);
    let main: P[] = []; for (let i = 0; i < knots.length - 1; i++) { const seg = frac(knots[i], knots[i + 1], 0.42, 5); main = main.concat(i ? seg.slice(1) : seg); }
    type Br = { pts: P[]; w: number; a: number };
    const brs: Br[] = [{ pts: main, w: 1, a: 1 }];
    if (full) {
      const nb = short ? 3 : 9 + Math.floor(R() * 5);
      const grow = (from: P[], w: number, a: number, n: number, depth: number) => { for (let k = 0; k < n; k++) {
        const i = Math.floor((0.08 + 0.8 * R()) * (from.length - 1)), p = from[i], side = R() < 0.5 ? -1 : 1, ang = (0.35 + 0.6 * R()) * side;
        const L = BH * (depth ? 0.04 + 0.06 * R() : short ? 0.12 + 0.12 * R() : 0.08 + 0.17 * R());
        const q: P = [p[0] + Math.sin(ang) * L, p[1] + Math.cos(ang) * L]; q[0] = Math.max(BW * 0.05, Math.min(BW * 0.95, q[0]));
        const pts = frac(p, q, 0.55, 4), bw = w * (0.32 + 0.22 * R()), ba = a * (0.45 + 0.35 * R()); brs.push({ pts, w: bw, a: ba });
        if (depth < 2 && R() < 0.7) grow(pts, bw, ba, 1 + Math.floor(R() * 2), depth + 1); } };
      grow(main, 1, 1, nb, 0);
    }
    // cada camada é traçada numa tela auxiliar sem filtro e desfocada uma vez só ao compor (rápido)
    const layer = (width: number, col: string, alpha: number) => { const cv = document.createElement("canvas"); cv.width = BW; cv.height = BH; const c = cv.getContext("2d")!;
      c.globalCompositeOperation = "lighter"; c.lineJoin = "round"; c.lineCap = "round"; c.strokeStyle = col;
      for (const br of brs) { const n = br.pts.length, isMain = br === brs[0];
        for (let i = 0; i < n - 1; i++) { const u = i / (n - 1), taper = isMain ? 1 - 0.35 * u : 1 - 0.85 * u;   // os galhos afinam até sumir
          c.globalAlpha = alpha * br.a * (isMain ? 1 : 1 - 0.6 * u); c.lineWidth = Math.max(0.6, width * br.w * taper);
          c.beginPath(); c.moveTo(br.pts[i][0], br.pts[i][1]); c.lineTo(br.pts[i + 1][0], br.pts[i + 1][1]); c.stroke(); } }
      return cv; };
    g.globalCompositeOperation = "lighter";
    g.filter = "blur(26px)"; g.drawImage(layer(30, "rgb(120,105,255)", 0.22), 0, 0);   // o halo largo (ar ionizado, violeta)
    g.filter = "blur(6px)"; g.drawImage(layer(9, "rgb(190,185,255)", 0.65), 0, 0);     // o brilho perto do canal
    g.filter = "none"; g.drawImage(layer(2.6, "rgb(255,255,255)", 1.0), 0, 0);         // o núcleo: branco, fino
    g.globalAlpha = 1;
    // o topo some dentro da nuvem
    g.globalCompositeOperation = "destination-in"; const gr = g.createLinearGradient(0, 0, 0, BH); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(0.16, "rgba(0,0,0,1)"); gr.addColorStop(1, "rgba(0,0,0,1)");
    g.fillStyle = gr; g.fillRect(0, 0, BW, BH);   // um retângulo só: destination-in apaga tudo fora do que é pintado
    g.globalCompositeOperation = "source-over";
  });
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t;
};
/** o brilho do impacto (no chão ou no ombro) */
const impactTex = () => ctex("impacto31", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 2, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.12, "rgba(220,215,255,0.8)"); gr.addColorStop(0.45, "rgba(130,115,255,0.22)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
/** a textura da chuva: riscos finos, quase transparentes */
const rainTex = () => { const t = ctex("chuva31", 256, 512, (g) => { g.clearRect(0, 0, 256, 512); const R = rng(31);
  for (let i = 0; i < 140; i++) { const x = R() * 256, y = R() * 512, L = 30 + R() * 50, a = 0.18 + 0.32 * R(); g.strokeStyle = `rgba(210,220,255,${a})`; g.lineWidth = 1 + R() * 1.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 4, y + L); g.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };

/** as ondinhas da água: mapa de normais (linear) a partir de uma soma de senos */
const rippleTex = (seed = 77) => { const S = 256, cv = document.createElement("canvas"); cv.width = cv.height = S; const g = cv.getContext("2d")!, im = g.createImageData(S, S), R = rng(seed), w: [number, number, number, number][] = [];
  for (let i = 0; i < 9; i++) w.push([Math.round(1 + R() * 5) * (R() < 0.5 ? -1 : 1), Math.round(1 + R() * 5), R() * 6.28, 0.4 + R()]);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let dx = 0, dy = 0; for (const [a, b, ph, k] of w) { const c = Math.cos((2 * Math.PI * (a * x + b * y)) / S + ph) * k; dx += c * a; dy += c * b; }
    const n = V(-dx * 0.05, -dy * 0.05, 1).normalize(), o = (y * S + x) * 4; im.data[o] = (n.x * 0.5 + 0.5) * 255; im.data[o + 1] = (n.y * 0.5 + 0.5) * 255; im.data[o + 2] = (n.z * 0.5 + 0.5) * 255; im.data[o + 3] = 255; }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
/** uma língua de fogo: base arredondada, ponta fina e torta (3 variações), borda suave */
const flameDraw = (g: CanvasRenderingContext2D, v: number, rgb: string, a: number) => {
  g.clearRect(0, 0, 256, 256); const lean = [-18, 10, 26][v], tip = [8, 18, 4][v];
  g.save(); g.filter = "blur(7px)"; g.beginPath(); g.moveTo(128, 236);
  g.bezierCurveTo(48, 232, 52, 150, 96, 110); g.bezierCurveTo(118, 88, 120 + lean, 60, 128 + lean, tip);
  g.bezierCurveTo(150 + lean, 70, 176, 104, 186, 140); g.bezierCurveTo(206, 200, 184, 238, 128, 236); g.closePath();
  const gr = g.createLinearGradient(0, 236, 0, tip); gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(0.65, `rgba(${rgb},${a * 0.8})`); gr.addColorStop(1, `rgba(${rgb},0)`);
  g.fillStyle = gr; g.fill(); g.restore(); };
/** a nuvem escura de tempestade: bolhas cinza-chumbo com a base mais escura */
const darkCloudTex = () => ctex("nuvemescura31", 512, 280, (g) => { g.clearRect(0, 0, 512, 280); const R = rng(808);
  for (let i = 0; i < 70; i++) { const x = 60 + R() * 392, y = 70 + R() * 130 + Math.abs(x - 256) * 0.12, rr = 30 + R() * 50, sh = 70 + R() * 50, gr = g.createRadialGradient(x, y - rr * 0.3, 2, x, y, rr);
    gr.addColorStop(0, `rgba(${sh + 30},${sh + 30},${sh + 45},0.9)`); gr.addColorStop(0.7, `rgba(${sh * 0.6},${sh * 0.6},${sh * 0.75},0.6)`); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); } });

type Light = { hdr: HdrName; bgI: number; envI: number; dir: V3; sunI: number; sunCol: string; sky: string; gnd: string; hemiI: number;
  fog: [string, number, number]; char: V3; side: V3; stage: "day" | "night"; skyTint: V3; rot: number; fill: number };
// envI 0 na tempestade e na noite: as cenas 1 e 7 aprovadas ficam como estão (o env nunca chegou a ser ligado nelas)
const L_STORM: Light = { hdr: "storm", bgI: 0.5, envI: 0, dir: [0.45, 0.55, 0.7], sunI: 1.9, sunCol: "#c6bff0", sky: "#9a94e6", gnd: "#5a5068", hemiI: 1.9, fog: ["#5c5e7a", 18, 230], char: [1.0, 0.95, 1.0], side: [0.82, 0.82, 1.0], stage: "day", skyTint: [0.16, 0.15, 0.24], rot: Math.PI / 2, fill: 2.2 };
const L_NIGHTRAIN: Light = { hdr: "night", bgI: 0.2, envI: 0, dir: [-0.5, 0.75, 0.45], sunI: 2.2, sunCol: "#8fa6ff", sky: "#7484e0", gnd: "#363654", hemiI: 2.8, fog: ["#28325a", 12, 95], char: [1.0, 0.9, 0.82], side: [0.74, 0.78, 1.0], stage: "night", skyTint: [0.08, 0.095, 0.17], rot: 0, fill: 2.6 };
/** sol baixo e quente, sombras azul-roxo (nunca pretas) */
const L_SUNNY: Light = { hdr: "day", bgI: 1, envI: 0.55, dir: [0.62, 0.42, 0.66], sunI: 3.2, sunCol: "#ffd7a0", sky: "#9cc0ff", gnd: "#6a5a48", hemiI: 1.25, fog: ["#a9bcd6", 40, 520], char: [1.04, 1.0, 0.96], side: [0.84, 0.84, 1.0], stage: "day", skyTint: [0.95, 0.95, 1.0], rot: 0, fill: 0 };
const L_RAIN: Light = { hdr: "overcast", bgI: 1, envI: 0.35, dir: [0.5, 0.6, 0.6], sunI: 1.1, sunCol: "#c4cadc", sky: "#8e98b8", gnd: "#4c4c56", hemiI: 2.1, fog: ["#6e7690", 14, 150], char: [1.0, 0.98, 1.0], side: [0.82, 0.84, 1.0], stage: "day", skyTint: [0.36, 0.38, 0.44], rot: 0, fill: 1.4 };
/** a tempestade das cenas 4 e 9 (mais aberta que a 1: passa no brilho 50%) */
const L_STORM2: Light = { ...L_STORM, sunI: 2.9, hemiI: 3.4, fog: ["#6a6c8a", 18, 200], skyTint: [0.22, 0.21, 0.32], fill: 2.6 };
const L_GUARITA: Light = { ...L_STORM, sunI: 1.6, hemiI: 2.1, fog: ["#585a76", 14, 160], fill: 2.0 };
const L_NIGHTFIRE: Light = { ...L_NIGHTRAIN, sunI: 3.0, hemiI: 3.9, fog: ["#343c6c", 14, 120], skyTint: [0.13, 0.15, 0.26], fill: 3.0 };
const L_HUTIN: Light = { hdr: "overcast", bgI: 1, envI: 0.2, dir: [0.4, 0.6, 0.7], sunI: 0.9, sunCol: "#d0d4e4", sky: "#a49cc8", gnd: "#5a4c40", hemiI: 1.6, fog: ["#7a8096", 20, 200], char: [1.04, 0.98, 0.92], side: [0.86, 0.84, 0.96], stage: "day", skyTint: [0.5, 0.52, 0.58], rot: 0, fill: 1.2 };
const L_CLOUDY: Light = { hdr: "overcast", bgI: 1, envI: 0.4, dir: [0.5, 0.6, 0.6], sunI: 1.5, sunCol: "#dcdcea", sky: "#9aa4c4", gnd: "#55534f", hemiI: 1.9, fog: ["#8a92a8", 30, 320], char: [1.0, 0.98, 1.0], side: [0.84, 0.86, 1.0], stage: "day", skyTint: [0.6, 0.62, 0.68], rot: 0, fill: 0.8 };
const L_LAKE: Light = { ...L_STORM, sunI: 2.5, hemiI: 2.9, fog: ["#6a6e8e", 25, 320], skyTint: [0.24, 0.23, 0.34], fill: 2.6 };
const L_SUNSET: Light = { hdr: "dusk", bgI: 1, envI: 0.5, dir: [0.3, 0.22, 0.95], sunI: 3.4, sunCol: "#ffb070", sky: "#a6aee6", gnd: "#6a5048", hemiI: 1.45, fog: ["#c7a69a", 50, 620], char: [1.05, 0.98, 0.94], side: [0.86, 0.82, 1.0], stage: "day", skyTint: [0.9, 0.86, 0.9], rot: Math.PI, fill: 0.6 };
const LIGHTS: Record<LightName, Light> = { storm: L_STORM, storm2: L_STORM2, sunny: L_SUNNY, rain: L_RAIN, nightRain: L_NIGHTRAIN, nightFire: L_NIGHTFIRE, guarita: L_GUARITA, hutIn: L_HUTIN, cloudy: L_CLOUDY, lake: L_LAKE, sunset: L_SUNSET };
const cl = new THREE.Color(), cl2 = new THREE.Color();
const mixCol = (a: string, b: string, u: number) => "#" + cl.set(a).lerp(cl2.set(b), u).getHexString();
const mixV = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
const mixN = (a: number, b: number, u: number) => a + (b - a) * u;
/** a luz do quadro e, na passagem, a 2ª (o céu de destino aparece por cima com opacidade u) */
const lightAt31 = (t: number): { L: Light; to: Light | null; u: number } => {
  const sp = shotAt(t).light;
  if (typeof sp === "string") return { L: LIGHTS[sp], to: null, u: 0 };
  const a = LIGHTS[sp[0]], b = LIGHTS[sp[1]], u = smooth((t - sp[2]) / (sp[3] - sp[2]));
  const L: Light = { ...a, envI: mixN(a.envI, b.envI, u), dir: mixV(a.dir, b.dir, u), sunI: mixN(a.sunI, b.sunI, u), sunCol: mixCol(a.sunCol, b.sunCol, u), sky: mixCol(a.sky, b.sky, u), gnd: mixCol(a.gnd, b.gnd, u),
    hemiI: mixN(a.hemiI, b.hemiI, u), fog: [mixCol(a.fog[0], b.fog[0], u), mixN(a.fog[1], b.fog[1], u), mixN(a.fog[2], b.fog[2], u)], char: mixV(a.char, b.char, u), side: mixV(a.side, b.side, u),
    stage: u < 0.5 ? a.stage : b.stage, fill: mixN(a.fill, b.fill, u) };
  return { L, to: b, u };
};
const rainAt = (t: number) => { const r = shotAt(t).rain; if (r === undefined) return 0; if (typeof r === "number") return r; return r[0] + (r[1] - r[0]) * smooth((t - r[2]) / (r[3] - r[2])); };

type CarParts = { g: THREE.Group; wheels: THREE.Object3D[]; heads: THREE.MeshBasicMaterial; spots: THREE.SpotLight[] };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private G: Record<SetId, THREE.Group> = { A: new THREE.Group(), B: new THREE.Group(), C: new THREE.Group(), D: new THREE.Group(), E: new THREE.Group() };
  private sun = new THREE.DirectionalLight("#c6bff0", 1.1); private hemi = new THREE.HemisphereLight("#8a84d6", "#4a4256", 1.15);
  private flashL = new THREE.PointLight("#dfe4ff", 0, 90, 1.2); private skyFlash = new THREE.HemisphereLight("#c8d0ff", "#3a3a5a", 0);
  private charFill = new THREE.PointLight("#8a96ff", 0, 6, 1.4);
  private bolts: { card: THREE.Mesh; glow: THREE.Mesh; full: THREE.Texture; core: THREE.Texture; b: Bolt; ends: (t: number) => [THREE.Vector3, THREE.Vector3]; gs: number }[] = [];
  private scorch!: THREE.Mesh;
  private car!: CarParts; private dashL = new THREE.PointLight("#ffb46a", 0, 2.2, 1.5); private carFill = new THREE.PointLight("#8f94ff", 0, 5.0, 1.2);
  private rain: THREE.Mesh[] = []; private rainMat!: THREE.MeshBasicMaterial;
  private cloudSprite!: THREE.Mesh;
  private sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 48, 24), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false }));
  /** o céu de destino na passagem de luz (por cima, com opacidade) */
  private sky2 = new THREE.Mesh(new THREE.SphereGeometry(1490, 48, 24), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false, transparent: true, opacity: 0 }));
  private hutL = new THREE.PointLight("#ffb060", 0, 9, 1.4); private fireL = new THREE.PointLight("#ff8a30", 0, 30, 1.3);
  private water!: THREE.Mesh; private water2: THREE.Texture | null = null; private darkCloud!: THREE.Mesh; private cloudGlow!: THREE.Mesh;
  private props!: { can: THREE.Group; hat: THREE.Group; rod: THREE.Mesh; line: THREE.Mesh; pour: THREE.Mesh };

  constructor(private kit: Kit) {
    const As = ASSETS!, R = this.root;
    for (const g of Object.values(this.G)) R.add(g);
    R.add(this.sun, this.sun.target, this.hemi, this.flashL, this.skyFlash, this.charFill);
    this.sky.layers.set(NOINK); this.sky.renderOrder = -10; this.sky.frustumCulled = false; R.add(this.sky);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02;
    const pbr = (key: string, rep: number, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = As.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(rep, rep); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const r = rng(3131);
    const adder = (G: THREE.Object3D) => (geo: THREE.BufferGeometry, m: THREE.Material, mat: THREE.Matrix4, shadow = true) => { const me = new THREE.Mesh(geo, m); me.applyMatrix4(mat); me.receiveShadow = true; me.castShadow = shadow; G.add(me); return me; };
    const impostors = (G: THREE.Group, place: Record<string, THREE.Matrix4[]>, tint: THREE.Color) => {
      const up = V(0, 1, 0);
      for (const [k, list] of Object.entries(place)) { const im0 = As.imp[k]; if (!im0 || !list.length) continue; const parts: THREE.BufferGeometry[] = [];
        for (const rot of [0, Math.PI / 2]) { const pg = new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot); const nn = pg.attributes.normal;
          for (let i = 0; i < nn.count; i++) { const v = V(nn.getX(i), nn.getY(i), nn.getZ(i)).multiplyScalar(0.45).addScaledVector(up, 0.9).normalize(); nn.setXYZ(i, v.x, v.y, v.z); } parts.push(pg); }
        const im = new THREE.InstancedMesh(mergeGeometries(parts, false)!, new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: tint }), list.length);
        list.forEach((mm, i) => im.setMatrixAt(i, mm)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true;
        im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); G.add(im); }
    };
    const Mrock = pbr("mossy_rock", 1, { color: new THREE.Color(0.85, 0.82, 0.9) });
    const Mground = pbr("forest_ground_04", 22, { color: new THREE.Color(0.95, 0.85, 0.7) });
    /** cristas de montanha ao longe (a névoa deixa azul) */
    const ridges = (G: THREE.Group, id: SetId, cz: number, sg = -1) => { const add = adder(G);
      for (let ring = 0; ring < 3; ring++) for (let i = 0; i < 9; i++) { const w = 90 + r() * 80, h = 22 + ring * 16 + r() * 18, g = new THREE.ConeGeometry(w, h, 7, 3); const p = g.attributes.position;
        for (let j = 0; j < p.count; j++) p.setY(j, p.getY(j) + (r() - 0.5) * 4); g.computeVertexNormals();
        add(g, new THREE.MeshStandardMaterial({ color: "#2c3448", roughness: 1, flatShading: true }), M(id, (i - 4) * 110 + (r() - 0.5) * 60, h / 2 - 6, cz + sg * (160 + ring * 120 + r() * 40)), false); } };

    // ================= A: a clareira na tempestade =================
    {
      const G = this.G.A, add = adder(G);
      // o chão segue hA: plano na clareira (cena 1) e na trilha (cenas 3, 4, 9), morros em volta
      { const g = new THREE.PlaneGeometry(320, 320, 220, 220).rotateX(-Math.PI / 2), p = g.attributes.position;
        for (let i = 0; i < p.count; i++) p.setY(i, hA(p.getX(i), p.getZ(i) - 40));
        g.computeVertexNormals(); add(g, Mground, M("A", 0, 0, -40), false); }
      add(new THREE.PlaneGeometry(2400, 2400).rotateX(-Math.PI / 2), Mground, M("A", 0, -2.6, -40), false);   // o chão até o horizonte (senão o céu aparece embaixo, entre os troncos)
      ridges(G, "A", -40);
      const onTrail = (x: number, z: number, w: number) => x < -6 && Math.abs(z - TRAIL_Z) < w;
      for (let i = 0; i < 14; i++) { const a = r() * Math.PI * 2, d = 4 + r() * 8; if (Math.sin(a) > 0.55 && Math.abs(Math.cos(a)) < 0.6) continue; const x = Math.cos(a) * d, z = Math.sin(a) * d - 1; add(rockGeo(500 + i, 0.25 + r() * 0.45), Mrock, M("A", x, hA(x, z) + 0.05, z, r() * 6)); }
      // pedras na beira da trilha
      for (let x = -12; x > -80; x -= 3 + r() * 5) { const z = TRAIL_Z + (r() < 0.5 ? -1 : 1) * (1.6 + r() * 1.6); add(rockGeo(600 + Math.round(-x), 0.18 + r() * 0.35), Mrock, M("A", x, hA(x, z) + 0.03, z, r() * 6)); }
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M("A", x, hA(x, z) - 0.05, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (let i = 0; i < 260; i++) { const a = r() * Math.PI * 2, d = 9 + Math.pow(r(), 0.7) * 70, x = Math.cos(a) * d, z = Math.sin(a) * d - 2; if (z > 4 && Math.abs(x) < 9) continue; if (onTrail(x, z, 2.6)) continue; if (x < -44 && x > -64 && z > 1 && z < 9) continue; put("fir_tree_01", x, z, 0.32 + r() * 0.18); }
      // a mata dos dois lados da trilha (cenas 3, 4 e 9): o sol passa entre os troncos
      for (let x = -8; x > -95; x -= 1.1 + r() * 1.6) for (const sd of [-1, 1]) { const z = TRAIL_Z + sd * (2.8 + r() * 4); if (sd > 0 && x < -44 && x > -64 && z < 9) continue; if (r() < 0.85) put("fir_tree_01", x, z, 0.3 + r() * 0.2);
        if (r() < 0.6) put("fir_tree_01", x + r(), TRAIL_Z + sd * (7 + r() * 12), 0.3 + r() * 0.2); }
      for (let i = 0; i < 160; i++) { const x = -96 - r() * 60, z = TRAIL_Z - 30 + r() * 60; put("fir_tree_01", x, z, 0.32 + r() * 0.2); }   // a trilha some na mata (sem horizonte vazio no fim)
      for (let x = -8; x > -95; x -= 0.8 + r()) { const z = TRAIL_Z + (r() < 0.5 ? -1 : 1) * (1.3 + r() * 2.2); put(r() < 0.5 ? "shrub_01" : r() < 0.5 ? "grass_medium_02" : "shrub_03", x, z, 0.4 + r() * 0.45); }
      for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = 2.5 + r() * 9, x = Math.cos(a) * d, z = Math.sin(a) * d - 1; if (z > 1.5 && Math.abs(x) < 1.6) continue; if (onTrail(x, z, 1.2)) continue; put(r() < 0.5 ? "shrub_01" : "grass_medium_02", x, z, 0.45 + r() * 0.5); }
      impostors(G, place, new THREE.Color(0.78, 0.8, 0.86));
      // o mastro de rádio no morro (cena 9: um dos pontos onde o raio cai)
      { const b = new Batch(), mm = new THREE.MeshStandardMaterial({ color: "#9a9ca4", roughness: 0.45, metalness: 0.7 }), y0 = hA(-66, 10);
        for (const [dx, dz] of [[-0.25, -0.25], [0.25, -0.25], [0, 0.25]]) b.add(new THREE.CylinderGeometry(0.04, 0.05, 9.2, 6).translate(0, 4.6, 0), mm, new THREE.Matrix4().makeTranslation(...A([-66 + dx * (1 - 0), y0, 10 + dz])));
        for (let h = 0.6; h < 9; h += 0.8) b.add(new THREE.BoxGeometry(0.55, 0.03, 0.03), mm, new THREE.Matrix4().makeTranslation(...A([-66, y0 + h, 10 - 0.08])));
        b.add(new THREE.SphereGeometry(0.12, 8, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.15, 0.1) }), new THREE.Matrix4().makeTranslation(...A([-66, y0 + 9.25, 10]))); b.build(G); }
      // a marca queimada no chão onde o raio cai
      this.scorch = new THREE.Mesh(new THREE.CircleGeometry(0.5, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: ctex("queimado31", 128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 4, 64, 64, 64); gr.addColorStop(0, "rgba(20,14,12,0.85)"); gr.addColorStop(0.6, "rgba(40,28,22,0.5)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }), transparent: true, depthWrite: false }));
      this.scorch.position.set(...A([BOLTS31[0].hit[0], 0.03, BOLTS31[0].hit[2]])); this.scorch.layers.set(NOINK); G.add(this.scorch);
      // a nuvem que acende por dentro (cena 1, "o céu não tinha terminado"): um brilho grande atrás das nuvens, acima dele
      this.cloudSprite = new THREE.Mesh(new THREE.PlaneGeometry(60, 34), new THREE.MeshBasicMaterial({ map: ctex("nuvemluz31", 256, 160, (g) => { const gr = g.createRadialGradient(128, 80, 4, 128, 80, 120); gr.addColorStop(0, "rgba(255,240,220,1)"); gr.addColorStop(0.35, "rgba(220,200,255,0.55)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 160); }),
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, color: new THREE.Color(0, 0, 0) }));
      this.cloudSprite.position.set(...A([2, 38, -60])); this.cloudSprite.layers.set(NOINK); G.add(this.cloudSprite);
    }

    // ================= C: a estrada de montanha à noite =================
    {
      const G = this.G.C, add = adder(G);
      add(new THREE.PlaneGeometry(400, 600, 100, 150).rotateX(-Math.PI / 2), Mground, M("C", 0, -0.03, -250), false);
      { const g = new THREE.PlaneGeometry(7.2, 600, 4, 300).rotateX(-Math.PI / 2); g.attributes.uv.array.forEach((_, i, a) => { if (i % 2) (a as Float32Array)[i] *= 80; });
        add(g, pbr("asphalt_02", 1, { color: new THREE.Color(0.7, 0.7, 0.75), roughness: 0.55 }), M("C", 0, 0.0, -250), false); }
      const lineM = new THREE.MeshStandardMaterial({ color: "#e8c050", roughness: 0.6 }), edgeM = new THREE.MeshStandardMaterial({ color: "#dcdcd6", roughness: 0.6 });
      { const b = new Batch(); for (let z = 30; z > -540; z -= 6) b.add(new THREE.PlaneGeometry(0.12, 3).rotateX(-Math.PI / 2), lineM, new THREE.Matrix4().makeTranslation(...C([0, 0.012, z])));
        for (const x of [-3.4, 3.4]) b.add(new THREE.PlaneGeometry(0.12, 600).rotateX(-Math.PI / 2), edgeM, new THREE.Matrix4().makeTranslation(...C([x, 0.012, -250]))); b.build(G); }
      // guarda-corpo na direita (o lado do penhasco)
      { const b = new Batch(), post = new THREE.MeshStandardMaterial({ color: "#8a8c90", roughness: 0.4, metalness: 0.6 });
        for (let z = 30; z > -540; z -= 3) b.add(new THREE.BoxGeometry(0.1, 0.7, 0.1).translate(0, 0.35, 0), post, new THREE.Matrix4().makeTranslation(...C([4.4, 0, z])));
        b.add(new THREE.BoxGeometry(0.05, 0.3, 600).translate(0, 0.6, 0), post, new THREE.Matrix4().makeTranslation(...C([4.35, 0, -250]))); b.build(G); }
      ridges(G, "C", -200);
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M("C", x, 0, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (let z = 30; z > -540; z -= 1.6 + r() * 2.2) { put("fir_tree_01", -5.2 - r() * 4, z, 0.3 + r() * 0.16); if (r() < 0.6) put("fir_tree_01", -10 - r() * 14, z + r() * 2, 0.3 + r() * 0.2); if (r() < 0.35) put("fir_tree_01", 7 + r() * 16, z, 0.28 + r() * 0.18); }
      for (let z = 30; z > -540; z -= 1.2 + r() * 2) put(r() < 0.5 ? "shrub_01" : "grass_medium_02", r() < 0.5 ? -(4.6 + r() * 1.4) : 5.2 + r() * 1.4, z, 0.4 + r() * 0.4);
      put("fir_tree_01", TREE7[0], TREE7[2], 0.42);   // a árvore atingida
      impostors(G, place, new THREE.Color(0.7, 0.74, 0.82));
      this.car = this.makeCar("#3d5a3a");
      G.add(this.car.g);
    }

    const Mgrass = pbr("aerial_grass_rock", 30, { color: new THREE.Color(0.92, 0.9, 0.82) });
    const Mwood = pbr("brown_planks_04", 1, { color: new THREE.Color(0.9, 0.8, 0.7) });
    const Mbeam = new THREE.MeshStandardMaterial({ color: "#6e5136", roughness: 0.9 });
    const firRing = (id: SetId, place: Record<string, THREE.Matrix4[]>, n: number, d0: number, d1: number, cx: number, cz: number, h: (x: number, z: number) => number, skip: (x: number, z: number) => boolean) => {
      for (let i = 0; i < n; i++) { const a = r() * Math.PI * 2, d = d0 + Math.pow(r(), 0.8) * (d1 - d0), x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d; if (skip(x, z)) continue;
        const sc = 0.3 + r() * 0.2; (place["fir_tree_01"] ??= []).push(M(id, x, h(x, z) - 0.05, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc])); } };

    // ================= B: o morro da torre de vigia e da guarita =================
    {
      const G = this.G.B, add = adder(G);
      const hB = (x: number, z: number) => { const k = smooth((Math.hypot(x - 4, z) - 16) / 30); return k * (2.2 * Math.sin(x * 0.05 + 0.4) * Math.cos(z * 0.045) + 1.1 * Math.sin(x * 0.13 - z * 0.09)) - 0.002 * Math.max(0, Math.hypot(x - 4, z) - 40) ** 1.5; };
      { const g = new THREE.PlaneGeometry(320, 320, 160, 160).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, hB(p.getX(i), p.getZ(i))); g.computeVertexNormals(); add(g, Mgrass, M("B", 0, 0, 0), false); }
      add(new THREE.PlaneGeometry(2400, 2400).rotateX(-Math.PI / 2), Mground, M("B", 0, -9, 0), false);
      ridges(G, "B", 0); ridges(G, "B", 0, 1);
      // a torre: 4 postes de 7 m, travessas em X, plataforma de 3,8 m a 7 m, guarda-corpo, telhado em pirâmide (topo a 10,2 m)
      { const b = new Batch(), [tx, , tz] = TOWER;
        for (const sx of [-1.6, 1.6]) for (const sz of [-1.6, 1.6]) { b.add(new THREE.BoxGeometry(0.22, 7, 0.22), Mbeam, new THREE.Matrix4().makeTranslation(...B([tx + sx, 3.5, tz + sz])));
          b.add(new THREE.BoxGeometry(0.12, 2.0, 0.12), Mbeam, new THREE.Matrix4().makeTranslation(...B([tx + sx * 0.95, 8.0, tz + sz * 0.95]))); }
        const brace = (a: V3, c: V3) => { const va = V(...B(a)), vc = V(...B(c)), L = va.distanceTo(vc), q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), vc.clone().sub(va).normalize());
          b.add(new THREE.BoxGeometry(0.1, L, 0.1), Mbeam, new THREE.Matrix4().compose(va.clone().add(vc).multiplyScalar(0.5), q, V(1, 1, 1))); };
        for (const [y0, y1] of [[0.3, 3.5], [3.5, 6.8]]) for (const s2 of [-1, 1]) { brace([tx - 1.6, y0, tz + 1.6 * s2], [tx + 1.6, y1, tz + 1.6 * s2]); brace([tx + 1.6, y0, tz + 1.6 * s2], [tx - 1.6, y1, tz + 1.6 * s2]);
          brace([tx + 1.6 * s2, y0, tz - 1.6], [tx + 1.6 * s2, y1, tz + 1.6]); brace([tx + 1.6 * s2, y0, tz + 1.6], [tx + 1.6 * s2, y1, tz - 1.6]); }
        b.add(boxGeo(V(-1.9, -0.18, -1.9), V(1.9, 0, 1.9)), Mwood, new THREE.Matrix4().makeTranslation(...B([tx, 7, tz])));
        for (const [x0, z0, x1, z1] of [[-1.9, -1.9, 1.9, -1.84], [-1.9, -1.9, -1.84, 1.9], [1.84, -1.9, 1.9, 1.9], [-1.9, 1.84, -0.5, 1.9], [0.5, 1.84, 1.9, 1.9]]) for (const y of [7.5, 8.0])
          b.add(boxGeo(V(x0, y - 0.04, z0), V(x1, y + 0.04, z1)), Mbeam, new THREE.Matrix4().makeTranslation(...B([tx, 0, tz])));
        b.add(new THREE.ConeGeometry(2.9, 1.25, 4, 1).rotateY(Math.PI / 4), new THREE.MeshStandardMaterial({ color: "#5a3a2a", roughness: 0.85, flatShading: true }), new THREE.Matrix4().makeTranslation(...B([tx, 9.575, tz])));
        // a escada: do alto (0, 7, -4) ao chão (0, 0, 3,5)
        for (let i = 0; i <= 23; i++) { const u = i / 23, sp = (u0: number): V3 => [0, 7 * (1 - u0), -4 + 7.5 * u0], q = sp(u);
          b.add(new THREE.BoxGeometry(0.9, 0.05, 0.3), Mwood, new THREE.Matrix4().makeTranslation(...B([q[0], q[1] - 0.03, q[2]]))); }
        for (const sx of [-0.48, 0.48]) { brace([sx, 7.05, -4.05], [sx, 0, 3.55]); brace([sx, 7.95, -4.05], [sx, 0.9, 3.55]); }
        b.build(G); }
      // a guarita: 3,2 x 2,6 x 2,4 m, porta em +z, janela em +x, por dentro mesa, lampião e prateleira
      { const b = new Batch(), [hx, , hz] = HUT, x0 = hx - 1.6, x1 = hx + 1.6, z0 = hz - 1.3, z1 = hz + 1.3, H = 2.4, th = 0.1;
        const bx = (a: [number, number, number], c: [number, number, number], m: THREE.Material = Mwood) => b.add(boxGeo(V(...a), V(...c)), m, new THREE.Matrix4().makeTranslation(...B([0, 0, 0])));
        bx([x0, 0, z0 - th], [x1, H, z0]);                                   // fundo
        bx([x0 - th, 0, z0 - th], [x0, H, z1 + th]);                         // esquerda
        bx([x1, 0, z0 - th], [x1 + th, 1.0, z1 + th]); bx([x1, 1.8, z0 - th], [x1 + th, H, z1 + th]); bx([x1, 1.0, z0 - th], [x1 + th, 1.8, hz - 0.5]); bx([x1, 1.0, hz + 0.5], [x1 + th, 1.8, z1 + th]);   // direita com janela
        bx([x0, 0, z1], [hx - 0.45, H, z1 + th]); bx([hx + 0.45, 0, z1], [x1, H, z1 + th]); bx([hx - 0.45, 2.0, z1], [hx + 0.45, H, z1 + th]);   // frente com a porta
        bx([x0, 0, z0], [x1, 0.04, z1], Mbeam);                              // piso
        b.add(new THREE.BoxGeometry(3.9, 0.12, 3.5).rotateX(-0.12), new THREE.MeshStandardMaterial({ color: "#4a3a30", roughness: 0.8 }), new THREE.Matrix4().makeTranslation(...B([hx, H + 0.2, hz])));
        bx([x0 + 0.1, 0.72, z0 + 0.05], [x0 + 1.0, 0.77, z0 + 0.65], Mbeam); for (const [lx, lz] of [[x0 + 0.15, z0 + 0.1], [x0 + 0.95, z0 + 0.1], [x0 + 0.15, z0 + 0.6], [x0 + 0.95, z0 + 0.6]]) bx([lx - 0.03, 0, lz - 0.03], [lx + 0.03, 0.72, lz + 0.03], Mbeam);
        bx([hx - 0.2, 1.45, z0], [hx + 1.2, 1.5, z0 + 0.25], Mbeam); bx([hx - 0.2, 1.0, z0], [hx + 1.2, 1.05, z0 + 0.25], Mbeam);
        for (let i = 0; i < 5; i++) bx([hx - 0.1 + i * 0.25, 1.5, z0 + 0.04], [hx + 0.05 + i * 0.25, 1.72, z0 + 0.2], new THREE.MeshStandardMaterial({ color: ["#8a3a2a", "#3a5a7a", "#c8a050", "#4a6a3a", "#7a4a6a"][i], roughness: 0.8 }));
        b.add(new THREE.SphereGeometry(0.08, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.6, 0.7) }), new THREE.Matrix4().makeTranslation(...B([x0 + 0.55, 0.88, z0 + 0.35])));
        b.add(new THREE.PlaneGeometry(0.8, 0.7).rotateY(Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.9, 0.62, 0.3), side: THREE.DoubleSide }), new THREE.Matrix4().makeTranslation(...B([x1 + 0.02, 1.4, hz])));   // a janela acesa
        b.build(G);
        this.hutL.position.set(...B([x0 + 0.6, 1.6, z0 + 0.6])); G.add(this.hutL); }
      const place: Record<string, THREE.Matrix4[]> = {};
      firRing("B", place, 320, 20, 110, 4, 0, hB, (x, z) => x > -9 && x < 19 && z > -15 && z < 22);
      for (let i = 0; i < 90; i++) { const x = -10 + r() * 30, z = -14 + r() * 34; if (Math.abs(x) < 2.4 && z > -8.5 && z < 4.5) continue; if (x > 7 && x < 11.5 && z > 1.2 && z < 10) continue; if (Math.abs(x - 1) < 2 && z > 3 && z < 12) continue;
        (place[r() < 0.5 ? "shrub_01" : "grass_medium_02"] ??= []).push(M("B", x, hB(x, z), z, r() * 6.28, [0.5, 0.5, 0.5].map((v) => v * (0.7 + r() * 0.6)) as [number, number, number])); }
      impostors(G, place, new THREE.Color(0.76, 0.8, 0.84));
    }

    // ================= D: o lago (pesca na pedra) =================
    {
      const G = this.G.D, add = adder(G);
      const hD = (x: number, z: number) => -0.65 * (1 - smooth((z + 1.9) / 2.4)) + smooth((z - 8) / 30) * (1.8 * Math.sin(x * 0.05) + 0.9 * Math.sin(x * 0.11 + z * 0.07)) + 0.03 * Math.sin(x * 3.1) * Math.sin(z * 2.3);
      { const g = new THREE.PlaneGeometry(500, 220, 200, 110).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i) + 105; p.setY(i, hD(p.getX(i), z)); } g.computeVertexNormals(); add(g, Mground, M("D", 0, 0, 105), false); }
      // a margem do outro lado
      { const g = new THREE.PlaneGeometry(900, 300, 120, 40).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, -0.6 + 1.6 * smooth((-z + 110) / 40) + 1.4 * Math.sin(x * 0.03)); } g.computeVertexNormals(); add(g, Mground, M("D", 0, 0, -330), false); }
      // serras em faixas recortadas (cones viravam "barracas" na névoa)
      for (const [zc, sg] of [[-260, -1], [90, 1]] as const) for (let ring = 0; ring < 3; ring++) { const g = new THREE.PlaneGeometry(3000, 1, 300, 1), pp = g.attributes.position, ph = r() * 9, hgt = 26 + ring * 20;
        for (let j = 0; j < pp.count; j++) { const x = pp.getX(j); pp.setY(j, pp.getY(j) > 0 ? hgt * (0.6 + 0.3 * Math.sin(x * 0.006 + ph) + 0.1 * Math.sin(x * 0.023 + ph)) : -10); }
        add(g, new THREE.MeshStandardMaterial({ color: "#34405a", roughness: 1, side: THREE.DoubleSide }), M("D", 0, -1, zc + sg * ring * 90), false); }
      // a água: espelho (reflete o céu do quadro), ondinhas pela normal
      this.water = new THREE.Mesh(new THREE.PlaneGeometry(1400, 420).rotateX(-Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: "#2a3646", roughness: 0.06, metalness: 0.0, normalMap: rippleTex(), normalScale: new THREE.Vector2(0.08, 0.08), envMapIntensity: 1.0, clearcoat: 0.6, clearcoatRoughness: 0.08 }));
      { const wm = this.water.material as THREE.MeshPhysicalMaterial, n2 = rippleTex(91); n2.repeat.set(97, 31); n2.rotation = -0.9; wm.normalMap!.repeat.set(230, 69); wm.normalMap!.rotation = 0.55;
        wm.clearcoatNormalMap = n2; wm.clearcoatNormalScale = new THREE.Vector2(0.12, 0.12); this.water2 = n2; } this.water.position.set(...D([0, -0.25, -211])); this.water.receiveShadow = true; G.add(this.water);
      // a pedra onde ele senta (topo plano a 0,45 m) e pedras da margem
      { const g = rockGeo(777, 0.95, [1.15, 0.62, 0.95], 0.18), p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > ROCK_TOP) p.setY(i, ROCK_TOP); g.computeVertexNormals(); add(g, Mrock, M("D", 0.15, 0, 0.05)); }
      for (let i = 0; i < 18; i++) { const x = -14 + r() * 28, z = -1.6 + r() * 2.6; if (Math.abs(x) < 1.6) continue; add(rockGeo(800 + i, 0.15 + r() * 0.4), Mrock, M("D", x, hD(x, z) + 0.02, z, r() * 6)); }
      const place: Record<string, THREE.Matrix4[]> = {};
      for (let i = 0; i < 260; i++) { const x = -160 + r() * 320, z = -130 - Math.pow(r(), 0.7) * 90; const sc = 0.32 + r() * 0.22; (place["fir_tree_01"] ??= []).push(M("D", x, -0.6 + 1.6 * smooth((-(z + 330) + 110) / 40) + 1.4 * Math.sin(x * 0.03) - 0.1, z, r() * 6.28, [sc, sc, sc])); }
      firRing("D", place, 300, 6, 90, 0, 8, hD, (x, z) => z < 5 || (Math.abs(x) < 6 && z < 9));
      for (let i = 0; i < 80; i++) { const x = -18 + r() * 36, z = 0.4 + r() * 8; if (Math.abs(x) < 1.4 && z < 2.5) continue; (place[r() < 0.5 ? "grass_medium_02" : "shrub_03"] ??= []).push(M("D", x, hD(x, z), z, r() * 6.28, [0.5, 0.5, 0.5])); }
      impostors(G, place, new THREE.Color(0.78, 0.8, 0.84));
    }

    // ================= E: o mirante (cena 2): a beira do penhasco e as camadas de montanha =================
    {
      const G = this.G.E, add = adder(G);
      { const g = new THREE.PlaneGeometry(120, 60, 120, 60).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i) + 24; p.setY(i, smooth((z - 2) / 20) * (0.8 * Math.sin(x * 0.2) + 0.6) + 0.03 * Math.sin(x * 2.7) * Math.sin(z * 3.1)); } g.computeVertexNormals(); add(g, Mgrass, M("E", 0, 0, 24), false); }
      // a face do penhasco (rocha) descendo da beira em z = -6
      { const g = new THREE.PlaneGeometry(120, 90, 120, 60), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, 1.4 * Math.sin(x * 0.6 + y * 0.3) + 0.7 * Math.sin(x * 1.7 - y * 0.9) - 0.04 * (45 - y)); } g.computeVertexNormals();
        add(g, pbr("rock_face_03", 12, { color: new THREE.Color(0.85, 0.82, 0.8) }), M("E", 0, -45, -6.1), false); }
      for (let i = 0; i < 22; i++) { const x = -20 + i * 1.9 + r(), z = -5.6 - r() * 0.6; add(rockGeo(900 + i, 0.3 + r() * 0.5, [1.2, 0.6, 1]), pbr("rock_face_03", 1), M("E", x, 0.0, z, r() * 6)); }
      // o vale e 5 camadas de cristas (a névoa azul faz as camadas)
      add(new THREE.PlaneGeometry(4000, 3000).rotateX(-Math.PI / 2), Mground, M("E", 0, -90, -1400), false);
      // 6 camadas de serra: faixas recortadas (perfil de crista em várias escalas), cada vez mais longe e mais azul
      for (let ring = 0; ring < 6; ring++) { const g = new THREE.PlaneGeometry(5000, 1, 400, 1), pp = g.attributes.position, ph = r() * 9, hgt = 70 + ring * 45;
        for (let j = 0; j < pp.count; j++) { const x = pp.getX(j), top = pp.getY(j) > 0;
          const prof = hgt * (0.55 + 0.3 * Math.sin(x * 0.004 + ph) + 0.12 * Math.sin(x * 0.013 + 2 * ph) + 0.05 * Math.sin(x * 0.041 + ph));
          pp.setY(j, top ? prof : -300); pp.setZ(j, (r() - 0.5) * 6); }
        g.computeVertexNormals();
        const col = new THREE.Color("#2f4a3a").lerp(new THREE.Color("#7f9cc4"), ring / 5);
        add(g, new THREE.MeshBasicMaterial({ color: col, fog: true }), M("E", (r() - 0.5) * 200, -90, -180 - ring * 170), false); }
      const place: Record<string, THREE.Matrix4[]> = {};
      for (let i = 0; i < 70; i++) { const x = (r() < 0.5 ? -1 : 1) * (7 + r() * 30), z = -4 + r() * 40; const sc = 0.3 + r() * 0.2; (place["fir_tree_01"] ??= []).push(M("E", x, 0, z, r() * 6.28, [sc, sc, sc])); }
      for (let i = 0; i < 26; i++) { const x = -60 + r() * 120, z = -110 - r() * 80; const sc = 0.5; (place["fir_tree_01"] ??= []).push(M("E", x, -90, z, r() * 6.28, [sc, sc, sc])); }
      for (let i = 0; i < 60; i++) { const x = -14 + r() * 28, z = -5.2 + r() * 10; if (z > -5.5 && z < -3.6 && Math.abs(x) < 6) continue; (place[r() < 0.5 ? "grass_medium_02" : "shrub_03"] ??= []).push(M("E", x, 0, z, r() * 6.28, [0.45, 0.45, 0.45])); }
      impostors(G, place, new THREE.Color(0.85, 0.86, 0.86));
    }

    // ================= objetos na mão (lata, vara, linha, chapéu, a água caindo) =================
    { const metal = new THREE.MeshStandardMaterial({ color: "#a8acb2", roughness: 0.35, metalness: 0.85 });
      const can = new THREE.Group(); can.add(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.24, 18).translate(0, -0.2, 0), metal), new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.008, 6, 18, Math.PI), metal));
      (can.children[1] as THREE.Mesh).position.y = -0.08;
      const hat = new THREE.Group(), hm = new THREE.MeshStandardMaterial({ color: "#9a7444", roughness: 0.9 }); hat.add(new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.018, 24), hm), new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.13, 18).translate(0, 0.07, 0), hm), new THREE.Mesh(new THREE.CylinderGeometry(0.132, 0.132, 0.03, 18).translate(0, 0.025, 0), new THREE.MeshStandardMaterial({ color: "#4a3420", roughness: 0.9 })));
      const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.014, 1, 6).translate(0, 0.5, 0), new THREE.MeshStandardMaterial({ color: "#3a2a1a", roughness: 0.5 }));
      const line = new THREE.Mesh(new THREE.CylinderGeometry(0.0025, 0.0025, 1, 4).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ color: "#e8e8f0", transparent: true, opacity: 0.6 }));
      const pour = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.035, 1, 8).translate(0, 0.5, 0), new THREE.MeshPhysicalMaterial({ color: "#cfe4ff", roughness: 0.05, transmission: 0.3, transparent: true, opacity: 0.55, depthWrite: false }));
      for (const o of [can, hat, rod, line, pour]) { o.visible = false; o.traverse((m) => { (m as THREE.Mesh).castShadow = true; }); R.add(o); }
      line.layers.set(NOINK); pour.layers.set(NOINK);
      this.props = { can, hat, rod, line, pour }; }
    // a nuvem escura (8c: colada atrás da caminhonete; 12: ao longe, ainda roncando)
    this.darkCloud = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.55), new THREE.MeshBasicMaterial({ map: darkCloudTex(), transparent: true, depthWrite: false, fog: false, color: new THREE.Color(0.5, 0.5, 0.58) }));
    this.cloudGlow = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.55), new THREE.MeshBasicMaterial({ map: ctex("nuvemluz31b", 256, 140, (g) => { const gr = g.createRadialGradient(128, 80, 4, 128, 80, 110); gr.addColorStop(0, "rgba(230,220,255,1)"); gr.addColorStop(0.4, "rgba(170,150,255,0.4)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 140); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
    for (const m of [this.darkCloud, this.cloudGlow]) { m.layers.set(NOINK); m.visible = false; m.renderOrder = 2; R.add(m); }
    R.add(this.fireL); this.sky2.layers.set(NOINK); this.sky2.renderOrder = -9; this.sky2.frustumCulled = false; R.add(this.sky2);

    // ================= os raios (geometria pronta, ligados por quadro) =================
    BOLTS31.forEach((b, i) => {
      // os extremos do raio por quadro (o arco da janela acompanha o carro andando)
      let ends = (_t: number): [THREE.Vector3, THREE.Vector3] => [V(...W(b.set, b.top)), V(...W(b.set, b.hit))], gs = 2.4;
      if (b.car && i === 1) { const tz = TREE7[2]; ends = () => [V(...W("C", [TREE7[0] - 8, 46, tz - 26])), V(...W("C", [TREE7[0], 7.5, tz]))]; gs = 3; }
      if (b.car && i === 2) { ends = (tt) => [V(...W("C", carL(tt, [-1.45, 1.22, -1.35]))), V(...W("C", carL(tt, [-0.55, 0.82, 0.3])))]; gs = 0.35; }
      if (b.gs !== undefined) gs = b.gs;   // vem de fora (o clarão da árvore, fora do quadro) e entra pela janela até o ombro
      const short = !!b.arc, full = boltTex(b.seed, true, short), core = boltTex(b.seed, false, short);
      const card = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: full, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide }));
      const glow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: impactTex(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
      for (const m of [card, glow]) { m.layers.set(NOINK); m.visible = false; m.renderOrder = 8; m.frustumCulled = false; R.add(m); }
      this.bolts.push({ card, glow, full, core, b, ends, gs });
    });

    // ================= a chuva: três camadas presas à câmera =================
    this.rainMat = new THREE.MeshBasicMaterial({ map: rainTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, opacity: 0.0 });
    for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), this.rainMat.clone()); m.layers.set(NOINK); m.renderOrder = 10; m.visible = false; R.add(m); this.rain.push(m); }
  }

  /** o sedã (V27/V29) pintado de verde-escuro do parque, sem logo; interior simples, janela do motorista aberta */
  private makeCar(color: string): CarParts {
    const g = new THREE.Group(), env = ASSETS!.night;
    const paint = new THREE.MeshPhysicalMaterial({ color, metalness: 0.35, roughness: 0.35, clearcoat: 1.0, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 0.18, side: THREE.DoubleSide });
    const trim = new THREE.MeshStandardMaterial({ color: "#0c0d0f", roughness: 0.5, side: THREE.DoubleSide }), dash = new THREE.MeshStandardMaterial({ color: "#1d1e22", roughness: 0.6 }), seat = new THREE.MeshStandardMaterial({ color: "#4a3a2a", roughness: 0.95 });
    const glass = new THREE.MeshPhysicalMaterial({ color: "#1a2330", roughness: 0.04, envMap: env, envMapIntensity: 0.12, transparent: true, opacity: 0.18, depthWrite: false, side: THREE.DoubleSide });
    const heads = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 2.5, 2.2) }), tail = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.2, 0.08, 0.06) });
    const MAP: Record<string, THREE.Material> = { paint, trim, glass, lens_front: heads, lens_rear: tail, chrome: new THREE.MeshPhysicalMaterial({ color: "#d4d8de", metalness: 1, roughness: 0.15, envMap: env, envMapIntensity: 0.25 }),
      plate: new THREE.MeshStandardMaterial({ color: "#e8e8e2", roughness: 0.5 }), tire: new THREE.MeshStandardMaterial({ color: "#121214", roughness: 0.92 }), rim: new THREE.MeshPhysicalMaterial({ color: "#7d838b", metalness: 1, roughness: 0.3, envMap: env, envMapIntensity: 0.2 }) };
    const dress = (src: THREE.Object3D) => { const o = src.clone(true); o.traverse((m) => { const me = m as THREE.Mesh; if (!me.isMesh) return;
      const mats = (Array.isArray(me.material) ? me.material : [me.material]).map((mm) => MAP[mm.name] ?? trim);
      me.material = mats.length === 1 ? mats[0] : mats; me.castShadow = true; me.receiveShadow = true;
      if (mats.every((mm) => mm === glass)) { me.layers.set(NOINK); me.renderOrder = 5; } }); return o; };
    g.add(dress(this.kit.carro));
    const c = new Batch(), x0 = -0.88, x1 = 0.88, belt = 0.95;
    c.add(boxGeo(V(x0 + 0.04, 0.6, -0.98), V(x1 - 0.04, belt - 0.02, -0.55)), dash);
    c.add(boxGeo(V(x0 + 0.05, 0.27, -1.0), V(x1 - 0.05, 0.3, 1.8)), new THREE.MeshStandardMaterial({ color: "#1a1a1d", roughness: 1 }));
    for (const sx of [-0.4, 0.4]) { c.add(new THREE.BoxGeometry(0.52, 0.16, 0.5), seat, new THREE.Matrix4().makeTranslation(sx, 0.47, 0.5)); c.add(new THREE.BoxGeometry(0.5, 0.7, 0.12).rotateX(-0.22), seat, new THREE.Matrix4().makeTranslation(sx, 0.86, 0.86)); }
    const wq = new THREE.Matrix4().makeRotationX(-0.45).setPosition(-0.4, 0.93, -0.38);
    c.add(new THREE.TorusGeometry(0.19, 0.022, 10, 36), trim, wq);
    c.build(g);
    // os mostradores do painel: luz âmbar fraca (o rosto do motorista ganha essa luz)
    const inst = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.08), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 0.9, 0.35) })); inst.position.set(-0.4, 0.9, -0.6); inst.rotation.x = -0.4; inst.layers.set(NOINK); g.add(inst);
    this.dashL.position.set(-0.4, 1.05, -0.35); g.add(this.dashL); this.carFill.position.set(-1.6, 1.4, 0.4); g.add(this.carFill);
    const wheels: THREE.Object3D[] = [];
    for (const sx of [-1, 1]) for (const zz of [-1.4, 1.4]) { const w = new THREE.Group(); w.position.set(sx * 0.78, 0.33, zz); const rr = dress(this.kit.roda); if (sx < 0) rr.rotation.y = Math.PI; w.add(rr); g.add(w); wheels.push(w); }
    const spots: THREE.SpotLight[] = [];
    for (const s of [-1, 1]) { const L = new THREE.SpotLight("#fff2d6", 150, 40, 0.45, 0.55, 1.2); L.position.set(s * 0.62, 0.7, -2.35); L.target.position.set(s * 0.7, 0, -28); g.add(L, L.target); spots.push(L); }
    return { g, wheels, heads, spots };
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, shot = shotAt(t), sc = shot.scene, set = shot.set;
    const c = cam31(t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.near = 0.02; cam.far = 3000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    for (const k of Object.keys(this.G) as SetId[]) this.G[k].visible = k === set;

    // ---- luz ----
    const { L, to: L2, u: lu } = lightAt31(t), As = ASSETS!;
    const dir = V(...L.dir).normalize();
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    this.sun.position.copy(focus).addScaledVector(dir, 80); this.sun.target.position.copy(focus);
    const s = this.sun.shadow.camera; s.left = -12; s.right = 12; s.top = 12; s.bottom = -12; s.near = 1; s.far = 200; s.updateProjectionMatrix();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI;
    // a grua alta da cena 9 vê muito chão de mata (escuro de cima): mais luz enquanto a câmera está alta
    if (sc === 9) { const hk = clamp01((cam.position.y - 3) / 14); this.sun.intensity *= 1 + 0.9 * hk; this.hemi.intensity *= 1 + 0.6 * hk; }
    const env = As.hdr[L.hdr], envTo = L2 ? As.hdr[L2.hdr] : env;
    scene.background = new THREE.Color("#000000"); scene.backgroundIntensity = 1;
    { const sm = this.sky.material as THREE.MeshBasicMaterial; if (sm.map !== env) { sm.map = env; sm.needsUpdate = true; } sm.color.setRGB(...L.skyTint); this.sky.position.copy(cam.position); this.sky.rotation.y = L.rot; }   // tempestade: a massa de nuvens do HDRI (+x) na frente da câmera (-z)
    { const sm = this.sky2.material as THREE.MeshBasicMaterial; this.sky2.visible = !!L2 && lu > 0.001; if (L2) { if (sm.map !== envTo) { sm.map = envTo; sm.needsUpdate = true; } sm.color.setRGB(...L2.skyTint); sm.opacity = lu; this.sky2.position.copy(cam.position); this.sky2.rotation.y = L2.rot; } }
    const envNow = L2 && lu > 0.5 ? envTo : env;
    scene.environment = L.envI > 0 ? envNow : null; scene.environmentIntensity = L.envI;
    scene.fog = new THREE.Fog(L.fog[0], set === "E" ? 60 : L.fog[1], set === "E" ? 1500 : L.fog[2]);
    CHAR.uCharTint.value.set(...L.char); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);
    if (this.water) { const wm = this.water.material as THREE.MeshPhysicalMaterial; if (wm.envMap !== envNow) { wm.envMap = envNow; wm.needsUpdate = true; } wm.envMapIntensity = L.hdr === "storm" ? 0.2 : L.hdr === "dusk" ? 0.85 : 0.6;
      wm.normalMap!.offset.set(t * 0.004, t * 0.007); if (this.water2) this.water2.offset.set(-t * 0.006, t * 0.003); }

    // ---- o raio e o flash (luz na cena; nunca véu branco) ----
    const bt = boltAt(t);
    this.bolts.forEach((o) => {
      const on = o.b.scene === sc && boltVisible(t, o.b), d = Math.round(t * FPS) - Math.round(o.b.t * FPS);
      o.card.visible = on; const ge = o.b.scene === sc && d >= 0 && d < 4; o.glow.visible = ge;
      if (!on && !ge) return;
      const [top, hit] = o.ends(t), axis = top.clone().sub(hit), L = axis.length(); axis.normalize();
      if (on) {   // o cartão gira no eixo do raio para olhar a câmera
        const mid = top.clone().add(hit).multiplyScalar(0.5), toC = cam.position.clone().sub(mid); toC.addScaledVector(axis, -toC.dot(axis)).normalize();
        const xA = axis.clone().cross(toC).normalize(); this.m4.makeBasis(xA, axis, toC);
        o.card.position.copy(mid); o.card.quaternion.setFromRotationMatrix(this.m4); o.card.scale.set(L * (BW / BH), L, 1);
        const mt = o.card.material as THREE.MeshBasicMaterial, tex = d === 0 ? o.full : o.core; if (mt.map !== tex) { mt.map = tex; mt.needsUpdate = true; }
        mt.color.setScalar(d === 0 ? 3.2 : 2.2);   // acima de 1: o bloom acende o canal (o núcleo é fino; a tela não fica branca)
      }
      if (ge) { const k = FLASH_ENV[d]; o.glow.position.copy(hit).addScaledVector(axis, 0.05 * o.gs); o.glow.quaternion.copy(cam.quaternion); o.glow.scale.setScalar(o.gs * (0.7 + 0.5 * k));
        (o.glow.material as THREE.MeshBasicMaterial).color.setScalar(1.6 * k); }
    });
    this.flashL.intensity = 0; this.skyFlash.intensity = 0;
    if (bt && bt.b.scene === sc) {
      const [top0, hit0] = this.bolts[bt.i].ends(t);
      const b0 = bt.b, lowP = bt.i === 2 ? V(...W("C", carL(t, [-0.5, 1.4, 0.0]))) : hit0.clone().lerp(top0, 6 / Math.max(6, top0.distanceTo(hit0)));
      this.flashL.position.copy(lowP); this.flashL.intensity = (bt.i === 2 ? 25 : b0.fl ?? 520) * bt.k; this.flashL.distance = bt.i === 2 ? 6 : b0.fd ?? 90;
      this.skyFlash.intensity = (bt.i === 2 ? 0.6 : b0.sky ?? 1.6) * bt.k;
      const boost = bt.i === 2 ? 1.6 : b0.sky ?? 1.6;
      (this.sky.material as THREE.MeshBasicMaterial).color.setRGB(...(L.skyTint.map((v) => v * (1 + boost * bt.k)) as V3));
    }

    // ---- A ----
    this.scorch.visible = set === "A" && sc === 1 && t > BOLTS31[0].t;
    (this.cloudSprite.material as THREE.MeshBasicMaterial).color.setScalar(sc === 1 ? 1.4 * cloudGlow1(t) : 0);
    this.charFill.intensity = 0;
    if (sc === 1) { this.charFill.position.set(...A([0.6, 1.6, 1.4])); this.charFill.intensity = 2.6; }
    else if (L.fill > 0 && sc !== 7) { const tc = cam.position.clone().sub(focus); tc.y = 0; tc.normalize(); this.charFill.position.copy(focus).addScaledVector(tc, 1.5).add(V(0, 0.6, 0)); this.charFill.intensity = L.fill; }

    // ---- B: a guarita acesa por dentro, o fogo da torre ----
    this.hutL.intensity = set !== "B" ? 0 : sc === 8 && t < 35.0 ? 7 : sc === 5 ? 5 : sc === 6 ? 3 : 1.5;
    this.fireL.intensity = 0;
    const flick = (k: number) => 0.75 + 0.25 * Math.sin(t * 23 + k) * Math.sin(t * 13.7 + 2 * k);
    const towerFire = sc === 6 && t > 23.5 ? smooth((t - 23.5) / 1.4) : 0;
    if (towerFire > 0) { this.fireL.position.set(...B([TOWER[0], 9.2, TOWER[2] + 1.2])); this.fireL.distance = 30; this.fireL.intensity = 160 * towerFire * flick(0); }
    const hairFire = sc === 8 && t > N.cabelo && t < 34.6 ? clamp01((t - N.cabelo) / 0.2) * (1 - smooth((t - 34.1) / 0.5)) : 0;
    if (hairFire > 0 && SPOTS31.head === undefined) { /* o cast põe a cabeça */ }

    // ---- C: o carro (cena 7 à noite; 8c de dia, bem à frente) ----
    if (set === "C") { const p = sc === 8 ? carPos8(t) : carPos(t); this.car.g.position.set(...C(p)); this.car.g.rotation.y = SETS.C.yaw; const roll = p[2] / 0.33; this.car.wheels.forEach((w) => (w.rotation.x = roll));
      const night = sc === 7; this.dashL.intensity = night ? 1.1 : 0; this.carFill.intensity = night ? 8.0 : 0; this.car.spots.forEach((L0) => (L0.intensity = night ? 150 : 0)); } else { this.dashL.intensity = 0; this.carFill.intensity = 0; }

    // ---- a nuvem escura ----
    this.darkCloud.visible = this.cloudGlow.visible = false;
    if (sc === 8 && set === "C") { const p = C(carPos8(t)); this.darkCloud.visible = true; this.darkCloud.position.set(p[0] + 0.5, p[1] + 7.5, p[2] - 3); this.darkCloud.scale.setScalar(13); this.darkCloud.quaternion.copy(cam.quaternion); }
    if (sc === 12) { const p = D([60, 30, 220]); this.darkCloud.visible = this.cloudGlow.visible = true; this.darkCloud.position.set(...p); this.darkCloud.scale.setScalar(150); this.darkCloud.quaternion.copy(cam.quaternion);
      this.cloudGlow.position.set(p[0], p[1] + 5, p[2] + 2); this.cloudGlow.scale.setScalar(120); this.cloudGlow.quaternion.copy(cam.quaternion);
      const u = t - 57.0, gk = u < 0 ? 0 : 0.6 * Math.max(0, Math.sin(u * 2.1)) ** 2 * (u < 3 ? 1 : 0.5); (this.cloudGlow.material as THREE.MeshBasicMaterial).color.setScalar(gk); }

    // ---- chuva ----
    const rk = rainAt(t);
    this.rain.forEach((m, i) => { m.visible = rk > 0.01; if (!m.visible) return; const d = [1.6, 3.2, 6.0][i], h = 2 * d * Math.tan((cam.fov * Math.PI) / 360), w = h * (1080 / 1920);
      const fw = V(0, 0, -1).applyQuaternion(cam.quaternion); m.position.copy(cam.position).addScaledVector(fw, d); m.quaternion.copy(cam.quaternion); m.scale.set(w * 1.2, h * 1.2, 1);
      const mt = m.material as THREE.MeshBasicMaterial; mt.opacity = rk * [0.45, 0.6, 0.7][i] * (1 + 0.8 * (bt?.k ?? 0)); const map = mt.map!; map.repeat.set(1.2 + i * 0.6, 1 + i * 0.5); map.offset.set(0.13 * i, (t * (2.6 - 0.5 * i)) % 1); });

    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(L.stage, camInfo);
    const st: Stage = { places: [], fx: [] };
    ep31(camInfo, t, st);
    // fumaça: do chapéu (cena 1), das sobrancelhas e do relógio (cena 7)
    // fumaça (revisão do pente fino): fiapos macios que nascem, crescem e somem (opacidade em degraus no cache), empurrados
    // 0,3 m para trás do personagem (longe da câmera: o desenho dele cobre) e levados para o lado; nunca bolhas na frente do rosto
    const smoke = (x: number, y: number, z: number, k: number, n: number, key: string, sz = 0.16, col = "rgba(150,145,160,0.75)", rise = 0.55, back = 0.3) => {
      const bx = x - cam.position.x, bz = z - cam.position.z, bl = Math.hypot(bx, bz) || 1, ux = bx / bl, uz = bz / bl;
      for (let i = 0; i < n; i++) {
        const u = (t * 0.7 + i / n) % 1, a = Math.round(4 * k * Math.sin(Math.PI * u) ** 1.3) / 4; if (a <= 0) continue;
        const side = 0.1 * u + 0.035 * Math.sin(i * 2.3 + t * 1.7), q: V3 = [x + ux * back + right.x * side, y + rise * u, z + uz * back + right.z * side];
        const sc = sz * (0.55 + 1.5 * u) * (0.6 + 0.4 * k), kk = `${key}|${a}`;
        st.fx.push({ key: kk, cw: 256, ch: 256, draw: (p) => fxWisp(p, col, a), x: q[0], y: q[1], z: q[2], w: sc, h: sc * 1.35, soft: true });
      } };
    if (sc === 1) { const k = hatSmoke1(t); if (k > 0) { const q = A([0.0, t >= N.caiu && t < 1.3 ? 1.45 : 1.85, 0.05]); smoke(q[0], q[1], q[2], k, 7, "fumo31"); const g2 = A([BOLTS31[0].hit[0], 0.1, BOLTS31[0].hit[2]]); smoke(g2[0], g2[1], g2[2], k, 6, "fumo31", 0.3); } }
    if (sc === 7 && t > N.ele) { const k = clamp01((t - N.ele) / 0.4); const hd = C(carL(t, [-0.4, 1.42, 0.42])); if (t > N.queimou - 0.3) smoke(hd[0], hd[1], hd[2], 0.6 * k, 5, "fumo31b", 0.1);
      const w = C(watch7(t)); if (t > 31.6) smoke(w[0], w[1] + 0.03, w[2], clamp01((t - 31.6) / 0.4), 9, "fumo31c", 0.15, "rgba(225,222,235,0.95)", 0.3); }   // o relógio fumegando, na mão apoiada na porta
    // fogo: chamas em cartões (núcleo amarelo, borda laranja) que tremem e sobem
    const flame = (x: number, y: number, z: number, k: number, n: number, sz: number, key: string, spread = 0.1) => { for (let i = 0; i < n; i++) { const u = (t * 1.7 + i / n) % 1, ph = i * 2.39;
      const q: V3 = [x + spread * Math.sin(ph * 3.1) + 0.03 * Math.sin(t * 9 + ph), y + 0.5 * sz * u, z + spread * 0.6 * Math.cos(ph * 2.3)], ss = sz * k * (1 - 0.6 * u) * (0.8 + 0.2 * Math.sin(t * 17 + ph));
      const v = i % 3;
      st.fx.push({ key: key + "o" + v, cw: 256, ch: 256, draw: (pp) => flameDraw(pp.g, v, "255,110,25", 0.85), x: q[0], y: q[1] + 0.2 * ss, z: q[2], w: ss * 0.8, h: ss * 1.6, soft: true });
      st.fx.push({ key: key + "i" + v, cw: 256, ch: 256, draw: (pp) => flameDraw(pp.g, v, "255,232,150", 1), x: q[0], y: q[1] + 0.05 * ss, z: q[2], w: ss * 0.42, h: ss * 0.95, soft: true }); } };
    if (towerFire > 0) {
      // o fogo nasce no topo (onde o raio bateu) e desce pelas 4 águas do telhado; chamas de 1 a 2,6 m, brilho grande, fagulhas subindo
      for (let i = 0; i < 26; i++) { const a = i * 2.39996 + 0.3, rr = 0.15 + 1.75 * ((i * 0.618) % 1), reach = clamp01((t - 23.5) / 1.0) * 2.0;
        if (rr > reach) continue; const k = towerFire * smooth((reach - rr) / 0.5), q = B([TOWER[0] + Math.cos(a) * rr, 10.2 - (rr / 2.05) * 1.25, TOWER[2] + Math.sin(a) * rr]);
        flame(q[0], q[1] - 0.1, q[2], k, 2, 1.0 + 1.6 * ((i * 0.37) % 1), "fogo31", 0.25); }
      const c0 = B([TOWER[0], 10.0, TOWER[2]]);
      st.fx.push({ key: "fogo31h", cw: 256, ch: 256, draw: (pp) => fxGlow(pp, "rgba(255,130,40,0.55)"), x: c0[0], y: c0[1], z: c0[2], w: 7.5 * towerFire * flick(2), h: 6 * towerFire * flick(2), soft: true });
      for (let i = 0; i < 18; i++) { const u = (t * 0.6 + i / 18) % 1, a = i * 1.7; st.fx.push({ key: "brasa31", cw: 256, ch: 256, draw: (pp) => fxGlow(pp, "rgba(255,200,90,1)"),
        x: c0[0] + Math.cos(a) * (0.4 + 1.6 * u) + 0.3 * Math.sin(t * 3 + i), y: c0[1] + 0.5 + 5 * u, z: c0[2] + Math.sin(a) * (0.4 + 1.6 * u), w: 0.09 * towerFire * (1 - u), h: 0.09 * towerFire * (1 - u), soft: true }); }
      smoke(c0[0], c0[1] + 1.8, c0[2], towerFire, 10, "fumo31d", 2.8, "rgba(60,58,70,0.7)", 5); }
    if (hairFire > 0 && SPOTS31.head) { const h = SPOTS31.head; flame(h[0], h[1] + 0.02, h[2], hairFire, 8, 0.45, "fogo31b", 0.12); this.fireL.position.set(h[0], h[1] + 0.2, h[2] + 0.3); this.fireL.distance = 5; this.fireL.intensity = 6 * hairFire * flick(1); }
    if (sc === 8 && t >= 34.4 && t < 35.0 && SPOTS31.head) { const h = SPOTS31.head; smoke(h[0], h[1] + 0.05, h[2], 1, 5, "fumo31e", 0.18); }
    if (sc === 6 && SPOTS31.legs) { const l = SPOTS31.legs; smoke(l[0], l[1], l[2], clamp01((t - 26.9) / 0.3), 6, "fumo31f", 0.16, "rgba(170,165,180,0.85)", 0.5); }
    if (sc === 10 && t > 48.45 && SPOTS31.hat) { const h = SPOTS31.hat; smoke(h[0], h[1] + 0.3, h[2], clamp01((t - 48.45) / 0.3), 8, "fumo31g", 0.22, "rgba(200,196,210,0.7)", 0.7); }
    if (sc === 11 && t < 54.2 && SPOTS31.hat) { const h = SPOTS31.hat; smoke(h[0], h[1] + 0.06, h[2], 1 - smooth((t - 53.4) / 0.8), 7, "fumo31g", 0.18, "rgba(190,185,200,0.85)", 0.5); }
    // a água da lata: o fio + respingos que brilham
    if (PROPS31.pour) { const { a, b } = PROPS31.pour; for (let i = 0; i < 5; i++) { const u = (t * 3 + i / 5) % 1; st.fx.push({ key: "gota31", cw: 256, ch: 256, draw: (pp) => fxGlow(pp, "rgba(210,232,255,0.9)"), x: a[0] + (b[0] - a[0]) * u, y: a[1] + (b[1] - a[1]) * u, z: a[2] + (b[2] - a[2]) * u, w: 0.05, h: 0.07, soft: true }); } }
    // os objetos na mão
    { const P = this.props, seg = (m: THREE.Object3D, s0?: { a: V3; b: V3 }) => { m.visible = !!s0; if (!s0) return; const va = V(...s0.a), vb = V(...s0.b), d = vb.clone().sub(va), Ln = d.length();
        m.position.copy(va); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); m.scale.set(1, Ln, 1); };
      seg(P.rod, PROPS31.rod); seg(P.line, PROPS31.line); seg(P.pour, PROPS31.pour);
      P.can.visible = !!PROPS31.can; if (PROPS31.can) { P.can.position.set(...PROPS31.can.p); P.can.rotation.set(0, 0, PROPS31.can.tilt); }
      P.hat.visible = !!PROPS31.hat; if (PROPS31.hat) { P.hat.position.set(...PROPS31.hat.p); P.hat.rotation.set(PROPS31.hat.tilt, 0.3, 0); } }
    CLOUD.uCamWorld.value.copy(cam.matrixWorld); CLOUD.uCloud.value.set(0, 0, 0, 0.035);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0; const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++); const [w, hh, kk] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, hh, kk, p.draw); a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2);
      a.mesh.castShadow = true; used.push(a);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    let fi = 0; const fused: Fx[] = [];
    for (const p of st.fx) {
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y, p.z), Math.max(p.w, p.h)))) continue;
      const e2 = this.fx(fi++); e2.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw); e2.use(!!p.soft); e2.mesh.visible = true;
      e2.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) e2.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0); else { e2.mesh.quaternion.copy(cam.quaternion); e2.mesh.rotateZ(p.rot ?? 0); }
      e2.mesh.scale.set(p.w, p.h, 1); fused.push(e2);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const e3 of fused) e3.bind();
    void smooth;
    return focus;
  }
  reapply() { /* uma camada só */ }
}
