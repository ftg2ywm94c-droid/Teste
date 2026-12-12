// Vídeo 34 "O pedreiro que molhava a parede pronta": o mundo 3D (§14: PBR com texturas CC0 do Poly Haven; só os personagens são desenhados).
// O: a laje da obra de dia (sol baixo e quente + céu azul; sombras azul-violeta, nunca pretas). As duas paredes novas lado a lado:
// a dele (concreto que escurece molhado) e a do vizinho (seca, reboco, tinta creme, racha no dia 7). Andaime, betoneira, tijolos,
// sacos de cimento sem marca, tambor azul com a mangueira, a cidade ao longe. V: o mergulho dentro do concreto (grãos + água + bolo).
import * as THREE from "three";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";
import { Kit, V, Batch, boxGeo, quad } from "./build";
import { ctex, rng } from "./paint";
import { CHAR } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep34 } from "./cast34";
import {
  FPS, SETS, SetId, W, shotAt, cam34, rollAt, smooth, clamp01, SLAB, WALL, P1, P2, PED, BARREL, wet1At, wall2At, crackAt, tallyAt, bucket1At, bucket2At,
  throwAt, hoseOn, splashAt, HIT, sunAt, nozzleAt, rollerAt, vizAt, encAt, walkW, walkersOn, diveAt, dayAt, type V3, type LightName,
} from "./f34";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
let ASSETS: { tex: Record<string, Tex>; hdr: THREE.Texture } | null = null;
const TEXS: [string, string][] = [["concrete_floor_02", "corrida"], ["concrete_pavement", "corrida"], ["red_brick_03", "corrida"], ["white_plaster_rough_02", "corrida"],
  ["painted_plaster_wall", "corrida"], ["brown_planks_09", "carteiro"], ["asphalt_02", "corrida"]];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const tl = new THREE.TextureLoader(), hl = new HDRLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    kitP = Promise.all([
      Promise.all(TEXS.map(([n, d]) => Promise.all([tex(`${d}/ph/${n}/${n}_diff_1k.jpg`, true), tex(`${d}/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`${d}/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hl.loadAsync(staticFile("carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; }),
    ]).then(([ts, hdr]) => { ASSETS = { tex: Object.fromEntries(ts), hdr }; return {} as Kit; });
  }
  return kitP;
};

const M = (id: SetId, x: number, y: number, z: number, ry = 0) => { const o = SETS[id]; return new THREE.Matrix4().makeRotationY(ry).setPosition(o[0] + x, o[1] + y, o[2] + z); };
const INKC = "#16181d";
const font = (g: CanvasRenderingContext2D, w: number, px: number) => { g.font = `${w} ${px}px Poppins, sans-serif`; };

// ---------------- desenhos (canvas) ----------------
/** mancha molhada (alpha): borrões irregulares + escorridos para baixo */
const wetTex = (kind: "splash" | "wall") => ctex(`molhado34_${kind}`, 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512); const r = rng(kind === "splash" ? 41 : 42);
  if (kind === "splash") {
    for (let k = 0; k < 26; k++) { const a = r() * 6.28, d = r() * 150, x = 256 + d * Math.cos(a), y = 230 + d * Math.sin(a) * 0.8, rr = 40 + r() * 70;
      const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(255,255,255,0.95)"); gr.addColorStop(0.7, "rgba(255,255,255,0.7)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); }
    g.strokeStyle = "rgba(255,255,255,0.85)"; g.lineCap = "round";
    for (let k = 0; k < 9; k++) { const x = 140 + r() * 230, y0 = 260 + r() * 60, L = 90 + r() * 160; g.lineWidth = 8 + r() * 12; g.beginPath(); g.moveTo(x, y0); g.lineTo(x + (r() - 0.5) * 8, y0 + L); g.stroke(); }
    return;
  }
  g.fillStyle = "rgba(255,255,255,0.8)"; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 60; k++) { const x = r() * 512, y = r() * 512, rr = 30 + r() * 80, gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(255,255,255,0.35)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); }
  g.strokeStyle = "rgba(255,255,255,1)"; for (let k = 0; k < 22; k++) { const x = r() * 512, y0 = r() * 300, L = 80 + r() * 200; g.lineWidth = 5 + r() * 9; g.beginPath(); g.moveTo(x, y0); g.lineTo(x + (r() - 0.5) * 6, y0 + L); g.stroke(); }
});
/** a rachadura na parede bonita: dois estalinhos lá em cima e depois a rachadura descendo de cima a baixo (com galhos) */
const CRACK: [number, number][] = (() => { const r = rng(343), pts: [number, number][] = []; let x = 300; for (let i = 0; i <= 44; i++) { const y = (i / 44) * 640; x += (r() - 0.5) * 34 + (300 - x) * 0.15; x = Math.max(230, Math.min(370, x)); pts.push([x, y]); } return pts; })();
const crackTex = (t1: number, t2: number, run: number) => ctex(`racha34_${Math.round(t1 * 4)}_${Math.round(t2 * 4)}_${Math.round(run * 48)}`, 512, 640, (g) => {
  g.clearRect(0, 0, 512, 640); g.lineCap = "round"; g.lineJoin = "round";
  const line = (pts: [number, number][], w: number) => { if (pts.length < 2) return; g.strokeStyle = "rgba(40,30,26,1)"; g.lineWidth = w; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
    g.strokeStyle = "rgba(255,250,240,0.55)"; g.lineWidth = Math.max(1, w * 0.35); g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x + 2.5, y + 1) : g.moveTo(x + 2.5, y + 1))); g.stroke(); };
  if (t1 > 0) line([[300, 72], [300 + 10 * t1, 72 + 20 * t1], [296 + 14 * t1, 72 + 38 * t1]], 4);
  if (t2 > 0) line([[312, 112], [324 * 1 - 4 + 8 * t2, 112 + 26 * t2], [318 + 6 * t2, 112 + 46 * t2]], 4);
  if (run > 0) {
    const n = Math.max(2, Math.round(run * (CRACK.length - 1)) + 1), main = CRACK.slice(0, n);
    line(main, 15); for (let i = 5; i < n - 2; i += 8) { const [x, y] = CRACK[i], s = i % 16 === 5 ? 1 : -1; line([[x, y], [x + s * 26, y + 30], [x + s * 44, y + 62]], 4); }
  }
});
/** riscos de giz (dias molhados) */
const tallyTex = (n: number) => ctex(`giz34_${n}`, 256, 128, (g) => {
  g.clearRect(0, 0, 256, 128); g.strokeStyle = "rgba(250,248,240,0.92)"; g.lineCap = "round"; g.lineWidth = 7;
  for (let i = 0; i < Math.min(n, 4); i++) { g.beginPath(); g.moveTo(30 + i * 26, 22); g.lineTo(34 + i * 26, 106); g.stroke(); }
  if (n >= 5) { g.beginPath(); g.moveTo(16, 92); g.lineTo(130, 34); g.stroke(); }
  for (let i = 5; i < n; i++) { g.beginPath(); g.moveTo(160 + (i - 5) * 26, 22); g.lineTo(164 + (i - 5) * 26, 106); g.stroke(); }
});
const sackTex = () => ctex("saco34", 256, 160, (g) => {   // saco de cimento SEM marca
  g.fillStyle = "#d9cdb4"; g.fillRect(0, 0, 256, 160); g.fillStyle = "#b8862e"; g.fillRect(0, 98, 256, 30);
  g.fillStyle = "#5a4a3a"; font(g, 900, 40); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("CIMENTO", 128, 56); font(g, 800, 22); g.fillStyle = "#f6f0e4"; g.fillText("50 kg", 128, 113);
});
const splashTex = () => ctex("respingo34", 256, 128, (g) => { g.clearRect(0, 0, 256, 128); g.fillStyle = "#d6ecff"; g.strokeStyle = INKC; g.lineWidth = 5;
  for (const [x, y, r] of [[60, 76, 13], [96, 40, 15], [140, 30, 12], [180, 50, 14], [214, 82, 11], [128, 96, 10], [36, 104, 8]] as [number, number, number][]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); } });
