// Vídeo 35 "Ela caiu três mil metros presa na cadeira": o mundo 3D (§14: PBR com texturas CC0 do Poly Haven, avião e cabine modelados
// no Blender em projeto_videos3d/blender/aviao35.py; só os personagens são desenhados).
// S: céu da tempestade + tapete de copas da Amazônia (rio cor de chá), o avião partindo, a fileira caindo, chuva, raios, nuvens.
// C: a cabine (casco, painéis, janelas, bagageiros, luzes); a fileira dela é puxada pelo rasgo na parede.
// F: o chão da mata (troncos, raízes, samambaias, cipós, 3 camadas de copa, fachos de sol, a fileira virada).
// R: o riacho cor de chá entre barrancos, a lembrança do pai, a noite com vaga-lumes, a cabana dos lenhadores e o barco.
// Verde só no detalhe: luz dourada, troncos marrons, água âmbar, o vestido amarelo é o destaque. Sombras nunca pretas.
import * as THREE from "three";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { staticFile } from "remotion";
import { Kit, V, Batch, boxGeo, quad } from "./build";
import { ctex, rng, cloudHD } from "./paint";
import { CHAR } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep35 } from "./cast35";
import {
  FPS, N, SETS, SetId, W, shotAt, cam35, rollAt, smooth, clamp01, planeAt, searchPlaneAt, seatS, seatF, LAND, BREAK, ROW_L, ROW_R, rowZ, HER_ROW, riverH,
  tearAt, herRowC, flashAt, nightAt, burstAt, LAYERS, FALL_HOLE, crownFit, rx, BANK_Y, PAI, leafAt, HUT, STEP, SLEEP, boatAt, julAt, JUL_F, type V3, type LightName,
} from "./f35";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
type HdrKey = "overcast" | "day" | "dusk" | "night";
let ASSETS: { tex: Record<string, Tex>; hdr: Record<HdrKey, THREE.Texture>; imp: Record<string, Imp>; plane: THREE.Group; cabin: THREE.Group } | null = null;
const TEXS: [string, string][] = [["bark_brown_02", "juliane"], ["forest_leaves_02", "juliane"], ["brown_mud_leaves_01", "juliane"], ["forest_ground_04", "juliane"], ["brown_planks_04", "raio"]];
const IMPS = ["fern_02", "shrub_01", "shrub_03", "island_tree_02", "tree_small_02", "dead_tree_trunk", "grass_medium_02"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const tl = new THREE.TextureLoader(), hl = new HDRLoader(), gl = new GLTFLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const hdr = (f: string) => hl.loadAsync(staticFile(f)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; });
    kitP = Promise.all([
      Promise.all(TEXS.map(([n, d]) => Promise.all([tex(`${d}/ph/${n}/${n}_diff_1k.jpg`, true), tex(`${d}/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`${d}/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      fetch(staticFile("gps/env/impostores.json")).then((r) => r.json() as Promise<Record<string, { w: number; h: number; base: number }>>).then((meta) =>
        Promise.all(Object.entries(meta).filter(([n]) => IMPS.includes(n)).map(([n, m]) =>
          tl.loadAsync(staticFile(`gps/env/${n}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [n, { tex: t, ...m }] as const; })))),
      hdr("raio/ph/kloofendal_overcast_puresky/kloofendal_overcast_puresky_2k.hdr"),
      hdr("carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_dusk_2_puresky/qwantani_dusk_2_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_night_puresky/qwantani_night_puresky_2k.hdr"),
      gl.loadAsync(staticFile("juliane/aviao35.glb")).then((g) => g.scene),
      gl.loadAsync(staticFile("juliane/cabine35.glb")).then((g) => g.scene),
    ]).then(([ts, ims, overcast, day, dusk, night, plane, cabin]) => {
      ASSETS = { tex: Object.fromEntries(ts), imp: Object.fromEntries(ims), hdr: { overcast, day, dusk, night }, plane, cabin };
      return {} as Kit;
    });
  }
  return kitP;
};

const INKC = "#1c1814";
const TAU = Math.PI * 2;
// ---------------- desenhos (canvas) ----------------
/** raio: tronco recortado com galhos, brilho branco-azulado (alpha) */
const boltTex = (seed: number) => ctex(`raio35_${seed}`, 256, 1024, (g) => {
  g.clearRect(0, 0, 256, 1024); const r = rng(900 + seed);
  const path = (x0: number, y0: number, len: number, w: number, depth: number) => {
    const pts: [number, number][] = [[x0, y0]]; let x = x0, y = y0;
    while (y < y0 + len && y < 1020) { y += 30 + r() * 40; x += (r() - 0.5) * 70; x = Math.max(20, Math.min(236, x)); pts.push([x, y]); }
    for (const [lw, col, blur] of [[w * 5, "rgba(170,190,255,0.35)", 14], [w * 2.2, "rgba(220,230,255,0.85)", 4], [w, "rgba(255,255,255,1)", 0]] as [number, string, number][]) {
      g.save(); g.filter = blur ? `blur(${blur}px)` : "none"; g.strokeStyle = col; g.lineWidth = lw; g.lineJoin = "round"; g.lineCap = "round"; g.beginPath();
      pts.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.stroke(); g.restore(); }
    if (depth < 2) for (let i = 2; i < pts.length - 2; i += 3) if (r() < 0.55) path(pts[i][0], pts[i][1], 160 + r() * 200, w * 0.5, depth + 1);
  };
  path(128, 0, 1024, 7, 0);
});
/** buraco de céu atrás do rasgo: borda de metal recortada (alpha), o meio transparente */
const tearTex = () => ctex("rasgo35", 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512); const r = rng(351), pts: [number, number][] = [];
  for (let i = 0; i < 40; i++) { const a = (i / 40) * TAU, d = 190 + (r() - 0.5) * 70 + (i % 3 === 0 ? 30 : 0); pts.push([256 + d * Math.cos(a), 256 + d * 1.15 * Math.sin(a)]); }
  g.fillStyle = "#d8d4cc"; g.fillRect(0, 0, 512, 512);
  g.globalCompositeOperation = "destination-out"; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill();
  g.globalCompositeOperation = "source-over"; g.strokeStyle = "#5a5652"; g.lineWidth = 14; g.lineJoin = "miter"; g.stroke();
  g.strokeStyle = "#a8a29a"; g.lineWidth = 5; g.stroke();
  g.globalCompositeOperation = "destination-in"; const m = g.createRadialGradient(256, 256, 200, 256, 256, 256); m.addColorStop(0, "rgba(0,0,0,1)"); m.addColorStop(0.9, "rgba(0,0,0,1)"); m.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = m; g.fillRect(0, 0, 512, 512);
});
/** o céu na janela: de dia nuvens claras; a cor da tempestade vem da cor do material */
const windowSky = () => ctex("janela35", 256, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#9cc2f0"); gr.addColorStop(0.55, "#dfe9f6"); gr.addColorStop(1, "#f4efe4"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const r = rng(77); for (let k = 0; k < 14; k++) { const x = r() * 256, y = 120 + r() * 120, rr = 20 + r() * 40, c = g.createRadialGradient(x, y, 0, x, y, rr); c.addColorStop(0, "rgba(255,255,255,0.9)"); c.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = c; g.beginPath(); g.arc(x, y, rr, 0, TAU); g.fill(); }
});
/** papéis e folhas soltas */
const paperTex = () => ctex("papel35", 64, 80, (g) => { g.fillStyle = "#f4f0e6"; g.fillRect(4, 4, 56, 72); g.strokeStyle = "#a8a298"; g.lineWidth = 2; for (let y = 18; y < 70; y += 9) { g.beginPath(); g.moveTo(12, y); g.lineTo(52, y); g.stroke(); } });
const leafTex = (k: number) => ctex(`folha35_${k}`, 96, 128, (g) => {
  g.clearRect(0, 0, 96, 128);
  const col = ["#c8a23a", "#a8782c", "#8a9a3a", "#d0742a", "#6a7a2a"][k % 5];
  g.fillStyle = col; g.strokeStyle = INKC; g.lineWidth = 4; g.beginPath(); g.moveTo(48, 6); g.bezierCurveTo(90, 40, 82, 96, 48, 122); g.bezierCurveTo(14, 96, 6, 40, 48, 6); g.fill(); g.stroke();
  g.strokeStyle = "rgba(60,40,20,0.6)"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(48, 12); g.lineTo(48, 118); g.stroke();
});
/** camada de copa vista de baixo: aglomerados de folhas com buracos de céu (alpha) */
const canopyTex = (seed: number) => ctex(`dossel35_${seed}`, 1024, 1024, (g) => {
  g.clearRect(0, 0, 1024, 1024); const r = rng(1300 + seed);
  for (let k = 0; k < 260; k++) { const x = r() * 1024, y = r() * 1024, rr = 30 + r() * 70;
    const cols = ["#4a5a24", "#5e6a2a", "#6a5a26", "#7a6a2e", "#3e4a22", "#8a7a3a"];
    g.fillStyle = cols[Math.floor(r() * cols.length)];
    for (let j = 0; j < 7; j++) { const a = r() * TAU, d = r() * rr * 0.7; g.beginPath(); g.ellipse(x + d * Math.cos(a), y + d * Math.sin(a), rr * (0.3 + r() * 0.25), rr * (0.18 + r() * 0.15), r() * 3, 0, TAU); g.fill(); } }
  g.globalCompositeOperation = "destination-out";
  for (let k = 0; k < 38; k++) { const x = r() * 1024, y = r() * 1024, rr = 25 + r() * 60, c = g.createRadialGradient(x, y, rr * 0.4, x, y, rr); c.addColorStop(0, "rgba(0,0,0,1)"); c.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = c; g.beginPath(); g.arc(x, y, rr, 0, TAU); g.fill(); }
});
/** facho de sol (gradiente vertical suave) */
const shaftTex = () => ctex("facho35", 128, 512, (g) => {
  g.clearRect(0, 0, 128, 512); const gx = g.createLinearGradient(0, 0, 128, 0); gx.addColorStop(0, "rgba(255,230,170,0)"); gx.addColorStop(0.5, "rgba(255,230,170,1)"); gx.addColorStop(1, "rgba(255,230,170,0)");
  g.fillStyle = gx; g.fillRect(0, 0, 128, 512); g.globalCompositeOperation = "destination-in"; const gy = g.createLinearGradient(0, 0, 0, 512); gy.addColorStop(0, "rgba(0,0,0,0)"); gy.addColorStop(0.2, "rgba(0,0,0,1)"); gy.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gy; g.fillRect(0, 0, 128, 512);
});
const glowTex = () => ctex("brilho35", 128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,230,1)"); gr.addColorStop(0.25, "rgba(230,255,150,0.9)"); gr.addColorStop(1, "rgba(200,255,120,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });
const moonTex = () => ctex("lua35", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,245,1)"); gr.addColorStop(0.28, "rgba(245,245,235,1)"); gr.addColorStop(0.34, "rgba(200,210,255,0.4)"); gr.addColorStop(1, "rgba(160,180,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
const ringTex = () => ctex("anel35", 128, 128, (g) => { g.clearRect(0, 0, 128, 128); g.strokeStyle = "rgba(255,240,210,0.8)"; g.lineWidth = 5; g.beginPath(); g.ellipse(64, 64, 56, 56, 0, 0, TAU); g.stroke(); });
/** seta de ar (o "Você vê": o ar segurando a cadeira) */
const arrowTex = () => ctex("seta35", 256, 128, (g) => {
  g.clearRect(0, 0, 256, 128); g.lineCap = "round"; g.lineJoin = "round";
  for (const [w, c] of [[22, INKC], [12, "#f6f2e6"]] as [number, string][]) { g.strokeStyle = c; g.fillStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(24, 92); g.quadraticCurveTo(110, 20, 200, 58); g.stroke();
    g.beginPath(); g.moveTo(226, 70); g.lineTo(178 - (w - 12), 30 - (w - 12) / 2); g.lineTo(184 - (w - 12), 88 + (w - 12) / 2); g.closePath(); g.fill(); }
});
const thatchTex = () => ctex("palha35", 512, 256, (g, r) => {
  g.fillStyle = "#b8955a"; g.fillRect(0, 0, 512, 256);
  for (let k = 0; k < 900; k++) { const x = r() * 512, y = r() * 256; g.strokeStyle = ["#9a7a42", "#c8a868", "#8a6a3a", "#d4b87a"][k % 4]; g.lineWidth = 1.5 + r() * 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 6, y + 16 + r() * 22); g.stroke(); }
  for (let y = 40; y < 256; y += 48) { g.fillStyle = "rgba(70,50,30,0.35)"; g.fillRect(0, y, 512, 5); }
});
const butterflyTex = (open: boolean) => ctex(`borboleta35_${open ? 1 : 0}`, 128, 96, (g) => {
  g.clearRect(0, 0, 128, 96); g.fillStyle = "#3a8ae0"; g.strokeStyle = INKC; g.lineWidth = 4; const w = open ? 1 : 0.35;
  for (const s of [-1, 1]) { g.beginPath(); g.ellipse(64 + s * 30 * w, 38, 30 * w, 26, s * 0.3, 0, TAU); g.fill(); g.stroke(); g.beginPath(); g.ellipse(64 + s * 20 * w, 66, 18 * w, 16, -s * 0.3, 0, TAU); g.fill(); g.stroke(); }
  g.fillStyle = INKC; g.fillRect(61, 26, 6, 52);
});
const CLOUD_STORM = { lit: "#9aa2b8", mid: "#6e7790", shade: "#4a5270" };
const CLOUD_WHITE = { lit: "#fdfaf2", mid: "#e6e8f2", shade: "#c8cce4" };
const CLOUD_GOLD2 = { lit: "#ffe0b8", mid: "#f4bfa0", shade: "#b4a0c8" };

// ---------------- luz ----------------
type Light = { envI: number; sky: string; gnd: string; hemiI: number; fog: [string, number, number]; char: V3; side: V3; fill: number;
  sunDir: V3; sunCol: string; sunI: number; hdr: HdrKey; bgI: number; cloud: string };
const LIGHTS: Record<LightName, Light> = {
  tempestade: { envI: 0.35, sky: "#8e98b6", gnd: "#4e4a4a", hemiI: 1.35, fog: ["#626c86", 140, 1500], char: [0.96, 0.97, 1.04], side: [0.86, 0.88, 1.0], fill: 0.9,
    sunDir: [-0.45, 0.62, 0.35], sunCol: "#d0d8f0", sunI: 1.8, hdr: "overcast", bgI: 0.42, cloud: "#ffffff" },
  cabine: { envI: 0.35, sky: "#ffe8cc", gnd: "#6a5a50", hemiI: 1.45, fog: ["#3a3630", 40, 300], char: [1.04, 1.0, 0.96], side: [0.9, 0.88, 1.0], fill: 0.9,
    sunDir: [-1, 0.32, 0.18], sunCol: "#fff0d8", sunI: 2.4, hdr: "overcast", bgI: 0.75, cloud: "#ffffff" },
  mata: { envI: 0.32, sky: "#ffe4b4", gnd: "#5e4630", hemiI: 1.35, fog: ["#b9a37a", 10, 95], char: [1.06, 1.0, 0.92], side: [0.86, 0.85, 1.0], fill: 1.05,
    sunDir: [0.35, 0.9, -0.25], sunCol: "#ffd69c", sunI: 3.2, hdr: "day", bgI: 0.9, cloud: "#ffffff" },
  busca: { envI: 0.45, sky: "#b8c8ff", gnd: "#5a5440", hemiI: 1.6, fog: ["#c8d2e4", 160, 1500], char: [1, 1, 1], side: [0.86, 0.86, 1], fill: 0.8,
    sunDir: [-0.3, 0.75, 0.5], sunCol: "#ffe8c8", sunI: 3.0, hdr: "day", bgI: 1.0, cloud: "#ffffff" },
  lembranca: { envI: 0.35, sky: "#ffe0b0", gnd: "#6a4a30", hemiI: 1.4, fog: ["#d0b88a", 12, 110], char: [1.08, 1.0, 0.9], side: [0.88, 0.85, 1.0], fill: 1.0,
    sunDir: [0.6, 0.5, -0.45], sunCol: "#ffc884", sunI: 3.4, hdr: "day", bgI: 0.95, cloud: "#ffffff" },
  riacho: { envI: 0.35, sky: "#ffe4b4", gnd: "#5a4430", hemiI: 1.4, fog: ["#c2aa7c", 12, 115], char: [1.06, 1.0, 0.92], side: [0.86, 0.85, 1.0], fill: 1.05,
    sunDir: [-0.5, 0.72, -0.4], sunCol: "#ffd294", sunI: 3.0, hdr: "day", bgI: 0.95, cloud: "#ffffff" },
  noite: { envI: 0.08, sky: "#4a5ca8", gnd: "#14162a", hemiI: 0.32, fog: ["#121830", 3, 30], char: [0.62, 0.68, 0.92], side: [0.78, 0.84, 1.0], fill: 1.7,
    sunDir: [0.3, 0.8, 0.4], sunCol: "#9ab0ff", sunI: 0.38, hdr: "night", bgI: 0.5, cloud: "#ffffff" },
  final: { envI: 0.45, sky: "#ffe0b8", gnd: "#6a5a3a", hemiI: 1.6, fog: ["#e6cfa8", 160, 1600], char: [1.04, 1, 0.94], side: [0.86, 0.85, 1.0], fill: 0.8,
    sunDir: [-0.15, 0.32, -0.94], sunCol: "#ffcf8a", sunI: 3.2, hdr: "dusk", bgI: 1.0, cloud: "#ffffff" },
};
const cA = new THREE.Color(), cB = new THREE.Color();
const mixHex = (a: string, b: string, u: number) => "#" + cA.set(a).lerp(cB.set(b), u).getHexString();
const mixL = (a: Light, b: Light, u: number): Light => {
  const n = (x: number, y: number) => x + (y - x) * u, v3 = (x: V3, y: V3): V3 => [n(x[0], y[0]), n(x[1], y[1]), n(x[2], y[2])];
  return { envI: n(a.envI, b.envI), sky: mixHex(a.sky, b.sky, u), gnd: mixHex(a.gnd, b.gnd, u), hemiI: n(a.hemiI, b.hemiI), fog: [mixHex(a.fog[0], b.fog[0], u), n(a.fog[1], b.fog[1]), n(a.fog[2], b.fog[2])],
    char: v3(a.char, b.char), side: v3(a.side, b.side), fill: n(a.fill, b.fill), sunDir: v3(a.sunDir, b.sunDir), sunCol: mixHex(a.sunCol, b.sunCol, u), sunI: n(a.sunI, b.sunI),
    hdr: u < 0.5 ? a.hdr : b.hdr, bgI: n(a.bgI, b.bgI), cloud: mixHex(a.cloud, b.cloud, u) };
};

// ---------------- helpers ----------------
const hash = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const M4 = (id: SetId, x: number, y: number, z: number, ry = 0, sx = 1, sy = sx, sz = sx) =>
  new THREE.Matrix4().compose(V(...W(id, [x, y, z])), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), ry), V(sx, sy, sz));
/** a fileira do Blender: clona e liga sombras */
const cloneRow = (src: THREE.Object3D) => { const o = src.clone(true); o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.traverse((m) => { if ((m as THREE.Mesh).isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private G: Record<SetId, THREE.Group> = { S: new THREE.Group(), C: new THREE.Group(), F: new THREE.Group(), R: new THREE.Group() };
  private sun = new THREE.DirectionalLight("#ffd69c", 3); private hemi = new THREE.HemisphereLight("#ffe4b4", "#5e4630", 1.4);
  private charFill = new THREE.PointLight("#ffe8d0", 0, 7, 1.4);
  // S
  private plane = new THREE.Group(); private pFront!: THREE.Object3D; private pRear!: THREE.Object3D; private props: THREE.Object3D[] = [];
  private search = new THREE.Group(); private searchF = new THREE.Group();
  private rowS!: THREE.Object3D; private rowsJunk: THREE.Object3D[] = []; private debris: THREE.Mesh[] = [];
  private stormClouds = new THREE.Group(); private dayClouds = new THREE.Group(); private bolts: THREE.Mesh[] = [];
  private rain!: THREE.LineSegments; private rainBase: Float32Array = new Float32Array(0);
  private arrows: THREE.Mesh[] = [];
  // C
  private cabinLamps: THREE.Mesh[] = []; private cabinWin: THREE.Mesh[] = []; private tearHide: THREE.Object3D[] = []; private herRow!: THREE.Object3D; private tearEdge!: THREE.Mesh;
  private doors: THREE.Object3D[] = []; private papers: THREE.Mesh[] = []; private cabLights: THREE.PointLight[] = []; private winMat!: THREE.MeshBasicMaterial; private lampMat!: THREE.MeshStandardMaterial;
  // F
  private rowF!: THREE.Object3D; private bursts: THREE.Mesh[] = []; private fLeaves: THREE.Mesh[] = []; private shafts: THREE.Mesh[] = []; private butterflies: THREE.Mesh[] = [];
  // R
  private waterR!: THREE.Mesh; private ripple!: THREE.Mesh; private leafR!: THREE.Mesh; private boat = new THREE.Group(); private flies: THREE.Mesh[] = []; private moon!: THREE.Mesh;
  private nightBg = new THREE.Color(); private rings: THREE.Mesh[] = []; private shaftsR: THREE.Mesh[] = []; private rLeaves: THREE.Mesh[] = [];

  constructor(_kit: Kit) {
    const As = ASSETS!, Rt = this.root;
    for (const g of Object.values(this.G)) Rt.add(g);
    Rt.add(this.sun, this.sun.target, this.hemi, this.charFill);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02;
    const pbr = (key: string, rx_: number, ry = rx_, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = As.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(rx_, ry); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const solid = (c: string, ro = 0.85, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: ro, ...ex });
    const sprite = (map: THREE.Texture, ex: Partial<THREE.MeshBasicMaterialParameters> = {}) => new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, side: THREE.DoubleSide, ...ex }));
    const r = rng(3535);
    /** impostores (dois planos cruzados) por lugar */
    const imposters = (set: SetId, list: [string, number, number, number, number?][], keepOut: [number, number, number][] = []) => {
      const by: Record<string, THREE.Matrix4[]> = {}, up = V(0, 1, 0);
      for (const [k, x, y, z, sc] of list) { const half = 0.5 * (As.imp[k]?.w ?? 1) * (sc ?? 1); if (keepOut.some(([kx, kz, kr]) => Math.hypot(x - kx, z - kz) < kr + half)) continue; (by[k] ??= []).push(new THREE.Matrix4().compose(V(...W(set, [x, y, z])), new THREE.Quaternion().setFromAxisAngle(up, hash(x * 3 + z) * TAU), V(sc ?? 1, (sc ?? 1) * (0.9 + 0.2 * hash(z)), sc ?? 1))); }
      for (const [k, mats] of Object.entries(by)) { const im0 = As.imp[k]; if (!im0) continue; const parts: THREE.BufferGeometry[] = [];
        for (const rot of [0, Math.PI / 2]) { const pg = new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot); const nn = pg.attributes.normal;
          for (let i = 0; i < nn.count; i++) { const v = V(nn.getX(i), nn.getY(i), nn.getZ(i)).multiplyScalar(0.45).addScaledVector(up, 0.9).normalize(); nn.setXYZ(i, v.x, v.y, v.z); } parts.push(pg); }
        const im = new THREE.InstancedMesh(mergeGeometries(parts, false)!, new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: new THREE.Color(0.86, 0.82, 0.66) }), mats.length);
        mats.forEach((mm, i) => im.setMatrixAt(i, mm)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true;
        im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); this.G[set].add(im); }
    };
    /** copas (esferas achatadas com textura de folhas, cor por instância: verde-oliva, ocre, amarelo de ipê, ferrugem) */
    const crowns = (set: SetId, list: [number, number, number, number][], detail: number) => {
      const geo = new THREE.IcosahedronGeometry(1, detail); { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setY(i, y > 0 ? y * 0.72 : y * 0.45); } geo.computeVertexNormals(); }
      const mat = pbr("forest_leaves_02", 2, 2, { color: "#ffffff" });
      const im = new THREE.InstancedMesh(geo, mat, list.length), col = new THREE.Color();
      const pal = ["#7a8a3a", "#6a7a30", "#8a8a3e", "#8e8a40", "#5e6e2c", "#9a9440", "#d8b438", "#9a6a34", "#7a7436"];
      list.forEach(([x, y, z, rr], i) => { im.setMatrixAt(i, M4(set, x, y, z, hash(i) * TAU, rr, rr, rr * (0.85 + 0.3 * hash(i + 7)))); const h = hash(i * 3.3 + 1); col.set(pal[h < 0.06 ? 6 : h < 0.1 ? 7 : Math.floor(hash(i + 0.5) * 6)]); im.setColorAt(i, col); });
      im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true; this.G[set].add(im);
    };
    const trunks = (set: SetId, list: [number, number, number, number][]) => {   // x, z, raio, altura
      const b = new Batch(), bark = pbr("bark_brown_02", 1, 6, { color: new THREE.Color(0.95, 0.88, 0.8) });
      for (const [x, z, rad, h] of list) { b.add(new THREE.CylinderGeometry(rad * 0.75, rad, h, 12, 1, true), bark, M4(set, x, h / 2 - 0.1, z));
        if (rad > 0.55) for (let k = 0; k < 4; k++) { const a = hash(x + k) * TAU + k * 1.57, sh = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(rad * 2.6, 0), new THREE.Vector2(rad * 0.5, 0.6), new THREE.Vector2(0, 2.4 + rad)]);
          b.add(new THREE.ExtrudeGeometry(sh, { depth: 0.14, bevelEnabled: false }).translate(rad * 0.6, -0.05, -0.07), bark, M4(set, x, 0, z, a)); } }
      b.build(this.G[set]); this.G[set].children[this.G[set].children.length - 1].traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
    };
    const liana = (set: SetId, pts: V3[], rad = 0.035) => { const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => V(...W(set, p)))), 40, rad, 6, false), solid("#5a4a2a", 0.8)); m.castShadow = true; this.G[set].add(m); };
    const leafLayer = (set: SetId, y: number, seed: number, size: number, cx = 0, cz = 0, gap?: [number, number, number]) => {
      const geo = new THREE.PlaneGeometry(size, size, 24, 24).rotateX(-Math.PI / 2); const p = geo.attributes.position;
      for (let i = 0; i < p.count; i++) p.setY(i, 1.2 * Math.sin(p.getX(i) * 0.3 + seed) * Math.cos(p.getZ(i) * 0.25));
      const mat = new THREE.MeshStandardMaterial({ map: canopyTex(seed), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.9, color: new THREE.Color(1.05, 1.0, 0.85) });
      mat.map!.repeat.set(size / 22, size / 22);
      const m = new THREE.Mesh(geo, mat); m.position.set(...W(set, [cx, y, cz])); m.castShadow = true; m.receiveShadow = true;
      m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: mat.map, alphaTest: 0.5 });
      if (gap) {   // o vão da queda: borda orgânica (raio mínimo gap[2], nunca menor), também na sombra
        const c = W(set, [gap[0], 0, gap[1]]);
        const hole = (sh: { vertexShader: string; fragmentShader: string; uniforms: Record<string, { value: unknown }> }) => {
          sh.uniforms.uHole = { value: new THREE.Vector4(c[0], c[2], gap[2], seed) };
          sh.vertexShader = "varying vec3 vHoleW;\n" + sh.vertexShader.replace("#include <project_vertex>", "#include <project_vertex>\nvHoleW = (modelMatrix * vec4(transformed, 1.0)).xyz;");
          sh.fragmentShader = "varying vec3 vHoleW;\nuniform vec4 uHole;\n" + sh.fragmentShader.replace("void main() {", `void main() {
  { vec2 d = vHoleW.xz - uHole.xy; float th = atan(d.y, d.x);
    float r = uHole.z + 0.9 * (0.5 + 0.5 * sin(5.0 * th + uHole.w)) * (0.6 + 0.4 * cos(3.0 * th + 2.0 * uHole.w)) + 0.25 * (0.5 + 0.5 * sin(13.0 * th + 3.0 * uHole.w));
    if (length(d) < r) discard; }`);
        };
        mat.onBeforeCompile = hole; m.customDepthMaterial.onBeforeCompile = hole;
        mat.customProgramCacheKey = () => `leafhole${seed}`; m.customDepthMaterial.customProgramCacheKey = () => `leafholeD${seed}`;
      }
      this.G[set].add(m); return m;
    };

    // ================= S: o céu e o tapete de copas =================
    { const S = this.G.S, b = new Batch();
      b.add(quad(V(-3000, -1, 3000), V(3000, -1, 3000), V(3000, -1, -3000), V(-3000, -1, -3000), 1, 1), pbr("forest_leaves_02", 900, 900, { color: new THREE.Color(0.42, 0.42, 0.26) }), M4("S", 0, 0, 0));
      b.build(S);
      // o rio cor de chá, serpenteando
      const rivX = (z: number) => 70 * Math.sin(z / 140) + 25;
      { const pts: number[] = [], idx: number[] = []; let i = 0;
        for (let z = 600; z >= -2600; z -= 10) { const x = rivX(z), w = 11 + 3 * Math.sin(z / 60); pts.push(x - w, 0.6, z, x + w, 0.6, z); if (i) idx.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i); i++; }
        const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3)); g.setIndex(idx); g.computeVertexNormals();
        const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: "#8a5a2c", roughness: 0.08, metalness: 0.15 })); S.add(m); }
      const list: [number, number, number, number][] = [], far: [number, number, number, number][] = [];
      const clearAt = (x: number, z: number) => Math.abs(x - rivX(z)) < 16 || Math.hypot(x + 36, z + 96) < 9 || Math.hypot(x + 31, z + 86) < 7;
      for (let x = -170; x <= 130; x += 6.5) for (let z = -340; z <= 120; z += 6.5) { const jx = x + (hash(x * 1.3 + z) - 0.5) * 5, jz = z + (hash(z * 1.7 - x) - 0.5) * 5; if (clearAt(jx, jz)) continue;
        const em = hash(jx * 0.7 + jz * 0.3) < 0.04; list.push([jx, em ? 9 + 3 * hash(jz) : 2 + 4 * hash(jx + 2 * jz), jz, em ? 8 + 2 * hash(jx) : 4.2 + 3.4 * hash(jz * 1.1 + jx)]); }
      for (let x = -900; x <= 900; x += 15) for (let z = -2400; z <= 500; z += 15) { if (x > -175 && x < 135 && z > -345 && z < 125) continue; const jx = x + (hash(x + z * 0.1) - 0.5) * 10, jz = z + (hash(z - x * 0.1) - 0.5) * 10; if (Math.abs(jx - rivX(jz)) < 16) continue; far.push([jx, 3 + 3 * hash(jx + jz), jz, 8 + 4 * hash(jx - jz)]); }
      crowns("S", list, 1); crowns("S", far, 0);
      // o avião
      { const src = As.plane; this.pFront = src.getObjectByName("frente")!.clone(true); this.pRear = src.getObjectByName("traseira")!.clone(true);
        this.plane.add(this.pFront, this.pRear); for (let k = 0; k < 4; k++) { const p = src.getObjectByName(`helice_${k}`)!.clone(true); this.props.push(p); this.pFront.add(p); }
        this.plane.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } }); S.add(this.plane);
        // o avião de busca (dias depois): o mesmo modelo, inteiro, menor no céu
        for (const [g, set] of [[this.search, "S"], [this.searchF, "F"]] as [THREE.Group, SetId][]) { const c = src.clone(true); g.add(c); this.G[set].add(g); } }
      // a fileira caindo (e 3 fileiras vazias girando longe)
      const cab = As.cabin;
      this.rowS = cloneRow(cab.getObjectByName("fileira3")!); S.add(this.rowS);
      for (let k = 0; k < 3; k++) { const o = cloneRow(cab.getObjectByName(k === 1 ? "fileira2" : "fileira3")!); this.rowsJunk.push(o); S.add(o); }
      // pedaços do avião voando
      const dm = [solid("#e8e8ec", 0.5, { metalness: 0.3 }), solid("#2c5aa0", 0.5), solid("#8a8e96", 0.4, { metalness: 0.6 })];
      for (let k = 0; k < 34; k++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.3 + hash(k) * 1.4, 0.04, 0.2 + hash(k + 3) * 0.9), dm[k % 3]); m.castShadow = true; this.debris.push(m); S.add(m); }
      // nuvens da tempestade (perto da altura do avião e ao longo da queda)
      for (let k = 0; k < 110; k++) { const lo = k >= 80; let x = (hash(k * 1.1) - 0.5) * 800, z = -900 + hash(k * 2.3) * 1050, y = 200 + hash(k * 3.7) * 220, w = 90 + hash(k * 5.1) * 160;
        if (lo) { x = -130 + hash(k * 7.7) * 180; z = -190 + hash(k * 4.4) * 180; y = 40 + hash(k * 9.1) * 170; w = 22 + hash(k) * 40; if (Math.abs(z + 100) < 16 && x > -72 && x < 12) z += z > -100 ? 22 : -22; }
        else if (Math.hypot(x, y - 300) < 60 && z > -800) x += x > 0 ? 80 : -80;
        const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: cloudHD(k + 40, CLOUD_STORM), transparent: true, depthWrite: false, fog: true }));
        s.position.set(x, y, z); s.scale.set(w, w * 0.5, 1); s.renderOrder = -1; this.stormClouds.add(s); }
      for (let k = 0; k < 46; k++) { const x = -350 + hash(k * 1.9) * 600, z = -500 + hash(k * 2.9) * 560, y = k < 20 ? 30 + hash(k * 4.1) * 30 : 140 + hash(k * 6.1) * 160, w = k < 20 ? 40 + hash(k) * 50 : 100 + hash(k * 3) * 150;
        const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: cloudHD(k + 200, k % 3 ? CLOUD_WHITE : CLOUD_GOLD2), transparent: true, depthWrite: false, fog: true, opacity: k < 20 ? 0.55 : 1 }));
        s.position.set(x, y, z); s.scale.set(w, w * 0.5, 1); this.dayClouds.add(s); }
      S.add(this.stormClouds, this.dayClouds);
      for (let k = 0; k < 4; k++) { const m = sprite(boltTex(k), { toneMapped: false, fog: false, blending: THREE.AdditiveBlending, color: new THREE.Color(2.2, 2.2, 2.4) }); m.geometry = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0); m.renderOrder = 5; m.visible = false; this.bolts.push(m); S.add(m); }
      // a chuva: riscos em volta da câmera
      { const n = 1400, pos = new Float32Array(n * 6); this.rainBase = new Float32Array(n * 3); for (let i = 0; i < n; i++) { this.rainBase[i * 3] = hash(i * 1.3) * 40 - 20; this.rainBase[i * 3 + 1] = hash(i * 2.1) * 30; this.rainBase[i * 3 + 2] = hash(i * 3.7) * 40 - 20; }
        const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        this.rain = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: "#d4dcf0", transparent: true, opacity: 0.38, depthWrite: false })); this.rain.frustumCulled = false; Rt.add(this.rain); }
      for (let k = 0; k < 6; k++) { const m = sprite(arrowTex(), { toneMapped: false, fog: false }); m.renderOrder = 6; m.visible = false; this.arrows.push(m); S.add(m); }
    }

    // ================= C: a cabine =================
    { const C = this.G.C, cab = As.cabin, o = SETS.C;
      this.winMat = new THREE.MeshBasicMaterial({ map: windowSky(), toneMapped: true, fog: false });
      this.lampMat = new THREE.MeshStandardMaterial({ color: "#fff4dc", emissive: "#ffe6b8", emissiveIntensity: 1.6, roughness: 0.4 });
      for (const ch of [...cab.children]) {
        const nm = ch.name; if (nm === "fileira3" || nm === "fileira2") continue;
        const kk = parseInt(nm.split("_").pop() ?? "0", 10);
        const c = ch.clone(true); c.position.add(V(...o)); C.add(c);
        if (/^(bagageiro|porta)_/.test(nm)) c.position.y += 0.26;   // bagageiro mais alto: a cabeça de quem está sentado (topo 1,84 m) não entra nele
        c.traverse((m) => { if (!(m as THREE.Mesh).isMesh) return; const mm = m as THREE.Mesh; mm.receiveShadow = true; mm.castShadow = !nm.startsWith("janela") && !nm.startsWith("luz");
          if (nm.startsWith("janela")) { mm.material = this.winMat; this.cabinWin.push(mm); }
          if (nm.startsWith("luz")) { mm.material = this.lampMat; this.cabinLamps.push(mm); } });
        if ((kk === HER_ROW || kk === HER_ROW + 1) && /^(painel_e|moldura_e|janela_e|bagageiro_e|porta_e)/.test(nm)) this.tearHide.push(c);   // o rasgo pega dois painéis (o dela e o da frente): a fileira sai inteira por ele
        if (/^porta_[ed]_[78]$/.test(nm)) this.doors.push(c);
      }
      // as fileiras (0 a 9); a da janela esquerda da fileira 9 é a dela (animada)
      for (let k = 0; k <= HER_ROW; k++) {
        const L = cloneRow(cab.getObjectByName("fileira3")!), R = cloneRow(cab.getObjectByName("fileira2")!);
        L.position.set(o[0] + ROW_L, 0, rowZ(k)); R.position.set(o[0] + ROW_R, 0, rowZ(k)); C.add(R);
        if (k === HER_ROW) this.herRow = L; C.add(L);
      }
      // a parede da frente (creme, cortina azul-escura no corredor) e a copa à direita; a fileira dela é a primeira, com espaço na frente
      { const b = new Batch(), FZ = -6.0;
        b.add(boxGeo(V(-1.75, 0, FZ - 0.06), V(-0.05, 2.5, FZ)), solid("#e8e0d2", 0.7), M4("C", 0, 0, 0));
        b.add(boxGeo(V(0.75, 0, FZ - 0.06), V(1.75, 2.5, FZ)), solid("#e8e0d2", 0.7), M4("C", 0, 0, 0));
        b.add(boxGeo(V(-0.05, 0.02, FZ - 0.04), V(0.75, 2.2, FZ - 0.02)), solid("#2e3a5e", 0.95), M4("C", 0, 0, 0));
        b.add(boxGeo(V(0.95, 0, FZ), V(1.7, 1.05, FZ + 1.3)), solid("#c8ccd2", 0.35, { metalness: 0.5 }), M4("C", 0, 0, 0));
        b.add(boxGeo(V(-0.05, 0.0, 6.0), V(0.75, 0.004, FZ)), solid("#3e4a6e", 0.95), M4("C", 0, 0, 0));        // passadeira do corredor
        b.add(boxGeo(V(-1.75, 0, 6.0), V(1.75, 2.5, 6.06)), solid("#e8e0d2", 0.7), M4("C", 0, 0, 0));               // a parede do fundo
        b.build(C); }
      // a borda do rasgo (aparece em 14,37 s) e os papéis voando
      this.tearEdge = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 2.3), new THREE.MeshStandardMaterial({ map: tearTex(), transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, roughness: 0.5, metalness: 0.4 }));
      this.tearEdge.rotation.y = Math.PI / 2; this.tearEdge.position.set(o[0] - 1.66, 1.1, (rowZ(HER_ROW) + rowZ(HER_ROW + 1)) / 2); this.tearEdge.visible = false; C.add(this.tearEdge);
      for (let k = 0; k < 22; k++) { const m = sprite(paperTex(), {}); m.scale.set(0.2, 0.25, 1); m.visible = false; this.papers.push(m); C.add(m); }
      for (let k = 0; k < 3; k++) { const p = new THREE.PointLight("#ffe2b8", 0, 5, 1.6); p.position.set(o[0], 2.2, 4 - k * 3.2); this.cabLights.push(p); C.add(p); }
    }

    // ================= F: o chão da mata =================
    { const F = this.G.F, b = new Batch();
      b.add(quad(V(-70, 0, 70), V(70, 0, 70), V(70, 0, -70), V(-70, 0, -70), 1, 1), pbr("forest_ground_04", 40, 40, { color: new THREE.Color(1.0, 0.92, 0.8) }), M4("F", 0, 0, 0));
      b.add(quad(V(-6, 0.01, 6), V(6, 0.01, 6), V(6, 0.01, -6), V(-6, 0.01, -6), 1, 1), pbr("brown_mud_leaves_01", 4, 4, { color: new THREE.Color(1.0, 0.94, 0.84), transparent: false }), M4("F", 0, 0, 0));
      b.build(F); F.children[F.children.length - 1].traverse((m) => { m.receiveShadow = true; });
      const tl: [number, number, number, number][] = [];
      for (let k = 0; k < 70; k++) { const a = hash(k * 1.7) * TAU, d = 3.2 + 40 * hash(k * 2.9) ** 1.3, x = d * Math.cos(a), z = d * Math.sin(a);
        if (Math.hypot(x - 0.1, z - 1.5) < 2.4 || Math.hypot(x - 1.2, z - 4.3) < 2 || Math.hypot(x - 1.7, z - 6.2) < 2) continue;
        tl.push([x, z, 0.25 + 1.0 * hash(k * 3.3) ** 2, 26 + 12 * hash(k)]); }
      tl.push([-3.4, -2.6, 1.1, 34], [2.9, -3.8, 0.8, 32], [-4.2, 3.2, 0.5, 28], [4.6, 1.0, 0.45, 26]);
      trunks("F", tl);
      // copas acima (atravessadas pela fileira): 3 camadas de folhas e esferas de copa
      LAYERS.forEach((y, i) => leafLayer("F", y, 11 + i, 90, 0, 0, FALL_HOLE));
      const cr: [number, number, number, number][] = [];   // copas: as que desceriam até o caminho da queda encolhem até a borda do vão
      for (const [x, z, rad, h] of tl) if (rad > 0.4) { const c = crownFit(x, z, 4 + rad * 4, h - 2); if (c) cr.push([x, h - 2, z, c]); }
      crowns("F", cr, 3);
      // cipós
      liana("F", [[-3.4, 20, -2.4], [-2.6, 12, -1.2], [-2.2, 5, -0.6], [-2.5, 0.6, -0.2]]); liana("F", [[2.9, 22, -3.6], [2.0, 14, -2.5], [1.6, 6, -2.2], [1.9, 2.2, -2.0], [2.6, 1.4, -1.6]]);
      liana("F", [[-4.2, 18, 3.1], [-3.0, 10, 2.4], [-2.8, 3, 2.6]], 0.025); liana("F", [[4.6, 19, 1.0], [3.2, 12, 0.2], [2.9, 4, -0.3], [3.4, 0.2, -0.9]], 0.03);
      for (let k = 0; k < 10; k++) { const a = hash(k + 40) * TAU, d = 5 + 12 * hash(k + 41), x = d * Math.cos(a), z = d * Math.sin(a); liana("F", [[x, 22, z], [x + 0.6, 12, z + 0.3], [x + 0.2, 3 + 3 * hash(k), z - 0.2]], 0.02); }
      // samambaias e arbustos (impostores), um tronco caído
      const im: [string, number, number, number, number?][] = [];
      for (let k = 0; k < 120; k++) { const a = hash(k * 5.3) * TAU, d = 1.3 + 22 * hash(k * 6.1) ** 1.6, x = d * Math.cos(a), z = d * Math.sin(a);
        if (Math.hypot(x - JUL_F[0], z - JUL_F[2]) < 1.4 || Math.hypot(x - LAND[0], z - LAND[2]) < 1.2 || (x > -3.4 && x < 3.2 && z > -0.2 && z < 8)) continue;
        im.push([["fern_02", "shrub_01", "shrub_03", "fern_02", "grass_medium_02"][k % 5], x, 0, z, 1.2 + 1.4 * hash(k)]); }
      im.push(["dead_tree_trunk", -2.6, 0, -2.4, 1.6], ["shrub_03", 3.6, 0, -1.6, 1.4], ["fern_02", 2.6, 0, -3.2, 1.6]);
      imposters("F", im, [[JUL_F[0], JUL_F[2], 0.9], [LAND[0], LAND[2], 1.0], [-0.3, 4.4, 0.7], [0.1, 3.1, 0.7], [0.5, 3.1, 0.7], [1.2, 4.3, 0.7], [1.7, 6.2, 0.7], [0.25, 2.5, 0.7], [0.0, 1.4, 0.7], [-0.45, 1.6, 0.7]]);
      // fachos de sol entre as copas
      for (let k = 0; k < 7; k++) { const m = sprite(shaftTex(), { blending: THREE.AdditiveBlending, toneMapped: false, fog: false, opacity: 0.16 }); m.geometry = new THREE.PlaneGeometry(1, 1).translate(0, -0.5, 0);
        m.position.set(...W("F", [-5 + 10 * hash(k + 60), 24, -4 + 8 * hash(k + 61)])); m.scale.set(1.6 + 1.6 * hash(k), 30, 1); m.renderOrder = 4; this.shafts.push(m); F.add(m); }
      // a fileira que caiu
      this.rowF = cloneRow(As.cabin.getObjectByName("fileira3")!); F.add(this.rowF);
      for (let k = 0; k < 60; k++) { const m = sprite(leafTex(k), { alphaTest: 0.3, depthWrite: true }); m.scale.set(0.16, 0.2, 1); m.visible = false; this.bursts.push(m); F.add(m); }
      for (let k = 0; k < 24; k++) { const m = sprite(leafTex(k + 3), { alphaTest: 0.3, depthWrite: true }); m.scale.set(0.12, 0.15, 1); this.fLeaves.push(m); F.add(m); }
      for (let k = 0; k < 3; k++) { const m = sprite(butterflyTex(true), { alphaTest: 0.3, depthWrite: true }); m.scale.set(0.16, 0.12, 1); this.butterflies.push(m); F.add(m); }
    }

    // ================= R: o riacho =================
    { const R = this.G.R, X0 = -34, X1 = 34, Z0 = -40, Z1 = 50;
      { const nx = 136, nz = 180, g = new THREE.PlaneGeometry(X1 - X0, Z1 - Z0, nx, nz).rotateX(-Math.PI / 2).translate((X0 + X1) / 2, 0, (Z0 + Z1) / 2), p = g.attributes.position;
        const col = new Float32Array(p.count * 3);
        for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), h = riverH(x, z); p.setY(i, h); const wet = 1 - clamp01((Math.abs(x - rx(z)) - 1.6) / 1.6); col[i * 3] = 1 - 0.35 * wet; col[i * 3 + 1] = 1 - 0.38 * wet; col[i * 3 + 2] = 1 - 0.4 * wet; }
        g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
        const m = new THREE.Mesh(g, pbr("brown_mud_leaves_01", 22, 30, { vertexColors: true, color: new THREE.Color(1.0, 0.92, 0.8) })); m.position.set(...SETS.R); m.receiveShadow = true; R.add(m); }
      // a água (cor de chá, reflete o céu) e as marcas da correnteza (rolam para −z)
      { const pts: number[] = [], uv: number[] = [], idx: number[] = []; let i = 0;
        for (let z = Z1; z >= Z0; z -= 0.5) { const x = rx(z); pts.push(x - 2.2, 0, z, x + 2.2, 0, z); uv.push(0, (Z1 - z) / 4, 1, (Z1 - z) / 4); if (i) idx.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i); i++; }
        const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
        this.waterR = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: "#5a3a1a", roughness: 0.1, metalness: 0.05, transparent: true, opacity: 0.86, depthWrite: false })); this.waterR.position.set(...SETS.R); this.waterR.renderOrder = 2; R.add(this.waterR);
        const mk = ctex("correnteza35", 256, 512, (gg, rr) => { gg.clearRect(0, 0, 256, 512); gg.strokeStyle = "rgba(255,236,200,0.55)"; gg.lineCap = "round"; for (let k = 0; k < 40; k++) { const x = rr() * 256, y = rr() * 512; gg.lineWidth = 1.5 + rr() * 2.5; gg.beginPath(); gg.moveTo(x, y); gg.quadraticCurveTo(x + 6, y + 14, x + (rr() - 0.5) * 8, y + 26 + rr() * 30); gg.stroke(); } });
        this.ripple = new THREE.Mesh(g.clone(), new THREE.MeshBasicMaterial({ map: mk, transparent: true, depthWrite: false, opacity: 0.42 })); this.ripple.position.set(SETS.R[0], SETS.R[1] + 0.006, SETS.R[2]); this.ripple.renderOrder = 3; R.add(this.ripple); }
      // troncos nas margens, copas por cima (com uma fresta de céu sobre o riacho)
      const tl: [number, number, number, number][] = [];
      for (let k = 0; k < 120; k++) { const z = Z0 + (Z1 - Z0) * hash(k * 1.9), side = k % 2 ? 1 : -1, d = 3.4 + 22 * hash(k * 2.7) ** 1.4, x = rx(z) + side * d;
        if (Math.hypot(x - HUT[0], z - HUT[2]) < 4.5 || Math.hypot(x - PAI[0], z - PAI[2]) < 1.8 || Math.hypot(x - SLEEP[0], z - SLEEP[2]) < 1.6) continue;
        tl.push([x, z, 0.22 + 0.9 * hash(k * 3.1) ** 2, 22 + 12 * hash(k)]); }
      trunks("R", tl);
      const cr: [number, number, number, number][] = [];
      for (const [x, z, rad, h] of tl) if (Math.abs(x - rx(z)) > 4.5) cr.push([x, h - 2, z, 4 + rad * 4.5]);
      crowns("R", cr, 3);
      for (const z of [34, 18, 2, -14]) { const x = rx(z); liana("R", [[x + 4.5, 20, z], [x + 3, 11, z + 0.6], [x + 2.6, 4, z + 0.2]], 0.03); liana("R", [[x - 4.8, 19, z - 3], [x - 3.4, 10, z - 2.4], [x - 3.1, 2.6, z - 2.6]], 0.025); }
      const im: [string, number, number, number, number?][] = [];
      for (let k = 0; k < 260; k++) { const z = Z0 + (Z1 - Z0) * hash(k * 4.3), side = k % 2 ? 1 : -1, d = 2.5 + 14 * hash(k * 5.7) ** 1.5, x = rx(z) + side * d;
        if (Math.hypot(x - STEP[0], z - STEP[2]) < 1.5 || Math.hypot(x - PAI[0], z - PAI[2]) < 1.0 || Math.hypot(x - SLEEP[0], z - SLEEP[2]) < 1.3) continue;
        if (x > HUT[0] - 2.6 && x < HUT[0] + 2.6 && z > HUT[2] - 2.2 && z < HUT[2] + 2.2) continue;
        if (Math.abs(x - rx(z)) < 2.9 || (side > 0 && d < 5.5 && z > -4 && z < 17)) continue;
        im.push([["fern_02", "shrub_01", "fern_02", "shrub_03"][k % 4], x, riverH(x, z), z, 1.1 + 1.3 * hash(k)]); }
      imposters("R", im);
      // a cabana dos lenhadores (palafita, tábuas, telhado de palha), o degrau onde ela espera
      { const b = new Batch(), wood = pbr("brown_planks_04", 2, 1, { color: new THREE.Color(0.95, 0.85, 0.72) }), post = pbr("bark_brown_02", 0.5, 2), [hx, , hz] = HUT;
        for (const dx of [-2.2, 0, 2.2]) for (const dz of [-1.6, 1.6]) b.add(new THREE.CylinderGeometry(0.09, 0.11, 1.9, 8), post, M4("R", hx + dx, 0.6, hz + dz));
        b.add(boxGeo(V(hx - 2.4, 1.4, hz - 1.8), V(hx + 2.4, 1.52, hz + 1.8)), wood, M4("R", 0, 0, 0));
        b.add(boxGeo(V(hx - 2.4, 1.52, hz - 1.8), V(hx + 2.4, 3.1, hz - 1.7), 1), wood, M4("R", 0, 0, 0));
        b.add(boxGeo(V(hx - 2.4, 1.52, hz - 1.8), V(hx - 2.3, 3.1, hz + 1.8), 1), wood, M4("R", 0, 0, 0));
        b.add(boxGeo(V(hx - 2.4, 1.52, hz + 1.7), V(hx - 0.4, 3.1, hz + 1.8), 1), wood, M4("R", 0, 0, 0));
        const th = new THREE.MeshStandardMaterial({ map: thatchTex(), roughness: 1, side: THREE.DoubleSide });
        b.add(quad(V(hx - 2.9, 3.0, hz + 2.3), V(hx + 2.9, 3.0, hz + 2.3), V(hx + 2.9, 4.3, hz), V(hx - 2.9, 4.3, hz), 3, 1), th, M4("R", 0, 0, 0));
        b.add(quad(V(hx + 2.9, 3.0, hz - 2.3), V(hx - 2.9, 3.0, hz - 2.3), V(hx - 2.9, 4.3, hz), V(hx + 2.9, 4.3, hz), 3, 1), th, M4("R", 0, 0, 0));
        b.add(boxGeo(V(STEP[0] - 0.5, STEP[1] - 0.25, STEP[2] - 0.22), V(STEP[0] + 0.5, STEP[1] + 0.35, STEP[2] + 0.22)), post, M4("R", 0, 0, 0));              // o tronco-degrau
        b.add(new THREE.CylinderGeometry(0.28, 0.28, 0.85, 16), solid("#8a3a24", 0.5, { metalness: 0.3 }), M4("R", hx + 1.4, 1.95, hz - 1.0));                 // tambor de combustível
        b.add(boxGeo(V(hx - 0.6, 1.52, hz - 1.2), V(hx + 0.6, 1.62, hz - 0.4)), solid("#7a5a3a", 0.8), M4("R", 0, 0, 0));
        b.build(R); R.children[R.children.length - 1].traverse((m) => { m.castShadow = true; m.receiveShadow = true; }); }
      // o barco dos lenhadores (canoa de madeira com motor de popa)
      { const hull = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 5.2, 20, 1, true, Math.PI / 2, Math.PI).rotateX(Math.PI / 2).scale(1, 0.6, 1), pbr("brown_planks_04", 1, 3, { color: new THREE.Color(0.8, 0.6, 0.45), side: THREE.DoubleSide }));
        hull.rotation.z = Math.PI; hull.position.y = 0.33; this.boat.add(hull);
        const motor = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.45, 0.32), solid("#3a3e46", 0.4, { metalness: 0.5 })); motor.position.set(0, 0.45, 2.7); this.boat.add(motor);
        this.boat.traverse((m) => { m.castShadow = true; }); R.add(this.boat); }
      // a folha da lembrança, a lua, os vaga-lumes, os fachos de sol sobre a água, anéis na água em volta das pernas, folhas caindo
      this.leafR = sprite(leafTex(0), { alphaTest: 0.3, depthWrite: true }); this.leafR.scale.set(0.22, 0.28, 1); R.add(this.leafR);
      this.moon = sprite(moonTex(), { toneMapped: false, fog: false }); this.moon.renderOrder = -1; R.add(this.moon);
      for (let k = 0; k < 34; k++) { const m = sprite(glowTex(), { toneMapped: false, fog: false, blending: THREE.AdditiveBlending, color: new THREE.Color(1.6, 1.8, 0.9) }); m.scale.setScalar(0.09); this.flies.push(m); R.add(m); }
      for (let k = 0; k < 6; k++) { const m = sprite(shaftTex(), { blending: THREE.AdditiveBlending, toneMapped: false, fog: false, opacity: 0.14 }); m.geometry = new THREE.PlaneGeometry(1, 1).translate(0, -0.5, 0);
        const z = 30 - k * 8; m.position.set(...W("R", [rx(z) + (hash(k) - 0.5) * 3, 22, z])); m.scale.set(2 + 2 * hash(k + 9), 24, 1); m.renderOrder = 4; this.shaftsR.push(m); R.add(m); }
      for (let k = 0; k < 3; k++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: ringTex(), transparent: true, depthWrite: false })); m.renderOrder = 4; this.rings.push(m); R.add(m); }
      for (let k = 0; k < 18; k++) { const m = sprite(leafTex(k + 1), { alphaTest: 0.3, depthWrite: true }); m.scale.set(0.12, 0.15, 1); this.rLeaves.push(m); R.add(m); }
    }

    Rt.traverse((o) => { if ((o as THREE.Mesh).isMesh && !o.layers.isEnabled(NOINK)) o.layers.set(NOINK); });
    this.rain.layers.set(NOINK);
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }
  /** a fileira de 3: posiciona de modo que a cadeira da janela (x local −0,5) fique onde ela está; a frente vira para a câmera */
  private faceRow(o: THREE.Object3D, seat: V3, cam: THREE.Camera, wob: number, t: number) {
    const yaw = Math.atan2(-(cam.position.x - seat[0]), -(cam.position.z - seat[2]));
    o.rotation.set(0, yaw, 0); o.rotateZ(wob * Math.sin(t * 2.3)); o.rotateX(wob * 0.5 * Math.sin(t * 1.7 + 1));
    const off = V(0.5, 0, 0).applyEuler(new THREE.Euler(0, yaw, 0)); o.position.set(seat[0] + off.x, seat[1], seat[2] + off.z);
  }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, shot = shotAt(t), set = shot.set;
    const c = cam35(t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(rollAt(t));
    cam.fov = c.fov; cam.near = set === "S" ? 0.1 : 0.03; cam.far = 5000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    for (const k of Object.keys(this.G) as SetId[]) this.G[k].visible = k === set;
    const As = ASSETS!, o = SETS[set], fl = flashAt(t), night = set === "R" ? nightAt(t) : 0;
    const jul = julAt(t), julW = jul && jul.set === set ? V(...W(set, jul.p)) : null;

    // ---- luz ----
    let L = LIGHTS[shot.light];
    if (set === "R" && shot.light === "riacho" && night > 0) L = mixL(L, LIGHTS.noite, night);
    const storm = shot.light === "cabine" && t >= N.quando;
    const dir = V(...L.sunDir).normalize();
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI * (storm ? 0.25 : 1) * (shot.light === "cabine" && t >= N.abriu ? 0.6 : 1);
    const sFocus = julW ?? focus;
    this.sun.position.copy(sFocus).addScaledVector(dir, 60); this.sun.target.position.copy(sFocus);
    const sc = this.sun.shadow.camera, ext = set === "S" ? 14 : set === "C" ? 6 : 10; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 200; sc.updateProjectionMatrix();
    this.hemi.color.set(L.sky).lerp(cA.set("#e8eeff"), fl * 0.6); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI * (storm ? 0.85 : 1) + 2.4 * fl;
    const hdr = As.hdr[L.hdr];
    scene.background = night > 0.5 ? this.nightBg.set(L.fog[0]).multiplyScalar(0.8) : set === "F" ? this.nightBg.set(L.fog[0]).lerp(cB.set("#e8dcb4"), 0.35) : hdr;   // na mata fechada não há horizonte scene.backgroundIntensity = L.bgI * (1 + 1.6 * fl) * (storm ? 0.7 : 1);
    scene.environment = L.envI > 0 ? hdr : null; scene.environmentIntensity = L.envI * (1 + fl);
    scene.fog = new THREE.Fog(cA.set(L.fog[0]).lerp(cB.set("#dfe6f6"), 0.5 * fl).getStyle(), L.fog[1], L.fog[2]);
    CHAR.uCharTint.value.set(L.char[0] + 0.25 * fl, L.char[1] + 0.25 * fl, L.char[2] + 0.3 * fl); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);
    { const ff = julW ?? focus, tc = cam.position.clone().sub(ff); tc.y = 0; tc.normalize(); this.charFill.position.copy(ff).addScaledVector(tc, 1.4).add(V(0, 1.0, 0)); this.charFill.intensity = L.fill * (set === "S" ? 1.4 : 1) * (1 - 0.75 * night);
      this.charFill.color.set(night > 0.5 ? "#c8d4ff" : "#ffe8d0"); }

    // ================= S =================
    if (set === "S") {
      const pa = planeAt(t), brk = pa.brk, tb = Math.max(0, t - N.meio);
      const showPlane = t < 15 && shot.name !== "L02_queda" ? true : shot.name === "L06_amazonia";
      this.plane.visible = showPlane && t < 17; this.plane.position.set(...pa.p);
      this.pFront.position.set(0, -2.2 * tb * tb * brk, -1.5 * tb * brk); this.pFront.rotation.set(-0.35 * brk * Math.min(1, tb), 0, 0.25 * brk * Math.min(1, tb));
      this.pRear.position.set(-1.2 * tb * brk, -3.5 * tb * tb * brk, 9 * tb * brk); this.pRear.rotation.set(0.8 * brk * tb, 0.3 * brk * tb, -0.6 * brk * tb);
      if (shot.name === "L06_amazonia") { this.pFront.position.set(0, 0, 0); this.pFront.rotation.set(0, 0, 0.12 * Math.sin(t * 2)); this.pRear.position.set(0, 0, 0); this.pRear.rotation.set(0, 0, 0.12 * Math.sin(t * 2)); }
      this.props.forEach((p, k) => { p.rotation.z = t * 38 + k; });
      // o avião de busca
      this.search.visible = shot.light === "busca"; if (this.search.visible) { this.search.position.set(...searchPlaneAt(t)); this.search.rotation.set(0, -Math.PI / 2, 0.05); this.search.scale.setScalar(0.9);
        this.search.traverse((m) => { if (m.name.startsWith("helice")) m.rotation.z = t * 38; }); }
      // a fileira dela
      const sOn = (t >= 2.27 && t < 5.02) || (t >= 17.2 && t < 28.0);
      this.rowS.visible = sOn; if (sOn && jul) this.faceRow(this.rowS, W("S", jul.p), cam, t < 5.02 ? 0.25 : t < 23.17 ? 0.2 : 0.1, t);
      this.rowsJunk.forEach((rw, k) => { const on = sOn && t < 23.17; rw.visible = on; if (!on) return; const s0 = seatS(t), u = t - (t < 5.02 ? 2.27 : 17.2);
        rw.position.set(s0[0] + [-9, 12, -4][k] - [3, -2, 1][k] * u, s0[1] + [6, -4, 14][k] + [2.5, -1.5, 3.5][k] * u, s0[2] + [-14, -9, 11][k] + [0.8, -0.6, 0.5][k] * u);
        rw.rotation.set(t * [1.3, 0.9, 1.7][k], t * [0.7, 1.5, 0.4][k], t * [0.4, 1.1, 0.9][k]); });
      // pedaços voando (depois da quebra e durante a queda)
      this.debris.forEach((m, k) => {
        if (t >= N.meio && t < 5.02) { const u = t - N.meio, p = V(...BREAK).add(V(0, 0, -55 * 0)); m.visible = true;
          m.position.set(p.x + (hash(k) - 0.5) * 30 * u - 2.2 * u, p.y + (hash(k + 1) - 0.5) * 18 * u - 5 * u * u, p.z + (hash(k + 2) - 0.6) * 30 * u); m.rotation.set(t * (2 + hash(k) * 6), t * 3 + k, t * (1 + hash(k + 4) * 5)); }
        else if (t >= 17.2 && t < 23.17) { const s0 = seatS(t); m.visible = k < 14; m.position.set(s0[0] + (hash(k) - 0.5) * 22, s0[1] + (hash(k + 1) - 0.5) * 16 + ((t * 4 + k) % 10) - 5, s0[2] + (hash(k + 2) - 0.5) * 22); m.rotation.set(t * 3 + k, t * 2, t * (1 + hash(k) * 4)); }
        else m.visible = false; });
      // nuvens
      const stormy = shot.light === "tempestade"; this.stormClouds.visible = stormy; this.dayClouds.visible = !stormy;
      this.stormClouds.children.forEach((s) => { const m = (s as THREE.Sprite).material; m.color.setScalar(0.8 + 1.5 * fl); });
      // raios
      this.bolts.forEach((m, k) => { m.visible = stormy && fl > 0.15; if (!m.visible) return; const fi = Math.round(t * 7);
        const base = k === 0 && t < 2.3 ? V(pa.p[0] - 12, pa.p[1] + 2.4, pa.p[2] - 4) : V(cam.position.x + (hash(fi + k) - 0.5) * 400, 0, cam.position.z - 250 - 200 * hash(fi * 3 + k));
        const hgt = k === 0 && t < 2.3 ? 70 : 320; m.position.copy(base); m.scale.set(hgt * 0.22, hgt, 1); m.quaternion.copy(cam.quaternion);
        (m.material as THREE.MeshBasicMaterial).opacity = fl; if (k > 1) m.visible = m.visible && fl > 0.6; });
      // setas de ar (Você vê)
      this.arrows.forEach((m, k) => { const on = t >= 23.6 && t < 27.7; m.visible = on; if (!on || !jul) return; const a = t * 1.6 + (k / 6) * TAU, s0 = W("S", jul.p), rr = 1.9 + 0.2 * Math.sin(t * 2 + k);
        m.position.set(s0[0] + 0.25 + rr * Math.cos(a), s0[1] + 0.5 - 1.2 + ((t * 0.9 + k * 0.4) % 2.4), s0[2] + rr * Math.sin(a)); m.quaternion.copy(cam.quaternion); m.rotateZ(Math.PI / 2 + 0.3 * Math.sin(t + k));
        const pop = smooth((t - 23.6 - k * 0.12) / 0.35) * (1 - smooth((t - 27.2) / 0.5)); m.scale.set(0.9 * pop, 0.45 * pop, 1); });
    } else { this.plane.visible = false; }
    // chuva (tempestade, em volta da câmera)
    { const on = (set === "S" && shot.light === "tempestade") || (set === "C" && t >= N.abriu); this.rain.visible = on;
      if (on) { const p = this.rain.geometry.attributes.position as THREE.BufferAttribute, a = p.array as Float32Array, n = this.rainBase.length / 3, fall = set === "S" && t >= 17.2 ? 10 : 34, cx = cam.position.x, cy = cam.position.y, cz = cam.position.z;
        for (let i = 0; i < n; i++) { const x = cx + this.rainBase[i * 3] - (set === "C" ? 22 : 0), z = cz + this.rainBase[i * 3 + 2], y = cy - 15 + ((this.rainBase[i * 3 + 1] - t * fall) % 30 + 30) % 30;
          a[i * 6] = x; a[i * 6 + 1] = y; a[i * 6 + 2] = z; a[i * 6 + 3] = x - 0.15; a[i * 6 + 4] = y - (set === "S" && t >= 17.2 ? -1.2 : 1.2); a[i * 6 + 5] = z + 0.1; }
        p.needsUpdate = true; } }

    // ================= C =================
    if (set === "C") {
      const stormK = t >= N.quando ? 1 : 0, tear = tearAt(t);
      this.winMat.color.set(stormK ? "#5a6480" : "#ffffff").lerp(cA.set("#ffffff"), fl);
      const flick = stormK ? (0.55 + 0.45 * (Math.sin(t * 37) > -0.6 ? 1 : 0.2)) * (t >= N.abriu ? (Math.sin(t * 23) > 0.2 ? 1 : 0.1) : 1) : 1;
      this.lampMat.emissiveIntensity = 1.6 * flick; this.cabLights.forEach((p) => { p.intensity = 1.6 * flick; });
      this.tearHide.forEach((x) => { x.visible = tear < 0.5; }); this.tearEdge.visible = tear > 0.01; this.tearEdge.scale.setScalar(0.4 + 0.6 * tear);
      this.doors.forEach((d, k) => { const op = smooth((t - 11.9 - k * 0.1) / 0.4); d.rotation.set(0, 0, (d.position.x < SETS.C[0] ? -1 : 1) * 1.1 * op); });
      const r9 = herRowC(t); this.herRow.position.set(SETS.C[0] + r9.p[0], r9.p[1], r9.p[2]); this.herRow.rotation.set(0, r9.rotY, r9.rotZ);
      this.papers.forEach((m, k) => { const on = t >= N.abriu - 0.05; m.visible = on; if (!on) return; const u = (t - N.abriu + hash(k) * 2) % 2.2;
        m.position.set(SETS.C[0] + 1.4 - 3.6 * u * u * 0.5 - 0.4 * hash(k + 1), 0.6 + 1.6 * hash(k + 2) + 0.2 * Math.sin(t * 7 + k), rowZ(HER_ROW) + 3.5 * (hash(k + 3) - 0.6) * (1 - u / 2.2));
        m.quaternion.copy(cam.quaternion); m.rotateZ(t * (3 + hash(k) * 5)); });
    }

    // ================= F =================
    if (set === "F") {
      const parar = N.parar;
      const falling = t >= 28.0 && t < parar + 0.4;
      this.rowF.visible = t >= 28.0;
      if (falling && jul) this.faceRow(this.rowF, W("F", jul.p), cam, t < parar ? 0.15 : 0, t);
      else if (t >= parar + 0.4) { this.rowF.position.set(...W("F", [LAND[0] + 0.3, 0.74, LAND[2] - 0.2])); this.rowF.rotation.set(0, -0.9, 1.35); }   // de lado, a ponta encostada no chão
      const bs = burstAt(t);
      this.bursts.forEach((m, k) => { const li = k % 4, age = bs[li]; const on = age >= 0 && age < 2.2; m.visible = on; if (!on) return;
        const yC = li < 3 ? LAYERS[li] : 0.4, s0 = seatF(t - age), a = hash(k) * TAU, sp = 1.2 + 2.6 * hash(k + 1);
        m.position.set(...W("F", [s0[0] + Math.cos(a) * sp * Math.min(age, 0.6) + 0.3 * Math.sin(t * 3 + k), yC + (li < 3 ? 0.6 * Math.min(age, 0.4) - 1.2 * age : 0.6 * Math.sin(Math.min(1, age) * Math.PI) * hash(k)), s0[2] + Math.sin(a) * sp * Math.min(age, 0.6)]));
        m.quaternion.copy(cam.quaternion); m.rotateZ(t * (2 + 4 * hash(k + 2)) + k); });
      this.fLeaves.forEach((m, k) => { const per = 9 + 4 * hash(k), u = ((t + hash(k) * per) % per) / per, x = -4 + 8 * hash(k + 1), z = -3 + 7 * hash(k + 2);
        m.position.set(...W("F", [x + 0.5 * Math.sin(t * 1.3 + k), 14 * (1 - u), z + 0.4 * Math.cos(t * 1.1 + k)])); m.quaternion.copy(cam.quaternion); m.rotateZ(t * 1.5 + k); });
      this.butterflies.forEach((m, k) => { const a = t * (0.5 + 0.2 * k) + k * 2; m.position.set(...W("F", [-1.5 + 2.2 * Math.cos(a) + k, 1.2 + 0.4 * Math.sin(a * 2.3), 0.5 + 1.6 * Math.sin(a) - k * 0.8]));
        const mt = m.material as THREE.MeshBasicMaterial, tx = butterflyTex(Math.sin(t * 22 + k) > 0); if (mt.map !== tx) { mt.map = tx; mt.needsUpdate = true; } m.quaternion.copy(cam.quaternion); });
      this.shafts.forEach((m, k) => { m.quaternion.copy(cam.quaternion); m.rotateZ(0.25); (m.material as THREE.MeshBasicMaterial).opacity = 0.14 + 0.05 * Math.sin(t * 0.7 + k); });
      this.searchF.visible = t >= 38.77 && t < 41.2; if (this.searchF.visible) { this.searchF.position.set(...W("F", [-60 + 45 * (t - 38.77), 95, -12])); this.searchF.rotation.set(0, -Math.PI / 2, 0); this.searchF.scale.setScalar(0.8); }
    }

    // ================= R =================
    if (set === "R") {
      (this.ripple.material as THREE.MeshBasicMaterial).map!.offset.y = t * 0.55;
      const lf = leafAt(t); this.leafR.visible = !!lf; if (lf) { this.leafR.position.set(...W("R", lf)); this.leafR.quaternion.copy(cam.quaternion); this.leafR.rotateZ(t * 1.3); }
      const b = boatAt(t), bOn = t >= 55.69 && t < 61.75; this.boat.visible = bOn; if (bOn) { this.boat.position.set(...W("R", b)); this.boat.rotation.set(0.02 * Math.sin(t * 2), 0.05 * Math.sin(t * 0.6), 0.03 * Math.sin(t * 1.7)); }
      this.moon.visible = night > 0.05; if (this.moon.visible) { this.moon.position.copy(cam.position).add(V(18, 34, -40)); this.moon.quaternion.copy(cam.quaternion); this.moon.scale.setScalar(8); (this.moon.material as THREE.MeshBasicMaterial).opacity = night; }
      this.flies.forEach((m, k) => { const on = night > 0.2; m.visible = on; if (!on) return; const a = t * (0.4 + 0.3 * hash(k)) + k;
        m.position.set(...W("R", [SLEEP[0] - 2 + 5 * hash(k) + 0.4 * Math.sin(a), 0.5 + 1.8 * hash(k + 1) + 0.25 * Math.sin(a * 1.7), SLEEP[2] - 3 + 6 * hash(k + 2) + 0.4 * Math.cos(a)]));
        m.quaternion.copy(cam.quaternion); (m.material as THREE.MeshBasicMaterial).opacity = night * (0.35 + 0.65 * Math.max(0, Math.sin(t * (2 + 3 * hash(k + 3)) + k))); });
      this.shaftsR.forEach((m, k) => { m.quaternion.copy(cam.quaternion); m.rotateZ(-0.3); (m.material as THREE.MeshBasicMaterial).opacity = (1 - night) * (0.13 + 0.04 * Math.sin(t * 0.8 + k)); });
      const wading = !!jul && jul.mode === "walk" && jul.set === "R";
      this.rings.forEach((m, k) => { m.visible = wading; if (!wading || !jul) return; const u = ((t * 1.4 + k / 3) % 1); m.position.set(...W("R", [jul.p[0], 0.012, jul.p[2]])); m.scale.setScalar(0.3 + 1.1 * u); (m.material as THREE.MeshBasicMaterial).opacity = 0.8 * (1 - u); });
      this.rLeaves.forEach((m, k) => { const per = 8 + 5 * hash(k), u = ((t + hash(k) * per) % per) / per, z = 30 - 40 * hash(k + 2), x = rx(z) + (hash(k + 1) - 0.5) * 8;
        m.position.set(...W("R", [x + 0.5 * Math.sin(t * 1.2 + k), 12 * (1 - u), z])); m.quaternion.copy(cam.quaternion); m.rotateZ(t * 1.4 + k); });
      void PAI; void HUT;
    }

    // ---- os personagens ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(night > 0.5 ? "night" : "golden", camInfo);
    const st: Stage = { places: [], fx: [] };
    ep35(camInfo, t, set, st);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0; const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++); const [w, hh, kk] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, hh, kk, p.draw); a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      if (p.quat) a.mesh.quaternion.set(...p.quat); else a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2);
      a.mesh.castShadow = true; a.mesh.receiveShadow = false; used.push(a);   // V35: sem sombra de folha recortada no rosto/corpo (fica legível)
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
    void o; void clamp01; void ROW_R; void quad;
    return julW && shot.guard ? julW.clone().add(V(0, jul!.mode === "sit" ? 1.0 : Math.abs(jul!.roll ?? 0) > 45 ? 0.2 : 1.4, 0)) : focus;
  }
  reapply() { /* uma camada só */ }
}
