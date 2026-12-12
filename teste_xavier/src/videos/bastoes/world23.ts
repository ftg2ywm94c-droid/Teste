// Vídeo 23 "O graveto que ninguém conseguia falsificar": um mundo só, posado pelo tempo do vídeo (f23.ts).
// Moinho fora do muro -> portão de Londres -> salão do Tesouro (mesa xadrez, prateleiras de bastões) -> rampa ->
// porão das fornalhas -> chaminé e duto embaixo do piso -> Câmara dos Lordes -> telhado -> o palácio em chamas no Tâmisa.
// O bastão é 3D (duas metades com a rachadura em zigue-zague, cortes de verdade nas duas); as mãos desenhadas dos
// personagens vão até as pontas dele (cast23 calcula o ponto com o raio da câmera).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { Batch, boxGeo, V, lam, house, Kit, quad } from "./build";
import { rep, ctex, cloudHD, rng, planksHD, stoneHD, brick, roofHD } from "./paint";
import { LOOK, lightAt, lookAt, todName } from "./lights";
import { TONE, CHAR, CLOUD, untone, twoTone } from "./shade";
import { NOINK } from "./ink";
import { grassHD2, dirtHD2, groundVary, tufts, tuftMat } from "./terrain";
import { ashlarHD, brickHD2, flagHD, clothHD, velvetHD, giltHD, tapestryHD, plankFloorHD, wallVary, leafHD } from "./decor";
import { beamHD } from "./paint";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep23, stickPose } from "./cast23";
import { FPS, camAt } from "./story";
import { tod23, TRAVEL23, MILL, ROAD_Z, WALL_X, HALL, TABLE, LORDS, CELLAR_Y, FURN, DUCT, GRATE, RIVER, FLOAT, autumnAt, agesAt,
  cartAt, shovelAt, fireAt, coinsAt, notchesAt, splitAt, FAKE_ON, E } from "./f23";

export const loadKit = async (): Promise<Kit> => ({});

const cyl = (r0: number, r1: number, h: number, n = 24, open = false) => new THREE.CylinderGeometry(r1, r0, h, n, 1, open).translate(0, h / 2, 0);
const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
const rbox = (w: number, h: number, d: number, r: number) => new RoundedBoxGeometry(w, h, d, 3, r);
const c01 = (x: number) => Math.max(0, Math.min(1, x));
const discTex = () => ctex("sunDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 58, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});

// ---------------- texturas novas ----------------
/** o pano xadrez da mesa do Tesouro (o "exchequer"): verde com quadrados */
const chequerTex = () => ctex("cheq23", 1024, 1024, (g, r) => {
  g.fillStyle = "#2f5a3a"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) if ((i + j) % 2) { g.fillStyle = "#3a6c46"; g.fillRect(i * 128, j * 128, 128, 128); }
  g.strokeStyle = "rgba(230,215,160,0.55)"; g.lineWidth = 5; for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i * 128); g.lineTo(1024, i * 128); g.stroke(); }
  for (let i = 0; i < 4000; i++) { g.fillStyle = i % 2 ? "rgba(20,40,25,.25)" : "rgba(90,130,95,.2)"; g.fillRect(r() * 1024, r() * 1024, 2, 2); }
});
/** madeira de bastão (avelã/aveleira clara, com veio comprido) */
const stickTex = () => ctex("stick23", 1024, 128, (g, r) => {
  g.fillStyle = "#c79a62"; g.fillRect(0, 0, 1024, 128);
  for (let i = 0; i < 70; i++) { const y = r() * 128, a = 0.18 + r() * 0.25; g.strokeStyle = i % 3 ? `rgba(120,78,40,${a})` : `rgba(240,210,160,${a})`; g.lineWidth = 1 + r() * 2.5;
    g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + 3 * Math.sin(x * 0.01 + i)); g.stroke(); }
  for (let i = 0; i < 4; i++) { const x = 100 + r() * 820, y = 30 + r() * 68; g.fillStyle = "rgba(110,70,35,.45)"; g.beginPath(); g.ellipse(x, y, 10, 5, 0, 0, 7); g.fill(); }
});
/** casca escura do bastão (as pontas e as costas) */
const barkTex = () => ctex("bark23", 256, 256, (g, r) => { g.fillStyle = "#7a5634"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 300; i++) { g.fillStyle = i % 2 ? "rgba(60,40,22,.4)" : "rgba(160,120,80,.3)"; g.fillRect(r() * 256, r() * 256, 1 + r() * 8, 1 + r() * 2); } });
/** janela gótica (de dia: vidro azul-acinzentado; de noite o fogo acende por trás via emissivo) */
const gothicTex = (lit: boolean) => ctex(lit ? "goth23L" : "goth23", 256, 512, (g) => {
  g.fillStyle = lit ? "#ffb05a" : "#4d5a78"; g.fillRect(0, 0, 256, 512);
  g.strokeStyle = lit ? "#7a2e10" : "#2a2f3e"; g.lineWidth = 10;
  g.beginPath(); g.moveTo(20, 512); g.lineTo(20, 170); g.quadraticCurveTo(20, 30, 128, 14); g.quadraticCurveTo(236, 30, 236, 170); g.lineTo(236, 512); g.stroke();
  for (const x of [85, 171]) { g.beginPath(); g.moveTo(x, 512); g.lineTo(x, 130); g.stroke(); }
  for (let y = 200; y < 512; y += 78) { g.beginPath(); g.moveTo(20, y); g.lineTo(236, y); g.stroke(); }
});
const waterTex = () => ctex("water23", 512, 512, (g, r) => {
  g.fillStyle = "#1f4f6e"; g.fillRect(0, 0, 512, 512); g.lineCap = "round";
  for (let i = 0; i < 120; i++) { const x = r() * 512, y = r() * 512, l = 30 + r() * 80; g.strokeStyle = ["rgba(120,180,210,.45)", "rgba(190,225,240,.4)"][i % 2]; g.lineWidth = 3 + r() * 3;
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 6, x + l, y); g.stroke(); }
});
/** chama: gota em camadas (branco-amarelo no meio, laranja, vermelho na borda); o shader soma (aditivo) */
const flameTex = (k: number) => ctex("flame23_" + k, 128, 256, (g, r) => {
  g.clearRect(0, 0, 128, 256);
  const lay = (s: number, col: string) => { g.fillStyle = col; g.beginPath(); g.moveTo(64, 250); g.bezierCurveTo(64 - 58 * s, 230, 64 - 50 * s, 120 + 30 * (1 - s), 64 + (r() - 0.5) * 30 * s, 250 - 236 * s);
    g.bezierCurveTo(64 + 50 * s, 120 + 30 * (1 - s), 64 + 58 * s, 230, 64, 250); g.fill(); };
  lay(1, "rgba(200,40,10,0.55)"); lay(0.78, "rgba(255,110,20,0.75)"); lay(0.52, "rgba(255,190,60,0.9)"); lay(0.28, "rgba(255,245,190,1)");
});
/** reflexo na água: faixa suave quebrada por ondinhas (vista de longe vira um risco vertical de luz) */
const reflTex = (k: number) => ctex("refl23_" + k, 128, 512, (g, r) => { g.clearRect(0, 0, 128, 512);
  for (let y = 0; y < 512; y += 10 + r() * 10) { const w = (30 + r() * 50) * (1 - Math.abs(y - 256) / 300), a = 0.25 + 0.5 * r() * (1 - Math.abs(y - 256) / 300);
    const gr = g.createLinearGradient(64 - w, 0, 64 + w, 0); gr.addColorStop(0, "rgba(255,140,40,0)"); gr.addColorStop(0.5, `rgba(255,170,70,${a})`); gr.addColorStop(1, "rgba(255,140,40,0)");
    g.fillStyle = gr; g.fillRect(64 - w + (r() - 0.5) * 16, y, 2 * w, 4 + r() * 4); } });
