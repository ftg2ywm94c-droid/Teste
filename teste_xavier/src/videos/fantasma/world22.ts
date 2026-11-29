// Vídeo 22 "O Exército Fantasma": um mundo só (campo francês -> estrada -> rio Reno -> ponte de barcos), posado pelo
// tempo do vídeo. Céu, sol/lua, nuvens, névoa e os cartões dos personagens funcionam como nos outros vídeos (world.ts);
// a hora do dia anda com o vídeo (tod22): dia -> anoitece (37 s) -> noite -> amanhece (64 s) -> dia (loop).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { Batch, boxGeo, V, lam, house, Kit, quad } from "./build";
import { rep, ctex, grassHD, cloudHD, rng, planksHD } from "./paint";
import { LOOK, lightAt, lookAt, todName } from "./lights";
import { TONE, CHAR, CLOUD, untone, twoTone } from "./shade";
import { NOINK } from "./ink";
import { grassHD2, dirtHD2, groundVary, tufts, tuftMat, plankDeck, ropeRail } from "./terrain";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep22 } from "./cast22";
import { FPS, camAt } from "./story";
import { tod22, HERO, ROW_Z, ROW_X, ROW2, TENT, FLAT, ROAD_Z, LIFT, TRUCK, RADIO, RIVER, FAKE_Z, FAKE_X, BRIDGE_X, VETS, GLINT, inflateAt, liftAt, swayAt, TERRAIN_HD2, TRAVEL22 } from "./f22";

export const loadKit = async (): Promise<Kit> => ({});

const cyl = (r0: number, r1: number, h: number, n = 32, open = false) => new THREE.CylinderGeometry(r1, r0, h, n, 1, open).translate(0, h / 2, 0);
const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
const rbox = (w: number, h: number, d: number, r: number) => new RoundedBoxGeometry(w, h, d, 3, r);
const discTex = () => ctex("sunDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 58, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});

// ---------------- texturas novas ----------------
/** terra batida da estrada, com marcas de pneu */
const dirtHD = () => ctex("dirt22", 1024, 1024, (g, r) => {
  g.fillStyle = "#b48a5c"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 2600; i++) { g.fillStyle = ["rgba(150,110,70,.35)", "rgba(205,170,120,.35)", "rgba(120,88,58,.3)"][i % 3]; const s = 3 + r() * 10; g.fillRect(r() * 1024, r() * 1024, s, s * 0.6); }
  for (const y of [300, 360, 664, 724]) { g.strokeStyle = "rgba(110,80,52,.45)"; g.lineWidth = 26; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + 6 * Math.sin(x * 0.02)); g.stroke(); }
  for (let i = 0; i < 60; i++) { g.fillStyle = "rgba(100,90,80,.6)"; g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 4 + r() * 6, 3 + r() * 4, r() * 3, 0, 7); g.fill(); }
});
/** lona das barracas (cáqui, com costuras) */
const canvasHD = () => ctex("lona22", 512, 512, (g, r) => {
  g.fillStyle = "#b7a473"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 900; i++) { g.fillStyle = i % 2 ? "rgba(150,132,90,.25)" : "rgba(215,200,150,.25)"; g.fillRect(r() * 512, r() * 512, 2 + r() * 6, 1); }
  g.strokeStyle = "rgba(110,95,60,.6)"; g.lineWidth = 4; for (const x of [128, 384]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
});
/** o quadro do pintor: um tanque desenhado a lápis e meio pintado */
const sketchTex = () => ctex("sketch22", 512, 384, (g) => {
  g.fillStyle = "#f3ead6"; g.fillRect(0, 0, 512, 384);
  g.strokeStyle = "#3a3540"; g.lineWidth = 5; g.lineJoin = "round";
  g.fillStyle = "#6b7046"; g.beginPath(); g.moveTo(70, 250); g.lineTo(440, 250); g.lineTo(410, 170); g.lineTo(110, 170); g.closePath(); g.fill(); g.stroke();
  g.beginPath(); g.ellipse(250, 150, 80, 40, 0, Math.PI, 0); g.fill(); g.stroke();
  g.beginPath(); g.moveTo(320, 140); g.lineTo(470, 120); g.stroke();
  g.fillStyle = "#3a3a30"; g.beginPath(); g.roundRect(60, 250, 390, 50, 25); g.fill(); g.stroke();
  for (let x = 95; x < 440; x += 55) { g.beginPath(); g.arc(x, 275, 16, 0, 7); g.stroke(); }
  g.fillStyle = "#ffffff"; star(g, 250, 210, 22);
});
const star = (g: CanvasRenderingContext2D, cx: number, cy: number, R: number) => {
  g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? R * 0.42 : R; g.lineTo(cx + r * Math.cos(a), cy + r * Math.sin(a)); } g.closePath(); g.fill();
};
const starTex = () => ctex("star22", 256, 256, (g) => { g.clearRect(0, 0, 256, 256); g.fillStyle = "#f4f1e6"; g.beginPath(); g.arc(128, 128, 118, 0, 7); g.fill();
  g.fillStyle = "#6b7046"; g.beginPath(); g.arc(128, 128, 102, 0, 7); g.fill(); g.fillStyle = "#f4f1e6"; star(g, 128, 128, 96); });