const glowTex = () => ctex("sol34", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,250,1)"); gr.addColorStop(0.18, "rgba(255,250,225,1)"); gr.addColorStop(0.3, "rgba(255,230,170,0.55)"); gr.addColorStop(1, "rgba(255,210,140,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
const dustTex = () => ctex("po34", 64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 30); gr.addColorStop(0, "rgba(236,226,206,0.95)"); gr.addColorStop(1, "rgba(236,226,206,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
// ---- o mergulho ----
const diveBg = () => ctex("mergulho34", 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512); const gr = g.createRadialGradient(256, 256, 20, 256, 256, 252); gr.addColorStop(0, "#a8a49c"); gr.addColorStop(0.8, "#8a8680"); gr.addColorStop(0.95, "#5e5a56"); gr.addColorStop(1, "rgba(20,18,24,0)"); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  const r = rng(77); g.fillStyle = "rgba(60,58,54,0.25)"; for (let k = 0; k < 220; k++) { const a = r() * 6.28, d = r() * 230; g.beginPath(); g.arc(256 + d * Math.cos(a), 256 + d * Math.sin(a), 2 + r() * 4, 0, 7); g.fill(); }
});
const grainTex = (k: number) => ctex(`grao34_${k}`, 128, 128, (g) => {
  g.clearRect(0, 0, 128, 128); const r = rng(500 + k), pts: [number, number][] = []; for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.28, d = 38 + r() * 18; pts.push([64 + d * Math.cos(a), 64 + d * Math.sin(a)]); }
  g.fillStyle = ["#d2cdc2", "#c4beb2", "#dcd6ca"][k % 3]; g.strokeStyle = INKC; g.lineWidth = 6; g.lineJoin = "round"; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = "rgba(255,255,255,0.45)"; g.beginPath(); g.ellipse(52, 48, 14, 7, -0.5, 0, 7); g.fill();
});
const dropTex = () => ctex("gota34", 96, 128, (g) => { g.clearRect(0, 0, 96, 128); g.fillStyle = "#5fb4ff"; g.strokeStyle = INKC; g.lineWidth = 6; g.beginPath(); g.moveTo(48, 10); g.bezierCurveTo(70, 50, 86, 70, 86, 88); g.arc(48, 88, 38, 0, Math.PI); g.bezierCurveTo(10, 70, 26, 50, 48, 10); g.fill(); g.stroke();
  g.fillStyle = "rgba(255,255,255,0.7)"; g.beginPath(); g.ellipse(36, 82, 7, 12, 0.3, 0, 7); g.fill(); });
const linkTex = (broken: boolean) => ctex(`elo34_${broken ? 1 : 0}`, 128, 32, (g) => { g.clearRect(0, 0, 128, 32); g.fillStyle = broken ? "#d8322a" : "#ffd23a"; g.strokeStyle = INKC; g.lineWidth = 4;
  if (broken) { g.beginPath(); g.roundRect(4, 9, 48, 14, 7); g.fill(); g.stroke(); g.beginPath(); g.roundRect(76, 9, 48, 14, 7); g.fill(); g.stroke(); return; }
  g.beginPath(); g.roundRect(4, 9, 120, 14, 7); g.fill(); g.stroke(); });
