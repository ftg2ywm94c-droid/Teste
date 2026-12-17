// C1 (NÃO POSTAR): o mundo 3D. §14/§15/§16: PBR com texturas de foto CC0 (Poly Haven), HDRI no céu, e o MAPA DE AMBIENTE DA PRÓPRIA
// CENA (CubeCamera renderizado a cada quadro perto do foco): lataria, vidro, cromado, espinho e vitrines refletem o que está em volta.
// Sol com sombra macia na mesma direção a tomada inteira; fill azul-violeta (sombra nunca preta); contorno nos personagens (cardshade).
// Lugares: R (rua + delegacia + placar + padaria + outdoor + cidade em volta), M (sala de reunião), O (oficina).
import * as THREE from "three";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { staticFile } from "remotion";
import { Kit, V, boxGeo } from "./build";
import { rng } from "./paint";
import { CHAR } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage, SU } from "./cast";
import { epC, steerPts, type PlaceC } from "./castC";
import { makeCar, setDoor, type CarParts } from "./carC";
import * as T from "./placasC";
import {
  FPS, SETS, W, type SetId, type V3, shotAt, camLocal, rollAt, smooth, clamp01, lerp, hash, N, CURB, WALK_Y, FACADE, DP, BOARD, BOARD_S, CROSS_Z, HERO_CAR_R,
  driveAt, TRAFFIC, trafficAt, taxiAt, SETA, motoAt, daysAt, flipPhase, duskAt, nestAt, TABLE, BOARD_M, MEET, WINDOW_M, CAR_O, BENCH_O, BOX_O,
  spikeOn, spikePull, spikeScrew, glassFlash, SPIKE_L,
} from "./fC";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
let A: { tex: Record<string, Tex>; day: THREE.Texture; dusk: THREE.Texture; imp: Record<string, Imp>; car: { carro: THREE.Object3D; roda: THREE.Object3D } } | null = null;
const TEXS: [string, string][] = [["asphalt_02", "corrida"], ["concrete_pavement", "corrida"], ["red_brick_03", "corrida"], ["painted_plaster_wall", "corrida"], ["yellow_plaster", "corrida"],
  ["white_plaster_rough_02", "corrida"], ["clay_roof_tiles_02", "corrida"], ["concrete_floor_02", "corrida"], ["brown_planks_09", "carteiro"], ["wood_table_001", "carteiro"]];