const smokeTex = () => ctex("smoke23", 256, 256, (g, r) => { g.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 9; i++) { const x = 70 + r() * 116, y = 70 + r() * 116, rr = 40 + r() * 50, gr = g.createRadialGradient(x, y, 0, x, y, rr);
    gr.addColorStop(0, "rgba(40,36,44,0.55)"); gr.addColorStop(1, "rgba(40,36,44,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); } });
const webTex = () => ctex("web23", 256, 256, (g) => { g.clearRect(0, 0, 256, 256); g.strokeStyle = "rgba(235,235,240,0.75)"; g.lineWidth = 2;
  for (let k = 0; k < 9; k++) { const a = (k / 8) * Math.PI / 2; g.beginPath(); g.moveTo(0, 0); g.lineTo(256 * Math.cos(a), 256 * Math.sin(a)); g.stroke(); }
  for (let rr = 30; rr < 250; rr += 34) { g.beginPath(); for (let k = 0; k <= 8; k++) { const a = (k / 8) * Math.PI / 2, x = rr * Math.cos(a), y = rr * Math.sin(a); if (k) g.quadraticCurveTo(x * 0.92, y * 0.92, x, y); else g.moveTo(x, y); } g.stroke(); } });

// ---------------- o bastão ----------------
export const ST = { L: 0.62, H: 0.06, D: 0.05 };
/** a rachadura (altura y em função de x, metros): zigue-zague torto, igual nas duas metades */
const crackY = (() => { const r = rng(1290), n = 26, pts = Array.from({ length: n + 1 }, (_, i) => (i % 2 ? 1 : -1) * (0.003 + 0.006 * r()) + 0.002 * (r() - 0.5));
  return (x: number) => { const u = c01((x + ST.L / 2) / ST.L) * n, i = Math.min(n - 1, Math.floor(u)), f = u - i; return pts[i] * (1 - f) + pts[i + 1] * f; }; })();
/** uma metade (top = a do rei/cobrador; bottom = a da moleira) como prisma ao longo de x com a face da racha */
const halfGeo = (top: boolean) => {
  const N = 52, { L, H, D } = ST, pos: number[] = [], uv: number[] = [];
  const P = (x: number, y: number, z: number, u: number, v: number) => { pos.push(x, y, z); uv.push(u, v); };
  const quadP = (a: number[], b: number[], c: number[], d: number[]) => { for (const q of [a, b, c, a, c, d]) P(q[0], q[1], q[2], q[3], q[4]); };
  for (let i = 0; i < N; i++) {
    const x0 = -L / 2 + (L * i) / N, x1 = -L / 2 + (L * (i + 1)) / N, u0 = i / N, u1 = (i + 1) / N;
    const c0 = crackY(x0), c1 = crackY(x1), yo = top ? H / 2 : -H / 2;   // a face de fora (topo ou fundo)
    const ya0 = top ? c0 : yo, yb0 = top ? yo : c0, ya1 = top ? c1 : yo, yb1 = top ? yo : c1;
    const va0 = (ya0 + H / 2) / H, vb0 = (yb0 + H / 2) / H, va1 = (ya1 + H / 2) / H, vb1 = (yb1 + H / 2) / H;
    quadP([x0, ya0, -D / 2, u0, va0], [x1, ya1, -D / 2, u1, va1], [x1, yb1, -D / 2, u1, vb1], [x0, yb0, -D / 2, u0, vb0]);   // frente (-z)
    quadP([x1, ya1, D / 2, u1, va1], [x0, ya0, D / 2, u0, va0], [x0, yb0, D / 2, u0, vb0], [x1, yb1, D / 2, u1, vb1]);       // costas
    if (top) { quadP([x0, yo, -D / 2, u0, 0], [x1, yo, -D / 2, u1, 0], [x1, yo, D / 2, u1, 1], [x0, yo, D / 2, u0, 1]);        // topo
      quadP([x1, c1, -D / 2, u1, 0.3], [x0, c0, -D / 2, u0, 0.3], [x0, c0, D / 2, u0, 0.7], [x1, c1, D / 2, u1, 0.7]); }       // a racha (para baixo)
    else { quadP([x1, yo, -D / 2, u1, 0], [x0, yo, -D / 2, u0, 0], [x0, yo, D / 2, u0, 1], [x1, yo, D / 2, u1, 1]);
      quadP([x0, c0, -D / 2, u0, 0.3], [x1, c1, -D / 2, u1, 0.3], [x1, c1, D / 2, u1, 0.7], [x0, c0, D / 2, u0, 0.7]); }
  }
  for (const xe of [-L / 2, L / 2]) { const c = crackY(xe), ya = top ? c : -H / 2, yb = top ? H / 2 : c, s = xe < 0 ? -1 : 1;
    const a = [xe, ya, -D / 2, 0, 0], b = [xe, yb, -D / 2, 0, 1], cc = [xe, yb, D / 2, 1, 1], d = [xe, ya, D / 2, 1, 0];
    if (s > 0) quadP(a, d, cc, b); else quadP(a, b, cc, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals(); return g;
};
/** posição x dos cortes: 10 de verdade + 3 falsos (os falsos entram entre os de verdade, na metade de cima) */
export const NOTCH_X = Array.from({ length: 10 }, (_, i) => -0.25 + i * 0.04);
export const FAKE_X = [0.16, 0.2, 0.24];
/** um corte em V na frente (e um sulco no topo/fundo), da face de fora até a racha */
const notchGeo = (x: number, top: boolean) => {
  const y0 = top ? ST.H / 2 + 0.0005 : -ST.H / 2 - 0.0005, yc = crackY(x), w = 0.0065, zf = -ST.D / 2 - 0.0008;
  const g = new THREE.BufferGeometry(), p: number[] = [];
  const yA = top ? yc : y0, yB = top ? y0 : yc;
  p.push(x - w, yB, zf, x + w, yB, zf, x, yA, zf);                              // o V na frente
  const ys = top ? ST.H / 2 + 0.0008 : -ST.H / 2 - 0.0008;
  p.push(x - w, ys, -ST.D / 2, x + w, ys, -ST.D / 2, x + w * 0.6, ys, ST.D / 2, x - w, ys, -ST.D / 2, x + w * 0.6, ys, ST.D / 2, x - w * 0.6, ys, ST.D / 2);
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g;
};

type Flame = { m: THREE.Mesh; k: number };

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
  // objetos que se mexem
  private stick = new THREE.Group(); private topH = new THREE.Group(); private botH = new THREE.Group();
  private notchT: THREE.Mesh[] = []; private notchB: THREE.Mesh[] = []; private fakeT: THREE.Mesh[] = [];
  private crackLine!: THREE.Mesh; private knife = new THREE.Group(); private whole = new THREE.Group();
  private coins: THREE.Mesh[] = [];
  private carts: THREE.Group[] = [];
  private shovel = new THREE.Group(); private shovelLoad!: THREE.Mesh;
  private wheel = new THREE.Group();
  private bundles!: THREE.InstancedMesh; private bundleN = 0;
  private leaf: THREE.MeshLambertMaterial[] = [];
  private flames: Flame[] = []; private flameMat: THREE.MeshBasicMaterial[] = [];
  private smokes: THREE.Mesh[] = [];
  private fireL: THREE.PointLight[] = []; private ductL!: THREE.PointLight; private furnL: THREE.PointLight[] = [];
  private candleL: THREE.PointLight[] = []; private candles: THREE.Mesh[] = []; private lanternL: THREE.PointLight[] = [];
  private bulbOn = new THREE.MeshBasicMaterial({ color: new THREE.Color(5.0, 3.4, 1.6), fog: true });
  private bulbOff = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.25, 0.2, 0.14), fog: true });
  private winDay!: THREE.Material; private winLit!: THREE.MeshBasicMaterial; private winMeshes: THREE.Mesh[] = [];
  private webs: THREE.Mesh[] = []; private torches: [number, number, number][] = [];
  private floatStick = new THREE.Group(); private ember!: THREE.MeshBasicMaterial; private refl: THREE.Mesh[] = [];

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
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(6.0, 4.4, 2.4), fog: false, depthWrite: false }));
    this.sunDisc.frustumCulled = false; this.sunDisc.layers.set(NOINK); R.add(this.sunDisc);
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);
    this.cloudMaps = { day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)), golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)), night: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.night.cloud)) };
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + 0.3, d = 600 + (i % 3) * 70;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 150 + (i % 4) * 35; m.position.set(Math.cos(a) * d, 100 + (i % 4) * 40, Math.sin(a) * d); m.scale.set(w, w / 2, 1); m.userData.base = m.position.clone();
      m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }

    // ---- materiais ----
    const [gc, gb] = grassHD2(), [dc, db] = dirtHD2();
    M.grass = groundVary(lam("grassHD2", () => ({ map: gc, bumpMap: gb, bumpScale: 1.4, color: "#ece6cc" })), 0.14, 0.09);
    M.dirt = groundVary(lam("dirtHD2", () => ({ map: dc, bumpMap: db, bumpScale: 1.8 })), 0.08, 0.0);
    // cenário HD (pedido do usuário): pedra em blocos, tijolo com fuligem, lajes, tábua, todos com relevo
    const tx2 = (p: [THREE.Texture, THREE.Texture]) => ({ map: p[0], bumpMap: p[1] });
    M.stone = wallVary(lam("ashlar23", () => ({ ...tx2(ashlarHD()), bumpScale: 2.2 })), 0, 0.22, 0.1);
    M.stoneDk = wallVary(lam("ashlar23d", () => ({ ...tx2(ashlarHD("ashlar23d", ["#a99a82", "#9f8f77", "#b2a38a", "#958670"], "#6e604f")), bumpScale: 2.2 })), -1.2, 0.3, 0.12);
    M.brick = wallVary(lam("brick23d", () => ({ ...tx2(brickHD2(true)), bumpScale: 2.4 })), -3.6, 0.25, 0.12);
    M.floor = groundVary(lam("flag23", () => ({ ...tx2(flagHD()), bumpScale: 1.8 })), 0.08, 0.0);
    M.wood = lam("planks23", () => ({ map: planksHD() }));
    M.woodDk = lam("woodDk23", () => ({ map: planksHD(), color: "#8a6a50" }));
    M.beam = lam("beam23", () => ({ map: beamHD(), color: "#a88262" }));
    M.plankF = lam("plankF23", () => ({ ...tx2(plankFloorHD()), bumpScale: 1.2 }));
    M.velvet = lam("velvet23", () => ({ ...tx2(velvetHD()), bumpScale: 2.5 }));
    M.giltM = twoTone(new THREE.MeshPhongMaterial({ ...tx2(giltHD()), bumpScale: 2, specular: "#fff0b0", shininess: 50 }));
    M.tap = [0, 1, 2].map((k) => lam("tap23_" + k, () => ({ ...tx2(tapestryHD(k)), bumpScale: 1, side: THREE.DoubleSide }))) as unknown as THREE.Material;
    M.roof = lam("roof23", () => ({ map: rep(roofHD("#8a5a44", true), 1, 1), side: THREE.DoubleSide }));   // v23c: as águas do telhado eram de uma face só e sumiam vistas de cima (o final parecia transparente)
    M.cheq = lam("cloth23", () => ({ ...tx2(clothHD()), bumpScale: 1.5 }));
    M.red = M.velvet; M.gold = M.giltM;
    M.iron = lam("iron23", () => ({ color: "#3a3a40" }));
    M.water = lam("water23", () => ({ map: rep(waterTex(), 1, 1), color: "#ffffff" }));
    M.mud = lam("mud23", () => ({ color: "#6f5a42" }));
    M.bark = lam("bark", () => ({ color: "#8a5a3c" }));
    this.leaf = [0, 1, 2].map((i) => { const [m, bm] = leafHD(i); return lam("leaf23_" + i, () => ({ map: m, bumpMap: bm, bumpScale: 3, color: "#ffffff" })) as THREE.MeshLambertMaterial; });
    M.stick = lam("stick23", () => ({ map: stickTex() })); M.stickBark = lam("stickBark23", () => ({ map: barkTex() }));
    M.notch = lam("notch23", () => ({ color: "#4a2c16", side: THREE.DoubleSide }));
    M.notchNew = lam("notchNew23", () => ({ color: "#f0d9a8", side: THREE.DoubleSide }));   // os 3 falsos: madeira recém-cortada, mais clara
    M.coin = twoTone(new THREE.MeshPhongMaterial({ color: "#e5b93e", specular: "#fff0b0", shininess: 60 }));
    M.blade = twoTone(new THREE.MeshPhongMaterial({ color: "#b8bec6", specular: "#ffffff", shininess: 80 }));
    M.hay = lam("hay23", () => ({ color: "#d9b867" }));
    this.winDay = lam("goth23", () => ({ map: gothicTex(false) }));
    this.winLit = new THREE.MeshBasicMaterial({ map: gothicTex(true), color: new THREE.Color(1, 1, 1), fog: true });
    this.ember = new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 0.9, 0.2), fog: true });

    const b = new Batch();
    const ground = (x0: number, x1: number, z0: number, z1: number, mat: THREE.Material, y = 0, tile = 4) =>
      b.add(quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), (x1 - x0) / tile, (z1 - z0) / tile), mat);
    /** parede ao longo de z (x fixo) com vãos [za, zb, ya, yb]; espessura th para dentro (+x) */
    const wallX = (x: number, z0: number, z1: number, y0: number, y1: number, holes: number[][], mat: THREE.Material, th = 0.4, tile = 2) => {
      const zs = [...new Set([z0, z1, ...holes.flatMap((h) => [h[0], h[1]])])].filter((z) => z >= z0 && z <= z1).sort((a, c) => a - c);
      for (let i = 0; i < zs.length - 1; i++) { const za = zs[i], zb = zs[i + 1], mid = (za + zb) / 2;
        const hs = holes.filter((h) => mid > h[0] && mid < h[1]).sort((a, c) => a[2] - c[2]); let y = y0;
        for (const h of hs) { if (h[2] > y) b.add(boxGeo(V(x, y, za), V(x + th, h[2], zb), tile), mat); y = Math.max(y, h[3]); }
        if (y < y1) b.add(boxGeo(V(x, y, za), V(x + th, y1, zb), tile), mat); }
    };
    /** parede ao longo de x (z fixo) com vãos [xa, xb, ya, yb] */
    const wallZ = (z: number, x0: number, x1: number, y0: number, y1: number, holes: number[][], mat: THREE.Material, th = 0.4, tile = 2) => {
      const xs = [...new Set([x0, x1, ...holes.flatMap((h) => [h[0], h[1]])])].filter((x) => x >= x0 && x <= x1).sort((a, c) => a - c);
      for (let i = 0; i < xs.length - 1; i++) { const xa = xs[i], xb = xs[i + 1], mid = (xa + xb) / 2;
        const hs = holes.filter((h) => mid > h[0] && mid < h[1]).sort((a, c) => a[2] - c[2]); let y = y0;
        for (const h of hs) { if (h[2] > y) b.add(boxGeo(V(xa, y, z), V(xb, h[2], z + th), tile), mat); y = Math.max(y, h[3]); }
        if (y < y1) b.add(boxGeo(V(xa, y, z), V(xb, y1, z + th), tile), mat); }
    };
    const win = (x: number, y: number, z: number, w: number, h: number, ry: number) => {   // vidro gótico (troca para aceso no incêndio)
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h).rotateY(ry), this.winDay); m.position.set(x, y, z); R.add(m); this.winMeshes.push(m); };

    // ---- chão: campo, estrada de terra até o portão, o rio ao sul ----
    ground(-120, WALL_X, -6, 120, M.grass); ground(WALL_X, 160, 7, 120, M.grass); ground(34, 160, -6, 7, M.grass);
    ground(WALL_X + 1.5, HALL.x0, -6, 7, M.floor, 0.005, 2.5);
    b.add(quad(V(-80, 0.02, ROAD_Z + 1.4), V(WALL_X + 1.6, 0.02, ROAD_Z + 1.4), V(WALL_X + 1.6, 0.02, ROAD_Z - 1.4), V(-80, 0.02, ROAD_Z - 1.4), (WALL_X + 81.6) / 4, 1), M.dirt);
    // margem de pedra e o Tâmisa (o palácio fica na beira)
    b.add(boxGeo(V(-120, -1.2, RIVER.z0 + 0.2), V(160, 0, RIVER.z0 + 2)), M.stoneDk);
    ground(-120, 160, RIVER.z0 + 2, -6, M.floor, 0, 3);   // cais de pedra em frente ao palácio
    ground(-300, 400, RIVER.z1, RIVER.z0 + 0.4, M.water, -0.4, 16);

    // ---- o moinho (fachada de madeira e reboco, porta para a estrada), a roda d'água e o riacho ----
    house(b, (MILL.x0 + MILL.x1) / 2, (MILL.z0 + MILL.z1) / 2, Math.PI, MILL.x1 - MILL.x0, MILL.z1 - MILL.z0, MILL.h, 3);   // moinho em enxaimel (madeira aparente)
    { const { x0, x1, z0, z1, h } = MILL, zf = z0 - 0.04, bw = 0.16;   // vigas do enxaimel por cima da fachada (relevo de verdade)
      const beamF = (ax: number, ay: number, bx: number, by: number) => { const L = Math.hypot(bx - ax, by - ay), g = new THREE.BoxGeometry(L, bw, 0.08);
        b.add(g, M.beam, new THREE.Matrix4().makeRotationZ(Math.atan2(by - ay, bx - ax)).setPosition((ax + bx) / 2, (ay + by) / 2, zf)); };
      beamF(x0, 0.12, x1, 0.12); beamF(x0, h / 2, x1, h / 2); beamF(x0, h - 0.1, x1, h - 0.1);
      for (const x of [x0 + 0.08, x0 + 1.6, -2.6, -0.1, x1 - 0.08]) beamF(x, 0, x, h);
      beamF(x0 + 0.08, h / 2, x0 + 1.6, h - 0.1); beamF(x1 - 0.08, h / 2, x1 - 1.5, h - 0.1); beamF(x0 + 0.08, 0.12, x0 + 1.6, h / 2); beamF(x1 - 0.08, 0.12, -0.1 + 0.05, h / 2);
      for (const xs of [x0 - 0.04, x1 + 0.04]) for (const y of [0.12, h / 2, h - 0.1]) b.add(boxGeo(V(xs - 0.04, y - bw / 2, z0), V(xs + 0.04, y + bw / 2, z1)), M.beam);
    }
    // placa pintada na parede do moinho, ao lado da porta: um convite discreto para se inscrever (faz parte do cenário, fica no fundo desfocado)
    { const SX = -0.88, SY = 1.6, SZ = MILL.z0 - 0.09, sw = 0.42, sh = 0.216;
      const signTex = ctex("placa_inscreva23", 1024, 528, (g, r) => {
        const W = 1024, H = 528;
        g.fillStyle = "#6e4a2c"; g.fillRect(0, 0, W, H);
        for (let i = 0; i < 5; i++) { g.fillStyle = i % 2 ? "#74502f" : "#68452a"; g.fillRect(0, (H / 5) * i, W, H / 5 - 3); g.fillStyle = "#3e2716"; g.fillRect(0, (H / 5) * (i + 1) - 3, W, 3); }
        for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(40,24,12,${0.08 + r() * 0.12})`; g.lineWidth = 1 + r() * 2; const y = r() * H; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(W * 0.3, y + (r() - 0.5) * 14, W * 0.7, y + (r() - 0.5) * 14, W, y + (r() - 0.5) * 10); g.stroke(); }
        g.strokeStyle = "#2e1c0f"; g.lineWidth = 26; g.strokeRect(13, 13, W - 26, H - 26);
        // sino pintado
        const bx = 205, by = 262; g.fillStyle = "#e9b913";
        g.beginPath(); g.moveTo(bx - 70, by + 62); g.quadraticCurveTo(bx - 58, by + 40, bx - 56, by - 10); g.arc(bx, by - 10, 56, Math.PI, 0); g.quadraticCurveTo(bx + 58, by + 40, bx + 70, by + 62); g.closePath(); g.fill();
        g.beginPath(); g.arc(bx, by + 80, 20, 0, Math.PI * 2); g.fill(); g.beginPath(); g.arc(bx, by - 74, 13, 0, Math.PI * 2); g.fill();
        g.font = "bold 92px Poppins, sans-serif"; g.textAlign = "left"; g.textBaseline = "middle";
        g.fillStyle = "rgba(30,16,6,0.55)"; g.fillText("INSCREVA-SE", 318, H / 2 + 6);
        g.fillStyle = "#e9b913"; g.fillText("INSCREVA-SE", 312, H / 2);
        // tinta gasta: arranhões claros por cima
        for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(110,74,44,${0.35 + r() * 0.4})`; g.fillRect(r() * W, r() * H, 6 + r() * 30, 2 + r() * 3); }
      });
      signTex.anisotropy = 8;
      const signM = lam("placa_inscreva23", () => ({ map: signTex }));
      b.add(boxGeo(V(SX - sw / 2 - 0.02, SY - sh / 2 - 0.02, SZ + 0.005), V(SX + sw / 2 + 0.02, SY + sh / 2 + 0.02, MILL.z0 - 0.04), 0, true), M.beam);
      b.add(quad(V(SX + sw / 2, SY - sh / 2, SZ), V(SX - sw / 2, SY - sh / 2, SZ), V(SX - sw / 2, SY + sh / 2, SZ), V(SX + sw / 2, SY + sh / 2, SZ)), signM);
      for (const dx of [-0.15, 0.15]) b.add(boxGeo(V(SX + dx - 0.01, SY + sh / 2 + 0.02, SZ + 0.01), V(SX + dx + 0.01, SY + sh / 2 + 0.1, SZ + 0.03)), M.iron);   // os dois ganchos
    }
    ground(MILL.x1 + 0.7, MILL.x1 + 2.7, MILL.z0 + 1, 60, M.water, -0.25, 3);
    for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; this.wheel.add(new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.08, 0.9).translate(0, 1.9, 0).rotateX(a), M.wood)); }
    this.wheel.add(new THREE.Mesh(new THREE.TorusGeometry(1.95, 0.06, 8, 40).rotateY(Math.PI / 2), M.beam), new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.6, 16).rotateZ(Math.PI / 2), M.beam));
    this.wheel.position.set(MILL.x1 + 1.7, 1.6, MILL.z0 + 3); this.wheel.rotation.order = "YXZ"; this.wheel.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); R.add(this.wheel);
    // sacos de farinha, uma mesinha e um banco na frente do moinho
    for (const [x, z] of [[0.6, 1.4], [1.05, 1.6], [0.8, 1.2]]) b.add(rbox(0.5, 0.65, 0.4, 0.15), M.hay, at(x, 0.32, z));
    b.add(boxGeo(V(-4.6, 0.42, 1.2), V(-3.2, 0.48, 1.6)), M.wood);
    for (const x of [-4.5, -3.3]) b.add(boxGeo(V(x, 0, 1.25), V(x + 0.08, 0.42, 1.55)), M.wood);

    // ---- o muro de Londres e o portão ----
    wallX(WALL_X, -12, 70, 0, 6, [[-1.6, 1.6, 0, 4]], M.stone, 1.5, 2);
    for (let z = -12; z < 70; z += 1.6) b.add(boxGeo(V(WALL_X, 6, z), V(WALL_X + 1.5, 6.7, z + 0.8)), M.stone);   // ameias
    b.add(boxGeo(V(WALL_X - 0.2, 4, -2.0), V(WALL_X + 1.7, 4.5, 2.0)), M.stoneDk);
    b.add(boxGeo(V(WALL_X, 0, -1.6), V(WALL_X + 1.5, 0.02, 1.6)), M.floor);

    // ---- o salão do Tesouro (porta oeste para o portão, rampa no chão a leste, janelas ao sul) ----
    { const { x0, x1, z0, z1, h } = HALL;
      wallX(x0, z0, z1, 0, h, [[-1.2, 1.2, 0, 3.2]], M.stone);
      wallX(x1, z0, z1, 0, h, [], M.stone);
      const winS: number[][] = [], winN: number[][] = [];
      for (let x = x0 + 1.6; x < x1 - 1; x += 3.0) { winS.push([x, x + 1.3, 2.4, 5.6]); winN.push([x, x + 1.3, 2.4, 5.6]); }
      wallZ(z0, x0, x1 + 0.4, 0, h, winS, M.stone); wallZ(z1 - 0.4, x0, x1 + 0.4, 0, h, [], M.stone);
      for (const w of winS) win((w[0] + w[1]) / 2, 4.0, z0 - 0.01, 1.3, 3.2, Math.PI);
      // piso de pedra com o buraco da rampa (x 13..19, z -1,3..1,3)
      ground(x0, x1, z0, -1.3, M.floor, 0.01, 3); ground(x0, x1, 1.3, z1, M.floor, 0.01, 3); ground(x0, 13, -1.3, 1.3, M.floor, 0.01, 3);
      // telhado em duas águas e as vigas
      const rh = 3.2, o = 0.5;
      b.add(quad(V(x0 - o, h, z0 - o), V(x1 + o, h, z0 - o), V(x1 + o, h + rh, 0), V(x0 - o, h + rh, 0), 4, 2), M.roof);
      b.add(quad(V(x1 + o, h, z1 + o), V(x0 - o, h, z1 + o), V(x0 - o, h + rh, 0), V(x1 + o, h + rh, 0), 4, 2), M.roof);
      for (const xx of [x0, x1]) { const g = new THREE.BufferGeometry().setFromPoints([V(xx, h, z0), V(xx, h, z1), V(xx, h + rh, 0)]); g.computeVertexNormals(); b.add(g, M.stone); }
      for (let x = x0 + 1.5; x < x1; x += 2.5) b.add(boxGeo(V(x, h - 0.4, z0), V(x + 0.3, h - 0.1, z1)), M.beam);
      // a mesa xadrez e os bancos
      const [tx, , tz] = TABLE;
      b.add(boxGeo(V(tx - 0.95, 0.74, tz - 0.55), V(tx + 0.95, 0.8, tz + 0.55), 2), M.cheq);
      b.add(boxGeo(V(tx - 1.0, 0.68, tz - 0.6), V(tx + 1.0, 0.74, tz + 0.6), 1), M.beam);                  // moldura da mesa
      for (const sz of [-1, 1]) b.add(boxGeo(V(tx - 0.95, 0.70, tz + sz * 0.555 - 0.006), V(tx + 0.95, 0.8, tz + sz * 0.555 + 0.006)), M.giltM);   // franja dourada
      // em cima: pergaminho enrolado, tinteiro com a pena, fichas de contar nas casas
      b.add(new THREE.CylinderGeometry(0.035, 0.035, 0.42, 16).rotateZ(Math.PI / 2), lam("parch23", () => ({ color: "#efe2c0" })), at(tx - 0.55, 0.835, tz - 0.3));
      b.add(boxGeo(V(tx - 0.8, 0.8, tz - 0.42), V(tx - 0.3, 0.802, tz - 0.08)), lam("parch23", () => ({ color: "#efe2c0" })));
      b.add(cyl(0.035, 0.03, 0.06, 16), M.iron, at(tx + 0.7, 0.8, tz - 0.3)); b.add(new THREE.CylinderGeometry(0.004, 0.006, 0.26, 6).rotateZ(-0.5), lam("quill23", () => ({ color: "#f4f1ea" })), at(tx + 0.76, 0.95, tz - 0.3));
      { const r = rng(91); for (let i = 0; i < 14; i++) b.add(cyl(0.022, 0.022, 0.008, 14), M.giltM, at(tx - 0.85 + Math.floor(r() * 7) * 0.25 + 0.125, 0.8, tz - 0.5 + Math.floor(r() * 4) * 0.25 + 0.125)); }
      for (const [lx, lz] of [[-0.85, -0.45], [0.8, -0.45], [-0.85, 0.4], [0.8, 0.4]]) b.add(boxGeo(V(tx + lx, 0, tz + lz), V(tx + lx + 0.08, 0.74, tz + lz + 0.08)), M.woodDk);
      b.add(boxGeo(V(tx - 1.1, 0.0, tz + 0.55), V(tx + 1.1, 0.06, tz + 0.75)), M.woodDk);
      // prateleiras nas paredes norte e oeste-sul (os bastões vão enchendo: "600 anos")
      for (const [sx0, sx1, sz] of [[7.6, 18.6, 5.15], [14.2, 18.6, -5.2]] as [number, number, number][]) {
        for (let y = 0.4; y < 6.0; y += 0.62) b.add(boxGeo(V(sx0, y, sz - 0.35), V(sx1, y + 0.05, sz + 0.35)), M.woodDk);
        for (let x = sx0; x <= sx1 + 0.01; x += 1.1) b.add(boxGeo(V(x, 0, sz - 0.35), V(x + 0.08, 6.1, sz + 0.35)), M.woodDk);
      }
      // tapeçarias na parede oeste (dos dois lados da porta) e tapete embaixo da mesa
      const taps = M.tap as unknown as THREE.Material[];
      for (const [zc, k] of [[-3.6, 0], [3.6, 1]] as [number, number][]) b.add(quad(V(x0 + 0.42, 1.0, zc + 0.85), V(x0 + 0.42, 1.0, zc - 0.85), V(x0 + 0.42, 3.55, zc - 0.85), V(x0 + 0.42, 3.55, zc + 0.85)), taps[k]);
      b.add(quad(V(tx - 1.6, 0.013, tz + 1.15), V(tx + 1.6, 0.013, tz + 1.15), V(tx + 1.6, 0.013, tz - 1.15), V(tx - 1.6, 0.013, tz - 1.15)), taps[2]);
      // tochas nas paredes (luz quente de fonte real)
      for (const [lx, lz] of [[x0 + 0.45, -1.75], [x0 + 0.45, 1.75], [12.0, z1 - 0.45], [16.0, z0 + 0.45]]) {
        b.add(boxGeo(V(lx - 0.04, 2.2, lz - 0.04), V(lx + 0.04, 2.62, lz + 0.04)), M.iron);
        const c = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), this.bulbOff); c.position.set(lx, 2.72, lz); c.layers.set(NOINK); R.add(c); this.candles.push(c);
        const l = new THREE.PointLight("#ff9a4a", 0, 9, 1.4); l.position.set(lx, 2.75, lz); R.add(l); this.candleL.push(l); this.torches.push([lx, 2.66, lz]); }
      // candelabro com velas (luz de fonte real dentro do salão)
      for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2, cx = tx + 0.9 * Math.cos(a), cz = tz + 0.9 * Math.sin(a);
        const c = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), this.bulbOff); c.position.set(cx, 4.12, cz); c.layers.set(NOINK); R.add(c); this.candles.push(c);
        b.add(cyl(0.035, 0.035, 0.16, 8), lam("wax23", () => ({ color: "#f3ead2" })), at(cx, 3.95, cz)); }
      b.add(new THREE.TorusGeometry(0.9, 0.04, 8, 40).rotateX(Math.PI / 2), M.iron, at(tx, 3.95, tz));
      b.add(cyl(0.02, 0.02, h - 3.95, 6), M.iron, at(tx, 3.95, tz));
      for (const [lx, lz] of [[tx, tz], [15.5, 3.5], [15.5, -3.5]]) { const l = new THREE.PointLight("#ffc27a", 0, 13, 1.3); l.position.set(lx, 3.9, lz); R.add(l); this.candleL.push(l); }
      // rampa para o porão (x 13 -> 19, de 0 a CELLAR_Y)
      const rz = 1.3, n = 12;
      for (let i = 0; i < n; i++) { const xa = 13 + (6 * i) / n, xb = 13 + (6 * (i + 1)) / n, ya = (CELLAR_Y * i) / n, yb = (CELLAR_Y * (i + 1)) / n;
        b.add(quad(V(xa, ya, rz), V(xb, yb, rz), V(xb, yb, -rz), V(xa, ya, -rz), 0.5, 1), M.woodDk); }
      for (const sz of [-1, 1]) b.add(boxGeo(V(13, CELLAR_Y, sz * rz - (sz > 0 ? 0 : 0.3)), V(19, 0, sz * rz + (sz > 0 ? 0.3 : 0))), M.stoneDk);
    }

    // ---- o porão das fornalhas (x 19..34, embaixo da Câmara dos Lordes) ----
    { const y0 = CELLAR_Y, x0 = 19, x1 = 34, z0 = -5, z1 = 5;
      b.add(quad(V(x0, y0, z1), V(x1, y0, z1), V(x1, y0, z0), V(x0, y0, z0), 6, 4), M.floor);
      wallX(x0, z0, z1, y0, 0, [[-1.3, 1.3, y0, 0]], M.brick, 0.5, 2);
      wallX(x1 - 0.5, z0, z1, y0, 0, [], M.brick, 0.5, 2);
      wallZ(z0, x0, x1, y0, 0, [], M.brick, 0.5, 2); wallZ(z1 - 0.5, x0, x1, y0, 0, [], M.brick, 0.5, 2);
      // abóbada de tijolo (arcos) e o teto = piso da Câmara
      for (let x = x0 + 1; x < x1; x += 2.2) b.add(new THREE.TorusGeometry(4.6, 0.18, 8, 24, Math.PI).rotateY(Math.PI / 2).scale(1, 0.62, 1), M.brick, at(x, y0 + 0.4, 0));
      b.add(boxGeo(V(x0, -0.15, z0), V(x1, 0.0, z1)), M.woodDk);
      // as duas fornalhas, com a boca para oeste
      for (const [fx, fy, fz] of FURN) {
        b.add(boxGeo(V(fx - 0.7, fy, fz - 0.7), V(fx + 0.7, fy + 0.4, fz + 0.7)), M.brick);
        { const y0 = fy + 1.0, y1 = fy + 1.4;   // v23d: o teto da fornalha tem a boca da chaminé (a câmera sobe por ela)
          b.add(boxGeo(V(fx - 0.7, y0, fz - 0.7), V(fx - 0.33, y1, fz + 0.7)), M.brick); b.add(boxGeo(V(fx + 0.33, y0, fz - 0.7), V(fx + 0.7, y1, fz + 0.7)), M.brick);
          b.add(boxGeo(V(fx - 0.33, y0, fz - 0.7), V(fx + 0.33, y1, fz - 0.33)), M.brick); b.add(boxGeo(V(fx - 0.33, y0, fz + 0.33), V(fx + 0.33, y1, fz + 0.7)), M.brick); }
        b.add(boxGeo(V(fx - 0.1, fy + 0.4, fz - 0.7), V(fx + 0.7, fy + 1.0, fz + 0.7)), M.brick);
        for (const sz of [-1, 1]) b.add(boxGeo(V(fx - 0.7, fy + 0.4, fz + sz * 0.7 - (sz > 0 ? 0.25 : 0)), V(fx - 0.1, fy + 1.0, fz + sz * 0.7 + (sz < 0 ? 0.25 : 0))), M.brick);
        b.add(boxGeo(V(fx - 0.74, fy + 0.36, fz - 0.48), V(fx - 0.7, fy + 1.04, fz - 0.44)), M.iron); b.add(boxGeo(V(fx - 0.74, fy + 0.36, fz + 0.44), V(fx - 0.7, fy + 1.04, fz + 0.48)), M.iron);
        const l = new THREE.PointLight("#ff8a3a", 0, 10, 1.4); l.position.set(fx - 0.9, fy + 0.75, fz); R.add(l); this.furnL.push(l);
        // chaminé: da fornalha até o duto (só a primeira liga no duto embaixo da Câmara)
        b.add(boxGeo(V(fx - 0.35, fy + 1.4, fz - 0.35), V(fx + 0.35, DUCT.y1, fz - 0.33)), M.brick); b.add(boxGeo(V(fx - 0.35, fy + 1.4, fz + 0.33), V(fx + 0.35, DUCT.y1, fz + 0.35)), M.brick);
        b.add(boxGeo(V(fx + 0.33, fy + 1.4, fz - 0.35), V(fx + 0.35, DUCT.y1, fz + 0.35)), M.brick); // v23d: o lado oeste da chaminé fica aberto, só com duas barras de ferro nas quinas (a câmera vê o fogo subir e entra por ali)
        for (const sz of [-1, 1]) b.add(boxGeo(V(fx - 0.36, fy + 1.4, fz + sz * 0.33 - 0.02), V(fx - 0.32, DUCT.y0, fz + sz * 0.33 + 0.02)), M.iron);
      }
      // o duto embaixo do piso: de x 33 a 25, z -2,5..-1,9 (a câmera passa por dentro)
      const { y0: dy0, y1: dy1, z: dz } = DUCT;
      b.add(boxGeo(V(25.2, dy0 - 0.05, dz - 0.35), V(32.65, dy0, dz + 0.35)), M.brick);
      b.add(boxGeo(V(25.2, dy0, dz - 0.35), V(32.65, dy1, dz - 0.3)), M.brick); b.add(boxGeo(V(25.2, dy0, dz + 0.3), V(32.65, dy1, dz + 0.35)), M.brick);
      b.add(boxGeo(V(25.15, dy0, dz - 0.35), V(25.2, dy1, dz + 0.35)), M.brick);
      // lanternas penduradas no porão
      for (const [lx, lz] of [[23, 0], [29, 0]]) { const l = new THREE.PointLight("#ffc27a", 0, 8, 1.6); l.position.set(lx, -0.9, lz); R.add(l); this.lanternL.push(l);
        const bl = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), this.bulbOff); bl.position.copy(l.position); bl.layers.set(NOINK); R.add(bl); this.candles.push(bl); }
      // lenha velha e bastões no chão do porão
      for (let i = 0; i < 26; i++) { const r = rng(400 + i); b.add(new THREE.CylinderGeometry(0.022, 0.022, 0.62, 6).rotateZ(Math.PI / 2).rotateY(r() * 3), M.stick, at(30.6 + r() * 1.4, y0 + 0.03 + (i % 3) * 0.04, -1.2 + r() * 1.8)); }
    }

    // ---- a Câmara dos Lordes (x 21..34, piso em 0): bancos vermelhos, trono, painéis de madeira, janelas, telhado com o buraco ----
    { const { x0, x1, z0, z1, h } = LORDS;
      ground(x0, x1, z0, z1, M.plankF, 0.006, 2);
      const holesN: number[][] = [], holesS: number[][] = [];
      for (let x = x0 + 1.5; x < x1 - 1; x += 2.8) { holesS.push([x, x + 1.2, 3.0, 6.6]); holesN.push([x, x + 1.2, 3.0, 6.6]); }
      wallZ(z0, x0, x1, 0, h, holesS, M.stone); wallZ(z1 - 0.4, x0, x1, 0, h, holesN, M.stone);
      for (const w of holesS) win((w[0] + w[1]) / 2, 4.8, z0 - 0.01, 1.2, 3.6, Math.PI);
      for (const w of holesN) win((w[0] + w[1]) / 2, 4.8, z1 + 0.01, 1.2, 3.6, 0);
      wallX(x0, z0, z1, 0, h, [], M.stone); wallX(x1 - 0.4, z0, z1, 0, h, [], M.stone);
      const taps2 = M.tap as unknown as THREE.Material[];
      for (const [x, k] of [[24.5, 0], [27.3, 2], [30.1, 0]] as [number, number][]) b.add(quad(V(x + 0.55, 2.6, z1 - 0.42), V(x - 0.55, 2.6, z1 - 0.42), V(x - 0.55, 6.4, z1 - 0.42), V(x + 0.55, 6.4, z1 - 0.42)), taps2[k]);
      // painéis de madeira (onde o fogo sobe) e bancos vermelhos
      for (const sz of [z0 + 0.4, z1 - 0.45]) b.add(boxGeo(V(x0 + 0.4, 0, sz), V(x1 - 0.4, 2.4, sz + 0.05)), M.woodDk);
      // no lado sul os bancos têm um corredor (x 24,7..26,5) sobre a grade: o fogo e a câmera sobem pelo corredor, não por dentro do banco
      for (const sz of [-1, 1]) for (let r2 = 0; r2 < 3; r2++) { const z = sz * (2.2 + r2 * 0.75);
        const segs = sz < 0 ? [[23, 24.7], [26.5, 32.5]] : [[23, 32.5]];
        for (const [xa, xb] of segs) { b.add(boxGeo(V(xa, 0, z - 0.3), V(xb, 0.45 + r2 * 0.25, z + 0.3), 1), M.red); b.add(boxGeo(V(xa, 0.45 + r2 * 0.25, z + sz * 0.25), V(xb, 0.95 + r2 * 0.25, z + sz * 0.32), 1), M.red); } }
      b.add(boxGeo(V(21.6, 0, -0.8), V(22.6, 1.3, 0.8), 1), M.gold); b.add(boxGeo(V(21.5, 1.3, -0.9), V(21.7, 3.6, 0.9), 1), M.gold);
      b.add(boxGeo(V(21.4, 3.6, -1.2), V(22.9, 3.8, 1.2), 1), M.red);
      // a grade do piso, em cima do fim do duto
      { const [gx, , gz] = GRATE;   // moldura + 5 barras de ferro sobre a abertura de 0,64 m
        for (const [a0, a1, c0, c1] of [[-0.34, 0.34, -0.34, -0.29], [-0.34, 0.34, 0.29, 0.34], [-0.34, -0.29, -0.34, 0.34], [0.29, 0.34, -0.34, 0.34]])
          b.add(boxGeo(V(gx + a0, -0.03, gz + c0), V(gx + a1, 0.02, gz + c1), 0, true), M.iron);
        for (let k = 0; k < 5; k++) { const bx = gx - 0.2 + 0.1 * k; b.add(boxGeo(V(bx - 0.012, -0.03, gz - 0.3), V(bx + 0.012, 0.015, gz + 0.3)), M.iron); } }
      // a face de baixo do piso sobre o duto (o piso é um plano de um lado só): fecha o teto do duto, menos a abertura da grade
      { const [gx, , gz] = GRATE, y0 = -0.06, y1 = -0.012;
        b.add(boxGeo(V(gx + 0.3, y0, DUCT.z - 0.36), V(32.65, y1, DUCT.z + 0.36), 0, true), M.woodDk);
        b.add(boxGeo(V(25.1, y0, DUCT.z - 0.36), V(gx - 0.3, y1, DUCT.z + 0.36), 0, true), M.woodDk);
        b.add(boxGeo(V(gx - 0.3, y0, DUCT.z - 0.36), V(gx + 0.3, y1, gz - 0.3), 0, true), M.woodDk);
        b.add(boxGeo(V(gx - 0.3, y0, gz + 0.3), V(gx + 0.3, y1, DUCT.z + 0.36), 0, true), M.woodDk); }
      // telhado com o buraco que o fogo abre (x 25..29, z -1..-5 na água sul): só a parte fora do buraco
      const rh = 3.4, o = 0.5;
      const roofS = (xa: number, xb: number, ua: number, ub: number) => b.add(quad(V(xa, h, z0 - o), V(xb, h, z0 - o), V(xb, h + rh, 0), V(xa, h + rh, 0), ub, 2, ua, 0), M.roof);
      roofS(x0 - o, 25, 0, 1.3); roofS(29, x1 + o, 2.1, 4);
      b.add(quad(V(25, h + rh * 0.78, z0 - o + 0.22 * (5 + o)), V(29, h + rh * 0.78, z0 - o + 0.22 * (5 + o)), V(29, h + rh, 0), V(25, h + rh, 0)), M.roof);
      b.add(quad(V(x1 + o, h, z1 + o), V(x0 - o, h, z1 + o), V(x0 - o, h + rh, 0), V(x1 + o, h + rh, 0), 4, 2), M.roof);
      for (const xx of [x0, x1]) { const g = new THREE.BufferGeometry().setFromPoints([V(xx, h, z0), V(xx, h, z1), V(xx, h + rh, 0)]); g.computeVertexNormals(); b.add(g, M.stone); }
      for (let x = x0 + 1.5; x < x1; x += 2.4) b.add(boxGeo(V(x, h - 0.45, z0), V(x + 0.3, h - 0.1, z1)), M.beam);
      // torres nas pontas do palácio (silhueta no incêndio)
      for (const [tx, w] of [[5.5, 3], [36.5, 3.4]] as [number, number][]) { b.add(boxGeo(V(tx - w / 2, 0, -7.5), V(tx + w / 2, 16, -4.5)), M.stone);
        const g = new THREE.ConeGeometry(w * 0.72, 5, 4).rotateY(Math.PI / 4); b.add(g, M.roof, at(tx, 18.5, -6)); }
      b.add(boxGeo(V(19, 0, -6), V(21, 6.5, -4.6)), M.stone);   // ligação entre o salão e a Câmara
    }

    // ---- árvores ao longo da estrada (mudam de estação "meses depois") ----
    const tree = (x: number, z: number, s: number, k: number) => {
      b.add(cyl(0.3 * s, 0.22 * s, 3.0 * s, 8), M.bark, at(x, 0, z));
      b.add(new THREE.SphereGeometry(2.1 * s, 18, 12), this.leaf[k % 3], at(x, 4.3 * s, z));
      b.add(new THREE.SphereGeometry(1.5 * s, 16, 10), this.leaf[(k + 1) % 3], at(x + 0.9 * s, 5.4 * s, z - 0.4 * s)); b.add(new THREE.SphereGeometry(1.3 * s, 14, 10), this.leaf[(k + 2) % 3], at(x - 1.0 * s, 4.9 * s, z + 0.5 * s));
    };
    const R1 = rng(23);
    for (let i = 0; i < 46; i++) { const x = -70 + i * 1.5 + R1() * 1.2, z = (i % 2 ? 1 : -1) * (5 + R1() * 9) + 4; if (x > -6 && z < 9) continue; if (x > MILL.x0 - 2 && x < WALL_X + 1) continue; tree(x, z, 0.9 + R1() * 0.5, i); }
    for (let i = 0; i < 18; i++) tree(-60 + i * 3.6 + R1() * 2, 16 + R1() * 6, 1 + R1() * 0.4, i);
    b.build(R);
    { const pts = TRAVEL23.flatMap(([, p, l]) => [p, l]).filter((p) => p[0] < WALL_X - 1 && p[1] >= 0) as [number, number, number][];
      const keep = (x: number, z: number) => Math.abs(z - ROAD_Z) > 1.6 && x < WALL_X - 0.2 && z > RIVER.z0 + 3 && !(x > MILL.x0 - 0.3 && x < MILL.x1 + 3 && z > MILL.z0 - 0.4);
      tufts(R, pts, keep, tuftMat(), 23, 9, 6000).layers.set(NOINK); }

    // ---- o bastão (duas metades, cortes, rachadura e a faca) ----
    const mk = (g: THREE.BufferGeometry, m: THREE.Material) => { const x = new THREE.Mesh(g, m); x.castShadow = true; x.receiveShadow = true; return x; };
    this.topH.add(mk(halfGeo(true), M.stick)); this.botH.add(mk(halfGeo(false), M.stick));
    for (const x of NOTCH_X) { const a = mk(notchGeo(x, true), M.notch), c = mk(notchGeo(x, false), M.notch); this.topH.add(a); this.botH.add(c); this.notchT.push(a); this.notchB.push(c); }
    for (const x of FAKE_X) { const a = mk(notchGeo(x, true), M.notchNew); this.topH.add(a); this.fakeT.push(a); }
    { const wb = mk(new THREE.BoxGeometry(ST.L, ST.H, ST.D), M.stick); this.whole.add(wb);   // inteiro (antes de rachar): sem a emenda da racha
      for (const x of NOTCH_X) { this.whole.add(mk(notchGeo(x, true), M.notch)); this.whole.add(mk(notchGeo(x, false), M.notch)); }
      this.stick.add(this.whole); }
    { const pts: THREE.Vector3[] = []; for (let i = 0; i <= 60; i++) { const x = ST.L / 2 - (ST.L * i) / 60; pts.push(V(x, crackY(x), -ST.D / 2 - 0.0012)); }
      const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.0012, 4); this.crackLine = new THREE.Mesh(g, lam("crack23", () => ({ color: "#2a1a10" }))); this.stick.add(this.crackLine); }
    this.stick.add(this.topH, this.botH); R.add(this.stick);
    this.knife.add(mk(new THREE.BoxGeometry(0.11, 0.022, 0.004).translate(0.055, 0, 0), M.blade), mk(new THREE.BoxGeometry(0.08, 0.026, 0.02).translate(-0.04, 0, 0), M.beam));
    R.add(this.knife);
    for (let i = 0; i < 10; i++) { const c = mk(new THREE.CylinderGeometry(0.019, 0.019, 0.0042, 24), M.coin); c.visible = false; R.add(c); this.coins.push(c); }

    // ---- as carroças de 1826 (cheias de bastões velhos) ----
    for (let k = 0; k < 2; k++) { const g = new THREE.Group(), bb = new Batch();
      bb.add(boxGeo(V(-0.7, 0.45, -0.45), V(0.7, 0.5, 0.45)), M.woodDk);
      for (const sz of [-1, 1]) bb.add(boxGeo(V(-0.7, 0.5, sz * 0.45 - 0.03), V(0.7, 0.85, sz * 0.45 + 0.03)), M.woodDk);
      for (const sx of [-1, 1]) bb.add(boxGeo(V(sx * 0.7 - 0.03, 0.5, -0.45), V(sx * 0.7 + 0.03, 0.85, 0.45)), M.woodDk);
      for (const sz of [-1, 1]) bb.add(new THREE.CylinderGeometry(0.3, 0.3, 0.06, 18).rotateX(Math.PI / 2), M.beam, at(0.25, 0.3, sz * 0.52));
      bb.add(boxGeo(V(-1.4, 0.62, -0.03), V(-0.7, 0.66, 0.03)), M.beam);
      const r = rng(77 + k); for (let i = 0; i < 70; i++) bb.add(new THREE.CylinderGeometry(0.02, 0.02, 0.6, 6).rotateZ(Math.PI / 2 + (r() - 0.5) * 0.3).rotateY((r() - 0.5) * 0.5), M.stick, at(-0.35 + r() * 0.7, 0.55 + r() * 0.42, -0.36 + r() * 0.72));
      bb.build(g); R.add(g); this.carts.push(g); }
    // a pá (com uma carga de bastões na ponta)
    { const bb = new Batch(); bb.add(new THREE.CylinderGeometry(0.02, 0.02, 1.3, 8).rotateZ(Math.PI / 2), M.beam, at(-0.65, 0, 0)); bb.add(boxGeo(V(0, -0.02, -0.14), V(0.32, 0.0, 0.14)), M.iron); bb.build(this.shovel);
      this.shovelLoad = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.06, 0.24), M.stick); this.shovelLoad.position.set(0.16, 0.03, 0); this.shovel.add(this.shovelLoad); R.add(this.shovel); }
    // os bastões nas prateleiras: um monte de "feixes" instanciados que vão aparecendo com os anos
    { const g = new THREE.CylinderGeometry(0.02, 0.02, 0.6, 6).rotateX(Math.PI / 2), n = 3400, r = rng(600);
      this.bundles = new THREE.InstancedMesh(g, M.stick, n); const m = new THREE.Matrix4();
      const slots: [number, number, number][] = [];
      for (const [sx0, sx1, sz] of [[7.6, 18.6, 5.15], [14.2, 18.6, -5.2]] as [number, number, number][]) for (let y = 0.45; y < 6.0; y += 0.62) for (let x = sx0 + 0.1; x < sx1 - 0.05; x += 0.045) slots.push([x, y, sz]);
      for (let i = slots.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [slots[i], slots[j]] = [slots[j], slots[i]]; }
      for (let i = 0; i < n; i++) { const [x, y, z] = slots[i % slots.length]; m.makeRotationY((r() - 0.5) * 0.2).setPosition(x, y + 0.022 + Math.floor(i / slots.length) * 0.045, z); this.bundles.setMatrixAt(i, m); }
      this.bundleN = n; this.bundles.count = 0; this.bundles.castShadow = true; this.bundles.receiveShadow = true; R.add(this.bundles); }
    // teias que aparecem nos cantos das prateleiras com os anos
    for (const [x, y, z, ry] of [[7.65, 5.9, 4.8, Math.PI / 2], [18.55, 5.9, 4.8, -Math.PI / 2], [14.25, 5.9, -4.85, Math.PI / 2], [12.0, 6.6, 5.6, Math.PI]] as number[][]) {
      const w = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshBasicMaterial({ map: webTex(), transparent: true, depthWrite: false, side: THREE.DoubleSide, opacity: 0 }));
      w.position.set(x, y, z); w.rotation.y = ry; w.layers.set(NOINK); R.add(w); this.webs.push(w); }

    // ---- fogo: chamas aditivas (cartões virados para a câmera), fumaça e luzes ----
    this.flameMat = [0, 1, 2].map((k) => new THREE.MeshBasicMaterial({ map: flameTex(k), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: new THREE.Color(1.5, 0.95, 0.6), fog: false }));
    for (let i = 0; i < 160; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 2).translate(0, 1, 0), this.flameMat[i % 3]); m.visible = false; m.layers.set(NOINK); m.renderOrder = 3; R.add(m); this.flames.push({ m, k: i }); }
    for (let i = 0; i < 30; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: smokeTex(), transparent: true, depthWrite: false, opacity: 0.8, fog: true })); m.visible = false; m.layers.set(NOINK); R.add(m); this.smokes.push(m); }
    for (let i = 0; i < 4; i++) { const l = new THREE.PointLight("#ff7a2a", 0, 30, 1.2); R.add(l); this.fireL.push(l); }
    // reflexo do incêndio no Tâmisa: faixas de luz alaranjada deitadas na água, tremendo
    for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: reflTex(i % 3), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: new THREE.Color(1.3, 0.8, 0.5), opacity: 0, fog: false }));
      m.position.set(7 + i * 2.1, -0.38, -20); m.scale.set(2.2, 1, 12); m.layers.set(NOINK); m.renderOrder = 2; R.add(m); this.refl.push(m); }
    this.ductL = new THREE.PointLight("#ff8030", 0, 4, 1.5); R.add(this.ductL);
    // o bastão queimado boiando no rio (ponta em brasa)
    { const h = new THREE.Mesh(halfGeo(true), lam("char23", () => ({ color: "#3a2a22" }))); h.scale.set(0.9, 1, 1); this.floatStick.add(h);
      const e = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), this.ember); e.position.set(0.27, 0.01, -0.01); e.layers.set(NOINK); this.floatStick.add(e);
      this.floatStick.position.set(...FLOAT); this.floatStick.rotation.set(0, 0.5, 0.06); R.add(this.floatStick); }
    // um barco com curiosos (o elenco fica em cast23; aqui só o casco)
    { const bb = new Batch(); bb.add(rbox(1.3, 0.35, 3.0, 0.15), M.woodDk, at(0, 0, 0)); bb.add(boxGeo(V(-0.6, 0.17, -0.2), V(0.6, 0.22, 0.2)), M.wood); const g = new THREE.Group(); bb.build(g); g.position.set(17.4, -0.35, -25.2); g.rotation.y = 0.35; R.add(g); }
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** sol da manhã (de trás da câmera, à direita), tarde (baixo, a oeste) e a lua do incêndio */
  private sunDir(tod: number) {
    const day = new THREE.Vector3(0.5, 0.75, -0.45).normalize(), gold = new THREE.Vector3(-0.6, 0.2, -0.7).normalize(), moon = new THREE.Vector3(0.3, 0.55, -0.75).normalize();
    return (tod <= 1 ? day.clone().lerp(gold, tod) : gold.clone().lerp(moon, tod - 1)).normalize();
  }

  /** o bastão, as moedas, a faca, as carroças, a pá e o fogo, pelo tempo */
  private props(t: number, cam: THREE.PerspectiveCamera) {
    const P = stickPose(t);
    this.stick.visible = P.visible; this.knife.visible = P.knife !== null;
    if (P.visible) {
      this.stick.position.set(...P.pos); this.stick.rotation.set(0, P.yaw, P.roll);
      this.topH.position.set(...P.top); this.botH.position.set(...P.bot);
      this.whole.visible = P.whole; this.topH.visible = !P.whole && P.showTop; this.botH.visible = !P.whole && P.showBot;
      const n = notchesAt(t); this.notchT.forEach((m, i) => (m.visible = i < n)); this.notchB.forEach((m, i) => (m.visible = i < n));
      this.whole.children.forEach((m, i) => { if (i > 0) m.visible = Math.floor((i - 1) / 2) < n; });
      this.fakeT.forEach((m) => (m.visible = t > FAKE_ON));
      const s = splitAt(t); this.crackLine.visible = s > 0.01 && P.together; this.crackLine.scale.set(1, 1, 1);
      (this.crackLine.geometry as THREE.BufferGeometry).setDrawRange(0, Math.floor(s * 120) * 4 * 6);
    }
    if (P.knife) { this.knife.position.set(...P.knife.pos); this.knife.rotation.set(0, P.knife.yaw, P.knife.roll); }
    const nc = coinsAt(t), hand = P.coinHand;
    this.coins.forEach((c, i) => { c.visible = hand !== null && i < nc; if (c.visible && hand) c.position.set(hand[0] + 0.002 * Math.sin(i * 3), hand[1] + 0.012 + i * 0.0045, hand[2] + 0.002 * Math.cos(i * 5)); });
    // a moeda caindo (a próxima, entre a mão dela e a dele)
    if (hand && nc < 10 && t > 1.0 && t < 3.7) { const c = this.coins[nc], u = ((t - 1.0) / 0.26) % 1; c.visible = true; c.position.set(hand[0] + 0.06 * (1 - u), hand[1] + 0.012 + nc * 0.0045 + 0.16 * (1 - u * u), hand[2]); c.rotation.set(u * 6, 0, u * 3); }
    // a roda d'água gira
    this.wheel.rotation.x = -t * 0.9;
    // árvores: verão -> outono
    const a = autumnAt(t), fall = ["#ffb040", "#ff8a30", "#ffd050"];
    this.leaf.forEach((m, i) => m.color.set("#ffffff").lerpHSL(new THREE.Color(fall[i]).multiplyScalar(1.9), a));
    // prateleiras e teias com os anos
    const ag = agesAt(t); this.bundles.count = Math.floor(this.bundleN * (0.04 + 0.96 * ag)); this.bundles.visible = t > 25;
    this.webs.forEach((w) => ((w.material as THREE.MeshBasicMaterial).opacity = 0.85 * ag));
    // carroças: a primeira desce a rampa (empurrada pelo funcionário), a segunda vem atrás
    const ramp = (x: number) => (x < 13 ? 0 : x < 19 ? (CELLAR_Y * (x - 13)) / 6 : CELLAR_Y);
    const ca = cartAt(t);
    [ca, Math.max(0, ca - 0.28)].forEach((u, k) => { const g = this.carts[k], x = 12.6 + 14.4 * u - (k ? 0.0 : 0), y = ramp(x);
      g.visible = t > 44.5; g.position.set(t < 44.5 ? 12.6 : x, y, k ? 0.55 : -0.4); g.rotation.set(0, 0, x > 13 && x < 19 ? Math.atan2(CELLAR_Y, 6) : 0); });
    // a pá do foguista (cartões em cast23): da carroça até a boca da fornalha 1
    const sh = shovelAt(t); this.shovel.visible = t > 50 && t < 57; this.shovelLoad.visible = sh > 0.05 && sh < 0.85;
    { const f = FURN[0]; this.shovel.position.set(f[0] - 1.55 + 0.75 * sh, f[1] + 0.82 + 0.12 * Math.sin(Math.PI * sh), f[2]); this.shovel.rotation.set(0, 0, -0.25 + 0.3 * sh); }
    // fogo
    const F = fireAt(t), flick = (k: number) => 0.75 + 0.25 * Math.sin(t * 13 + k * 1.7) * Math.sin(t * 7.3 + k);
    this.furnL.forEach((l, i) => (l.intensity = (i === 0 ? 6 * (0.3 + 0.7 * F.furnace) : 3.5) * flick(i) * (t > 49.5 && t < 61 ? 1 : 0)));
    this.lanternL.forEach((l) => (l.intensity = t > 49.5 && t < 61 ? 3.2 : 0));
    this.candleL.forEach((l, i) => (l.intensity = t > 25.5 && t < 51 ? (i < 3 ? (t > 43 ? 16 : 6) : 7 * (0.85 + 0.15 * Math.sin(t * 9 + i))) : 0));
    this.candles.forEach((c) => (c.material = t > 25.5 && t < 61 ? this.bulbOn : this.bulbOff));
    this.ductL.intensity = F.duct > 0 && t < 58.8 ? 7 * flick(5) : 0;
    { const u = c01((t - 56.6) / 1.6); this.ductL.position.set(32.6 - 7.2 * u, (DUCT.y0 + DUCT.y1) / 2, DUCT.z); }
    let fi = 0;
    const flame = (x: number, y: number, z: number, s0: number, k: number) => { const dc = cam.position.distanceTo(this.v.set(x, y + s0, z)), s = s0 * c01((dc - 0.6 - s0) / (1.2 + s0));   // não estoura na lente
      if (fi >= this.flames.length || s < 0.02) return; const f = this.flames[fi++];
      f.m.visible = true; f.m.position.set(x, y, z); f.m.quaternion.copy(cam.quaternion); const w = s * (0.85 + 0.3 * Math.sin(t * 11 + k)), h = s * (0.9 + 0.35 * Math.sin(t * 9 + k * 2.1));
      f.m.scale.set(w, h, 1); f.m.material = this.flameMat[(k + Math.floor(t * 12)) % 3]; };
    // as tochas do salão
    if (t > 25.4 && t < 51) this.torches.forEach((p, k) => flame(p[0], p[1], p[2], 0.16, k + 200));
    // na fornalha
    if (t > 49.5 && t < 61) for (const [i, ff] of FURN.entries()) for (let k = 0; k < 4; k++) flame(ff[0] - 0.25 + 0.12 * k, ff[1] + 0.42, ff[2] - 0.3 + 0.2 * k, (i === 0 ? 0.25 + 0.2 * F.furnace : 0.22), k + i * 7);
    // v23d: subindo pela chaminé da fornalha 1, à frente da câmera
    if (t > 55.3 && t < 57.4) { const f0 = FURN[0]; for (let k = 0; k < 6; k++) { const y = f0[1] + 1.4 + (((t - 55.3) * 1.3 + k / 6) % 1) * (DUCT.y0 - f0[1] - 1.4); flame(f0[0] + 0.05 * Math.sin(k * 2), y, f0[2] + 0.12 * Math.sin(k * 1.7), 0.2, k + 300); } }
    // no duto, correndo à frente da câmera
    if (F.duct > 0 && t < 59) { const u = c01((t - 56.6) / 1.6); for (let k = 0; k < 5; k++) { const x = 32.0 - 6.6 * u - 0.5 * k; if (x > 25.4) flame(x, DUCT.y0 + 0.02, DUCT.z + 0.08 * Math.sin(k), 0.11, k + 20); } }
    // pela grade e no painel da Câmara
    if (F.floor > 0) { for (let k = 0; k < 6; k++) flame(GRATE[0] - 0.25 + 0.1 * k, 0.02, GRATE[2], 0.35 + 0.6 * F.floor, k + 40);
      for (let k = 0; k < 16; k++) flame(22.4 + 0.65 * k, 0.05, LORDS.z0 + 0.5, (0.5 + 1.7 * F.hall) * c01(F.hall * 3 - k * 0.12), k + 60); }
    if (F.hall > 0.2) for (let k = 0; k < 12; k++) flame(22.5 + 0.9 * k, 2.2 + 0.4 * Math.sin(k), LORDS.z0 + 0.55, 1.4 * F.hall * c01(F.hall * 2 - k * 0.08), k + 90);
    // o telhado e o palácio (vistos de fora)
    if (F.roof > 0) { for (let k = 0; k < 26; k++) { const x = 21 + (k * 13) / 25, y = LORDS.h + 2.2 + 0.8 * Math.sin(k * 1.3); flame(x, y, -2.0 - (k % 3), (2.2 + 1.6 * Math.sin(k * 2.7) ** 2) * F.roof, k + 120); }
      for (let k = 0; k < 10; k++) flame(25 + 0.4 * k, LORDS.h + 1.6, -3.2, 2.6 * F.roof, k + 150);
      for (let k = 0; k < 12; k++) flame(8 + k * 0.9, HALL.h + 1.6, -2.6, 1.5 * F.roof * c01(F.roof * 2 - 0.6), k + 160); }
    for (; fi < this.flames.length; fi++) this.flames[fi].m.visible = false;
    // fumaça subindo do telhado
    this.smokes.forEach((s, i) => { const on = F.roof > 0.05; s.visible = on; if (!on) return; const u = ((t * 0.12 + i / 30) % 1);
      s.position.set(20 + (i % 10) * 1.5 + 6 * u, LORDS.h + 4 + 20 * u, -2 - 3 * u); s.quaternion.copy(cam.quaternion); s.scale.setScalar(4 + 10 * u); (s.material as THREE.MeshBasicMaterial).opacity = 0.75 * F.roof * (1 - u); });
    const fl = [[GRATE[0], 0.6, GRATE[2]], [27, 2.5, LORDS.z0 + 1], [27, LORDS.h + 3, -2], [13, HALL.h + 2, -2]] as V3[];
    this.fireL.forEach((l, i) => { l.position.set(...fl[i]); l.intensity = [8 * F.floor, 14 * F.hall, 60 * F.roof, 25 * F.roof][i] * flick(i + 10); l.distance = [6, 14, 60, 40][i]; });
    // janelas acendem com o fogo dentro (vistas de fora, à noite)
    const lit = F.hall > 0.3; this.winMeshes.forEach((w) => (w.material = lit ? this.winLit : this.winDay));
    this.winLit.color.setScalar(1.2 + 1.2 * F.roof);
    this.refl.forEach((m, i) => { (m.material as THREE.MeshBasicMaterial).opacity = 0.9 * F.roof * (0.7 + 0.3 * Math.sin(t * 5 + i * 1.9)); m.visible = F.roof > 0.02; m.scale.x = 2.0 + 0.4 * Math.sin(t * 3 + i); m.position.z = -20 + 0.3 * Math.sin(t * 1.3 + i); });
    this.floatStick.visible = t > 61; this.floatStick.position.y = FLOAT[1] + 0.008 * Math.sin(t * 2.1); this.floatStick.rotation.z = 0.06 + 0.03 * Math.sin(t * 1.7);
    this.ember.color.setRGB(3.2 * flick(30), 0.9 * flick(31), 0.2);
  }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, tod = tod23(t), L = lightAt(tod), K = lookAt(tod), lname = todName(tod);
    const c = camAt(1, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.03; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const sunDir = this.sunDir(tod);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.6 + 4, 6, 70);
    this.sun.position.copy(focus).addScaledVector(sunDir, 200); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 420; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    { const p = cam.position, inside = p.x > 7.2 && p.x < 34 && p.z > -5.8 && p.z < 5.8 && p.y < 8 ? 1 : 0;
      const k = inside * (t > 25.5 && t < 61.5 ? 1 : 0);
      if (k > 0) { TONE.uShadeCol.value.lerp(new THREE.Vector3(0.46, 0.36, 0.28), 0.85 * k); TONE.uShadeLift.value.lerp(new THREE.Vector3(0.07, 0.05, 0.03), 0.8 * k);
        TONE.uLitCol.value.lerp(new THREE.Vector3(1.55, 1.35, 1.1), 0.5 * k); } }
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar * 1.6;
    scene.fog = this.fog; scene.background = null;
    this.sunDisc.visible = tod > 0.45 && tod < 1.55;
    if (this.sunDisc.visible) { this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900); this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.7))); }
    for (let i = 0; i < this.clouds.length; i++) {
      const m = this.clouds[i]; m.position.copy(m.userData.base as THREE.Vector3).add(this.v.set(-1.6 * t, 0, -0.7 * t));
      m.lookAt(cam.position.x, m.position.y, cam.position.z); (m.material as THREE.MeshBasicMaterial).map = this.cloudMaps[lname][i % 4];
    }
    this.props(t, cam);
    // ---- elenco ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(lname, camInfo);
    const st: Stage = { places: [], fx: [] };
    ep23(camInfo, t, st);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const tint = lname === "golden" ? "#ffcf9e" : "#ffffff";
    CLOUD.uCamWorld.value.copy(cam.matrixWorld);
    CLOUD.uCloud.value.set(t < 25.5 ? 0.35 : 0, 1.6 * t, 0.7 * t, 0.035);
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
type V3 = [number, number, number];