const cakeTex = () => ctex("bolo34", 384, 384, (g) => {   // o bolo crescendo no forno (desenho, sem marca)
  g.clearRect(0, 0, 384, 384); g.lineJoin = "round"; g.lineWidth = 9; g.strokeStyle = INKC;
  g.fillStyle = "#e8e4dc"; g.beginPath(); g.roundRect(20, 40, 344, 320, 30); g.fill(); g.stroke();
  g.fillStyle = "#2a2a30"; g.beginPath(); g.roundRect(54, 100, 276, 210, 18); g.fill(); g.stroke();
  const gr = g.createRadialGradient(192, 200, 10, 192, 200, 150); gr.addColorStop(0, "#ffb050"); gr.addColorStop(1, "#c8502a"); g.fillStyle = gr; g.beginPath(); g.roundRect(64, 110, 256, 190, 14); g.fill();
  g.fillStyle = "#8a8a92"; g.fillRect(64, 266, 256, 10);
  g.fillStyle = "#e8a85a"; g.beginPath(); g.moveTo(110, 266); g.lineTo(110, 210); g.bezierCurveTo(110, 150, 274, 150, 274, 210); g.lineTo(274, 266); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = "#c8782e"; g.beginPath(); g.moveTo(110, 266); g.lineTo(274, 266); g.lineTo(274, 246); g.lineTo(110, 246); g.closePath(); g.fill();
  for (const x of [80, 160, 240, 300]) { g.fillStyle = "#f2f0ea"; g.beginPath(); g.arc(x, 70, 13, 0, 7); g.fill(); g.stroke(); }
});

