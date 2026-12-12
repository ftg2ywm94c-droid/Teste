// Vídeo 33 "O médico que bebeu as bactérias": o mundo 3D (§14: PBR com texturas CC0 do Poly Haven; só os personagens são desenhados).
// L: o laboratório à noite (luminária âmbar + luar azul + fill azul constante; sombras azul-violeta, nunca pretas).
// A: o auditório (congresso: luz fria de sala; Nobel: cortina azul, flores, refletor quente). C: a casa de manhã (pia, calendário,
// goteira). V: a "visão" (ocular do microscópio / tela do endoscópio) com as bactérias em sprites. Sem logos reais (medalha genérica).
import * as THREE from "three";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";
import { Kit, V, Batch, boxGeo, quad } from "./build";
import { ctex, rng } from "./paint";
import { CHAR } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep33 } from "./cast33";
import {
  FPS, SETS, SetId, W, shotAt, cam33, smooth, clamp01, LAB, BENCH, LWIN, GLASS0, MICRO, PHOTO, LAMP, MONITOR, STAGE, PODIUM, SCREEN, ROWS,
  HOUSE, SINK, LEAK, BUCKET, glassAt, slideAt, nobelDecor, calendarAt, breathAt, dropAt, stainAt, visionAt, lampOff, docAt, medalAt, type V3, type LightName, type Slide,
} from "./f33";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type HdrName = "day" | "night";
let ASSETS: { tex: Record<string, Tex>; hdr: Record<HdrName, THREE.Texture> } | null = null;
const TEXS: [string, string][] = [["concrete_floor_02", "corrida"], ["white_plaster_rough_02", "corrida"], ["yellow_plaster", "corrida"], ["brown_planks_09", "carteiro"],
  ["painted_concrete", "cherno"], ["wood_table_001", "carteiro"], ["brown_planks_04", "raio"], ["painted_plaster_wall", "corrida"]];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const tl = new THREE.TextureLoader(), hl = new HDRLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const hdr = (f: string) => hl.loadAsync(staticFile(f)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; });
    kitP = Promise.all([
      Promise.all(TEXS.map(([n, d]) => Promise.all([tex(`${d}/ph/${n}/${n}_diff_1k.jpg`, true), tex(`${d}/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`${d}/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hdr("carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_night_puresky/qwantani_night_puresky_2k.hdr"),
    ]).then(([ts, day, night]) => { ASSETS = { tex: Object.fromEntries(ts), hdr: { day, night } }; return {} as Kit; });
  }
  return kitP;
};

const M = (id: SetId, x: number, y: number, z: number, ry = 0) => { const o = SETS[id]; return new THREE.Matrix4().makeRotationY(ry).setPosition(o[0] + x, o[1] + y, o[2] + z); };
const INKC = "#16181d", VINHO = "#7a2638", MAG = "#d43a8c", YEL = "#ffd23a", RED = "#d8322a";
const font = (g: CanvasRenderingContext2D, w: number, px: number) => { g.font = `${w} ${px}px Poppins, sans-serif`; };

// ---------------- desenhos (canvas) ----------------
/** a bactéria: espiral magenta com rabinhos e dois olhos de ponto (fofa e meio assustadora) */
const bugTex = () => ctex("bug33", 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256); g.lineCap = "round"; g.lineJoin = "round";
  g.strokeStyle = INKC; g.lineWidth = 7; for (const k of [0, 1, 2, 3]) { g.beginPath(); g.moveTo(196, 120 + k * 6); g.bezierCurveTo(220, 100 + k * 14, 236, 150 + k * 6, 250, 120 + k * 12); g.stroke(); }
  const pts: [number, number][] = []; for (let i = 0; i <= 40; i++) { const u = i / 40, x = 40 + 150 * u, y = 128 + 26 * Math.sin(u * Math.PI * 3); pts.push([x, y]); }
  g.strokeStyle = INKC; g.lineWidth = 46; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
  g.strokeStyle = MAG; g.lineWidth = 32; g.stroke(); g.strokeStyle = "rgba(255,190,225,0.7)"; g.lineWidth = 8; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y - 8) : g.moveTo(x, y - 8))); g.stroke();
  g.fillStyle = "#ffffff"; for (const x of [48, 70]) { g.beginPath(); g.arc(x, 118, 9, 0, 7); g.fill(); } g.fillStyle = INKC; for (const x of [50, 72]) { g.beginPath(); g.arc(x, 119, 5, 0, 7); g.fill(); }
});
const pillTex = () => ctex("pilula33", 256, 128, (g) => {
  g.clearRect(0, 0, 256, 128); g.lineWidth = 9; g.strokeStyle = INKC;
  g.fillStyle = "#ffffff"; g.beginPath(); g.roundRect(14, 20, 228, 88, 44); g.fill(); g.save(); g.beginPath(); g.roundRect(14, 20, 228, 88, 44); g.clip(); g.fillStyle = VINHO; g.fillRect(128, 0, 140, 128); g.restore();
  g.beginPath(); g.roundRect(14, 20, 228, 88, 44); g.stroke(); g.beginPath(); g.moveTo(128, 20); g.lineTo(128, 108); g.stroke();
  g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.roundRect(40, 34, 160, 14, 7); g.fill();
});
/** o fundo da visão: ocular do microscópio (disco creme) ou tela do endoscópio (túnel rosa; avermelha com a inflamação) */
const visionTex = (kind: "micro" | "endo", red: number) => ctex(`visao33_${kind}_${Math.round(red * 8)}`, 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512);
  if (kind === "micro") { const gr = g.createRadialGradient(256, 256, 30, 256, 256, 250); gr.addColorStop(0, "#fff6e0"); gr.addColorStop(0.75, "#f2dcb4"); gr.addColorStop(0.93, "#c8a878"); gr.addColorStop(1, "rgba(40,30,60,0)"); g.fillStyle = gr; g.fillRect(0, 0, 512, 512); return; }
  const a = (c0: number[], c1: number[]) => `rgb(${c0.map((v, i) => Math.round(v + (c1[i] - v) * red)).join(",")})`;
  const gr = g.createRadialGradient(256, 256, 10, 256, 256, 252); gr.addColorStop(0, a([90, 30, 50], [80, 10, 20])); gr.addColorStop(0.35, a([214, 120, 130], [220, 60, 60])); gr.addColorStop(0.8, a([244, 168, 170], [236, 90, 80])); gr.addColorStop(0.96, a([200, 120, 130], [190, 50, 50])); gr.addColorStop(1, "rgba(20,10,20,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = a([226, 140, 150], [200, 50, 50]); g.lineWidth = 10; for (let k = 0; k < 9; k++) { const an = (k / 9) * Math.PI * 2; g.beginPath(); g.moveTo(256 + 60 * Math.cos(an), 256 + 60 * Math.sin(an)); g.quadraticCurveTo(256 + 170 * Math.cos(an + 0.3), 256 + 170 * Math.sin(an + 0.3), 256 + 235 * Math.cos(an + 0.15), 256 + 235 * Math.sin(an + 0.15)); g.stroke(); }
  g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.ellipse(200, 190, 40, 16, -0.6, 0, 7); g.fill();
});
/** o telão do congresso */
const slideTex = (s: Slide) => ctex(`slide33_${s}`, 1024, 540, (g) => {
  g.fillStyle = "#f6f4ee"; g.fillRect(0, 0, 1024, 540); g.lineJoin = "round"; g.lineCap = "round";
  const stomach = (cx: number, cy: number) => { g.fillStyle = "#f2a0a6"; g.strokeStyle = INKC; g.lineWidth = 12; g.beginPath(); g.moveTo(cx - 40, cy - 150); g.bezierCurveTo(cx - 60, cy - 60, cx - 160, cy - 40, cx - 150, cy + 50);
    g.bezierCurveTo(cx - 140, cy + 160, cx + 80, cy + 170, cx + 140, cy + 60); g.bezierCurveTo(cx + 180, cy - 20, cx + 90, cy - 90, cx + 30, cy - 40); g.bezierCurveTo(cx + 10, cy - 80, cx + 20, cy - 130, cx + 20, cy - 150); g.closePath(); g.fill(); g.stroke(); };
  if (s === "estresse") {
    stomach(260, 290);
    g.fillStyle = YEL; g.strokeStyle = INKC; g.lineWidth = 10; g.beginPath(); g.moveTo(400, 90); g.lineTo(330, 220); g.lineTo(380, 220); g.lineTo(320, 360); g.lineTo(450, 190); g.lineTo(395, 190); g.lineTo(450, 90); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = INKC; font(g, 900, 80); g.textAlign = "left"; g.textBaseline = "middle"; g.fillText("ÚLCERA", 500, 200); g.fillText("= ESTRESSE", 500, 320);
    return;
  }
  stomach(330, 290); const b = bugTex().image as HTMLCanvasElement;
  for (const [x, y, r] of [[270, 300, 0.3], [350, 250, -0.4], [380, 340, 0.8], [300, 380, -0.1]] as [number, number, number][]) { g.save(); g.translate(x, y); g.rotate(r); g.drawImage(b, -60, -60, 120, 120); g.restore(); }
  g.fillStyle = INKC; font(g, 900, 84); g.textAlign = "left"; g.textBaseline = "middle"; if (s !== "recusado") g.fillText("BACTÉRIA?", 540, 270);
  if (s === "recusado") { g.save(); g.translate(512, 290); g.rotate(-0.18); g.fillStyle = "rgba(255,255,255,0.75)"; g.fillRect(-310, -90, 620, 180); g.strokeStyle = RED; g.lineWidth = 18; g.strokeRect(-310, -90, 620, 180); g.fillStyle = RED; font(g, 900, 120); g.textAlign = "center"; g.fillText("RECUSADO", 0, 8); g.restore(); }
});
/** a esposa no porta-retrato (desenho 2D, sorrindo, sem nome) */
const photoTex = () => ctex("esposa33", 256, 320, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 320); gr.addColorStop(0, "#f4d9b0"); gr.addColorStop(1, "#e8b8a0"); g.fillStyle = gr; g.fillRect(0, 0, 256, 320);
  g.strokeStyle = INKC; g.lineWidth = 7; g.fillStyle = "#3a6a9a"; g.beginPath(); g.ellipse(128, 330, 110, 70, 0, Math.PI, 0); g.fill(); g.stroke();
  g.fillStyle = "#6a3a22"; g.beginPath(); g.ellipse(128, 160, 92, 108, 0, 0, 7); g.fill(); g.stroke();
  g.fillStyle = "#f0c9a6"; g.beginPath(); g.arc(128, 150, 70, 0, 7); g.fill(); g.stroke();
  g.fillStyle = "#6a3a22"; g.beginPath(); g.ellipse(128, 96, 76, 34, 0, Math.PI, 0); g.fill();
  g.fillStyle = INKC; for (const x of [104, 152]) { g.beginPath(); g.arc(x, 146, 7, 0, 7); g.fill(); }
  g.lineWidth = 6; g.beginPath(); g.arc(128, 166, 24, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke();
  g.fillStyle = "rgba(240,120,120,0.35)"; for (const x of [88, 168]) { g.beginPath(); g.arc(x, 176, 13, 0, 7); g.fill(); }
});
const DAYS = ["SEG", "TER", "QUA", "QUI", "SEX"];
const calTex = (i: number) => ctex(`cal33_${i}`, 256, 320, (g) => {
  g.fillStyle = "#ffffff"; g.fillRect(0, 0, 256, 320); g.fillStyle = "#c8323a"; g.fillRect(0, 0, 256, 80); g.fillStyle = "#ffffff"; font(g, 800, 48); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("DIA", 128, 42);
  g.fillStyle = INKC; font(g, 900, 110); g.fillText(DAYS[i], 128, 200); g.strokeStyle = "#c9ccd4"; g.lineWidth = 4; g.strokeRect(2, 2, 252, 316);
});
const outsideTex = (k: "noite" | "manha") => ctex(`fora33_${k}`, 256, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256);
  if (k === "noite") { gr.addColorStop(0, "#141c40"); gr.addColorStop(1, "#33406e"); } else { gr.addColorStop(0, "#9fc4f0"); gr.addColorStop(0.7, "#ffe2b8"); gr.addColorStop(1, "#ffd49a"); }
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  if (k === "noite") { g.fillStyle = "#f4f2e6"; g.beginPath(); g.arc(190, 60, 20, 0, 7); g.fill(); g.fillStyle = "#0e1430"; for (let i = 0; i < 6; i++) g.fillRect(i * 46, 170 - (i % 3) * 26, 40, 90); g.fillStyle = "#ffd88a"; for (let i = 0; i < 14; i++) g.fillRect(8 + (i * 37) % 250, 190 + (i * 13) % 50, 6, 8); }
  else { g.fillStyle = "rgba(80,96,120,0.5)"; for (let i = 0; i < 6; i++) g.fillRect(i * 46, 190 - (i % 3) * 22, 40, 80); }
});
const stainTexF = () => ctex("mancha33", 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256); for (let k = 0; k < 4; k++) { const gr = g.createRadialGradient(128, 128, 20 + k * 20, 128, 128, 60 + k * 26); gr.addColorStop(0, "rgba(120,90,50,0)"); gr.addColorStop(0.85, "rgba(120,90,50,0.35)"); gr.addColorStop(1, "rgba(120,90,50,0)"); g.fillStyle = gr; g.beginPath(); g.ellipse(128, 128, 60 + k * 26, 52 + k * 22, k * 0.4, 0, 7); g.fill(); }
  const c = g.createRadialGradient(128, 128, 0, 128, 128, 50); c.addColorStop(0, "rgba(90,66,40,0.75)"); c.addColorStop(1, "rgba(90,66,40,0)"); g.fillStyle = c; g.beginPath(); g.arc(128, 128, 50, 0, 7); g.fill();
});
const puffTex = () => ctex("bafo33", 256, 256, (g) => {   // o hálito: nuvenzinha verde-amarelada (o único verde, pequeno)
  g.clearRect(0, 0, 256, 256); g.strokeStyle = INKC; g.lineWidth = 7; g.fillStyle = "#b8d86a";
  g.beginPath(); for (const [x, y, r] of [[90, 140, 46], [140, 110, 56], [180, 150, 44], [130, 165, 50]] as [number, number, number][]) { g.moveTo(x + r, y); g.arc(x, y, r, 0, 7); } g.fill(); g.stroke();
  g.fillStyle = "#b8d86a"; for (const [x, y, r] of [[90, 140, 40], [140, 110, 50], [180, 150, 38], [130, 165, 44]] as [number, number, number][]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  g.strokeStyle = "#6a8a2a"; g.lineWidth = 6; for (const [x, y] of [[110, 130], [150, 140]]) { g.beginPath(); g.moveTo(x - 10, y); g.quadraticCurveTo(x, y - 14, x + 10, y); g.stroke(); }
});
const splashTex = () => ctex("respingo33", 256, 128, (g) => { g.clearRect(0, 0, 256, 128); g.fillStyle = "#cfe6ff"; g.strokeStyle = INKC; g.lineWidth = 5;
  for (const [x, y, r] of [[70, 70, 12], [110, 40, 14], [150, 45, 13], [190, 72, 11], [128, 88, 10]] as [number, number, number][]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); } });

