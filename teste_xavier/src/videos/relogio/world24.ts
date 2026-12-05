// Vídeo 24 "The Milkman's Watch": um mundo só, posado pelo tempo do vídeo (f24.ts).
// Trilho único ao longo de x (z = 0, bitola 1,435 m), estações A e B (1853), o encontro perto de Valley Falls, a estação C
// (1883) e os relógios de poste. As locomotivas 4-4-0 são 3D de verdade: rodas que giram pela distância andada, bielas
// presas nos pinos das rodas, cruzeta deslizando, e a fumaça sai da chaminé "balão" em baforadas, quatro por volta da roda.
import * as THREE from "three";
import { Batch, boxGeo, V, lam, Kit, quad, tri } from "./build";
import { rep, ctex, cloudHD, rng, planksHD, roofHD, beamHD, brick } from "./paint";
import { LOOK, lightAt, lookAt, todName } from "./lights";
import { TONE, CHAR, CLOUD, untone, twoTone } from "./shade";
import { NOINK, SMOKE } from "./ink";
import { grassHD2, dirtHD2, groundVary, tufts, tuftMat } from "./terrain";
import { leafHD, plankFloorHD } from "./decor";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep24, watchPose, POVO_AT, povoWatch, CHEFE_AT } from "./cast24";
import { FPS, camAt } from "./story";
import { tod24, TRAVEL24, PLAT_Y, ST_A, ST_B, ST_C, CLOCK_A, CLOCK_B, CLOCK_C, POSTS, POST_Z, POST_Y, MEET_X, SIDING, CART_A, CART_C,
  PHOTOG, ASTRO, xT1, xT2, xT3, CONSIST, coachFront, wrecked, is1883, clockA, clockB, clockC, clockPost, watchMin, bellAt, autumnAt,
  sepiaAt, E } from "./f24";

export const loadKit = async (): Promise<Kit> => ({});

const cylX = (r: number, x0: number, x1: number, n = 24) => new THREE.CylinderGeometry(r, r, x1 - x0, n).rotateZ(Math.PI / 2).translate((x0 + x1) / 2, 0, 0);
const cyl = (r0: number, r1: number, h: number, n = 24, open = false) => new THREE.CylinderGeometry(r1, r0, h, n, 1, open).translate(0, h / 2, 0);
const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
const c01 = (x: number) => Math.max(0, Math.min(1, x));
const discTex = () => ctex("sunDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 58, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});

// ---------------- texturas ----------------
/** brita do lastro: pedras cinza e marrons, com sombra entre elas */
const gravelTex = () => ctex("gravel24b", 2048, 2048, (g, r) => {
  g.fillStyle = "#6f6862"; g.fillRect(0, 0, 2048, 2048);
  const pal = ["#a49b92", "#958b81", "#7c736b", "#b1a698", "#8a7866", "#bdb4aa", "#9a9086", "#857d76"];
  for (let i = 0; i < 26000; i++) { const x = r() * 2048, y = r() * 2048, s = 5 + r() * 9, a = r() * 3, n = 5 + Math.floor(r() * 3);
    const pts = Array.from({ length: n }, (_, k) => { const t = a + (k / n) * Math.PI * 2, rr = s * (0.7 + r() * 0.45); return [x + Math.cos(t) * rr, y + Math.sin(t) * rr * 0.8]; });
    const path = () => { g.beginPath(); pts.forEach(([px, py], k) => (k ? g.lineTo(px, py) : g.moveTo(px, py))); g.closePath(); };
    g.save(); g.translate(2.2, 2.8); path(); g.fillStyle = "rgba(30,26,22,0.5)"; g.fill(); g.restore();
    path(); g.fillStyle = pal[Math.floor(r() * pal.length)]; g.fill();
    g.strokeStyle = "rgba(40,34,30,0.35)"; g.lineWidth = 1; g.stroke();
    g.fillStyle = "rgba(255,255,255,0.22)"; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); g.lineTo(pts[1][0], pts[1][1]); g.lineTo(x, y); g.closePath(); g.fill(); }
});
/** dormente: madeira escura com veio e rachaduras */
const tieTex = () => ctex("tie24", 512, 128, (g, r) => { g.fillStyle = "#5e4632"; g.fillRect(0, 0, 512, 128);
  for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? "30,20,12" : "140,110,80"},${0.2 + r() * 0.3})`; g.lineWidth = 1 + r() * 2; const y = r() * 128; g.beginPath(); g.moveTo(0, y); g.lineTo(512, y + (r() - 0.5) * 10); g.stroke(); } });
/** tábuas verticais com mata-junta (estações de 1853), na cor da tinta */
const boardTex = (key: string, col: string, trim: string) => ctex(key, 1024, 1024, (g, r) => {
  g.fillStyle = col; g.fillRect(0, 0, 1024, 1024);
  for (let x = 0; x < 1024; x += 64) { g.fillStyle = trim; g.fillRect(x, 0, 12, 1024); g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(x + 12, 0, 4, 1024); }
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},${0.03 + r() * 0.05})`; g.fillRect(r() * 1024, r() * 1024, 2 + r() * 3, 20 + r() * 90); }
});
/** a lateral do vagão: cor do corpo, janelas com caixilho, friso dourado */
const coachTex = (key: string, body: string, stripe: string) => ctex(key, 2048, 256, (g, r) => {
  g.fillStyle = body; g.fillRect(0, 0, 2048, 256);
  for (let i = 0; i < 2000; i++) { g.fillStyle = `rgba(0,0,0,${0.02 + r() * 0.04})`; g.fillRect(r() * 2048, r() * 256, 1 + r() * 2, 8 + r() * 30); }
  g.fillStyle = stripe; g.fillRect(0, 196, 2048, 8); g.fillRect(0, 30, 2048, 5);
  for (let k = 0; k < 12; k++) { const x = 90 + k * 160; g.fillStyle = "#2a2018"; g.fillRect(x - 6, 52, 108, 118); g.fillStyle = "#3d5a70"; g.fillRect(x, 58, 96, 106);
    g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.moveTo(x + 8, 160); g.lineTo(x + 40, 62); g.lineTo(x + 56, 62); g.lineTo(x + 24, 160); g.fill();
    g.fillStyle = "#2a2018"; g.fillRect(x + 45, 58, 6, 106); }
});
/** mostrador do relógio da estação: branco, algarismos romanos, aro preto */
const dialTex = (key: string, cream = false) => ctex(key, 512, 512, (g) => {
  g.fillStyle = cream ? "#f2e6c8" : "#f6f3ea"; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill();
  g.strokeStyle = "#1c1a1a"; g.lineWidth = 16; g.beginPath(); g.arc(256, 256, 238, 0, 7); g.stroke();
  for (let i = 0; i < 60; i++) { const a = (i / 60) * Math.PI * 2, r0 = i % 5 ? 214 : 200; g.lineWidth = i % 5 ? 3 : 7;
    g.beginPath(); g.moveTo(256 + Math.sin(a) * r0, 256 - Math.cos(a) * r0); g.lineTo(256 + Math.sin(a) * 226, 256 - Math.cos(a) * 226); g.stroke(); }
  const R = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"];
  g.fillStyle = "#1c1a1a"; g.font = "bold 46px Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle";
  R.forEach((s, i) => { const a = (i / 12) * Math.PI * 2; g.save(); g.translate(256 + Math.sin(a) * 160, 256 - Math.cos(a) * 160); g.rotate(a); g.fillText(s, 0, 0); g.restore(); });
});
/** rodas: aro escuro, raios vermelhos */
const wheelTex = (key: string, col: string) => ctex(key, 512, 512, (g) => {
  g.fillStyle = "#26221f"; g.beginPath(); g.arc(256, 256, 256, 0, 7); g.fill();
  g.fillStyle = col; g.beginPath(); g.arc(256, 256, 214, 0, 7); g.fill();
  g.fillStyle = "#26221f"; g.beginPath(); g.arc(256, 256, 196, 0, 7); g.fill();
  g.strokeStyle = col; g.lineCap = "round";
  for (let k = 0; k < 14; k++) { const a = (k / 14) * Math.PI * 2; g.lineWidth = 22; g.beginPath(); g.moveTo(256 + Math.cos(a) * 50, 256 + Math.sin(a) * 50); g.lineTo(256 + Math.cos(a) * 200, 256 + Math.sin(a) * 200); g.stroke(); }
  g.fillStyle = col; g.beginPath(); g.arc(256, 256, 64, 0, 7); g.fill(); g.fillStyle = "#c9a24a"; g.beginPath(); g.arc(256, 256, 26, 0, 7); g.fill();
});
/** fumaça de lenha: nuvem cinza-clara, bordas macias */
const smokeTex = (k: number) => ctex("smoke24_" + k, 256, 256, (g, r) => { g.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 11; i++) { const x = 64 + r() * 128, y = 64 + r() * 128, rr = 36 + r() * 56, gr = g.createRadialGradient(x, y, 0, x, y, rr);
    const c = k === 2 ? "120,116,112" : k ? "214,210,206" : "240,237,232"; gr.addColorStop(0, `rgba(${c},0.85)`); gr.addColorStop(0.6, `rgba(${c},0.45)`); gr.addColorStop(1, `rgba(${c},0)`); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); } });
const sparkTex = () => ctex("spark24", 64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,240,180,1)"); gr.addColorStop(0.4, "rgba(255,150,40,0.8)"); gr.addColorStop(1, "rgba(255,80,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
/** o mostrador do relógio de bolso: creme, romanos finos, subdial dos segundos */
const watchDialTex = () => ctex("wdial24", 512, 512, (g) => {
  const gr = g.createRadialGradient(220, 200, 20, 256, 256, 256); gr.addColorStop(0, "#fbf4e2"); gr.addColorStop(1, "#e6d6b2"); g.fillStyle = gr; g.beginPath(); g.arc(256, 256, 256, 0, 7); g.fill();
  g.strokeStyle = "#2a2018"; g.lineWidth = 4; g.beginPath(); g.arc(256, 256, 226, 0, 7); g.stroke(); g.beginPath(); g.arc(256, 256, 196, 0, 7); g.stroke();
  for (let i = 0; i < 60; i++) { const a = (i / 60) * Math.PI * 2; g.lineWidth = i % 5 ? 2 : 5; g.beginPath(); g.moveTo(256 + Math.sin(a) * 200, 256 - Math.cos(a) * 200); g.lineTo(256 + Math.sin(a) * 222, 256 - Math.cos(a) * 222); g.stroke(); }
  const R = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"];
  g.fillStyle = "#2a2018"; g.font = "44px Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle";
  R.forEach((s, i) => { const a = (i / 12) * Math.PI * 2; g.save(); g.translate(256 + Math.sin(a) * 158, 256 - Math.cos(a) * 158); g.rotate(a); g.fillText(s, 0, 0); g.restore(); });
  g.lineWidth = 3; g.beginPath(); g.arc(256, 356, 38, 0, 7); g.stroke();
});
/** a placa da estação A: um convite discreto para se inscrever (§12), tinta gasta */
const signTex = () => ctex("placa_subscribe24", 1024, 400, (g, r) => {
  const W = 1024, H = 400; g.fillStyle = "#24345a"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 200; i++) { g.strokeStyle = `rgba(10,14,30,${0.08 + r() * 0.12})`; g.lineWidth = 1 + r() * 2; const y = r() * H; g.beginPath(); g.moveTo(0, y); g.lineTo(W, y + (r() - 0.5) * 12); g.stroke(); }
  g.strokeStyle = "#e9b913"; g.lineWidth = 12; g.strokeRect(22, 22, W - 44, H - 44);
  const bx = 170, by = 200; g.fillStyle = "#e9b913";
  g.beginPath(); g.moveTo(bx - 62, by + 56); g.quadraticCurveTo(bx - 52, by + 36, bx - 50, by - 8); g.arc(bx, by - 8, 50, Math.PI, 0); g.quadraticCurveTo(bx + 52, by + 36, bx + 62, by + 56); g.closePath(); g.fill();
  g.beginPath(); g.arc(bx, by + 72, 18, 0, 7); g.fill(); g.beginPath(); g.arc(bx, by - 66, 12, 0, 7); g.fill();
  g.font = "bold 104px Poppins, sans-serif"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillStyle = "rgba(0,0,0,0.45)"; g.fillText("SUBSCRIBE", 272, H / 2 + 6);
  g.fillStyle = "#e9b913"; g.fillText("SUBSCRIBE", 266, H / 2);
  for (let i = 0; i < 70; i++) { g.fillStyle = `rgba(36,52,90,${0.35 + r() * 0.4})`; g.fillRect(r() * W, r() * H, 6 + r() * 26, 2 + r() * 3); }
});