const IMPS = ["tree_small_02", "shrub_01", "island_tree_02"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const tl = new THREE.TextureLoader(), hl = new HDRLoader(), gl = new GLTFLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const hdr = (f: string) => hl.loadAsync(staticFile(f)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; });
    const font = new FontFace("Poppins", `url(${staticFile("calib/Poppins-Bold.ttf")})`, { weight: "bold" });
    kitP = Promise.all([
      font.load().then((f) => { (document.fonts as unknown as { add: (x: FontFace) => void }).add(f); }),
      Promise.all(TEXS.map(([n, d]) => Promise.all([tex(`${d}/ph/${n}/${n}_diff_1k.jpg`, true), tex(`${d}/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`${d}/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hdr("carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_dusk_2_puresky/qwantani_dusk_2_puresky_2k.hdr"),
      fetch(staticFile("gps/env/impostores.json")).then((r) => r.json() as Promise<Record<string, { w: number; h: number; base: number }>>).then((meta) =>
        Promise.all(Object.entries(meta).filter(([n]) => IMPS.includes(n)).map(([n, m]) =>
          tl.loadAsync(staticFile(`gps/env/${n}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [n, { tex: t, ...m }] as const; })))),
      gl.loadAsync(staticFile("gps/carro27.glb")).then((g) => { const k: Record<string, THREE.Object3D> = {}; g.scene.traverse((x) => { if (x.name === "carro" || x.name === "roda") k[x.name] = x; }); return k; }),
    ]).then(([, ts, day, dusk, ims, car]) => { A = { tex: Object.fromEntries(ts), day, dusk, imp: Object.fromEntries(ims), car: car as { carro: THREE.Object3D; roda: THREE.Object3D } }; return {} as Kit; });
  }
  return kitP;
};

const TAU = Math.PI * 2;
const cA = new THREE.Color(), cB = new THREE.Color();
type Light = { sunDir: V3; sunCol: string; sunI: number; sky: string; gnd: string; hemiI: number; envI: number; bgI: number; fog: [string, number, number]; char: V3; side: V3; fill: number };
const LIGHTS: Record<"dia" | "dourado" | "sala" | "oficina", Light> = {
  dia: { sunDir: [-0.62, 0.6, 0.5], sunCol: "#fff1dc", sunI: 3.2, sky: "#bcd4f2", gnd: "#7a6a86", hemiI: 0.95, envI: 0.75, bgI: 0.95, fog: ["#cfdcec", 60, 420], char: [1.02, 0.99, 0.96], side: [0.86, 0.88, 1.0], fill: 0.7 },
  dourado: { sunDir: [-0.7, 0.3, 0.64], sunCol: "#ffc488", sunI: 3.0, sky: "#d8b8c8", gnd: "#6a5a7e", hemiI: 0.85, envI: 0.65, bgI: 0.85, fog: ["#e8c8b0", 50, 360], char: [1.08, 0.98, 0.9], side: [0.84, 0.82, 1.0], fill: 0.75 },
  sala: { sunDir: [0.9, 0.42, 0.15], sunCol: "#ffe6c4", sunI: 3.4, sky: "#f4ead8", gnd: "#7a6a70", hemiI: 1.05, envI: 0.6, bgI: 0.9, fog: ["#d8d0c4", 30, 200], char: [1.04, 1.0, 0.96], side: [0.88, 0.88, 1.0], fill: 0.85 },
  oficina: { sunDir: [0.35, 0.7, 0.62], sunCol: "#e8f0ff", sunI: 2.2, sky: "#dfe8f4", gnd: "#6a6070", hemiI: 1.15, envI: 0.7, bgI: 0.9, fog: ["#cfd6dc", 30, 200], char: [1.0, 1.0, 1.02], side: [0.86, 0.88, 1.0], fill: 0.85 },
};
const mixL = (a: Light, b: Light, u: number): Light => ({ ...a, sunDir: [lerp(a.sunDir[0], b.sunDir[0], u), lerp(a.sunDir[1], b.sunDir[1], u), lerp(a.sunDir[2], b.sunDir[2], u)],
  sunCol: "#" + cA.set(a.sunCol).lerp(cB.set(b.sunCol), u).getHexString(), sunI: lerp(a.sunI, b.sunI, u), sky: "#" + cA.set(a.sky).lerp(cB.set(b.sky), u).getHexString(),
  hemiI: lerp(a.hemiI, b.hemiI, u), char: [lerp(a.char[0], b.char[0], u), lerp(a.char[1], b.char[1], u), lerp(a.char[2], b.char[2], u)] });

export class World {
  root = new THREE.Group();
  private pool = new Pool(); private actors: Actor[] = []; private fxs: Fx[] = [];
  private G: Record<"R" | "M" | "O", THREE.Group> = { R: new THREE.Group(), M: new THREE.Group(), O: new THREE.Group() };
  private sun = new THREE.DirectionalLight("#fff1dc", 3); private hemi = new THREE.HemisphereLight("#bcd4f2", "#7a6a86", 1);
  private charFill = new THREE.PointLight("#ffe8d0", 0, 7, 1.4);
  private cube = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  private cubeCam = new THREE.CubeCamera(0.05, 400, this.cube);
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  // R
  private hero!: CarParts; private drive!: CarParts; private taxi!: CarParts; private traffic: CarParts[] = []; private moto = new THREE.Group();
  private digits: THREE.Mesh[] = []; private blades: THREE.Mesh[] = []; private nest!: THREE.Mesh; private bird!: THREE.Mesh; private bulbs: THREE.Mesh[] = [];
  private leaves: THREE.Mesh[] = []; private banner!: THREE.Mesh; private signs: THREE.Mesh[] = []; private lampsR: THREE.Mesh[] = [];
  private padariaSign!: THREE.MeshStandardMaterial;
  // M
  private clockHand!: THREE.Mesh; private notes: THREE.Mesh[] = [];
  // O
  private shop!: CarParts; private looseSpike!: THREE.Group;
  // extras desenhados por cima dos cartões
  private shades!: THREE.Mesh; private belt!: THREE.Mesh; private sweat: THREE.Mesh[] = [];

  constructor(_kit: Kit) {
    const As = A!, Rt = this.root;
    for (const g of Object.values(this.G)) Rt.add(g);
    Rt.add(this.sun, this.sun.target, this.hemi, this.charFill);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096); this.sun.shadow.bias = -0.0003; this.sun.shadow.normalBias = 0.025; this.sun.shadow.radius = 3;
    const pbr = (key: string, tile: number, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = As.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(1 / tile, 1 / tile); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const solid = (c: string, ro = 0.8, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: ro, ...ex });
    /** caixa com UV em metros (a textura não estica) */
    const box = (g: THREE.Object3D, min: V3, max: V3, m: THREE.Material, cast = true) => { const me = new THREE.Mesh(boxGeo(V(...min), V(...max), 1, true), m); me.castShadow = cast; me.receiveShadow = true; g.add(me); return me; };
    const plane = (g: THREE.Object3D, w: number, h: number, m: THREE.Material, p: V3, ry = 0, rx = 0, ink = false) => { const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); me.position.set(...p); me.rotation.set(rx, ry, 0, "YXZ"); me.receiveShadow = true; if (!ink) me.layers.set(NOINK); g.add(me); return me; };
    const sprite = (map: THREE.Texture, ex: Partial<THREE.MeshBasicMaterialParameters> = {}) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, side: THREE.DoubleSide, ...ex })); m.layers.set(NOINK); return m; };
    const glassM = () => new THREE.MeshPhysicalMaterial({ color: "#3a4654", metalness: 0.1, roughness: 0.04, clearcoat: 1, envMapIntensity: 1.5, transparent: true, opacity: 0.55 });
    const imposters = (g: THREE.Group, list: [string, number, number, number, number?][]) => {
      const by: Record<string, THREE.Matrix4[]> = {}, up = V(0, 1, 0);
      for (const [k, x, y, z, sc] of list) (by[k] ??= []).push(new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromAxisAngle(up, hash(x * 3 + z) * TAU), V(sc ?? 1, sc ?? 1, sc ?? 1)));
      for (const [k, mats] of Object.entries(by)) { const im0 = As.imp[k]; if (!im0) continue; const parts: THREE.BufferGeometry[] = [];
        for (const rot of [0, Math.PI / 2]) parts.push(new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot));
        const im = new THREE.InstancedMesh(mergeGeometries(parts, false)!, new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95 }), mats.length);
        mats.forEach((mm, i) => im.setMatrixAt(i, mm)); im.castShadow = true; im.receiveShadow = true; im.layers.set(NOINK);
        im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); g.add(im); }
    };
    const r = rng(3101);

    // ======================= R: a rua =======================
    { const g = this.G.R;
      const asph = pbr("asphalt_02", 3.5, { color: "#b8b4ae" }), walk = pbr("concrete_pavement", 1.6), curb = pbr("concrete_floor_02", 1.2, { color: "#d8d4cc" });
      box(g, [-CURB, -0.3, -140], [CURB, 0, 140], asph, false);
      plane(g, 8, 280, new THREE.MeshStandardMaterial({ map: T.roadDecalTex(), transparent: true, depthWrite: false, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -1 }), [0, 0.004, 0], 0, -Math.PI / 2).material;
      { const t = T.roadDecalTex(); t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 4); }
      for (const s of [-1, 1]) { box(g, [s > 0 ? CURB - 0.12 : -CURB, 0, -140], [s > 0 ? CURB : -CURB + 0.12, WALK_Y, 140], curb); box(g, [s > 0 ? CURB : -FACADE - 0.5, 0, -140], [s > 0 ? FACADE + 0.5 : -CURB, WALK_Y - 0.002, 140], walk, false); }
      // faixas: eixo amarelo duplo, bordas brancas, a faixa de pedestre, o remendo novo
      const paintY = new THREE.MeshStandardMaterial({ color: "#f2c41a", roughness: 0.6 }), paintW = new THREE.MeshStandardMaterial({ color: "#f2f0ea", roughness: 0.65 });
      for (const x of [-0.12, 0.12]) box(g, [x - 0.05, 0, -140], [x + 0.05, 0.006, 140], paintY, false);
      for (let z = -140; z < 140; z += 6) for (const x of [-3.55, 3.55]) box(g, [x - 0.06, 0, z], [x + 0.06, 0.006, z + 3.2], paintW, false);
      for (let k = 0; k < 9; k++) box(g, [-3.6 + k * 0.9, 0, CROSS_Z - 1.6], [-3.2 + k * 0.9, 0.007, CROSS_Z + 1.6], paintW, false);
      box(g, [0.7, 0, -1.8], [2.6, 0.008, -0.2], pbr("asphalt_02", 2.0, { color: "#6e6c6a" }), false);   // remendo novo (mais escuro, liso)
      for (const z of [-24, 9, 38]) { const bu = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.012, 24), solid("#3a3a3c", 0.45, { metalness: 0.7 })); bu.position.set(-2.2, 0.005, z); bu.receiveShadow = true; g.add(bu); }
      // ---- fachadas ----
      const W_ = [pbr("white_plaster_rough_02", 2.5, { color: "#f4efe6" }), pbr("yellow_plaster", 2.5), pbr("painted_plaster_wall", 2.5, { color: "#e8c8b8" }), pbr("red_brick_03", 1.6), pbr("painted_plaster_wall", 2.5, { color: "#b8cce0" }), pbr("white_plaster_rough_02", 2.5, { color: "#d8e8d0" })];
      const roofT = pbr("clay_roof_tiles_02", 1.8), frame = solid("#f4f2ec", 0.5), frameD = solid("#3a3430", 0.6), dark = solid("#1a1816", 0.9);
      const building = (side: number, z0: number, z1: number, h: number, mat: THREE.Material, o: { shop?: boolean; roof?: boolean; seed: number; depth?: number }) => {
        const x0 = side > 0 ? FACADE : -FACADE - (o.depth ?? 9), x1 = side > 0 ? FACADE + (o.depth ?? 9) : -FACADE, fx = side > 0 ? FACADE : -FACADE;
        box(g, [x0, 0, z0], [x1, h, z1], mat);
        box(g, [x0 - 0.05, h, z0 - 0.05], [x1 + 0.05, h + 0.5, z1 + 0.05], mat);   // platibanda
        box(g, [x0 - 0.08, h + 0.5, z0 - 0.08], [x1 + 0.08, h + 0.6, z1 + 0.08], frame);
        if (o.roof) { const rf = new THREE.Mesh(new THREE.CylinderGeometry(0.01, (x1 - x0) * 0.62, 2.2, 4, 1), roofT); rf.rotation.y = Math.PI / 4; rf.scale.set(1, 1, (z1 - z0) / (x1 - x0)); rf.position.set((x0 + x1) / 2, h + 1.0, (z0 + z1) / 2); rf.castShadow = true; g.add(rf); }
        // sujeira
        plane(g, z1 - z0, h, new THREE.MeshStandardMaterial({ map: T.facadeGrimeTex(o.seed), transparent: true, depthWrite: false, roughness: 1, color: "#ffffff", polygonOffset: true, polygonOffsetFactor: -2 }), [fx - side * 0.012, h / 2, (z0 + z1) / 2], -side * Math.PI / 2);
        // janelas dos andares de cima
        const floors = Math.floor((h - 3.2) / 2.9) + 1;
        for (let f = 0; f < floors; f++) for (let z = z0 + 1.2; z < z1 - 1.4; z += 2.4) {
          const y = (o.shop ? 3.6 : 1.0) + f * 2.9; if (y + 1.5 > h) continue;
          const hw = 0.55, hh = 0.75, cx = fx - side * 0.02, cz = z + 0.55;
          box(g, [cx - side * 0.0 - 0.06, y - 0.08, cz - hw - 0.08], [cx + 0.06, y + 2 * hh + 0.08, cz + hw + 0.08], frame);
          plane(g, 2 * hw, 2 * hh, new THREE.MeshBasicMaterial({ map: T.windowTex(o.seed + f * 7 + Math.round(z)) }), [cx - side * 0.07, y + hh, cz], -side * Math.PI / 2);
          plane(g, 2 * hw, 2 * hh, glassM(), [cx - side * 0.075, y + hh, cz], -side * Math.PI / 2);
          box(g, [cx - 0.18, y - 0.14, cz - hw - 0.12], [cx + 0.18, y - 0.06, cz + hw + 0.12], frame);   // peitoril
        }
        if (o.shop) { box(g, [fx - 0.03, 0.15, z0 + 0.4], [fx + 0.03, 3.0, z1 - 0.4], dark, false);
          plane(g, z1 - z0 - 1.0, 2.6, new THREE.MeshBasicMaterial({ map: T.windowTex(o.seed + 99) }), [fx - side * 0.06, 1.55, (z0 + z1) / 2], -side * Math.PI / 2);
          plane(g, z1 - z0 - 1.0, 2.6, glassM(), [fx - side * 0.08, 1.55, (z0 + z1) / 2], -side * Math.PI / 2);
          for (let z = z0 + 0.4; z <= z1 - 0.4 + 1e-3; z += (z1 - z0 - 0.8) / 3) box(g, [fx - 0.1, 0.15, z - 0.05], [fx + 0.1, 3.0, z + 0.05], frameD); }
      };
      // lado direito (+x), de −z para +z
      building(1, -40, -28, 6.5, W_[3], { seed: 1, roof: true, shop: true }); building(1, -28, -17, 9, W_[4], { seed: 2, shop: false });
      // a delegacia
      { const dpM = pbr("white_plaster_rough_02", 2.5, { color: "#eef0f2" }); building(1, DP.z0, DP.z1, 9.5, dpM, { seed: 3, shop: false });
        box(g, [FACADE - 0.06, 3.0, DP.z0], [FACADE + 0.02, 3.4, DP.z1], solid("#1e40a8", 0.5));   // faixa azul
        plane(g, 6.4, 1.2, new THREE.MeshStandardMaterial({ map: T.dpTex(), roughness: 0.45, metalness: 0.1 }), [FACADE - 0.09, 3.9, (DP.z0 + DP.z1) / 2 - 1.0], -Math.PI / 2);
        box(g, [FACADE - 0.05, 0.15, -12.4], [FACADE + 0.02, 2.7, -10.4], solid("#1a1816", 0.9), false); plane(g, 1.9, 2.5, glassM(), [FACADE - 0.08, 1.45, -11.4], -Math.PI / 2);
        for (const z of [-12.6, -10.2]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, 3.0, 16), dpM); c.position.set(FACADE - 0.5, 1.65, z); c.castShadow = true; g.add(c); }
        box(g, [FACADE - 1.1, 3.0, -12.9], [FACADE + 0.02, 3.15, -9.9], frame);
        // mastro com bandeira
        const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 6, 10), solid("#d8dce2", 0.25, { metalness: 0.9 })); mast.position.set(FACADE - 1.2, 3.15, -14.5); mast.castShadow = true; g.add(mast);
        const flag = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.9, 12, 1), new THREE.MeshStandardMaterial({ map: flagTex(), side: THREE.DoubleSide, roughness: 0.8 })); flag.position.set(FACADE - 1.2, 5.6, -13.85); flag.rotation.y = Math.PI / 2; flag.castShadow = true; flag.name = "bandeira"; g.add(flag); }
      building(1, DP.z1, 1.0, 7, W_[0], { seed: 4, shop: true, roof: true });
      // a padaria (toldo listrado, letreiro, cartaz)
      building(1, 1.0, 10.0, 7.5, W_[1], { seed: 5, shop: true });
      { this.padariaSign = new THREE.MeshStandardMaterial({ map: T.padariaTex(), emissiveMap: T.padariaTex(), emissive: "#ffffff", emissiveIntensity: 0.05, roughness: 0.4 });
        plane(g, 6.0, 1.3, this.padariaSign, [FACADE - 0.12, 3.75, 5.5], -Math.PI / 2);
        const aw = new THREE.Mesh(new THREE.PlaneGeometry(8.0, 1.5), new THREE.MeshStandardMaterial({ map: T.awningTex("#c8262a", "#f6f2e6"), side: THREE.DoubleSide, roughness: 0.85 }));
        aw.position.set(FACADE - 0.62, 2.85, 5.5); aw.rotation.set(-Math.PI / 2 + 0.55, -Math.PI / 2, 0, "YXZ"); aw.castShadow = true; aw.receiveShadow = true; g.add(aw);
        plane(g, 0.9, 0.63, new THREE.MeshStandardMaterial({ map: T.fiadoTex(), roughness: 0.6 }), [FACADE - 0.1, 1.5, 3.0], -Math.PI / 2);
        // mesinha e cadeiras na calçada
        const mesa = solid("#c8262a", 0.4); const tb = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.03, 20), mesa); tb.position.set(7.0, 0.88, 8.6); tb.castShadow = true; g.add(tb);
        const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.73, 8), solid("#8a8a8a", 0.3, { metalness: 0.8 })); leg.position.set(7.0, 0.5, 8.6); g.add(leg); }
      building(1, 10.0, 22, 6, W_[2], { seed: 6, shop: true, roof: true }); building(1, 22, 38, 8, W_[5], { seed: 7, shop: true });
      // lado esquerdo (−x)
      building(-1, -40, -22, 7, W_[1], { seed: 8, roof: true, shop: true }); building(-1, -22, -8, 6, W_[0], { seed: 9, shop: true, roof: true });
      building(-1, -8, 6, 9.5, W_[3], { seed: 10, shop: true }); building(-1, 6, 18, 6.5, W_[4], { seed: 11, roof: true, shop: true }); building(-1, 18, 38, 7.5, W_[2], { seed: 12, shop: true });
      // o outdoor da funilaria, no telhado da padaria (visto por trás da turma) e outro grande em cima do prédio de tijolo (visto do alto)
      for (const [p, ry, s] of [[[10.2, 11.2, 8.0], -Math.PI / 2 - 0.55, 1.0], [[-11.5, 13.0, -1.0], Math.PI / 2 + 0.3, 1.25]] as [V3, number, number][]) {
        const bb = new THREE.Group(); bb.position.set(...p); bb.rotation.y = ry; bb.scale.setScalar(s); g.add(bb);
        const face = new THREE.Mesh(new THREE.PlaneGeometry(6, 3), new THREE.MeshStandardMaterial({ map: T.outdoorTex(), roughness: 0.55 })); face.position.z = 0.06; face.receiveShadow = true; bb.add(face);
        const back = new THREE.Mesh(boxGeo(V(-3.1, -1.6, -0.05), V(3.1, 1.6, 0.05), 0, true), solid("#e8e8e8", 0.5, { metalness: 0.6 })); back.castShadow = true; bb.add(back);
        for (const x of [-2, 2]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 4, 8), solid("#8a8e94", 0.35, { metalness: 0.9 })); leg.position.set(x, -3.3, -0.3); leg.castShadow = true; bb.add(leg); }
        for (const x of [-2.2, 0, 2.2]) { const lp = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.12, 0.5), solid("#3a3a3a", 0.4, { metalness: 0.7 })); lp.position.set(x, 1.75, 0.35); bb.add(lp); }
      }
      // postes de concreto, fios, placas
      const conc = pbr("concrete_floor_02", 1.0, { color: "#cfcbc4" }), wireM = solid("#1a1a1a", 0.6);
      const poles: V3[] = []; for (let z = -55; z <= 55; z += 22) { poles.push([4.45, 0, z]); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 9, 10), conc); pole.position.set(4.45, 4.5 + WALK_Y, z); pole.castShadow = true; g.add(pole);
        const arm = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.08, 0.08), solid("#8a8e94", 0.4, { metalness: 0.8 })); arm.position.set(3.7, 7.8, z); g.add(arm);
        const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.1, 0.25), new THREE.MeshStandardMaterial({ color: "#f0f0e8", emissive: "#ffd8a0", emissiveIntensity: 0 })); lamp.position.set(3.0, 7.72, z); g.add(lamp); this.lampsR.push(lamp);
        const cross = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.12, 1.6), solid("#6a5a4a", 0.8)); cross.position.set(4.45, 8.6, z); g.add(cross); }
      for (let i = 0; i + 1 < poles.length; i++) for (const dz of [-0.7, 0, 0.7]) {
        const a = V(4.45, 8.65, poles[i][2] + dz * 0), b = V(4.45, 8.65, poles[i + 1][2]), mid = a.clone().lerp(b, 0.5).add(V(dz, -0.55, 0));
        const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a.clone().add(V(dz, 0, 0)), mid, b.clone().add(V(dz, 0, 0))), 24, 0.012, 4, false), wireM); tube.castShadow = true; g.add(tube); }
      const signPole = (x: number, z: number, tex: THREE.Texture, w: number, h: number, y: number, ry: number) => {
        const p = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, y + h / 2, 8), solid("#9aa0a8", 0.3, { metalness: 0.9 })); p.position.set(x, WALK_Y + (y + h / 2) / 2, z); p.castShadow = true; g.add(p);
        const s = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.35, metalness: 0.2, side: THREE.DoubleSide })); s.position.set(x, WALK_Y + y, z); s.rotation.y = ry; s.castShadow = true; s.layers.set(NOINK); g.add(s); };
      signPole(4.35, -1.6, T.ruaTex(), 0.95, 0.3, 2.5, -Math.PI / 2 + 0.6); signPole(4.35, 15.5, T.limiteTex(), 0.6, 0.6, 2.2, -Math.PI / 2 + 0.25); signPole(-4.35, 12.0, T.limiteTex(), 0.6, 0.6, 2.2, Math.PI / 2 - 0.25);
      // orelhão
      { const orel = new THREE.Mesh(new THREE.SphereGeometry(0.55, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), new THREE.MeshPhysicalMaterial({ color: "#3a7ad8", roughness: 0.25, clearcoat: 1, side: THREE.DoubleSide }));
        orel.scale.set(1, 1.15, 0.9); orel.position.set(4.7, 1.55, 18.5); orel.rotation.set(-0.35, -Math.PI / 2, 0, "YXZ"); orel.castShadow = true; g.add(orel);
        const pp = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 8), solid("#9aa0a8", 0.35, { metalness: 0.8 })); pp.position.set(5.05, 0.95, 18.5); g.add(pp); }
      // árvores e canteiros
      imposters(g, [...Array.from({ length: 14 }, (_, k) => ["tree_small_02", -5.4, WALK_Y, -62 + k * 9.3, 0.85 + 0.3 * hash(k)] as [string, number, number, number, number]),
        ["island_tree_02", 5.8, WALK_Y, 15.5, 0.8], ["island_tree_02", 5.8, WALK_Y, 30, 0.75], ["shrub_01", 6.9, WALK_Y, -2.4, 0.5], ["shrub_01", 6.9, WALK_Y, 0.6, 0.45]]);
      // a cidade em volta (vista do alto): quadras, telhados de barro, ruas transversais
      for (let bx = -1; bx <= 1; bx += 2) for (let qx = 0; qx < 4; qx++) for (let qz = -6; qz < 6; qz++) {
        const x0 = bx > 0 ? 17 + qx * 14 : -17 - qx * 14 - 10, z0 = qz * 22 + 2;
        for (let k = 0; k < 3; k++) { const hh = 4 + 9 * hash(qx * 31 + qz * 7 + k + bx), zz = z0 + k * 6;
          box(g, [x0, 0, zz], [x0 + 10, hh, zz + 5.4], W_[Math.floor(hash(qx + qz * 3 + k * 5 + bx) * 6)], true);
          if (hash(k + qz * 11 + qx) > 0.45) { const rf = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 7.0, 2.0, 4, 1), roofT); rf.rotation.y = Math.PI / 4; rf.scale.set(1, 1, 0.54); rf.position.set(x0 + 5, hh + 0.95, zz + 2.7); g.add(rf); } }
      }
      box(g, [-160, -0.32, -200], [160, -0.3, 200], pbr("concrete_pavement", 4.0, { color: "#a8a49c" }), false);
      for (const z of [-44, 46]) box(g, [-90, -0.001, z - 4], [90, 0.001, z + 4], asph, false);

      // ---- o placar "DIAS SEM ACIDENTE" (na calçada, na frente da delegacia) ----
      { const b = new THREE.Group(); b.position.set(...BOARD); b.rotation.y = -Math.PI / 2; g.add(b);   // local +z = face (olha para −x, a rua)
        const met = solid("#1f5f3a", 0.35, { metalness: 0.6 }), galv = new THREE.MeshStandardMaterial({ color: "#c8ccd2", metalness: 1, roughness: 0.25 });
        for (const x of [-1.3, 1.3]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, BOARD_S.base + BOARD_S.h, 12), galv); p.position.set(x, (BOARD_S.base + BOARD_S.h) / 2, -0.12); p.castShadow = true; b.add(p); }
        const fr = new THREE.Mesh(boxGeo(V(-BOARD_S.w / 2 - 0.1, BOARD_S.base - 0.1, -0.1), V(BOARD_S.w / 2 + 0.1, BOARD_S.base + BOARD_S.h + 0.1, 0.0), 0, true), met); fr.castShadow = true; fr.receiveShadow = true; b.add(fr);
        const face = new THREE.Mesh(new THREE.PlaneGeometry(BOARD_S.w, BOARD_S.h), new THREE.MeshStandardMaterial({ map: T.boardTex(), roughness: 0.55 })); face.position.set(0, BOARD_S.base + BOARD_S.h / 2, 0.005); face.receiveShadow = true; b.add(face);
        // as duas lâminas (dezena, unidade): janela preta de 222..802 × 200..530 na textura 1024 × 688
        const wy = BOARD_S.base + BOARD_S.h * (1 - 365 / 688);
        for (const [k, x] of [[0, -0.42], [1, 0.42]] as [number, number][]) {
          const d = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.93), new THREE.MeshStandardMaterial({ map: T.digitTex("0"), roughness: 0.4 })); d.position.set(x, wy, 0.03); d.castShadow = false; b.add(d); this.digits[k] = d;
          const bl = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.465), new THREE.MeshStandardMaterial({ map: T.digitTex("0"), roughness: 0.4, side: THREE.DoubleSide })); bl.geometry.translate(0, -0.2325, 0); bl.position.set(x, wy + 0.465, 0.05); bl.visible = false; b.add(bl); this.blades[k] = bl; }
        // lâmpadas em volta (marquise)
        for (let i = 0; i < 26; i++) { const u = i / 26, per = 2 * (BOARD_S.w + BOARD_S.h); let s = u * per, x = 0, y = 0;
          if (s < BOARD_S.w) { x = -BOARD_S.w / 2 + s; y = BOARD_S.h; } else if ((s -= BOARD_S.w) < BOARD_S.h) { x = BOARD_S.w / 2; y = BOARD_S.h - s; } else if ((s -= BOARD_S.h) < BOARD_S.w) { x = BOARD_S.w / 2 - s; y = 0; } else { s -= BOARD_S.w; x = -BOARD_S.w / 2; y = s; }
          const bu = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), new THREE.MeshStandardMaterial({ color: "#fff4d0", emissive: "#ffd890", emissiveIntensity: 1.2 })); bu.position.set(x * 1.03, BOARD_S.base + y + (y > 0 ? 0.05 : -0.05), 0.02); bu.layers.set(NOINK); b.add(bu); this.bulbs.push(bu); }
        // o ninho e o passarinho (em cima da moldura, canto direito)
        this.nest = sprite(T.nestTex(), { alphaTest: 0.4, depthWrite: true, transparent: false }); this.nest.position.set(1.05, BOARD_S.base + BOARD_S.h + 0.22, 0.0); this.nest.scale.set(0.5, 0.31, 1); b.add(this.nest);
        this.bird = sprite(T.birdTex(), { alphaTest: 0.4, depthWrite: true, transparent: false }); this.bird.position.set(1.08, BOARD_S.base + BOARD_S.h + 0.48, 0.02); this.bird.scale.set(0.3, 0.24, 1); b.add(this.bird); }
      for (let k = 0; k < 4; k++) { const lf = sprite(T.leafTex(), { alphaTest: 0.4, transparent: false, depthWrite: true }); lf.scale.set(0.12, 0.16, 1); g.add(lf); this.leaves.push(lf); }
      // a faixa e os cartazes do fim
      this.banner = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.6, 16, 1), new THREE.MeshStandardMaterial({ map: T.faixaTex(), side: THREE.DoubleSide, roughness: 0.85 })); this.banner.castShadow = true; this.banner.layers.set(NOINK); g.add(this.banner);
      for (let k = 0; k < 2; k++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 0.5), new THREE.MeshStandardMaterial({ map: T.cartazTex(k), side: THREE.DoubleSide, roughness: 0.8 })); s.castShadow = true; s.layers.set(NOINK); g.add(s); this.signs.push(s); }

      // ---- os carros ----
      this.hero = makeCar(As.car, { color: "#b8202a", interior: true, plate: "DEV4G40" }); g.add(this.hero.g); this.hero.g.position.set(...HERO_CAR_R); setDoor(this.hero, 1);
      this.drive = makeCar(As.car, { color: "#2a5a9a", interior: true, plate: "ESP1N40" }); g.add(this.drive.g);
      this.taxi = makeCar(As.car, { color: "#f2c21a", taxi: true, plate: "TAX1A30" }); g.add(this.taxi.g);
      const cols = ["#e8e8ea", "#3a3a40", "#8a9aa8", "#1e6a4a", "#a8a08a"], plates = ["BRA2E19", "QWE4R56", "LUZ0A12", "SOL3B45", "MAR7C89"];
      TRAFFIC.forEach((_, k) => { const c = makeCar(As.car, { color: cols[k], plate: plates[k] }); g.add(c.g); this.traffic.push(c); });
      for (let k = 0; k < 3; k++) { const c = makeCar(As.car, { color: ["#5a3a7a", "#d87a2a", "#f2f2ee"][k], plate: ["ABC1D23", "FIA4D00", "SEM5P30"][k] }); c.g.position.set(-2.95, 0, [-12, 8.5, 26][k]); c.g.rotation.y = Math.PI; g.add(c.g); }
      // a moto do entregador
      { const mo = this.moto; g.add(mo); const tire = solid("#1a1a1c", 0.9), red = new THREE.MeshPhysicalMaterial({ color: "#c82a2a", roughness: 0.3, clearcoat: 1 });
        for (const z of [-0.65, 0.65]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.07, 10, 24), tire); w.rotation.y = Math.PI / 2; w.position.set(0, 0.35, z); w.castShadow = true; mo.add(w); }
        box(mo, [-0.14, 0.4, -0.5], [0.14, 0.7, 0.5], red); box(mo, [-0.16, 0.65, -0.1], [0.16, 0.75, 0.55], solid("#1a1a1a", 0.7));
        const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.62, 8), solid("#c8ccd2", 0.2, { metalness: 1 })); bar.rotation.z = Math.PI / 2; bar.position.set(0, 1.0, 0.55); mo.add(bar);
        const fork = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.75, 8), solid("#c8ccd2", 0.2, { metalness: 1 })); fork.position.set(0, 0.68, 0.6); fork.rotation.x = -0.3; mo.add(fork);
        const bx = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.44, 0.44), [solid("#d8262a"), solid("#d8262a"), solid("#d8262a"), solid("#d8262a"), new THREE.MeshStandardMaterial({ map: T.entregaTex(), roughness: 0.6 }), new THREE.MeshStandardMaterial({ map: T.entregaTex(), roughness: 0.6 })]);
        bx.position.set(0, 1.05, -0.55); bx.castShadow = true; mo.add(bx); }
    }

    // ======================= M: a sala de reunião =======================
    { const g = this.G.M, o = SETS.M; g.position.set(...o);
      const floor = pbr("brown_planks_09", 1.4), wall = pbr("painted_plaster_wall", 2.5, { color: "#e6dccb" }), wood = pbr("wood_table_001", 1.2);
      box(g, [-3, -0.1, -3], [3, 0, 3], floor, false); box(g, [-3.1, 0, -3.1], [3.1, 3.0, -3.0], wall); box(g, [-3.1, 0, -3.1], [-3.0, 3.0, 3.1], wall); box(g, [-3.1, 0, 3.0], [3.1, 3.0, 3.1], wall);
      box(g, [-3.1, 3.0, -3.1], [3.1, 3.1, 3.1], solid("#f2efe8", 0.95), false);
      // parede da janela (x = +3) com o vão
      box(g, [3.0, 0, -3.1], [3.1, WINDOW_M.y0, 3.1], wall); box(g, [3.0, WINDOW_M.y1, -3.1], [3.1, 3.0, 3.1], wall); box(g, [3.0, WINDOW_M.y0, -3.1], [3.1, WINDOW_M.y1, WINDOW_M.z0], wall); box(g, [3.0, WINDOW_M.y0, WINDOW_M.z1], [3.1, WINDOW_M.y1, 3.1], wall);
      // persiana (lâminas de verdade: o sol passa entre elas e faz listras no chão e na mesa)
      for (let y = WINDOW_M.y0 + 0.05; y < WINDOW_M.y1; y += 0.075) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.008, WINDOW_M.z1 - WINDOW_M.z0), solid("#f2efe6", 0.6)); sl.position.set(2.96, y, 0); sl.rotation.z = 0.5; sl.castShadow = true; sl.receiveShadow = true; g.add(sl); }
      plane(g, WINDOW_M.z1 - WINDOW_M.z0, WINDOW_M.y1 - WINDOW_M.y0, new THREE.MeshBasicMaterial({ map: vistaTex(), toneMapped: true }), [3.6, (WINDOW_M.y0 + WINDOW_M.y1) / 2, 0], -Math.PI / 2);
      // a mesa e as cadeiras
      box(g, [TABLE.x0, TABLE.h - 0.05, TABLE.z0], [TABLE.x1, TABLE.h, TABLE.z1], wood);
      for (const [x, z] of [[TABLE.x0 + 0.1, TABLE.z0 + 0.1], [TABLE.x1 - 0.1, TABLE.z0 + 0.1], [TABLE.x0 + 0.1, TABLE.z1 - 0.1], [TABLE.x1 - 0.1, TABLE.z1 - 0.1]]) box(g, [x - 0.04, 0, z - 0.04], [x + 0.04, TABLE.h - 0.05, z + 0.04], wood);
      const chairM = solid("#2a3a5a", 0.6), legM = solid("#9aa0a8", 0.3, { metalness: 0.9 });
      MEET.forEach((m, k) => { const cg = new THREE.Group(); cg.position.set(m.p[0], 0, m.p[2]); if (k === 3) cg.rotation.y = Math.PI / 2; g.add(cg);
        box(cg, [-0.24, 0.42, -0.2], [0.24, 0.48, 0.26], chairM); box(cg, [-0.24, 0.48, 0.22], [0.24, 1.0, 0.28], chairM);
        const st = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.42, 8), legM); st.position.set(0, 0.21, 0.03); cg.add(st);
        for (let a = 0; a < 5; a++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.3), legM); f.position.set(0.13 * Math.sin(a * 1.256), 0.03, 0.03 + 0.13 * Math.cos(a * 1.256)); f.rotation.y = a * 1.256; cg.add(f); } });
      // o quadro com o gráfico, a folha do bolão, as notas, a caneca, o relógio, a porta
      box(g, [BOARD_M[0] - 1.25, 0.95, -2.99], [BOARD_M[0] + 1.25, 2.55, -2.95], solid("#c8ccd2", 0.3, { metalness: 0.8 }));
      plane(g, 2.4, 1.5, new THREE.MeshStandardMaterial({ map: T.chartTex(), roughness: 0.35 }), [BOARD_M[0], 1.75, -2.94]);
      plane(g, 0.3, 0.4, new THREE.MeshStandardMaterial({ map: T.bolaoTex(), roughness: 0.8 }), [0.05, TABLE.h + 0.003, 0.05], 0.2, -Math.PI / 2);
      for (let k = 0; k < 9; k++) { const n = plane(g, 0.16, 0.08, new THREE.MeshStandardMaterial({ map: T.notaTex([100, 50, 20][k % 3]), roughness: 0.8 }), [-0.6 + 1.2 * hash(k + 3), TABLE.h + 0.004 + k * 0.0012, -0.25 + 0.5 * hash(k + 9)], hash(k) * 3, -Math.PI / 2); this.notes.push(n); }
      { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.1, 20), [new THREE.MeshStandardMaterial({ map: T.canecaTex(), roughness: 0.3 }), solid("#ffffff", 0.3), solid("#3a2010", 0.2)]);
        cup.position.set(-0.95, TABLE.h + 0.05, -0.35); cup.rotation.y = -1.0; cup.castShadow = true; g.add(cup); }
      { const ck = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.04, 32), [solid("#1a1a1a", 0.4), new THREE.MeshStandardMaterial({ map: relogioTex(), roughness: 0.4 }), solid("#1a1a1a")]);
        ck.rotation.x = Math.PI / 2; ck.position.set(1.4, 2.45, -2.97); g.add(ck);
        this.clockHand = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.17, 0.006), solid("#c23a2a")); this.clockHand.geometry.translate(0, 0.07, 0); this.clockHand.position.set(1.4, 2.45, -2.94); g.add(this.clockHand); }
      box(g, [-2.99, 0, 1.2], [-2.95, 2.1, 2.2], wood); plane(g, 0.6, 0.15, new THREE.MeshStandardMaterial({ map: T.portaTex(), roughness: 0.4 }), [-2.94, 1.7, 1.7], Math.PI / 2);
      for (const [x, z] of [[-1.2, -1], [1.2, 1]]) { const lp = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.04, 0.6), new THREE.MeshStandardMaterial({ color: "#ffffff", emissive: "#fff4e0", emissiveIntensity: 1.6 })); lp.position.set(x, 2.98, z); lp.layers.set(NOINK); g.add(lp);
        const pl = new THREE.PointLight("#fff0dc", 6, 8, 1.6); pl.position.set(x, 2.7, z); g.add(pl); }
      imposters(g, [["shrub_01", -2.6, 0, -2.6, 0.45]]);
    }

    // ======================= O: a oficina =======================
    { const g = this.G.O, o = SETS.O; g.position.set(...o);
      const floor = pbr("concrete_floor_02", 2.0, { color: "#bab6ae" }), brick = pbr("red_brick_03", 1.4), plaster = pbr("painted_plaster_wall", 2.5, { color: "#d8dde2" }), wood = pbr("wood_table_001", 1.0);
      box(g, [-5, -0.1, -5], [5, 0, 5], floor, false);
      plane(g, 10, 10, new THREE.MeshStandardMaterial({ map: oilTex(), transparent: true, depthWrite: false, roughness: 0.3, polygonOffset: true, polygonOffsetFactor: -1 }), [0, 0.003, 0], 0, -Math.PI / 2);
      box(g, [-5.1, 0, -5.1], [5.1, 1.3, -5.0], brick); box(g, [-5.1, 1.3, -5.1], [5.1, 4.2, -5.0], plaster);
      box(g, [-5.1, 0, -5.1], [-5.0, 4.2, 5.1], brick); box(g, [5.0, 0, -5.1], [5.1, 4.2, 5.1], plaster);
      box(g, [-5.1, 0, 5.0], [-2.2, 4.2, 5.1], brick); box(g, [2.2, 0, 5.0], [5.1, 4.2, 5.1], brick); box(g, [-2.2, 3.3, 5.0], [2.2, 4.2, 5.1], brick);   // porta de enrolar aberta atrás
      box(g, [-5.1, 4.2, -5.1], [5.1, 4.3, 5.1], solid("#9aa0a8", 0.6, { metalness: 0.5 }), false);
      plane(g, 4.4, 3.3, new THREE.MeshBasicMaterial({ map: vistaTex(), toneMapped: true }), [0, 1.65, 5.6], Math.PI);
      for (const x of [-2.5, 0, 2.5]) { const lp = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.06, 0.16), new THREE.MeshStandardMaterial({ color: "#ffffff", emissive: "#e8f4ff", emissiveIntensity: 2.2 })); lp.position.set(x, 4.1, -0.5); lp.layers.set(NOINK); g.add(lp);
        const pl = new THREE.PointLight("#eaf2ff", 7, 9, 1.5); pl.position.set(x, 3.8, -0.5); g.add(pl); }
      // bancada, ferramentas, pneus, caixa de espinhos
      box(g, [BENCH_O.x0, BENCH_O.h - 0.06, BENCH_O.z0], [BENCH_O.x1, BENCH_O.h, BENCH_O.z1], wood);
      for (const [x, z] of [[BENCH_O.x0 + 0.08, BENCH_O.z0 + 0.08], [BENCH_O.x1 - 0.08, BENCH_O.z0 + 0.08], [BENCH_O.x0 + 0.08, BENCH_O.z1 - 0.08], [BENCH_O.x1 - 0.08, BENCH_O.z1 - 0.08]]) box(g, [x - 0.04, 0, z - 0.04], [x + 0.04, BENCH_O.h - 0.06, z + 0.04], solid("#3a3a3e", 0.5, { metalness: 0.7 }));
      plane(g, 3.4, 1.4, new THREE.MeshStandardMaterial({ map: pegTex(), roughness: 0.7 }), [3.4, 1.9, -4.98]);
      plane(g, 3.6, 0.7, new THREE.MeshStandardMaterial({ map: T.oficinaTex(), roughness: 0.5 }), [-1.2, 3.4, -4.98]);
      plane(g, 0.75, 0.47, new THREE.MeshStandardMaterial({ map: T.milagreTex(), roughness: 0.7 }), [-3.8, 1.9, -4.98]);
      plane(g, 0.32, 0.4, new THREE.MeshStandardMaterial({ map: T.calendTex(), roughness: 0.7 }), [4.98, 1.7, -3.2], -Math.PI / 2);
      { const bx = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.38, 0.4), [solid("#c89a5a"), solid("#c89a5a"), solid("#d8aa6a"), solid("#c89a5a"), new THREE.MeshStandardMaterial({ map: T.caixaTex(), roughness: 0.85 }), new THREE.MeshStandardMaterial({ map: T.caixaTex(), roughness: 0.85 })]);
        bx.position.set(BOX_O[0], BOX_O[1] + 0.19, BOX_O[2]); bx.rotation.y = -Math.PI / 2 + 0.35; bx.castShadow = true; bx.receiveShadow = true; g.add(bx);
        const bx2 = bx.clone(); bx2.position.set(BOX_O[0] + 0.05, BOX_O[1] + 0.57, BOX_O[2] + 0.04); bx2.rotation.y = -Math.PI / 2 + 0.2; g.add(bx2);
        // espinhos soltos na bancada
        for (let k = 0; k < 5; k++) { const s = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.16, 20), new THREE.MeshPhysicalMaterial({ color: "#f2f4f8", metalness: 1, roughness: 0.08, clearcoat: 1 }));
          s.rotation.set(Math.PI / 2, 0, 0.8 * k); s.position.set(3.0 + 0.12 * k, BENCH_O.h + 0.03, -0.9 + 0.1 * hash(k)); s.castShadow = true; g.add(s); } }
      for (let k = 0; k < 4; k++) { const tr = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.11, 12, 28), solid("#1a1a1c", 0.85)); tr.rotation.x = Math.PI / 2; tr.position.set(-4.3, 0.11 + 0.22 * k, -4.1); tr.castShadow = true; g.add(tr); }
      this.shop = makeCar(As.car, { color: "#2a5a9a", interior: true, plate: "ESP1N40" }); this.shop.g.position.set(...CAR_O); g.add(this.shop.g); setDoor(this.shop, 1);
      this.looseSpike = new THREE.Group(); { const c = new THREE.Mesh(new THREE.ConeGeometry(0.03, SPIKE_L, 24), new THREE.MeshPhysicalMaterial({ color: "#f2f4f8", metalness: 1, roughness: 0.06, clearcoat: 1 })); c.position.y = SPIKE_L / 2; this.looseSpike.add(c); } g.add(this.looseSpike);
      imposters(g, []);
    }

    // extras por cima dos cartões (óculos, cinto, suor): planos virados para a câmera
    this.shades = sprite(T.shadesTex(), { depthTest: true }); this.shades.renderOrder = 3; Rt.add(this.shades);
    this.belt = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ map: beltTex(), transparent: true, side: THREE.DoubleSide, roughness: 0.6 })); this.belt.layers.set(NOINK); this.belt.renderOrder = 3; Rt.add(this.belt);
    for (let k = 0; k < 2; k++) { const s = sprite(T.sweatTex()); s.renderOrder = 3; Rt.add(s); this.sweat.push(s); }
    this.cubeCam.layers.enableAll();
    void r; void quadNo;
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** t = tempo do quadro (câmera e personagens); stT = tempo do estado do cenário (no dissolve, o quadro de antes) */
  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene, gl: THREE.WebGLRenderer, stShift = 0) {
    const t = f / FPS, stT = t + stShift, shot = shotAt(t), set = shot.set === "F" ? "R" : shot.set;
    // ---- câmera ----
    const c = camLocal(t);
    let pos = V(...c.pos), look = V(...c.look);
    if (shot.inCar) { const d = driveAt(t), cy = Math.cos(d.yaw), sy = Math.sin(d.yaw), L = (p: THREE.Vector3) => V(d.p[0] + p.x * cy + p.z * sy, d.p[1] + p.y, d.p[2] - p.x * sy + p.z * cy); pos = L(pos); look = L(look);
      const bump = 0.004 * Math.sin(t * 13) + 0.003 * Math.sin(t * 7.3); pos.y += bump; look.y += bump; }
    else { const o = SETS[set]; pos.add(V(...o)); look.add(V(...o)); }
    cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(look); cam.rotateZ(rollAt(t));
    cam.fov = c.fov; cam.near = shot.inCar || set === "O" ? 0.02 : 0.08; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    for (const k of Object.keys(this.G) as ("R" | "M" | "O")[]) this.G[k].visible = k === set;

    // ---- luz (o sol na mesma direção a tomada inteira; no placar ele baixa com os dias) ----
    let L = LIGHTS[shot.light];
    if (shot.name === "F2_placar") L = mixL(LIGHTS.dia, LIGHTS.dourado, duskAt(stT));
    const dir = V(...L.sunDir).normalize();
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const focus = look.clone();
    this.sun.position.copy(focus).addScaledVector(dir, 80); this.sun.target.position.copy(focus);
    const ext = shot.name === "A1_voo" || shot.name === "F1_delegacia" ? Math.min(60, 8 + 1.3 * Math.max(0, pos.y)) : set === "R" ? 16 : 8;
    const sc = this.sun.shadow.camera; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 260; sc.updateProjectionMatrix();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI;
    const hdr = shot.light === "dourado" || (shot.name === "F2_placar" && duskAt(stT) > 0.6) ? A!.dusk : A!.day;
    scene.background = hdr; scene.backgroundIntensity = L.bgI * (set === "R" ? 1 : 0.8);
    scene.fog = new THREE.Fog(L.fog[0], L.fog[1], L.fog[2]);
    CHAR.uCharTint.value.set(...L.char); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);
    { const tc = cam.position.clone().sub(focus); tc.y = 0; tc.normalize(); this.charFill.position.copy(focus).addScaledVector(tc, 1.4).add(V(0, 0.8, 0)); this.charFill.intensity = L.fill; }

    // ================= R =================
    if (set === "R") {
      const dusk = shot.name === "F2_placar" ? duskAt(stT) : shot.light === "dourado" ? 1 : 0;
      this.lampsR.forEach((m) => { (m.material as THREE.MeshStandardMaterial).emissiveIntensity = 2.5 * smooth((dusk - 0.6) / 0.4); });
      this.padariaSign.emissiveIntensity = 0.05 + 0.7 * dusk;
      // o placar: número, lâmina virando, lâmpadas piscando, ninho, folha
      const n = daysAt(stT), ds = [Math.floor(n / 10), n % 10].map(String), ph = flipPhase(stT);
      this.digits.forEach((d, k) => { const m = d.material as THREE.MeshStandardMaterial, tx = T.digitTex(ds[k]); if (m.map !== tx) { m.map = tx; m.needsUpdate = true; } });
      this.blades.forEach((b, k) => { b.visible = ph >= 0 && ph < 1; if (!b.visible) return; const prev = String(k === 0 ? Math.floor(daysAt(stT - 0.4) / 10) : daysAt(stT - 0.4) % 10);
        const m = b.material as THREE.MeshStandardMaterial, tx = T.digitTex(prev); if (m.map !== tx) { m.map = tx; m.needsUpdate = true; } b.rotation.x = ph * Math.PI; });
      this.bulbs.forEach((bu, i) => { (bu.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.6 + 1.2 * (Math.sin(t * 6 + i * 0.9) > -0.2 ? 1 : 0.15); });
      const ne = nestAt(stT); this.nest.visible = ne > 0.01; this.nest.scale.set(0.5 * Math.max(0.3, ne), 0.31 * Math.max(0.3, ne), 1); this.bird.visible = ne > 0.9 && Math.sin(t * 2) > -0.7;
      this.leaves.forEach((lf, k) => { const on = shot.name === "F2_placar" || shot.name === "F1_delegacia"; lf.visible = on; if (!on) return; const per = 3.2 + k, u = ((t + k * 1.3) % per) / per;
        lf.position.set(BOARD[0] - 0.6 - 0.4 * k + 0.35 * Math.sin(t * 2.1 + k), 4.2 * (1 - u) + 0.2, BOARD[2] + 1.6 - 0.9 * k + 0.3 * Math.cos(t * 1.7 + k)); lf.quaternion.copy(cam.quaternion); lf.rotateZ(t * 2.4 + k); });
      { const flag = this.G.R.getObjectByName("bandeira") as THREE.Mesh; const p = flag.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + 0.65; p.setZ(i, 0.09 * x * Math.sin(t * 5 - x * 4)); } p.needsUpdate = true; }
      // a faixa e os cartazes (fim)
      const h1 = shot.name === "H1_aplauso"; this.banner.visible = h1; this.signs.forEach((s) => (s.visible = h1));
      if (h1) { const a = V(4.46, WALK_Y + 2.02, -1.97), b = V(3.84, 2.02, -1.16); this.banner.position.copy(a).lerp(b, 0.5).add(V(-0.05, 0, 0)); this.banner.lookAt(cam.position.x, this.banner.position.y, cam.position.z);
        const pp = this.banner.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < pp.count; i++) { const x = pp.getX(i); pp.setZ(i, 0.06 * Math.sin(t * 4 + x * 3) - 0.08 * (1 - (x / 1.2) ** 2)); } pp.needsUpdate = true;
        [[2.26, 0, -2.96], [5.78, WALK_Y, -2.73]].forEach(([x, y, z], k) => { const s = this.signs[k]; s.position.set(x, y + 2.25 + 0.04 * Math.sin(t * 7 + k), z); s.lookAt(cam.position.x, s.position.y, cam.position.z); s.rotateZ(0.08 * Math.sin(t * 5 + k)); }); }
      // carros: o do gancho parado; o do motorista andando; o trânsito; o táxi; a moto
      const showDrive = !!shot.inCar;
      this.hero.g.visible = shot.name.startsWith("A") || shot.name.startsWith("F");   // no aplauso o carro já foi embora (a turma ocupa a rua)
      this.hero.spike.visible = spikeOn(t);
      this.drive.g.visible = showDrive; if (showDrive) { const d = driveAt(t); this.drive.g.position.set(...d.p); this.drive.g.rotation.y = d.yaw; spin(this.drive, d.speed, t);
        this.drive.spike.visible = shot.name !== "G3_oculos"; this.drive.setDash(shot.name === "G3_oculos" ? 11 : 9, shot.name === "G3_oculos" ? "07:58" : "07:42"); this.drive.setPhone(shot.name === "G3_oculos" ? 1 : 0); }
      const showE = shot.name.startsWith("E");
      this.traffic.forEach((cp, k) => { cp.g.visible = showE; if (!showE) return; const p = trafficAt(k, t); cp.g.position.set(...p); cp.g.rotation.y = TRAFFIC[k].v > 0 ? 0 : Math.PI; spin(cp, Math.abs(TRAFFIC[k].v), t); });
      this.taxi.g.visible = showE; if (showE) { const p = taxiAt(t); this.taxi.g.position.set(...p); spin(this.taxi, 1.8, t); const on = t > 34.4 ? SETA(t) : 0; this.taxi.blinkers.forEach((b, i) => { (b.material as THREE.MeshStandardMaterial).emissiveIntensity = i % 2 === 0 ? 3 * on : 0; }); }
      this.moto.visible = showE; if (showE) { const p = motoAt(t); this.moto.position.set(...p); this.moto.rotation.y = 0; this.moto.children.forEach((ch, i) => { if (i < 2) ch.rotation.x = t * 8; }); }
    }
    // ================= M =================
    if (set === "M") { this.clockHand.rotation.z = -t * 1.2; this.notes.forEach((n, k) => { n.visible = shot.name !== "B1_grafico" || k < 3; }); }
    // ================= O =================
    if (set === "O") {
      const sp = this.shop.spike, ls = this.looseSpike;
      if (shot.name === "C2_parafusa") { const u = spikeScrew(t); sp.visible = true; sp.position.y = 0.07 * (1 - u); sp.rotation.y = -u * 14; ls.visible = false; }
      else if (shot.name === "G1_tirar") { const u = spikePull(t); sp.visible = u < 0.02; sp.position.y = 0; sp.rotation.y = 0;
        const S = steerPts({ p: W("O", CAR_O), yaw: 0 }); ls.visible = u >= 0.02; if (ls.visible) { const mp = W("O", [-1.42, 1.2, -0.1]); ls.position.set(lerp(S.c[0], mp[0], u), lerp(S.c[1], mp[1], u), lerp(S.c[2], mp[2], u)); ls.lookAt(V(...S.tip).sub(V(...S.c)).add(ls.position)); ls.rotateX(Math.PI / 2); ls.rotateZ(0.6 * u); } }
      else { sp.visible = spikeOn(t); sp.position.y = 0; ls.visible = false; }
      this.shop.setDash(0, "07:10");
    }

    // ---- mapa de ambiente da própria cena ----
    { const sh = this.shades.visible, bl = this.belt.visible; this.shades.visible = false; this.belt.visible = false;
      const pnt = shot.inCar ? cam.position.clone().add(V(0, 0.15, 0)) : look.clone().lerp(cam.position, 0.35); pnt.y = Math.max(pnt.y, 0.6);
      scene.environment = hdr; scene.environmentIntensity = L.envI; this.cubeCam.position.copy(pnt); this.cubeCam.update(gl, scene);
      scene.environment = this.cube.texture; scene.environmentIntensity = L.envI * 1.25; this.shades.visible = sh; this.belt.visible = bl; }

    // ---- os personagens ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup("golden", camInfo);
    const st: Stage = { places: [], fx: [] };
    epC(camInfo, t, set, st, stT);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0; const used: Actor[] = [];
    this.shades.visible = false; this.belt.visible = false; this.sweat.forEach((s) => (s.visible = false));
    for (const p0 of st.places) {
      const p = p0 as PlaceC, sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++); const [w, hh, kk] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, hh, kk, p.draw); a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      if (p.quat) a.mesh.quaternion.set(...p.quat); else a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      const sq = p.sq ?? 0;   // squash leve (rindo, aplaudindo): achata e alarga sem mudar o volume
      a.mesh.scale.set((p.mirror ? -sc2 : sc2) * (1 + 0.5 * sq), sc2 * (1 - sq), sc2);
      a.mesh.castShadow = set !== "R" || !shot.inCar; a.mesh.receiveShadow = false; used.push(a);
      // extras presos ao corpo (seguem o cartão): cinto do ombro ao quadril, óculos descendo, gotas de suor
      const yaw = a.mesh.rotation.y, rx = Math.cos(yaw), rz = -Math.sin(yaw), fx_ = Math.sin(yaw), fz = Math.cos(yaw), toW = (lx: number, ly: number, df = 0.012) => V(p.x + rx * lx + fx_ * df, p.y + ly, p.z + rz * lx + fz * df);
      // medidas do desenho sentado (contato.silhouette): assento seatH acima da sola, tronco 0,98·HH, cabeça 2·hb; em metros × escala
      const HHu = 291, seatU = p.q?.seatH ?? 0.2 * HHu, k_ = SU * sc2, hipU = seatU + 0.12 * HHu, chinU = seatU + 0.98 * HHu, eyeU = chinU + 0.97 * 150 * 0.95, Ta = 130 * k_;
      if (p.belt) { const sh = toW(0.75 * Ta, (chinU + 0.1 * HHu) * k_, 0.02), hp = toW(-0.8 * Ta, hipU * k_, 0.02), mid = sh.clone().lerp(hp, 0.5); this.belt.visible = true; this.belt.position.copy(mid);
        this.belt.quaternion.copy(a.mesh.quaternion); const len = sh.distanceTo(hp); this.belt.scale.set(0.11 * sc2, len * 1.04, 1); this.belt.rotateZ(-Math.atan2(1.55 * Ta, (chinU + 0.1 * HHu - hipU) * k_)); }
      if (p.shades !== undefined) { const yH = (eyeU + 0.55 * 150 * (1 - p.shades)) * k_; this.shades.visible = true; this.shades.position.copy(toW(0.0, yH, 0.03)); this.shades.quaternion.copy(a.mesh.quaternion); this.shades.scale.set(270 * k_, 98 * k_, 1); }
      if (p.sweat) this.sweat.forEach((s, k) => { const u = ((t * 0.8 + k * 0.5) % 1); s.visible = true; s.position.copy(toW((k ? 0.72 : -0.72) * 150 * k_, (eyeU + 40 - 70 * u) * k_, 0.025)); s.quaternion.copy(a.mesh.quaternion); s.scale.set(0.05 * sc2, 0.075 * sc2, 1); });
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
    void clamp01; void N; void glassFlash; void motoAt;
    return look;
  }
}
const spin = (c: CarParts, v: number, t: number) => { c.wheels.forEach((w) => { w.children[0].rotation.x = -t * v / 0.33; }); };
const quadNo = 0;
// ---------------- texturas pequenas deste arquivo ----------------
import { ctex } from "./paint";
const flagTex = () => ctex("C_bandeira", 256, 180, (g) => { g.fillStyle = "#1f8a3e"; g.fillRect(0, 0, 256, 180); g.fillStyle = "#ffd21a"; g.beginPath(); g.moveTo(128, 18); g.lineTo(238, 90); g.lineTo(128, 162); g.lineTo(18, 90); g.closePath(); g.fill(); g.fillStyle = "#1e3a8a"; g.beginPath(); g.arc(128, 90, 40, 0, 7); g.fill(); g.strokeStyle = "#ffffff"; g.lineWidth = 6; g.beginPath(); g.arc(128, 120, 52, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); });
const vistaTex = () => ctex("C_vista", 512, 512, (g, r) => { const s = g.createLinearGradient(0, 0, 0, 512); s.addColorStop(0, "#a8c8ee"); s.addColorStop(1, "#e8eef4"); g.fillStyle = s; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 14; k++) { const x = k * 40 - 10 + r() * 20, w = 50 + r() * 40, h = 120 + r() * 240; g.fillStyle = ["#d8c8b8", "#c8b4a4", "#e8dcc8", "#b8c4cc", "#d4a890"][k % 5]; g.fillRect(x, 512 - h, w, h); g.fillStyle = "rgba(60,70,90,0.35)"; for (let y = 512 - h + 14; y < 500; y += 26) for (let xx = x + 8; xx < x + w - 10; xx += 18) g.fillRect(xx, y, 9, 12); } });
const relogioTex = () => ctex("C_relogio", 256, 256, (g) => { g.fillStyle = "#ffffff"; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = "#1a1a1a"; g.font = "bold 30px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  for (let h = 1; h <= 12; h++) { const a = (h / 12) * Math.PI * 2; g.fillText(String(h), 128 + 98 * Math.sin(a), 128 - 98 * Math.cos(a)); } g.save(); g.translate(128, 128); g.rotate(1.9); g.fillRect(-5, -70, 10, 70); g.rotate(1.1); g.fillRect(-4, -90, 8, 90); g.restore(); });
const oilTex = () => ctex("C_oleo", 1024, 1024, (g, r) => { g.clearRect(0, 0, 1024, 1024); for (let k = 0; k < 18; k++) { const x = 200 + r() * 620, y = 200 + r() * 620, s = 30 + r() * 120, c = g.createRadialGradient(x, y, 0, x, y, s); c.addColorStop(0, "rgba(20,18,16,0.55)"); c.addColorStop(0.7, "rgba(20,18,16,0.25)"); c.addColorStop(1, "rgba(20,18,16,0)"); g.fillStyle = c; g.beginPath(); g.ellipse(x, y, s, s * (0.5 + r() * 0.5), r() * 3, 0, 7); g.fill(); } });
const pegTex = () => ctex("C_ferramentas", 1024, 420, (g, r) => { g.fillStyle = "#c8a878"; g.fillRect(0, 0, 1024, 420); g.fillStyle = "rgba(60,40,20,0.5)"; for (let x = 16; x < 1024; x += 32) for (let y = 16; y < 420; y += 32) { g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); }
  g.strokeStyle = "#1c1814"; g.lineWidth = 5; const cols = ["#c82a2a", "#2a5ac8", "#e8a020", "#3a3a3a", "#8a8a8a"];
  for (let k = 0; k < 16; k++) { const x = 40 + k * 60, y = 60 + r() * 60, c = cols[k % 5]; g.fillStyle = c; if (k % 3 === 0) { g.fillRect(x, y, 22, 140); g.strokeRect(x, y, 22, 140); g.fillStyle = "#8a8e94"; g.fillRect(x + 7, y + 140, 8, 90); } else if (k % 3 === 1) { g.fillStyle = "#9aa0a8"; g.fillRect(x + 6, y, 12, 200); g.beginPath(); g.arc(x + 12, y, 22, 0, 7); g.fill(); g.stroke(); } else { g.fillRect(x, y + 20, 34, 120); g.strokeRect(x, y + 20, 34, 120); g.fillStyle = "#3a3a3a"; g.fillRect(x + 4, y + 140, 26, 60); } } });
const beltTex = () => ctex("C_cinto", 64, 512, (g) => { g.clearRect(0, 0, 64, 512); g.fillStyle = "#24262a"; g.fillRect(8, 0, 48, 512); g.strokeStyle = "#1c1814"; g.lineWidth = 6; g.strokeRect(8, -4, 48, 520);
  g.strokeStyle = "#5a5e66"; g.lineWidth = 2; g.setLineDash([8, 6]); for (const x of [16, 48]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); } g.setLineDash([]);
  g.fillStyle = "#c8ccd2"; g.fillRect(4, 400, 56, 46); g.strokeRect(4, 400, 56, 46); });