type Light = { hdr: HdrName; envI: number; dir: V3; sunI: number; sunCol: string; sky: string; gnd: string; hemiI: number; fog: [string, number, number]; char: V3; side: V3; stage: "day" | "night"; fill: number; bg: string };
const LIGHTS: Record<LightName, Light> = {
  lab: { hdr: "night", envI: 0.08, dir: [-0.25, 0.55, -0.8], sunI: 0.9, sunCol: "#8fa6ff", sky: "#8a92d8", gnd: "#3e3650", hemiI: 2.2, fog: ["#1c2038", 30, 300], char: [1.0, 0.95, 0.98], side: [0.78, 0.8, 1.0], stage: "night", fill: 2.2, bg: "#0b0d18" },
  congresso: { hdr: "day", envI: 0.25, dir: [0.2, 0.9, 0.4], sunI: 1.6, sunCol: "#eef2ff", sky: "#dfe4f4", gnd: "#7a7068", hemiI: 2.2, fog: ["#c8ccd8", 40, 300], char: [1.0, 1.0, 1.02], side: [0.86, 0.88, 1.0], stage: "day", fill: 1.0, bg: "#20222a" },
  nobel: { hdr: "night", envI: 0.12, dir: [0.1, 0.8, 0.6], sunI: 0.6, sunCol: "#ffd0a0", sky: "#7a78b8", gnd: "#3a2e40", hemiI: 1.5, fog: ["#1e1a2c", 40, 300], char: [1.05, 0.99, 0.94], side: [0.86, 0.82, 1.0], stage: "day", fill: 1.4, bg: "#0e0c18" },
  casa: { hdr: "day", envI: 0.35, dir: [0.4, 0.32, -0.86], sunI: 3.2, sunCol: "#ffc68a", sky: "#c2c8ff", gnd: "#7a6050", hemiI: 1.7, fog: ["#d8c8b8", 30, 300], char: [1.05, 1.0, 0.95], side: [0.86, 0.84, 1.0], stage: "day", fill: 1.1, bg: "#d8c8b8" },
  visao: { hdr: "night", envI: 0, dir: [0, 1, 0], sunI: 0, sunCol: "#ffffff", sky: "#000000", gnd: "#000000", hemiI: 0, fog: ["#140c1e", 50, 300], char: [1, 1, 1], side: [1, 1, 1], stage: "night", fill: 0, bg: "#140c1e" },
};

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private G: Record<SetId, THREE.Group> = { L: new THREE.Group(), A: new THREE.Group(), C: new THREE.Group(), V: new THREE.Group() };
  private sun = new THREE.DirectionalLight("#ffc68a", 3); private hemi = new THREE.HemisphereLight("#c2c8ff", "#7a6050", 1.5);
  private charFill = new THREE.PointLight("#9aa4ff", 0, 6, 1.4);
  private lampL = new THREE.SpotLight("#ffb46a", 0, 6, 0.9, 0.6, 1.3); private lampFill = new THREE.PointLight("#ffb46a", 0, 5, 1.5); private lampMat!: THREE.MeshBasicMaterial;
  private monL = new THREE.PointLight("#ff9aa8", 0, 2.5, 1.6);
  private spot = new THREE.SpotLight("#ffd2a0", 0, 18, 0.32, 0.5, 1.2);
  private winL = new THREE.SpotLight("#ffd9a8", 0, 9, 0.9, 0.8, 1.2);
  private glass = new THREE.Group(); private liquid!: THREE.Mesh; private bubbles: THREE.Mesh[] = [];
  private slideMat!: THREE.MeshBasicMaterial; private screen!: THREE.Mesh; private monMat!: THREE.MeshBasicMaterial; private curtain = new THREE.Group(); private flowers = new THREE.Group();
  private medal = new THREE.Group(); private calMat!: THREE.MeshStandardMaterial; private stain!: THREE.Mesh; private drop!: THREE.Mesh; private splash!: THREE.Mesh; private puff!: THREE.Mesh;
  private visBg!: THREE.Mesh; private bugs: THREE.Mesh[] = []; private pill!: THREE.Mesh;

  constructor(_kit: Kit) {
    const As = ASSETS!, Rt = this.root;
    for (const g of Object.values(this.G)) Rt.add(g);
    Rt.add(this.sun, this.sun.target, this.hemi, this.charFill, this.lampL, this.lampL.target, this.lampFill, this.monL, this.spot, this.spot.target, this.winL, this.winL.target);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02;
    this.lampL.castShadow = true; this.lampL.shadow.mapSize.set(1024, 1024); this.lampL.shadow.bias = -0.0006;
    this.spot.castShadow = false;
    const pbr = (key: string, rep: number, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = As.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(rep, rep); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const solid = (c: string, ro = 0.85, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: ro, ...ex });
    const glassM = new THREE.MeshStandardMaterial({ color: "#dfeaf2", roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.16, depthWrite: false });
    const r = rng(3333);

    // ================= L: o laboratório =================
    { const b = new Batch(), T = (x: number, y: number, z: number, ry = 0) => M("L", x, y, z, ry);
      const { x0, x1, z0, z1, h } = LAB;
      b.add(quad(V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0), V(x0, 0, z0), 1, 1), pbr("concrete_floor_02", 3, { color: new THREE.Color(0.78, 0.8, 0.86) }), T(0, 0, 0));
      b.add(quad(V(x0, h, z0), V(x1, h, z0), V(x1, h, z1), V(x0, h, z1), 1, 1), solid("#d8dce6", 0.95), T(0, 0, 0));
      const wall = pbr("painted_plaster_wall", 1.6, { color: new THREE.Color(1.0, 0.97, 0.95) });
      const fw = (a: number, c: number, y0: number, y1: number) => b.add(boxGeo(V(a, y0, z0 - 0.15), V(c, y1, z0), 1.2), wall, T(0, 0, 0));
      fw(x0, LWIN.x0, 0, h); fw(LWIN.x1, x1, 0, h); fw(LWIN.x0, LWIN.x1, 0, LWIN.y0); fw(LWIN.x0, LWIN.x1, LWIN.y1, h);
      b.add(boxGeo(V(x0 - 0.15, 0, z0), V(x0, h, z1), 1.2), wall, T(0, 0, 0)); b.add(boxGeo(V(x1, 0, z0), V(x1 + 0.15, h, z1), 1.2), wall, T(0, 0, 0));
      // azulejo meia-parede atrás (detalhe de laboratório)
      b.add(boxGeo(V(x0, 0, z0), V(LWIN.x0, 1.05, z0 + 0.02)), solid("#bfd2dc", 0.4), T(0, 0, 0)); b.add(boxGeo(V(LWIN.x1, 0, z0), V(x1, 1.05, z0 + 0.02)), solid("#bfd2dc", 0.4), T(0, 0, 0));
      const frame = solid("#e8ecf2", 0.5);
      b.add(boxGeo(V(LWIN.x0 - 0.06, LWIN.y0 - 0.06, z0 - 0.05), V(LWIN.x1 + 0.06, LWIN.y0, z0 + 0.1)), frame, T(0, 0, 0));
      b.add(boxGeo(V((LWIN.x0 + LWIN.x1) / 2 - 0.025, LWIN.y0, z0 - 0.08), V((LWIN.x0 + LWIN.x1) / 2 + 0.025, LWIN.y1, z0 - 0.04)), frame, T(0, 0, 0));
      const om = new THREE.Mesh(new THREE.PlaneGeometry(LWIN.x1 - LWIN.x0 + 0.5, LWIN.y1 - LWIN.y0 + 0.5), new THREE.MeshBasicMaterial({ map: outsideTex("noite"), fog: false, toneMapped: false, color: new THREE.Color(1.2, 1.2, 1.3) }));
      om.applyMatrix4(T((LWIN.x0 + LWIN.x1) / 2, (LWIN.y0 + LWIN.y1) / 2, z0 - 0.7)); this.G.L.add(om);
      // estantes na parede do fundo com frascos
      const shelf = solid("#c8b49a", 0.6);
      for (const sx of [[-3.0, -1.35], [1.0, 3.0]] as [number, number][]) for (const sy of [1.25, 1.75, 2.25]) {
        b.add(boxGeo(V(sx[0], sy, z0), V(sx[1], sy + 0.03, z0 + 0.32)), shelf, T(0, 0, 0));
        for (let xx = sx[0] + 0.12; xx < sx[1] - 0.1; xx += 0.14 + r() * 0.12) { const hh = 0.12 + r() * 0.18, col = ["#8a3a4a", "#3a5a8a", "#c89a3a", "#6a7a8a", "#e8e4dc", "#9a5a3a"][Math.floor(r() * 6)];
          b.add(new THREE.CylinderGeometry(0.04 + r() * 0.02, 0.05, hh, 12), solid(col, 0.3, { metalness: 0.05 }), T(xx, sy + 0.03 + hh / 2, z0 + 0.16)); } }
      // a bancada-ilha: armário branco + tampo de madeira escura
      b.add(boxGeo(V(BENCH.x0 + 0.04, 0, BENCH.z0 + 0.04), V(BENCH.x1 - 0.04, BENCH.top - 0.05, BENCH.z1 - 0.04)), solid("#e9ecf0", 0.5), T(0, 0, 0));
      for (let xx = BENCH.x0 + 0.1; xx < BENCH.x1 - 0.2; xx += 0.62) b.add(boxGeo(V(xx, 0.12, BENCH.z1 - 0.035), V(xx + 0.56, BENCH.top - 0.12, BENCH.z1 - 0.03)), solid("#dde1e8", 0.5), T(0, 0, 0));
      b.add(boxGeo(V(BENCH.x0, BENCH.top - 0.05, BENCH.z0), V(BENCH.x1, BENCH.top, BENCH.z1)), pbr("wood_table_001", 1, { color: new THREE.Color(0.62, 0.52, 0.48) }), T(0, 0, 0));
      // o microscópio
      { const mt = solid("#2c3038", 0.35, { metalness: 0.6 }), wt = solid("#e8e8ec", 0.4, { metalness: 0.2 }), [mx, my, mz] = MICRO;
        b.add(boxGeo(V(mx - 0.1, my, mz - 0.12), V(mx + 0.1, my + 0.04, mz + 0.1)), mt, T(0, 0, 0));
        b.add(boxGeo(V(mx - 0.03, my + 0.04, mz - 0.11), V(mx + 0.03, my + 0.34, mz - 0.05)), wt, T(0, 0, 0));
        b.add(boxGeo(V(mx - 0.08, my + 0.13, mz - 0.06), V(mx + 0.08, my + 0.15, mz + 0.08)), mt, T(0, 0, 0));
        b.add(new THREE.CylinderGeometry(0.03, 0.035, 0.24, 16).rotateX(-0.45), wt, T(mx, my + 0.36, mz + 0.0));
        b.add(new THREE.CylinderGeometry(0.022, 0.022, 0.08, 12).rotateX(-0.45), mt, T(mx, my + 0.48, mz - 0.06)); }
      // placas de Petri, frascos, estante de tubos
      for (const [px, pz] of [[-0.3, 0.12], [-0.12, 0.2], [-0.22, -0.05]] as [number, number][]) { b.add(new THREE.CylinderGeometry(0.06, 0.06, 0.015, 24), glassM, T(px, BENCH.top + 0.008, pz)); b.add(new THREE.CylinderGeometry(0.055, 0.055, 0.006, 24), solid("#e8c86a", 0.6), T(px, BENCH.top + 0.004, pz)); }
      b.add(new THREE.ConeGeometry(0.08, 0.18, 20, 1, true), glassM, T(-1.05, BENCH.top + 0.09, 0.1)); b.add(new THREE.ConeGeometry(0.06, 0.08, 20), solid("#c88a3a", 0.3), T(-1.05, BENCH.top + 0.04, 0.1));
      b.add(boxGeo(V(0.45, BENCH.top, -0.28), V(0.72, BENCH.top + 0.07, -0.18)), solid("#9aa0aa", 0.5), T(0, 0, 0));
      for (let k = 0; k < 4; k++) b.add(new THREE.CylinderGeometry(0.012, 0.012, 0.16, 8), solid(["#c84a5a", "#e8c86a", "#7a9ac8", "#e8e4dc"][k], 0.3), T(0.49 + k * 0.065, BENCH.top + 0.1, -0.23));
      // a luminária de mesa (a luz principal à noite)
      { const [lx, ly, lz] = LAMP, mt = solid("#3a2a2a", 0.4, { metalness: 0.4 });
        b.add(new THREE.CylinderGeometry(0.08, 0.09, 0.03, 20), mt, T(lx, ly + 0.015, lz)); b.add(new THREE.CylinderGeometry(0.012, 0.012, 0.42, 8), mt, T(lx, ly + 0.23, lz));
        b.add(new THREE.CylinderGeometry(0.012, 0.012, 0.3, 8).rotateZ(1.0), mt, T(lx - 0.12, ly + 0.5, lz));
        this.lampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 1.6, 1.0) });
        const shade = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.14, 20, 1, true), solid(VINHO, 0.5, { side: THREE.DoubleSide })); shade.applyMatrix4(T(lx - 0.25, ly + 0.58, lz)); shade.castShadow = true; this.G.L.add(shade);
        const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), this.lampMat); bulb.applyMatrix4(T(lx - 0.25, ly + 0.53, lz)); bulb.layers.set(NOINK); this.G.L.add(bulb);
        this.lampL.position.set(...W("L", [lx - 0.25, ly + 0.55, lz])); this.lampL.target.position.set(...W("L", [lx - 0.55, BENCH.top, lz + 0.15]));
        this.lampFill.position.set(...W("L", [lx - 0.3, ly + 0.45, lz + 0.25])); }
      // o porta-retrato (a esposa)
      { const [fx, fy, fz] = PHOTO, g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.22, 0.02), solid("#6a4a32", 0.5)));
        const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.19), new THREE.MeshStandardMaterial({ map: photoTex(), roughness: 0.6 })); pm.position.z = 0.011; g.add(pm);
        g.position.set(...W("L", [fx, fy + 0.11, fz])); g.rotation.set(-0.15, -0.35, 0); g.traverse((o) => { o.castShadow = true; }); this.G.L.add(g); }
      // banquetas atrás da bancada? não: o médico fica de pé, sem móvel perto do cartão. Uma pia e uma maca no canto do exame.
      b.add(boxGeo(V(-3.2, 0, 1.2), V(-2.6, 0.9, 2.8)), solid("#e9ecf0", 0.5), T(0, 0, 0)); b.add(boxGeo(V(-3.2, 0.9, 1.2), V(-2.55, 0.94, 2.8)), solid("#5a5e66", 0.4), T(0, 0, 0));
      { const [mx, , mz] = MONITOR, mt = solid("#4a4e58", 0.4, { metalness: 0.5 });
        b.add(boxGeo(V(mx - 0.3, 0.1, mz - 0.25), V(mx + 0.3, 0.14, mz + 0.25)), mt, T(0, 0, 0)); b.add(boxGeo(V(mx - 0.03, 0.14, mz - 0.03), V(mx + 0.03, 1.05, mz + 0.03)), mt, T(0, 0, 0));
        b.add(boxGeo(V(mx - 0.36, 1.05, mz - 0.06), V(mx + 0.36, 1.62, mz)), solid("#1e2026", 0.4), T(0, 0, 0));
        this.monMat = new THREE.MeshBasicMaterial({ map: visionTex("endo", 0), toneMapped: false });
        const sm = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 0.5), this.monMat); sm.applyMatrix4(T(mx, 1.335, mz + 0.002)); sm.layers.set(NOINK); this.G.L.add(sm);
        this.monL.position.set(...W("L", [mx, 1.33, mz + 0.4]));
        b.add(boxGeo(V(mx - 1.9, 0, mz - 0.35), V(mx - 0.7, 0.7, mz + 0.35)), solid("#c9d2dc", 0.6), T(0, 0, 0)); }   // a maca
      b.build(this.G.L); }

    // o copo (3D): vidro + caldo âmbar turvo + bolhinhas
    { const gm = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.036, 0.13, 24, 1, true), glassM); gm.position.y = 0.065; this.glass.add(gm);
      const bot = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.01, 24), glassM); bot.position.y = 0.005; this.glass.add(bot);
      this.liquid = new THREE.Mesh(new THREE.CylinderGeometry(0.039, 0.035, 1, 24).translate(0, 0.5, 0), new THREE.MeshStandardMaterial({ color: "#c8902e", roughness: 0.3, transparent: true, opacity: 0.88, emissive: "#3a2008" }));
      this.liquid.position.y = 0.01; this.liquid.renderOrder = 3; this.glass.add(this.liquid);
      for (let k = 0; k < 5; k++) { const bm = new THREE.Mesh(new THREE.SphereGeometry(0.006, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffe8b0" })); this.bubbles.push(bm); this.glass.add(bm); }
      this.glass.traverse((o) => o.layers.set(NOINK)); Rt.add(this.glass); }

    // ================= A: o auditório =================
    { const b = new Batch(), T = (x: number, y: number, z: number, ry = 0) => M("A", x, y, z, ry);
      const X0 = -6, X1 = 6, Z0 = -5.5, Z1 = 9.5, H = 6;
      b.add(quad(V(X0, 0, Z1), V(X1, 0, Z1), V(X1, 0, Z0), V(X0, 0, Z0), 1, 1), pbr("brown_planks_09", 5, { color: new THREE.Color(0.8, 0.66, 0.56) }), T(0, 0, 0));
      const wall = solid("#cfc6bc", 0.9);
      b.add(boxGeo(V(X0, 0, Z0 - 0.15), V(X1, H, Z0), 1.2), wall, T(0, 0, 0)); b.add(boxGeo(V(X0 - 0.15, 0, Z0), V(X0, H, Z1), 1.2), wall, T(0, 0, 0)); b.add(boxGeo(V(X1, 0, Z0), V(X1 + 0.15, H, Z1), 1.2), wall, T(0, 0, 0));
      b.add(boxGeo(V(X0, 0, Z1), V(X1, H, Z1 + 0.15), 1.2), wall, T(0, 0, 0));
      b.add(quad(V(X0, H, Z0), V(X1, H, Z0), V(X1, H, Z1), V(X0, H, Z1), 1, 1), solid("#3a3a44", 0.9), T(0, 0, 0));
      // painéis de madeira nas laterais
      for (let z = -4; z < 9; z += 2.2) for (const xs of [X0 + 0.02, X1 - 0.08]) b.add(boxGeo(V(xs, 0.6, z), V(xs + 0.06, 3.2, z + 1.9)), solid("#8a5a3a", 0.6), T(0, 0, 0));
      // o palco
      b.add(boxGeo(V(STAGE.x0, 0, STAGE.z0), V(STAGE.x1, STAGE.y, STAGE.z1)), pbr("brown_planks_09", 3, { color: new THREE.Color(0.62, 0.42, 0.32) }), T(0, 0, 0));
      b.add(boxGeo(V(STAGE.x0, 0, STAGE.z1 - 0.02), V(STAGE.x1, STAGE.y, STAGE.z1)), solid("#2a2430", 0.8), T(0, 0, 0));
      // o púlpito
      { const [px, py, pz] = PODIUM, wd = solid("#6a3a2a", 0.5); b.add(boxGeo(V(px - 0.32, py, pz - 0.18), V(px + 0.32, py + 1.0, pz + 0.18)), wd, T(0, 0, 0));
        b.add(boxGeo(V(px - 0.36, py + 1.0, pz - 0.22), V(px + 0.36, py + 1.05, pz + 0.22)), wd, T(0, 0, 0)); b.add(boxGeo(V(px - 0.2, py + 0.4, pz + 0.18), V(px + 0.2, py + 0.7, pz + 0.19)), solid("#d8b45a", 0.4, { metalness: 0.5 }), T(0, 0, 0)); }
      // o telão
      b.add(boxGeo(V(SCREEN.x0 - 0.08, SCREEN.y0 - 0.08, SCREEN.z - 0.04), V(SCREEN.x1 + 0.08, SCREEN.y1 + 0.08, SCREEN.z)), solid("#1a1a20", 0.5), T(0, 0, 0));
      this.slideMat = new THREE.MeshBasicMaterial({ map: slideTex("estresse"), toneMapped: false, color: new THREE.Color(0.95, 0.95, 0.95) });
      const sm = new THREE.Mesh(new THREE.PlaneGeometry(SCREEN.x1 - SCREEN.x0, SCREEN.y1 - SCREEN.y0), this.slideMat); sm.applyMatrix4(T(0, (SCREEN.y0 + SCREEN.y1) / 2, SCREEN.z + 0.005)); sm.layers.set(NOINK); this.G.A.add(sm); this.screen = sm;
      // as poltronas (estofado + encosto): a plateia senta na borda da frente
      const seatM = solid(VINHO, 0.9), legM = solid("#2a2a30", 0.5, { metalness: 0.5 });
      for (let rr = 0; rr < ROWS.n; rr++) { const zr = ROWS.z0 + rr * ROWS.dz;
        for (let c = 0; c < ROWS.nx; c++) { if (c === 5) continue; const x = ROWS.x0 + c * ROWS.dx;
          b.add(boxGeo(V(x - 0.3, ROWS.seat - 0.1, zr - 0.25), V(x + 0.3, ROWS.seat, zr + 0.25)), seatM, T(0, 0, 0));
          b.add(boxGeo(V(x - 0.3, ROWS.seat, zr - 0.3), V(x + 0.3, 1.0, zr - 0.22)), seatM, T(0, 0, 0));
          b.add(boxGeo(V(x - 0.04, 0, zr - 0.05), V(x + 0.04, ROWS.seat - 0.1, zr + 0.05)), legM, T(0, 0, 0)); } }
      b.build(this.G.A);
      // Nobel: cortina azul-marinho cobrindo o telão + flores na boca do palco (só na cena 11)
      { const cm = solid("#1e2a5a", 0.95); for (let k = 0; k < 30; k++) { const x = STAGE.x0 + 0.1 + k * 0.28, m = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 5.3, 10), cm); m.position.set(...W("A", [x, 2.65, STAGE.z0 + 0.25])); m.receiveShadow = true; this.curtain.add(m); }
        const fl = ["#f2c84a", "#ffffff", "#e86a8a", "#f29a4a"], leaf = solid("#4a6a3a", 0.8);
        for (let k = 0; k < 14; k++) { const x = STAGE.x0 + 0.5 + k * 0.56; const base = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), leaf); base.position.set(...W("A", [x, STAGE.y + 0.12, STAGE.z1 - 0.25])); base.scale.y = 0.6; this.flowers.add(base);
          for (let j = 0; j < 5; j++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), solid(fl[(k + j) % 4], 0.7)); s.position.set(...W("A", [x + (r() - 0.5) * 0.3, STAGE.y + 0.22 + r() * 0.08, STAGE.z1 - 0.25 + (r() - 0.5) * 0.2])); this.flowers.add(s); } }
        this.G.A.add(this.curtain, this.flowers); }
      // a medalha (dourada, genérica)
      { const gold = new THREE.MeshStandardMaterial({ color: "#e8b84a", metalness: 0.9, roughness: 0.25, emissive: "#4a3008" });
        const d = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.012, 32).rotateX(Math.PI / 2), gold); this.medal.add(d);
        const rib = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.12, 0.004), solid("#2a3a8a", 0.6)); rib.position.set(0, 0.1, -0.004); this.medal.add(rib);
        this.medal.traverse((o) => o.layers.set(NOINK)); Rt.add(this.medal); } }

    // ================= C: a casa de manhã =================
    { const b = new Batch(), T = (x: number, y: number, z: number, ry = 0) => M("C", x, y, z, ry);
      const { x0, x1, z0, z1, h } = HOUSE, WX0 = 0.2, WX1 = 1.6, WY0 = 1.05, WY1 = 2.15;
      b.add(quad(V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0), V(x0, 0, z0), 1, 1), pbr("brown_planks_04", 2.2, { color: new THREE.Color(0.95, 0.86, 0.76) }), T(0, 0, 0));
      b.add(quad(V(x0, h, z0), V(x1, h, z0), V(x1, h, z1), V(x0, h, z1), 1, 1), solid("#f2ece2", 0.95), T(0, 0, 0));
      const wall = pbr("painted_plaster_wall", 1.4, { color: new THREE.Color(1.0, 0.9, 0.76) });
      const fw = (a: number, c: number, y0: number, y1: number) => b.add(boxGeo(V(a, y0, z0 - 0.15), V(c, y1, z0), 1.2), wall, T(0, 0, 0));
      fw(x0, WX0, 0, h); fw(WX1, x1, 0, h); fw(WX0, WX1, 0, WY0); fw(WX0, WX1, WY1, h);
      b.add(boxGeo(V(x0 - 0.15, 0, z0), V(x0, h, z1), 1.2), wall, T(0, 0, 0)); b.add(boxGeo(V(x1, 0, z0), V(x1 + 0.15, h, z1), 1.2), wall, T(0, 0, 0));
      const frame = solid("#f6f2ea", 0.5); b.add(boxGeo(V(WX0 - 0.06, WY0 - 0.06, z0 - 0.05), V(WX1 + 0.06, WY0, z0 + 0.08)), frame, T(0, 0, 0));
      const om = new THREE.Mesh(new THREE.PlaneGeometry(WX1 - WX0 + 0.5, WY1 - WY0 + 0.5), new THREE.MeshBasicMaterial({ map: outsideTex("manha"), fog: false, toneMapped: false, color: new THREE.Color(1.25, 1.25, 1.25) }));
      om.applyMatrix4(T((WX0 + WX1) / 2, (WY0 + WY1) / 2, z0 - 0.6)); this.G.C.add(om);
      // a pia na parede esquerda: armário, tampo, cuba, torneira; armário alto
      b.add(boxGeo(V(SINK.x0, 0, SINK.z0), V(SINK.x1, SINK.top - 0.04, SINK.z1)), solid("#e8e0d2", 0.6), T(0, 0, 0));
      b.add(boxGeo(V(SINK.x0, SINK.top - 0.04, SINK.z0), V(SINK.x1 + 0.03, SINK.top, SINK.z1)), solid("#8a8e96", 0.35, { metalness: 0.3 }), T(0, 0, 0));
      b.add(boxGeo(V(SINK.x0 + 0.12, SINK.top - 0.02, -1.05), V(SINK.x1 - 0.08, SINK.top + 0.002, -0.45)), solid("#5a5e66", 0.25, { metalness: 0.7 }), T(0, 0, 0));
      b.add(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 8), solid("#c8ccd4", 0.2, { metalness: 0.9 }), T(SINK.x0 + 0.08, SINK.top + 0.15, -0.75));
      b.add(boxGeo(V(SINK.x0 + 0.06, SINK.top + 0.28, -0.765), V(SINK.x0 + 0.24, SINK.top + 0.3, -0.735)), solid("#c8ccd4", 0.2, { metalness: 0.9 }), T(0, 0, 0));
      b.add(boxGeo(V(SINK.x0, 1.55, SINK.z0), V(SINK.x0 + 0.38, 2.3, SINK.z1)), solid("#c89b6c", 0.55), T(0, 0, 0));
      // o calendário na parede do fundo (as folhas viram)
      this.calMat = new THREE.MeshStandardMaterial({ map: calTex(0), roughness: 0.8 });
      const cm = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.52), this.calMat); cm.applyMatrix4(T(-0.85, 1.6, z0 + 0.012)); this.G.C.add(cm);
      // o balde da goteira
      b.add(new THREE.CylinderGeometry(0.17, 0.13, 0.3, 20, 1, true), solid("#3a6aa8", 0.5, { side: THREE.DoubleSide }), T(BUCKET[0], 0.15, BUCKET[2]));
      b.add(new THREE.CylinderGeometry(0.13, 0.13, 0.01, 20), solid("#2a4a78", 0.5), T(BUCKET[0], 0.005, BUCKET[2]));
      b.add(new THREE.CylinderGeometry(0.15, 0.15, 0.01, 20), new THREE.MeshStandardMaterial({ color: "#9ac2e8", roughness: 0.05, metalness: 0.2 }), T(BUCKET[0], 0.09, BUCKET[2]));
      // uma mesa e um vaso (longe do caminho dele)
      b.add(boxGeo(V(1.25, 0.72, 1.2), V(2.4, 0.76, 2.4)), solid("#c89b6c", 0.55), T(0, 0, 0));
      for (const [lx, lz] of [[1.3, 1.25], [2.35, 1.25], [1.3, 2.35], [2.35, 2.35]]) b.add(boxGeo(V(lx - 0.03, 0, lz - 0.03), V(lx + 0.03, 0.72, lz + 0.03)), solid("#a87a4a", 0.55), T(0, 0, 0));
      b.build(this.G.C);
      this.stain = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.9), new THREE.MeshBasicMaterial({ map: stainTexF(), transparent: true, depthWrite: false })); this.stain.rotation.x = Math.PI / 2;
      this.stain.position.set(...W("C", [LEAK[0], HOUSE.h - 0.004, LEAK[2]])); this.G.C.add(this.stain);
      this.drop = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 12), new THREE.MeshStandardMaterial({ color: "#bfe0ff", roughness: 0.05, metalness: 0.1, emissive: "#30506a" })); this.drop.scale.set(1, 1.35, 1); Rt.add(this.drop);
      const pl = (map: THREE.Texture) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, toneMapped: false })); m.layers.set(NOINK); m.renderOrder = 8; m.visible = false; Rt.add(m); return m; };
      this.splash = pl(splashTex()); this.puff = pl(puffTex()); }

    // ================= V: a visão =================
    { this.visBg = new THREE.Mesh(new THREE.CircleGeometry(1.5, 64), new THREE.MeshBasicMaterial({ map: visionTex("micro", 0), transparent: true, toneMapped: false, fog: false }));
      this.visBg.position.set(...W("V", [0, 1.5, -3])); this.G.V.add(this.visBg);
      for (let k = 0; k < 9; k++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.42), new THREE.MeshBasicMaterial({ map: bugTex(), transparent: true, depthWrite: false, toneMapped: false, fog: false })); m.renderOrder = 5; this.bugs.push(m); this.G.V.add(m); }
      this.pill = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.3), new THREE.MeshBasicMaterial({ map: pillTex(), transparent: true, depthWrite: false, toneMapped: false, fog: false })); this.pill.renderOrder = 6; this.G.V.add(this.pill); }

    Rt.traverse((o) => { if ((o as THREE.Mesh).isMesh && !o.layers.isEnabled(NOINK)) o.layers.set(NOINK); });
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, shot = shotAt(t), set = shot.set;
    const c = cam33(t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.near = 0.02; cam.far = 3000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    for (const k of Object.keys(this.G) as SetId[]) this.G[k].visible = k === set;

    // ---- luz ----
    const L = LIGHTS[shot.light], As = ASSETS!;
    const dir = V(...L.dir).normalize();
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    this.sun.position.copy(focus).addScaledVector(dir, 60); this.sun.target.position.copy(focus);
    const s = this.sun.shadow.camera; s.left = -10; s.right = 10; s.top = 10; s.bottom = -10; s.near = 1; s.far = 160; s.updateProjectionMatrix();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI;
    scene.background = new THREE.Color(L.bg);
    scene.environment = L.envI > 0 ? As.hdr[L.hdr] : null; scene.environmentIntensity = L.envI;
    scene.fog = new THREE.Fog(L.fog[0], L.fog[1], L.fog[2]);
    CHAR.uCharTint.value.set(...L.char); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);
    // o laboratório: luminária âmbar (apaga na pausa), monitor rosado no exame, fill azul constante
    const off = lampOff(t), lab = set === "L";
    this.lampL.intensity = lab ? 9 * (1 - off) : 0; this.lampFill.intensity = lab ? 2.2 * (1 - 0.7 * off) : 0;
    this.lampMat.color.setRGB(2.2 - 1.6 * off, 1.6 - 1.2 * off, 1.0 - 0.75 * off);
    this.monL.intensity = lab && t > 38.5 && t < 40 ? 1.5 : 0;
    // o Nobel: refletor quente no centro do palco
    const nb = nobelDecor(t); this.curtain.visible = nb; this.flowers.visible = nb;
    this.spot.intensity = set === "A" && nb ? 60 : 0; this.spot.position.set(...W("A", [0, 5.6, 1.5])); this.spot.target.position.set(...W("A", [0, STAGE.y + 1.0, -3.0]));
    // a casa: luz da janela para dentro
    if (set === "C") { this.winL.position.set(...W("C", [0.9, 2.0, -2.4])); this.winL.target.position.set(...W("C", [-0.4, 0.4, 0.6])); this.winL.color.set(L.sunCol); this.winL.intensity = 16; } else this.winL.intensity = 0;
    { const tc = cam.position.clone().sub(focus); tc.y = 0; tc.normalize(); this.charFill.position.copy(focus).addScaledVector(tc, 1.4).add(V(0, 0.6, 0)); this.charFill.intensity = L.fill; }

    // ---- o copo ----
    { const gp = glassAt(t); this.glass.visible = set === "L"; this.glass.position.set(...gp.p);
      const toCam = Math.atan2(cam.position.x - gp.p[0], cam.position.z - gp.p[2]); this.glass.rotation.set(0, toCam, 0); this.glass.rotateX(-gp.tilt * 0.0) ; this.glass.rotateZ(gp.tilt * 0.55);
      const fillH = 0.105 * Math.max(0.06, gp.fill); this.liquid.scale.set(1, fillH, 1);
      (this.liquid.material as THREE.MeshStandardMaterial).opacity = gp.fill > 0.02 ? 0.88 : 0.6;
      this.bubbles.forEach((bm, k) => { bm.visible = gp.bubbles; const u = ((t * 0.6 + k * 0.23) % 1); bm.position.set(0.02 * Math.sin(k * 2.1), 0.015 + u * fillH, 0.02 * Math.cos(k * 1.7)); }); }
    // ---- telão, monitor ----
    { const sl = slideAt(t); this.screen.visible = !nb; if (sl !== "none") { const tx = slideTex(sl); if (this.slideMat.map !== tx) { this.slideMat.map = tx; this.slideMat.needsUpdate = true; } } }
    { const vs = visionAt(t), tx = visionTex("endo", t > 39.0 ? 0.0 : 0); if (this.monMat.map !== tx) { this.monMat.map = tx; this.monMat.needsUpdate = true; } void vs; }
    // ---- a medalha no peito ----
    { const mk = medalAt(t), d = docAt(t); this.medal.visible = set === "A" && mk > 0.01 && !!d;
      if (this.medal.visible && d) { const p = V(...d.p), toC = cam.position.clone().sub(p); toC.y = 0; toC.normalize();
        this.medal.position.copy(p).add(V(0, 0.93 + 0.2 * (1 - mk), 0)).addScaledVector(toC, 0.08); this.medal.rotation.set(0, Math.atan2(toC.x, toC.z), 0); this.medal.scale.setScalar(0.6 + 0.4 * mk); } }
    // ---- a casa: calendário, hálito, goteira ----
    { const ci = calendarAt(t), tx = calTex(ci); if (this.calMat.map !== tx) { this.calMat.map = tx; this.calMat.needsUpdate = true; } }
    { const bk = breathAt(t), d = docAt(t), m = this.puff; m.visible = set === "C" && bk >= 0 && !!d;
      if (m.visible && d) { const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0); m.position.set(d.p[0], 1.62 + 0.18 * bk, d.p[2]).addScaledVector(right, 0.25 + 0.15 * bk).add(cam.position.clone().sub(V(...d.p)).setY(0).normalize().multiplyScalar(0.15));
        m.quaternion.copy(cam.quaternion); m.scale.setScalar(0.18 + 0.22 * smooth(bk / 0.4)); (m.material as THREE.MeshBasicMaterial).opacity = 1 - smooth((bk - 0.7) / 0.3); } }
    { (this.stain.material as THREE.MeshBasicMaterial).opacity = stainAt(t);
      const dp = dropAt(t); this.drop.visible = set === "C" && dp.y > 0; if (this.drop.visible) { this.drop.position.set(...W("C", [LEAK[0], dp.y, LEAK[2]])); this.drop.scale.set(0.4 + 0.6 * dp.grow, (0.4 + 0.6 * dp.grow) * (dp.y < 2.6 ? 1.6 : 1.3), 0.4 + 0.6 * dp.grow); }
      const sp = this.splash; sp.visible = set === "C" && dp.splash >= 0 && dp.splash < 1; if (sp.visible) { sp.position.set(...W("C", [BUCKET[0], 0.2 + 0.12 * dp.splash, BUCKET[2]])); sp.quaternion.copy(cam.quaternion); sp.scale.set(0.3 + 0.2 * dp.splash, 0.15 + 0.1 * dp.splash, 1); (sp.material as THREE.MeshBasicMaterial).opacity = 1 - dp.splash; } }
    // ---- a visão ----
    { const vs = visionAt(t); if (set === "V" && vs.kind !== "none") {
        const bm = this.visBg.material as THREE.MeshBasicMaterial, tx = visionTex(vs.kind, vs.red); if (bm.map !== tx) { bm.map = tx; bm.needsUpdate = true; }
        const pulse = vs.kind === "endo" ? 1 + 0.025 * vs.red * Math.sin(t * 7) : 1; this.visBg.scale.setScalar(pulse);
        this.bugs.forEach((m, k) => { const a0 = k * 2.4 + 0.3, rr = 0.25 + 0.85 * ((k * 37) % 9) / 9, wob = Math.sin(t * 3 + k);
          const x = rr * Math.cos(a0 + t * 0.25 * (k % 2 ? 1 : -1)), y = 0.85 * rr * Math.sin(a0 + t * 0.25 * (k % 2 ? 1 : -1));
          const pop = smooth(vs.bugs * 1.4 - k * 0.05), gone = vs.gone; m.visible = pop > 0.01 && gone < 0.99;
          m.position.set(...W("V", [x, 1.5 + y, -2.95 + 0.01 * k])); m.rotation.set(0, 0, a0 + 0.35 * wob); m.scale.setScalar((0.6 + 0.5 * pop) * (1 - gone) * (vs.kind === "micro" ? 0.8 : 1)); });
        const pm = this.pill; pm.visible = vs.pill >= 0 && vs.pill < 1; if (pm.visible) { const u = vs.pill; pm.position.set(...W("V", [-1.2 + 1.2 * smooth(u), 2.4 - 0.9 * smooth(u), -2.9])); pm.rotation.z = -0.6 + 1.2 * u; pm.scale.setScalar(1 - 0.6 * smooth((u - 0.7) / 0.3)); }
      } else { this.bugs.forEach((m) => (m.visible = false)); this.pill.visible = false; } }

    // ---- os personagens ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(L.stage, camInfo);
    const st: Stage = { places: [], fx: [] };
    if (set !== "V") ep33(camInfo, t, st);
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
    void clamp01; void GLASS0;
    return focus;
  }
  reapply() { /* uma camada só */ }
}