// ---------------- a locomotiva 4-4-0 e os vagões ----------------
type Style = { boiler: string; band: string; wheel: string; cab: string; coach: string; stripe: string; diamond: boolean; key: string };
const S1853: Style = { boiler: "#3f6e4c", band: "#d6aa4a", wheel: "#b8322a", cab: "#8a3f26", coach: "#d4a13e", stripe: "#7a2e1a", diamond: false, key: "a" };
const S1883: Style = { boiler: "#2b2c32", band: "#d6aa4a", wheel: "#9a2a24", cab: "#6e2a22", coach: "#7a2e2e", stripe: "#e2c15a", diamond: true, key: "c" };
const R_DRV = 0.8, R_LEAD = 0.42, RAIL_Y = 0.25, GAUGE = 0.7175;
type Wheel = { m: THREE.Object3D; r: number };
type Rods = { side: number; drv: [number, number]; cyl: number; main: THREE.Mesh; couple: THREE.Mesh; xhead: THREE.Mesh };
type Train = { g: THREE.Group; wheels: Wheel[]; rods: Rods[]; stack: THREE.Vector3; cocks: THREE.Vector3[]; parts: THREE.Group[]; lamp: THREE.Mesh };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private sunDisc: THREE.Sprite;
  private cloudMaps: Record<"day" | "golden" | "night", THREE.Texture[]>;
  private clouds: THREE.Mesh[] = [];
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private leaf: THREE.MeshLambertMaterial[] = [];
  private trains: Train[] = [];
  private puffs: THREE.Mesh[] = []; private puffMat: THREE.MeshBasicMaterial[] = [];
  private sparks: THREE.Mesh[] = [];
  private clocks: { hm: THREE.Object3D; mm: THREE.Object3D; f: (t: number) => number; only1883?: boolean }[] = [];
  private watch = new THREE.Group(); private wHour = new THREE.Group(); private wMin = new THREE.Group(); private wSec = new THREE.Group(); private chain!: THREE.Mesh;
  private chainFlat!: THREE.Mesh;
  private small: THREE.Mesh[] = [];
  private g1883 = new THREE.Group(); private g1853 = new THREE.Group(); private gWreck = new THREE.Group();
  private bell = new THREE.Group();
  private grow: THREE.Mesh[] = [];
  private emits: number[][] = [];

  constructor(_kit: Kit) {
    const R = this.root, M: Record<string, THREE.Material> = {};
    // ---- céu + luz (igual aos outros vídeos) ----
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() },
        c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el)); gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(6.0, 5.2, 3.6), fog: false, depthWrite: false }));
    this.sunDisc.frustumCulled = false; this.sunDisc.layers.set(NOINK); R.add(this.sunDisc);
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);
    this.cloudMaps = { day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)), golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)), night: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.night.cloud)) };
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2 + 0.3, d = 600 + (i % 3) * 70;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 150 + (i % 4) * 35; m.position.set(120 + Math.cos(a) * d, 90 + (i % 4) * 40, Math.sin(a) * d); m.scale.set(w, w / 2, 1); m.userData.base = m.position.clone();
      m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }

    // ---- materiais ----
    const [gc, gb] = grassHD2(), [dc, db] = dirtHD2();
    M.grass = groundVary(lam("grassHD2", () => ({ map: gc, bumpMap: gb, bumpScale: 1.4, color: "#ece6cc" })), 0.14, 0.09);
    M.dirt = groundVary(lam("dirtHD2", () => ({ map: dc, bumpMap: db, bumpScale: 1.8 })), 0.08, 0.0);
    M.gravel = lam("gravel24b", () => ({ map: gravelTex(), bumpMap: gravelTex(), bumpScale: 2.0 }));
    M.tie = lam("tie24", () => ({ map: tieTex() }));
    M.rail = twoTone(new THREE.MeshPhongMaterial({ color: "#5a5652", specular: "#d8d2cc", shininess: 60 }));
    M.wood = lam("planks24", () => ({ map: planksHD() }));
    M.woodDk = lam("woodDk24", () => ({ map: planksHD(), color: "#8a6a50" }));
    M.beam = lam("beam24", () => ({ map: beamHD(), color: "#a88262" }));
    M.deck = lam("deck24", () => ({ map: plankFloorHD()[0], bumpMap: plankFloorHD()[1], bumpScale: 1.2 }));
    M.boardA = lam("boardA24", () => ({ map: boardTex("boardA24", "#b8834f", "#9c6a3c") }));
    M.boardB = lam("boardB24", () => ({ map: boardTex("boardB24", "#9aa38a", "#7e876e") }));
    M.boardC = lam("boardC24", () => ({ map: boardTex("boardC24", "#efe3c2", "#d8c9a2") }));
    M.trimC = lam("trimC24", () => ({ color: "#3f6a4a" }));
    M.trimA = lam("trimA24", () => ({ color: "#f0e8d6" }));
    M.roof = lam("roof24", () => ({ map: rep(roofHD("#6a4a3a"), 1, 1), side: THREE.DoubleSide }));
    M.roofC = lam("roofC24", () => ({ map: rep(roofHD("#4a5a6a", true), 1, 1), side: THREE.DoubleSide }));
    M.brick = lam("brick24", () => ({ map: rep(brick(), 1, 1) }));
    M.iron = lam("iron24", () => ({ color: "#34343a" }));
    M.ironM = twoTone(new THREE.MeshPhongMaterial({ color: "#3a3a42", specular: "#9a9aa8", shininess: 40 }));
    M.brass = twoTone(new THREE.MeshPhongMaterial({ color: "#d6aa4a", specular: "#fff0b0", shininess: 70 }));
    M.gold = twoTone(new THREE.MeshPhongMaterial({ color: "#e3b54a", specular: "#fff4c8", shininess: 90 }));
    M.steel = twoTone(new THREE.MeshPhongMaterial({ color: "#b8bec6", specular: "#ffffff", shininess: 80 }));
    M.glass = lam("winGlass24", () => ({ color: "#3d5a70" }));
    M.cream = lam("cream24", () => ({ color: "#f2ece0" }));
    M.can = twoTone(new THREE.MeshPhongMaterial({ color: "#c8ccd2", specular: "#ffffff", shininess: 70 }));
    M.bark = lam("bark", () => ({ color: "#8a5a3c" }));
    M.log = lam("log24", () => ({ color: "#9a6a42" }));
    M.black = lam("black24", () => ({ color: "#1e1c1e" }));
    M.leather = lam("leather24", () => ({ color: "#4a2e1c" }));
    M.cloth = lam("cloth24", () => ({ color: "#2a2628" }));
    M.dial = lam("dial24", () => ({ map: dialTex("dial24") }));
    M.dialC = lam("dialC24", () => ({ map: dialTex("dialC24", true) }));
    M.wdial = lam("wdial24", () => ({ map: watchDialTex() }));
    M.sign = lam("placa_subscribe24", () => ({ map: signTex() }));
    this.leaf = [0, 1, 2].map((i) => { const [m, bm] = leafHD(i); return lam("leaf24_" + i, () => ({ map: m, bumpMap: bm, bumpScale: 3, color: "#ffffff" })) as THREE.MeshLambertMaterial; });

    const b = new Batch(), b53 = new Batch(), b83 = new Batch();
    const ground = (bb: Batch, x0: number, x1: number, z0: number, z1: number, mat: THREE.Material, y = 0, tile = 4) =>
      bb.add(quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), (x1 - x0) / tile, (z1 - z0) / tile), mat);

    // ---- chão: campo, lastro de brita, dormentes e trilhos ----
    ground(b, -200, 700, -300, 300, M.grass, 0, 4);
    const X0 = -120, X1 = 620;
    { // lastro em trapézio (topo a 0,12 m)
      const ys = 0.12, wt = 1.75, wb = 2.6;
      b.add(quad(V(X0, ys, wt), V(X1, ys, wt), V(X1, ys, -wt), V(X0, ys, -wt), (X1 - X0) / 1.75, 2), M.gravel);
      b.add(quad(V(X0, 0.005, -wb), V(X1, 0.005, -wb), V(X1, ys, -wt), V(X0, ys, -wt), (X1 - X0) / 1.75, 0.5), M.gravel);
      b.add(quad(V(X1, 0.005, wb), V(X0, 0.005, wb), V(X0, ys, wt), V(X1, ys, wt), (X1 - X0) / 1.75, 0.5), M.gravel);
      // o desvio: lastro próprio, em z SIDING.z
      const sz = SIDING.z; b.add(quad(V(SIDING.x0, ys, sz + wt), V(SIDING.x1, ys, sz + wt), V(SIDING.x1, ys, sz - wt), V(SIDING.x0, ys, sz - wt), 30, 1), M.gravel);
    }
    { // dormentes (instanciados) na linha e no desvio
      const pts: [number, number, number][] = [];
      for (let x = X0; x < X1; x += 0.62) pts.push([x, 0, 0]);
      const sx0 = SIDING.x0, sx1 = SIDING.x1, sz = SIDING.z;
      for (let x = sx0 + 12; x < sx1 - 12; x += 0.62) pts.push([x, sz, 0]);
      for (let x = sx0; x < sx0 + 12; x += 0.62) pts.push([x, sz * ((x - sx0) / 12), Math.atan2(-sz, 12)]);
      for (let x = sx1 - 12; x < sx1; x += 0.62) pts.push([x, sz * ((sx1 - x) / 12), Math.atan2(sz, 12)]);
      const im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.22, 0.09, 2.6), M.tie, pts.length), m = new THREE.Matrix4(), r = rng(41);
      pts.forEach(([x, z, a], i) => { m.makeRotationY(a + (r() - 0.5) * 0.03).setPosition(x, 0.11, z); im.setMatrixAt(i, m); });
      // placas de apoio e grampos (pregos) em cada dormente, nos dois trilhos
      const plate = new THREE.InstancedMesh(new THREE.BoxGeometry(0.17, 0.012, 0.24), M.ironM, pts.length * 2), spk = new THREE.InstancedMesh(new THREE.BoxGeometry(0.018, 0.03, 0.018), M.ironM, pts.length * 4);
      const q = new THREE.Matrix4(), dz = new THREE.Vector3();
      pts.forEach(([x, z, a], i) => { [-1, 1].forEach((s, j) => { dz.set(-Math.sin(a) * s * GAUGE, 0, Math.cos(a) * s * GAUGE);
          q.makeRotationY(a).setPosition(x + dz.x, 0.161, z + dz.z); plate.setMatrixAt(i * 2 + j, q);
          [-1, 1].forEach((o, k) => { q.makeRotationY(a).setPosition(x + dz.x + Math.sin(a) * o * 0.06, 0.175, z + dz.z + Math.cos(a) * o * 0.06 * 0 + o * 0.06); spk.setMatrixAt(i * 4 + j * 2 + k, q); }); }); });
      for (const x of [plate, spk]) { x.castShadow = true; x.receiveShadow = true; R.add(x); }
      im.castShadow = true; im.receiveShadow = true; R.add(im);
    }
    const railSeg = (ax: number, az: number, bx: number, bz: number) => { const L = Math.hypot(bx - ax, bz - az), a = Math.atan2(-(bz - az), bx - ax);
      const mt = new THREE.Matrix4().makeRotationY(a).setPosition((ax + bx) / 2, 0, (az + bz) / 2);   // perfil em "I": patim, alma e boleto
      b.add(new THREE.BoxGeometry(L, 0.016, 0.12).translate(0, 0.175, 0), M.rail, mt); b.add(new THREE.BoxGeometry(L, 0.036, 0.024).translate(0, 0.201, 0), M.rail, mt);
      b.add(new THREE.BoxGeometry(L, 0.032, 0.066).translate(0, RAIL_Y - 0.016, 0), M.rail, mt);
      for (let u = 6; u < L - 1; u += 9) { const jx = -L / 2 + u; b.add(new THREE.BoxGeometry(0.55, 0.03, 0.012).translate(jx, 0.2, 0.022), M.ironM, mt); b.add(new THREE.BoxGeometry(0.55, 0.03, 0.012).translate(jx, 0.2, -0.022), M.ironM, mt); } };
    for (const s of [-1, 1]) {
      for (let x = X0; x < X1; x += 40) railSeg(x, s * GAUGE, Math.min(X1, x + 40), s * GAUGE);
      const sz = SIDING.z;
      railSeg(SIDING.x0, s * GAUGE, SIDING.x0 + 12, sz + s * GAUGE); railSeg(SIDING.x0 + 12, sz + s * GAUGE, SIDING.x1 - 12, sz + s * GAUGE); railSeg(SIDING.x1 - 12, sz + s * GAUGE, SIDING.x1, s * GAUGE);
    }
    // a placa do desvio (alavanca da agulha)
    b.add(boxGeo(V(SIDING.x0 - 0.3, 0.12, -2.2), V(SIDING.x0 + 0.3, 0.5, -1.9)), M.woodDk); b.add(new THREE.CylinderGeometry(0.03, 0.03, 1.0).rotateZ(0.4), M.iron, at(SIDING.x0, 0.9, -2.05));
    b.add(boxGeo(V(SIDING.x0 - 0.05, 1.3, -2.1), V(SIDING.x0 + 0.05, 1.55, -2.0)), lam("redPaint24", () => ({ color: "#b8322a" })));

    // ---- estações ----
    const depot = (bb: Batch, S: { x0: number; x1: number; z0: number; z1: number; h: number }, wall: THREE.Material, trim: THREE.Material, roofM: THREE.Material, dial: THREE.Material, clockP: [number, number, number], f: (t: number) => number, only1883 = false) => {
      const { x0, x1, z0, z1, h } = S, rh = (z1 - z0) * 0.32, o = 0.9, cx = (x0 + x1) / 2;
      // paredes (frente com porta e janelas recortadas: molduras em relevo por cima)
      bb.add(boxGeo(V(x0, 0, z0), V(x1, h, z1), 2.5), wall);
      // empena da frente (o relógio fica nela): triângulo do lado da linha (z0)
      const gw = 3.4, gh = 1.7;
      bb.add(boxGeo(V(cx - gw / 2, h, z0), V(cx + gw / 2, h + gh * 0.55, z0 + 1.6)), wall);
      bb.add(tri(V(cx + gw / 2 + 0.2, h + gh * 0.55, z0 - 0.02), V(cx - gw / 2 - 0.2, h + gh * 0.55, z0 - 0.02), V(cx, h + gh * 1.25, z0 - 0.02)), wall);
      bb.add(quad(V(cx - gw / 2 - 0.3, h + gh * 0.5, z0 - 0.2), V(cx, h + gh * 1.32, z0 - 0.2), V(cx, h + gh * 1.32, z0 + 1.8), V(cx - gw / 2 - 0.3, h + gh * 0.5, z0 + 1.8)), roofM);
      bb.add(quad(V(cx, h + gh * 1.32, z0 - 0.2), V(cx + gw / 2 + 0.3, h + gh * 0.5, z0 - 0.2), V(cx + gw / 2 + 0.3, h + gh * 0.5, z0 + 1.8), V(cx, h + gh * 1.32, z0 + 1.8)), roofM);
      // telhado em duas águas com beiral largo sobre a plataforma
      bb.add(quad(V(x0 - 0.5, h - 0.15, z0 - o), V(x1 + 0.5, h - 0.15, z0 - o), V(x1 + 0.5, h + rh, (z0 + z1) / 2), V(x0 - 0.5, h + rh, (z0 + z1) / 2), 4, 2), roofM);
      bb.add(quad(V(x1 + 0.5, h - 0.15, z1 + 0.5), V(x0 - 0.5, h - 0.15, z1 + 0.5), V(x0 - 0.5, h + rh, (z0 + z1) / 2), V(x1 + 0.5, h + rh, (z0 + z1) / 2), 4, 2), roofM);
      for (const xx of [x0, x1]) bb.add(tri(xx === x0 ? V(xx, h, z1) : V(xx, h, z0), xx === x0 ? V(xx, h, z0) : V(xx, h, z1), V(xx, h + rh, (z0 + z1) / 2)), wall);
      // mãos-francesas do beiral
      for (let x = x0 + 0.6; x < x1; x += 2.2) { const g = new THREE.BoxGeometry(0.12, 0.12, 1.3).rotateX(-0.6); bb.add(g, M.beam, at(x, h - 0.6, z0 - 0.45)); }
      // porta e janelas (molduras e vidro)
      const door = (x: number) => { bb.add(boxGeo(V(x - 0.6, 0, z0 - 0.05), V(x + 0.6, 2.3, z0 - 0.01)), M.woodDk); bb.add(boxGeo(V(x - 0.72, 2.3, z0 - 0.09), V(x + 0.72, 2.45, z0 - 0.01)), trim); };
      const win = (x: number, y: number) => { bb.add(boxGeo(V(x - 0.55, y, z0 - 0.03), V(x + 0.55, y + 1.35, z0 - 0.005)), M.glass);
        bb.add(boxGeo(V(x - 0.66, y - 0.1, z0 - 0.09), V(x + 0.66, y, z0 - 0.0)), trim); bb.add(boxGeo(V(x - 0.66, y + 1.35, z0 - 0.09), V(x + 0.66, y + 1.47, z0 - 0.0)), trim);
        for (const sx of [-1, 1]) bb.add(boxGeo(V(x + sx * 0.6 - 0.06, y, z0 - 0.08), V(x + sx * 0.6 + 0.06, y + 1.35, z0 - 0.0)), trim);
        bb.add(boxGeo(V(x - 0.03, y, z0 - 0.06), V(x + 0.03, y + 1.35, z0 - 0.02)), trim); bb.add(boxGeo(V(x - 0.55, y + 0.65, z0 - 0.06), V(x + 0.55, y + 0.71, z0 - 0.02)), trim); };
      door(cx); win(x0 + 1.6, 1.0); win(x1 - 1.6, 1.0); if (x1 - x0 > 12) { win(cx - 3.4, 1.0); win(cx + 3.4, 1.0); }
      for (const xx of [x0, x1]) bb.add(boxGeo(V(xx - 0.08, 0, z0 - 0.08), V(xx + 0.08, h, z0 + 0.08)), trim);
      // o relógio na empena
      const [kx, ky, kz] = clockP, rr = 0.62;
      bb.add(new THREE.CylinderGeometry(rr + 0.08, rr + 0.08, 0.12, 40).rotateX(Math.PI / 2), M.black, at(kx, ky, kz + 0.05));
      bb.add(new THREE.CircleGeometry(rr, 48).rotateY(Math.PI), dial, at(kx, ky, kz - 0.015));
      this.addClock(R, kx, ky, kz - 0.03, rr, f, -1, only1883 ? this.g1883 : R);
      // chaminé
      bb.add(boxGeo(V(x1 - 2.2, h, z1 - 2.0), V(x1 - 1.6, h + rh + 1.0, z1 - 1.4), 1), M.brick);
    };
    const platform = (bb: Batch, xa: number, xb: number) => {
      bb.add(boxGeo(V(xa, 0, 1.75), V(xb, PLAT_Y, 5.2), 2.2, false), M.deck);
      bb.add(boxGeo(V(xa, PLAT_Y - 0.12, 1.7), V(xb, PLAT_Y + 0.005, 1.8)), M.beam);
      for (let x = xa + 0.5; x < xb; x += 2.0) bb.add(boxGeo(V(x, 0, 1.72), V(x + 0.14, PLAT_Y - 0.1, 1.82)), M.woodDk);
    };
    // estação A (1853): madeira cor de ocre, placa SUBSCRIBE ao lado da porta
    platform(b53, ST_A.plat[0], ST_A.plat[1]); depot(b53, ST_A, M.boardA, M.trimA, M.roof, M.dial, CLOCK_A, clockA);
    { const SX = ST_A.x0 + 2.9, SY = 2.05, SZ = ST_A.z0 - 0.06, sw = 0.66, sh = 0.26;
      b53.add(boxGeo(V(SX - sw / 2 - 0.03, SY - sh / 2 - 0.03, SZ - 0.01), V(SX + sw / 2 + 0.03, SY + sh / 2 + 0.03, ST_A.z0 - 0.01)), M.beam);
      b53.add(quad(V(SX + sw / 2, SY - sh / 2, SZ - 0.015), V(SX - sw / 2, SY - sh / 2, SZ - 0.015), V(SX - sw / 2, SY + sh / 2, SZ - 0.015), V(SX + sw / 2, SY + sh / 2, SZ - 0.015)), M.sign); }
    // estação B (1853): outra cidade, verde acinzentada
    platform(b53, ST_B.plat[0], ST_B.plat[1]); depot(b53, ST_B, M.boardB, M.trimA, M.roof, M.dial, CLOCK_B, clockB);
    // estação C (1883): maior, creme com frisos verdes, telhado de ardósia; o sino no alto
    platform(b83, ST_C.plat[0], ST_C.plat[1]); depot(b83, ST_C, M.boardC, M.trimC, M.roofC, M.dialC, CLOCK_C, clockC, true);
    { const cx = (ST_C.x0 + ST_C.x1) / 2, top = ST_C.h + 1.7 * 1.32 + 0.1;
      const bg = new THREE.Group(); const bb = new Batch();
      bb.add(new THREE.CylinderGeometry(0.06, 0.26, 0.42, 20, 1, true).translate(0, -0.21, 0), M.brass); bb.add(new THREE.SphereGeometry(0.05, 10, 8).translate(0, -0.44, 0), M.iron);
      bb.build(bg); bg.position.set(cx, top + 0.62, ST_C.z0 + 0.4); this.bell = bg; this.g1883.add(bg);
      for (const sx of [-1, 1]) b83.add(boxGeo(V(cx + sx * 0.38 - 0.05, top - 0.1, ST_C.z0 + 0.35), V(cx + sx * 0.38 + 0.05, top + 0.75, ST_C.z0 + 0.45)), M.trimC);
      b83.add(boxGeo(V(cx - 0.5, top + 0.72, ST_C.z0 + 0.25), V(cx + 0.5, top + 0.82, ST_C.z0 + 0.55)), M.trimC);
      // a escada encostada embaixo do relógio
      const lx = CHEFE_AT[0], lz = ST_C.z0 - 0.75, a = Math.atan2(0.6, 4.8);
      for (const sx of [-0.25, 0.25]) b83.add(new THREE.BoxGeometry(0.06, 5.0, 0.06).rotateX(-a), M.wood, at(lx + sx, 2.5, lz + 0.3));
      for (let y = 0.3; y < 4.8; y += 0.32) b83.add(new THREE.BoxGeometry(0.5, 0.04, 0.05), M.wood, at(lx, y, lz + 0.6 * (y / 4.8)));
      // placa de horário e o telégrafo
      b83.add(boxGeo(V(ST_C.x0 + 1.2, 1.4, ST_C.z0 - 0.06), V(ST_C.x0 + 2.4, 2.3, ST_C.z0 - 0.02)), M.black);
      for (let i = 0; i < 6; i++) b83.add(boxGeo(V(ST_C.x0 + 1.3, 1.5 + i * 0.13, ST_C.z0 - 0.07), V(ST_C.x0 + 2.1 - (i % 3) * 0.15, 1.56 + i * 0.13, ST_C.z0 - 0.065)), M.cream);
    }
    // ---- carroças de leite (1853 na estação A; 1883 junto do leiteiro velho) ----
    const milkCart = (bb: Batch, x: number, y: number, z: number) => {
      bb.add(boxGeo(V(x - 0.7, y + 0.42, z - 0.42), V(x + 0.7, y + 0.5, z + 0.42)), M.woodDk);
      for (const sz of [-1, 1]) bb.add(boxGeo(V(x - 0.7, y + 0.5, z + sz * 0.42 - 0.03), V(x + 0.7, y + 0.72, z + sz * 0.42 + 0.03)), M.woodDk);
      for (const sz of [-1, 1]) bb.add(new THREE.CylinderGeometry(0.36, 0.36, 0.05, 20).rotateX(Math.PI / 2), M.beam, at(x - 0.1, y + 0.36, z + sz * 0.48));
      for (const sx of [-1, 1]) bb.add(boxGeo(V(x + 0.7, y + 0.52, z + sx * 0.35 - 0.03), V(x + 1.5, y + 0.56, z + sx * 0.35 + 0.03)), M.beam);
      for (const [dx, dz] of [[-0.38, -0.18], [0.0, 0.16], [0.36, -0.14], [-0.3, 0.22]]) { bb.add(cyl(0.16, 0.14, 0.46, 18), M.can, at(x + dx, y + 0.5, z + dz)); bb.add(cyl(0.08, 0.08, 0.06, 12), M.can, at(x + dx, y + 0.96, z + dz)); bb.add(cyl(0.1, 0.1, 0.03, 12), M.can, at(x + dx, y + 1.02, z + dz)); }
    };
    milkCart(b53, CART_A[0], CART_A[1], CART_A[2]); milkCart(b83, CART_C[0], CART_C[1], CART_C[2]);
    // bancos, carrinho de bagagem, lampiões nas plataformas
    for (const [xa, bb] of [[ST_A.x0, b53], [ST_B.x0, b53], [ST_C.x0, b83]] as [number, Batch][]) {
      for (const dx of [-3.2, 12.4]) { const x = xa + dx; bb.add(boxGeo(V(x, PLAT_Y + 0.42, 4.3), V(x + 1.6, PLAT_Y + 0.48, 4.7)), M.wood); bb.add(boxGeo(V(x, PLAT_Y + 0.48, 4.66), V(x + 1.6, PLAT_Y + 0.9, 4.72)), M.wood);
        for (const ex of [0.1, 1.4]) bb.add(boxGeo(V(x + ex, PLAT_Y, 4.35), V(x + ex + 0.08, PLAT_Y + 0.42, 4.65)), M.iron); }
      for (const dx of [-5.5, 15.8]) { const x = xa + dx; bb.add(cyl(0.05, 0.05, 2.6, 10), M.iron, at(x, PLAT_Y, 2.2)); bb.add(boxGeo(V(x - 0.16, PLAT_Y + 2.6, 2.04), V(x + 0.16, PLAT_Y + 3.0, 2.36)), M.glass); bb.add(new THREE.ConeGeometry(0.24, 0.2, 4).rotateY(Math.PI / 4), M.iron, at(x, PLAT_Y + 3.1, 2.2)); }
    }
    // ---- relógios de poste ao longo da linha (1883): a mesma hora em todos ----
    for (const px of POSTS) { b83.add(cyl(0.09, 0.07, POST_Y, 12), M.iron, at(px, 0, POST_Z)); b83.add(boxGeo(V(px - 0.12, 0, POST_Z - 0.12), V(px + 0.12, 0.3, POST_Z + 0.12)), M.iron);
      for (const s of [-1, 1]) { b83.add(new THREE.CylinderGeometry(0.42, 0.42, 0.1, 32).rotateX(Math.PI / 2), M.black, at(px, POST_Y + 0.3, POST_Z + s * 0.06));
        b83.add(new THREE.CircleGeometry(0.36, 40).rotateY(s < 0 ? Math.PI : 0), M.dialC, at(px, POST_Y + 0.3, POST_Z + s * 0.115));
        this.addClock(R, px, POST_Y + 0.3, POST_Z + s * 0.13, 0.36, clockPost, s, this.g1883); }
      b83.add(new THREE.SphereGeometry(0.1, 10, 8), M.brass, at(px, POST_Y + 0.78, POST_Z)); }
    // ---- o fotógrafo: câmera de fole no tripé, pano preto ----
    { const [px, , pz] = PHOTOG, g = new Batch();
      for (let k = 0; k < 3; k++) { const a = (k / 3) * Math.PI * 2 + 0.4; g.add(new THREE.CylinderGeometry(0.018, 0.022, 1.45).rotateX(0.22).rotateY(a), M.wood, at(px + Math.sin(a) * 0.18, 0.7, pz + Math.cos(a) * 0.18)); }
      g.add(boxGeo(V(px - 0.16, 1.38, pz - 0.2), V(px + 0.16, 1.62, pz + 0.02)), M.woodDk);
      g.add(new THREE.CylinderGeometry(0.1, 0.15, 0.32, 4, 1, true).rotateY(Math.PI / 4).rotateX(Math.PI / 2), M.cloth, at(px, 1.5, pz + 0.18));
      g.add(boxGeo(V(px - 0.11, 1.4, pz + 0.33), V(px + 0.11, 1.6, pz + 0.37)), M.woodDk); g.add(cylX(0.05, 0, 0.12).rotateY(Math.PI / 2), M.brass, at(px, 1.5, pz + 0.42));
      g.add(boxGeo(V(px - 0.2, 1.3, pz - 0.34), V(px + 0.2, 1.68, pz - 0.18)), M.cloth);
      g.build(this.gWreck); }
    // ---- o astrônomo: luneta de latão no tripé, apontada para o sol ----
    { const [ax, , az] = ASTRO, g = new Batch(), tx = ax + 0.5, tz = az + 0.25;
      for (let k = 0; k < 3; k++) { const a = (k / 3) * Math.PI * 2; g.add(new THREE.CylinderGeometry(0.016, 0.02, 1.3).rotateX(0.25).rotateY(a), M.wood, at(tx + Math.sin(a) * 0.16, 0.62, tz + Math.cos(a) * 0.16)); }
      const tube = new THREE.CylinderGeometry(0.05, 0.065, 1.1, 18).rotateZ(-0.9).rotateY(0.4); g.add(tube, M.brass, at(tx + 0.1, 1.42, tz));
      g.add(boxGeo(V(tx - 0.3, 0, tz - 0.3), V(tx - 0.05, 0.03, tz - 0.05)), M.woodDk);
      g.build(this.g1883); }

    // ---- postes do telégrafo (lado norte), com dois fios ----
    { const poles: number[] = []; for (let x = -100; x < 600; x += 32) { if (Math.abs(x - POSTS[0]) < 4 || Math.abs(x - 186) < 4 || (x > 200 && x < 242)) continue; poles.push(x); }   // sem poste na frente da foto do encontro
      const pz = -6.8;   // lado sul, longe da plataforma (os fios não passam na frente dos relógios)
      for (const x of poles) { b.add(cyl(0.11, 0.09, 6.2, 10), M.beam, at(x, 0, pz)); b.add(boxGeo(V(x - 0.04, 5.6, pz - 0.6), V(x + 0.04, 5.72, pz + 0.6)), M.beam);
        for (const s of [-1, 1]) b.add(cyl(0.035, 0.035, 0.12, 8), M.glass, at(x, 5.72, pz + s * 0.5)); }
      for (let i = 0; i < poles.length - 1; i++) for (const s of [-1, 1]) { if (poles[i + 1] - poles[i] > 40) continue; const a = V(poles[i], 5.82, pz + s * 0.5), c = V(poles[i + 1], 5.82, pz + s * 0.5), mid = V((a.x + c.x) / 2, 5.82 - 0.5, a.z);
        b.add(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, c), 12, 0.012, 4), M.black); }
    }
    // ---- árvores, bosques e colinas ----
    const tree = (bb: Batch, x: number, z: number, s: number, k: number) => {
      bb.add(cyl(0.3 * s, 0.22 * s, 3.0 * s, 8), M.bark, at(x, 0, z));
      bb.add(new THREE.SphereGeometry(2.1 * s, 18, 12), this.leaf[k % 3], at(x, 4.3 * s, z));
      bb.add(new THREE.SphereGeometry(1.5 * s, 16, 10), this.leaf[(k + 1) % 3], at(x + 0.9 * s, 5.4 * s, z - 0.4 * s)); bb.add(new THREE.SphereGeometry(1.3 * s, 14, 10), this.leaf[(k + 2) % 3], at(x - 1.0 * s, 4.9 * s, z + 0.5 * s));
    };
    const R1 = rng(24), busy = (x: number, z: number) => (Math.abs(z) < 9 && x > -40 && x < 600) || (z > 0 && z < 16 && ((x > ST_A.x0 - 8 && x < ST_A.x1 + 8) || (x > ST_B.x0 - 8 && x < ST_B.x1 + 8) || (x > ST_C.x0 - 8 && x < ST_C.x1 + 8)));
    for (let i = 0; i < 260; i++) { const x = -90 + R1() * 680, z = (R1() < 0.5 ? -1 : 1) * (10 + R1() * 60); if (busy(x, z)) continue; if (z < -9 && z > -16 && x > 205 && x < 232) continue; tree(b, x, z, 0.9 + R1() * 0.6, i); }
    const hill = (x: number, z: number, rx: number, ry: number, rz: number) => b.add(new THREE.SphereGeometry(1, 32, 16).scale(rx, ry, rz), M.grass, at(x, -ry * 0.25, z));
    hill(120, 140, 90, 22, 50); hill(330, 170, 120, 30, 60); hill(-60, -160, 110, 26, 50); hill(420, -150, 100, 24, 50); hill(600, 40, 80, 26, 120);
    // casas das cidades atrás das estações (simples, de longe)
    const shutter = lam("shutter24", () => ({ color: "#3e5c46" })), shutter2 = lam("shutter24b", () => ({ color: "#7a3a2a" })), pick = lam("picket24", () => ({ color: "#f1ece2" }));
    const home = (bb: Batch, x: number, z: number, w: number, d: number, h: number, mat: THREE.Material, k: number) => {
      const zf = z - d / 2, sh = k % 2 ? shutter : shutter2;
      bb.add(boxGeo(V(x - w / 2, 0, zf), V(x + w / 2, h, z + d / 2), 2.5), mat);
      bb.add(boxGeo(V(x - w / 2 - 0.08, 0, zf - 0.08), V(x + w / 2 + 0.08, 0.45, z + d / 2 + 0.08), 1), M.brick);   // embasamento
      bb.add(quad(V(x - w / 2 - 0.4, h - 0.1, zf - 0.45), V(x + w / 2 + 0.4, h - 0.1, zf - 0.45), V(x + w / 2 + 0.4, h + d * 0.42, z), V(x - w / 2 - 0.4, h + d * 0.42, z), 3, 2), M.roof);
      bb.add(quad(V(x + w / 2 + 0.4, h - 0.1, z + d / 2 + 0.45), V(x - w / 2 - 0.4, h - 0.1, z + d / 2 + 0.45), V(x - w / 2 - 0.4, h + d * 0.42, z), V(x + w / 2 + 0.4, h + d * 0.42, z), 3, 2), M.roof);
      for (const s2 of [-1, 1]) bb.add(tri(V(x + s2 * w / 2, h, z + s2 * d / 2), V(x + s2 * w / 2, h, z - s2 * d / 2), V(x + s2 * w / 2, h + d * 0.42, z)), mat);
      bb.add(boxGeo(V(x + w * 0.22, h + d * 0.2, z + 0.2), V(x + w * 0.22 + 0.55, h + d * 0.42 + 0.9, z + 0.75), 1), M.brick);   // chaminé
      bb.add(boxGeo(V(x + w * 0.22 - 0.05, h + d * 0.42 + 0.9, z + 0.15), V(x + w * 0.22 + 0.6, h + d * 0.42 + 1.0, z + 0.8)), M.iron);
      // janelas com moldura e venezianas (térreo e, nas altas, em cima)
      const nW = Math.max(1, Math.floor(w / 2.4)), rows = h > 4.6 ? [1.15, 3.2] : [1.15];
      for (const wy of rows) for (let i = 0; i < nW; i++) { const wx = x - w / 2 + (w / (nW + 1)) * (i + 1); if (wy < 2 && Math.abs(wx - x) < 0.8) continue;
        bb.add(boxGeo(V(wx - 0.42, wy, zf - 0.04), V(wx + 0.42, wy + 1.15, zf - 0.005)), M.glass);
        bb.add(boxGeo(V(wx - 0.5, wy - 0.08, zf - 0.07), V(wx + 0.5, wy, zf)), M.trimA); bb.add(boxGeo(V(wx - 0.5, wy + 1.15, zf - 0.07), V(wx + 0.5, wy + 1.24, zf)), M.trimA);
        bb.add(boxGeo(V(wx - 0.025, wy, zf - 0.05), V(wx + 0.025, wy + 1.15, zf - 0.01)), M.trimA); bb.add(boxGeo(V(wx - 0.42, wy + 0.55, zf - 0.05), V(wx + 0.42, wy + 0.6, zf - 0.01)), M.trimA);
        for (const s2 of [-1, 1]) bb.add(boxGeo(V(wx + s2 * 0.5 + (s2 < 0 ? -0.36 : 0), wy - 0.02, zf - 0.06), V(wx + s2 * 0.5 + (s2 < 0 ? 0 : 0.36), wy + 1.18, zf - 0.02)), sh); }
      // porta e varanda coberta (piso, 3 colunas, telhadinho), degraus
      bb.add(boxGeo(V(x - 0.48, 0.45, zf - 0.04), V(x + 0.48, 2.5, zf - 0.005)), M.woodDk); bb.add(boxGeo(V(x - 0.58, 2.5, zf - 0.07), V(x + 0.58, 2.62, zf)), M.trimA);
      const pd = 1.8; bb.add(boxGeo(V(x - w / 2 + 0.2, 0.3, zf - pd), V(x + w / 2 - 0.2, 0.45, zf), 1.5), M.deck);
      for (const px of [x - w / 2 + 0.3, x, x + w / 2 - 0.3]) if (Math.abs(px - x) > 0.1 || w < 5.5) bb.add(cyl(0.07, 0.07, 2.3, 10), M.trimA, at(px, 0.45, zf - pd + 0.15));
      bb.add(quad(V(x - w / 2, 2.75, zf - pd - 0.25), V(x + w / 2, 2.75, zf - pd - 0.25), V(x + w / 2, 3.1, zf), V(x - w / 2, 3.1, zf), 2, 1), M.roof);
      for (let i = 0; i < 3; i++) bb.add(boxGeo(V(x - 0.6, 0.1 * i, zf - pd - 0.32 * (3 - i)), V(x + 0.6, 0.1 * (i + 1), zf - pd)), M.wood);
      for (let px = x - w / 2 + 0.3; px < x + w / 2 - 0.3; px += 0.22) if (Math.abs(px - x) > 0.65) bb.add(boxGeo(V(px - 0.02, 0.45, zf - pd + 0.12), V(px + 0.02, 1.25, zf - pd + 0.16)), M.trimA);
      bb.add(boxGeo(V(x - w / 2 + 0.3, 1.22, zf - pd + 0.1), V(x + w / 2 - 0.3, 1.28, zf - pd + 0.18)), M.trimA);
      // cerquinha branca na frente com o portão aberto e o caminho de terra
      const fz = zf - pd - 2.4;
      for (let px = x - w / 2 - 0.8; px < x + w / 2 + 0.8; px += 0.16) { if (Math.abs(px - x) < 0.55) continue; bb.add(boxGeo(V(px - 0.03, 0, fz - 0.015), V(px + 0.03, 0.85, fz + 0.015)), pick); bb.add(new THREE.ConeGeometry(0.035, 0.08, 4).rotateY(Math.PI / 4), pick, at(px, 0.89, fz)); }
      for (const fy of [0.25, 0.65]) { bb.add(boxGeo(V(x - w / 2 - 0.8, fy, fz + 0.015), V(x - 0.55, fy + 0.06, fz + 0.04)), pick); bb.add(boxGeo(V(x + 0.55, fy, fz + 0.015), V(x + w / 2 + 0.8, fy + 0.06, fz + 0.04)), pick); }
      bb.add(quad(V(x - 0.5, 0.012, zf - pd - 0.96), V(x + 0.5, 0.012, zf - pd - 0.96), V(x + 0.5, 0.012, fz - 0.4), V(x - 0.5, 0.012, fz - 0.4)), M.dirt);
    };
    const R2 = rng(77);
    for (const [cx0, bb, mats] of [[ST_A.x0, b53, [M.boardA, M.boardB, M.cream]], [ST_B.x0, b53, [M.boardB, M.boardA, M.cream]], [ST_C.x0, b83, [M.boardC, M.boardA, M.boardB]]] as [number, Batch, THREE.Material[]][])
      for (let k = 0; k < 7; k++) home(bb, cx0 - 16 + k * 8.0 + R2() * 1.5, 22 + (k % 2) * 9 + R2() * 2, 5.4 + R2() * 1.8, 5 + R2() * 2, 3.6 + R2() * 1.8 + (k % 3 === 1 ? 1.6 : 0), mats[k % 3], k);
    // ---- cerca de troncos em zigue-zague dos dois lados da linha (fora das estações) ----
    const fenceRail = lam("fenceRail24", () => ({ map: beamHD(), color: "#9a8266" }));
    const worm = (bb: Batch, xa: number, xb: number, z0: number) => { let side = 1;
      for (let x = xa; x < xb; x += 3.0) { const za = z0 + side * 0.35, zb = z0 - side * 0.35, L = Math.hypot(3.0, zb - za), ang = Math.atan2(-(zb - za), 3.0);
        for (let i = 0; i < 4; i++) bb.add(new THREE.CylinderGeometry(0.06, 0.07, L + 0.3, 7).rotateZ(Math.PI / 2), fenceRail, new THREE.Matrix4().makeRotationY(ang).setPosition(x + 1.5, 0.22 + i * 0.27 + (i % 2) * 0.04, (za + zb) / 2));
        side = -side; } };
    const gaps = (zs: number) => [[-60, ST_A.plat[0] - 6], [ST_A.plat[1] + 6, ST_B.plat[0] - 6], [ST_B.plat[1] + 6, ST_C.plat[0] - 6], [ST_C.plat[1] + 6, 520]].map(([a2, b2]) => [a2, b2, zs]);
    for (const [xa, xb, zz] of [...gaps(-10.5), ...gaps(12.5)]) { if (zz < 0 && xa < 260 && xb > 200) { worm(b, xa, 208, zz); worm(b, 236, xb, zz); continue; } worm(b, xa, xb, zz); }
    // ---- caixa d'água de madeira (para a locomotiva) e a pilha de lenha, perto das estações ----
    const tank = (bb: Batch, x: number, z: number) => { for (const [dx, dz] of [[-1.3, -1.3], [1.3, -1.3], [-1.3, 1.3], [1.3, 1.3]]) bb.add(boxGeo(V(x + dx - 0.12, 0, z + dz - 0.12), V(x + dx + 0.12, 5.2, z + dz + 0.12)), M.beam);
      for (const y of [1.6, 3.4]) { bb.add(boxGeo(V(x - 1.45, y, z - 1.45), V(x + 1.45, y + 0.1, z - 1.3)), M.beam); bb.add(boxGeo(V(x - 1.45, y, z + 1.3), V(x + 1.45, y + 0.1, z + 1.45)), M.beam); }
      bb.add(boxGeo(V(x - 1.6, 5.2, z - 1.6), V(x + 1.6, 5.35, z + 1.6)), M.woodDk);
      bb.add(new THREE.CylinderGeometry(1.75, 1.75, 2.6, 28, 1, true), lam("tank24", () => ({ map: rep(boardTex("tankT24", "#8a6a4a", "#6e543a"), 3, 1), side: THREE.DoubleSide })), at(x, 6.65, z));
      for (const y of [5.6, 6.6, 7.6]) bb.add(new THREE.TorusGeometry(1.78, 0.03, 6, 40).rotateX(Math.PI / 2), M.iron, at(x, y, z));
      bb.add(new THREE.ConeGeometry(2.0, 1.1, 28), M.roof, at(x, 8.5, z)); bb.add(new THREE.CylinderGeometry(0.13, 0.13, 2.2, 10).rotateX(Math.PI / 2 - 0.5), M.woodDk, at(x, 6.0, z - 2.3));
    };
    tank(b53, -14, 4.6); tank(b83, 262, 6.4);
    const wood = (bb: Batch, x: number, z: number, w: number) => { const r = rng(Math.round(x)); for (let i = 0; i < w * 9; i++) { const lx = x - w / 2 + r() * w, ly = 0.12 + Math.floor(i / (w * 3)) * 0.2;
      bb.add(new THREE.CylinderGeometry(0.09, 0.09, 1.2, 8).rotateX(Math.PI / 2), M.log, at(lx, ly + 0.09, z + (r() - 0.5) * 0.1)); }
      for (const sx of [-1, 1]) bb.add(boxGeo(V(x + sx * w / 2 - 0.05, 0, z - 0.7), V(x + sx * w / 2 + 0.05, 0.9, z + 0.7)), M.beam); };
    wood(b53, ST_B.plat[1] + 4, 3.2, 6); wood(b53, 40, -4.2, 5);
    // ---- objetos nas plataformas: barris, caixotes, baús, sacos; placa "TICKETS" na porta ----
    const ticket = lam("ticketSign24", () => ({ map: ctex("ticket24", 512, 128, (g) => { g.fillStyle = "#24345a"; g.fillRect(0, 0, 512, 128); g.strokeStyle = "#e9d9a8"; g.lineWidth = 8; g.strokeRect(8, 8, 496, 112);
      g.fillStyle = "#f1e6c4"; g.font = "bold 70px Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("TICKETS", 256, 68); }) }));
    for (const [S2, bb] of [[ST_A, b53], [ST_B, b53], [ST_C, b83]] as [{ x0: number; x1: number; z0: number }, Batch][]) {
      const cx = (S2.x0 + S2.x1) / 2, rr = rng(Math.round(S2.x0 * 7));
      bb.add(quad(V(cx + 0.7, 2.62, S2.z0 - 0.1), V(cx - 0.7, 2.62, S2.z0 - 0.1), V(cx - 0.7, 2.97, S2.z0 - 0.1), V(cx + 0.7, 2.97, S2.z0 - 0.1)), ticket);
      for (let i = 0; i < 5; i++) { const px = S2.x1 + 0.6 + rr() * 2.5, pz = 3.6 + rr() * 1.2;
        if (i < 2) { bb.add(cyl(0.28, 0.3, 0.85, 18), M.woodDk, at(px, PLAT_Y, pz)); bb.add(new THREE.TorusGeometry(0.3, 0.02, 6, 24).rotateX(Math.PI / 2), M.iron, at(px, PLAT_Y + 0.2, pz)); bb.add(new THREE.TorusGeometry(0.3, 0.02, 6, 24).rotateX(Math.PI / 2), M.iron, at(px, PLAT_Y + 0.65, pz)); }
        else if (i < 4) bb.add(boxGeo(V(px - 0.3, PLAT_Y, pz - 0.3), V(px + 0.3, PLAT_Y + 0.55 - (i % 2) * 0.15, pz + 0.3), 0.6), M.woodDk, undefined);
        else { bb.add(boxGeo(V(px - 0.45, PLAT_Y, pz - 0.25), V(px + 0.45, PLAT_Y + 0.42, pz + 0.25)), M.leather); bb.add(boxGeo(V(px - 0.46, PLAT_Y + 0.18, pz - 0.26), V(px + 0.46, PLAT_Y + 0.22, pz + 0.26)), M.brass); } }
    }
    // ---- estrada de terra atrás das estações, com sulcos de carroça ----
    b.add(quad(V(-100, 0.01, 15.5), V(600, 0.01, 15.5), V(600, 0.01, 12.8), V(-100, 0.01, 12.8), 175, 1), M.dirt);
    // ---- arbustos e flores do campo ----
    { const r = rng(311), bush = (bb: Batch, x: number, z: number, s2: number, k: number) => { bb.add(new THREE.SphereGeometry(0.7 * s2, 12, 8), this.leaf[k % 3], at(x, 0.4 * s2, z)); bb.add(new THREE.SphereGeometry(0.55 * s2, 12, 8), this.leaf[(k + 1) % 3], at(x + 0.6 * s2, 0.35 * s2, z + 0.2)); };
      for (let i = 0; i < 160; i++) { const x = -60 + r() * 600, z = (r() < 0.5 ? -1 : 1) * (11.5 + r() * 4); if (z > 0 && ((x > ST_A.x0 - 12 && x < ST_A.x1 + 12) || (x > ST_B.x0 - 12 && x < ST_B.x1 + 12) || (x > ST_C.x0 - 12 && x < ST_C.x1 + 12))) continue; bush(b, x, z, 0.7 + r() * 0.7, i); } }
    { const flowerTex = ctex("flowers24", 512, 512, (g, r) => { g.clearRect(0, 0, 512, 512);
        for (let i = 0; i < 26; i++) { const x = 30 + r() * 452, y = 80 + r() * 400, c = ["#fff6e0", "#ffd24a", "#d98ad9", "#ff7a6a", "#a8c8ff"][Math.floor(r() * 5)];
          g.strokeStyle = "#3e7a34"; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + (r() - 0.5) * 30, y + 60, x + (r() - 0.5) * 20, 512); g.stroke();
          g.fillStyle = c; for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; g.beginPath(); g.ellipse(x + Math.cos(a) * 11, y + Math.sin(a) * 11, 9, 6, a, 0, 7); g.fill(); }
          g.fillStyle = "#f0b020"; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); } });
      const fm = twoTone(new THREE.MeshLambertMaterial({ map: flowerTex, alphaTest: 0.5, side: THREE.DoubleSide }));
      const g0 = new THREE.PlaneGeometry(0.5, 0.5).translate(0, 0.25, 0), g1 = g0.clone().rotateY(Math.PI / 2);
      const geo = new THREE.BufferGeometry(); { const a2 = g0.toNonIndexed(), b2 = g1.toNonIndexed(); for (const k of ["position", "normal", "uv"]) { const A2 = a2.attributes[k].array as Float32Array, B2 = b2.attributes[k].array as Float32Array, C2 = new Float32Array(A2.length + B2.length); C2.set(A2); C2.set(B2, A2.length); geo.setAttribute(k, new THREE.BufferAttribute(C2, k === "uv" ? 2 : 3)); } }
      const pts = TRAVEL24.map(([, p]) => p).filter((p) => p[1] < 6), r = rng(512), n = 5200, im = new THREE.InstancedMesh(geo, fm, n), mm = new THREE.Matrix4(); let c = 0;
      for (let i = 0; i < n * 3 && c < n; i++) { const p = pts[Math.floor(r() * pts.length)], x = p[0] + (r() - 0.5) * 40, z = p[2] + (r() - 0.5) * 30;
        if (Math.abs(z) < 3.0 || (z > 1.5 && z < 12 && ((x > ST_A.plat[0] - 1 && x < ST_A.plat[1] + 1) || (x > ST_B.plat[0] - 1 && x < ST_B.plat[1] + 1) || (x > ST_C.plat[0] - 1 && x < ST_C.plat[1] + 1)))) continue;
        if (z > 12.6 && z < 15.7) continue; const sc = 0.6 + r() * 0.8; mm.makeRotationY(r() * 3).scale(V(sc, sc, sc)).setPosition(x, 0, z); im.setMatrixAt(c++, mm); }
      im.count = c; im.layers.set(NOINK); R.add(im); }
    b.build(R); b53.build(this.g1853); b83.build(this.g1883);
    R.add(this.g1853, this.g1883, this.gWreck);
    { const pts = TRAVEL24.flatMap(([, p, l]) => [p, l]).filter((p) => p[1] >= 0 && p[1] < 4) as [number, number, number][];
      const keep = (x: number, z: number) => Math.abs(z) > 3.3 && !(z > 1.5 && z < 12 && ((x > ST_A.plat[0] - 1 && x < ST_A.plat[1] + 1) || (x > ST_B.plat[0] - 1 && x < ST_B.plat[1] + 1) || (x > ST_C.plat[0] - 1 && x < ST_C.plat[1] + 1)));
      tufts(R, pts, keep, tuftMat(), 24, 14, 16000).layers.set(NOINK); }
    // o mato que cresce em volta do relógio caído (time-lapse dos 30 anos)
    { const tm = tuftMat(), r = rng(9); for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.09).translate(0, 0.045, 0), tm); const a = r() * 6.28, d = 0.05 + r() * 0.07;
        m.position.set(222.0 + Math.cos(a) * d, 0.05, -2.25 + Math.sin(a) * d * 0.6); m.rotation.y = r() * 3; m.scale.setScalar(0.01); m.layers.set(NOINK); R.add(m); this.grow.push(m); } }

    // ---- os trens ----
    this.trains = [this.makeTrain(S1853, 2, M), this.makeTrain(S1853, 2, M), this.makeTrain(S1883, 3, M)];
    this.trains[1].g.rotation.y = Math.PI;   // o 2 vem no sentido contrário (frente para -x)
    this.trains[2].g.rotation.y = Math.PI;   // o 3 (1883) vai para oeste
    this.trains.forEach((tr) => R.add(tr.g));
    // fumaça (cartões virados para a câmera) e faíscas
    this.puffMat = [0, 1, 2].map((k) => new THREE.MeshBasicMaterial({ map: smokeTex(k), transparent: true, depthWrite: false, fog: true, opacity: 0.9 }));
    for (let i = 0; i < 220; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.puffMat[i % 2].map, transparent: true, depthWrite: false, fog: false, opacity: 0.9 })); m.visible = false; m.layers.set(SMOKE); m.renderOrder = 2; R.add(m); this.puffs.push(m); }
    const spm = new THREE.MeshBasicMaterial({ map: sparkTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: new THREE.Color(2.2, 1.4, 0.7), fog: false });
    for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), spm); m.visible = false; m.layers.set(SMOKE); m.renderOrder = 3; R.add(m); this.sparks.push(m); }
    // as baforadas: quatro por volta da roda motriz (tempos calculados uma vez, sem estado entre quadros)
    const emitTimes = (x: (t: number) => number, t0: number, t1: number, idle: number) => { const out: number[] = []; const q = (Math.PI * R_DRV) / 2; let last = -1e9, acc = 0, px = x(t0);
      for (let t = t0; t < t1; t += 1 / 240) { const nx = x(t); acc += Math.abs(nx - px); px = nx; if (acc >= q) { acc -= q; out.push(t); last = t; } else if (t - last > idle) { out.push(t); last = t; } } return out; };
    this.emits = [emitTimes(xT1, 0, 35.5, 0.9), emitTimes(xT2, 20, 35.5, 0.9), emitTimes(xT3, 45, 69, 0.9)];

    // ---- o relógio de bolso ----
    { const w = this.watch, mk = (g: THREE.BufferGeometry, m: THREE.Material) => { const x = new THREE.Mesh(g, m); x.castShadow = true; x.receiveShadow = true; return x; };
      w.add(mk(new THREE.CylinderGeometry(0.026, 0.026, 0.011, 40).rotateX(Math.PI / 2), M.gold));
      w.add(mk(new THREE.TorusGeometry(0.0255, 0.0022, 8, 48), M.gold).translateZ(-0.0055));
      const dial = mk(new THREE.CircleGeometry(0.0232, 48).rotateY(Math.PI), M.wdial); dial.position.z = -0.0058; w.add(dial);
      w.add(mk(new THREE.TorusGeometry(0.0075, 0.0016, 8, 20), M.gold).translateY(0.0325));
      w.add(mk(new THREE.CylinderGeometry(0.003, 0.003, 0.006, 12), M.gold).translateY(0.0275));
      const hand = (len: number, wd: number, m: THREE.Material) => { const g = new THREE.Group(); const h = mk(new THREE.BoxGeometry(wd, len, 0.0006).translate(0, len / 2 - 0.002, 0), m); g.add(h); g.position.z = -0.0064; return g; };
      this.wHour = hand(0.012, 0.0018, M.black); this.wMin = hand(0.018, 0.0012, M.black);
      this.wSec = hand(0.0045, 0.0005, M.black); this.wSec.position.set(0, -0.0078, -0.0063);
      w.add(this.wHour, this.wMin, this.wSec);
      R.add(w);
      // a corrente: da argola até a mão (pendurado) ou enrolada no cascalho (caído)
      this.chain = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(V(0, 0, 0), V(0, 1, 0)), 1, 0.0011, 5), M.gold); R.add(this.chain);
      { const pts: THREE.Vector3[] = []; for (let i = 0; i <= 34; i++) { const a = i * 0.36, r0 = 0.012 + 0.0009 * i; pts.push(V(-0.075 + Math.cos(a) * r0, 0.0012, 0.015 + Math.sin(a) * r0)); }
        pts.push(V(-0.045, 0.0012, 0.0), V(-0.03, 0.0012, -0.01));   // a corrente enrolada ao lado, até a argola
        this.chainFlat = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.0012, 5), M.gold); R.add(this.chainFlat); }
      // os relógios pequenos do povo (1883)
      for (let k = 0; k < 3; k++) { const s = new THREE.Group(); s.add(mk(new THREE.CylinderGeometry(0.026, 0.026, 0.011, 30).rotateX(Math.PI / 2), M.gold));
        const d = mk(new THREE.CircleGeometry(0.0232, 30).rotateY(Math.PI), M.wdial); d.position.z = -0.0058; s.add(d);
        this.g1883.add(s); this.small.push(s as unknown as THREE.Mesh); }
    }
  }

  /** ponteiros de um relógio (minutos depois das 12:00): face virada para -z (s = -1) ou +z (s = 1) */
  private addClock(R: THREE.Object3D, x: number, y: number, z: number, r: number, f: (t: number) => number, s: number, parent: THREE.Object3D) {
    const mat = lam("clockHand24", () => ({ color: "#151314" }));
    const hand = (len: number, w: number) => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(w, len, 0.015).translate(0, len / 2 - r * 0.12, 0), mat); m.castShadow = true; g.add(m); g.position.set(x, y, z + s * 0.012); g.rotation.order = "YXZ"; g.rotation.y = s < 0 ? Math.PI : 0; parent.add(g); return g; };
    const hm = hand(r * 0.56, r * 0.09), mm = hand(r * 0.84, r * 0.06);
    const cap = new THREE.Mesh(new THREE.SphereGeometry(r * 0.06, 10, 8), mat); cap.position.set(x, y, z + s * 0.03); parent.add(cap);
    this.clocks.push({ hm, mm, f }); void R;
  }

  /** a 4-4-0: x local = para a frente (frente do limpa-trilhos em 0), trilhos em z ±GAUGE; mais nC vagões atrás */
  private makeTrain(S: Style, nC: number, M: Record<string, THREE.Material>): Train {
    const g = new THREE.Group(), lb = new Batch(), wheels: Wheel[] = [], rods: Rods[] = [], parts: THREE.Group[] = [];
    const loco = new THREE.Group(); parts.push(loco); g.add(loco);
    const boiler = lam("boiler24" + S.key, () => ({ color: S.boiler })), cabM = lam("cab24" + S.key, () => ({ map: planksHD(), color: S.cab }));
    const wheelM = lam("wheel24" + S.key, () => ({ map: wheelTex("wheelT24" + S.key, S.wheel) })), redM = lam("red24" + S.key, () => ({ color: S.wheel }));
    const BY = 2.3;   // eixo da caldeira
    // estrutura
    lb.add(boxGeo(V(-9.2, 0.95, -0.55), V(-1.0, 1.2, 0.55)), M.iron);
    lb.add(boxGeo(V(-9.4, 1.18, -1.3), V(-6.4, 1.26, 1.3)), M.wood);              // piso da cabine
    lb.add(boxGeo(V(-7.0, 1.2, -1.05), V(-2.0, 1.28, 1.05)), M.iron);             // passadiço
    // caldeira, caixa de fumaça, faixas de latão, domos, sino, apito
    lb.add(cylX(0.62, -6.7, -1.9, 32), boiler, at(0, BY, 0));
    lb.add(cylX(0.68, -1.9, -1.15, 32), M.iron, at(0, BY, 0));
    lb.add(new THREE.CircleGeometry(0.66, 32).rotateY(Math.PI / 2), M.ironM, at(-1.14, BY, 0));
    for (const x of [-2.4, -3.6, -4.8, -6.0]) lb.add(cylX(0.635, x - 0.04, x + 0.04, 32), M.brass, at(0, BY, 0));
    lb.add(cyl(0.3, 0.26, 0.55, 20), M.brass, at(-3.1, BY + 0.5, 0)); lb.add(new THREE.SphereGeometry(0.26, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.brass, at(-3.1, BY + 1.05, 0));
    lb.add(cyl(0.26, 0.22, 0.42, 20), M.brass, at(-4.9, BY + 0.5, 0)); lb.add(new THREE.SphereGeometry(0.22, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.brass, at(-4.9, BY + 0.92, 0));
    lb.add(new THREE.CylinderGeometry(0.07, 0.17, 0.24, 16, 1, true), M.brass, at(-4.0, BY + 0.85, 0)); lb.add(cyl(0.03, 0.03, 0.25, 8), M.iron, at(-4.0, BY + 0.55, 0));
    lb.add(cyl(0.035, 0.035, 0.3, 8), M.brass, at(-6.2, BY + 0.55, 0));
    // chaminé: "balão" (1853, lenha) ou "diamante" (1883)
    const SX = -1.55, sy0 = BY + 0.55;
    lb.add(cyl(0.2, 0.2, 0.8, 20), M.iron, at(SX, sy0, 0));
    if (!S.diamond) { lb.add(new THREE.CylinderGeometry(0.6, 0.2, 0.75, 24, 1, true), M.iron, at(SX, sy0 + 0.8 + 0.375, 0)); lb.add(new THREE.CylinderGeometry(0.62, 0.62, 0.12, 24), M.iron, at(SX, sy0 + 1.6, 0)); lb.add(new THREE.CylinderGeometry(0.64, 0.64, 0.04, 24), M.brass, at(SX, sy0 + 1.67, 0)); }
    else { lb.add(new THREE.CylinderGeometry(0.48, 0.2, 0.45, 24, 1, true), M.iron, at(SX, sy0 + 1.02, 0)); lb.add(new THREE.CylinderGeometry(0.26, 0.48, 0.38, 24, 1, true), M.iron, at(SX, sy0 + 1.44, 0)); lb.add(new THREE.CylinderGeometry(0.28, 0.28, 0.06, 24), M.brass, at(SX, sy0 + 1.66, 0)); }
    const stackTop = V(SX, sy0 + 1.7, 0);
    // farol (caixa grande com lente acesa)
    lb.add(boxGeo(V(-1.75, BY + 0.62, -0.32), V(-1.15, BY + 1.22, 0.32)), M.black); lb.add(boxGeo(V(-1.8, BY + 1.22, -0.36), V(-1.1, BY + 1.3, 0.36)), M.brass);
    const lamp = new THREE.Mesh(new THREE.CircleGeometry(0.22, 24).rotateY(Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.0, 1.3), fog: true })); lamp.position.set(-1.14, BY + 0.92, 0); loco.add(lamp);
    // limpa-trilhos (grade inclinada de ripas)
    for (let k = -5; k <= 5; k++) { const z = k * 0.13, L = 1.25 - Math.abs(k) * 0.07; const gg = new THREE.BoxGeometry(L, 0.05, 0.05).rotateZ(-0.62); lb.add(gg, redM, at(-0.62 + (1.25 - L) * 0.4, 0.62, z)); }
    lb.add(boxGeo(V(-1.15, 0.92, -0.75), V(-0.95, 1.08, 0.75)), redM);
    // cilindros (fora das rodas, à frente) e as guias da cruzeta
    for (const s of [-1, 1]) { lb.add(cylX(0.24, -2.75, -1.75, 20), M.iron, at(0, 1.05, s * 1.0)); lb.add(cylX(0.255, -2.8, -2.72, 20), M.brass, at(0, 1.05, s * 1.0)); lb.add(cylX(0.255, -1.78, -1.7, 20), M.brass, at(0, 1.05, s * 1.0));
      lb.add(boxGeo(V(-3.9, 1.18, s * 1.0 - 0.04), V(-2.75, 1.22, s * 1.0 + 0.04)), M.steel); lb.add(boxGeo(V(-3.9, 0.88, s * 1.0 - 0.04), V(-2.75, 0.92, s * 1.0 + 0.04)), M.steel);
      lb.add(boxGeo(V(-6.9, 1.2, s * 1.05 - 0.04), V(-3.9, 1.32, s * 1.05 + 0.04)), M.iron); }
    // cabine de madeira com janelas
    const cx0 = -9.3, cx1 = -6.6, cy0 = 1.26, cy1 = 3.35;
    for (const s of [-1, 1]) { lb.add(boxGeo(V(cx0, cy0, s * 1.2 - 0.05), V(cx1, cy0 + 1.0, s * 1.2 + 0.05)), cabM); lb.add(boxGeo(V(cx0, cy0 + 1.0, s * 1.2 - 0.05), V(cx0 + 0.25, cy1, s * 1.2 + 0.05)), cabM);
      lb.add(boxGeo(V(cx1 - 0.25, cy0 + 1.0, s * 1.2 - 0.05), V(cx1, cy1, s * 1.2 + 0.05)), cabM); lb.add(boxGeo(V(cx0 + 1.1, cy0 + 1.0, s * 1.2 - 0.05), V(cx0 + 1.3, cy1, s * 1.2 + 0.05)), cabM);
      lb.add(boxGeo(V(cx0, cy1 - 0.25, s * 1.2 - 0.05), V(cx1, cy1, s * 1.2 + 0.05)), cabM); }
    lb.add(boxGeo(V(cx1 - 0.08, cy0, -1.2), V(cx1, cy1, -0.55)), cabM); lb.add(boxGeo(V(cx1 - 0.08, cy0, 0.55), V(cx1, cy1, 1.2)), cabM); lb.add(boxGeo(V(cx1 - 0.08, cy1 - 0.4, -0.55), V(cx1, cy1, 0.55)), cabM);
    lb.add(quad(V(cx0 - 0.3, cy1, -1.45), V(cx1 + 0.3, cy1, -1.45), V(cx1 + 0.3, cy1 + 0.38, 0), V(cx0 - 0.3, cy1 + 0.38, 0)), M.roof);
    lb.add(quad(V(cx1 + 0.3, cy1, 1.45), V(cx0 - 0.3, cy1, 1.45), V(cx0 - 0.3, cy1 + 0.38, 0), V(cx1 + 0.3, cy1 + 0.38, 0)), M.roof);
    lb.add(boxGeo(V(cx0 + 0.25, cy0 + 1.0, -1.2), V(cx1 - 0.25, cy0 + 1.04, 1.2)), M.trimA);
    lb.build(loco);
    // rodas: 4 da frente (truque) e 4 motrizes grandes
    const mkWheel = (x: number, r: number, z: number, m: THREE.Material) => { const w = new THREE.Group(); const cap = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.12, 40).rotateX(Math.PI / 2), [M.black, m, m] as unknown as THREE.Material);
      cap.castShadow = true; w.add(cap); const fl = new THREE.Mesh(new THREE.CylinderGeometry(r + 0.04, r + 0.04, 0.03, 40).rotateX(Math.PI / 2), M.black); fl.position.z = -Math.sign(z) * 0.06; w.add(fl);
      w.position.set(x, RAIL_Y + r, z); loco.add(w); wheels.push({ m: w, r }); return w; };
    for (const s of [-1, 1]) { for (const x of [-2.0, -3.15]) mkWheel(x, R_LEAD, s * GAUGE, wheelM); for (const x of [-4.7, -6.5]) mkWheel(x, R_DRV, s * (GAUGE + 0.02), wheelM); }
    // bielas e cruzetas (posições a cada quadro)
    for (const s of [-1, 1]) { const main = new THREE.Mesh(new THREE.BoxGeometry(1, 0.1, 0.05), M.steel), couple = new THREE.Mesh(new THREE.BoxGeometry(1, 0.09, 0.05), M.steel), xhead = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.24, 0.1), M.steel);
      [main, couple, xhead].forEach((m) => { m.castShadow = true; loco.add(m); }); rods.push({ side: s, drv: [-4.7, -6.5], cyl: -2.75, main, couple, xhead }); }
    // tênder com lenha
    const tender = new THREE.Group(); parts.push(tender); g.add(tender);
    { const tb = new Batch(), tx0 = -CONSIST.loco - CONSIST.gap, tx1 = tx0 - CONSIST.tender;
      tb.add(boxGeo(V(tx1, 1.0, -1.25), V(tx0, 2.2, 1.25), 2), cabM); tb.add(boxGeo(V(tx1, 2.2, -1.3), V(tx0, 2.28, 1.3)), M.brass);
      const r = rng(5 + S.key.charCodeAt(0)); for (let i = 0; i < 60; i++) tb.add(new THREE.CylinderGeometry(0.09, 0.09, 1.1, 8).rotateX(Math.PI / 2).rotateY((r() - 0.5) * 0.3), M.log, at(tx1 + 0.5 + r() * (CONSIST.tender - 2.2), 2.3 + (i % 4) * 0.14, -0.8 + r() * 1.6));
      tb.add(boxGeo(V(tx1 + 0.2, 0.75, -0.5), V(tx0 - 0.2, 1.0, 0.5)), M.iron);
      tb.build(tender);
      for (const s of [-1, 1]) for (const x of [tx1 + 0.8, tx1 + 1.7, tx0 - 1.7, tx0 - 0.8]) { const w = new THREE.Group(); const c = new THREE.Mesh(new THREE.CylinderGeometry(R_LEAD, R_LEAD, 0.1, 30).rotateX(Math.PI / 2), [M.black, wheelM, wheelM] as unknown as THREE.Material); c.castShadow = true; w.add(c); w.position.set(x, RAIL_Y + R_LEAD, s * GAUGE); tender.add(w); wheels.push({ m: w, r: R_LEAD }); } }
    // vagões de passageiros (corpo, teto com lanternim, plataformas com degraus e corrimão)
    const sideM = lam("coachSide24" + S.key, () => ({ map: coachTex("coachT24" + S.key, S.coach, S.stripe) })), endM = lam("coachEnd24" + S.key, () => ({ color: S.coach }));
    for (let k = 0; k < nC; k++) { const cg = new THREE.Group(); parts.push(cg); g.add(cg); const cb = new Batch(), f0 = -coachFront(k), f1 = f0 - CONSIST.coach, L = CONSIST.coach, w2 = 1.45;
      const b0 = f0 - 0.9, b1 = f1 + 0.9;   // o corpo (as plataformas ficam nas pontas)
      cb.add(quad(V(b1, 1.15, -w2), V(b0, 1.15, -w2), V(b0, 3.2, -w2), V(b1, 3.2, -w2), 1, 1), sideM); cb.add(quad(V(b0, 1.15, w2), V(b1, 1.15, w2), V(b1, 3.2, w2), V(b0, 3.2, w2), 1, 1), sideM);
      for (const x of [b0, b1]) cb.add(boxGeo(V(Math.min(x, x + (x === b0 ? -0.04 : 0.04)), 1.15, -w2), V(Math.max(x, x + (x === b0 ? -0.04 : 0.04)), 3.2, w2)), endM);
      cb.add(boxGeo(V(f1, 0.95, -w2), V(f0, 1.15, w2)), M.iron);
      cb.add(quad(V(f1 + 0.4, 3.2, -w2 - 0.1), V(f0 - 0.4, 3.2, -w2 - 0.1), V(f0 - 0.4, 3.45, -0.6), V(f1 + 0.4, 3.45, -0.6), 4, 1), M.roof);
      cb.add(quad(V(f0 - 0.4, 3.2, w2 + 0.1), V(f1 + 0.4, 3.2, w2 + 0.1), V(f1 + 0.4, 3.45, 0.6), V(f0 - 0.4, 3.45, 0.6), 4, 1), M.roof);
      cb.add(boxGeo(V(f1 + 0.9, 3.45, -0.6), V(f0 - 0.9, 3.75, 0.6)), endM); cb.add(boxGeo(V(f1 + 0.6, 3.75, -0.75), V(f0 - 0.6, 3.82, 0.75)), M.roof);
      for (const pe of [f0, f1]) { const s = pe === f0 ? -1 : 1; cb.add(boxGeo(V(Math.min(pe, pe + s * 0.9), 1.1, -1.2), V(Math.max(pe, pe + s * 0.9), 1.18, 1.2)), M.wood);
        for (const sz of [-1, 1]) { cb.add(boxGeo(V(Math.min(pe, pe + s * 0.9), 0.5, sz * 1.3 - 0.18), V(Math.max(pe, pe + s * 0.9), 0.55, sz * 1.3 + 0.18)), M.iron);
          cb.add(boxGeo(V(Math.min(pe, pe + s * 0.9), 0.8, sz * 1.3 - 0.18), V(Math.max(pe, pe + s * 0.9), 0.85, sz * 1.3 + 0.18)), M.iron);
          cb.add(cyl(0.02, 0.02, 1.1, 8), M.brass, at(pe + s * 0.85, 1.18, sz * 1.15)); }
        cb.add(boxGeo(V(Math.min(pe, pe + s * 0.06), 2.1, -1.2), V(Math.max(pe, pe + s * 0.06), 2.14, -0.55)), M.brass); cb.add(boxGeo(V(Math.min(pe, pe + s * 0.06), 2.1, 0.55), V(Math.max(pe, pe + s * 0.06), 2.14, 1.2)), M.brass);
        cb.add(boxGeo(V(Math.min(pe, pe - s * 0.02), 1.15, -0.45), V(Math.max(pe, pe - s * 0.02), 2.95, 0.45)), M.woodDk); }
      cb.build(cg);
      for (const s of [-1, 1]) for (const x of [f0 - 1.4, f0 - 2.3, f1 + 2.3, f1 + 1.4]) { const w = new THREE.Group(); const c = new THREE.Mesh(new THREE.CylinderGeometry(R_LEAD, R_LEAD, 0.1, 30).rotateX(Math.PI / 2), [M.black, wheelM, wheelM] as unknown as THREE.Material); c.castShadow = true; w.add(c); w.position.set(x, RAIL_Y + R_LEAD, s * GAUGE); cg.add(w); wheels.push({ m: w, r: R_LEAD }); }
      void L; }
    const cocks = [V(-2.7, 0.8, -1.1), V(-2.7, 0.8, 1.1)];
    return { g, wheels, rods, stack: stackTop, cocks, parts, lamp };
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** meio-dia: sol alto, de trás da câmera (sul) e um pouco para leste; no time-lapse ele dá a volta */
  private sunDir(tod: number, t: number) {
    const day = new THREE.Vector3(0.5, 0.75, -0.45).normalize();
    if (t < 44.0 || t > 46.6) return day;
    const a = Math.PI * 2 * c01((t - 44.0) / 2.6), v = new THREE.Vector3(0.5 * Math.cos(a), 0.75 * Math.cos(a) + 0.2 * Math.sin(a), -0.45);
    if (v.y < 0.2) v.y = 0.2; void tod; return v.normalize();
  }

  /** posa um trem: frente em x, sentido d (+1 para +x, -1 para -x), distância andada (para as rodas) */
  private poseTrain(tr: Train, x: number, d: number, dist: number, vis: boolean) {
    tr.g.visible = vis; if (!vis) return;
    tr.g.position.set(x, 0, 0);
    for (const w of tr.wheels) w.m.rotation.z = -dist / w.r;
    const th = dist / R_DRV;
    for (const r of tr.rods) { const ph = th + (r.side > 0 ? Math.PI / 2 : 0), cr = 0.32, z = r.side * 1.0;
      const pin = (xc: number): [number, number] => [xc + cr * Math.cos(-ph), RAIL_Y + R_DRV + cr * Math.sin(-ph)];
      const p0 = pin(r.drv[0]), p1 = pin(r.drv[1]);
      r.couple.position.set((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z * 1.02); r.couple.scale.set(Math.abs(p0[0] - p1[0]), 1, 1); r.couple.rotation.z = 0;
      const Lm = 1.45, cy = 1.05, xh = p0[0] + Math.sqrt(Math.max(0.01, Lm * Lm - (p0[1] - cy) ** 2));
      r.xhead.position.set(xh, cy, z); r.main.position.set((xh + p0[0]) / 2, (cy + p0[1]) / 2, z * 1.08); r.main.scale.set(Lm, 1, 1); r.main.rotation.z = Math.atan2(cy - p0[1], xh - p0[0]); }
    void d;
  }

  /** os trens, a fumaça, os relógios, o relógio de bolso, o sino, pelo tempo */
  private props(t: number, cam: THREE.PerspectiveCamera) {
    const wr = wrecked(t), y83 = is1883(t);
    this.g1853.visible = !y83; this.g1883.visible = y83; this.gWreck.visible = wr;
    // trens: o 1 e o 2 andam até o encontro; nos destroços ficam tortos (sem ninguém machucado)
    const d1 = xT1(t) - 24, d2 = xT2(0) - xT2(t), d3 = Math.abs(xT3(t) - xT3(44));
    this.poseTrain(this.trains[0], xT1(t), 1, d1, t < 44.0);
    this.poseTrain(this.trains[1], xT2(t), -1, d2, t > 18 && t < 44.0);
    this.poseTrain(this.trains[2], xT3(t), -1, d3, y83 || t > 45.0);
    const [A, B] = this.trains;
    A.parts.forEach((p, i) => { p.position.set(0, 0, 0); p.rotation.set(0, 0, 0); if (wr) { const k = [1, 0.7, 0.35, 0.12][i] ?? 0; p.rotation.z = 0.2 * k; p.rotation.x = [-0.09, 0.05, -0.04, 0][i] ?? 0; p.position.y = 0.85 * k; p.position.z = [0.25, -0.55, 0.7, 0.25][i] ?? 0; p.rotation.y = [0.04, -0.14, 0.1, 0.03][i] ?? 0; } });
    B.parts.forEach((p, i) => { p.position.set(0, 0, 0); p.rotation.set(0, 0, 0); if (wr) { const k = [1, 0.6, 0.25, 0.1][i] ?? 0; p.rotation.z = 0.12 * k; p.rotation.x = 0.1 * k; p.position.y = 0.5 * k; p.position.z = [-0.45, 0.6, -0.6, -0.15][i] ?? 0; p.rotation.y = [-0.08, 0.1, -0.06, 0.0][i] ?? 0; } });
    if (wr) { A.g.position.x = MEET_X - 0.4; B.g.position.x = MEET_X + 0.2; }
    // fumaça: cada baforada nasce na chaminé no seu tempo e fica no mundo (o trem anda e deixa o rastro)
    let pi = 0, si = 0;
    const frozen = wr ? 35.5 : t;   // nos destroços a fumaça para (a foto)
    const trainX = [xT1, xT2, xT3], dir = [1, -1, -1], live = [t < 44.0, t > 18 && t < 44.0, t > 45.0];
    for (let k = 0; k < 3; k++) { if (!live[k]) continue; const em = this.emits[k], life = 3.6;
      for (const te of em) { const age = frozen - te; if (age < 0 || age > life) continue; if (pi >= this.puffs.length) break;
        const xs = trainX[k](te) + dir[k] * this.trains[k].stack.x, u = age / life, sp = speed(trainX[k], te);
        const m = this.puffs[pi++]; m.visible = true; const sz = 1.0 + 4.4 * Math.sqrt(u) * (1 + sp * 0.025);
        m.position.set(xs - 0.8 * age - dir[k] * sp * 0.06 * age, this.trains[k].stack.y + 0.35 + 1.5 * age ** 0.7, 0.25 * Math.sin(te * 7) + 0.8 * age);   // o vento leva a fumaça para o norte (a câmera fica ao sul)
        m.quaternion.copy(cam.quaternion); m.rotateZ(te * 3.1); m.scale.setScalar(sz);
        { const mm = m.material as THREE.MeshBasicMaterial; mm.map = this.puffMat[Math.floor(te * 17) % 2].map; const dc = m.position.distanceTo(cam.position) - sz * 0.5;
          mm.opacity = Math.min(1, 1.15 * (1 - u) ** 1.2) * c01(age / 0.08) * c01((dc - 0.5) / 5); }   // some perto da lente (a câmera passa pela fumaça sem ficar branca)
        if (age < 0.35 && si < this.sparks.length && Math.floor(te * 13) % 3 === 0 && !wr) { const s = this.sparks[si++]; s.visible = true; s.position.set(xs + (Math.sin(te * 9) * 0.3), this.trains[k].stack.y + 0.3 + age * 3, Math.cos(te * 5) * 0.3); s.quaternion.copy(cam.quaternion); s.scale.setScalar(0.12 * (1 - age / 0.35)); } }
      // vapor das válvulas dos cilindros na partida
      const start = k === 0 ? 15.2 : k === 2 ? 57.8 : -9;
      if (t > start && t < start + 2.4) for (let j = 0; j < 8 && pi < this.puffs.length; j++) { const age = ((t - start) * 3 + j / 8) % 1, c = this.trains[k].cocks[j % 2];
        const m = this.puffs[pi++]; m.visible = true; (m.material as THREE.MeshBasicMaterial).opacity = 0.85 * (1 - age); m.position.set(trainX[k](t) + dir[k] * c.x - dir[k] * 0.3 - 0.4 * age, 0.55 + 0.5 * age, c.z * (1.2 + 1.6 * age)); m.quaternion.copy(cam.quaternion); m.scale.setScalar(0.4 + 1.4 * age); }
    }
    // nos destroços: nuvens de vapor paradas em cima das duas locomotivas
    if (wr) for (let j = 0; j < 12 && pi < this.puffs.length; j++) { const m = this.puffs[pi++]; m.visible = true; (m.material as THREE.MeshBasicMaterial).opacity = 0.8; m.position.set(MEET_X - 2.5 + (j % 6) * 1.1, 2.6 + Math.floor(j / 6) * 1.6 + 0.3 * Math.sin(j * 3), -0.3 + 0.5 * Math.cos(j * 2)); m.quaternion.copy(cam.quaternion); m.rotateZ(j); m.scale.setScalar(2.2 + (j % 3) * 0.8); }
    for (; pi < this.puffs.length; pi++) this.puffs[pi].visible = false;
    for (; si < this.sparks.length; si++) this.sparks[si].visible = false;
    // relógios: ponteiro dos minutos e das horas (o relógio gira no sentido horário visto da frente)
    for (const c of this.clocks) { const mn = c.f(t), a = (mn / 60) * Math.PI * 2, ah = ((mn / 60 + 12) / 12) * Math.PI * 2; c.mm.rotation.z = -a; c.hm.rotation.z = -ah; }
    // o sino da estação C nos dois meios-dias
    this.bell.rotation.x = 0.5 * bellAt(t);
    // o relógio de bolso
    const W = watchPose(t); this.watch.visible = W.visible; this.chain.visible = W.visible && !W.flat; this.chainFlat.visible = W.visible && W.flat;
    if (W.visible) { const [x, y, z] = W.pos; this.watch.position.set(x, y, z);
      if (W.flat) { this.watch.rotation.set(Math.PI / 2, 0, 0.6); this.chainFlat.position.set(x, y - 0.005, z); }
      else { const yaw = Math.atan2(cam.position.x - x, cam.position.z - z) + Math.PI; this.watch.rotation.set(0, yaw, W.swing);
        if (W.hang) { const top = V(x, y + 0.033, z).applyAxisAngle(V(0, 0, 1), 0); const h = V(...W.hang); const g = new THREE.TubeGeometry(new THREE.LineCurve3(top, h), 1, 0.0011, 5); this.chain.geometry.dispose(); this.chain.geometry = g; } }
      const mn = watchMin(t); this.wMin.rotation.z = (mn / 60) * Math.PI * 2; this.wHour.rotation.z = ((mn / 60 + 12) / 12) * Math.PI * 2; this.wSec.rotation.z = Math.floor(t) * (Math.PI / 30); }   // mostrador na face -z: horário visto da frente
    // relógios do povo (1883)
    this.small.forEach((s, k) => { const p = povoWatch(k); s.position.set(...p); s.rotation.set(0, Math.atan2(cam.position.x - p[0], cam.position.z - p[2]) + Math.PI, 0); s.visible = y83 && t < 60; });
    // o mato crescendo em volta do relógio
    this.grow.forEach((m, i) => { const u = c01((t - 44.2 - i * 0.08) / 1.8); m.scale.setScalar(0.01 + u * (0.7 + (i % 3) * 0.25)); m.visible = t > 44.1 && t < 47.5; m.rotation.set(0, i * 1.3, 0); });
    // folhas: verão (1853) -> outono (novembro de 1883)
    const a = autumnAt(t), fall = ["#ffb040", "#ff8a30", "#ffd050"];
    this.leaf.forEach((m, i) => m.color.set("#ffffff").lerpHSL(new THREE.Color(fall[i]).multiplyScalar(1.9), a));
    void POVO_AT; void sepiaAt;
  }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, tod = tod24(t), L = lightAt(tod), K = lookAt(tod), lname = todName(tod);
    const c = camAt(1, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.012; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const sunDir = this.sunDir(tod, t);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.6 + 4, 6, 70);
    this.sun.position.copy(focus).addScaledVector(sunDir, 200); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 420; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar * 1.8;
    scene.fog = this.fog; scene.background = null;
    this.sunDisc.visible = tod < 0.6;   // o sol do meio-dia, lá no alto ("Noon was whenever the sun was highest")
    if (this.sunDisc.visible) { this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900); this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.6))); }
    for (let i = 0; i < this.clouds.length; i++) {
      const m = this.clouds[i]; m.position.copy(m.userData.base as THREE.Vector3).add(this.v.set(-1.2 * t, 0, -0.5 * t));
      m.lookAt(cam.position.x, m.position.y, cam.position.z); (m.material as THREE.MeshBasicMaterial).map = this.cloudMaps[lname][i % 4];
    }
    this.props(t, cam);
    // ---- elenco ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(lname, camInfo);
    const st: Stage = { places: [], fx: [] };
    ep24(camInfo, t, st);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const tint = lname === "golden" ? "#ffcf9e" : "#ffffff";
    CLOUD.uCamWorld.value.copy(cam.matrixWorld);
    CLOUD.uCloud.value.set(0.3, 1.2 * t, 0.5 * t, 0.035);
    let ai = 0; const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++); const [w, h, kk] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, h, kk, p.draw); a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2);
      if (a.mat.emissiveMap) a.mat.emissive.set(tint);
      a.mesh.castShadow = L.actorShadow; used.push(a);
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
    void E;
    return focus;
  }
}
const speed = (x: (t: number) => number, t: number) => Math.abs(x(t + 0.02) - x(t - 0.02)) / 0.04;
