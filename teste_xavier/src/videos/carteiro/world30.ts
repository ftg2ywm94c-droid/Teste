// Vídeo 30 "O carteiro e a pedra": o mundo 3D inteiro (§14: PBR com texturas CC0 do Poly Haven, HDRIs de céu,
// árvores por impostores; só os personagens são desenhados).
//   A: estrada de terra no campo da Drôme, muros de pedra seca, colinas e o vilarejo de pedra (cenas 1, 2, 5, 6, 8)
//   B: o jardim do carteiro: o muro que cresce (cena 9, lampião), os montes de pedra, a cerca dos vizinhos (cena 7),
//      o palácio fantasma (cena 3), o palácio subindo (cena 10) e pronto (cena 11), os cartões-postais e o portal
//   C: o interior da casa: mesa, papel com o desenho, janela com luz de tarde (cena 4)
//   D: o cemitério e o túmulo no estilo do palácio (cena 12)
// A luz é por plano (golden, day, dusk2night, night, interior, lastsun): sol quente e baixo + céu azul-roxo nas
// sombras (nunca pretas); à noite o lampião é a luz principal + preenchimento azul constante.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";
import { Kit, V } from "./build";
import { ctex, rng } from "./paint";
import { CHAR, CLOUD } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage, fxGlow } from "./cast";
import { ep30, handStone9, lastStone12 } from "./cast30";
import {
  FPS, SETS, SetId, W, A, B, C, SUN_DIR, SUN_EL, shotAt, cam30, stone1, dustAt, t1Of, LAMP, PILE, WALL_Z, lay9, N, smooth, clamp01, lerp, lerp3, type V3,
  palaceAt, postman6a, postman6b, postman6c, postman8, postman7, BAG10, CARD_N, cardAt, ARCH, ARCH_N, archBlockAt, PAPER4, OLD12, lastStoneAt,
} from "./f30";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
let ASSETS: { imp: Record<string, Imp>; tex: Record<string, Tex>; dusk: THREE.Texture; night: THREE.Texture; day: THREE.Texture } | null = null;
const TEXS = ["gravel_road", "aerial_grass_rock", "stone_wall", "castle_wall_slates", "rock_face_03", "clay_roof_tiles_02", "wood_table_001", "brown_planks_09"];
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
      hdr("carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
    ]).then(([ms, ts, dusk, night, day]) => { ASSETS = { imp: Object.fromEntries(ms), tex: Object.fromEntries(ts), dusk, night, day }; return {} as Kit; });
  }
  return kitP;
};

/** matriz no referencial de um cenário */
const M = (id: SetId, x: number, y: number, z: number, ry = 0, s: [number, number, number] = [1, 1, 1]) => {
  const { o, yaw } = SETS[id], c = Math.cos(yaw), sn = Math.sin(yaw);
  return new THREE.Matrix4().compose(V(o[0] + c * x + sn * z, o[1] + y, o[2] - sn * x + c * z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), yaw + ry), V(...s));
};
const placeAt = (o: THREE.Object3D, id: SetId, p: V3, ry = 0) => { const q = W(id, p); o.position.set(q[0], q[1], q[2]); o.rotation.set(0, SETS[id].yaw + ry, 0); };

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
/** a pedra estranha da cena 1: caroços e furos rasos (o tufo da Drôme) */
const oddStoneGeo = () => {
  const g = new THREE.IcosahedronGeometry(0.095, 4), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const n = V(p.getX(i), p.getY(i), p.getZ(i)).normalize();
    const lump = 0.32 * Math.sin(2.2 * n.x + 1.1) * Math.cos(1.7 * n.z) + 0.18 * Math.sin(5.3 * n.y + 2 * n.x);
    const pits = -0.07 * Math.sin(13 * n.x + 4) * Math.sin(11 * n.y + 1) * Math.sin(12 * n.z + 2);
    const v = n.multiplyScalar(0.095 * (1 + lump + pits)); v.x *= 1.35; v.y *= 0.85; p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
};
/** coluna orgânica (tufo): cilindro com o raio mexido por ruído, mais grossa embaixo */
const lumpyColumn = (seed: number, r: number, h: number, taper = 0.75, amp = 0.22) => {
  const g = new THREE.CylinderGeometry(r * taper, r, h, 18, Math.max(6, Math.round(h * 6))).translate(0, h / 2, 0), p = g.attributes.position, R = rng(seed), a = R() * 9, b = R() * 9;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ang = Math.atan2(z, x), rr = Math.hypot(x, z); if (rr < 1e-4) continue;
    const k = 1 + amp * (0.6 * Math.sin(ang * 3 + y * 2.3 + a) * Math.sin(y * 4.1 + b) + 0.4 * Math.sin(ang * 7 + y * 6.7)); p.setX(i, x * k); p.setZ(i, z * k); }
  g.computeVertexNormals(); return g;
};
/** fachada orgânica: plano de w x h com relevo em +z (caroços, nichos rasos, saliências) */
const facadeGeo = (seed: number, w: number, h: number, depth = 0.22) => {
  const g = new THREE.PlaneGeometry(w, h, Math.round(w * 10), Math.round(h * 10)).translate(0, h / 2, 0), p = g.attributes.position, R = rng(seed), q = [R() * 9, R() * 9, R() * 9];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i);
    const n = 0.5 + 0.25 * Math.sin(x * 2.1 + q[0]) * Math.sin(y * 2.7 + q[1]) + 0.15 * Math.sin(x * 5.3 + y * 4.1 + q[2]) + 0.1 * Math.sin(x * 11 + y * 9);
    const niche = Math.max(0, Math.cos(((x % 1.6) / 1.6) * Math.PI * 2)) * Math.max(0, Math.sin((y / h) * Math.PI)) * 0.4;
    p.setZ(i, depth * (n - niche)); }
  g.computeVertexNormals(); return g;
};
/** textura de vime (cesto) */
const wickerTex = () => ctex("vime30", 256, 256, (g) => { g.fillStyle = "#8a6232"; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) for (let x = 0; x < 256; x += 32) { const o2 = (y / 16) % 2 ? 16 : 0; g.fillStyle = "#b88a4a"; g.beginPath(); g.ellipse(x + o2 + 8, y + 8, 13, 6, 0, 0, 7); g.fill(); g.strokeStyle = "#5a3e1e"; g.lineWidth = 2; g.stroke(); }
  g.fillStyle = "#4a3218"; for (let x = 0; x < 256; x += 32) g.fillRect(x, 0, 3, 256); });