type Light = { envI: number; sky: string; gnd: string; hemiI: number; fog: [string, number, number]; char: V3; side: V3; fill: number; bg: string };
const LIGHTS: Record<LightName, Light> = {
  obra: { envI: 0.45, sky: "#b8c8ff", gnd: "#8a7058", hemiI: 1.6, fog: ["#cfd8ea", 40, 420], char: [1.05, 1.0, 0.95], side: [0.84, 0.84, 1.0], fill: 0.9, bg: "#9cc0ec" },
  obra7: { envI: 0.55, sky: "#c8d4ff", gnd: "#9a7a5a", hemiI: 1.7, fog: ["#e6e2d8", 40, 380], char: [1.08, 1.02, 0.94], side: [0.86, 0.86, 1.0], fill: 0.8, bg: "#b8d0ee" },
  visao: { envI: 0, sky: "#000000", gnd: "#000000", hemiI: 0, fog: ["#141218", 50, 300], char: [1, 1, 1], side: [1, 1, 1], fill: 0, bg: "#141218" },
};

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private G: Record<SetId, THREE.Group> = { O: new THREE.Group(), V: new THREE.Group() };
  private sun = new THREE.DirectionalLight("#ffcf96", 3); private hemi = new THREE.HemisphereLight("#b8c8ff", "#8a7058", 1.5);
  private charFill = new THREE.PointLight("#9aa4ff", 0, 6, 1.4);
  private sunDisc!: THREE.Mesh;
  private wetA!: THREE.Mesh; private wetB!: THREE.Mesh; private dark2!: THREE.Mesh; private reboco!: THREE.Mesh; private paint!: THREE.Mesh; private crack!: THREE.Mesh; private tally!: THREE.Mesh;
  private pails: THREE.Group[] = []; private pailWater: THREE.Mesh[] = [];
  private jet: THREE.Mesh[] = []; private splash!: THREE.Mesh; private hose!: THREE.Mesh; private nozzle!: THREE.Mesh;
  private roller = new THREE.Group(); private barrow = new THREE.Group(); private sack!: THREE.Mesh; private board!: THREE.Mesh;
  private dust: THREE.Mesh[] = [];
  private diveBgM!: THREE.Mesh; private grains: THREE.Mesh[] = []; private drops: THREE.Mesh[] = []; private links: THREE.Mesh[] = []; private cake!: THREE.Mesh; private diveCrack!: THREE.Mesh;

  constructor(_kit: Kit) {
    const As = ASSETS!, Rt = this.root;
    for (const g of Object.values(this.G)) Rt.add(g);
    Rt.add(this.sun, this.sun.target, this.hemi, this.charFill);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02;
    const pbr = (key: string, rx: number, ry = rx, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = As.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(rx, ry); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const solid = (c: string, ro = 0.85, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: ro, ...ex });
    const r = rng(3434);
    const T = (x: number, y: number, z: number, ry = 0) => M("O", x, y, z, ry);

    // ================= O: a obra =================
    { const b = new Batch();
      const { x0, x1, z0, z1 } = SLAB;
      b.add(quad(V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0), V(x0, 0, z0), 1, 1), pbr("concrete_pavement", 5, 5, { color: new THREE.Color(0.66, 0.64, 0.62) }), T(0, 0, 0));
      b.add(boxGeo(V(x0, -0.25, z0), V(x1, 0, z1)), solid("#9a968e", 0.9), T(0, 0, 0));                                    // a espessura da laje
      // a rua lá embaixo e a cidade ao longe
      b.add(quad(V(-200, -6, 200), V(200, -6, 200), V(200, -6, -200), V(-200, -6, -200), 1, 1), pbr("asphalt_02", 60, 60, { color: new THREE.Color(0.7, 0.7, 0.72) }), T(0, 0, 0));
      for (let k = 0; k < 46; k++) { const a = (k / 46) * Math.PI * 2 + r() * 0.1, d = 34 + r() * 40, w = 6 + r() * 9, h = 8 + r() * 30, x = d * Math.sin(a), z = d * Math.cos(a);
        if (Math.abs(x) < 12 && Math.abs(z) < 12) continue;
        b.add(boxGeo(V(x - w / 2, -6, z - w / 2), V(x + w / 2, h - 6, z + w / 2)), solid(["#d8cfc2", "#c2b8aa", "#e6ddd0", "#b8b4b0", "#d6c2a8", "#c9d0d8"][k % 6], 0.9), T(0, 0, 0)); }
      // as duas paredes novas (concreto) + pilares e viga
      const conc = pbr("concrete_floor_02", 1.4, 1.75, { color: new THREE.Color(0.86, 0.85, 0.83) });
      for (const P of [P1, P2]) b.add(boxGeo(V(P.x0, 0, WALL.z - WALL.th), V(P.x1, WALL.h, WALL.z), 1), conc, T(0, 0, 0));
      const pil = pbr("concrete_floor_02", 0.4, 2.2, { color: new THREE.Color(0.8, 0.79, 0.77) });
      for (const px of [-3.0, 0.0, 3.0]) b.add(boxGeo(V(px - 0.18 - (px === 0 ? 0.32 : 0), 0, WALL.z - 0.3), V(px + 0.18 + (px === 0 ? 0.32 : 0), 3.05, WALL.z - 0.02)), pil, T(0, 0, 0));
      b.add(boxGeo(V(-3.2, WALL.h, WALL.z - 0.3), V(3.2, 3.15, WALL.z - 0.02)), pil, T(0, 0, 0));
      // vergalhões saindo dos pilares (a obra continua para cima)
      const reb = solid("#7a5040", 0.6, { metalness: 0.4 });
      for (const px of [-3.0, 0.0, 3.0]) for (const dx of [-0.1, 0.1]) for (const dz of [-0.22, -0.08]) b.add(new THREE.CylinderGeometry(0.012, 0.012, 1.0, 6), reb, T(px + dx, 3.65, WALL.z + dz));
      // paredes de tijolo ao fundo (outro trecho da obra) com vãos de janela
      const brick = pbr("red_brick_03", 2.5, 1.2, { color: new THREE.Color(1.0, 0.92, 0.88) });
      for (const [a, c] of [[-7.0, -4.2], [-3.0, -0.6], [0.8, 3.6], [5.0, 7.0]] as [number, number][]) b.add(boxGeo(V(a, 0, -5.4), V(c, 2.6, -5.2), 1), brick, T(0, 0, 0));
      b.add(boxGeo(V(-7.2, 0, -5.4), V(-7.0, 2.6, 2.0), 1), brick, T(0, 0, 0));
      // o andaime (tubos + tábuas) à direita, atrás da parede do vizinho
      { const tube = solid("#8c949e", 0.35, { metalness: 0.7 }), plank = pbr("brown_planks_09", 0.6, 2, { color: new THREE.Color(0.85, 0.72, 0.6) });
        const X0 = 3.55, X1 = 5.35, Z0 = -3.2, Z1 = -1.95;
        for (const x of [X0, X1]) for (const z of [Z0, Z1]) b.add(new THREE.CylinderGeometry(0.03, 0.03, 6.2, 8), tube, T(x, 3.1, z));
        for (const y of [0.2, 2.0, 4.0, 6.0]) { for (const z of [Z0, Z1]) b.add(new THREE.CylinderGeometry(0.025, 0.025, X1 - X0, 8).rotateZ(Math.PI / 2), tube, T((X0 + X1) / 2, y, z)); for (const x of [X0, X1]) b.add(new THREE.CylinderGeometry(0.025, 0.025, Z1 - Z0, 8).rotateX(Math.PI / 2), tube, T(x, y, (Z0 + Z1) / 2)); }
        for (const y of [2.0, 4.0]) b.add(boxGeo(V(X0, y + 0.03, Z0), V(X1, y + 0.08, Z1)), plank, T(0, 0, 0));
        for (const y0 of [0.2, 2.0, 4.0]) b.add(new THREE.CylinderGeometry(0.02, 0.02, Math.hypot(X1 - X0, 1.8), 8).rotateZ(Math.atan2(X1 - X0, 1.8)), tube, T((X0 + X1) / 2, y0 + 0.9, Z1));
        // um pano pendurado (balança com o vento: ambiente vivo)
      }
      // a betoneira (laranja) à esquerda, atrás
      { const or = solid("#e8752a", 0.45, { metalness: 0.2 }), dk = solid("#3a3a40", 0.5, { metalness: 0.4 });
        b.add(new THREE.CylinderGeometry(0.55, 0.38, 0.9, 20).rotateZ(0.9), or, T(-4.9, 1.15, -3.3)); b.add(new THREE.CylinderGeometry(0.42, 0.55, 0.12, 20).rotateZ(0.9), dk, T(-5.27, 0.88, -3.3));
        b.add(boxGeo(V(-5.4, 0, -3.7), V(-4.4, 0.6, -2.9)), dk, T(0, 0, 0)); b.add(new THREE.CylinderGeometry(0.25, 0.25, 0.08, 16).rotateX(Math.PI / 2), dk, T(-4.6, 0.25, -2.85)); }
      // pilhas de tijolos e sacos de cimento sem marca
      const brickS = pbr("red_brick_03", 0.6, 0.4, { color: new THREE.Color(1.0, 0.9, 0.85) });
      for (const [bx, bz, n] of [[-4.7, 0.6, 5], [-5.4, 1.4, 4], [4.6, 1.6, 3]] as [number, number, number][]) b.add(boxGeo(V(bx - 0.45, 0, bz - 0.3), V(bx + 0.45, 0.18 * n, bz + 0.3)), brickS, T(0, 0, 0));
      const sackM = new THREE.MeshStandardMaterial({ map: sackTex(), roughness: 0.9 });
      for (let k = 0; k < 7; k++) { const row = k < 4 ? 0 : 1, i = row ? k - 4 : k; b.add(boxGeo(V(-0.3, 0, -0.22), V(0.3, 0.16, 0.22)), sackM, T(3.6 + i * 0.62 + row * 0.3, row * 0.16, 0.25)); }
      // o tambor azul com a torneira (de onde sai a mangueira)
      b.add(new THREE.CylinderGeometry(0.3, 0.3, 0.88, 20), solid("#2f6fb8", 0.45), T(BARREL[0], 0.44, BARREL[2]));
      b.add(new THREE.CylinderGeometry(0.31, 0.31, 0.04, 20), solid("#24569a", 0.45), T(BARREL[0], 0.86, BARREL[2]));
      // baldes, enxada e uma colher de pedreiro no chão
      for (const [bx, bz] of [[-3.9, 0.3], [3.35, -0.25], [-0.15, -0.4]] as [number, number][]) { b.add(new THREE.CylinderGeometry(0.15, 0.12, 0.28, 16, 1, true), solid("#2a2a2e", 0.6, { side: THREE.DoubleSide }), T(bx, 0.14, bz)); b.add(new THREE.CylinderGeometry(0.12, 0.12, 0.01, 16), solid("#6a6660", 0.9), T(bx, 0.02, bz)); }
      b.add(new THREE.CylinderGeometry(0.018, 0.018, 1.3, 8).rotateZ(1.45), solid("#a87a4a", 0.6), T(-4.0, 0.03, 1.4)); b.add(boxGeo(V(-4.72, 0, 1.28), V(-4.6, 0.02, 1.52)), solid("#5a5e66", 0.4, { metalness: 0.6 }), T(0, 0, 0));
      // guarda-corpo na borda da laje (tubos + rodapé de madeira)
      { const tube = solid("#d8b02a", 0.5, { metalness: 0.3 });
        for (let x = -7.2; x <= 7.2; x += 1.8) b.add(new THREE.CylinderGeometry(0.025, 0.025, 1.1, 8), tube, T(x, 0.55, 7.3));
        for (const y of [0.5, 1.05]) b.add(new THREE.CylinderGeometry(0.022, 0.022, 14.4, 8).rotateZ(Math.PI / 2), tube, T(0, y, 7.3)); }
      b.build(this.G.O);

      // ---- camadas animadas das paredes ----
      const W1 = P1.x1 - P1.x0, W2 = P2.x1 - P2.x0, cx1 = (P1.x0 + P1.x1) / 2, cx2 = (P2.x0 + P2.x1) / 2;
      const wetM = (k: "splash" | "wall") => new THREE.MeshStandardMaterial({ color: "#4a4744", roughness: 0.22, metalness: 0.0, transparent: true, opacity: 0, alphaMap: wetTex(k), depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
      this.wetA = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.6), wetM("splash")); this.wetA.position.set(...W("O", [HIT[0], HIT[1], WALL.z + 0.004])); this.G.O.add(this.wetA);
      this.wetB = new THREE.Mesh(new THREE.PlaneGeometry(W1, WALL.h), wetM("wall")); this.wetB.position.set(...W("O", [cx1, WALL.h / 2, WALL.z + 0.005])); this.G.O.add(this.wetB);
      this.dark2 = new THREE.Mesh(new THREE.PlaneGeometry(W2, WALL.h), wetM("wall")); this.dark2.position.set(...W("O", [cx2, WALL.h / 2, WALL.z + 0.004])); this.G.O.add(this.dark2);
      this.reboco = new THREE.Mesh(new THREE.PlaneGeometry(W2, WALL.h), pbr("white_plaster_rough_02", 1.2, 1.5, { color: new THREE.Color(0.95, 0.93, 0.9) })); this.reboco.position.set(...W("O", [cx2, WALL.h / 2, WALL.z + 0.006])); this.G.O.add(this.reboco);
      this.paint = new THREE.Mesh(new THREE.PlaneGeometry(W2, 1).translate(0, 0.5, 0), pbr("painted_plaster_wall", 1.2, 1.5, { color: new THREE.Color(1.0, 0.92, 0.76) })); this.paint.position.set(...W("O", [cx2, 0, WALL.z + 0.009])); this.G.O.add(this.paint);
      this.crack = new THREE.Mesh(new THREE.PlaneGeometry(W2, WALL.h), new THREE.MeshStandardMaterial({ map: crackTex(0, 0, 0), transparent: true, roughness: 0.9, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
      this.crack.position.set(...W("O", [cx2, WALL.h / 2, WALL.z + 0.012])); this.crack.renderOrder = 2; this.G.O.add(this.crack);
      this.tally = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.25), new THREE.MeshStandardMaterial({ map: tallyTex(1), transparent: true, roughness: 0.9, depthWrite: false })); this.tally.position.set(...W("O", [P1.x1 - 0.42, 1.6, WALL.z + 0.014])); this.tally.renderOrder = 3; this.G.O.add(this.tally);

      // ---- os baldes ----
      for (let k = 0; k < 2; k++) { const g = new THREE.Group(), pm = solid(k ? "#3a3e46" : "#c8482e", 0.55, { side: THREE.DoubleSide });
        const body = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.12, 0.28, 20, 1, true), pm); body.position.y = 0.14; g.add(body);
        const bot = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.01, 20), pm); bot.position.y = 0.005; g.add(bot);
        const hd = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.007, 6, 20, Math.PI), solid("#9aa0a8", 0.3, { metalness: 0.8 })); hd.position.y = 0.28; g.add(hd);
        const wt = new THREE.Mesh(new THREE.CylinderGeometry(0.142, 0.142, 0.01, 20), new THREE.MeshStandardMaterial({ color: "#8ec4ee", roughness: 0.05, metalness: 0.1, emissive: "#203a50" })); wt.position.y = 0.23; g.add(wt); this.pailWater.push(wt);
        g.traverse((o) => { o.castShadow = true; }); this.pails.push(g); Rt.add(g); }
      // ---- a água: bolhas do jato + respingo + mangueira ----
      const waterM = new THREE.MeshStandardMaterial({ color: "#a8d6ff", roughness: 0.05, metalness: 0.1, emissive: "#2a5a7a", transparent: true, opacity: 0.88 });
      for (let k = 0; k < 26; k++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), waterM); m.visible = false; this.jet.push(m); Rt.add(m); }
      this.splash = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: splashTex(), transparent: true, depthWrite: false, toneMapped: false })); this.splash.renderOrder = 8; this.splash.visible = false; Rt.add(this.splash);
      this.hose = new THREE.Mesh(new THREE.BufferGeometry(), solid("#2a8a6a", 0.5)); this.hose.castShadow = true; Rt.add(this.hose);   // mangueira verde: só um detalhe
      this.nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.026, 0.14, 10), solid("#d8b02a", 0.4, { metalness: 0.5 })); Rt.add(this.nozzle);
      // ---- o rolo de tinta, o carrinho de mão, o saco no ombro, a prancheta ----
      { const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 1, 8).translate(0, 0.5, 0), solid("#c89a5a", 0.6)); pole.name = "pole"; this.roller.add(pole);
        const rl = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.26, 14).rotateZ(Math.PI / 2), solid("#f2e4c4", 0.95)); rl.name = "roll"; this.roller.add(rl);
        this.roller.traverse((o) => { o.castShadow = true; }); Rt.add(this.roller); }
      { const tray = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.22, 0.26, 4, 1, true).rotateY(Math.PI / 4).scale(1.4, 1, 0.9), solid("#3a7aa8", 0.5, { metalness: 0.3, side: THREE.DoubleSide })); tray.position.set(0, 0.48, 0); this.barrow.add(tray);
        const sand = new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 8).scale(1.2, 0.35, 0.75), solid("#c8a878", 0.95)); sand.position.set(0, 0.6, 0); this.barrow.add(sand);
        const wh = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 8, 16), solid("#2a2a2e", 0.8)); wh.position.set(0.48, 0.18, 0); this.barrow.add(wh);
        for (const z of [-0.22, 0.22]) { const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1.25, 8).rotateZ(Math.PI / 2 - 0.25), solid("#5a5e66", 0.4, { metalness: 0.6 })); hd.position.set(-0.05, 0.5, z); this.barrow.add(hd); }
        this.barrow.traverse((o) => { o.castShadow = true; }); Rt.add(this.barrow); }
      this.sack = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.15, 0.32), new THREE.MeshStandardMaterial({ map: sackTex(), roughness: 0.9 })); this.sack.castShadow = true; Rt.add(this.sack);
      this.board = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.32, 0.015), solid("#7a5032", 0.6)); { const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.25), solid("#f4f2ec", 0.9)); sh.position.set(0, -0.01, 0.009); this.board.add(sh); } this.board.castShadow = true; Rt.add(this.board);
      // ---- o pó da rachadura ----
      for (let k = 0; k < 22; k++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: dustTex(), transparent: true, depthWrite: false })); m.visible = false; m.renderOrder = 7; this.dust.push(m); Rt.add(m); }
      // ---- o sol no céu ----
      this.sunDisc = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: glowTex(), transparent: true, depthWrite: false, fog: false, toneMapped: false, color: new THREE.Color(2.2, 2.1, 1.9) })); this.sunDisc.renderOrder = -1; this.G.O.add(this.sunDisc);
    }

    // ================= V: o mergulho =================
    { this.diveBgM = new THREE.Mesh(new THREE.CircleGeometry(1.55, 64), new THREE.MeshBasicMaterial({ map: diveBg(), transparent: true, toneMapped: false, fog: false })); this.diveBgM.position.set(...W("V", [0, 1.5, -3])); this.G.V.add(this.diveBgM);
      const bm = (map: THREE.Texture, w: number, h: number, ro: number) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, toneMapped: false, fog: false })); m.renderOrder = ro; this.G.V.add(m); return m; };
      for (let k = 0; k < 14; k++) this.grains.push(bm(grainTex(k), 0.42, 0.42, 4));
      for (let k = 0; k < 16; k++) this.links.push(bm(linkTex(false), 0.5, 0.08, 3));
      for (let k = 0; k < 14; k++) this.drops.push(bm(dropTex(), 0.11, 0.15, 5));
      this.cake = bm(cakeTex(), 0.95, 0.95, 7);
      this.diveCrack = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 2.6), new THREE.MeshBasicMaterial({ map: crackTex(0, 0, 1), transparent: true, depthWrite: false, toneMapped: false, fog: false })); this.diveCrack.renderOrder = 6; this.G.V.add(this.diveCrack); }

    Rt.traverse((o) => { if ((o as THREE.Mesh).isMesh && !o.layers.isEnabled(NOINK)) o.layers.set(NOINK); });
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }
  private hoseKey = "";

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, shot = shotAt(t), set = shot.set, O = set === "O";
    const c = cam34(t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(rollAt(t));
    cam.fov = c.fov; cam.near = 0.02; cam.far = 3000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    for (const k of Object.keys(this.G) as SetId[]) this.G[k].visible = k === set;

    // ---- luz ----
    const L = LIGHTS[shot.light], As = ASSETS!, su = sunAt(t);
    const dir = V(...su.dir).normalize();
    this.sun.color.set(su.col); this.sun.intensity = O ? su.I : 0;
    this.sun.position.copy(focus).addScaledVector(dir, 60); this.sun.target.position.copy(focus);
    const s = this.sun.shadow.camera; s.left = -9; s.right = 9; s.top = 9; s.bottom = -9; s.near = 1; s.far = 160; s.updateProjectionMatrix();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI;
    scene.background = O ? As.hdr : new THREE.Color(L.bg); scene.backgroundIntensity = 1.0;
    scene.environment = L.envI > 0 ? As.hdr : null; scene.environmentIntensity = L.envI;
    scene.fog = new THREE.Fog(L.fog[0], L.fog[1], L.fog[2]);
    CHAR.uCharTint.value.set(...L.char); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);
    { const tc = cam.position.clone().sub(focus); tc.y = 0; tc.normalize(); this.charFill.position.copy(focus).addScaledVector(tc, 1.4).add(V(0, 0.6, 0)); this.charFill.intensity = L.fill; }
    { const sd = this.sunDisc; sd.position.copy(cam.position).addScaledVector(dir, 300); sd.quaternion.copy(cam.quaternion); sd.scale.setScalar(26 * su.big); }

    // ---- as paredes ----
    { const w1 = wet1At(t), a = this.wetA.material as THREE.MeshStandardMaterial, bmat = this.wetB.material as THREE.MeshStandardMaterial;
      if (t < 10.9) { const g = clamp01(w1 / 0.85); this.wetA.visible = g > 0.01; this.wetA.scale.setScalar(0.25 + 0.95 * g); a.opacity = 0.85 * Math.min(1, g * 1.6); this.wetB.visible = false; }
      else { this.wetA.visible = false; this.wetB.visible = true; bmat.opacity = 0.85 * w1; }
      const w2 = wall2At(t); (this.dark2.material as THREE.MeshStandardMaterial).opacity = 0.85 * w2.dark; this.dark2.visible = w2.dark > 0.01;
      this.reboco.visible = w2.rebocada; this.paint.visible = w2.paint > 0.01; this.paint.scale.y = WALL.h * Math.max(0.01, w2.paint);
      const ck = crackAt(t), cm = this.crack.material as THREE.MeshStandardMaterial, tx = crackTex(ck.tick1, ck.tick2, ck.run); this.crack.visible = ck.tick1 > 0;
      if (cm.map !== tx) { cm.map = tx; cm.needsUpdate = true; }
      const n = tallyAt(t), tm = this.tally.material as THREE.MeshStandardMaterial; this.tally.visible = n > 0; if (n > 0) { const tt = tallyTex(n); if (tm.map !== tt) { tm.map = tt; tm.needsUpdate = true; } } }

    // ---- os baldes ----
    { const b1 = bucket1At(t), b2 = bucket2At(t);
      const put = (g: THREE.Group, w: THREE.Mesh, b: { p: V3; tilt: number; water: number } | null) => { g.visible = O && !!b; if (!b) return;
        g.position.set(...b.p); const yaw = Math.atan2(cam.position.x - b.p[0], cam.position.z - b.p[2]); g.rotation.set(0, yaw, 0); g.rotateX(-b.tilt); w.visible = b.water > 0.5; };
      put(this.pails[0], this.pailWater[0], b1); put(this.pails[1], this.pailWater[1], b2); }
    // ---- a água ----
    { const th = throwAt(t), hon = O && hoseOn(t) && !!(t < 34.68 || t > 53.1 ? true : false);
      const nz = nozzleAt(t);
      this.jet.forEach((m, k) => {
        if (O && th >= 0 && k < 18) {   // a água do balde: uma "língua" de gotas voando até a parede
          const b0: V3 = [PED[0] + 0.5, 1.3, PED[2] - 0.15], hit: V3 = [HIT[0], HIT[1], WALL.z + 0.03], u = clamp01(th * 1.35 - k * 0.025);
          m.visible = u > 0 && u < 1; const x = b0[0] + (hit[0] - b0[0]) * u + 0.05 * Math.sin(k * 2.1), y = b0[1] + (hit[1] - b0[1]) * u + 0.35 * Math.sin(u * Math.PI) + 0.04 * Math.cos(k * 1.7), z = b0[2] + (hit[2] - b0[2]) * u;
          m.position.set(x, y, z); m.scale.setScalar((0.045 + 0.03 * ((k * 7) % 3) / 2) * (1 - 0.4 * u));
        } else if (hon && pedOnHose(t)) {   // o jato da mangueira: um arco de gotas que corre do bico até a parede
          const u = ((t * 2.2 + k / this.jet.length) % 1), p0 = nz.p, p1 = nz.hit;
          m.visible = true; m.position.set(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + 0.22 * Math.sin(u * Math.PI), p0[2] + (p1[2] - p0[2]) * u); m.scale.setScalar(0.022 + 0.01 * u);
        } else m.visible = false; });
      const sp = splashAt(t), spm = this.splash; spm.visible = O && sp >= 0; if (spm.visible) { spm.position.set(HIT[0], HIT[1] + 0.1 * sp, WALL.z + 0.18); spm.quaternion.copy(cam.quaternion); spm.scale.set(0.7 + 0.5 * sp, 0.35 + 0.25 * sp, 1); (spm.material as THREE.MeshBasicMaterial).opacity = 1 - sp; }
      // a mangueira: do tambor pelo chão até os pés dele e sobe até o bico (só quando ele segura)
      const holding = O && pedOnHose(t); this.hose.visible = O; this.nozzle.visible = holding;
      const key = holding ? `h${f}` : "chao";
      if (key !== this.hoseKey) { this.hoseKey = key;
        const p0 = V(...W("O", [BARREL[0] + 0.2, 0.6, BARREL[2]])), pts = [p0, V(...W("O", [BARREL[0] + 0.45, 0.03, BARREL[2] + 0.2])), V(...W("O", [-2.6, 0.03, 0.2])), V(...W("O", [PED[0] - 0.25, 0.03, PED[2] + 0.45]))];
        if (holding) { pts.push(V(PED[0] + 0.1, 0.5, PED[2] + 0.42)); pts.push(V(...nz.p).add(V(-0.04, -0.06, 0))); }
        else pts.push(V(PED[0] + 0.25, 0.03, PED[2] + 0.55));
        this.hose.geometry.dispose(); this.hose.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, 0.016, 6, false); }
      if (holding) { this.nozzle.position.set(...nz.p); const d = V(...nz.hit).sub(V(...nz.p)).normalize(); this.nozzle.quaternion.setFromUnitVectors(V(0, 1, 0), d); } }
    // ---- o rolo, o carrinho de mão, o saco, a prancheta ----
    { const vz = vizAt(t); this.roller.visible = O && !!vz?.roller;
      if (this.roller.visible) { const r0 = rollerAt(t), a = V(...r0.hand), tp = V(...r0.top), d = tp.clone().sub(a), L0 = d.length(); const pole = this.roller.getObjectByName("pole")!, roll = this.roller.getObjectByName("roll")!;
        this.roller.position.copy(a); pole.quaternion.setFromUnitVectors(V(0, 1, 0), d.clone().normalize()); pole.scale.set(1, L0, 1); roll.position.copy(d); roll.rotation.set(0, 0, 0); }
      const won = O && walkersOn(t); this.barrow.visible = won; this.sack.visible = false;
      if (won) { const p0 = walkW(0, t), p1 = walkW(1, t); this.barrow.position.set(p0[0] + 0.72, 0, p0[2]); this.barrow.rotation.set(0, 0, 0);
        this.sack.position.set(p1[0] - 0.44, 1.14, p1[2] - 0.06); this.sack.rotation.set(0, 0, 0.45); }
      const ec = encAt(t); this.board.visible = O && !!ec && t >= 7.8 && t < 10.9;
      if (this.board.visible && ec) { const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0), toC = cam.position.clone().sub(V(...ec.p)).setY(0).normalize();
        this.board.position.set(ec.p[0], 1.02, ec.p[2]).addScaledVector(right, -0.27).addScaledVector(toC, 0.22); this.board.rotation.set(-0.3, Math.atan2(toC.x, toC.z), 0); } }
    // ---- o pó da rachadura ----
    { const ck = crackAt(t); this.dust.forEach((m, k) => { const age = ck.dust - k * 0.09; m.visible = O && age > 0 && age < 1.4;
        if (m.visible) { const yTop = WALL.h - 0.1, y0 = yTop - (yTop - 0.2) * clamp01((k * 0.09) / 2.9), x0 = P2.x0 + 0.86 + 0.08 * Math.sin(k * 1.9);
          m.position.set(x0 + 0.05 * age, y0 - 0.8 * age * age, WALL.z + 0.08); m.quaternion.copy(cam.quaternion); m.scale.setScalar(0.05 + 0.04 * age); (m.material as THREE.MeshBasicMaterial).opacity = 1 - age / 1.4; } }); }
    // ---- o mergulho ----
    { const dv = diveAt(t); const on = set === "V" && !!dv;
      this.grains.forEach((m, k) => { m.visible = on; if (!on) return; const col = k % 5, row = Math.floor(k / 5), x = -1.0 + col * 0.5 + (row % 2) * 0.25 + 0.05 * Math.sin(k * 3.1), y = 1.5 + 0.9 - row * 0.62 + 0.05 * Math.cos(k * 2.3);
        const right = x > 0.05, crk = right ? dv!.crack : 0; m.position.set(...W("V", [x + (right ? 0.08 : -0.03) * crk, y + 0.012 * Math.sin(t * 2 + k), -2.95])); m.rotation.z = k * 0.7; m.scale.setScalar(1 + 0.04 * Math.sin(t * 3 + k)); });
      this.links.forEach((m, k) => { m.visible = on; if (!on) return; const a = this.grains[k % 14].position, b = this.grains[(k * 3 + 1) % 14].position;
        const mid = a.clone().add(b).multiplyScalar(0.5), d = b.clone().sub(a), right = mid.x - SETS.V[0] > 0.05, broken = right && dv!.crack > 0.5;
        m.visible = on && d.length() < 0.8 && dv!.links > 0.02; m.position.copy(mid).setZ(SETS.V[2] - 2.97); m.rotation.z = Math.atan2(d.y, d.x); m.scale.set((d.length() / 0.5) * dv!.links, 1, 1);
        const mm = m.material as THREE.MeshBasicMaterial, tx = linkTex(broken); if (mm.map !== tx) { mm.map = tx; mm.needsUpdate = true; } mm.opacity = right ? 1 - 0.5 * dv!.dry * (broken ? 0 : 1) : 1; });
      this.drops.forEach((m, k) => { m.visible = on; if (!on) return; const x = -1.05 + ((k * 37) % 21) / 10, y = 1.5 + 0.95 - ((k * 53) % 19) / 10, right = x > 0.05, dry = right ? dv!.dry : 0;
        m.visible = on && dry < 0.98; m.position.set(...W("V", [x, y + 0.4 * dry + 0.02 * Math.sin(t * 3 + k), -2.9])); m.scale.setScalar(1 - dry); });
      this.cake.visible = on && dv!.cake > 0.01; if (this.cake.visible) { this.cake.position.set(...W("V", [0.25, 2.15, -2.8])); this.cake.scale.setScalar(0.4 + 0.6 * dv!.cake); }
      this.diveCrack.visible = on && dv!.crack > 0.01; if (this.diveCrack.visible) { const cm = this.diveCrack.material as THREE.MeshBasicMaterial, tx = crackTex(0, 0, dv!.crack); if (cm.map !== tx) { cm.map = tx; cm.needsUpdate = true; } this.diveCrack.position.set(...W("V", [0.42, 1.5, -2.88])); } }

    // ---- os personagens ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup("day", camInfo);
    const st: Stage = { places: [], fx: [] };
    if (O) ep34(camInfo, t, st);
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
    void smooth; void dayAt; void bucket2At;
    return focus;
  }
  reapply() { /* uma camada só */ }
}

/** ele está com a mangueira na mão neste instante? */
const pedOnHose = (t: number) => (t >= 10.9 && t < 21.66 + 0.4) || (t >= 27.3 && t < 34.68);