const hayTex = () => ctex("hay22", 512, 512, (g, r) => { g.fillStyle = "#e2bd62"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 1400; i++) { g.strokeStyle = ["rgba(180,140,60,.5)", "rgba(250,215,120,.5)"][i % 2]; g.lineWidth = 2; const x = r() * 512, y = r() * 512; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 18 * (r() - 0.5), y + 14); g.stroke(); } });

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
  private hero = new THREE.Group(); private flat = new THREE.Group(); private lift = new THREE.Group();
  private lamps: { l: THREE.PointLight; i: number; bulb: THREE.Mesh }[] = [];
  private bulbOn = new THREE.MeshBasicMaterial({ color: new THREE.Color(5.0, 3.4, 1.6), fog: true });
  private bulbOff = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.25, 0.2, 0.14), fog: true });
  private dials!: THREE.Mesh; private dialOn = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.6, 2.2, 0.8), fog: false });
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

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
    M.grass = lam("grassHD", () => ({ map: rep(grassHD(), 1, 1), color: "#c9c59a" }));   // grama mais quente, menos neon
    M.dirt = lam("dirt22", () => ({ map: dirtHD() }));
    if (TERRAIN_HD2) {   // terreno HD v2: 512 px/m, relevo e manchas no mundo
      const [gc, gb] = grassHD2(), [dc, db] = dirtHD2();
      M.grass = groundVary(lam("grassHD2", () => ({ map: gc, bumpMap: gb, bumpScale: 1.4, color: "#ece6cc" })), 0.14, 0.09);
      M.dirt = groundVary(lam("dirtHD2", () => ({ map: dc, bumpMap: db, bumpScale: 1.8 })), 0.08, 0.0);
      M.deck = lam("deck22", () => ({ map: planksHD(), color: "#dccbaa" }));
      M.woodDark = lam("woodDark22", () => ({ color: "#7a5a3c" }));
      M.rope = lam("rope22", () => ({ color: "#c8b083" }));
      M.pontoon = lam("pontoon22", () => ({ color: "#4a5040" }));
    }
    M.lona = lam("lona22", () => ({ map: canvasHD(), side: THREE.DoubleSide }));
    M.lonaOut = lam("lona22out", () => ({ map: canvasHD() }));   // a parede da barraca de rádio: só por fora (a câmera atravessa)
    M.pole = lam("pole22", () => ({ color: "#7a5636" }));
    M.wood = lam("planks22", () => ({ map: planksHD() }));
    M.rubber = twoTone(new THREE.MeshPhongMaterial({ color: "#6f7a42", specular: "#5c6340", shininess: 22 }));   // borracha verde-oliva com brilho
    M.track = twoTone(new THREE.MeshPhongMaterial({ color: "#3f3f34", specular: "#2a2a24", shininess: 14 }));
    M.steel = lam("steel22", () => ({ color: "#5d6248" }));
    M.dark = lam("dark22", () => ({ color: "#2b2a30" }));
    M.tire = lam("tire22", () => ({ color: "#26252b" }));
    M.star = new THREE.MeshLambertMaterial({ map: starTex(), transparent: true, alphaTest: 0.5 }); twoTone(M.star as THREE.MeshLambertMaterial);
    M.sketch = lam("sketch22", () => ({ map: sketchTex() }));
    M.hay = lam("hay22", () => ({ map: hayTex() }));
    M.bark = lam("bark", () => ({ color: "#8a5a3c" }));
    M.leafA = lam("leafA", () => ({ color: "#5fae48" })); M.leafB = lam("leafB", () => ({ color: "#4c9a3f" })); M.leafC = lam("leafC22", () => ({ color: "#7dbb4e" }));
    M.can = [lam("canR", () => ({ color: "#d0453a" })), lam("canY", () => ({ color: "#f2c230" })), lam("canB", () => ({ color: "#3d6fc0" })), lam("canG", () => ({ color: "#4f9a43" }))] as unknown as THREE.Material;
    M.water = lam("water22", () => ({ map: rep(waterTex(), 6, 3), color: "#ffffff" }));
    M.bankMud = lam("bank22", () => ({ color: "#7f6a4c" }));
    M.horn = lam("horn22", () => ({ color: "#9aa1a8", side: THREE.DoubleSide }));
    M.radio = lam("radio22", () => ({ color: "#4d5340" }));
    M.crate = lam("crate22", () => ({ map: planksHD(), color: "#c7a06a" }));
    const cans = M.can as unknown as THREE.Material[];

    // ---- chão: dois campos (antes e depois do rio), as margens e a água ----
    const b = new Batch();
    const ground = (x0: number, x1: number, z0: number, z1: number, mat: THREE.Material, y = 0, tile = 12) =>
      b.add(quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), (x1 - x0) / tile, (z1 - z0) / tile), mat);
    const GT = TERRAIN_HD2 ? 4 : 12;   // grama HD v2: ladrilho de 4 m
    ground(-300, 300, -300, RIVER.z0 - 2, M.grass, 0, GT);
    ground(-300, 300, RIVER.z1 + 2, 400, M.grass, 0, GT);
    b.add(quad(V(-300, 0, RIVER.z0 - 2), V(300, 0, RIVER.z0 - 2), V(300, -0.9, RIVER.z0 + 1.5), V(-300, -0.9, RIVER.z0 + 1.5), 60, 1), M.bankMud);
    b.add(quad(V(-300, -0.9, RIVER.z1 - 1.5), V(300, -0.9, RIVER.z1 - 1.5), V(300, 0, RIVER.z1 + 2), V(-300, 0, RIVER.z1 + 2), 60, 1), M.bankMud);
    ground(-300, 300, RIVER.z0 + 1.0, RIVER.z1 - 1.0, M.water, -0.5, 20);
    // a estrada de terra ao longo de x, e um caminho até a barraca de rádio
    if (TERRAIN_HD2) {   // u ao longo do caminho (4 m), v atravessando (os sulcos seguem o caminho)
      b.add(quad(V(-120, 0.02, ROAD_Z + 2.6), V(160, 0.02, ROAD_Z + 2.6), V(160, 0.02, ROAD_Z - 2.6), V(-120, 0.02, ROAD_Z - 2.6), 280 / 4, 1), M.dirt);
      b.add(quad(V(37, 0.021, 16), V(37, 0.021, ROAD_Z), V(33, 0.021, ROAD_Z), V(33, 0.021, 16), (16 - ROAD_Z) / 4, 1), M.dirt);
    } else {
    b.add(quad(V(-120, 0.02, ROAD_Z + 2.6), V(160, 0.02, ROAD_Z + 2.6), V(160, 0.02, ROAD_Z - 2.6), V(-120, 0.02, ROAD_Z - 2.6), 28, 1), M.dirt);
    b.add(quad(V(33, 0.021, 16), V(37, 0.021, 16), V(37, 0.021, ROAD_Z), V(33, 0.021, ROAD_Z), 1, 2), M.dirt);
    }

    // ---- o tanque inflável (tamanho de um Sherman: ~5,8 x 2,6 x 2,7 m), cantos arredondados = borracha cheia ----
    const tankB = (bb: Batch) => {
      for (const sx of [-1, 1]) {   // esteiras
        bb.add(rbox(0.62, 1.0, 6.0, 0.3), M.track, at(sx * 1.0, 0.5, 0));
        for (let k = -2; k <= 2; k++) bb.add(new THREE.CylinderGeometry(0.3, 0.3, 0.66, 20).rotateZ(Math.PI / 2), M.steel, at(sx * 1.0, 0.36, k * 1.15));
      }
      bb.add(rbox(2.5, 1.0, 5.4, 0.32), M.rubber, at(0, 1.25, 0));          // casco
      bb.add(rbox(2.2, 0.6, 1.3, 0.28), M.rubber, at(0, 1.2, -2.55));       // frente inclinada
      bb.add(new THREE.CylinderGeometry(0.98, 1.06, 0.82, 40), M.rubber, at(0, 2.15, 0.2));   // torre
      bb.add(new THREE.SphereGeometry(0.98, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.35, 1), M.rubber, at(0, 2.55, 0.2));
      bb.add(new THREE.CylinderGeometry(0.1, 0.13, 2.7, 16).rotateX(Math.PI / 2), M.rubber, at(0, 2.2, -2.35));   // canhão
      bb.add(new THREE.CylinderGeometry(0.26, 0.26, 0.5, 20).rotateX(Math.PI / 2), M.rubber, at(0, 2.2, -0.95));
      bb.add(new THREE.CylinderGeometry(0.32, 0.32, 0.14, 20), M.rubber, at(0.4, 2.75, 0.45));          // escotilha
      for (const sx of [-1, 1]) bb.add(new THREE.PlaneGeometry(0.9, 0.9).rotateY(sx * Math.PI / 2), M.star, at(sx * 1.08, 2.15, 0.2));   // a estrela na torre
      bb.add(new THREE.PlaneGeometry(0.75, 0.75).rotateY(Math.PI), M.star, at(0, 1.35, -2.73));
    };
    const tankGroup = () => { const g = new THREE.Group(), bb = new Batch(); tankB(bb); bb.build(g); return g; };
    const proto = tankGroup();
    const place = (g: THREE.Object3D, p: [number, number, number], yaw = 0) => { g.position.set(p[0], p[1], p[2]); g.rotation.y = yaw; R.add(g); return g; };
    for (const x of ROW_X) place(proto.clone(), [x, 0, ROW_Z + (Math.abs(x) % 14 ? 0.6 : -0.4)], 0.04 * Math.sin(x));
    for (const p of ROW2) place(proto.clone(), p, 0.06 * Math.cos(p[0]));
    this.hero.add(proto.clone()); place(this.hero, HERO);
    this.flat.add(proto.clone()); place(this.flat, FLAT, -0.35);
    this.lift.add(proto.clone()); place(this.lift, LIFT, 0);
    for (const x of FAKE_X) place(proto.clone(), [x, 0, FAKE_Z + ((x / 7) % 2 ? 0.5 : -0.5)], Math.PI + 0.05 * Math.sin(x));   // a fileira falsa olha para o rio
    // canhões infláveis entre os tanques da margem
    for (const x of [33.5, 47.5, 61.5, 75.5, 89.5, 103.5]) {
      b.add(rbox(1.6, 0.7, 1.4, 0.25), M.rubber, at(x, 0.55, FAKE_Z + 1));
      b.add(new THREE.CylinderGeometry(0.09, 0.14, 3.2, 14).rotateX(Math.PI / 2 - 0.35), M.rubber, at(x, 1.3, FAKE_Z - 0.4));
      for (const sx of [-1, 1]) b.add(new THREE.CylinderGeometry(0.45, 0.45, 0.2, 18).rotateZ(Math.PI / 2), M.track, at(x + sx * 0.9, 0.45, FAKE_Z + 1));
    }

    // ---- o compressor e a mangueira até o tanque murcho ----
    b.add(rbox(1.0, 0.8, 0.7, 0.08), M.steel, at(FLAT[0] - 3.4, 0.4, FLAT[2] - 0.6));
    b.add(new THREE.CylinderGeometry(0.28, 0.28, 1.0, 18).rotateZ(Math.PI / 2), M.dark, at(FLAT[0] - 3.4, 0.95, FLAT[2] - 0.6));
    { const c = new THREE.CatmullRomCurve3([V(FLAT[0] - 2.9, 0.35, FLAT[2] - 0.6), V(FLAT[0] - 2.2, 0.06, FLAT[2] - 1.2), V(FLAT[0] - 1.3, 0.06, FLAT[2] - 0.4), V(FLAT[0] - 0.9, 0.3, FLAT[2])]);
      b.add(new THREE.TubeGeometry(c, 30, 0.05, 8), M.dark); }

    // ---- a barraca dos artistas (aberta para -z): mastros, telhado de lona, mesa, cavalete, latas de tinta ----
    { const [tx, , tz] = TENT, w = 4.4, d = 3.4, h = 2.6, hw = w / 2, hd = d / 2;
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) b.add(cyl(0.05, 0.05, h - 0.4, 8), M.pole, at(tx + sx * hw, 0, tz + sz * hd));
      b.add(cyl(0.05, 0.05, h + 0.4, 8), M.pole, at(tx, 0, tz + hd));   // sem o mastro do meio na frente (não tapa os artistas)
      for (const sx of [-1, 1]) b.add(quad(V(tx + sx * (hw + 0.3), h - 0.5, tz - hd - 0.3), V(tx, h + 0.4, tz - hd - 0.3), V(tx, h + 0.4, tz + hd + 0.3), V(tx + sx * (hw + 0.3), h - 0.5, tz + hd + 0.3), 2, 2), M.lona);
      b.add(quad(V(tx - hw, 0, tz + hd), V(tx + hw, 0, tz + hd), V(tx + hw, h - 0.4, tz + hd), V(tx - hw, h - 0.4, tz + hd), 2, 1), M.lona);
      b.add(boxGeo(V(tx - 1.6, 0.72, tz + 0.7), V(tx + 0.2, 0.78, tz + 1.4)), M.wood);
      for (const [lx, lz] of [[-1.5, 0.75], [0.1, 0.75], [-1.5, 1.35], [0.1, 1.35]]) b.add(boxGeo(V(tx + lx, 0, tz + lz), V(tx + lx + 0.06, 0.72, tz + lz + 0.06)), M.wood);
      cans.forEach((m, i) => b.add(cyl(0.11, 0.11, 0.2, 16), m, at(tx - 1.4 + i * 0.36, 0.78, tz + 1.0 + (i % 2) * 0.18)));
      b.add(cyl(0.16, 0.16, 0.3, 16), cans[0], at(tx + 1.4, 0, tz - 0.5)); b.add(cyl(0.16, 0.16, 0.3, 16), cans[1], at(tx + 1.75, 0, tz - 0.3));
      // o cavalete com o desenho do tanque
      const ex = tx + 1.75, ez = tz + 0.1;
      for (const sx of [-1, 1]) b.add(boxGeo(V(ex + sx * 0.45 - 0.03, 0, ez), V(ex + sx * 0.45 + 0.03, 1.9, ez + 0.05)), M.wood);
      b.add(quad(V(ex + 0.6, 0.85, ez - 0.03), V(ex - 0.6, 0.85, ez - 0.03), V(ex - 0.6, 1.75, ez - 0.03), V(ex + 0.6, 1.75, ez - 0.03)), M.sketch);
      // rolos de lona e um tanque meio pintado no chão ao lado
      for (let k = 0; k < 3; k++) b.add(new THREE.CylinderGeometry(0.22, 0.22, 1.6, 16).rotateZ(Math.PI / 2), M.lonaOut, at(tx - 3.2, 0.22 + k * 0.4 * (k === 2 ? 1 : 0), tz + 0.6 + (k === 1 ? 0.45 : 0)));
    }
    // outras barracas do acampamento (pirâmide), caixotes e galões
    const ptent = (x: number, z: number, s = 1) => {
      const h = 2.8 * s, r = 2.0 * s, P = [V(x - r, 0, z - r), V(x + r, 0, z - r), V(x + r, 0, z + r), V(x - r, 0, z + r)], top = V(x, h, z);
      for (let i = 0; i < 4; i++) { const g = new THREE.BufferGeometry().setFromPoints([P[i], P[(i + 1) % 4], top]); g.computeVertexNormals(); g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 1], 2)); b.add(g, M.lona); }
      b.add(cyl(0.04, 0.04, h + 0.3, 6), M.pole, at(x, 0, z));
    };
    for (const [x, z, s] of [[-22, 4, 1], [-28, 9, 0.9], [-19, -12, 1.1], [12, -14, 1], [-36, -2, 1], [50, -12, 0.9], [27, 10, 0.85]] as [number, number, number][]) ptent(x, z, s);
    const R0 = rng(22);
    for (let i = 0; i < 26; i++) { const x = -30 + R0() * 80, z = -12 + R0() * 26; if (Math.abs(z - ROAD_Z) < 3.2 || Math.hypot(x - TENT[0], z - TENT[2]) < 4 || Math.hypot(x - FLAT[0], z - FLAT[2]) < 5 || Math.hypot(x - LIFT[0], z - LIFT[2]) < 5.5 || Math.hypot(x - TRUCK[0], z - TRUCK[2]) < 5 || Math.hypot(x - RADIO[0], z - RADIO[2]) < 4.5) continue;
      if (i % 3) b.add(boxGeo(V(x, 0, z), V(x + 0.8, 0.6, z + 0.6)), M.crate); else b.add(rbox(0.35, 0.5, 0.18, 0.04), M.steel, at(x, 0.25, z)); }

    // ---- estrada: cerca de madeira, fardos de feno, casas de fazenda francesas ----
    for (let x = -60; x < 120; x += 2.4) { if (Math.abs(x - LIFT[0]) < 8) continue;
      b.add(boxGeo(V(x, 0, ROAD_Z - 3.2), V(x + 0.1, 1.0, ROAD_Z - 3.1)), M.pole);
      if (x + 2.4 < 120 && Math.abs(x + 2.4 - LIFT[0]) >= 8) for (const y of [0.45, 0.85]) b.add(boxGeo(V(x, y, ROAD_Z - 3.19), V(x + 2.4, y + 0.08, ROAD_Z - 3.12)), M.pole); }
    for (const [x, z] of [[8, -14], [14, -19], [30, -15], [-6, -18], [44, -20]]) { b.add(cyl(0.9, 0.9, 1.3, 24), M.hay, at(x, 0, z)); b.add(new THREE.SphereGeometry(0.9, 24, 8, 0, 7, 0, Math.PI / 2).scale(1, 0.5, 1), M.hay, at(x, 1.3, z)); }
    house(b, 4, -30, 0, 9, 7, 6.2, 4); house(b, 18, -32, 0, 8, 7, 5.6, 1); house(b, 33, -29, 0.2, 7, 6, 5.0, 6); house(b, -12, -31, -0.15, 8, 7, 6.4, 3);

    // ---- o caminhão do alto-falante (cabine para -z, o alto-falante aponta para +z, para o rio) ----
    { const [x, , z] = TRUCK;
      b.add(rbox(2.3, 1.6, 2.0, 0.12), M.steel, at(x, 1.4, z - 2.6));
      b.add(boxGeo(V(x - 1.2, 0.8, z - 1.6), V(x + 1.2, 2.6, z + 2.6)), M.lonaOut);
      b.add(boxGeo(V(x - 1.25, 0.6, z - 3.6), V(x + 1.25, 0.8, z + 2.7)), M.dark);
      for (const sz of [-2.8, 0.6, 1.9]) for (const sx of [-1, 1]) b.add(new THREE.CylinderGeometry(0.5, 0.5, 0.4, 24).rotateZ(Math.PI / 2), M.tire, at(x + sx * 1.15, 0.5, z + sz));
      b.add(new THREE.CylinderGeometry(1.15, 0.28, 1.7, 32, 1, true).rotateX(Math.PI / 2), M.horn, at(x, 3.4, z + 1.9));   // o alto-falante (230 kg)
      b.add(rbox(0.9, 0.9, 0.8, 0.1), M.dark, at(x, 3.0, z + 0.6));
      b.add(boxGeo(V(x - 0.15, 2.6, z + 0.4), V(x + 0.15, 3.0, z + 0.8)), M.steel);
    }
    // ---- a barraca de rádio (x 40..44, z 12..16): porta na frente e na lateral ----
    { const [x, , z] = RADIO, x0 = x - 2, x1 = x + 2, z0 = z - 2, z1 = z + 2, h = 2.4;
      // frente com porta de verdade (a câmera entra pela da frente), abas enroladas em cima
      const wallDoor = (zz: number, d0: number, d1: number, dh: number) => {
        b.add(quad(V(x0, 0, zz), V(d0, 0, zz), V(d0, h, zz), V(x0, h, zz), 1, 1), M.lona);
        b.add(quad(V(d1, 0, zz), V(x1, 0, zz), V(x1, h, zz), V(d1, h, zz), 1, 1), M.lona);
        b.add(quad(V(d0, dh, zz), V(d1, dh, zz), V(d1, h, zz), V(d0, h, zz), 1, 1), M.lona);
        b.add(new THREE.CylinderGeometry(0.11, 0.11, d1 - d0 + 0.2, 12).rotateZ(Math.PI / 2), M.lonaOut, at((d0 + d1) / 2, dh + 0.08, zz));
        for (const dx of [d0, d1]) b.add(boxGeo(V(dx - 0.03, 0, zz - 0.03), V(dx + 0.03, dh, zz + 0.03)), M.wood);
      };
      wallDoor(z0, x - 0.85, x + 0.75, 2.05);
      b.add(quad(V(x0, 0, z1), V(x1, 0, z1), V(x1, h, z1), V(x0, h, z1), 2, 1), M.lona);   // fundo (atrás dele, um tanque da fileira)
      { const d0 = z - 0.5, d1 = z + 1.0, dh = 2.05;   // porta na lateral esquerda (x0): a câmera sai por ela, entre dois tanques
        b.add(quad(V(x0, 0, z0), V(x0, 0, d0), V(x0, h, d0), V(x0, h, z0), 1, 1), M.lona);
        b.add(quad(V(x0, 0, d1), V(x0, 0, z1), V(x0, h, z1), V(x0, h, d1), 1, 1), M.lona);
        b.add(quad(V(x0, dh, d0), V(x0, dh, d1), V(x0, h, d1), V(x0, h, d0), 1, 1), M.lona);
        b.add(new THREE.CylinderGeometry(0.11, 0.11, d1 - d0 + 0.2, 12).rotateX(Math.PI / 2), M.lonaOut, at(x0, dh + 0.08, (d0 + d1) / 2));
        for (const dz of [d0, d1]) b.add(boxGeo(V(x0 - 0.03, 0, dz - 0.03), V(x0 + 0.03, dh, dz + 0.03)), M.wood); }
      b.add(quad(V(x1, 0, z1), V(x1, 0, z0), V(x1, h, z0), V(x1, h, z1), 2, 1), M.lona);
      for (const sx of [-1, 1]) b.add(quad(V(x + sx * 2.2, h - 0.1, z0 - 0.2), V(x + sx * 2.2, h - 0.1, z1 + 0.2), V(x, h + 1.0, z1 + 0.2), V(x, h + 1.0, z0 - 0.2), 2, 2), M.lona);
      b.add(boxGeo(V(x - 0.8, 0.74, z + 0.3), V(x + 1.6, 0.8, z + 1.2)), M.wood);
      for (const [lx, lz] of [[-0.75, 0.35], [1.5, 0.35], [-0.75, 1.1], [1.5, 1.1]]) b.add(boxGeo(V(x + lx, 0, z + lz), V(x + lx + 0.06, 0.74, z + lz + 0.06)), M.wood);
      b.add(rbox(0.9, 0.5, 0.45, 0.04), M.radio, at(x - 0.1, 1.05, z + 0.75));
      b.add(boxGeo(V(x - 0.5, 0.95, z + 0.52), V(x - 0.05, 1.12, z + 0.53)), M.dark);
      const dials = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.1).rotateY(Math.PI), this.bulbOff); dials.position.set(x - 0.28, 1.2, z + 0.515); dials.layers.set(NOINK); this.dials = dials; R.add(dials);
      b.add(new THREE.CylinderGeometry(0.012, 0.012, 1.6, 6), M.steel, at(x + 0.2, 1.3 + 0.8, z + 0.8));   // antena
    }

    // ---- a ponte de barcos (o exército de verdade) ----
    for (let z = RIVER.z0 - 1; z < RIVER.z1 + 1; z += 2.6) b.add(rbox(3.6, 0.7, 2.0, 0.25), TERRAIN_HD2 ? M.pontoon : M.dark, at(BRIDGE_X, -0.35, z + 1.3));
    if (TERRAIN_HD2) {   // tábuas separadas (topo em 0,35 m, como antes), vigas e corda nos postes
      const bd = new Batch(), gd = new THREE.Group();   // o deck sem contorno toon (o contorno em cada tábua listrava tudo)
      plankDeck(bd, BRIDGE_X, RIVER.z0 - 3, RIVER.z1 + 3, 0.30, 1.7, M.deck, M.woodDark, M.woodDark);
      for (const sx of [-1, 1]) for (const yy of [1.15, 0.78]) ropeRail(bd, BRIDGE_X + sx * 1.65, RIVER.z0 - 2, RIVER.z1 + 1, 3, yy, M.rope);
      bd.build(gd); gd.traverse((o) => o.layers.set(NOINK)); R.add(gd);

    } else
    b.add(boxGeo(V(BRIDGE_X - 1.7, 0.15, RIVER.z0 - 3), V(BRIDGE_X + 1.7, 0.35, RIVER.z1 + 3), 2), M.wood);
    for (let z = RIVER.z0 - 2; z < RIVER.z1 + 2; z += 3) for (const sx of [-1, 1]) b.add(cyl(0.04, 0.04, 0.9, 6), M.pole, at(BRIDGE_X + sx * 1.65, 0.35, z));
    // 2024: o lugar dos veteranos, na margem (bandeirolas sem símbolo, cadeiras)
    for (let k = -3; k <= 3; k++) if (Math.abs(k) > 1) { b.add(boxGeo(V(VETS[0] + k * 0.9 - 0.25, 0.45, VETS[2] + 2.2), V(VETS[0] + k * 0.9 + 0.25, 0.5, VETS[2] + 2.7)), M.wood);
      b.add(boxGeo(V(VETS[0] + k * 0.9 - 0.25, 0.5, VETS[2] + 2.65), V(VETS[0] + k * 0.9 + 0.25, 1.0, VETS[2] + 2.7)), M.wood); }

    // ---- árvores: bosques em volta do campo e na outra margem ----
    const tree = (x: number, z: number, s: number, k: number) => {
      b.add(cyl(0.3 * s, 0.22 * s, 3.0 * s, 8), M.bark, at(x, 0, z));
      b.add(new THREE.IcosahedronGeometry(2.1 * s, 1), [M.leafA, M.leafB, M.leafC][k % 3], at(x, 4.3 * s, z));
      b.add(new THREE.IcosahedronGeometry(1.5 * s, 1), [M.leafB, M.leafC, M.leafA][k % 3], at(x + 0.9 * s, 5.4 * s, z - 0.4 * s));
    };
    const R1 = rng(7);
    for (let i = 0; i < 160; i++) { const x = -110 + R1() * 240, z = -70 + R1() * 112; if (z > RIVER.z0 - 6 || (x > -52 && x < 118 && z > -24)) continue; tree(x, z, 0.9 + R1() * 0.6, i); }   // bosques só fora do caminho da câmera
    for (let i = 0; i < 60; i++) { const x = -120 + i * 4.3 + R1() * 2, z = RIVER.z1 + 5 + R1() * 14; if (Math.abs(x - GLINT[0]) < 3) continue; tree(x, z, 1 + R1() * 0.5, i); }
    b.build(R);
    if (TERRAIN_HD2) {   // tufos de capim 3D perto do caminho da câmera (fora da estrada, do rio, da ponte e do tanque murcho)
      const pts = TRAVEL22.flatMap(([, p, l]) => [p, l]) as [number, number, number][];
      const keep = (x: number, z: number) => Math.abs(z - ROAD_Z) > 2.9 && z < RIVER.z0 - 2.3 && Math.hypot(x - FLAT[0], z - FLAT[2]) > 4.3
        && !(x > 32.6 && x < 37.4 && z > ROAD_Z && z < 16.2) && !(Math.abs(x - BRIDGE_X) < 2.2 && z > RIVER.z0 - 4);
      tufts(R, pts, keep, tuftMat()).layers.set(NOINK);
    }

    // ---- luzes de fonte real à noite: lampião do caminhão, lâmpada da barraca de rádio, lampiões da ponte ----
    const lamp = (x: number, y: number, z: number, i: number, dist: number) => {
      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), this.bulbOff); bulb.position.set(x, y, z); bulb.layers.set(NOINK); R.add(bulb);
      const l = new THREE.PointLight("#ffc27a", 0, dist, 1.6); l.position.set(x, y, z); R.add(l); this.lamps.push({ l, i, bulb });
    };
    lamp(TRUCK[0] - 1.35, 2.7, TRUCK[2] - 1.0, 60, 12);
    lamp(RADIO[0] + 0.6, 2.2, RADIO[2] + 0.4, 40, 7);
    lamp(BRIDGE_X - 1.7, 1.3, RIVER.z0 - 2, 25, 10); lamp(BRIDGE_X + 1.7, 1.3, RIVER.z1 + 2, 25, 10);
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** sol de dia (de trás da câmera, à direita), nascer do sol (baixo, à esquerda, nos veteranos) e lua */
  private sunDir(tod: number) {
    const day = new THREE.Vector3(0.45, 0.78, -0.5).normalize(), gold = new THREE.Vector3(-0.55, 0.14, -0.82).normalize(), moon = new THREE.Vector3(0.35, 0.62, -0.7).normalize();
    return (tod <= 1 ? day.clone().lerp(gold, tod) : gold.clone().lerp(moon, tod - 1)).normalize();
  }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, tod = tod22(t), L = lightAt(tod), K = lookAt(tod), lname = todName(tod);
    const c = camAt(1, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.1; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const sunDir = this.sunDir(tod);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.15 + 8, 14, 90);
    this.sun.position.copy(focus).addScaledVector(sunDir, 260); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 560; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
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
    // ---- os tanques que se mexem ----
    this.hero.rotation.set(swayAt(t), 0, swayAt(t, 1) * 0.8); this.hero.position.y = 0.02 * Math.max(0, Math.sin(2 * Math.PI * t / 3.65));
    const k = inflateAt(t);
    this.flat.scale.set(1.06 - 0.06 * k, Math.max(0.16, k), 1.04 - 0.04 * k);   // murcho: um monte baixo de borracha, ainda com a forma
    this.flat.rotation.set(0.03 * (1 - k), -0.35, 0.04 * (1 - k));
    const li = liftAt(t); this.lift.position.y = li.y; this.lift.rotation.y = li.yaw;
    // ---- luzes da noite ----
    const night = THREE.MathUtils.clamp((tod - 1.2) / 0.6, 0, 1) * (t < 63.5 ? 1 : 0);
    for (const { l, i, bulb } of this.lamps) { l.intensity = i * night; bulb.material = night > 0.3 ? this.bulbOn : this.bulbOff; }
    this.dials.material = night > 0.3 ? this.dialOn : this.bulbOff;
    // ---- elenco + efeitos ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(lname, camInfo);
    const st: Stage = { places: [], fx: [] };
    ep22(camInfo, t, st);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const tint = lname === "golden" ? "#ffcf9e" : "#ffffff";
    CLOUD.uCamWorld.value.copy(cam.matrixWorld);
    CLOUD.uCloud.value.set(0.45 * (1 - THREE.MathUtils.clamp(tod / 1.1, 0, 1)), 1.6 * t, 0.7 * t, 0.035);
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
    return focus;
  }
}

/** água do Reno: azul esverdeado escuro com cristas */
const waterTex = () => ctex("water22", 512, 512, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, "#2f6f8a"); gr.addColorStop(0.5, "#2a6680"); gr.addColorStop(1, "#2f6f8a");
  g.fillStyle = gr; g.fillRect(0, 0, 512, 512); g.lineCap = "round";
  for (let i = 0; i < 110; i++) { const x = r() * 512, y = r() * 512, l = 30 + r() * 70; g.strokeStyle = ["rgba(140,200,215,.5)", "rgba(200,235,240,.5)"][i % 2]; g.lineWidth = 3 + r() * 3;
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 6, x + l, y); g.stroke(); }
});
export type V3 = [number, number, number];