/** os cartões-postais: templo, mesquita, castelo (desenho em sépia, genérico) */
const postcardTex = (k: number) => ctex(`postal30_${k}`, 256, 170, (g) => {
  g.fillStyle = "#efe2c4"; g.fillRect(0, 0, 256, 170); g.strokeStyle = "#8a6a44"; g.lineWidth = 6; g.strokeRect(6, 6, 244, 158);
  const sky = g.createLinearGradient(0, 14, 0, 130); sky.addColorStop(0, "#d8c49a"); sky.addColorStop(1, "#f2e6c8"); g.fillStyle = sky; g.fillRect(14, 14, 228, 120);
  g.fillStyle = "#6a4a2a"; g.strokeStyle = "#4a3018"; g.lineWidth = 2;
  if (k === 0) { g.beginPath(); g.moveTo(60, 60); g.lineTo(128, 30); g.lineTo(196, 60); g.closePath(); g.fill(); g.fillRect(60, 62, 136, 8); for (let x = 66; x < 196; x += 18) g.fillRect(x, 72, 8, 50); g.fillRect(56, 122, 144, 8); }
  else if (k === 1) { g.beginPath(); g.arc(118, 80, 34, Math.PI, 0); g.fill(); g.fillRect(84, 80, 68, 46); g.fillRect(176, 36, 12, 90); g.beginPath(); g.moveTo(176, 36); g.lineTo(182, 18); g.lineTo(188, 36); g.fill(); g.fillStyle = "#efe2c4"; g.beginPath(); g.arc(118, 112, 10, Math.PI, 0); g.fillRect(108, 112, 20, 14); g.fill(); }
  else { g.fillRect(60, 60, 136, 66); for (const x of [52, 112, 172]) { g.fillRect(x, 38, 32, 88); g.beginPath(); g.moveTo(x - 4, 38); g.lineTo(x + 16, 14); g.lineTo(x + 36, 38); g.fill(); } g.fillStyle = "#efe2c4"; g.fillRect(118, 96, 20, 30); }
  g.fillStyle = "#4a3018"; g.font = "700 15px Poppins, sans-serif"; g.textAlign = "left"; g.fillText("CARTE POSTALE", 16, 156); g.strokeStyle = "#a0522d"; g.strokeRect(206, 138, 30, 22);
});
/** o papel na mesa: o palácio desenhado a lápis */
const sketchTex = () => ctex("rascunho30", 512, 360, (g) => { g.fillStyle = "#f2ead6"; g.fillRect(0, 0, 512, 360); g.strokeStyle = "#3a3028"; g.lineWidth = 3; g.lineCap = "round";
  g.beginPath(); g.moveTo(40, 300); g.lineTo(472, 300); g.stroke();
  g.strokeRect(70, 190, 372, 110); g.strokeRect(120, 120, 272, 70);
  for (let x = 90; x < 430; x += 42) { g.beginPath(); g.moveTo(x, 300); g.lineTo(x, 230); g.arc(x + 21, 230, 21, Math.PI, 0); g.lineTo(x + 42, 300); g.stroke(); }
  for (const [x, h] of [[90, 150], [256, 200], [420, 150]] as [number, number][]) { g.strokeRect(x - 16, 300 - h - 40, 32, h - 60); g.beginPath(); g.arc(x, 300 - h - 40, 22, Math.PI, 0); g.moveTo(x, 300 - h - 62); g.lineTo(x, 300 - h - 90); g.stroke(); }
  g.lineWidth = 1; for (let i = 0; i < 60; i++) { g.beginPath(); const x = 70 + (i * 37) % 370, y = 130 + (i * 53) % 160; g.arc(x, y, 4 + (i % 4), 0, 7); g.stroke(); }
});
/** o céu da janela da casa: tarde clara */
const windowSkyTex = () => ctex("janela30", 256, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#9cc0e8"); gr.addColorStop(0.7, "#f2dcb0"); gr.addColorStop(1, "#d8b07a"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "#8a9a6a"; g.beginPath(); g.moveTo(0, 200); g.quadraticCurveTo(80, 170, 160, 196); g.quadraticCurveTo(210, 210, 256, 190); g.lineTo(256, 256); g.lineTo(0, 256); g.fill(); });

type Light = { hdr: "dusk" | "day" | "night"; bgI: number; envI: number; dir: V3; sunI: number; sunCol: string; sky: string; gnd: string; hemiI: number;
  fog: [string, number, number] | null; char: V3; side: V3; disc: boolean; grade: number; stage: "golden" | "day" | "night" };
const sunAt = (el: number): V3 => { const c = Math.cos(el); return [SUN_DIR[0] * c, Math.sin(el), SUN_DIR[2] * c]; };
const MOON: V3 = [-0.5, 0.75, 0.45];
const L_GOLDEN: Light = { hdr: "dusk", bgI: 0.48, envI: 0.55, dir: sunAt(SUN_EL + 0.06), sunI: 3.2, sunCol: "#ffab5e", sky: "#8a93d8", gnd: "#6a4a38", hemiI: 0.75, fog: ["#c98f6a", 40, 300], char: [1.0, 0.86, 0.72], side: [0.88, 0.84, 0.96], disc: true, grade: 1, stage: "golden" };
const L_DAY: Light = { hdr: "day", bgI: 0.6, envI: 0.6, dir: sunAt(0.7), sunI: 3.0, sunCol: "#fff0d8", sky: "#9fb6e8", gnd: "#8a6a50", hemiI: 0.7, fog: ["#c8d4e4", 60, 420], char: [1.0, 0.95, 0.9], side: [0.9, 0.9, 0.96], disc: false, grade: 0, stage: "day" };
const L_NIGHT: Light = { hdr: "night", bgI: 0.22, envI: 0.12, dir: MOON, sunI: 0.9, sunCol: "#8fa6ff", sky: "#5468c4", gnd: "#1c1c30", hemiI: 0.6, fog: ["#141a30", 12, 90], char: [0.98, 0.84, 0.7], side: [0.72, 0.76, 0.98], disc: false, grade: 0, stage: "night" };
const L_INT: Light = { hdr: "day", bgI: 0, envI: 0.22, dir: sunAt(0.5), sunI: 0, sunCol: "#ffffff", sky: "#b8b0c8", gnd: "#3a3028", hemiI: 0.45, fog: null, char: [1.0, 0.92, 0.84], side: [0.86, 0.86, 0.96], disc: false, grade: 0, stage: "day" };
const L_LAST: Light = { ...L_GOLDEN, dir: sunAt(0.07), sunI: 2.8, sunCol: "#ff9a50", bgI: 0.42 };
const mixHex = (a: string, b: string, u: number) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), u).getHexString();
const lightAt30 = (t: number): Light => {
  const s = shotAt(t);
  switch (s.light) {
    case "golden": return L_GOLDEN;
    case "day": return s.scene === 6 ? { ...L_DAY, dir: sunAt(lerp(0.45, 0.8, clamp01((t - 19.6) / 5.2))) } : L_DAY;
    case "night": return L_NIGHT;
    case "interior": return L_INT;
    case "lastsun": return L_LAST;
    default: {   // dusk2night (cena 8): o céu passa de laranja a azul; o personagem nunca some (preenchimento azul crescente)
      const u = smooth((t - 28.4) / 4.5), a: Light = { ...L_GOLDEN, dir: sunAt(0.05), sunI: 2.4, bgI: 0.42 }, b: Light = { ...L_NIGHT, hemiI: 1.3, gnd: "#3e3e66", envI: 0.26, sunI: 1.7 }, m = (x: number, y: number) => lerp(x, y, u);
      return { hdr: u < 0.6 ? "dusk" : "night", bgI: u < 0.6 ? lerp(0.42, 0.14, u / 0.6) : lerp(0.14, 0.22, (u - 0.6) / 0.4), envI: m(a.envI, b.envI), dir: lerp3(a.dir, b.dir, u), sunI: m(a.sunI, b.sunI), sunCol: mixHex(a.sunCol, b.sunCol, u),
        sky: mixHex(a.sky, b.sky, u), gnd: mixHex(a.gnd, b.gnd, u), hemiI: m(a.hemiI, b.hemiI), fog: [mixHex("#c98f6a", "#141a30", u), m(40, 14), m(300, 100)], char: lerp3(a.char, [0.86, 0.86, 1.0], u), side: lerp3(a.side, b.side, u), disc: u < 0.5, grade: 1 - u, stage: u < 0.5 ? "golden" : "night" };
    }
  }
};

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private G: Record<SetId, THREE.Group> = { A: new THREE.Group(), B: new THREE.Group(), C: new THREE.Group(), D: new THREE.Group() };
  private sun = new THREE.DirectionalLight("#ffab5e", 3.2); private hemi = new THREE.HemisphereLight("#8a93d8", "#6a4a38", 0.75);
  private lampL = new THREE.PointLight("#ffae58", 5, 9, 1.6); private lampFlame!: THREE.MeshBasicMaterial; private lampG = new THREE.Group();
  private winSpot = new THREE.SpotLight("#ffd8a8", 0, 12, 0.5, 0.5, 1.0); private intFill = new THREE.PointLight("#9aa6ff", 0, 6, 1.5);
  private sunDisc = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: new THREE.Color(10, 6.5, 3.2), transparent: true, depthWrite: false, fog: false }));
  private stone!: THREE.Mesh; private hand9!: THREE.Mesh; private wallLaid: THREE.Mesh[] = []; private carry7!: THREE.Mesh; private last12!: THREE.Mesh;
  private wall9 = new THREE.Group(); private piles = new THREE.Group(); private fence = new THREE.Group();
  private pal: THREE.Group[] = []; private ghost = new THREE.Group();
  private basket = new THREE.Group(); private barrow = new THREE.Group(); private bag = new THREE.Group(); private bagFlap = new THREE.Group();
  private cards: THREE.Mesh[] = []; private blocks: THREE.Mesh[] = []; private blockHome: V3[] = []; private blockFrom: V3[] = [];
  private passerShadow!: THREE.Mesh;
  private motes: { p: THREE.Vector3; ph: number; s: number }[] = [];

  constructor(_kit: Kit) {
    const As = ASSETS!, R = this.root;
    for (const g of Object.values(this.G)) R.add(g);
    R.add(this.sun, this.sun.target, this.hemi);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02;
    const pbr = (key: string, rep: number, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = As.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(rep, rep); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const r = rng(3030);
    const adder = (G: THREE.Object3D) => (geo: THREE.BufferGeometry, m: THREE.Material, mat: THREE.Matrix4, shadow = true) => { const me = new THREE.Mesh(geo, m); me.applyMatrix4(mat); me.receiveShadow = true; me.castShadow = shadow; G.add(me); return me; };
    const Mrock = pbr("rock_face_03", 1, { color: new THREE.Color(0.95, 0.78, 0.6) });
    const Mhouse = pbr("castle_wall_slates", 1, { color: new THREE.Color(1.0, 0.85, 0.66) });
    const Mroof = pbr("clay_roof_tiles_02", 1, {});
    const Mwood = pbr("brown_planks_09", 0.5, { color: new THREE.Color(0.9, 0.75, 0.6) });
    const Mfield = pbr("aerial_grass_rock", 14, { color: new THREE.Color(1.0, 0.84, 0.55) });   // capim seco: ocre, verde só no detalhe
    const impostors = (G: THREE.Group, place: Record<string, THREE.Matrix4[]>, tint: THREE.Color) => {
      const up = V(0, 1, 0);
      for (const [k, list] of Object.entries(place)) { const im0 = As.imp[k]; if (!im0) continue; const parts: THREE.BufferGeometry[] = [];
        for (const rot of [0, Math.PI / 2]) { const pg = new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot); const nn = pg.attributes.normal;
          for (let i = 0; i < nn.count; i++) { const v = V(nn.getX(i), nn.getY(i), nn.getZ(i)).multiplyScalar(0.45).addScaledVector(up, 0.9).normalize(); nn.setXYZ(i, v.x, v.y, v.z); } parts.push(pg); }
        const im = new THREE.InstancedMesh(mergeGeometries(parts, false)!, new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: tint }), list.length);
        list.forEach((mm, i) => im.setMatrixAt(i, mm)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true;
        im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); G.add(im); }
    };
    const house = (add: ReturnType<typeof adder>, id: SetId, x: number, z: number, w: number, d: number, h: number, ry: number, face = 0) => {
      add(new THREE.BoxGeometry(w, h, d).translate(0, h / 2, 0), Mhouse, M(id, x, 0, z, ry));
      const roof = new THREE.ConeGeometry(Math.hypot(w, d) / 2 * 1.05, h * 0.38, 4, 1).rotateY(Math.PI / 4).scale(w / Math.hypot(w, d) * 1.414, 1, d / Math.hypot(w, d) * 1.414).translate(0, h + h * 0.19, 0);
      add(roof, Mroof, M(id, x, 0, z, ry));
      if (face) { const sh = new THREE.MeshStandardMaterial({ color: "#5a3a24", roughness: 0.8 });   // janelas com venezianas e a porta, na face +x (para a estrada)
        for (const [dz, y, ww, hh] of [[-w * 0.0 - d * 0.25, 1.6, 0.7, 0.9], [d * 0.25, 1.6, 0.7, 0.9], [0, 0.0, 0.9, 1.9]] as [number, number, number, number][]) {
          const pl = new THREE.Mesh(new THREE.PlaneGeometry(ww, hh).translate(0, hh / 2 + y, 0).rotateY(Math.PI / 2), sh); pl.applyMatrix4(M(id, x + w / 2 + 0.01, 0, z + dz, ry)); pl.receiveShadow = true; this.G[id].add(pl); } }
    };

    // ================= A: estrada, campo, vilarejo =================
    {
      const G = this.G.A, add = adder(G);
      const Mroad = pbr("gravel_road", 3, { color: new THREE.Color(1.0, 0.82, 0.62) });
      const Mwall = pbr("stone_wall", 1.5, { color: new THREE.Color(1.0, 0.86, 0.68) });
      add(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), Mfield, M("A", 0, -0.01, -60), false);
      { const g = new THREE.PlaneGeometry(3.4, 120, 8, 120).rotateX(-Math.PI / 2), p = g.attributes.position;
        for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, 0.012 * Math.sin(z * 1.7 + x * 2.3) - 0.02 * (Math.abs(x) > 1.4 ? 1 : 0) + 0.015 * Math.max(0, 1 - Math.abs(Math.abs(x) - 0.75) / 0.25)); }
        g.computeVertexNormals(); g.attributes.uv.array.forEach((_, i, a) => { if (i % 2) (a as Float32Array)[i] *= 34; }); add(g, Mroad, M("A", 0, 0, -50), false); }
      // muros de pedra seca (à esquerda, abertos no trecho do vilarejo)
      for (const side of [-1, 1]) for (let z = 6; z > -70; z -= 3.2) { if (r() < 0.12) continue; if (side < 0 && z < -24 && z > -66) continue; if (side > 0 && z < -28 && z > -46) continue; const h = 0.55 + r() * 0.25;
        add(new THREE.BoxGeometry(3.1, h, 0.45, 6, 3, 2).translate(0, h / 2, 0), Mwall, M("A", side * (2.6 + r() * 0.15), 0, z, Math.PI / 2 + (r() - 0.5) * 0.05)); }
      for (let i = 0; i < 40; i++) { const s = 0.04 + r() * 0.08, side = r() < 0.5 ? -1 : 1; add(rockGeo(100 + i, s), Mrock, M("A", side * (1.0 + r() * 0.9), s * 0.35, 2 - r() * 26, r() * 6)); }
      for (let i = 0; i < 9; i++) { const w = 60 + r() * 70, h = 10 + r() * 16; const g = new THREE.SphereGeometry(1, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2); g.scale(w, h, w * 0.6);
        add(g, Mfield, M("A", (r() - 0.5) * 320, -1, -150 - r() * 140), false); }
      // o vilarejo: casas longe (com o campanário) e a fileira colada na estrada, à esquerda (cena 2), e a caixa de correio
      for (let i = 0; i < 9; i++) house(add, "A", -14 - r() * 16, -26 - r() * 22, 5 + r() * 3, 4 + r() * 3, 4 + r() * 3, (r() - 0.5) * 0.6);
      add(new THREE.BoxGeometry(2.6, 13, 2.6).translate(0, 6.5, 0), Mhouse, M("A", -22, 0, -40, 0.2));
      add(new THREE.ConeGeometry(2.1, 3.5, 4).rotateY(Math.PI / 4).translate(0, 14.7, 0), Mroof, M("A", -22, 0, -40, 0.2));
      for (let z = -27; z > -64; ) { const d = 5 + r() * 2.5, w = 4 + r() * 1.5; house(add, "A", -2.4 - w / 2, z - d / 2, w, d, 4.2 + r() * 2.2, 0, 1); z -= d + 0.4 + (r() < 0.25 ? 2.5 : 0); }
      { const post = new THREE.MeshStandardMaterial({ color: "#4a3422", roughness: 0.9 });
        add(new THREE.BoxGeometry(0.07, 1.05, 0.07).translate(0, 0.525, 0), post, M("A", -1.95, 0, -38.0));
        add(new THREE.BoxGeometry(0.3, 0.38, 0.26).translate(0, 1.24, 0), new THREE.MeshStandardMaterial({ color: "#2e4a6a", roughness: 0.6, metalness: 0.2 }), M("A", -1.95, 0, -38.0));
        add(new THREE.BoxGeometry(0.02, 0.03, 0.18).translate(0.16, 1.32, 0), post, M("A", -1.95, 0, -38.0)); }
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M("A", x, 0, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (let z = 4; z > -90; z -= 5 + r() * 7) for (const side of [-1, 1]) { if (r() < 0.45) continue; if (side < 0 && z < -24 && z > -66) continue; put(r() < 0.55 ? "tree_small_02" : "island_tree_02", side * (4.2 + r() * 5), z, 1.0 + r() * 0.6); }
      for (let i = 0; i < 40; i++) put(r() < 0.5 ? "shrub_01" : "shrub_03", (r() < 0.5 ? -1 : 1) * (2.0 + r() * 0.5), 3 - r() * 40, 0.5 + r() * 0.6);
      for (let i = 0; i < 160; i++) put("grass_medium_02", (r() < 0.5 ? -1 : 1) * (1.55 + r() * 0.9), 1.5 - r() * 32, 0.5 + r() * 0.7);
      // pente fino: o travelling da cena 2 (x 4.6, z -35 a -38.2) atravessava o tronco de uma árvore da direita (tela quase preta aos 4,3 s);
      // tira só as árvores no caminho da câmera, depois de sortear tudo, para não mudar a posição de nenhum outro objeto
      for (const k of ["tree_small_02", "island_tree_02"]) if (place[k]) place[k] = place[k].filter((mm) => { const p = V(0, 0, 0).setFromMatrixPosition(mm), { o, yaw } = SETS.A, c = Math.cos(yaw), sn = Math.sin(yaw), dx = p.x - o[0], dz = p.z - o[2], x = c * dx - sn * dz, z = sn * dx + c * dz; return !(x > 3 && x < 6.5 && z < -32 && z > -41); });
      impostors(G, place, new THREE.Color(0.95, 0.85, 0.62));
      // a pedra estranha
      this.stone = new THREE.Mesh(oddStoneGeo(), pbr("rock_face_03", 0.6, { color: new THREE.Color(1.15, 0.86, 0.55) })); this.stone.castShadow = true; this.stone.receiveShadow = true; this.stone.layers.set(NOINK); G.add(this.stone);
      // o cesto de vime (cenas 6 e 8): cilindro aberto + pedras em cima + alças
      { const wk = wickerTex(); wk.wrapS = wk.wrapT = THREE.RepeatWrapping; wk.repeat.set(3, 2);
        const bm = new THREE.MeshStandardMaterial({ map: wk, roughness: 0.9, side: THREE.DoubleSide });
        const body = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.2, 0.55, 22, 1, true).translate(0, 0.275, 0), bm); body.castShadow = true; this.basket.add(body);
        const rim = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.025, 6, 24).rotateX(Math.PI / 2).translate(0, 0.55, 0), new THREE.MeshStandardMaterial({ color: "#6a4826", roughness: 0.9 })); this.basket.add(rim);
        for (let i = 0; i < 9; i++) { const a = i * 2.4, d = 0.13 * Math.sqrt((i + 1) / 9); const rk = new THREE.Mesh(rockGeo(4000 + i, 0.08), Mrock); rk.position.set(Math.cos(a) * d, 0.56 + 0.05 * (i % 3), Math.sin(a) * d); rk.castShadow = true; this.basket.add(rk); }
        G.add(this.basket); }
      // o carrinho de mão (cena 6c): caçamba de madeira, roda, pernas e cabos; pedras em cima. Origem = entre as mãos dele; +z = para a frente
      { const wood = new THREE.MeshStandardMaterial({ color: "#7a5434", roughness: 0.85 }), iron = new THREE.MeshStandardMaterial({ color: "#3a3634", roughness: 0.5, metalness: 0.6 });
        const tray = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.24, 0.78).translate(0, 0.5, 0.75), wood); tray.castShadow = true; this.barrow.add(tray);
        for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 1.5, 8).rotateX(Math.PI / 2 - 0.14).translate(s * 0.27, 0.62, 0.68), wood); h.castShadow = true; this.barrow.add(h);
          const leg = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.4, 0.04).translate(s * 0.24, 0.2, 0.5), wood); this.barrow.add(leg); }
        const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.04, 8, 24).rotateY(Math.PI / 2).translate(0, 0.2, 1.3), iron); wheel.castShadow = true; this.barrow.add(wheel);
        for (let i = 0; i < 14; i++) { const rk = new THREE.Mesh(rockGeo(4100 + i, 0.07 + 0.03 * ((i * 7) % 3) / 2), Mrock); rk.position.set(((i % 4) - 1.5) * 0.13, 0.66 + 0.06 * Math.floor(i / 6), 0.5 + ((i * 3) % 5) * 0.11); rk.castShadow = true; this.barrow.add(rk); }
        G.add(this.barrow); }
      G.add(this.sunDisc);
      (this.sunDisc.material as THREE.MeshBasicMaterial).map = ctex("sol30", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.22, "rgba(255,250,235,1)"); gr.addColorStop(0.3, "rgba(255,210,150,0.45)"); gr.addColorStop(1, "rgba(255,160,90,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
      this.sunDisc.scale.setScalar(150); this.sunDisc.layers.set(NOINK); this.sunDisc.renderOrder = -1;
      for (let i = 0; i < 70; i++) this.motes.push({ p: V((r() - 0.5) * 3, 0.2 + r() * 1.8, -r() * 4), ph: r() * 6.28, s: 0.006 + r() * 0.012 });
    }

    // ================= B: o jardim e o palácio =================
    {
      const G = this.G.B, add = adder(G);
      const Mground = pbr("aerial_grass_rock", 10, { color: new THREE.Color(0.9, 0.8, 0.62) });
      const Mdark = pbr("rock_face_03", 1, { color: new THREE.Color(0.66, 0.6, 0.56) });
      const Mnew = pbr("rock_face_03", 0.7, { color: new THREE.Color(1.35, 1.22, 1.02), emissive: new THREE.Color(0.16, 0.11, 0.06) });
      const Mpal = pbr("castle_wall_slates", 1.2, { color: new THREE.Color(1.3, 1.12, 0.88) });
      const Mtufa = pbr("rock_face_03", 0.8, { color: new THREE.Color(1.3, 1.14, 0.9) });
      add(new THREE.PlaneGeometry(160, 160).rotateX(-Math.PI / 2), Mground, M("B", 0, -0.005, 0), false);
      // o muro da cena 9 (vira a mureta do terraço depois) e as pedras que ele assenta
      { const wallRocks: THREE.BufferGeometry[] = [];
        for (let row = 0; row < 7; row++) { const y = 0.06 + row * 0.085; for (let x = -2.2; x < 2.0; ) { const s = 0.07 + r() * 0.05; const g = rockGeo(500 + row * 40 + Math.round(x * 10), s, [1.25, 0.7, 0.85], 0.4, 2);
          g.rotateY((r() - 0.5) * 0.5).translate(x + s, y, WALL_Z + (r() - 0.5) * 0.06); wallRocks.push(g); x += s * 2.3; } }
        adder(this.wall9)(mergeGeometries(wallRocks, false)!, Mdark, M("B", 0, 0, 0));
        for (let i = 0; i < 8; i++) { const me = adder(this.wall9)(rockGeo(900 + i, 0.085, [1.3, 0.62, 0.85], 0.22, 1), Mnew, M("B", 0.47 + ((i % 4) - 1.5) * 0.2, 0.62 + 0.045 * Math.floor(i / 4), WALL_Z + 0.02, r())); me.visible = false; this.wallLaid.push(me); }
        G.add(this.wall9); }
      // montes de pedra pelo jardim
      { const ap = adder(this.piles);
        for (const [cx, cz, n] of [[PILE[0], PILE[2], 14], [-2.6, 1.4, 22], [2.4, 1.2, 18], [-1.5, -0.2, 10], [1.2, 2.6, 12]] as [number, number, number][]) for (let i = 0; i < n; i++) { const s = 0.06 + r() * 0.07, a = r() * 6.28, d = r() * 0.32 * Math.sqrt(n / 14);
          ap(rockGeo(1200 + i + n * 7, s, [1.2, 0.7, 0.9], 0.25, 1), Mdark, M("B", cx + Math.cos(a) * d, s * 0.4 + (d < 0.12 ? 0.06 : 0), cz + Math.sin(a) * d, r() * 6)); }
        G.add(this.piles); }
      this.hand9 = add(rockGeo(1999, 0.09, [1.3, 0.65, 0.9], 0.22, 2), Mnew, new THREE.Matrix4()); this.hand9.layers.set(NOINK);
      this.carry7 = add(rockGeo(2999, 0.14, [1.2, 0.75, 0.9], 0.3, 2), Mnew, new THREE.Matrix4()); this.carry7.layers.set(NOINK);
      // a casa do carteiro, atrás do palácio, com a janela acesa
      house(add, "B", -2.5, -14, 7, 5, 4.2, 0.12);
      const win = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.35, 0.55) });
      for (const wx of [-2.4, 0.6]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.0), win); w.applyMatrix4(M("B", -2.5 + wx * Math.cos(0.12), 1.6, -14 + 2.51, 0.12)); w.layers.set(NOINK); this.lampG.add(w); }
      const winL = new THREE.PointLight("#ffb466", 1.5, 6, 1.8); winL.position.set(...B([-2.2, 1.6, -11.0])); this.lampG.add(winL);
      // a cerca de madeira dos vizinhos (cena 7), à direita
      { const af = adder(this.fence);
        for (let z = -1.5; z < 7; z += 1.1) af(new THREE.BoxGeometry(0.08, 1.15, 0.08).translate(0, 0.575, 0), Mwood, M("B", 4.9, 0, z));
        for (const y of [0.45, 0.95]) af(new THREE.BoxGeometry(0.05, 0.1, 8.6).translate(0, y, 0), Mwood, M("B", 4.92, 0, 2.75));
        G.add(this.fence); }
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M("B", x, 0, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (const [x, z] of [[-12, -5], [12, -6], [14, -2], [-14, 0], [9, -14], [-9, -16], [15, -11], [-15, -10], [8, 6], [-9, 7]]) put(r() < 0.5 ? "tree_small_02" : "island_tree_02", x, z, 1.1 + r() * 0.5);
      for (let i = 0; i < 120; i++) { const a = r() * 6.28, d = 1.6 + r() * 7; put("grass_medium_02", Math.cos(a) * d, 1.5 + Math.sin(a) * d * 0.7, 0.5 + r() * 0.5); }
      impostors(G, place, new THREE.Color(0.85, 0.82, 0.68));
      // o lampião (só na cena 9)
      { const al = adder(this.lampG), tin = new THREE.MeshStandardMaterial({ color: "#3a3430", metalness: 0.7, roughness: 0.45 });
        al(new THREE.CylinderGeometry(0.075, 0.085, 0.07, 20).translate(0, 0.035, 0), tin, M("B", ...LAMP));
        al(new THREE.CylinderGeometry(0.05, 0.075, 0.03, 20).translate(0, 0.085, 0), tin, M("B", ...LAMP));
        al(new THREE.CylinderGeometry(0.03, 0.045, 0.03, 16).translate(0, 0.25, 0), tin, M("B", ...LAMP));
        const glass = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.05, 0.5), transparent: true, opacity: 0.55, depthWrite: false });
        const gl = new THREE.Mesh(new THREE.SphereGeometry(0.062, 20, 14).scale(1, 1.35, 1).translate(0, 0.17, 0), glass); gl.applyMatrix4(M("B", ...LAMP)); gl.layers.set(NOINK); this.lampG.add(gl);
        this.lampFlame = new THREE.MeshBasicMaterial({ color: new THREE.Color(6, 3.4, 1.2) });
        const fl = new THREE.Mesh(new THREE.SphereGeometry(0.014, 10, 8).scale(1, 2.2, 1).translate(0, 0.16, 0), this.lampFlame); fl.applyMatrix4(M("B", ...LAMP)); fl.layers.set(NOINK); this.lampG.add(fl);
        al(new THREE.TorusGeometry(0.07, 0.005, 6, 24, Math.PI).translate(0, 0.27, 0), tin, M("B", ...LAMP));
        this.lampL.position.set(...B([LAMP[0], 0.19, LAMP[2]])); this.lampL.castShadow = true; this.lampL.shadow.mapSize.set(1024, 1024); this.lampL.shadow.bias = -0.002; this.lampL.shadow.camera.near = 0.05;
        this.lampG.add(this.lampL); G.add(this.lampG); }
      // ---- o palácio (frente em z = -1, 16 m de largura): 3 etapas que sobem do chão ----
      const parts: [THREE.BufferGeometry, THREE.Material][][] = [[], [], []];
      // etapa 0: o corpo de baixo (3 m), a fachada orgânica, a arcada de colunas e arcos
      parts[0].push([new THREE.BoxGeometry(16, 3, 6.8).translate(0, 1.5, -4.6), Mpal]);
      parts[0].push([facadeGeo(31, 16, 3).translate(0, 0, -1.2), Mtufa]);
      for (let k = 0; k < 11; k++) { const x = -8 + 1.6 * k; parts[0].push([lumpyColumn(40 + k, 0.2, 2.35).translate(x, 0, -0.75), Mtufa]);
        if (k < 10) parts[0].push([new THREE.TorusGeometry(0.8, 0.16, 8, 20, Math.PI).translate(x + 0.8, 2.35, -0.75), Mtufa]); }
      parts[0].push([new THREE.BoxGeometry(16.4, 0.35, 1.0).translate(0, 3.0, -0.95), Mtufa]);
      for (let i = 0; i < 70; i++) parts[0].push([rockGeo(5000 + i, 0.12 + r() * 0.12, [1, 0.9, 0.7], 0.35, 1).translate(-7.8 + r() * 15.6, 0.3 + r() * 2.5, -1.05), Mtufa]);
      // etapa 1: o corpo de cima (3 m), fachada, nichos com arquinhos, balaustrada do terraço
      parts[1].push([new THREE.BoxGeometry(13, 3, 5.6).translate(0, 1.5, -5.4), Mpal]);
      parts[1].push([facadeGeo(32, 13, 3).translate(0, 0, -2.6), Mtufa]);
      for (let k = 0; k < 8; k++) parts[1].push([new THREE.TorusGeometry(0.45, 0.1, 8, 16, Math.PI).translate(-5.6 + 1.6 * k, 1.6, -2.45), Mtufa]);
      for (let x = -7.8; x <= 7.8; x += 0.4) parts[1].push([lumpyColumn(80 + Math.round(x * 10), 0.06, 0.55, 0.8, 0.15).translate(x, 0.15, -0.6), Mtufa]);
      parts[1].push([new THREE.BoxGeometry(16, 0.12, 0.2).translate(0, 0.72, -0.6), Mtufa]);
      for (let i = 0; i < 50; i++) parts[1].push([rockGeo(5200 + i, 0.1 + r() * 0.12, [1, 0.9, 0.7], 0.35, 1).translate(-6.3 + r() * 12.6, 0.3 + r() * 2.5, -2.45), Mtufa]);
      // etapa 2: as três torres de topo bulboso e os dois gigantes na frente
      for (const [x, rr, h] of [[-7.2, 0.9, 8.5], [0, 1.2, 10.5], [7.2, 0.9, 8.5]] as [number, number, number][]) {
        parts[2].push([lumpyColumn(120 + x, rr, h, 0.85, 0.12).translate(x, 0, -4.4), Mtufa]);
        parts[2].push([new THREE.SphereGeometry(rr * 1.3, 20, 14).scale(1, 1.25, 1).translate(x, h + rr * 0.9, -4.4), Mtufa]);
        parts[2].push([new THREE.ConeGeometry(rr * 0.35, rr * 2.2, 12).translate(x, h + rr * 3.1, -4.4), Mtufa]); }
      for (const x of [-2.6, 2.6]) { parts[2].push([lumpyColumn(150 + x, 0.48, 6.3, 0.7, 0.28).translate(x, 0, -0.45), Mtufa]); parts[2].push([rockGeo(160 + x, 0.55, [1, 1.1, 1], 0.25, 2).translate(x, 6.75, -0.45), Mtufa]); }
      // o palácio "de sonho" (cena 3): o próprio material, iluminado, meio transparente (mantém textura e contraste)
      const ghostOf = new Map<THREE.Material, THREE.Material>(), ghostM = (m: THREE.Material) => { let g = ghostOf.get(m); if (!g) { g = m.clone(); g.transparent = true; g.opacity = 0.42; g.depthWrite = true; ghostOf.set(m, g); } return g; };
      parts.forEach((list, k) => {
        const grp = new THREE.Group(); grp.applyMatrix4(M("B", 0, k === 1 ? 3 : 0, 0)); G.add(grp); this.pal.push(grp);
        const byMat = new Map<THREE.Material, THREE.BufferGeometry[]>(); for (const [g, m] of list) { const a = byMat.get(m) ?? []; a.push(g.index ? g.toNonIndexed() : g); byMat.set(m, a); }
        for (const [m, gs] of byMat) { for (const g of gs) { if (!g.attributes.uv) g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); }
          const geo = mergeGeometries(gs.map((g) => { const c = new THREE.BufferGeometry(); c.setAttribute("position", g.attributes.position); c.setAttribute("normal", g.attributes.normal); c.setAttribute("uv", g.attributes.uv); return c; }), false)!;
          const me = new THREE.Mesh(geo, m); me.castShadow = true; me.receiveShadow = true; grp.add(me);
          const gh = new THREE.Mesh(geo, ghostM(m)); gh.applyMatrix4(M("B", 0, k === 1 ? 3 : 0, 0)); gh.layers.set(NOINK); this.ghost.add(gh); }
      });
      G.add(this.ghost);
      // os cartões-postais (cena 10)
      for (let i = 0; i < CARD_N; i++) { const m = new THREE.MeshStandardMaterial({ map: postcardTex(i % 3), roughness: 0.8, side: THREE.DoubleSide, emissive: new THREE.Color(0.18, 0.15, 0.1), emissiveMap: postcardTex(i % 3) });
        const c = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.2), m); c.layers.set(NOINK); c.castShadow = true; G.add(c); this.cards.push(c); }
      // o portal que se monta sozinho (cena 10c): 4 + 4 blocos nos batentes e 5 aduelas no arco
      for (let i = 0; i < ARCH_N; i++) {
        let home: V3, ry = 0;
        if (i < 8) { const s = i < 4 ? -1 : 1, j = i % 4; home = [ARCH[0] + s * 0.62, 0.21 + 0.4 * j, ARCH[2]]; }
        else { const a = Math.PI * (1 - (i - 8) / 4); home = [ARCH[0] + 0.62 * Math.cos(a), 1.6 + 0.62 * Math.sin(a), ARCH[2]]; ry = a; }
        this.blockHome.push(home); this.blockFrom.push([ARCH[0] + 1.3 + (i % 3) * 0.32, 0.16, ARCH[2] + 1.1 + Math.floor(i / 3) * 0.25]);
        const b = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.38, 0.34, 3, 3, 3), Mnew); b.userData.rz = ry; b.castShadow = true; b.receiveShadow = true; G.add(b); this.blocks.push(b); }
      // a bolsa de couro (cena 10a)
      { const lea = new THREE.MeshStandardMaterial({ color: "#6a3e1e", roughness: 0.55 });
        const body = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.24, 0.1).translate(0, 0, 0), lea); body.castShadow = true; this.bag.add(body);
        const flap = new THREE.Mesh(new THREE.BoxGeometry(0.33, 0.16, 0.012).translate(0, -0.08, 0), new THREE.MeshStandardMaterial({ color: "#7a4826", roughness: 0.5 })); this.bagFlap.add(flap); this.bagFlap.position.set(0, 0.12, 0.056); this.bag.add(this.bagFlap);
        const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.03, 0.01), new THREE.MeshStandardMaterial({ color: "#d9b45a", metalness: 0.8, roughness: 0.3 })); buckle.position.set(0, -0.14, 0.008); this.bagFlap.add(buckle);
        G.add(this.bag); }
    }

    // ================= C: o interior da casa =================
    {
      const G = this.G.C, add = adder(G);
      const Mwall = pbr("castle_wall_slates", 1.2, { color: new THREE.Color(0.95, 0.85, 0.72) });
      const Mfloor = pbr("brown_planks_09", 2, { color: new THREE.Color(0.85, 0.7, 0.55) });
      const Mtable = pbr("wood_table_001", 1, {});
      add(new THREE.PlaneGeometry(6, 6).rotateX(-Math.PI / 2), Mfloor, M("C", 0, 0, 0), false);
      add(new THREE.PlaneGeometry(6, 6).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#5a4636", roughness: 0.9 }), M("C", 0, 3, 0), false);
      for (const [x, z, ry] of [[-2.6, 0, Math.PI / 2], [2.6, 0, -Math.PI / 2], [0, 2.8, Math.PI]] as [number, number, number][]) add(new THREE.PlaneGeometry(6, 3).translate(0, 1.5, 0), Mwall, M("C", x, 0, z, ry), false);
      // a parede do fundo com a janela (abertura x 0,4..1,4, y 1,0..2,2)
      for (const [x0, x1, y0, y1] of [[-2.6, 0.4, 0, 3], [1.4, 2.6, 0, 3], [0.4, 1.4, 0, 1.0], [0.4, 1.4, 2.2, 3]] as [number, number, number, number][]) {
        add(new THREE.BoxGeometry(x1 - x0, y1 - y0, 0.4).translate((x0 + x1) / 2, (y0 + y1) / 2, 0), Mwall, M("C", 0, 0, -2.6)); }
      const frame = new THREE.MeshStandardMaterial({ color: "#4a3422", roughness: 0.8 });
      add(new THREE.BoxGeometry(1.0, 0.05, 0.42).translate(0.9, 1.6, 0), frame, M("C", 0, 0, -2.6)); add(new THREE.BoxGeometry(0.05, 1.2, 0.42).translate(0.9, 1.6, 0), frame, M("C", 0, 0, -2.6));
      const sky = new THREE.Mesh(new THREE.PlaneGeometry(9, 6), new THREE.MeshBasicMaterial({ map: windowSkyTex(), color: new THREE.Color(1.4, 1.35, 1.25) })); sky.applyMatrix4(M("C", 0.9, 1.4, -5.5)); sky.layers.set(NOINK); G.add(sky);
      // a mesa, o banco, o papel e o lápis, a bolsa pendurada
      add(new THREE.BoxGeometry(1.4, 0.06, 0.8).translate(0, 0.74, 0), Mtable, M("C", 0, 0, -0.1));
      for (const [x, z] of [[-0.62, -0.32], [0.62, -0.32], [-0.62, 0.32], [0.62, 0.32]]) add(new THREE.BoxGeometry(0.06, 0.71, 0.06).translate(0, 0.355, 0), Mtable, M("C", x, 0, -0.1 + z));
      add(new THREE.BoxGeometry(0.42, 0.06, 0.34).translate(0, 0.45, 0), Mwood, M("C", 0, 0, 0.6)); for (const [x, z] of [[-0.17, -0.13], [0.17, -0.13], [-0.17, 0.13], [0.17, 0.13]]) add(new THREE.BoxGeometry(0.04, 0.42, 0.04).translate(0, 0.21, 0), Mwood, M("C", x, 0, 0.6 + z));
      const paper = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.3).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: sketchTex(), roughness: 0.9 })); paper.applyMatrix4(M("C", PAPER4[0], PAPER4[1] + 0.002, PAPER4[2], 0.12)); paper.receiveShadow = true; G.add(paper);
      add(new THREE.CylinderGeometry(0.005, 0.005, 0.16, 6).rotateZ(Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#c9a040" }), M("C", 0.28, 0.775, 0.02, 0.5));
      add(new THREE.BoxGeometry(0.34, 0.26, 0.1), new THREE.MeshStandardMaterial({ color: "#6a3e1e", roughness: 0.55 }), M("C", -2.5, 1.45, -1.2, Math.PI / 2));
      add(new THREE.CylinderGeometry(0.05, 0.05, 0.14, 12).translate(0, 0.07, 0), new THREE.MeshStandardMaterial({ color: "#e8e0cc", roughness: 0.6 }), M("C", -0.5, 0.77, -0.3));
      // a luz da tarde pela janela (com sombra) + preenchimento azul fraco
      this.winSpot.position.set(...C([1.6, 3.6, -6.0])); this.winSpot.target.position.set(...C([0.0, 0.6, 0.2])); this.winSpot.castShadow = true; this.winSpot.shadow.mapSize.set(1024, 1024); this.winSpot.shadow.bias = -0.0006;
      this.intFill.position.set(...C([-1.0, 2.2, 1.6]));
      G.add(this.winSpot, this.winSpot.target, this.intFill);
      // a sombra de quem passa lá fora, no chão perto da janela (entra junto com a silhueta)
      this.passerShadow = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 1.4).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: "#000000", transparent: true, opacity: 0.0, depthWrite: false })); this.passerShadow.layers.set(NOINK); G.add(this.passerShadow);
    }

    // ================= D: o cemitério e o túmulo =================
    {
      const G = this.G.D, add = adder(G);
      const Mwall = pbr("stone_wall", 1.5, { color: new THREE.Color(0.95, 0.82, 0.66) });
      const Mtufa = pbr("rock_face_03", 0.8, { color: new THREE.Color(1.08, 0.94, 0.76) });
      const Mgrave = pbr("castle_wall_slates", 0.6, { color: new THREE.Color(0.85, 0.82, 0.78) });
      add(new THREE.PlaneGeometry(120, 120).rotateX(-Math.PI / 2), pbr("aerial_grass_rock", 10, { color: new THREE.Color(0.95, 0.84, 0.6) }), M("D", 0, -0.005, 0), false);
      // o muro do cemitério e as outras sepulturas (lápides e cruzes simples)
      for (let x = -12; x < 12; x += 3.1) add(new THREE.BoxGeometry(3.1, 1.4, 0.45).translate(0, 0.7, 0), Mwall, M("D", x, 0, -7));
      for (const s of [-1, 1]) for (let z = -7; z < 6; z += 3.1) add(new THREE.BoxGeometry(0.45, 1.4, 3.1).translate(0, 0.7, 0), Mwall, M("D", s * 12, 0, z + 1.5));
      for (let i = 0; i < 22; i++) { const x = (r() < 0.5 ? -1 : 1) * (2.2 + r() * 8), z = -5.5 + r() * 9; if (r() < 0.5) add(new THREE.BoxGeometry(0.5, 0.75 + r() * 0.3, 0.12).translate(0, 0.4, 0), Mgrave, M("D", x, 0, z, (r() - 0.5) * 0.2));
        else { add(new THREE.BoxGeometry(0.09, 0.9, 0.09).translate(0, 0.45, 0), Mgrave, M("D", x, 0, z)); add(new THREE.BoxGeometry(0.42, 0.09, 0.09).translate(0, 0.66, 0), Mgrave, M("D", x, 0, z)); }
        add(new THREE.BoxGeometry(0.6, 0.12, 1.4).translate(0, 0.06, 0.75), Mgrave, M("D", x, 0, z)); }
      // o túmulo no estilo do palácio: base, corpo com arcada, duas torrinhas de topo bulboso, relevo orgânico
      add(new THREE.BoxGeometry(1.9, 0.4, 1.3).translate(0, 0.2, 0), Mgrave, M("D", 0, 0, 0));
      add(new THREE.BoxGeometry(1.5, 1.0, 0.95).translate(0, 0.9, -0.05), Mtufa, M("D", 0, 0, 0));
      for (let k = 0; k < 4; k++) { const x = -0.6 + 0.4 * k; add(lumpyColumn(700 + k, 0.06, 0.62, 0.8, 0.18).translate(x, 0.4, 0.47), Mtufa, M("D", 0, 0, 0)); if (k < 3) add(new THREE.TorusGeometry(0.2, 0.05, 6, 14, Math.PI).translate(x + 0.2, 1.02, 0.47), Mtufa, M("D", 0, 0, 0)); }
      for (const x of [-0.82, 0.82]) { add(lumpyColumn(720 + x, 0.13, 1.5, 0.85, 0.15).translate(x, 0.4, 0.42), Mtufa, M("D", 0, 0, 0)); add(new THREE.SphereGeometry(0.17, 14, 10).scale(1, 1.25, 1).translate(x, 2.05, 0.42), Mtufa, M("D", 0, 0, 0)); }
      add(facadeGeo(33, 1.5, 0.5, 0.06).translate(0, 0.9, 0.43), Mtufa, M("D", 0, 0, 0));
      add(new THREE.BoxGeometry(1.6, 0.06, 1.05).translate(0, 1.42, -0.05), Mtufa, M("D", 0, 0, 0));
      this.last12 = add(rockGeo(3999, 0.12, [1.2, 0.8, 1.0], 0.3, 2), pbr("rock_face_03", 0.7, { color: new THREE.Color(1.3, 1.15, 0.92) }), new THREE.Matrix4()); this.last12.layers.set(NOINK);
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(M("D", x, 0, z, r() * 6.28, [sc, sc * (0.9 + r() * 0.2), sc]));
      for (const [x, z] of [[-4, -9], [3, -9.5], [8, -10], [-9, -9], [-13, -3], [13, -4], [0, -12]]) put("fir_tree_01", x, z, 0.34 + r() * 0.08);
      for (let i = 0; i < 80; i++) put("grass_medium_02", (r() - 0.5) * 20, -6 + r() * 12, 0.5 + r() * 0.4);
      impostors(G, place, new THREE.Color(0.75, 0.78, 0.66));
    }
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, shot = shotAt(t), sc = shot.scene, set = shot.set;
    const c = cam30(t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.near = 0.02; cam.far = 3000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    for (const k of Object.keys(this.G) as SetId[]) this.G[k].visible = k === set;

    // ---- luz ----
    const L = lightAt30(t), As = ASSETS!;
    const dir = V(...L.dir).normalize();
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    this.sun.position.copy(focus).addScaledVector(dir, 80); this.sun.target.position.copy(focus);
    const wide = sc === 3 || sc === 11 || (sc === 10 && t > 39.1 && t < 42.7);
    const s = this.sun.shadow.camera, Rr = wide ? 22 : 9; s.left = -Rr; s.right = Rr; s.top = Rr; s.bottom = -Rr; s.near = 1; s.far = 200; s.updateProjectionMatrix();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI;
    const env = L.hdr === "dusk" ? As.dusk : L.hdr === "day" ? As.day : As.night;
    scene.background = L.bgI > 0 ? env : new THREE.Color("#000000"); scene.backgroundIntensity = L.bgI; scene.environment = env; scene.environmentIntensity = L.envI;
    scene.fog = L.fog ? new THREE.Fog(L.fog[0], L.fog[1], L.fog[2]) : null;
    CHAR.uCharTint.value.set(...L.char); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);
    this.sunDisc.visible = L.disc && set === "A";
    if (this.sunDisc.visible) { this.sunDisc.position.copy(cam.position).addScaledVector(V(...L.dir).normalize(), 1500); this.sunDisc.quaternion.copy(cam.quaternion); }

    // ---- A ----
    this.stone.visible = false; this.basket.visible = false; this.barrow.visible = false;
    if (set === "A") {
      if (sc === 1 || sc === 5) { const st = stone1(t1Of(t)); this.stone.visible = true; this.stone.position.set(...A(st.p)); this.stone.rotation.set(0.15, SETS.A.yaw + st.ry + (sc === 5 ? 0.15 * (t - 12.6) : 0), 0.1); }
      if (sc === 6 && t < 21.95) { const p = postman6a(t), k = smooth((t - 21.35) / 0.45), sp = lerp3([p[0] + 0.05, 1.0, p[2] + 0.3], [p[0] + 0.33, 0.78, p[2] + 0.12], k);
        this.stone.visible = k < 0.97; this.stone.position.set(...A(sp)); this.stone.rotation.set(0.2, t, 0.1); this.stone.scale.setScalar(1 - 0.5 * k); } else this.stone.scale.setScalar(1);
      if (sc === 6 && t >= 21.95 && t < 23.3) { this.basket.visible = true; const p = postman6b(t); placeAt(this.basket, "A", [p[0], 0.82 + 0.02 * Math.abs(Math.sin(t * 4.4)), p[2] + 0.16]); this.basket.scale.setScalar(1); }
      if (sc === 6 && t >= 23.3) { this.barrow.visible = true; const p = postman6c(t); placeAt(this.barrow, "A", [p[0], 0, p[2] + 0.42], Math.PI * 0); this.barrow.children.forEach((ch) => { if ((ch as THREE.Mesh).geometry?.type === "TorusGeometry" && ch.position.z === 0) ch.rotation.x = 0; }); }
      if (sc === 8) { this.basket.visible = true; const p = postman8(t); placeAt(this.basket, "A", [p[0], 1.2 + 0.02 * Math.abs(Math.sin(t * 3.3)), p[2] - 0.6]); this.basket.scale.setScalar(1.45); }
    }
    // ---- B ----
    if (set === "B") {
      const pa = palaceAt(t);
      this.ghost.visible = pa.ghost;
      this.pal.forEach((g, k) => { const v = pa.ghost ? 0 : [pa.g0, pa.g1, pa.g2][k]; g.visible = v > 0.002; g.scale.y = Math.max(0.002, v); });
      this.wall9.visible = sc >= 9; this.piles.visible = sc === 7 || sc === 9 || sc === 10; this.fence.visible = sc === 7;
      this.lampG.visible = sc === 9; this.lampL.intensity = 0;
      if (sc === 9) { const fl = 1 + 0.05 * Math.sin(t * 23) + 0.04 * Math.sin(t * 37 + 1.3); this.lampL.intensity = 5 * fl; this.lampFlame.color.setRGB(6 * fl, 3.4 * fl, 1.2 * fl); }
      const { n } = lay9(t); this.wallLaid.forEach((m, i) => (m.visible = i < Math.min(8, n)));
      this.hand9.visible = sc === 9; if (sc === 9) { this.hand9.position.set(...B(handStone9(t))); this.hand9.rotation.set(0, t * 0.2, 0); }
      this.carry7.visible = sc === 7; if (sc === 7) { const p = postman7(t); this.carry7.position.set(...B([p[0], 0.85, p[2] + 0.25])); }
      // cartões-postais
      this.cards.forEach((m, i) => { const ca = sc === 10 ? cardAt(i, t) : null; m.visible = !!ca; if (!ca) return; m.position.set(...B(ca.p)); m.rotation.set(0.3, SETS.B.yaw + ca.ry, ca.rz); const grow = 1 + 3 * clamp01((t - 37.6 - i * 0.22) / 2.4); m.scale.setScalar(Math.max(0.001, ca.s) * grow); });
      // o portal
      this.blocks.forEach((b, i) => { const k = sc === 10 ? (t < 42.7 ? 0 : archBlockAt(i, t)) : sc === 11 ? 1 : -1; b.visible = k >= 0 && (sc === 11 || t >= 42.7);
        if (!b.visible) return; const home = this.blockHome[i], from = this.blockFrom[i], e = smooth(k), p = lerp3(from, home, e);
        b.position.set(...B([p[0], p[1] + 0.9 * Math.sin(Math.PI * e), p[2]])); b.rotation.set(0, SETS.B.yaw + (1 - e) * 2.2 * (i % 2 ? 1 : -1), (b.userData.rz ? b.userData.rz - Math.PI / 2 : 0) * e); });
      // a bolsa
      this.bag.visible = sc === 10 && t < 39.1; if (this.bag.visible) { placeAt(this.bag, "B", BAG10, -0.2); this.bagFlap.rotation.x = -1.9 * smooth((t - 36.4) / 0.4); }
    }
    // ---- C ----
    this.winSpot.intensity = set === "C" ? 140 : 0; this.intFill.intensity = set === "C" ? 1.2 : 0;
    if (set === "C") { const px = (t - 11.0) / 1.3; this.passerShadow.visible = px > 0 && px < 1; if (this.passerShadow.visible) { (this.passerShadow.material as THREE.MeshBasicMaterial).opacity = 0.35 * Math.sin(Math.PI * px); this.passerShadow.position.set(...C([0.9 - 0.6 + 1.2 * px, 0.01, 0.2])); this.passerShadow.rotation.set(0, 0, 0); } }
    // ---- D ----
    if (set === "D") { const p = lastStone12(t); this.last12.position.set(...D30(p)); this.last12.rotation.set(0, lastStoneAt(t) * 1.4, 0); }
    void OLD12; void N; void lerp;

    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(L.stage, camInfo);
    const st: Stage = { places: [], fx: [] };
    ep30(camInfo, t, st);
    if (sc === 1) {
      for (const m of this.motes) { const q = A([m.p.x + 0.05 * Math.sin(t * 0.7 + m.ph), m.p.y + 0.04 * Math.sin(t * 0.9 + m.ph * 2), m.p.z]);
        st.fx.push({ key: "mote30", cw: 256, ch: 256, draw: (p) => fxGlow(p, "rgba(255,214,150,0.9)"), x: q[0], y: q[1], z: q[2], w: m.s * 3, h: m.s * 3, soft: true }); }
      const d = dustAt(t);
      if (d > 0 && d < 1) { const sp = stone1(t).p; for (let i = 0; i < 26; i++) { const a = i * 2.39, rr = 0.05 + 0.5 * d * (0.5 + 0.5 * Math.sin(i * 7.1)), q = A([sp[0] + Math.cos(a) * rr, sp[1] + 0.1 * Math.sin(i) + 0.35 * d * (0.3 + (i % 5) / 5), sp[2] + Math.sin(a) * rr * 0.6]);
        const sz = (0.05 + 0.05 * ((i * 13) % 7) / 7) * (1 - 0.6 * d);
        st.fx.push({ key: "dust30", cw: 256, ch: 256, draw: (p) => fxGlow(p, "rgba(255,200,110,0.95)"), x: q[0], y: q[1], z: q[2], w: sz, h: sz, soft: true }); } }
    }
    // cena 10b: brilho dourado onde cada cartão vira pedra
    if (sc === 10 && t > 39.1 && t < 42.7) for (let i = 0; i < CARD_N; i++) { const te = 40.0 + i * 0.3, d = (t - te) / 0.6; if (d < 0 || d > 1) continue; const ca = cardAt(i, te); if (!ca) continue; const q = B(ca.p), sz = 0.6 + 1.2 * d;
      st.fx.push({ key: "flash30", cw: 256, ch: 256, draw: (p) => fxGlow(p, "rgba(255,210,130,0.9)"), x: q[0], y: q[1], z: q[2] + 0.1, w: sz * (1 - d), h: sz * (1 - d), soft: true }); }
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
const D30 = (p: V3) => W("D", p);
