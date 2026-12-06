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
import { Pool, Actor, Fx, stageSetup, Stage, fxGlow } from "./cast";
import { ep31, carL, watch7 } from "./cast31";
import { FPS, SETS, SetId, W, A, C, shotAt, cam31, boltAt, boltVisible, BOLTS31, Bolt, FLASH_ENV, carPos, TREE7, N, smooth, clamp01, hatSmoke1, cloudGlow1, type V3 } from "./f31";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
let ASSETS: { imp: Record<string, Imp>; tex: Record<string, Tex>; storm: THREE.Texture; night: THREE.Texture } | null = null;
const TEXS: [string, string][] = [["forest_ground_04", "raio"], ["asphalt_02", "raio"], ["mossy_rock", "raio"], ["brown_planks_04", "raio"]];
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
    ]).then(([car, ms, ts, storm, night]) => {
      ASSETS = { imp: Object.fromEntries(ms), tex: Object.fromEntries(ts), storm, night };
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

type Light = { hdr: "storm" | "night"; bgI: number; envI: number; dir: V3; sunI: number; sunCol: string; sky: string; gnd: string; hemiI: number;
  fog: [string, number, number]; char: V3; side: V3; stage: "day" | "night"; skyTint: V3 };
const L_STORM: Light = { hdr: "storm", bgI: 0.5, envI: 0.45, dir: [0.45, 0.55, 0.7], sunI: 1.9, sunCol: "#c6bff0", sky: "#9a94e6", gnd: "#5a5068", hemiI: 1.9, fog: ["#5c5e7a", 18, 230], char: [1.0, 0.95, 1.0], side: [0.82, 0.82, 1.0], stage: "day", skyTint: [0.16, 0.15, 0.24] };
const L_NIGHTRAIN: Light = { hdr: "night", bgI: 0.2, envI: 0.16, dir: [-0.5, 0.75, 0.45], sunI: 2.2, sunCol: "#8fa6ff", sky: "#7484e0", gnd: "#363654", hemiI: 2.8, fog: ["#28325a", 12, 95], char: [1.0, 0.9, 0.82], side: [0.74, 0.78, 1.0], stage: "night", skyTint: [0.08, 0.095, 0.17] };
const lightAt31 = (t: number): Light => (shotAt(t).light === "nightRain" ? L_NIGHTRAIN : L_STORM);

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
    const ridges = (G: THREE.Group, id: SetId, cz: number) => { const add = adder(G);
      for (let ring = 0; ring < 3; ring++) for (let i = 0; i < 9; i++) { const w = 90 + r() * 80, h = 22 + ring * 16 + r() * 18, g = new THREE.ConeGeometry(w, h, 7, 3); const p = g.attributes.position;
        for (let j = 0; j < p.count; j++) p.setY(j, p.getY(j) + (r() - 0.5) * 4); g.computeVertexNormals();
        add(g, new THREE.MeshStandardMaterial({ color: "#2c3448", roughness: 1, flatShading: true }), M(id, (i - 4) * 110 + (r() - 0.5) * 60, h / 2 - 6, cz - 160 - ring * 120 - r() * 40), false); } };

    // ================= A: a clareira na tempestade =================
    {
      const G = this.G.A, add = adder(G);
      { const g = new THREE.PlaneGeometry(320, 320, 160, 160).rotateX(-Math.PI / 2), p = g.attributes.position;
        for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z), k = smooth((d - 9) / 25);
          p.setY(i, k * (1.6 * Math.sin(x * 0.07 + 1) * Math.cos(z * 0.06) + 0.8 * Math.sin(x * 0.19 + z * 0.13)) + 0.04 * Math.sin(x * 2.1) * Math.sin(z * 1.7)); }
        g.computeVertexNormals(); add(g, Mground, M("A", 0, 0, -40), false); }
      add(new THREE.PlaneGeometry(2400, 2400).rotateX(-Math.PI / 2), Mground, M("A", 0, -2.6, -40), false);   // o chão até o horizonte (senão o céu aparece embaixo, entre os troncos)
      ridges(G, "A", -40);
      for (let i = 0; i < 14; i++) { const a = r() * Math.PI * 2, d = 4 + r() * 8; if (Math.sin(a) > 0.55 && Math.abs(Math.cos(a)) < 0.6) continue; add(rockGeo(500 + i, 0.25 + r() * 0.45), Mrock, M("A", Math.cos(a) * d, 0.05, Math.sin(a) * d - 1, r() * 6)); }
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M("A", x, 0, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (let i = 0; i < 260; i++) { const a = r() * Math.PI * 2, d = 9 + Math.pow(r(), 0.7) * 70, x = Math.cos(a) * d, z = Math.sin(a) * d - 2; if (z > 4 && Math.abs(x) < 9) continue; put("fir_tree_01", x, z, 0.32 + r() * 0.18); }
      for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = 2.5 + r() * 9, x = Math.cos(a) * d, z = Math.sin(a) * d - 1; if (z > 1.5 && Math.abs(x) < 1.6) continue; put(r() < 0.5 ? "shrub_01" : "grass_medium_02", x, z, 0.45 + r() * 0.5); }
      impostors(G, place, new THREE.Color(0.78, 0.8, 0.86));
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

    // ================= os raios (geometria pronta, ligados por quadro) =================
    BOLTS31.forEach((b, i) => {
      // os extremos do raio por quadro (o arco da janela acompanha o carro andando)
      let ends = (_t: number): [THREE.Vector3, THREE.Vector3] => [V(...W(b.set, b.top)), V(...W(b.set, b.hit))], gs = 2.4;
      if (b.car && i === 1) { const tz = TREE7[2]; ends = () => [V(...W("C", [TREE7[0] - 8, 46, tz - 26])), V(...W("C", [TREE7[0], 7.5, tz]))]; gs = 3; }
      if (b.car && i === 2) { ends = (tt) => [V(...W("C", carL(tt, [-1.45, 1.22, -1.35]))), V(...W("C", carL(tt, [-0.55, 0.82, 0.3])))]; gs = 0.35; }   // vem de fora (o clarão da árvore, fora do quadro) e entra pela janela até o ombro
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
    const L = lightAt31(t), As = ASSETS!;
    const dir = V(...L.dir).normalize();
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    this.sun.position.copy(focus).addScaledVector(dir, 80); this.sun.target.position.copy(focus);
    const s = this.sun.shadow.camera; s.left = -12; s.right = 12; s.top = 12; s.bottom = -12; s.near = 1; s.far = 200; s.updateProjectionMatrix();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI;
    const env = L.hdr === "storm" ? As.storm : As.night;
    scene.background = new THREE.Color("#000000"); scene.backgroundIntensity = 1;
    { const sm = this.sky.material as THREE.MeshBasicMaterial; if (sm.map !== env) { sm.map = env; sm.needsUpdate = true; } sm.color.setRGB(...L.skyTint); this.sky.position.copy(cam.position); this.sky.rotation.y = L.hdr === "storm" ? Math.PI / 2 : 0; }   // a massa de nuvens do HDRI (+x) na frente da câmera (-z) scene.environment = env; scene.environmentIntensity = L.envI;
    scene.fog = new THREE.Fog(L.fog[0], L.fog[1], L.fog[2]);
    CHAR.uCharTint.value.set(...L.char); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);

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
      const lowP = bt.i === 2 ? V(...W("C", carL(t, [-0.5, 1.4, 0.0]))) : hit0.clone().lerp(top0, 6 / Math.max(6, top0.distanceTo(hit0)));
      this.flashL.position.copy(lowP); this.flashL.intensity = (bt.i === 2 ? 25 : 520) * bt.k; this.flashL.distance = bt.i === 2 ? 6 : 90;
      this.skyFlash.intensity = (bt.i === 2 ? 0.6 : 1.6) * bt.k;
      (this.sky.material as THREE.MeshBasicMaterial).color.setRGB(...(L.skyTint.map((v) => v * (1 + 1.6 * bt.k)) as V3));
    }

    // ---- A ----
    this.scorch.visible = set === "A" && t > BOLTS31[0].t;
    (this.cloudSprite.material as THREE.MeshBasicMaterial).color.setScalar(sc === 1 ? 1.4 * cloudGlow1(t) : 0);
    this.charFill.intensity = 0;
    if (sc === 1) { this.charFill.position.set(...A([0.6, 1.6, 1.4])); this.charFill.intensity = 2.6; }

    // ---- C: o carro ----
    if (set === "C") { const p = carPos(t); this.car.g.position.set(...C(p)); this.car.g.rotation.y = SETS.C.yaw; const roll = -carSpin(t); this.car.wheels.forEach((w) => (w.rotation.x = roll));
      this.dashL.intensity = 1.1; this.carFill.intensity = 8.0; } else { this.dashL.intensity = 0; this.carFill.intensity = 0; }

    // ---- chuva ----
    const rk = shot.rain ?? 0;
    this.rain.forEach((m, i) => { m.visible = rk > 0; if (!m.visible) return; const d = [1.6, 3.2, 6.0][i], h = 2 * d * Math.tan((cam.fov * Math.PI) / 360), w = h * (1080 / 1920);
      const fw = V(0, 0, -1).applyQuaternion(cam.quaternion); m.position.copy(cam.position).addScaledVector(fw, d); m.quaternion.copy(cam.quaternion); m.scale.set(w * 1.2, h * 1.2, 1);
      const mt = m.material as THREE.MeshBasicMaterial; mt.opacity = rk * [0.45, 0.6, 0.7][i] * (1 + 0.8 * (bt?.k ?? 0)); const map = mt.map!; map.repeat.set(1.2 + i * 0.6, 1 + i * 0.5); map.offset.set(0.13 * i, (t * (2.6 - 0.5 * i)) % 1); });

    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(L.stage, camInfo);
    const st: Stage = { places: [], fx: [] };
    ep31(camInfo, t, st);
    // fumaça: do chapéu (cena 1), das sobrancelhas e do relógio (cena 7)
    const smoke = (x: number, y: number, z: number, k: number, n: number, key: string, sz = 0.16, col = "rgba(150,145,160,0.75)", rise = 0.55) => { for (let i = 0; i < n; i++) { const u = ((t * 0.9 + i / n) % 1), q = [x + 0.06 * Math.sin(i * 2.3 + t * 2), y + rise * u, z] as V3;
      st.fx.push({ key, cw: 256, ch: 256, draw: (p) => fxGlow(p, col), x: q[0], y: q[1], z: q[2], w: sz * (0.6 + u) * k, h: sz * (0.6 + u) * k, soft: true }); } };
    if (sc === 1) { const k = hatSmoke1(t); if (k > 0) { const q = A([0.0, 1.95, 0.05]); smoke(q[0], q[1], q[2], k, 7, "fumo31"); const g2 = A([BOLTS31[0].hit[0], 0.1, BOLTS31[0].hit[2]]); smoke(g2[0], g2[1], g2[2], k, 6, "fumo31", 0.3); } }
    if (sc === 7 && t > N.ele) { const k = clamp01((t - N.ele) / 0.4); const hd = C(carL(t, [-0.4, 1.42, 0.42])); if (t > N.queimou - 0.3) smoke(hd[0], hd[1], hd[2], 0.6 * k, 5, "fumo31b", 0.1);
      const w = C(watch7(t)); if (t > 31.6) smoke(w[0], w[1] + 0.03, w[2], clamp01((t - 31.6) / 0.4), 9, "fumo31c", 0.15, "rgba(225,222,235,0.95)", 0.3); }   // o relógio fumegando, na mão apoiada na porta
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
/** quanto as rodas giraram (rad) */
const carSpin = (t: number) => { const p = carPos(t); return -p[2] / 0.33; };
