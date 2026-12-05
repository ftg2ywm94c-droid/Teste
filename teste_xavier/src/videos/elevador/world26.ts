// Vídeo 26 "O 13º andar": um mundo só, posado pelo tempo do vídeo (f26.ts).
// O poço com a cabine que anda (paredes de aço escovado, botoeira sem o 13, visor, interfone, aviso "INSCREVA-SE" colado),
// o hall do 18º (o escritório atrás do vidro, o pilar com o interruptor, as janelas da cidade) e o corredor do "13º"
// (carpete vermelho, papel de parede velho, portas sem número, uma lâmpada piscando, a porta entreaberta no fim com luz embaixo).
import * as THREE from "three";
import { Batch, boxGeo, V, lam, Kit, quad } from "./build";
import { ctex, rng } from "./paint";
import { lightAt, lookAt } from "./lights";
import { TONE, CHAR, CLOUD, untone, twoTone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep26 } from "./cast26";
import { FPS, camAt } from "./story";
import { CAB, DOOR, SHAFT, WALL_Z, LAND_Z, PANEL, GRILLE, DISP_IN, DISP_OUT, FLOORS, btnPos, COR, LAMP, END_DOOR, HALL, PILLAR, SWITCH,
  GLASS_Z, PAINTING, Y18, FLOOR_H, cyAt, dispAt, doorAt, tLitAt, closePressAt, intercomAt, arrowAt, officeOn, lampAt, endDoorAt, PLAQUE, CABINET } from "./f26";

export const loadKit = async (): Promise<Kit> => ({});

const DW = (DOOR.x1 - DOOR.x0) / 2;   // largura de cada folha
const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);

