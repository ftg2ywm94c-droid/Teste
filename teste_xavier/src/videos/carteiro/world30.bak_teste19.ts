// Vídeo 30 "O carteiro e a pedra": mundo 3D das cenas de teste (§14: PBR com texturas CC0 do Poly Haven, HDRI de céu,
// árvores por impostores; só o carteiro é desenhado).
//   SET_A (cena 1): estrada de terra no campo da Drôme ao pôr do sol, muros de pedra seca, colinas, vilarejo de pedra ao
//                   longe; sol baixo e quente em contraluz, sombras azul-roxo (hemisfério azul), poeira dourada no ar.
//   SET_B (cena 9): o jardim à noite: o muro de pedra crescendo, o monte de pedras, a casa com a janela acesa ao fundo,
//                   o lampião a óleo no chão (luz principal, com sombra) + preenchimento azul fraco constante + lua.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";
import { Kit, V } from "./build";
import { ctex, rng } from "./paint";
import { lightAt } from "./lights";
import { CHAR, CLOUD } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { fxGlow } from "./cast";
import { ep30, wallTop9, handStone9 } from "./cast30";
import { FPS, A, B, YAW_A, SUN_DIR, YAW_B, SET_A, SET_B, SUN_EL, sceneAt, cam30, stone1, dustAt, LAMP, PILE, WALL_Z, lay9, N, type V3 } from "./f30";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
let ASSETS: { imp: Record<string, Imp>; tex: Record<string, Tex>; dusk: THREE.Texture; night: THREE.Texture } | null = null;
const TEXS = ["gravel_road", "aerial_grass_rock", "stone_wall", "castle_wall_slates", "rock_face_03", "clay_roof_tiles_02"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const tl = new THREE.TextureLoader(), hl = new HDRLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const hdr = (f: string) => hl.loadAsync(staticFile(f)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; });
    kitP = Promise.all([
      fetch(staticFile("gps/env/impostores.json")).then((r) => r.json() as Promise<Record<string, { w: number; h: number; base: number }>>).then((meta) =>
        Promise.all(Object.entries(meta).filter(([n]) => ["tree_small_02", "island_tree_02", "shrub_01", "shrub_03", "grass_medium_02", "fir_tree_01"].includes(n)).map(([n, m]) =>
          tl.loadAsync(staticFile(`gps/env/${n}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [n, { tex: t, ...m }] as const; })))),
      Promise.all(TEXS.map((n) => Promise.all([tex(`carteiro/ph/${n}/${n}_diff_1k.jpg`, true), tex(`carteiro/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`carteiro/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hdr("carteiro/ph/qwantani_dusk_2_puresky/qwantani_dusk_2_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_night_puresky/qwantani_night_puresky_2k.hdr"),
    ]).then(([ms, ts, dusk, night]) => { ASSETS = { imp: Object.fromEntries(ms), tex: Object.fromEntries(ts), dusk, night }; return {} as Kit; });
  }
  return kitP;
};

const M4 = (set: V3, yaw: number, x: number, y: number, z: number, ry = 0, s: [number, number, number] = [1, 1, 1]) => {
  const c = Math.cos(yaw), sn = Math.sin(yaw);
  return new THREE.Matrix4().compose(V(set[0] + c * x + sn * z, set[1] + y, set[2] - sn * x + c * z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), yaw + ry), V(...s));
};

/** pedra irregular: icosaedro amassado por ruído (determinístico pela semente), achatado embaixo */
const rockGeo = (seed: number, r0: number, sq: [number, number, number] = [1, 0.75, 0.9], amp = 0.28, det = 2) => {
  const g = new THREE.IcosahedronGeometry(r0, det), p = g.attributes.position, R = rng(seed);
  const ph = [R() * 9, R() * 9, R() * 9, R() * 9, R() * 9, R() * 9];
  for (let i = 0; i < p.count; i++) {
    const v = V(p.getX(i), p.getY(i), p.getZ(i)), n = v.clone().normalize();
    const k = 1 + amp * (0.55 * Math.sin(3.1 * n.x + ph[0]) * Math.sin(2.7 * n.y + ph[1]) + 0.3 * Math.sin(6.3 * n.z + ph[2]) * Math.cos(5.1 * n.x + ph[3]) + 0.15 * Math.sin(11 * n.y + ph[4] + 7 * n.z));
    v.copy(n).multiplyScalar(r0 * k); v.x *= sq[0]; v.y *= sq[1]; v.z *= sq[2]; if (v.y < -0.55 * r0 * sq[1]) v.y = -0.55 * r0 * sq[1] + (v.y + 0.55 * r0 * sq[1]) * 0.2;
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
};

/** a pedra estranha da cena 1: cheia de furos e caroços (o tufo da Drôme), ocre */
const oddStoneGeo = () => {
  const g = new THREE.IcosahedronGeometry(0.095, 4), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const n = V(p.getX(i), p.getY(i), p.getZ(i)).normalize();
    const lump = 0.32 * Math.sin(2.2 * n.x + 1.1) * Math.cos(1.7 * n.z) + 0.18 * Math.sin(5.3 * n.y + 2 * n.x);
    const pits = -0.07 * Math.sin(13 * n.x + 4) * Math.sin(11 * n.y + 1) * Math.sin(12 * n.z + 2);
    const v = n.multiplyScalar(0.095 * (1 + lump + pits)); v.x *= 1.35; v.y *= 0.85; v.z *= 1.0; p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
};

/** céu de reserva desenhado (o fundo de verdade é o HDRI; este só preenche o chão sob o horizonte com névoa) */
const glowTex = (key: string, col: string) => ctex(key, 128, 128, (g) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, col); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private setA = new THREE.Group(); private setB = new THREE.Group();
  private sun = new THREE.DirectionalLight("#ffab5e", 3.2); private hemiA = new THREE.HemisphereLight("#8a93d8", "#6a4a38", 0.75);
  private moon = new THREE.DirectionalLight("#8fa6ff", 0.9); private hemiB = new THREE.HemisphereLight("#5468c4", "#1c1c30", 0.6);
  private lampL = new THREE.PointLight("#ffae58", 5, 9, 1.6); private lampFlame!: THREE.MeshBasicMaterial;
  private stone!: THREE.Mesh; private hand9!: THREE.Mesh; private wallLaid: THREE.Mesh[] = [];
  private motes: { p: THREE.Vector3; ph: number; s: number }[] = [];
  private sunDisc = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: new THREE.Color(10, 6.5, 3.2), transparent: true, depthWrite: false, fog: false }));

  constructor(_kit: Kit) {
    const Aa = ASSETS!, R = this.root;
    R.add(this.setA, this.setB);
    const pbr = (key: string, rep: number, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = Aa.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(rep, rep); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const r = rng(3030);

    // ================= SET_A: estrada de terra ao pôr do sol =================
    {
      const G = this.setA, add = (geo: THREE.BufferGeometry, m: THREE.Material, mat: THREE.Matrix4, shadow = true) => { const me = new THREE.Mesh(geo, m); me.applyMatrix4(mat); me.receiveShadow = true; me.castShadow = shadow; G.add(me); return me; };
      const Mroad = pbr("gravel_road", 3, { color: new THREE.Color(1.0, 0.82, 0.62) });
      const Mfield = pbr("aerial_grass_rock", 14, { color: new THREE.Color(1.0, 0.84, 0.55) });   // capim seco: ocre, verde só no detalhe
      const Mwall = pbr("stone_wall", 1.5, { color: new THREE.Color(1.0, 0.86, 0.68) });
      const Mhouse = pbr("castle_wall_slates", 1, { color: new THREE.Color(1.0, 0.85, 0.66) });
      const Mroof = pbr("clay_roof_tiles_02", 1, {});
      // o campo e a estrada (correm em z; o sol em -z)
      add(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), Mfield, M4(SET_A, YAW_A, 0, -0.01, -60), false);
      { const g = new THREE.PlaneGeometry(3.4, 120, 8, 120).rotateX(-Math.PI / 2), p = g.attributes.position;
        for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, 0.012 * Math.sin(z * 1.7 + x * 2.3) - 0.02 * (Math.abs(x) > 1.4 ? 1 : 0) + 0.015 * Math.max(0, 1 - Math.abs(Math.abs(x) - 0.75) / 0.25)); }
        g.computeVertexNormals(); g.attributes.uv.array.forEach((_, i, a) => { if (i % 2) (a as Float32Array)[i] *= 34; }); add(g, Mroad, M4(SET_A, YAW_A, 0, 0, -50), false); }
      // muros de pedra seca dos dois lados (com falhas)
      for (const side of [-1, 1]) for (let z = 6; z > -70; z -= 3.2) { if (r() < 0.12) continue; const h = 0.55 + r() * 0.25;
        add(new THREE.BoxGeometry(3.1, h, 0.45, 6, 3, 2).translate(0, h / 2, 0), Mwall, M4(SET_A, YAW_A, side * (2.6 + r() * 0.15), 0, z, Math.PI / 2 + (r() - 0.5) * 0.05)); }
      // pedras soltas na beira da estrada
      const Mrock = pbr("rock_face_03", 1, { color: new THREE.Color(0.95, 0.78, 0.6) });
      for (let i = 0; i < 26; i++) { const s = 0.04 + r() * 0.08, side = r() < 0.5 ? -1 : 1; add(rockGeo(100 + i, s), Mrock, M4(SET_A, YAW_A, side * (1.0 + r() * 0.9), s * 0.35, 2 - r() * 26, r() * 6)); }
      // colinas ao longe (contra o sol: viram silhuetas azuladas com a névoa)
      for (let i = 0; i < 9; i++) { const w = 60 + r() * 70, h = 10 + r() * 16; const g = new THREE.SphereGeometry(1, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2); g.scale(w, h, w * 0.6);
        add(g, Mfield, M4(SET_A, YAW_A, (r() - 0.5) * 320, -1, -150 - r() * 140), false); }
      // o vilarejo de pedra: à esquerda, meio longe (casas, telhados de barro, um campanário)
      const house = (x: number, z: number, w: number, d: number, h: number, ry: number) => {
        add(new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0), Mhouse, M4(SET_A, YAW_A, x, 0, z, ry));
        const roof = new THREE.ConeGeometry(Math.hypot(w, d) / 2 * 1.05, h * 0.38, 4, 1).rotateY(Math.PI / 4).scale(w / Math.hypot(w, d) * 1.414, 1, d / Math.hypot(w, d) * 1.414).translate(0, h + h * 0.19, 0);
        add(roof, Mroof, M4(SET_A, YAW_A, x, 0, z, ry)); };
      for (let i = 0; i < 9; i++) house(-14 - r() * 16, -26 - r() * 22, 5 + r() * 3, 4 + r() * 3, 4 + r() * 3, (r() - 0.5) * 0.6);
      add(new THREE.BoxGeometry(2.6, 13, 2.6).translate(0, 6.5, 0), Mhouse, M4(SET_A, YAW_A, -22, 0, -40, 0.2));
      add(new THREE.ConeGeometry(2.1, 3.5, 4).rotateY(Math.PI / 4).translate(0, 14.7, 0), Mroof, M4(SET_A, YAW_A, -22, 0, -40, 0.2));
      // árvores e arbustos (impostores), capim nas bordas
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M4(SET_A, YAW_A, x, 0, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (let z = 4; z > -90; z -= 5 + r() * 7) for (const side of [-1, 1]) { if (r() < 0.45) continue; put(r() < 0.55 ? "tree_small_02" : "island_tree_02", side * (4.2 + r() * 5), z, 1.0 + r() * 0.6); }
      for (let i = 0; i < 40; i++) put(r() < 0.5 ? "shrub_01" : "shrub_03", (r() < 0.5 ? -1 : 1) * (2.0 + r() * 0.5), 3 - r() * 40, 0.5 + r() * 0.6);
      for (let i = 0; i < 160; i++) put("grass_medium_02", (r() < 0.5 ? -1 : 1) * (1.55 + r() * 0.9), 1.5 - r() * 32, 0.5 + r() * 0.7);
      this.impostors(G, place, new THREE.Color(0.95, 0.85, 0.62));
      // a pedra estranha (quem se mexe é ela: posição pelo tempo)
      this.stone = new THREE.Mesh(oddStoneGeo(), pbr("rock_face_03", 0.6, { color: new THREE.Color(1.15, 0.86, 0.55) })); this.stone.castShadow = true; this.stone.receiveShadow = true; this.stone.layers.set(NOINK); G.add(this.stone);
      // luzes: sol baixo de contraluz (com sombra longa) + céu azul-roxo para as sombras
      this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02;
      G.add(this.sun, this.sun.target, this.hemiA);
      // correção 3: o disco do sol (pequeno, quente, com halo pelo bloom), sempre a 1,5 km na direção do sol do HDRI
      (this.sunDisc.material as THREE.MeshBasicMaterial).map = ctex("sol30", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.22, "rgba(255,250,235,1)"); gr.addColorStop(0.3, "rgba(255,210,150,0.45)"); gr.addColorStop(1, "rgba(255,160,90,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
      this.sunDisc.scale.setScalar(150); this.sunDisc.layers.set(NOINK); this.sunDisc.renderOrder = -1; G.add(this.sunDisc);
      for (let i = 0; i < 70; i++) this.motes.push({ p: V((r() - 0.5) * 3, 0.2 + r() * 1.8, -r() * 4), ph: r() * 6.28, s: 0.006 + r() * 0.012 });
    }

    // ================= SET_B: o jardim à noite =================
    {
      const G = this.setB, add = (geo: THREE.BufferGeometry, m: THREE.Material, mat: THREE.Matrix4, shadow = true) => { const me = new THREE.Mesh(geo, m); me.applyMatrix4(mat); me.receiveShadow = true; me.castShadow = shadow; G.add(me); return me; };
      const Mground = pbr("aerial_grass_rock", 10, { color: new THREE.Color(0.9, 0.8, 0.62) });
      const Mrock = pbr("rock_face_03", 1, { color: new THREE.Color(0.66, 0.6, 0.56) });   // correção 2: muro mais escuro
      const Mnew = pbr("rock_face_03", 0.7, { color: new THREE.Color(1.35, 1.22, 1.02), emissive: new THREE.Color(0.16, 0.11, 0.06) });   // a pedra nova: clara, destaca do muro
      const Mhouse = pbr("castle_wall_slates", 1.2, { color: new THREE.Color(0.95, 0.84, 0.7) });
      const Mroof = pbr("clay_roof_tiles_02", 1.5, {});
      add(new THREE.PlaneGeometry(120, 120).rotateX(-Math.PI / 2), Mground, M4(SET_B, YAW_B, 0, -0.005, 0), false);
      // o muro em construção: fiadas de pedras irregulares de x -2,2 a 2,0 (as fiadas de baixo já prontas)
      const wallRocks: THREE.BufferGeometry[] = [];
      for (let row = 0; row < 7; row++) { const y = 0.06 + row * 0.085; for (let x = -2.2; x < 2.0; ) { const s = 0.07 + r() * 0.05; const g = rockGeo(500 + row * 40 + Math.round(x * 10), s, [1.25, 0.7, 0.85], 0.4, 2);
        g.rotateY((r() - 0.5) * 0.5).translate(x + s, y, WALL_Z + (r() - 0.5) * 0.06); wallRocks.push(g); x += s * 2.3; } }
      add(mergeGeometries(wallRocks, false)!, Mrock, M4(SET_B, YAW_B, 0, 0, 0));
      // as pedras que ele assenta nesta cena (aparecem uma a uma)
      for (let i = 0; i < 8; i++) { const g = rockGeo(900 + i, 0.085, [1.3, 0.62, 0.85], 0.22, 1); const me = add(g, Mnew, M4(SET_B, YAW_B, 0.47 + ((i % 4) - 1.5) * 0.2, 0.62 + 0.045 * Math.floor(i / 4), WALL_Z + 0.02, r())); me.visible = false; this.wallLaid.push(me); }
      // o monte de pedras aos pés dele e outros montes pelo jardim
      for (const [cx, cz, n] of [[PILE[0], PILE[2], 14], [-2.6, 1.4, 22], [2.4, -1.8, 18]] as [number, number, number][]) for (let i = 0; i < n; i++) { const s = 0.06 + r() * 0.07, a = r() * 6.28, d = r() * 0.32 * Math.sqrt(n / 14);
        add(rockGeo(1200 + i + n * 7, s, [1.2, 0.7, 0.9], 0.25, 1), Mrock, M4(SET_B, YAW_B, cx + Math.cos(a) * d, s * 0.4 + (d < 0.12 ? 0.06 : 0), cz + Math.sin(a) * d, r() * 6)); }
      // a pedra nas mãos
      this.hand9 = add(rockGeo(1999, 0.09, [1.3, 0.65, 0.9], 0.22, 2), Mnew, new THREE.Matrix4()); this.hand9.layers.set(NOINK);
      // a casa ao fundo, com a janela acesa (quente)
      add(new THREE.BoxGeometry(7, 4.2, 5).translate(0, 2.1, 0), Mhouse, M4(SET_B, YAW_B, -2.5, 0, -14, 0.12));
      add(new THREE.ConeGeometry(4.6, 1.8, 4).rotateY(Math.PI / 4).scale(1.0, 1, 0.72).translate(0, 5.1, 0), Mroof, M4(SET_B, YAW_B, -2.5, 0, -14, 0.12));
      const win = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.35, 0.55) });
      for (const wx of [-2.4, 0.6]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.0), win); w.applyMatrix4(M4(SET_B, YAW_B, -2.5 + wx * Math.cos(0.12), 1.6, -14 + 2.51, 0.12)); w.layers.set(NOINK); G.add(w); }
      const winL = new THREE.PointLight("#ffb466", 1.5, 6, 1.8); winL.position.set(...B([-2.2, 1.6, -11.0])); G.add(winL);
      // árvores escuras em volta (impostores) e capim
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M4(SET_B, YAW_B, x, 0, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (const [x, z] of [[-6, -5], [5, -6], [7, -2], [-8, 0], [4, -12], [-4, -14], [9, -9]]) put(r() < 0.5 ? "tree_small_02" : "island_tree_02", x, z, 1.1 + r() * 0.5);
      for (let i = 0; i < 90; i++) { const a = r() * 6.28, d = 1.6 + r() * 4; put("grass_medium_02", Math.cos(a) * d, Math.sin(a) * d * 0.7, 0.5 + r() * 0.5); }
      this.impostors(G, place, new THREE.Color(0.75, 0.75, 0.7));
      // o lampião a óleo: base de lata, globo de vidro aceso, chama, alça
      const tin = new THREE.MeshStandardMaterial({ color: "#3a3430", metalness: 0.7, roughness: 0.45 });
      add(new THREE.CylinderGeometry(0.075, 0.085, 0.07, 20).translate(0, 0.035, 0), tin, M4(SET_B, YAW_B, ...LAMP));
      add(new THREE.CylinderGeometry(0.05, 0.075, 0.03, 20).translate(0, 0.085, 0), tin, M4(SET_B, YAW_B, ...LAMP));
      add(new THREE.CylinderGeometry(0.03, 0.045, 0.03, 16).translate(0, 0.25, 0), tin, M4(SET_B, YAW_B, ...LAMP));
      const glass = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.05, 0.5), transparent: true, opacity: 0.55, depthWrite: false });
      const gl = new THREE.Mesh(new THREE.SphereGeometry(0.062, 20, 14).scale(1, 1.35, 1).translate(0, 0.17, 0), glass); gl.applyMatrix4(M4(SET_B, YAW_B, ...LAMP)); gl.layers.set(NOINK); G.add(gl);
      this.lampFlame = new THREE.MeshBasicMaterial({ color: new THREE.Color(6, 3.4, 1.2) });
      const fl = new THREE.Mesh(new THREE.SphereGeometry(0.014, 10, 8).scale(1, 2.2, 1).translate(0, 0.16, 0), this.lampFlame); fl.applyMatrix4(M4(SET_B, YAW_B, ...LAMP)); fl.layers.set(NOINK); G.add(fl);
      const handle = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.005, 6, 24, Math.PI).translate(0, 0.27, 0), tin); handle.applyMatrix4(M4(SET_B, YAW_B, ...LAMP)); G.add(handle);
      this.lampL.position.set(...B([LAMP[0], 0.19, LAMP[2]])); this.lampL.castShadow = true; this.lampL.shadow.mapSize.set(1024, 1024); this.lampL.shadow.bias = -0.002; this.lampL.shadow.camera.near = 0.05;
      this.moon.castShadow = true; this.moon.shadow.mapSize.set(1024, 1024); this.moon.shadow.bias = -0.0005;
      G.add(this.lampL, this.moon, this.moon.target, this.hemiB);
    }
  }

  private impostors(G: THREE.Group, place: Record<string, THREE.Matrix4[]>, tint: THREE.Color) {
    const up = V(0, 1, 0);
    for (const [k, list] of Object.entries(place)) { const im0 = ASSETS!.imp[k]; if (!im0) continue; const parts: THREE.BufferGeometry[] = [];
      for (const rot of [0, Math.PI / 2]) { const pg = new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot); const nn = pg.attributes.normal;
        for (let i = 0; i < nn.count; i++) { const v = V(nn.getX(i), nn.getY(i), nn.getZ(i)).multiplyScalar(0.45).addScaledVector(up, 0.9).normalize(); nn.setXYZ(i, v.x, v.y, v.z); } parts.push(pg); }
      const im = new THREE.InstancedMesh(mergeGeometries(parts, false)!, new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: tint }), list.length);
      list.forEach((mm, i) => im.setMatrixAt(i, mm)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true;
      im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); G.add(im); }
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, sc = sceneAt(t), night = sc === 9;
    const c = cam30(t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.near = 0.02; cam.far = 3000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    this.setA.visible = !night; this.setB.visible = night;
    const L = lightAt(night ? 2 : 1);
    if (!night) {
      // sol do HDRI (contraluz) e o céu azul-roxo nas sombras
      const sunDir = V(...SUN_DIR).multiplyScalar(Math.cos(SUN_EL)).setY(Math.sin(SUN_EL) + 0.06).normalize();   // o sol do HDRI
      this.sunDisc.position.copy(cam.position).addScaledVector(V(...SUN_DIR).multiplyScalar(Math.cos(SUN_EL)).setY(Math.sin(SUN_EL)).normalize(), 1500); this.sunDisc.quaternion.copy(cam.quaternion);
      this.sun.position.copy(focus).addScaledVector(sunDir, 60); this.sun.target.position.copy(focus);
      const s = this.sun.shadow.camera, Rr = 9; s.left = -Rr; s.right = Rr; s.top = Rr; s.bottom = -Rr; s.near = 1; s.far = 140; s.updateProjectionMatrix();
      scene.background = ASSETS!.dusk; scene.backgroundIntensity = 0.48; scene.environment = ASSETS!.dusk; scene.environmentIntensity = 0.55;
      scene.fog = new THREE.Fog("#c98f6a", 40, 300);
      CHAR.uCharTint.value.set(1.0, 0.86, 0.72); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(0.88, 0.84, 0.96);
      const st = stone1(t); this.stone.position.set(...A(st.p)); this.stone.rotation.set(0.15, YAW_A + st.ry, 0.1);
    } else {
      const moonDir = V(-0.5, 0.75, 0.45).normalize();
      this.moon.position.copy(focus).addScaledVector(moonDir, 40); this.moon.target.position.copy(focus);
      const s = this.moon.shadow.camera, Rr = 6; s.left = -Rr; s.right = Rr; s.top = Rr; s.bottom = -Rr; s.near = 1; s.far = 100; s.updateProjectionMatrix();
      const fl = 1 + 0.05 * Math.sin(t * 23) + 0.04 * Math.sin(t * 37 + 1.3); this.lampL.intensity = 5 * fl; this.lampFlame.color.setRGB(6 * fl, 3.4 * fl, 1.2 * fl);
      scene.background = ASSETS!.night; scene.backgroundIntensity = 0.22; scene.environment = ASSETS!.night; scene.environmentIntensity = 0.12;
      scene.fog = new THREE.Fog("#141a30", 12, 90);
      CHAR.uCharTint.value.set(0.98, 0.84, 0.7); CHAR.uCharShade.value = 0.93; CHAR.uGrad.value = 0.12; CHAR.uBodyGrad.value = 0.25; CHAR.uSideTint.value.set(0.72, 0.76, 0.98);
      const { n } = lay9(t); this.wallLaid.forEach((m, i) => (m.visible = i < Math.min(8, n)));
      this.hand9.position.set(...B(handStone9(t))); this.hand9.rotation.set(0, t * 0.2, 0);
      void wallTop9; void WALL_Z;
    }
    void SET_B; void YAW_B; void L;
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(night ? "night" : "golden", camInfo);
    const st: Stage = { places: [], fx: [] };
    ep30(camInfo, t, st);
    // cena 1: partículas de poeira no contraluz e o sopro dourado no "castelo"
    if (!night) {
      for (const m of this.motes) { const q = A([m.p.x + 0.05 * Math.sin(t * 0.7 + m.ph), m.p.y + 0.04 * Math.sin(t * 0.9 + m.ph * 2), m.p.z]);
        st.fx.push({ key: "mote30", cw: 256, ch: 256, draw: (p) => fxGlow(p, "rgba(255,214,150,0.9)"), x: q[0], y: q[1], z: q[2], w: m.s * 3, h: m.s * 3, soft: true }); }
      const d = dustAt(t);
      if (d > 0 && d < 1) { const sp = stone1(t).p; for (let i = 0; i < 26; i++) { const a = i * 2.39, rr = 0.05 + 0.5 * d * (0.5 + 0.5 * Math.sin(i * 7.1)), q = A([sp[0] + Math.cos(a) * rr, sp[1] + 0.1 * Math.sin(i) + 0.35 * d * (0.3 + (i % 5) / 5), sp[2] + Math.sin(a) * rr * 0.6]);
        const sz = (0.05 + 0.05 * ((i * 13) % 7) / 7) * (1 - 0.6 * d);
        st.fx.push({ key: "dust30", cw: 256, ch: 256, draw: (p) => fxGlow(p, "rgba(255,200,110,0.95)"), x: q[0], y: q[1], z: q[2], w: sz, h: sz, soft: true }); } }
    }
    void N; void glowTex;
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
    return focus;
  }
  reapply() { /* uma camada só */ }
}
