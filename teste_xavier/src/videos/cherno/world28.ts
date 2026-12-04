// Vídeo 28 "A piscina embaixo do reator": um mundo só, posado pelo tempo do vídeo (f28.ts). Visual realista (ESTILO §14):
// a usina modelada no Blender (public/cherno/usina28.glb: bloco da frente com a porta, salão do reator com o rombo, chaminé
// listrada com treliça, válvula e volante), materiais PBR com texturas CC0 do Poly Haven (public/cherno/ph) e HDRI da noite.
// Por dentro (paredes em placas grossas, para a câmera atravessar): a sala de apoio com o cartaz do "INSCREVA-SE" (§12), a
// escada, o patamar seco, o porão alagado com os canos e as válvulas, e a piscina embaixo do reator com as rachaduras acesas.
// Luz com fonte real: a lua, o brilho do rombo, os refletores do pátio, as lâmpadas de grade, a luz de emergência do patamar
// e as lanternas dos três (cada uma um spot que varre o escuro). Só os personagens continuam desenhados.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";
import { Batch, boxGeo, V, Kit, quad } from "./build";
import { ctex, rng } from "./paint";
import { lightAt, lookAt } from "./lights";
import { TONE, CHAR, CLOUD, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep28 } from "./cast28";
import { FPS, camAt } from "./story";
import { DOOR, ROOM, STAIR, LAND, BASE, POOL, WATER_Y, PIPE_X, PIPE_Y, VALVES, WHEEL_UP, BREACH, POSTER, threeAt, torchAim, wheelRot, drainAt, E } from "./f28";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
let ASSETS: { tex: Record<string, Tex>; env: THREE.Texture } | null = null;
const TEXS = ["concrete_wall_008", "concrete_floor_worn_001", "rusty_metal_02", "painted_concrete", "concrete_wall_004", "metal_plate", "rough_concrete", "asphalt_02", "corrugated_iron_02", "rust_coarse_01"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const gl = new GLTFLoader(), tl = new THREE.TextureLoader(), hl = new HDRLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    kitP = Promise.all([
      gl.loadAsync(staticFile("cherno/usina28.glb")),
      Promise.all(TEXS.map((n) => Promise.all([tex(`cherno/ph/${n}/${n}_diff_1k.jpg`, true), tex(`cherno/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`cherno/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hl.loadAsync(staticFile("cherno/ph/moonless_golf/moonless_golf_2k.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; }),
    ]).then(([g, ts, env]) => {
      ASSETS = { tex: Object.fromEntries(ts), env };
      const k: Kit = {}; g.scene.traverse((o) => { if (["usina", "brasa", "chamine", "valvula", "volante"].includes(o.name)) k[o.name] = o; }); return k; });
  }
  return kitP;
};

const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);

// ---------------- texturas pintadas ----------------
/** o céu noturno: degradê, estrelas e um véu alaranjado do lado do reator */
const skyTex = () => ctex("sky28", 2048, 1024, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, "#03040a"); gr.addColorStop(0.4, "#0a0f1e"); gr.addColorStop(0.49, "#1c1e2c"); gr.addColorStop(0.53, "#0a0b10"); gr.addColorStop(1, "#050506");
  g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < 900; i++) { const y = r() * 480, a = 0.2 + r() * 0.6; g.fillStyle = `rgba(230,236,255,${a * (1 - y / 520)})`; const s = r() < 0.05 ? 3 : r() < 0.3 ? 2 : 1; g.fillRect(r() * 2048, y, s, s); }
  const q = g.createRadialGradient(1024, 470, 0, 1024, 470, 520); q.addColorStop(0, "rgba(160,70,30,0.45)"); q.addColorStop(1, "rgba(160,70,30,0)"); g.fillStyle = q; g.fillRect(400, 100, 1300, 520);
});
/** fumaça: bolha macia (alfa), cinza-alaranjada embaixo */
const smokeTex = () => ctex("smoke28", 256, 256, (g, r) => {
  for (let i = 0; i < 26; i++) { const x = 70 + r() * 116, y = 70 + r() * 116, rr = 30 + r() * 60; const q = g.createRadialGradient(x, y, 0, x, y, rr); q.addColorStop(0, `rgba(200,190,180,${0.18 + r() * 0.12})`); q.addColorStop(1, "rgba(200,190,180,0)"); g.fillStyle = q; g.fillRect(0, 0, 256, 256); }
});
/** o cartaz de segurança na parede da sala, no estilo da época, com o "INSCREVA-SE" (§12) */
const posterTex = () => ctex("poster28", 600, 840, (g, r) => {
  g.fillStyle = "#e9e1cc"; g.fillRect(0, 0, 600, 840);
  g.fillStyle = "#b8231c"; g.fillRect(0, 0, 600, 250); g.fillStyle = "#e9e1cc"; g.font = "900 92px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("INSCREVA-SE", 300, 130);
  // o sino
  const bx = 300, by = 470; g.fillStyle = "#1f1b18"; g.beginPath(); g.moveTo(bx - 120, by + 110); g.quadraticCurveTo(bx - 96, by + 60, bx - 92, by - 30); g.arc(bx, by - 30, 92, Math.PI, 0); g.quadraticCurveTo(bx + 96, by + 60, bx + 120, by + 110); g.closePath(); g.fill(); g.beginPath(); g.arc(bx, by + 140, 30, 0, 7); g.fill();
  g.strokeStyle = "#b8231c"; g.lineWidth = 16; for (const s of [-1, 1]) { g.beginPath(); g.arc(bx, by, 170, s > 0 ? -0.5 : Math.PI - 0.4, s > 0 ? 0.4 : Math.PI + 0.5); g.stroke(); }
  g.fillStyle = "#1f1b18"; g.font = "700 46px Poppins, sans-serif"; g.fillText("PRA NÃO PERDER", 300, 720); g.fillText("A PRÓXIMA", 300, 778);
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "60,40,20" : "255,250,230"},${0.04 + r() * 0.1})`; g.fillRect(r() * 600, r() * 840, 2 + r() * 4, 2 + r() * 4); }
  for (let i = 0; i < 8; i++) { const x = r() * 600, q = g.createLinearGradient(0, 0, 0, 840); q.addColorStop(0, "rgba(90,60,30,0)"); q.addColorStop(1, "rgba(90,60,30,0.35)"); g.fillStyle = q; g.fillRect(x, 0, 8 + r() * 20, 840); }
});
/** placa estêncil de aviso de radiação na parede do porão */
const radTex = () => ctex("rad28", 256, 256, (g) => {
  g.fillStyle = "#d9b21c"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#151310"; g.beginPath(); g.arc(128, 128, 20, 0, 7); g.fill();
  for (let k = 0; k < 3; k++) { const a = -Math.PI / 2 + k * (2 * Math.PI / 3); g.beginPath(); g.moveTo(128, 128); g.arc(128, 128, 100, a - 0.52, a + 0.52); g.closePath(); g.fill(); }
  g.fillStyle = "#d9b21c"; g.beginPath(); g.arc(128, 128, 32, 0, 7); g.fill(); g.fillStyle = "#151310"; g.beginPath(); g.arc(128, 128, 20, 0, 7); g.fill();
});
/** ondinhas da água (mapa de normais em azul-violeta), repetido e rolado pelo tempo */
const rippleNor = () => { const t = ctex("ripple28", 512, 512, (g, r) => {
  const im = g.createImageData(512, 512), waves: [number, number, number, number][] = [];
  for (let i = 0; i < 14; i++) waves.push([(r() - 0.5) * 0.25, (r() - 0.5) * 0.25, r() * 6.28, 0.3 + r() * 0.7]);
  for (let y = 0; y < 512; y++) for (let x = 0; x < 512; x++) {
    let nx = 0, ny = 0; for (const [kx, ky, ph, a] of waves) { const k = Math.round(kx * 40) * 2 * Math.PI / 512, l = Math.round(ky * 40) * 2 * Math.PI / 512, c = Math.cos(k * x + l * y + ph) * a; nx += k * c * 60; ny += l * c * 60; }
    const i = (y * 512 + x) * 4; im.data[i] = 128 + 127 * Math.tanh(nx); im.data[i + 1] = 128 + 127 * Math.tanh(ny); im.data[i + 2] = 255; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); }); t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private sky!: THREE.Mesh;
  private smoke: { s: THREE.Sprite; p0: THREE.Vector3; ph: number; sc: number }[] = [];
  private glowL: THREE.PointLight[] = [];
  private inside = false;
  private torches: { L: THREE.SpotLight; lens: THREE.Mesh; body: THREE.Mesh }[] = [];
  private wheels: THREE.Object3D[] = [];
  private water!: THREE.Mesh; private waterMat!: THREE.MeshPhysicalMaterial; private ripple!: THREE.Texture;
  private cracks!: THREE.MeshBasicMaterial; private crackL: THREE.PointLight[] = [];
  private emerg!: THREE.PointLight; private emergMat!: THREE.MeshBasicMaterial;
  private kit: Kit;

  constructor(kit: Kit) {
    this.kit = kit;
    const R = this.root;
    this.hemi = new THREE.HemisphereLight("#7d8fc4", "#1a1c14", 0.25);
    this.sun = new THREE.DirectionalLight("#b9c8ff", 0.5); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);
    const A = ASSETS!, M: Record<string, THREE.Material> = {};
    const pbr = (key: string, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ map: A.tex[key].map, normalMap: A.tex[key].nor, roughnessMap: A.tex[key].rough, roughness: 1, ...ex });
    M.yard = pbr("asphalt_02", { color: new THREE.Color(0.62, 0.62, 0.62) });
    M.conc = pbr("concrete_wall_008", { color: new THREE.Color(0.78, 0.78, 0.76) });
    M.conc2 = pbr("concrete_wall_004", { color: new THREE.Color(0.62, 0.62, 0.6) });
    M.rough = pbr("rough_concrete", { color: new THREE.Color(0.55, 0.55, 0.52) });
    M.floor = pbr("concrete_floor_worn_001", { color: new THREE.Color(0.7, 0.7, 0.68) });
    M.paintG = pbr("concrete_wall_004", { map: null, color: new THREE.Color(0.045, 0.07, 0.04), roughness: 0.55, envMapIntensity: 0.2 });   // tinta a óleo verde (só o relevo do reboco)   // a meia parede verde das salas da época
    M.paintW = pbr("concrete_wall_004", { color: new THREE.Color(0.5, 0.48, 0.41) });
    M.locker = pbr("metal_plate", { metalness: 0.55, color: new THREE.Color(0.26, 0.33, 0.3) });
    M.dark = new THREE.MeshStandardMaterial({ color: "#121212", roughness: 0.6 });
    M.dosi = pbr("metal_plate", { metalness: 0.3, color: new THREE.Color(0.42, 0.44, 0.33) });
    M.dial = new THREE.MeshStandardMaterial({ color: "#e8e4d6", roughness: 0.4 });
    M.paper = new THREE.MeshStandardMaterial({ color: "#d8d2c0", roughness: 0.95 });
    M.wood = pbr("rough_concrete", { color: new THREE.Color(0.36, 0.22, 0.12) });
    M.ledG = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.3, 1.6, 0.4) });
    M.ledR = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.8, 0.2, 0.1) });
    M.ledA = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.8, 1.0, 0.2) });
    M.tube = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.55, 1.35) });
    M.wet = pbr("concrete_wall_008", { color: new THREE.Color(0.32, 0.33, 0.31), roughness: 0.5 });   // o porão úmido
    M.pipe = pbr("rusty_metal_02", { metalness: 0.25, color: new THREE.Color(0.55, 0.5, 0.47) });
    M.metal = pbr("metal_plate", { metalness: 0.85, color: new THREE.Color(0.7, 0.7, 0.72) });
    M.rust = pbr("rust_coarse_01", { metalness: 0.3 });
    M.iron = pbr("corrugated_iron_02", { metalness: 0.6, color: new THREE.Color(0.6, 0.6, 0.6) });
    M.red = pbr("rough_concrete", { color: new THREE.Color(0.75, 0.12, 0.08) });
    M.white = pbr("rough_concrete", { color: new THREE.Color(0.95, 0.95, 0.92) });
    M.glass = new THREE.MeshStandardMaterial({ color: "#0a0c10", roughness: 0.15, metalness: 0.2, envMap: A.env, envMapIntensity: 0.8 });
    M.glow = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 0.62, 0.12) });
    M.poster = new THREE.MeshStandardMaterial({ map: posterTex(), roughness: 0.85 });
    M.rad = new THREE.MeshStandardMaterial({ map: radTex(), roughness: 0.6 });
    M.wheel = new THREE.MeshStandardMaterial({ color: "#7a1810", roughness: 0.55, metalness: 0.3 });

    // ---- a usina do Blender: troca os materiais pelos PBR ----
    const MAP: Record<string, THREE.Material> = { concreto: M.conc, concreto2: M.conc2, janela: M.glass, metal: M.metal, ferrugem: M.rust, vermelho: M.red, branco: M.white, brilho: M.glow, entulho: M.rough, volante: M.wheel };
    const dress = (src: THREE.Object3D) => { const o = src.clone(true); o.traverse((m) => { const me = m as THREE.Mesh; if (!me.isMesh) return;
      const mats = (Array.isArray(me.material) ? me.material : [me.material]).map((mm) => MAP[mm.name] ?? M.conc);
      me.material = mats.length === 1 ? mats[0] : mats; me.castShadow = true; me.receiveShadow = true; }); return o; };
    for (const k of ["usina", "brasa", "chamine"]) R.add(dress(this.kit[k]));

    const b = new Batch();
    const slab = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: THREE.Material, tile = 2) => b.add(boxGeo(V(x0, y0, z0), V(x1, y1, z1), tile), m);
    // ---- o pátio (exterior): asfalto, meio-fio, postes com refletores, cerca, entulho ----
    // v2: o asfalto não passa por baixo do bloco da frente (cobria o poço da escada, visto de cima)
    b.add(quad(V(-260, -0.02, 160), V(260, -0.02, 160), V(260, -0.02, 0), V(-260, -0.02, 0), 520 / 4, 160 / 4), M.yard);
    b.add(quad(V(-260, -0.02, 0), V(-40, -0.02, 0), V(-40, -0.02, -260), V(-260, -0.02, -260), 220 / 4, 260 / 4), M.yard);
    b.add(quad(V(40, -0.02, 0), V(260, -0.02, 0), V(260, -0.02, -260), V(40, -0.02, -260), 220 / 4, 260 / 4), M.yard);
    b.add(quad(V(-40, -0.02, -24), V(40, -0.02, -24), V(40, -0.02, -260), V(-40, -0.02, -260), 80 / 4, 236 / 4), M.yard);
    slab(-40, -0.02, 0, 40, 0.18, 1.6, M.floor, 2);                     // a calçada junto à fachada
    const r = rng(2828);
    for (let i = 0; i < 70; i++) { const x = (r() - 0.5) * 110, z = 8 + r() * 60; if (Math.abs(x) < 6 && z < 30) continue; const d = 0.2 + r() * 0.8;
      b.add(new THREE.BoxGeometry(d * 2, d * 0.7, d * 1.4).rotateY(r() * 3).rotateX((r() - 0.5) * 0.6), r() < 0.7 ? M.rough : M.rust, at(x, d * 0.25, z)); }
    for (const [x, z] of [[-14, 18], [14, 18], [-30, 36], [30, 36]] as [number, number][]) {
      b.add(new THREE.CylinderGeometry(0.15, 0.22, 14, 10), M.metal, at(x, 7, z));
      b.add(boxGeo(V(-0.6, 0, -0.3), V(0.6, 0.6, 0.3), 0.5), M.metal, at(x, 14, z));
      const L = new THREE.SpotLight("#cfe0ff", 260, 70, 0.6, 0.6, 1.3); L.position.set(x, 14, z - 0.4); L.target.position.set(x * 0.3, 0, z - 22); R.add(L, L.target);
      const lm = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.4), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 3.2, 3.6), side: THREE.DoubleSide })); lm.position.set(x, 13.95, z); lm.rotation.x = Math.PI / 2; lm.layers.set(NOINK); R.add(lm); }
    for (let x = -60; x <= 60; x += 3) { b.add(new THREE.CylinderGeometry(0.04, 0.04, 2.2, 6), M.metal, at(x, 1.1, 64)); }
    b.add(boxGeo(V(-60, 0.4, 63.98), V(60, 2.1, 64.02), 2), M.iron);
    // ---- a sala de apoio (placas grossas; a câmera atravessa a porta) ----
    const { x0, x1, z0, z1, h } = ROOM, T = 0.3;
    slab(x0, -0.3, z0, x1, 0, z1, M.floor, 2);                                                      // piso (com o vão da escada)
    slab(x0 - T, 0, z0, x0, h, z1, M.paintW, 2); slab(x1, 0, z0, x1 + T, h, z1, M.paintW, 2);      // laterais
    slab(x0, 0, z0 - T, STAIR.x0, h, z0, M.paintW, 2); slab(STAIR.x1, 0, z0 - T, x1, h, z0, M.paintW, 2); slab(STAIR.x0, 2.4, z0 - T, STAIR.x1, h, z0, M.paintW, 2);   // o fundo, com a boca da escada
    slab(x0 - T, h, z0 - T, x1 + T, h + 0.3, z1, M.conc2, 2);                                       // teto
    // a meia parede verde (barrado) por dentro
    slab(x0, 0, z0, x0 + 0.02, 1.4, z1, M.paintG, 2); slab(x1 - 0.02, 0, z0, x1, 1.4, z1, M.paintG, 2); slab(x0, 0, z0, STAIR.x0, 1.4, z0 + 0.02, M.paintG, 2); slab(STAIR.x1, 0, z0, x1, 1.4, z0 + 0.02, M.paintG, 2);
    // a frente por dentro (a porta): duas placas ao lado do vão e a verga
    slab(x0, 0, z1, DOOR.x0, h, -0.06, M.paintW, 2); slab(DOOR.x1, 0, z1, x1, h, -0.06, M.paintW, 2); slab(DOOR.x0, DOOR.y1, z1, DOOR.x1, h, -0.06, M.paintW, 2);
    // a porta de chapa, aberta para dentro
    b.add(boxGeo(V(0, 0, -0.03), V(1.2, 2.6, 0.03), 1), M.iron, new THREE.Matrix4().makeRotationY(-1.9).setPosition(DOOR.x0 + 0.05, 0, -0.4));
    // armário de chapa, bancada, capacetes no gancho
    // v2 (pente fino: sala crua): fileira de armários de chapa com frestas e grelhas, mesa com o dosímetro, o telefone e papéis,
    // cadeira, o painel de controle com mostradores e lâmpadas, canos e calha de cabos no teto, calhas de lâmpada tubular, rodapé
    for (let i = 0; i < 6; i++) { const z0 = -9.6 + i * 0.56;
      slab(-4.98, 0.08, z0 + 0.01, -4.42, 1.95, z0 + 0.54, M.locker, 1);
      for (let k = 0; k < 4; k++) slab(-4.43, 1.55 + k * 0.06, z0 + 0.12, -4.415, 1.58 + k * 0.06, z0 + 0.42, M.dark, 1);
      slab(-4.43, 1.0, z0 + 0.44, -4.40, 1.12, z0 + 0.47, M.metal, 1); }
    slab(-4.98, 1.95, -9.6, -4.42, 2.0, -6.22, M.locker, 1);
    slab(2.8, 0.74, -3.4, 4.9, 0.8, -1.4, M.wood, 1); for (const [x, z] of [[2.9, -3.3], [4.8, -3.3], [2.9, -1.5], [4.8, -1.5]] as [number, number][]) slab(x - 0.03, 0, z - 0.03, x + 0.03, 0.74, z + 0.03, M.metal, 1);
    slab(3.2, 0.8, -2.9, 3.6, 1.0, -2.6, M.dosi, 1);                                                   // o dosímetro (caixa)
    b.add(new THREE.CylinderGeometry(0.07, 0.07, 0.01, 20), M.dial, at(3.4, 1.005, -2.75)); b.add(new THREE.CylinderGeometry(0.012, 0.012, 0.35, 6).rotateZ(1.4), M.dark, at(3.75, 0.9, -2.75));
    slab(4.1, 0.8, -2.2, 4.35, 0.88, -1.95, M.red, 1);                                                  // o telefone
    for (let i = 0; i < 4; i++) b.add(new THREE.PlaneGeometry(0.22, 0.3).rotateX(-Math.PI / 2).rotateY(0.3 * i - 0.4), M.paper, at(3.0 + i * 0.18, 0.805 + i * 0.002, -1.9 - (i % 2) * 0.2));
    slab(3.3, 0.44, -1.2, 3.75, 0.48, -0.8, M.wood, 1); slab(3.3, 0.48, -0.84, 3.75, 0.95, -0.8, M.wood, 1); for (const [x, z] of [[3.33, -1.17], [3.72, -1.17], [3.33, -0.83], [3.72, -0.83]] as [number, number][]) slab(x - 0.02, 0, z - 0.02, x + 0.02, 0.44, z + 0.02, M.metal, 1);
    slab(4.55, 0.6, -9.4, 4.98, 2.3, -5.8, M.locker, 1); slab(4.3, 0.6, -9.4, 4.98, 1.0, -5.8, M.locker, 1);   // o painel
    for (let i = 0; i < 5; i++) for (let k = 0; k < 2; k++) { const z = -9.0 + i * 0.7, y = 1.55 + k * 0.45;
      b.add(new THREE.CylinderGeometry(0.11, 0.11, 0.02, 20).rotateZ(Math.PI / 2), M.dial, at(4.54, y, z));
      b.add(new THREE.BoxGeometry(0.01, 0.1, 0.008).rotateX(0.5 * (i - k)), M.dark, at(4.528, y + 0.03, z)); }
    for (let i = 0; i < 12; i++) b.add(new THREE.SphereGeometry(0.025, 8, 6), [M.ledG, M.ledR, M.ledA][i % 3 === 1 && i > 5 ? 1 : i % 3 === 2 ? 2 : 0], at(4.3, 1.0, -9.2 + i * 0.29));
    for (const x of [-3.9, -3.5]) b.add(new THREE.CylinderGeometry(0.07, 0.07, 9.6, 10).rotateX(Math.PI / 2), M.pipe, at(x, h - 0.25, -5.2));
    slab(2.0, h - 0.18, -9.9, 2.4, h - 0.14, -0.4, M.metal, 1);                                           // a calha de cabos
    for (const z of [-2.6, -7.0]) { slab(-1.6, h - 0.1, z - 0.7, -0.6, h - 0.02, z + 0.7, M.metal, 1); b.add(new THREE.CylinderGeometry(0.025, 0.025, 1.3, 8).rotateX(Math.PI / 2), M.tube, at(-1.1, h - 0.12, z)); }
    slab(x0, 0, z0, x0 + 0.04, 0.12, z1, M.dark, 1); slab(x1 - 0.04, 0, z0, x1, 0.12, z1, M.dark, 1);
    for (let i = 0; i < 5; i++) b.add(new THREE.SphereGeometry(0.16, 12, 8, 0, 6.29, 0, 1.6), M.white, at(4.92 - 0.2, 1.7, -4.4 - i * 0.45));
    // o cartaz do "INSCREVA-SE"
    b.add(quad(V(0, -0.6, 0.42), V(0, -0.6, -0.42), V(0, 0.6, -0.42), V(0, 0.6, 0.42)), M.poster, at(POSTER[0] + 0.03, POSTER[1], POSTER[2]));
    // ---- a escada (degraus de 0,25 m), o poço com paredes e teto que descem junto ----
    { const n = 18, dz = (STAIR.z0 - STAIR.z1) / n, dy = -STAIR.y1 / n;
      for (let i = 0; i < n; i++) slab(STAIR.x0, -dy * (i + 1) - 0.25, STAIR.z0 - dz * (i + 1), STAIR.x1, -dy * i, STAIR.z0 - dz * i, M.floor, 1);
      for (let i = 0; i < n; i++) { const zA = STAIR.z0 - dz * i, zB = zA - dz, yb = -dy * (i + 1) - 0.4;
        slab(STAIR.x0 - T, yb, zB, STAIR.x0, yb + 3.4, zA, M.conc2, 2); slab(STAIR.x1, yb, zB, STAIR.x1 + T, yb + 3.4, zA, M.conc2, 2);
        slab(STAIR.x0 - T, yb + 3.2, zB, STAIR.x1 + T, yb + 3.5, zA, M.conc2, 2); }
      // o corrimão
      const ln = Math.hypot(STAIR.z0 - STAIR.z1, STAIR.y1), ang = Math.atan2(-STAIR.y1, STAIR.z0 - STAIR.z1);
      b.add(new THREE.CylinderGeometry(0.03, 0.03, ln, 8).rotateX(Math.PI / 2 - ang), M.pipe, at(STAIR.x1 - 0.12, 0.9 + STAIR.y1 / 2, (STAIR.z0 + STAIR.z1) / 2)); }
    // ---- o patamar seco e os degraus para dentro da água ----
    slab(LAND.x0, LAND.y - 0.4, LAND.z0, LAND.x1, LAND.y, LAND.z1, M.floor, 2);
    for (let i = 0; i < 6; i++) { const yy = LAND.y - 0.33 * (i + 1); slab(1.4, yy - 0.3, LAND.z0 - 0.3 * (i + 1), 4.2, yy, LAND.z0 - 0.3 * i, M.floor, 1); }
    // grade do patamar (guarda-corpo)
    for (let x = LAND.x0; x <= 1.3; x += 0.9) b.add(new THREE.CylinderGeometry(0.025, 0.025, 1.0, 6), M.pipe, at(x, LAND.y + 0.5, LAND.z0 + 0.05));
    b.add(new THREE.CylinderGeometry(0.03, 0.03, 1.3 - LAND.x0, 8).rotateZ(Math.PI / 2), M.pipe, at((LAND.x0 + 1.3) / 2, LAND.y + 1.0, LAND.z0 + 0.05));
    // ---- o porão alagado ----
    { const { x0: a0, x1: a1, z0: b0, z1: b1, floor, ceil } = BASE;
      slab(a0, floor - 0.4, b0, a1, floor, b1, M.wet, 2);
      slab(a0 - T, floor, b0, a0, ceil, b1, M.wet, 2); slab(a1, floor, b0, a1 + T, ceil, b1, M.wet, 2);
      slab(a0 - T, ceil, b0, a1 + T, ceil + 0.4, b1 + 0.3, M.wet, 2);
      // a parede de trás do porão (a do patamar), com o vão da escada
      slab(a0, floor, b1, STAIR.x0 - T, LAND.y + 3.6, b1 + T, M.wet, 2); slab(STAIR.x1 + T, floor, b1, a1, LAND.y + 3.6, b1 + T, M.wet, 2);
      // a parede da piscina, com a abertura larga
      slab(a0, floor, b0 - T, POOL.gap[0], ceil, b0, M.wet, 2); slab(POOL.gap[1], floor, b0 - T, a1, ceil, b0, M.wet, 2); slab(POOL.gap[0], -3.6, b0 - T, POOL.gap[1], ceil, b0, M.wet, 2);
      // pilares
      for (const x of [-5.6, 5.6]) for (const z of [-19.0, -31.2]) slab(x - 0.35, floor, z - 0.35, x + 0.35, ceil, z + 0.35, M.wet, 1);
      // a placa de radiação
      b.add(quad(V(0, -0.25, 0.25), V(0, -0.25, -0.25), V(0, 0.25, -0.25), V(0, 0.25, 0.25)), M.rad, new THREE.Matrix4().makeRotationY(Math.PI).setPosition(a1 - 0.02, -3.9, -22.2));
      // canos: o principal junto à parede da direita (com as válvulas), dois no teto
      b.add(new THREE.CylinderGeometry(0.16, 0.16, b1 - b0, 16).rotateX(Math.PI / 2), M.pipe, at(PIPE_X, PIPE_Y, (b0 + b1) / 2));
      for (const [x, y, rr] of [[-6.8, -2.8, 0.22], [5.6, -2.7, 0.14], [6.6, -3.4, 0.1]] as [number, number, number][]) b.add(new THREE.CylinderGeometry(rr, rr, b1 - b0, 14).rotateX(Math.PI / 2), M.pipe, at(x, y, (b0 + b1) / 2));
      for (let z = b0 + 1; z < b1; z += 2.5) slab(PIPE_X - 0.3, PIPE_Y - 0.75, z - 0.05, PIPE_X + 0.3, PIPE_Y - 0.18, z + 0.05, M.rust, 0.5);   // suportes
      for (let z = b0 + 1.2; z < b1; z += 3) b.add(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 16).rotateX(Math.PI / 2), M.pipe, at(PIPE_X, PIPE_Y, z));   // flanges
      // lâmpadas de grade apagadas no teto
      for (const z of [-21, -26, -31]) { b.add(new THREE.CylinderGeometry(0.03, 0.03, 0.3, 8), M.pipe, at(0, ceil - 0.15, z)); b.add(new THREE.CylinderGeometry(0.06, 0.22, 0.14, 14, 1, true), M.pipe, at(0, ceil - 0.36, z)); } }   // v2: luminárias apagadas com cúpula (a esfera de vidro parecia bolha)
    // ---- a piscina embaixo do reator ----
    { const { x0: a0, x1: a1, z0: b0, z1: b1, floor, ceil } = POOL;
      slab(a0, floor - 0.4, b0, a1, floor, b1, M.wet, 3);
      slab(a0 - T, floor, b0, a0, ceil, b1, M.wet, 3); slab(a1, floor, b0, a1 + T, ceil, b1, M.wet, 3); slab(a0, floor, b0 - T, a1, ceil, b0, M.wet, 3);
      slab(a0 - T, ceil, b0 - T, a1 + T, ceil + 0.5, b1, M.wet, 3);
      for (const x of [-9, -3, 3, 9]) for (const z of [-38, -46, -54]) slab(x - 0.5, floor, z - 0.5, x + 0.5, ceil, z + 0.5, M.wet, 1);
      // as rachaduras no teto: frestas acesas por onde a brasa ilumina
      this.cracks = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 0.7, 0.14) });
      const rc = rng(31);
      for (let i = 0; i < 16; i++) { let x = (rc() - 0.5) * 22, z = -36 - rc() * 20; for (let k = 0; k < 9; k++) { const nx = x + (rc() - 0.5) * 0.9, nz = z - 0.15 - rc() * 0.5, len = Math.hypot(nx - x, nz - z), ang = Math.atan2(nx - x, nz - z);
        const m = new THREE.Mesh(new THREE.PlaneGeometry(0.02 + rc() * 0.05, len), this.cracks); m.rotation.set(Math.PI / 2, 0, -ang); m.position.set((x + nx) / 2, ceil - 0.01, (z + nz) / 2); m.layers.set(NOINK); R.add(m); x = nx; z = nz; } }
      for (const [x, z] of [[-5, -42], [6, -48], [0, -54]] as [number, number][]) { const L = new THREE.PointLight("#ff7a2a", 0, 16, 1.6); L.position.set(x, ceil - 0.6, z); R.add(L); this.crackL.push(L); } }
    b.build(R);
    // o mundo realista fica sem linha de tinta (o contorno é só do personagem)
    R.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.layers.set(NOINK); });

    // ---- as válvulas do Blender e os volantes (giram) ----
    for (const p of VALVES) {
      const vb = dress(this.kit.valvula); vb.position.set(p[0], p[1], p[2]); vb.rotation.y = Math.PI / 2; R.add(vb);
      const w = dress(this.kit.volante); w.position.set(p[0], p[1] + WHEEL_UP, p[2]); R.add(w); this.wheels.push(w); }
    // ---- a água (sobe e baixa pelo tempo; esconde as canelas de quem anda nela) ----
    this.ripple = rippleNor(); this.ripple.repeat.set(7, 7);
    this.waterMat = new THREE.MeshPhysicalMaterial({ color: "#0a0d0c", roughness: 0.1, metalness: 0.0, normalMap: this.ripple, normalScale: new THREE.Vector2(0.07, 0.07),
      envMap: A.env, envMapIntensity: 0.12, transparent: true, opacity: 0.94, depthWrite: true });
    this.water = new THREE.Mesh(new THREE.PlaneGeometry(POOL.x1 - POOL.x0, BASE.z1 - POOL.z0).rotateX(-Math.PI / 2), this.waterMat);
    this.water.position.set(0, WATER_Y, (BASE.z1 + POOL.z0) / 2); this.water.receiveShadow = true; this.water.layers.set(NOINK); this.water.renderOrder = 4; R.add(this.water);
    // ---- a fachada: algumas janelas acesas nas faixas (turno da noite) e as calhas descendo ----
    { const rw = rng(9), lit = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.15, 0.7) }), dim = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.42, 0.3) });
      for (const y of [6.5, 12.5, 18.5]) for (let x = -37; x < 37; x += 2.6) { if (Math.abs(x) < 4.2) continue; const u = rw(); if (u > 0.22) continue;
        const m = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.3), u < 0.1 ? lit : dim); m.position.set(x + 1.2, y + 0.8, 0.07); m.layers.set(NOINK); R.add(m); }
      const dp = new THREE.MeshStandardMaterial({ color: "#5a5d5c", roughness: 0.6, metalness: 0.5 });
      for (const x of [-30, -16, 8.5, 22, 34]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 26, 10), dp); m.position.set(x, 13, 0.25); m.castShadow = true; R.add(m); } }
    // ---- as lâmpadas: o brilho do rombo (vários pontos quentes), a lâmpada de grade da sala, a escada e a luz de emergência do patamar ----
    for (const [dx, dy, dz, k] of [[0, 0, 0, 1], [-8, -4, 6, 0.7], [8, -2, -6, 0.7]] as [number, number, number, number][]) { const L = new THREE.PointLight("#ff8a3a", 0, 70, 2); L.position.set(BREACH[0] + dx, BREACH[1] + dy, BREACH[2] + dz); L.userData.k = k; R.add(L); this.glowL.push(L); }
    const bulb = (x: number, y: number, z: number, col: string, I: number, d: number) => { const L = new THREE.PointLight(col, I, d, 1.6); L.position.set(x, y, z); R.add(L);
      const m = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.6, 1.8) })); m.position.set(x, y + 0.08, z); m.layers.set(NOINK); R.add(m); return L; };
    bulb(0, ROOM.h - 0.35, -4.5, "#ffd9a0", 1.2, 6);
    // v2: as calhas de lâmpada tubular acendem de verdade (luz de cima, com sombra): poça de luz no piso, cantos escuros
    for (const z of [-2.6, -7.0]) { const L = new THREE.SpotLight("#e4f0de", 8, 11, 1.15, 0.85, 1.7); L.position.set(-1.1, ROOM.h - 0.16, z); L.target.position.set(-0.6, 0, z - 0.3);
      if (z < -5) { L.castShadow = true; L.shadow.mapSize.set(1024, 1024); L.shadow.bias = -0.0008; } R.add(L, L.target); }
    // manchas de umidade escorrendo nas paredes da sala
    { const st = ctex("mancha28", 256, 512, (g, r) => { for (let i = 0; i < 26; i++) { const x = r() * 256, w = 6 + r() * 30, y0 = r() * 120, q = g.createLinearGradient(0, y0, 0, 512);
        q.addColorStop(0, "rgba(60,45,25,0.0)"); q.addColorStop(0.15, `rgba(60,45,25,${0.12 + r() * 0.2})`); q.addColorStop(1, "rgba(60,45,25,0)"); g.fillStyle = q; g.fillRect(x, y0, w, 512 - y0); } });
      const sm = new THREE.MeshStandardMaterial({ map: st, transparent: true, depthWrite: false, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2 });
      const add = (g: THREE.PlaneGeometry, x: number, y: number, z: number, ry: number) => { const m = new THREE.Mesh(g, sm); m.position.set(x, y, z); m.rotation.y = ry; m.layers.set(NOINK); R.add(m); };
      for (const x of [-3.8, -1.2, 3.6]) add(new THREE.PlaneGeometry(1.6, 2.0), x, 2.3, ROOM.z0 + 0.01, 0);
      for (const z of [-2.2, -8.6]) add(new THREE.PlaneGeometry(1.8, 2.0), ROOM.x1 - 0.01, 2.3, z, -Math.PI / 2);
      add(new THREE.PlaneGeometry(1.8, 2.0), ROOM.x0 + 0.01, 2.3, -3.0, Math.PI / 2); } bulb(2.65, -1.0, -13.5, "#ffd9a0", 1.6, 6); bulb(6.4, -3.0, -28.0, "#ffd2a0", 2.2, 9);
    { const L = new THREE.PointLight("#ffc890", 26, 16, 1.6); L.position.set(0, 3.35, 0.7); R.add(L);   // a lâmpada de grade sobre a porta de serviço (por fora)
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.16, 0.22), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.4, 1.5) })); m.position.set(0, 3.32, 0.18); m.layers.set(NOINK); R.add(m); }
    this.emerg = new THREE.PointLight("#ff4a2a", 2.4, 10, 1.6); this.emerg.position.set(-1.6, LAND.y + 2.6, -18.4); R.add(this.emerg);
    this.emergMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 0.6, 0.3) });
    const em = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.14, 0.1), this.emergMat); em.position.set(-1.6, LAND.y + 2.75, -18.3); em.layers.set(NOINK); R.add(em);
    // ---- as lanternas dos três (o facho com sombra; a lente acesa e o corpo na mão) ----
    for (let i = 0; i < 3; i++) { const L = new THREE.SpotLight("#fff1d0", 0, 30, 0.32, 0.45, 1.3); L.castShadow = i === 1; if (i === 1) { L.shadow.mapSize.set(1024, 1024); L.shadow.bias = -0.0006; }
      const lens = new THREE.Mesh(new THREE.CircleGeometry(0.035, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 3.8, 3.2) })); lens.layers.set(NOINK);
      const body = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.035, 0.22, 10).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#1c1d20", roughness: 0.5, metalness: 0.6 })); body.layers.set(NOINK);
      R.add(L, L.target, lens, body); this.torches.push({ L, lens, body }); }
    // ---- a fumaça saindo do rombo ----
    const st = smokeTex(), rs = rng(77);
    for (let i = 0; i < 46; i++) { const mat = new THREE.SpriteMaterial({ map: st, color: new THREE.Color(0.55, 0.5, 0.48), transparent: true, depthWrite: false, opacity: 0.0, fog: true });
      const s = new THREE.Sprite(mat); s.layers.set(NOINK); R.add(s);
      this.smoke.push({ s, p0: new THREE.Vector3(BREACH[0] + (rs() - 0.5) * 22, BREACH[1] - 4 + rs() * 6, BREACH[2] + (rs() - 0.5) * 18), ph: rs(), sc: 10 + rs() * 12 }); }
    // ---- o céu ----
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(2200, 48, 24), new THREE.MeshBasicMaterial({ map: skyTex(), side: THREE.BackSide, fog: false }));
    this.sky.layers.set(NOINK); R.add(this.sky);
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** o brilho, a fumaça, a água, as lanternas e os volantes, pelo tempo */
  private props(t: number) {
    this.glowL.forEach((L, i) => (L.intensity = (this.inside ? 0 : 2600) * (L.userData.k as number) * (0.85 + 0.15 * Math.sin(t * 5.3 + i * 2) * Math.sin(t * 2.1 + i))));
    const cyc = 9.0;
    this.smoke.forEach(({ s, p0, ph, sc }) => { const u = ((t / cyc + ph) % 1), m = s.material as THREE.SpriteMaterial;
      s.position.set(p0.x + u * 18 + Math.sin(u * 6 + ph * 9) * 3, p0.y + u * 55, p0.z + u * 6); const k = sc * (0.6 + 1.6 * u); s.scale.set(k, k, 1);
      m.opacity = 0.55 * Math.sin(Math.PI * u); m.color.setRGB(0.5 + 0.5 * (1 - u) * 0.9, 0.45 + 0.2 * (1 - u), 0.42); m.rotation = ph * 6 + u; });
    this.cracks.color.setRGB(2.4 * (0.85 + 0.15 * Math.sin(t * 7)), 0.7, 0.14);
    this.crackL.forEach((L, i) => (L.intensity = 18 * (0.8 + 0.2 * Math.sin(t * 6 + i))));
    this.ripple.offset.set(t * 0.012, t * 0.008);
    this.water.position.y = WATER_Y + drainAt(t);
    this.emerg.intensity = 2.4 * (0.75 + 0.25 * Math.sin(t * 3.2)); this.emergMat.color.setRGB(4 * (0.75 + 0.25 * Math.sin(t * 3.2)), 0.6, 0.3);
    this.wheels.forEach((w, i) => (w.rotation.y = wheelRot(t) * (1 + i * 0.12)));
    const on = t > E.com - 0.8 && t < 52;
    this.torches.forEach(({ L, lens, body }, i) => {
      const { p } = threeAt(i, t), a = torchAim(i, t), hp = V(p[0] + 0.3, p[1] + 0.66, p[2] - 0.12);
      L.intensity = on ? 34 : 0; L.position.copy(hp); L.target.position.set(...a);
      const dir = V(...a).sub(hp).normalize();
      body.visible = lens.visible = t > E.tres; body.position.copy(hp).addScaledVector(dir, -0.06); body.lookAt(V(...a));
      lens.position.copy(hp).addScaledVector(dir, 0.055); lens.lookAt(V(...a)); (lens.material as THREE.MeshBasicMaterial).color.setScalar(on ? 4 : 0.1); });
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS;
    const L = { ...lightAt(2) }, K = lookAt(2);
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.03; cam.far = 5000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look);
    cam.layers.enable(NOINK);
    const inside = cam.position.z < -0.3 && cam.position.y < ROOM.h + 0.2;
    if (inside) { L.lit = [0.7, 0.66, 0.6]; L.shade = [0.08, 0.07, 0.08]; L.lift = [0.035, 0.03, 0.03]; L.charTint = [0.95, 0.9, 0.85]; L.sunI = 0.0; }
    else { L.lit = [0.66, 0.66, 0.78]; L.shade = [0.07, 0.07, 0.1]; L.lift = [0.03, 0.03, 0.045]; L.charTint = [0.9, 0.88, 0.95]; L.sunI = 1.1; }
    const sunDir = V(0.5, 0.75, 0.45).normalize();
    const ko = cam.position.y > ROOM.h + 0.2 || Math.abs(cam.position.x) > 6 ? 1 : Math.min(1, Math.max(0, (cam.position.z + 0.3) / 3));   // 1 fora, 0 dentro (suave na porta)
    this.hemi.intensity = 0.04 + 0.41 * ko; this.sun.intensity = 1.1 * ko;
    const Rr = inside ? 16 : 70;
    this.sun.position.copy(focus).addScaledVector(sunDir, 160); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 1; sc.far = 400; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(0, 0, 0); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    scene.fog = inside ? new THREE.Fog("#050506", 14, 60) : new THREE.Fog("#0a0a10", 90, 700); scene.background = new THREE.Color("#05060a");
    scene.environment = ASSETS!.env; scene.environmentIntensity = 0.05 + 0.3 * ko; scene.environmentRotation.set(0, 0.6, 0);
    this.sky.position.set(cam.position.x, 0, cam.position.z);
    this.inside = inside;
    this.props(t);
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup("night", camInfo);
    const st: Stage = { places: [], fx: [] };
    ep28(camInfo, t, st);
    CLOUD.uCamWorld.value.copy(cam.matrixWorld); CLOUD.uCloud.value.set(0, 0, 0, 0.0);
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
      if (a.mat.emissiveMap) a.mat.emissive.set("#ffffff");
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
    void untone; void quad;
    return focus;
  }
  reapply() { /* uma camada só */ }
}