// ---------------- texturas ----------------
/** carpete vermelho de hotel antigo: losangos e borda dourada gasta, manchas */
const carpetTex = () => ctex("carpet26", 1024, 2048, (g, r) => {
  const W = 1024, H = 2048; g.fillStyle = "#7c1418"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "30,0,4" : "190,60,60"},${0.04 + r() * 0.06})`; g.fillRect(r() * W, r() * H, 1 + r() * 3, 1 + r() * 3); }
  g.strokeStyle = "rgba(200,150,80,0.55)"; g.lineWidth = 6;
  for (let y = -128; y < H + 128; y += 256) for (let x = 0; x <= W; x += 256) { g.beginPath(); g.moveTo(x, y - 110); g.lineTo(x + 110, y); g.lineTo(x, y + 110); g.lineTo(x - 110, y); g.closePath(); g.stroke(); }
  g.fillStyle = "rgba(210,160,90,0.5)"; for (let y = 0; y < H; y += 256) for (let x = 128; x < W; x += 256) { g.beginPath(); g.arc(x, y + 128, 14, 0, 7); g.fill(); }
  g.fillStyle = "#5a0d10"; g.fillRect(0, 0, 60, H); g.fillRect(W - 60, 0, 60, H); g.fillStyle = "rgba(200,150,80,0.6)"; g.fillRect(60, 0, 10, H); g.fillRect(W - 70, 0, 10, H);
  for (let i = 0; i < 26; i++) { const x = 150 + r() * (W - 300), y = r() * H, rr = 30 + r() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(40,0,0,0.28)"); gr.addColorStop(1, "rgba(40,0,0,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
});
/** papel de parede velho (verde-oliva com arabescos), rodapé e manchas de umidade */
const paperTex = () => ctex("paper26", 1024, 1024, (g, r) => {
  const W = 1024, H = 1024; g.fillStyle = "#8f8a62"; g.fillRect(0, 0, W, H);
  for (let x = 0; x < W; x += 128) { g.fillStyle = "rgba(60,58,36,0.18)"; g.fillRect(x, 0, 6, H); }
  g.strokeStyle = "rgba(70,66,40,0.35)"; g.lineWidth = 5;
  for (let y = 64; y < H; y += 192) for (let x = 64; x < W; x += 128) { g.beginPath(); g.ellipse(x, y, 26, 44, 0, 0, 7); g.stroke(); g.beginPath(); g.moveTo(x, y - 60); g.lineTo(x, y + 60); g.stroke(); }
  for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "50,46,28" : "220,215,170"},${0.02 + r() * 0.04})`; g.fillRect(r() * W, r() * H, 2 + r() * 8, 2 + r() * 8); }
  for (let i = 0; i < 6; i++) { const x = r() * W, y = H * 0.55 + r() * H * 0.4, rr = 60 + r() * 140; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(70,58,30,0.3)"); gr.addColorStop(1, "rgba(70,58,30,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
});
const woodTex = (key: string, base: string) => ctex(key, 512, 1024, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 160; i++) { g.strokeStyle = `rgba(30,16,8,${0.06 + r() * 0.1})`; g.lineWidth = 1 + r() * 3; const x = r() * 512; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + (r() - 0.5) * 40, 340, x + (r() - 0.5) * 40, 680, x + (r() - 0.5) * 30, 1024); g.stroke(); }
  g.strokeStyle = "rgba(20,10,4,0.5)"; g.lineWidth = 8; g.strokeRect(60, 70, 392, 380); g.strokeRect(60, 540, 392, 420);
});
/** aço escovado da cabine (riscos verticais, painéis) */
const steelTex = () => ctex("steel26", 1024, 1024, (g, r) => {
  g.fillStyle = "#a9aeb1"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 2200; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "70,74,78" : "235,240,242"},${0.05 + r() * 0.08})`; g.fillRect(r() * 1024, 0, 1, 1024); }
  for (let x = 0; x <= 1024; x += 341) { g.fillStyle = "rgba(40,42,46,0.6)"; g.fillRect(x - 3, 0, 6, 1024); }
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(60,60,60,${0.05 + r() * 0.08})`; g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 4 + r() * 20, 2 + r() * 6, r() * 3, 0, 7); g.fill(); }   // marcas de dedo
});
const cabFloorTex = () => ctex("cabfloor26", 512, 512, (g, r) => {
  g.fillStyle = "#3a3b3e"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 32) for (let x = (y / 32) % 2 ? 16 : 0; x < 512; x += 32) { g.fillStyle = "rgba(255,255,255,0.08)"; g.beginPath(); g.arc(x + 8, y + 8, 6, 0, 7); g.fill(); }
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(0,0,0,${0.05 + r() * 0.1})`; g.fillRect(r() * 512, r() * 512, 2 + r() * 20, 1 + r() * 3); }
});
/** a botoeira: placa de inox com botões redondos numerados (não há o 13) */
const panelTex = () => ctex("panel26", 512, 820, (g, r) => {
  const W = 512, H = 820; g.fillStyle = "#6d7276"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "90,94,98" : "250,250,250"},${0.08 + r() * 0.1})`; g.fillRect(r() * W, 0, 1, H); }
  g.strokeStyle = "#5a5e62"; g.lineWidth = 8; g.strokeRect(6, 6, W - 12, H - 12);
  // coordenadas: a placa vai de PANEL.z0 (esquerda da imagem) a z1 e de y0 (baixo) a y1
  const toPx = (p: [number, number, number]): [number, number] => [((p[2] - PANEL.z0) / (PANEL.z1 - PANEL.z0)) * W, (1 - (p[1] - PANEL.y0) / (PANEL.y1 - PANEL.y0)) * H];
  const btn = (label: string, txt: string) => { const [x, y] = toPx(btnPos(label));
    g.fillStyle = "#2a2d30"; g.beginPath(); g.arc(x, y, 34, 0, 7); g.fill(); g.fillStyle = "#f2f3f4"; g.beginPath(); g.arc(x, y, 27, 0, 7); g.fill();
    g.strokeStyle = "#5c6064"; g.lineWidth = 3; g.stroke(); g.fillStyle = "#222428"; g.font = `bold ${txt.length > 1 ? 26 : 30}px Poppins, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, x, y + 1); };
  for (const f of FLOORS) btn(f, f);
  btn("<>", "◀▶"); btn("><", "▶◀");
  // alarme (sino) e a plaquinha "8 PESSOAS · 600 kg"
  g.fillStyle = "#e9c43a"; g.beginPath(); g.arc(W / 2, H - 46, 24, 0, 7); g.fill(); g.fillStyle = "#3a3010"; g.font = "bold 26px Poppins, sans-serif"; g.textAlign = "center"; g.fillText("🔔", W / 2, H - 44);
  g.fillStyle = "#3a3d40"; g.font = "bold 22px Poppins, sans-serif"; g.fillText("8 PESSOAS · 600 kg", W / 2, 40);
});
const grilleTex = () => ctex("grille26", 256, 256, (g) => {
  g.fillStyle = "#b8bcbf"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "#6a6e72"; g.lineWidth = 6; g.strokeRect(4, 4, 248, 248);
  g.fillStyle = "#1a1c1e"; for (let y = 40; y < 230; y += 22) for (let x = 40; x < 230; x += 22) if (Math.hypot(x - 128, y - 128) < 92) { g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); }
});
/** o visor: dígitos vermelhos de LED e a seta */
const dispTex = (n: number | string, arrow: string | null) => ctex(`disp26_${n}_${arrow}`, 512, 256, (g, r) => {
  g.fillStyle = "#0a0505"; g.fillRect(0, 0, 512, 256); g.strokeStyle = "#2a2a2e"; g.lineWidth = 10; g.strokeRect(5, 5, 502, 246);
  g.fillStyle = "#ff3a26"; g.shadowColor = "#ff3a26"; g.shadowBlur = 18;
  g.font = "bold 180px 'Courier New', monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(String(n), 300, 136);
  if (arrow) { g.beginPath(); if (arrow === "up") { g.moveTo(90, 70); g.lineTo(140, 150); g.lineTo(40, 150); } else { g.moveTo(90, 186); g.lineTo(140, 106); g.lineTo(40, 106); } g.closePath(); g.fill(); }
  g.shadowBlur = 0; for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(0,0,0,${0.2 + r() * 0.2})`; g.fillRect(0, r() * 256, 512, 1); }
});
/** o aviso colado na cabine (§12): folha A4 com fita, sino e "INSCREVA-SE" */
const noticeTex = () => ctex("aviso26", 600, 840, (g, r) => {
  const W = 600, H = 840; g.fillStyle = "#f4f1e8"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(120,110,90,${0.02 + r() * 0.04})`; g.fillRect(r() * W, r() * H, 2 + r() * 10, 1 + r() * 3); }
  g.fillStyle = "#e9b913"; g.fillRect(0, 0, W, 150); g.fillStyle = "#1c1a16"; g.font = "bold 92px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("AVISO", W / 2, 80);
  const bx = W / 2, by = 330; g.fillStyle = "#1c1a16";
  g.beginPath(); g.moveTo(bx - 78, by + 70); g.quadraticCurveTo(bx - 64, by + 44, bx - 62, by - 12); g.arc(bx, by - 12, 62, Math.PI, 0); g.quadraticCurveTo(bx + 64, by + 44, bx + 78, by + 70); g.closePath(); g.fill();
  g.beginPath(); g.arc(bx, by + 92, 22, 0, 7); g.fill();
  g.font = "bold 84px Poppins, sans-serif"; g.fillText("INSCREVA-SE", W / 2, 560);
  g.font = "600 40px Poppins, sans-serif"; g.fillStyle = "#4a463c"; g.fillText("pra não perder", W / 2, 650); g.fillText("a Parte 2", W / 2, 700);
  g.fillStyle = "rgba(220,215,190,0.75)"; for (const [x, y, a] of [[40, 20, -0.5], [W - 40, 20, 0.5], [40, H - 20, 0.5], [W - 40, H - 20, -0.5]] as [number, number, number][]) { g.save(); g.translate(x, y); g.rotate(a); g.fillRect(-60, -18, 120, 36); g.restore(); }
});
const hallFloorTex = () => ctex("hallfloor26", 1024, 1024, (g, r) => {
  const n = 4, s = 1024 / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? "#8d8f92" : "#9a9c9f"; g.fillRect(i * s, j * s, s, s);
    for (let k = 0; k < 120; k++) { g.fillStyle = `rgba(${r() < 0.5 ? "40,40,44" : "240,240,244"},${0.03 + r() * 0.05})`; g.fillRect(i * s + r() * s, j * s + r() * s, 2 + r() * 6, 2 + r() * 6); } }
  g.strokeStyle = "rgba(40,40,44,0.5)"; g.lineWidth = 3; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(1024, i * s); g.stroke(); }
});
/** a cidade à noite pela janela (prédios, janelas acesas, céu) */
const cityTex = (key: string) => ctex(key, 2048, 1024, (g, r) => {
  const W = 2048, H = 1024; const sk = g.createLinearGradient(0, 0, 0, H); sk.addColorStop(0, "#070b1c"); sk.addColorStop(0.6, "#1a2140"); sk.addColorStop(1, "#3a2c40"); g.fillStyle = sk; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 120; i++) { g.fillStyle = `rgba(255,255,255,${0.2 + r() * 0.5})`; g.fillRect(r() * W, r() * H * 0.4, 2, 2); }
  for (let layer = 0; layer < 3; layer++) { let x = -20; while (x < W) { const w = 60 + r() * 160, h = H * (0.25 + r() * 0.45) * (1 - layer * 0.18), y = H - h;
    g.fillStyle = ["#0c0f1e", "#121629", "#191d33"][layer]; g.fillRect(x, y, w, h);
    for (let wy = y + 14; wy < H - 10; wy += 22) for (let wx = x + 8; wx < x + w - 10; wx += 18) if (r() < 0.22 - layer * 0.05) { g.fillStyle = r() < 0.7 ? "rgba(255,214,140,0.9)" : "rgba(180,220,255,0.85)"; g.fillRect(wx, wy, 8, 11); }
    x += w + 6 + r() * 20; } }
});
const exitTex = () => ctex("exit26", 512, 192, (g) => { g.fillStyle = "#0d8a3c"; g.fillRect(0, 0, 512, 192); g.fillStyle = "#eafff0"; g.font = "bold 110px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("SAÍDA", 256, 100); });
const monitorTex = (on: boolean) => ctex(`mon26_${on ? 1 : 0}`, 256, 160, (g, r) => { g.fillStyle = on ? "#2a4a7a" : "#08090c"; g.fillRect(0, 0, 256, 160); if (on) for (let i = 0; i < 12; i++) { g.fillStyle = "rgba(220,235,255,0.6)"; g.fillRect(20, 20 + i * 11, 60 + r() * 150, 4); } });

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private cab = new THREE.Group();
  private cabDoors: THREE.Mesh[] = []; private landDoors: { m: THREE.Mesh; floor: number; s: number }[] = [];
  private dispIn!: THREE.MeshBasicMaterial; private dispOut: THREE.MeshBasicMaterial[] = [];
  private cabLight = new THREE.PointLight("#f4f6ff", 0, 6, 1.4); private cabPanel!: THREE.MeshBasicMaterial;
  private tLit!: THREE.Mesh; private clLit!: THREE.Mesh; private grille!: THREE.Mesh; private grLed!: THREE.MeshBasicMaterial;
  private lamp = new THREE.PointLight("#ffe2b0", 0, 9, 1.6); private lampMat!: THREE.MeshBasicMaterial;
  private endDoor!: THREE.Group;
  private roomL = new THREE.PointLight("#ffb860", 0, 3.4, 1.5);
  private hallL: THREE.PointLight[] = []; private officeL: THREE.PointLight[] = []; private officeMat: THREE.MeshBasicMaterial[] = [];
  private monMat: THREE.MeshLambertMaterial[] = [];

  constructor(_kit: Kit) {
    const R = this.root;
    this.hemi = new THREE.HemisphereLight("#cfd8ff", "#4a3c4c", 0.3);
    this.sun = new THREE.DirectionalLight("#fff4e6", 1.0); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);

    // ---- materiais ----
    const M: Record<string, THREE.Material> = {};
    M.carpet = lam("carpet26", () => ({ map: carpetTex() }));
    M.paper = lam("paper26", () => ({ map: paperTex() }));
    M.ceilC = lam("ceilC26", () => ({ color: "#8c8676" }));
    M.base = lam("base26", () => ({ color: "#3a2a1e" }));
    M.door = lam("door26", () => ({ map: woodTex("doorwood26", "#5a3a24") }));
    M.doorE = lam("doorE26", () => ({ map: woodTex("doorwoodE26", "#4a2e1c"), side: THREE.DoubleSide }));
    M.frame = lam("frame26", () => ({ color: "#2e2018" }));
    M.steel = lam("steel26", () => ({ map: steelTex() }));
    M.steelP = twoTone(new THREE.MeshPhongMaterial({ color: "#9aa0a4", specular: "#ffffff", shininess: 60 }));
    M.cabFloor = lam("cabfloor26", () => ({ map: cabFloorTex() }));
    M.panel = lam("panel26", () => ({ map: panelTex() }));
    M.grille = lam("grille26", () => ({ map: grilleTex() }));
    M.notice = lam("aviso26", () => ({ map: noticeTex() }));
    M.rail = twoTone(new THREE.MeshPhongMaterial({ color: "#c8ccd0", specular: "#ffffff", shininess: 80 }));
    M.concrete = lam("concrete26", () => ({ color: "#55575a" }));
    M.dark = lam("dark26", () => ({ color: "#1c1c20" }));
    M.hallFloor = lam("hallfloor26", () => ({ map: hallFloorTex() }));
    M.hallWall = lam("hallwall26", () => ({ color: "#c9c6bd" }));
    M.hallCeil = lam("hallceil26", () => ({ color: "#b4b2ab" }));
    M.desk = lam("desk26", () => ({ color: "#d4cfc4" }));
    M.chair = lam("chair26", () => ({ color: "#2a2c34" }));
    M.pillar = lam("pillar26", () => ({ color: "#b9b6ad" }));
    M.plant = lam("plant26", () => ({ color: "#3e6a3a" }));
    M.pot = lam("pot26", () => ({ color: "#6e4a34" }));
    M.switchP = lam("switch26", () => ({ color: "#eeece6" }));
    M.room = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.05, 0.5) });   // o quarto do fim, aceso
    M.glass = new THREE.MeshBasicMaterial({ color: "#9fb8c8", transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide });

    const b = new Batch();
    const quadW = (x0: number, x1: number, y0: number, y1: number, z: number, faceZ: number, mat: THREE.Material, ur = 1, vr = 1) =>   // parede em z, virada para faceZ (±1)
      b.add(faceZ > 0 ? quad(V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z), ur, vr) : quad(V(x1, y0, z), V(x0, y0, z), V(x0, y1, z), V(x1, y1, z), ur, vr), mat);
    const quadX = (z0: number, z1: number, y0: number, y1: number, x: number, faceX: number, mat: THREE.Material, ur = 1, vr = 1) =>
      b.add(faceX > 0 ? quad(V(x, y0, z1), V(x, y0, z0), V(x, y1, z0), V(x, y1, z1), ur, vr) : quad(V(x, y0, z0), V(x, y0, z1), V(x, y1, z1), V(x, y1, z0), ur, vr), mat);
    const floorQ = (x0: number, x1: number, z0: number, z1: number, y: number, mat: THREE.Material, ur = 1, vr = 1) => b.add(quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), ur, vr), mat);
    const ceilQ = (x0: number, x1: number, z0: number, z1: number, y: number, mat: THREE.Material) => b.add(quad(V(x0, y, z0), V(x1, y, z0), V(x1, y, z1), V(x0, y, z1)), mat);
    /** parede do lado do elevador (z = WALL_Z, virada para +z) com o vão da porta e a moldura */
    const elevWall = (x0: number, x1: number, y: number, h: number, mat: THREE.Material) => {
      quadW(x0, DOOR.x0 - 0.12, y, y + h, WALL_Z, 1, mat, (DOOR.x0 - 0.12 - x0) / 1.5, 1); quadW(DOOR.x1 + 0.12, x1, y, y + h, WALL_Z, 1, mat, (x1 - DOOR.x1 - 0.12) / 1.5, 1);
      quadW(DOOR.x0 - 0.12, DOOR.x1 + 0.12, y + DOOR.h + 0.12, y + h, WALL_Z, 1, mat);
      // moldura de inox e o batente
      b.add(boxGeo(V(DOOR.x0 - 0.12, y, WALL_Z - 0.2), V(DOOR.x0, y + DOOR.h, WALL_Z + 0.03)), M.steelP);
      b.add(boxGeo(V(DOOR.x1, y, WALL_Z - 0.2), V(DOOR.x1 + 0.12, y + DOOR.h, WALL_Z + 0.03)), M.steelP);
      b.add(boxGeo(V(DOOR.x0 - 0.12, y + DOOR.h, WALL_Z - 0.2), V(DOOR.x1 + 0.12, y + DOOR.h + 0.12, WALL_Z + 0.03)), M.steelP);
      b.add(boxGeo(V(DOOR.x0, y - 0.01, LAND_Z - 0.06), V(DOOR.x1, y + 0.005, WALL_Z)), M.steelP);   // soleira
    };

    // ---- o poço (do pé do 13 até acima do 18) ----
    { const y0 = -1.5, y1 = Y18 + 3.6, { x0, x1, z0, z1 } = SHAFT;
      quadW(x0, x1, y0, y1, z0, 1, M.concrete, 2, 10); quadX(z0, z1, y0, y1, x0, 1, M.concrete, 2, 10); quadX(z0, z1, y0, y1, x1, -1, M.concrete, 2, 10);
      floorQ(x0, x1, z0, z1, y0, M.dark); ceilQ(x0, x1, z0, z1, y1, M.dark);
      // a parede da frente do poço, por dentro (z1), com os vãos do 13 e do 18
      for (let k = 0; k <= 5; k++) { const fy = k * FLOOR_H, open = k === 0 || k === 5;
        if (open) { quadW(x0, DOOR.x0, fy, fy + FLOOR_H, z1, -1, M.concrete); quadW(DOOR.x1, x1, fy, fy + FLOOR_H, z1, -1, M.concrete); quadW(DOOR.x0, DOOR.x1, fy + DOOR.h, fy + FLOOR_H, z1, -1, M.concrete); }
        else quadW(x0, x1, fy, fy + FLOOR_H, z1, -1, M.concrete); }
      quadW(x0, x1, y0, 0, z1, -1, M.concrete);
      // guias e cabos
      for (const sx of [x0 + 0.08, x1 - 0.08]) b.add(boxGeo(V(sx - 0.03, y0, -0.2), V(sx + 0.03, y1, -0.1)), M.steelP);
    }

    // ---- o corredor do "13º" ----
    { const { x0, x1, z0, z1, h } = COR;
      floorQ(x0, x1, z0, z1, 0, M.carpet, (x1 - x0) / 2.2, 1);
      ceilQ(x0, x1, z0, z1, h, M.ceilC);
      elevWall(x0, x1, 0, h, M.paper);
      // parede norte com as duas portas sem número; parede sul com mais duas
      quadW(x0, x1, 0, h, z1, -1, M.paper, (x1 - x0) / 1.5, 1);
      quadX(z0, z1, 0, h, x0, 1, M.paper, (z1 - z0) / 1.5, 1);
      // parede leste com o vão da porta do fim
      quadX(z0, END_DOOR.z0, 0, h, x1, -1, M.paper, 0.4, 1); quadX(END_DOOR.z1, z1, 0, h, x1, -1, M.paper, 0.4, 1); quadX(END_DOOR.z0, END_DOOR.z1, END_DOOR.h, h, x1, -1, M.paper, 0.6, 0.2);
      for (const [dx, side] of [[3.2, 1], [7.6, 1], [6.2, -1], [9.4, -1]] as [number, number][]) {
        const zz = side > 0 ? z1 - 0.005 : z0 + 0.005, d0 = dx - 0.45, d1 = dx + 0.45;
        b.add(side > 0 ? quad(V(d1, 0, zz), V(d0, 0, zz), V(d0, 2.05, zz), V(d1, 2.05, zz)) : quad(V(d0, 0, zz), V(d1, 0, zz), V(d1, 2.05, zz), V(d0, 2.05, zz)), M.door);
        b.add(boxGeo(V(d0 - 0.08, 0, zz - 0.04), V(d0, 2.13, zz + 0.04)), M.frame); b.add(boxGeo(V(d1, 0, zz - 0.04), V(d1 + 0.08, 2.13, zz + 0.04)), M.frame);
        b.add(boxGeo(V(d0 - 0.08, 2.05, zz - 0.04), V(d1 + 0.08, 2.13, zz + 0.04)), M.frame);
        b.add(new THREE.SphereGeometry(0.03, 10, 8), M.rail, at(d1 - 0.1, 1.0, zz - side * 0.05));
      }
      // o quadro velho (paisagem escura numa moldura dourada) e uma arandela apagada ao lado
      { const [px, py] = PAINTING, pt = lam("painting26", () => ({ map: ctex("painting26", 512, 384, (g, r) => { const gr = g.createLinearGradient(0, 0, 0, 384); gr.addColorStop(0, "#3a4a5a"); gr.addColorStop(0.55, "#6a6a52"); gr.addColorStop(1, "#2e2a1e"); g.fillStyle = gr; g.fillRect(0, 0, 512, 384);
          g.fillStyle = "#1e2218"; g.beginPath(); g.moveTo(0, 260); for (let x = 0; x <= 512; x += 32) g.lineTo(x, 230 - Math.sin(x * 0.02) * 40 - r() * 20); g.lineTo(512, 384); g.lineTo(0, 384); g.fill();
          g.fillStyle = "#d8c890"; g.beginPath(); g.arc(380, 110, 26, 0, 7); g.fill(); g.strokeStyle = "#b08a3a"; g.lineWidth = 26; g.strokeRect(13, 13, 486, 358); }) }));
        b.add(quad(V(px - 0.45, py - 0.34, WALL_Z + 0.03), V(px + 0.45, py - 0.34, WALL_Z + 0.03), V(px + 0.45, py + 0.34, WALL_Z + 0.03), V(px - 0.45, py + 0.34, WALL_Z + 0.03)), pt);
        b.add(boxGeo(V(px - 0.47, py - 0.36, WALL_Z), V(px + 0.47, py + 0.36, WALL_Z + 0.028)), M.frame);
        for (const sx of [px - 0.9, px + 0.9]) { b.add(boxGeo(V(sx - 0.05, 1.75, WALL_Z), V(sx + 0.05, 1.95, WALL_Z + 0.04)), M.frame); b.add(new THREE.CylinderGeometry(0.07, 0.04, 0.14, 14), lam("shade26", () => ({ color: "#d9cfae" })), at(sx, 2.0, WALL_Z + 0.12)); } }
      // a placa do andar em frente ao elevador: "13º ANDAR" e a seta para o corredor (o fim, à direita de quem sai)
      { const [qx, qy, qz] = PLAQUE, tx = lam("plaque26", () => ({ map: ctex("plaque26", 640, 320, (g) => { g.fillStyle = "#b8963e"; g.fillRect(0, 0, 640, 320); g.strokeStyle = "#5a4418"; g.lineWidth = 14; g.strokeRect(10, 10, 620, 300);
          g.fillStyle = "#2a1e08"; g.font = "bold 150px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("13º", 240, 150);
          g.beginPath(); g.moveTo(450, 110); g.lineTo(560, 160); g.lineTo(450, 210); g.closePath(); g.fill(); g.font = "bold 44px Poppins, sans-serif"; g.fillText("ANDAR", 240, 262); }) }));
        b.add(quad(V(qx + 0.4, qy - 0.2, qz - 0.012), V(qx - 0.4, qy - 0.2, qz - 0.012), V(qx - 0.4, qy + 0.2, qz - 0.012), V(qx + 0.4, qy + 0.2, qz - 0.012)), tx); }
      // o armário de incêndio (caixa vermelha com vidro, a mangueira enrolada e a plaquinha)
      { const [cx, cyy] = CABINET, red = lam("fire26", () => ({ color: "#a81c1c" })), hose = lam("hose26", () => ({ color: "#d9cfb8" }));
        b.add(boxGeo(V(cx - 0.36, cyy - 0.42, WALL_Z), V(cx + 0.36, cyy + 0.42, WALL_Z + 0.14)), red);
        b.add(new THREE.TorusGeometry(0.17, 0.045, 10, 28), hose, at(cx, cyy - 0.02, WALL_Z + 0.15));
        b.add(quad(V(cx - 0.3, cyy + 0.47, WALL_Z + 0.005), V(cx + 0.3, cyy + 0.47, WALL_Z + 0.005), V(cx + 0.3, cyy + 0.62, WALL_Z + 0.005), V(cx - 0.3, cyy + 0.62, WALL_Z + 0.005)),
          lam("firesign26", () => ({ map: ctex("firesign26", 512, 128, (g) => { g.fillStyle = "#b01818"; g.fillRect(0, 0, 512, 128); g.fillStyle = "#fff"; g.font = "bold 70px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("INCÊNDIO", 256, 68); }) }))); }
      // rodapé
      b.add(boxGeo(V(x0, 0, z1 - 0.03), V(x1, 0.12, z1)), M.base); b.add(boxGeo(V(x0, 0, z0), V(DOOR.x0 - 0.12, 0.12, z0 + 0.03)), M.base); b.add(boxGeo(V(DOOR.x1 + 0.12, 0, z0), V(x1, 0.12, z0 + 0.03)), M.base);
      // a janela do oeste (a cidade lá embaixo)
      { const win = new THREE.Mesh(quad(V(x0 + 0.01, 0.9, 2.95), V(x0 + 0.01, 0.9, 1.75), V(x0 + 0.01, 2.2, 1.75), V(x0 + 0.01, 2.2, 2.95)), new THREE.MeshBasicMaterial({ map: cityTex("city26w"), color: new THREE.Color(0.55, 0.55, 0.6) }));
        win.layers.set(NOINK); R.add(win); b.add(boxGeo(V(x0, 0.82, 1.68), V(x0 + 0.06, 2.28, 3.02)), M.frame); }
      // luminárias do teto: só a do meio acende (piscando); as outras, queimadas
      for (const lx of [-1.5, 1.8, 5.0, 8.4]) { b.add(new THREE.CylinderGeometry(0.16, 0.12, 0.06, 18), M.frame, at(lx, h - 0.03, 2.35)); }
      this.lampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 1.9, 1.3) });
      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.11, 18, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), this.lampMat); bulb.position.set(LAMP[0], h - 0.06, LAMP[2]); bulb.layers.set(NOINK); R.add(bulb);
      for (const lx of [-1.5, 1.8, 8.4]) { const dead = new THREE.Mesh(new THREE.SphereGeometry(0.11, 18, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), lam("deadbulb26", () => ({ color: "#5a5448" }))); dead.position.set(lx, h - 0.06, 2.35); R.add(dead); }
      this.lamp.position.set(LAMP[0], h - 0.25, LAMP[2]); this.lamp.castShadow = true; this.lamp.shadow.mapSize.set(1024, 1024); R.add(this.lamp);
      // a porta do fim, entreaberta (dobradiça no lado z1, aberta para dentro do quarto), e o quarto aceso atrás
      { const dw = END_DOOR.z1 - END_DOOR.z0, g = new THREE.Group(); g.position.set(x1 + 0.02, 0, END_DOOR.z1);
        const panel = new THREE.Mesh(new THREE.BoxGeometry(0.05, END_DOOR.h - 0.04, dw).translate(0.025, (END_DOOR.h - 0.04) / 2 + 0.035, -dw / 2), M.doorE); panel.castShadow = true;
        g.add(panel); g.rotation.y = -0.16; R.add(g); this.endDoor = g;
        const knob = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), M.rail); knob.position.set(-0.04, 1.0, -dw + 0.1); g.add(knob);
        b.add(boxGeo(V(x1 - 0.03, 0, END_DOOR.z0 - 0.08), V(x1 + 0.03, END_DOOR.h + 0.08, END_DOOR.z0)), M.frame); b.add(boxGeo(V(x1 - 0.03, 0, END_DOOR.z1), V(x1 + 0.03, END_DOOR.h + 0.08, END_DOOR.z1 + 0.08)), M.frame);
        b.add(boxGeo(V(x1 - 0.03, END_DOOR.h, END_DOOR.z0 - 0.08), V(x1 + 0.03, END_DOOR.h + 0.08, END_DOOR.z1 + 0.08)), M.frame);
        // o quarto (caixa quente, sem textura: só a luz importa) e a luz que escapa por baixo
        const room = new THREE.Mesh(new THREE.BoxGeometry(2.6, h, 2.4).translate(x1 + 1.35, h / 2, 2.35), M.room); (room.material as THREE.Material).side = THREE.BackSide; room.layers.set(NOINK); R.add(room);
        const strip = new THREE.Mesh(quad(V(x1 - 0.6, 0.004, END_DOOR.z1 - 0.05), V(x1 + 0.02, 0.004, END_DOOR.z1 - 0.05), V(x1 + 0.02, 0.004, END_DOOR.z0 + 0.05), V(x1 - 0.6, 0.004, END_DOOR.z0 + 0.05)),
          new THREE.MeshBasicMaterial({ map: ctex("spill26", 256, 64, (gg) => { const gr = gg.createLinearGradient(0, 0, 256, 0); gr.addColorStop(0, "rgba(255,180,90,0)"); gr.addColorStop(1, "rgba(255,190,110,0.75)"); gg.fillStyle = gr; gg.fillRect(0, 0, 256, 64); }), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
        strip.layers.set(NOINK); R.add(strip);
        this.roomL.position.set(x1 + 0.7, 0.35, 2.35); R.add(this.roomL); }
    }

    // ---- o hall do 18º ----
    { const { x0, x1, z0, z1, h } = HALL, y = Y18;
      floorQ(x0, x1, z0, z1, y, M.hallFloor, (x1 - x0) / 2.4, (z1 - z0) / 2.4);
      ceilQ(x0, x1, z0, z1, y + h, M.hallCeil);
      elevWall(x0, x1, y, h, M.hallWall);
      quadX(z0, z1, y, y + h, x0, 1, M.hallWall); quadX(z0, z1, y, y + h, x1, -1, M.hallWall);
      // a parede do fundo: janelões para a cidade
      quadW(x0, x1, y, y + 0.6, z1, -1, M.hallWall); quadW(x0, x1, y + 2.5, y + h, z1, -1, M.hallWall);
      { const win = new THREE.Mesh(quad(V(x1, y + 0.6, z1 - 0.01), V(x0, y + 0.6, z1 - 0.01), V(x0, y + 2.5, z1 - 0.01), V(x1, y + 2.5, z1 - 0.01)), new THREE.MeshBasicMaterial({ map: cityTex("city26h"), color: new THREE.Color(0.8, 0.8, 0.85) }));
        win.layers.set(NOINK); R.add(win); for (let x = x0; x <= x1 + 0.01; x += 2.0) b.add(boxGeo(V(x - 0.04, y + 0.6, z1 - 0.06), V(x + 0.04, y + 2.5, z1)), M.dark); }
      // a divisória de vidro do escritório (com porta) e as mesas atrás
      const gl = new THREE.Mesh(quad(V(x0, y, GLASS_Z), V(x1, y, GLASS_Z), V(x1, y + h, GLASS_Z), V(x0, y + h, GLASS_Z)), M.glass); gl.layers.set(NOINK); R.add(gl);
      for (let x = x0; x <= x1 + 0.01; x += 1.25) b.add(boxGeo(V(x - 0.025, y, GLASS_Z - 0.025), V(x + 0.025, y + h, GLASS_Z + 0.025)), M.dark);
      b.add(boxGeo(V(x0, y + 2.3, GLASS_Z - 0.03), V(x1, y + 2.36, GLASS_Z + 0.03)), M.dark);
      for (const dx of [-3.4, -1.2, 1.2, 3.4]) for (const dz of [6.6, 8.2]) {
        b.add(boxGeo(V(dx - 0.7, y + 0.72, dz - 0.4), V(dx + 0.7, y + 0.76, dz + 0.4)), M.desk);
        for (const s of [-1, 1]) b.add(boxGeo(V(dx + s * 0.66 - 0.03, y, dz - 0.38), V(dx + s * 0.66 + 0.03, y + 0.72, dz + 0.38)), M.desk);
        b.add(boxGeo(V(dx - 0.25, y + 0.76, dz + 0.1), V(dx + 0.25, y + 1.08, dz + 0.13)), M.dark);
        const mm = lam(`mon26_${dx}_${dz}`, () => ({ map: monitorTex(false), emissive: "#ffffff", emissiveMap: monitorTex(true), emissiveIntensity: 0 })) as THREE.MeshLambertMaterial; this.monMat.push(mm);
        const mon = new THREE.Mesh(quad(V(dx + 0.23, y + 0.79, dz + 0.095), V(dx - 0.23, y + 0.79, dz + 0.095), V(dx - 0.23, y + 1.06, dz + 0.095), V(dx + 0.23, y + 1.06, dz + 0.095)), mm); R.add(mon);
        b.add(boxGeo(V(dx - 0.22, y, dz - 0.75), V(dx + 0.22, y + 0.48, dz - 0.35)), M.chair); b.add(boxGeo(V(dx - 0.22, y + 0.48, dz - 0.78), V(dx + 0.22, y + 0.95, dz - 0.72)), M.chair);
      }
      // painéis de luz do escritório (apagam quando você sai)
      for (const dx of [-2.5, 2.5]) for (const dz of [6.8, 8.6]) { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.6, 1.65) }); this.officeMat.push(m);
        const p = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.03, 0.6), m); p.position.set(dx, y + h - 0.02, dz); p.layers.set(NOINK); R.add(p); }
      for (const dx of [-2.5, 2.5]) { const L = new THREE.PointLight("#eef2ff", 0, 9, 1.4); L.position.set(dx, y + h - 0.4, 7.6); R.add(L); this.officeL.push(L); }
      // as luzes do hall (corredor dos elevadores: ficam acesas, fracas)
      for (const hx of [-2.2, 2.2]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.02, 20), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.35, 1.1) })); m.position.set(hx, y + h - 0.01, 2.8); m.layers.set(NOINK); R.add(m);
        const L = new THREE.PointLight("#ffe6c4", 0, 7, 1.5); L.position.set(hx, y + h - 0.3, 2.8); R.add(L); this.hallL.push(L); }
      // o pilar com o interruptor, a planta, a placa de saída
      b.add(new THREE.CylinderGeometry(PILLAR.r, PILLAR.r, h, 24), M.pillar, at(PILLAR.x, y + h / 2, PILLAR.z));
      b.add(boxGeo(V(SWITCH[0] - 0.05, y + SWITCH[1] - 0.07, SWITCH[2] - 0.015), V(SWITCH[0] + 0.05, y + SWITCH[1] + 0.07, SWITCH[2] + 0.002)), M.switchP);
      b.add(new THREE.CylinderGeometry(0.22, 0.17, 0.42, 18), M.pot, at(-3.2, y + 0.21, 2.0));
      for (let i = 0; i < 7; i++) b.add(new THREE.SphereGeometry(0.22, 12, 8).scale(0.6, 1.4, 0.6), M.plant, at(-3.2 + Math.cos(i) * 0.12, y + 0.72 + (i % 3) * 0.18, 2.0 + Math.sin(i) * 0.12));
      { const ex = new THREE.Mesh(quad(V(-4.99, y + 2.4, 3.4), V(-4.99, y + 2.4, 2.6), V(-4.99, y + 2.7, 2.6), V(-4.99, y + 2.7, 3.4)), new THREE.MeshBasicMaterial({ map: exitTex(), color: new THREE.Color(1.3, 1.3, 1.3) })); ex.layers.set(NOINK); R.add(ex); }
    }

    // ---- as portas do pavimento (13 e 18): duas folhas cada, deslizam para os lados ----
    for (const k of [0, 5]) for (const s of [-1, 1]) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(DW + 0.02, DOOR.h, 0.03), M.steel); m.castShadow = true; R.add(m); this.landDoors.push({ m, floor: k, s });
    }
    // visores do lado de fora
    for (const k of [0, 5]) { const mt = new THREE.MeshBasicMaterial({ map: dispTex(13, null), color: new THREE.Color(1.4, 1.4, 1.4) }); this.dispOut.push(mt);
      const m = new THREE.Mesh(quad(V(DISP_OUT[0] - 0.22, k * FLOOR_H + DISP_OUT[1] - 0.11, WALL_Z + 0.035), V(DISP_OUT[0] + 0.22, k * FLOOR_H + DISP_OUT[1] - 0.11, WALL_Z + 0.035), V(DISP_OUT[0] + 0.22, k * FLOOR_H + DISP_OUT[1] + 0.11, WALL_Z + 0.035), V(DISP_OUT[0] - 0.22, k * FLOOR_H + DISP_OUT[1] + 0.11, WALL_Z + 0.035)), mt);
      m.layers.set(NOINK); R.add(m);
      b.add(boxGeo(V(DISP_OUT[0] - 0.26, k * FLOOR_H + DISP_OUT[1] - 0.14, WALL_Z), V(DISP_OUT[0] + 0.26, k * FLOOR_H + DISP_OUT[1] + 0.14, WALL_Z + 0.03)), M.dark);
      // botão de chamada ao lado da porta
      b.add(boxGeo(V(DOOR.x1 + 0.25, k * FLOOR_H + 1.0, WALL_Z), V(DOOR.x1 + 0.35, k * FLOOR_H + 1.2, WALL_Z + 0.02)), M.steelP); }
    b.build(R);

    // ---- a cabine (anda inteira com cy) ----
    { const c = new Batch(), { x0, x1, z0, z1, h } = CAB;
      c.add(quad(V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0), V(x0, 0, z0), 2, 2), M.cabFloor);
      c.add(quad(V(x0, h, z0), V(x1, h, z0), V(x1, h, z1), V(x0, h, z1)), M.steel);
      c.add(quad(V(x0, 0, z0), V(x1, 0, z0), V(x1, h, z0), V(x0, h, z0), 1, 1), M.steel);                       // fundo (virado para +z)
      c.add(quad(V(x0, 0, z1), V(x0, 0, z0), V(x0, h, z0), V(x0, h, z1), 1, 1), M.steel);                       // esquerda (virada para +x)
      c.add(quad(V(x1, 0, z0), V(x1, 0, z1), V(x1, h, z1), V(x1, h, z0), 1, 1), M.steel);                       // direita (virada para −x)
      // frente por dentro (virada para −z), com o vão da porta
      c.add(quad(V(DOOR.x0, 0, z1), V(x0, 0, z1), V(x0, h, z1), V(DOOR.x0, h, z1), 0.3, 1), M.steel);
      c.add(quad(V(x1, 0, z1), V(DOOR.x1, 0, z1), V(DOOR.x1, h, z1), V(x1, h, z1), 0.3, 1), M.steel);
      c.add(quad(V(DOOR.x1, DOOR.h, z1), V(DOOR.x0, DOOR.h, z1), V(DOOR.x0, h, z1), V(DOOR.x1, h, z1), 0.4, 0.2), M.steel);
      // a caixa da cabine por fora (vista do corredor quando a porta abre: o teto e as laterais)
      c.add(boxGeo(V(x0 - 0.04, h, z0 - 0.04), V(x1 + 0.04, h + 0.12, z1 + 0.04)), M.dark);
      // corrimão no fundo, rodapé
      c.add(new THREE.CylinderGeometry(0.02, 0.02, x1 - x0 - 0.2, 12).rotateZ(Math.PI / 2), M.rail, at(0, 0.92, z0 + 0.07));
      for (const sx of [x0 + 0.15, x1 - 0.15]) c.add(new THREE.CylinderGeometry(0.012, 0.012, 0.07, 8).rotateX(Math.PI / 2), M.rail, at(sx, 0.92, z0 + 0.035));
      c.add(boxGeo(V(x0, 0, z0), V(x1, 0.08, z0 + 0.012)), M.dark);
      // a botoeira (na parede direita, virada para −x), o interfone e o aviso colado na parede esquerda
      c.add(quad(V(PANEL.x - 0.007, PANEL.y0, PANEL.z0), V(PANEL.x - 0.007, PANEL.y0, PANEL.z1), V(PANEL.x - 0.007, PANEL.y1, PANEL.z1), V(PANEL.x - 0.007, PANEL.y1, PANEL.z0)), M.panel);
      c.add(boxGeo(V(PANEL.x - 0.004, PANEL.y0 - 0.02, PANEL.z0 - 0.02), V(PANEL.x, PANEL.y1 + 0.02, PANEL.z1 + 0.02)), M.steelP);
      c.add(quad(V(CAB.x0 + 0.004, 1.15, 0.6), V(CAB.x0 + 0.004, 1.15, 0.05), V(CAB.x0 + 0.004, 1.92, 0.05), V(CAB.x0 + 0.004, 1.92, 0.6)), M.notice);
      // o teto de luz
      this.cabPanel = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.55, 1.65) });
      const lp = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.02, 1.3), this.cabPanel); lp.position.set(0, h - 0.012, -0.15); lp.layers.set(NOINK); this.cab.add(lp);
      this.cabLight.position.set(0, h - 0.25, -0.15); this.cab.add(this.cabLight);
      c.build(this.cab);
      // o interfone (grade que treme) com o LED
      this.grille = new THREE.Mesh(quad(V(0, -0.09, -0.09), V(0, -0.09, 0.09), V(0, 0.09, 0.09), V(0, 0.09, -0.09)), M.grille); this.grille.rotation.y = 0; this.grille.position.set(GRILLE[0] - 0.006, GRILLE[1], GRILLE[2]);
      this.cab.add(this.grille);   // o quad já olha para −x (como a botoeira)
      this.grLed = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.2, 0.05, 0.04) });
      const led = new THREE.Mesh(new THREE.CircleGeometry(0.012, 12).rotateY(-Math.PI / 2), this.grLed); led.position.set(GRILLE[0] - 0.008, GRILLE[1] - 0.12, GRILLE[2]); led.layers.set(NOINK); this.cab.add(led);
      // os anéis acesos (térreo e fechar)
      const ring = () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.0185, 0.024, 28).rotateY(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.4, 0.4) })); m.layers.set(NOINK); this.cab.add(m); return m; };
      this.tLit = ring(); { const p = btnPos("T"); this.tLit.position.set(p[0] - 0.01, p[1], p[2]); }
      this.clLit = ring(); { const p = btnPos("><"); this.clLit.position.set(p[0] - 0.01, p[1], p[2]); }
      // o visor de dentro (em cima da porta, virado para −z)
      this.dispIn = new THREE.MeshBasicMaterial({ map: dispTex(13, null), color: new THREE.Color(1.4, 1.4, 1.4) });
      const di = new THREE.Mesh(quad(V(DISP_IN[0] + 0.2, DISP_IN[1] - 0.1, DISP_IN[2]), V(DISP_IN[0] - 0.2, DISP_IN[1] - 0.1, DISP_IN[2]), V(DISP_IN[0] - 0.2, DISP_IN[1] + 0.1, DISP_IN[2]), V(DISP_IN[0] + 0.2, DISP_IN[1] + 0.1, DISP_IN[2])), this.dispIn);
      di.layers.set(NOINK); this.cab.add(di);
      // as portas da cabine (duas folhas, na frente da parede da frente)
      for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(DW + 0.02, DOOR.h, 0.03), M.steel); m.castShadow = true; this.cab.add(m); this.cabDoors.push(m); }
      R.add(this.cab); }
    void rng;
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** portas, visores, botões, lâmpada, interfone, escritório, pelo tempo */
  private props(t: number) {
    const cy = cyAt(t), d = doorAt(t), floorK = Math.round(cy / FLOOR_H);
    this.cab.position.set(0, cy, 0);
    this.cabDoors.forEach((m, i) => { const s = i ? 1 : -1; m.position.set(s * (DW / 2 + DW * d), DOOR.h / 2, CAB.z1 + 0.03); });
    for (const L of this.landDoors) { const k = Math.abs(cy - L.floor * FLOOR_H) < 0.02 ? d : 0; L.m.position.set(L.s * (DW / 2 + DW * k), L.floor * FLOOR_H + DOOR.h / 2, LAND_Z); }
    const n = dispAt(t), ar = arrowAt(t), blink = ar && t > 39.5 ? Math.floor(t * 2.5) % 2 === 0 : true;
    this.dispIn.map = dispTex(n, blink ? ar : null);
    this.dispOut.forEach((m, i) => { m.map = dispTex(n, blink ? ar : null); m.color.setScalar(i === floorK || floorK === -1 ? 1.4 : 1.4); });
    this.tLit.visible = tLitAt(t); this.clLit.visible = closePressAt(t);
    const ic = intercomAt(t); this.grille.position.x = GRILLE[0] - 0.006 + (ic ? 0.0025 * Math.sin(t * 90) : 0);
    this.grLed.color.setRGB(ic ? 2.4 : 0.2, ic ? 0.3 : 0.05, ic ? 0.2 : 0.04);
    this.cabLight.intensity = 3.2; this.cabPanel.color.setRGB(1.5, 1.55, 1.65);
    const la = lampAt(t); this.lamp.intensity = 5.5 * la; this.lampMat.color.setRGB(0.25 + 2.0 * la, 0.22 + 1.7 * la, 0.18 + 1.1 * la);
    this.roomL.intensity = 5.0 + 1.5 * (-0.16 - endDoorAt(t)) / 0.3; this.endDoor.rotation.y = endDoorAt(t);
    const off = officeOn(t) ? 1 : 0;
    this.officeL.forEach((L) => (L.intensity = 8 * off)); this.officeMat.forEach((m) => m.color.setRGB(0.15 + 1.45 * off, 0.15 + 1.45 * off, 0.16 + 1.5 * off));
    this.monMat.forEach((m) => (m.emissiveIntensity = 0.35 + 0.5 * off));
    this.hallL.forEach((L) => (L.intensity = 3.2));
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS;
    const L = { ...lightAt(2) }, K = lookAt(2);
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.012; cam.far = 200; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look);
    cam.layers.enable(NOINK);
    // a luz pela zona onde a câmera está: cabine (fria e clara), corredor (escuro, quente), hall (neutro)
    const cy = cyAt(t), lp = V(cam.position.x, cam.position.y - cy, cam.position.z);
    const inCab = lp.x > CAB.x0 - 0.05 && lp.x < CAB.x1 + 0.05 && lp.z < CAB.z1 + 0.1 && lp.z > CAB.z0 - 0.05;
    const inHall = cy > Y18 - 0.5;
    if (inCab) { L.lit = [1.12, 1.12, 1.14]; L.shade = [0.2, 0.2, 0.24]; L.lift = [0.05, 0.05, 0.07]; L.charTint = [1.0, 0.98, 0.98]; L.sunI = 1.2; }
    else if (inHall) { L.lit = [1.0, 0.98, 0.94]; L.shade = [0.16, 0.16, 0.2]; L.lift = [0.04, 0.04, 0.06]; L.charTint = [0.98, 0.96, 0.95]; L.sunI = 1.0; }
    else { const la = lampAt(t); L.lit = [0.78 + 0.12 * la, 0.7 + 0.1 * la, 0.62 + 0.06 * la]; L.shade = [0.09, 0.07, 0.09]; L.lift = [0.03, 0.02, 0.03]; L.charTint = [0.95, 0.86, 0.8]; L.sunI = 0.35 + 0.35 * la; }
    // o "sol" é a luz de cima da zona (sombras de contato); direção quase vertical
    const sunDir = V(0.15, 1, 0.25).normalize();
    this.hemi.intensity = 0.22; this.sun.intensity = L.sunI;
    const Rr = 7;
    this.sun.position.copy(focus).addScaledVector(sunDir, 30); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 1; sc.far = 60; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(0, 0, 0); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    scene.fog = null; scene.background = new THREE.Color("#050506");
    this.props(t);
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    // ---- elenco ----
    const camInfo = { pos: cam.position, right };
    stageSetup("night", camInfo);
    const st: Stage = { places: [], fx: [] };
    ep26(camInfo, t, st);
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
    void untone;
    return focus;
  }
  reapply() { /* uma camada só */ }
}
