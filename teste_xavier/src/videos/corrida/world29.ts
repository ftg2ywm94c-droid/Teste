// Vídeo 29 "Seu motorista chegou": um mundo só, posado pelo tempo do vídeo (f29.ts). §14: objetos modelados (o sedã do Blender),
// materiais PBR (texturas CC0 do Poly Haven), HDRI de rua para os reflexos, árvores por impostores; só os personagens são desenhados.
// O bairro à noite: a rua (asfalto, eixo amarelo, meio-fio, calçada), casas com muro e portão (quase todas apagadas: 2 h da manhã),
// postes com luz de verdade (os mais perto da câmera acendem luzes reais, os outros só a lâmpada), a casa da festa (luzes coloridas),
// a sua casa (amarela, luz da varanda acesa), a curva em S e o posto 24 h: cobertura iluminada, bombas, a conveniência com o neon
// "INSCREVA-SE" (§12) e a viatura com o giroflex. O seu carro (interior, travas, retrovisor com os olhos do motorista, o celular),
// o carro prata (os faróis piscam e apagam) e a viatura são o mesmo sedã com materiais trocados.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";
import { Batch, boxGeo, V, Kit, quad } from "./build";
import { ctex, rng } from "./paint";
import { lightAt, lookAt } from "./lights";
import { TONE, CHAR, CLOUD, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep29 } from "./cast29";
import { FPS, camAt } from "./story";
import { CAR, WHEEL_R, WHEEL, MIRROR, PIN, PHONE_IN, PHONE_TILT, PHONE_OUT, PHONE_OUT_TILT, T_OUT, LANE, CURB_R, WALK, ROAD, S_EXIT, S_ROAD_END, SEG,
  HOUSE_S, POLICE_POS, carPose, carSpeed, sCar, sSilver, T_SILVER_BACK, silverPose, silverLights, lockAt, phoneAt, PhoneState, buzzAt, driverEyesAt, L2W, Pose, frameAt, toWorld, type V3, E, TW, TN, setTN, phoneAtN, doorAtN, MSG_SENT } from "./f29";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
let ASSETS: { imp: Record<string, Imp>; tex: Record<string, Tex>; env: THREE.Texture } | null = null;
const TEXS = ["asphalt_02", "concrete_pavement", "white_plaster_rough_02", "yellow_plaster", "red_brick_03", "clay_roof_tiles_02", "concrete_floor_02", "painted_plaster_wall", "metal_plate"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const gl = new GLTFLoader(), tl = new THREE.TextureLoader(), hl = new HDRLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    kitP = Promise.all([
      gl.loadAsync(staticFile("gps/carro27.glb")),
      fetch(staticFile("gps/env/impostores.json")).then((r) => r.json() as Promise<Record<string, { w: number; h: number; base: number }>>).then((meta) =>
        Promise.all(Object.entries(meta).filter(([n]) => n === "tree_small_02" || n === "island_tree_02" || n === "shrub_01" || n === "grass_medium_02").map(([n, m]) =>
          tl.loadAsync(staticFile(`gps/env/${n}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [n, { tex: t, ...m }] as const; })))),
      Promise.all(TEXS.map((n) => Promise.all([tex(`corrida/ph/${n}/${n}_diff_1k.jpg`, true), tex(`corrida/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`corrida/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hl.loadAsync(staticFile("corrida/ph/street_lamp/street_lamp_2k.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; }),
    ]).then(([car, ms, ts, env]) => {
      ASSETS = { imp: Object.fromEntries(ms), tex: Object.fromEntries(ts), env };
      const k: Kit = {}; car.scene.traverse((o) => { if (o.name === "carro" || o.name === "roda") k[o.name] = o; }); return k; });
  }
  return kitP;
};

const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
/** matriz de um ponto ao lado da rua (s, d), girada com a rua */
const atRoad = (s: number, d: number, y = 0, ry = 0) => { const q = ROAD.at(s), p = L2W([d, y, 0], q); return at(p[0], p[1], p[2], q.yaw + ry); };
const atPose = (q: Pose, x: number, y: number, z: number, ry = 0) => { const p = L2W([x, y, z], q); return at(p[0], p[1], p[2], q.yaw + ry); };

// ---------------- texturas desenhadas ----------------
/** o céu da cidade: escuro em cima, o brilho alaranjado da cidade no horizonte, poucas estrelas */
const skyTex = () => ctex("sky29", 2048, 1024, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, "#04060c"); gr.addColorStop(0.36, "#0b1020"); gr.addColorStop(0.47, "#2a2430"); gr.addColorStop(0.5, "#3a2c26"); gr.addColorStop(0.53, "#0b0b0e"); gr.addColorStop(1, "#050506");
  g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < 260; i++) { const y = r() * 380, a = 0.2 + r() * 0.5; g.fillStyle = `rgba(225,232,255,${a * (1 - y / 420)})`; g.fillRect(r() * 2048, y, r() < 0.1 ? 2 : 1, r() < 0.1 ? 2 : 1); }
  for (let i = 0; i < 10; i++) { const x = r() * 2048, y = 330 + r() * 150, w = 250 + r() * 420; const cg = g.createRadialGradient(x, y, 0, x, y, w); cg.addColorStop(0, "rgba(70,56,60,0.35)"); cg.addColorStop(1, "rgba(70,56,60,0)"); g.fillStyle = cg; g.fillRect(x - w, y - w / 3, 2 * w, w / 1.5); }
});
/** janelas: acesa (quente, com cortina) ou apagada (vidro escuro com reflexo) */
const winTex = (lit: number) => ctex(`win29_${lit}`, 128, 160, (g, r) => {
  if (lit) { const gr = g.createLinearGradient(0, 0, 0, 160); gr.addColorStop(0, lit === 2 ? "#c46cff" : "#ffd59a"); gr.addColorStop(1, lit === 2 ? "#5a2aff" : "#e09a52"); g.fillStyle = gr; g.fillRect(0, 0, 128, 160);
    g.fillStyle = "rgba(60,30,20,0.45)"; g.fillRect(0, 0, 34, 160); g.fillRect(94, 0, 34, 160); }
  else { g.fillStyle = "#0b0e14"; g.fillRect(0, 0, 128, 160); g.fillStyle = "rgba(120,140,170,0.12)"; g.beginPath(); g.moveTo(20, 0); g.lineTo(60, 0); g.lineTo(10, 160); g.lineTo(0, 160); g.lineTo(0, 30); g.fill(); }
  g.strokeStyle = "#202226"; g.lineWidth = 8; g.strokeRect(4, 4, 120, 152); g.lineWidth = 5; g.beginPath(); g.moveTo(64, 4); g.lineTo(64, 156); g.moveTo(4, 80); g.lineTo(124, 80); g.stroke();
  for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.12})`; g.fillRect(r() * 128, r() * 160, 2, 2); }
});
/** portão de grade (ferro pintado, barras verticais) com alfa */
const gateTex = () => ctex("gate29", 256, 128, (g) => {
  g.clearRect(0, 0, 256, 128); g.fillStyle = "#1c1d20";
  for (let x = 4; x < 256; x += 14) g.fillRect(x, 0, 5, 128);
  g.fillRect(0, 0, 256, 8); g.fillRect(0, 60, 256, 6); g.fillRect(0, 120, 256, 8);
});
/** a fachada da conveniência: "CONVENIÊNCIA 24H" */
const storeSignTex = () => ctex("store29", 1024, 128, (g) => {
  g.fillStyle = "#f4f4f0"; g.fillRect(0, 0, 1024, 128); g.fillStyle = "#1f6f4a"; g.fillRect(0, 100, 1024, 28);
  g.font = "800 72px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#1a3d2c"; g.fillText("CONVENIÊNCIA 24H", 512, 54);
});
/** o neon "INSCREVA-SE" (§12): tubos amarelos com o sino, sobre fundo transparente */
const neonTex = () => ctex("neon29", 1024, 256, (g) => {
  g.clearRect(0, 0, 1024, 256);
  g.font = "800 150px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  g.shadowColor = "#ffd23a"; g.shadowBlur = 28; g.lineWidth = 9; g.strokeStyle = "#ffe27a"; g.strokeText("INSCREVA-SE", 560, 132);
  g.shadowBlur = 0; g.lineWidth = 3; g.strokeStyle = "#fffbe6"; g.strokeText("INSCREVA-SE", 560, 132);
  const bx = 70, by = 128; g.shadowColor = "#ffd23a"; g.shadowBlur = 24; g.strokeStyle = "#ffe27a"; g.lineWidth = 8; g.beginPath(); g.moveTo(bx - 40, by + 34); g.quadraticCurveTo(bx - 30, by + 20, bx - 30, by - 6); g.arc(bx, by - 6, 30, Math.PI, 0); g.quadraticCurveTo(bx + 30, by + 20, bx + 40, by + 34); g.closePath(); g.stroke(); g.beginPath(); g.arc(bx, by + 46, 9, 0, 7); g.stroke();
});
/** o totem do posto (sem marca): "POSTO 24H" e os preços */
const totemTex = () => ctex("totem29", 256, 640, (g) => {
  g.fillStyle = "#16301f"; g.fillRect(0, 0, 256, 640); g.fillStyle = "#f2f2ec"; g.fillRect(12, 12, 232, 170);
  g.fillStyle = "#1f6f4a"; g.font = "800 64px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("POSTO", 128, 70); g.fillText("24H", 128, 140);
  const rows: [string, string][] = [["GASOLINA", "6,29"], ["ETANOL", "4,19"], ["DIESEL", "6,09"]];
  rows.forEach(([n, p], i) => { const y = 240 + i * 120; g.fillStyle = "#0a0a0a"; g.fillRect(16, y, 224, 100); g.fillStyle = "#cfd6cf"; g.font = "600 24px Poppins, sans-serif"; g.fillText(n, 128, y + 24); g.fillStyle = "#ff4a3a"; g.font = "bold 52px 'Courier New', monospace"; g.fillText(p, 128, y + 68); });
});
/** a porta da viatura: "POLÍCIA" genérico, sem brasão */
const policeTex = () => ctex("pol29", 512, 128, (g) => {
  g.clearRect(0, 0, 512, 128); g.fillStyle = "#14243f"; g.fillRect(0, 70, 512, 22);
  g.font = "800 58px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#14243f"; g.fillText("POLÍCIA", 256, 38);
});
/** a tela do celular (app de corrida genérico, modo escuro, amarelo do canal) */
const phoneTex = (s: PhoneState) => ctex(`ph29_${s.mode}_${s.clock}_${s.n ?? 0}`, 360, 760, (g) => {
  const W = 360, H = 760;
  g.fillStyle = s.mode === "dark" ? "#040405" : "#121318"; g.fillRect(0, 0, W, H);
  if (s.mode === "dark") { g.fillStyle = "rgba(120,130,150,0.08)"; g.beginPath(); g.moveTo(40, 0); g.lineTo(140, 0); g.lineTo(30, H); g.lineTo(0, H); g.lineTo(0, 120); g.fill(); return; }
  g.fillStyle = "#e6e8ee"; g.font = "600 20px Poppins, sans-serif"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(s.clock, 22, 22);
  g.fillRect(W - 60, 14, 30, 14); g.fillRect(W - 29, 18, 3, 6); for (let i = 0; i < 4; i++) g.fillRect(W - 110 + i * 9, 28 - (i + 1) * 4, 6, (i + 1) * 4);
  if (s.mode === "arrived") {
    // o mapa pequeno com o pino
    g.fillStyle = "#1b1e26"; g.fillRect(0, 44, W, 300); g.strokeStyle = "#2b303c"; g.lineWidth = 14;
    for (const y of [110, 220, 300]) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y + 20); g.stroke(); } for (const x of [90, 250]) { g.beginPath(); g.moveTo(x, 44); g.lineTo(x - 30, 344); g.stroke(); }
    g.fillStyle = "#ffd23a"; g.beginPath(); g.arc(180, 190, 18, Math.PI, 0); g.lineTo(180, 232); g.closePath(); g.fill(); g.fillStyle = "#121318"; g.beginPath(); g.arc(180, 190, 7, 0, 7); g.fill();
    g.fillStyle = "#121318"; g.fillRect(0, 330, W, H - 330);
    g.fillStyle = "#ffd23a"; g.font = "800 40px Poppins, sans-serif"; g.textAlign = "left"; g.fillText("Seu motorista", 24, 384); g.fillText("chegou", 24, 430);
    g.fillStyle = "#9aa1ae"; g.font = "500 20px Poppins, sans-serif"; g.fillText("Encontre-o no local de embarque", 24, 470);
    // o carro e a placa
    g.fillStyle = "#1d2029"; g.fillRect(16, 496, W - 32, 128);
    g.fillStyle = "#c9ccd2"; g.beginPath(); g.moveTo(34, 580); g.lineTo(46, 548); g.lineTo(80, 538); g.lineTo(112, 548); g.lineTo(128, 580); g.closePath(); g.fill(); g.fillStyle = "#111"; g.beginPath(); g.arc(54, 582, 9, 0, 7); g.arc(110, 582, 9, 0, 7); g.fill();
    g.fillStyle = "#e6e8ee"; g.font = "700 24px Poppins, sans-serif"; g.fillText("Sedã prata", 146, 534);
    g.fillStyle = "#f4f4f0"; g.fillRect(146, 556, 170, 44); g.fillStyle = "#1d3f8f"; g.fillRect(146, 556, 170, 10);
    g.fillStyle = "#111"; g.font = "bold 28px 'Courier New', monospace"; g.textAlign = "center"; g.fillText("RXP4F27", 231, 586);
    g.textAlign = "left"; g.fillStyle = "#e6e8ee"; g.font = "600 22px Poppins, sans-serif"; g.fillText("Marcos  ★ 4,9", 24, 660);
    g.fillStyle = "#2a2e38"; g.fillRect(16, 690, 156, 50); g.fillRect(188, 690, 156, 50); g.fillStyle = "#e6e8ee"; g.font = "600 20px Poppins, sans-serif"; g.textAlign = "center"; g.fillText("Ligar", 94, 716); g.fillText("Mensagem", 266, 716);
  } else {
    g.fillStyle = "#1a1c23"; g.fillRect(0, 44, W, 76); g.fillStyle = "#3a3f4c"; g.beginPath(); g.arc(46, 82, 22, 0, 7); g.fill();
    g.fillStyle = "#e6e8ee"; g.font = "700 22px Poppins, sans-serif"; g.textAlign = "left"; g.fillText("Marcos", 80, 72); g.fillStyle = "#9aa1ae"; g.font = "500 17px Poppins, sans-serif"; g.fillText("seu motorista · Sedã prata", 80, 98);
    const bub = (y: number, txt: string, hh: string, big: boolean) => { g.font = `${big ? 700 : 500} ${big ? 30 : 22}px Poppins, sans-serif`; const w = Math.min(300, g.measureText(txt).width + 40);
      g.fillStyle = big ? "#ffd23a" : "#2a2e38"; g.beginPath(); g.roundRect(20, y, w, big ? 64 : 52, 18); g.fill(); g.fillStyle = big ? "#121318" : "#e6e8ee"; g.textAlign = "left"; g.fillText(txt, 40, y + (big ? 33 : 27));
      g.fillStyle = "#7d8494"; g.font = "500 15px Poppins, sans-serif"; g.fillText(hh, 24 + w - 50, y + (big ? 80 : 68)); };
    if (s.mode === "cards") {
      // storyboard cena 8: o que quem aceitou a corrida sabe, um cartão por palavra (nome, festa, rua)
      g.fillStyle = "#121318"; g.fillRect(0, 44, W, H - 44);
      g.fillStyle = "#e6e8ee"; g.font = "700 26px Poppins, sans-serif"; g.textAlign = "left"; g.fillText("Marcos aceitou", 24, 92); g.fillText("sua corrida", 24, 126);
      const card = (k: number, label: string, val: string) => { const y = 170 + k * 170; g.fillStyle = "#1f2330"; g.beginPath(); g.roundRect(18, y, W - 36, 140, 22); g.fill();
        g.fillStyle = "#ffd23a"; g.beginPath(); g.arc(70, y + 70, 30, 0, 7); g.fill(); g.fillStyle = "#121318"; g.font = "800 30px Poppins, sans-serif"; g.textAlign = "center"; g.fillText(String(k + 1), 70, y + 72);
        g.textAlign = "left"; g.fillStyle = "#9aa1ae"; g.font = "600 20px Poppins, sans-serif"; g.fillText(label, 120, y + 50); g.fillStyle = "#ffffff"; g.font = "800 34px Poppins, sans-serif"; g.fillText(val, 120, y + 94); };
      const n = s.n ?? 0; if (n > 0) card(0, "PASSAGEIRO", "Seu nome"); if (n > 1) card(1, "EMBARQUE", "A festa"); if (n > 2) card(2, "DESTINO", "Sua rua");
      return;
    }
    bub(170, "Cheguei! Tô na frente da festa", "02:00", false);
    // a sua mensagem (à direita): digitando ou enviada
    const mine = (y: number, txt: string, cursor: boolean) => { g.font = "600 22px Poppins, sans-serif"; const w = Math.min(320, g.measureText(txt).width + 44);
      g.fillStyle = "#3d6fe0"; g.beginPath(); g.roundRect(W - 20 - w, y, w, 52, 18); g.fill(); g.fillStyle = "#ffffff"; g.textAlign = "left"; g.fillText(txt + (cursor ? "|" : ""), W - w, y + 27); };
    if (s.mode === "typing") { const t = MSG_SENT.slice(0, s.n ?? 1); g.fillStyle = "#1a1c23"; g.fillRect(0, H - 90, W, 90); g.fillStyle = "#2a2e38"; g.beginPath(); g.roundRect(14, H - 74, W - 28, 56, 26); g.fill();
      g.fillStyle = "#ffffff"; g.font = "500 22px Poppins, sans-serif"; g.textAlign = "left"; g.fillText(t + "|", 34, H - 45); return; }
    mine(260, MSG_SENT, false);
    if (s.mode === "msg") { g.font = "800 27px Poppins, sans-serif"; const w = 322; g.fillStyle = "#ffd23a"; g.beginPath(); g.roundRect(20, 350, w, 70, 18); g.fill();
      g.fillStyle = "#121318"; g.textAlign = "left"; g.fillText("Tô logo atrás de vocês.", 36, 386); g.fillStyle = "#7d8494"; g.font = "500 15px Poppins, sans-serif"; g.fillText(s.clock, 300, 438); }
  }
});
/** storyboard cena 7: o velocímetro (o ponteiro sobe com a velocidade do carro) */
const instTex = (kmh: number) => ctex(`inst29_${kmh}`, 256, 80, (gg) => { gg.fillStyle = "#050608"; gg.fillRect(0, 0, 256, 80); gg.strokeStyle = "#ffcf5a"; gg.lineWidth = 3;
  for (const cx of [70, 186]) { gg.beginPath(); gg.arc(cx, 56, 32, Math.PI, 0); gg.stroke(); for (let k = 0; k <= 6; k++) { const a = Math.PI + k * Math.PI / 6; gg.beginPath(); gg.moveTo(cx + 26 * Math.cos(a), 56 + 26 * Math.sin(a)); gg.lineTo(cx + 32 * Math.cos(a), 56 + 32 * Math.sin(a)); gg.stroke(); } }
  const a = Math.PI + Math.min(1, kmh / 120) * Math.PI; gg.strokeStyle = "#ff5a3a"; gg.lineWidth = 4; gg.beginPath(); gg.moveTo(70, 56); gg.lineTo(70 + 28 * Math.cos(a), 56 + 28 * Math.sin(a)); gg.stroke();
  gg.fillStyle = "#ffe9b0"; gg.font = "700 18px Poppins, sans-serif"; gg.textAlign = "center"; gg.fillText(String(kmh), 70, 74); gg.strokeStyle = "#ffcf5a"; gg.lineWidth = 4; gg.beginPath(); gg.moveTo(186, 56); gg.lineTo(186 - 22, 56 - 16); gg.stroke(); });
/** o espelho interno: a faixa do rosto do motorista (aba do boné, sobrancelhas, olhos), no traço dos personagens */
const mirrorTex = (look: number, blink: boolean) => ctex(`mir29_${look}_${blink ? 1 : 0}`, 512, 150, (g) => {
  g.fillStyle = "#07080b"; g.fillRect(0, 0, 512, 150);
  const gr = g.createLinearGradient(0, 0, 512, 0); gr.addColorStop(0, "#1a1e28"); gr.addColorStop(1, "#0b0d12"); g.fillStyle = gr; g.fillRect(0, 0, 512, 150);
  g.fillStyle = "#9c7353"; g.beginPath(); g.ellipse(250, 120, 190, 110, 0, 0, 7); g.fill();                                // o rosto (pele à meia-luz)
  g.fillStyle = "rgba(60,90,160,0.18)"; g.fillRect(0, 0, 512, 150);                                                        // luz fria da rua
  g.fillStyle = "#15161a"; g.beginPath(); g.moveTo(40, 0); g.lineTo(470, 0); g.lineTo(450, 34); g.quadraticCurveTo(250, 52, 60, 34); g.closePath(); g.fill();   // a aba do boné
  g.strokeStyle = "#0a0a0c"; g.lineCap = "round";
  for (const [ex, sgn] of [[170, -1], [330, 1]] as [number, number][]) {
    g.lineWidth = 11; g.beginPath(); g.moveTo(ex - 46, 56 + (sgn < 0 ? 4 : -2)); g.lineTo(ex + 40, 62 + (sgn < 0 ? -4 : 6)); g.stroke();       // sobrancelha franzida
    if (blink) { g.lineWidth = 6; g.beginPath(); g.moveTo(ex - 34, 94); g.quadraticCurveTo(ex, 102, ex + 34, 94); g.stroke(); continue; }
    g.fillStyle = "#e9e4da"; g.beginPath(); g.ellipse(ex, 94, 36, 18, 0, 0, 7); g.fill();
    const px = ex + (look ? 0 : -22), py = look ? 96 : 92; g.fillStyle = "#2a1a10"; g.beginPath(); g.arc(px, py, 13, 0, 7); g.fill(); g.fillStyle = "#050505"; g.beginPath(); g.arc(px, py, 6, 0, 7); g.fill();
    g.fillStyle = "#ffffff"; g.beginPath(); g.arc(px + 5, py - 5, 3.5, 0, 7); g.fill();
    g.lineWidth = 5; g.beginPath(); g.ellipse(ex, 94, 36, 18, 0, 0, 7); g.stroke();
  }
  g.fillStyle = "rgba(255,255,255,0.06)"; g.beginPath(); g.moveTo(330, 0); g.lineTo(380, 0); g.lineTo(300, 150); g.lineTo(250, 150); g.fill();    // reflexo no vidro
});

type CarParts = { g: THREE.Group; body: THREE.Group; wheels: THREE.Object3D[]; heads: THREE.MeshBasicMaterial; tail: THREE.MeshBasicMaterial; spots: THREE.SpotLight[] };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private me!: CarParts; private silver!: CarParts; private police!: CarParts;
  private phoneMat!: THREE.MeshBasicMaterial; private phone = new THREE.Group(); private mirrorMat!: THREE.MeshBasicMaterial;
  private pins: THREE.Object3D[] = [];
  private door = new THREE.Group(); private doorHole!: THREE.Mesh; private instMat!: THREE.MeshBasicMaterial;   // storyboard: a porta que abre (cena 10) e o velocímetro (cena 7)
  private silRim = new THREE.SpotLight("#6f9bff", 0, 16, 0.7, 0.6, 1.2); private fillL = new THREE.PointLight("#8f8cff", 0, 3.2, 1.2);
  /** teste de luz 2 (05/12/2026): luzes de reforço só nos 3 planos bloqueados (tempo novo), no referencial do carro */
  private boost: { L: THREE.PointLight | THREE.SpotLight; a: number; b: number; I: number; p: V3; q?: V3 }[] = [
    { L: new THREE.PointLight("#ffb866", 0, 16, 1.1), a: 20.5, b: 22.7, I: 55, p: [2.4, 3.8, -0.8] },
    { L: new THREE.SpotLight("#ffcf94", 0, 24, 1.2, 0.6, 1.0), a: 20.5, b: 22.7, I: 220, p: [3.0, 4.2, 0.0], q: [7.0, 2.5, 8.0] },   // cena 5 casa: a fachada da casa                       // cena 5 casa: a luz amarela do poste, desde 21,0 s
    { L: new THREE.SpotLight("#ffc68a", 0, 14, 1.0, 0.6, 1.1), a: 22.5, b: 24.1, I: 90, p: [1.4, 4.0, 0.3], q: [3.2, 0.2, 1.4] },   // cena 6 travas: fachada e chão do lado de fora
    { L: new THREE.PointLight("#9a92ff", 0, 1.6, 1.0), a: 22.5, b: 24.1, I: 1.2, p: [0.5, 0.5, 1.05] },   // aprovado: versão natural (41/44%) com o brilho azul pela metade
    { L: new THREE.SpotLight("#ffc68a", 0, 6, 0.7, 0.6, 1.0), a: 22.5, b: 24.1, I: 30, p: [1.7, 2.3, 1.3], q: [0.78, 0.7, 1.2] },   // cena 6 travas: luz da rua entrando pela janela no forro da porta                    // cena 6 travas: preenchimento perto da porta
    { L: new THREE.PointLight("#ffc27a", 0, 16, 1.1), a: 34.5, b: 36.3, I: 60, p: [-2.6, 4.2, -2.2] },                      // cena 7 acelera: luz de rua
    { L: new THREE.SpotLight("#7fa8ff", 0, 12, 0.8, 0.5, 1.1), a: 34.5, b: 36.3, I: 45, p: [-0.6, 2.2, 4.6], q: [0, 0.8, 0] },   // cena 7 acelera: recorte azul atrás do carro
  ];   // recorte azul do prata (cenas 6 e 7); preenchimento azul-roxo no carro
  private phoneL = new THREE.PointLight("#bcd0ff", 0, 0.8, 2);
  private lamps: THREE.Vector3[] = []; private lampL: THREE.SpotLight[] = [];
  private barMats: THREE.MeshBasicMaterial[] = []; private barL: THREE.PointLight[] = [];
  private sky!: THREE.Mesh;
  private kit: Kit;

  constructor(kit: Kit) {
    this.kit = kit;
    const R = this.root, A = ASSETS!;
    this.hemi = new THREE.HemisphereLight("#6f7fb0", "#1c1a18", 0.25);
    this.sun = new THREE.DirectionalLight("#aebcff", 0.35); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.hemi, this.sun, this.sun.target);

    const pbr = (key: string, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ map: A.tex[key].map, normalMap: A.tex[key].nor, roughnessMap: A.tex[key].rough, roughness: 1, ...ex });
    const M = {
      road: pbr("asphalt_02", { color: new THREE.Color(0.62, 0.62, 0.64) }),
      walk: pbr("concrete_pavement", { color: new THREE.Color(0.7, 0.7, 0.68) }),
      curb: new THREE.MeshStandardMaterial({ color: "#8d8a84", roughness: 0.9 }),
      lineY: new THREE.MeshStandardMaterial({ color: "#c9982a", roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2 }),
      lineW: new THREE.MeshStandardMaterial({ color: "#d2d2cc", roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2 }),
      ground: new THREE.MeshStandardMaterial({ color: "#1b1d16", roughness: 1 }),
      walls: [pbr("white_plaster_rough_02", { color: new THREE.Color(0.85, 0.84, 0.8) }), pbr("yellow_plaster", { color: new THREE.Color(0.95, 0.88, 0.7) }), pbr("painted_plaster_wall", { color: new THREE.Color(0.7, 0.8, 0.78) }),
        pbr("red_brick_03", { color: new THREE.Color(0.8, 0.75, 0.72) }), pbr("white_plaster_rough_02", { color: new THREE.Color(0.85, 0.66, 0.6) })],
      muro: pbr("white_plaster_rough_02", { color: new THREE.Color(0.62, 0.62, 0.6) }),
      roof: pbr("clay_roof_tiles_02", { color: new THREE.Color(0.8, 0.7, 0.66) }),
      slab: new THREE.MeshStandardMaterial({ color: "#4a4844", roughness: 0.95 }),
      court: pbr("concrete_floor_02", { color: new THREE.Color(0.82, 0.82, 0.8) }),
      metal: new THREE.MeshStandardMaterial({ color: "#7a7e84", roughness: 0.45, metalness: 0.8 }),
      dark: new THREE.MeshStandardMaterial({ color: "#1b1c1f", roughness: 0.7 }),
      pole: new THREE.MeshStandardMaterial({ color: "#6d6f72", roughness: 0.6, metalness: 0.5 }),
      white: new THREE.MeshStandardMaterial({ color: "#e4e4de", roughness: 0.6 }),
      green: new THREE.MeshStandardMaterial({ color: "#1f6f4a", roughness: 0.5 }),
      gate: new THREE.MeshStandardMaterial({ map: gateTex(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.6, metalness: 0.5 }),
    };
    const W0 = new THREE.MeshBasicMaterial({ map: winTex(0) }), W1 = new THREE.MeshBasicMaterial({ map: winTex(1), color: new THREE.Color(1.4, 1.3, 1.2) }), W2 = new THREE.MeshBasicMaterial({ map: winTex(2), color: new THREE.Color(1.6, 1.4, 1.8) });
    const b = new Batch(), r = rng(2929);

    // ---- chão, rua (fitas ao longo do caminho), eixo amarelo, meio-fio, calçadas ----
    b.add(quad(V(-400, -0.04, 400), V(800, -0.04, 400), V(800, -0.04, -700), V(-400, -0.04, -700), 120, 110), M.ground);
    const ribbon = (s0: number, s1: number, d0: number, d1: number, y: number, mat: THREE.Material, uv = 3.5, ds = 1.0) => {
      const pos: number[] = [], nor: number[] = [], uvs: number[] = [];
      for (let s = s0; s < s1 - 1e-6; s += ds) { const sb = Math.min(s1, s + ds), qa = ROAD.at(s), qb = ROAD.at(sb);
        const a0 = L2W([d0, y, 0], qa), a1 = L2W([d1, y, 0], qa), b0 = L2W([d0, y, 0], qb), b1 = L2W([d1, y, 0], qb);
        for (const p of [a0, a1, b1, a0, b1, b0]) pos.push(...p); for (let k = 0; k < 6; k++) nor.push(0, 1, 0);
        uvs.push(d0 / uv, s / uv, d1 / uv, s / uv, d1 / uv, sb / uv, d0 / uv, s / uv, d1 / uv, sb / uv, d0 / uv, sb / uv); }
      const gg = new THREE.BufferGeometry(); gg.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); gg.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); gg.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
      b.add(gg, mat); };
    const S0 = ROAD.s0, S1 = S_ROAD_END - 20, EX0 = S_EXIT - 3, EX1 = S_EXIT + 34;
    const LEFT = -2 * LANE - CURB_R;   // a borda esquerda da rua (d = −5,25)
    ribbon(S0, S1, LEFT, CURB_R, 0, M.road, 4);
    for (let s = S0; s < S1; s += 9) ribbon(s, s + 4, -LANE - 0.06, -LANE + 0.06, 0.004, M.lineY, 1, 1);                // eixo tracejado
    for (const [a, c] of [[S0, EX0], [EX1, S1]]) { ribbon(a, c, CURB_R, CURB_R + 0.16, 0.15, M.curb, 1); ribbon(a, c, CURB_R + 0.16, CURB_R + WALK, 0.15, M.walk, 2.5); }
    ribbon(S0, S1, LEFT - 0.16, LEFT, 0.15, M.curb, 1); ribbon(S0, S1, LEFT - WALK, LEFT - 0.16, 0.15, M.walk, 2.5);
    // a face do meio-fio
    const curbFace = (s0: number, s1: number, d: number) => { for (let s = s0; s < s1; s += 1) { const a = L2W([d, 0, 0], ROAD.at(s)), c = L2W([d, 0, 0], ROAD.at(Math.min(s1, s + 1)));
      b.add(quad(V(a[0], 0, a[2]), V(c[0], 0, c[2]), V(c[0], 0.15, c[2]), V(a[0], 0.15, a[2])), M.curb); } };
    curbFace(S0, EX0, CURB_R); curbFace(EX1, S1, CURB_R); curbFace(S0, S1, LEFT);

    // ---- os lotes: muro com portão, a casa atrás (1 ou 2 andares), telhado; quase tudo apagado ----
    const lotSkip = (s: number, side: number) => (side > 0 && s > SEG.turn - 14 && s < SEG.turnEnd + 2) || (side > 0 && s > EX0 - 10 && s < EX1 + 4) || (side > 0 && Math.abs(s - HOUSE_S) < 6) || (side > 0 && s > -18 && s < -4);
    const lot = (s: number, side: number, wid: number, opt: { wall?: THREE.Material; lit?: number; two?: boolean; party?: boolean; mh?: number } = {}) => {
      const dWalk = side > 0 ? CURB_R + WALK : LEFT - WALK, yaw = side > 0 ? 0 : Math.PI;   // a casa olha para a rua
      const m = atRoad(s, dWalk, 0.15, side > 0 ? 0 : Math.PI);   // origem no limite do lote; +x local = para dentro do lote (side>0: +d)
      const T = (x: number, y: number, z: number) => m.clone().multiply(new THREE.Matrix4().makeTranslation(x, y, z));
      void yaw;
      const hw = wid / 2, two = opt.two ?? r() < 0.35, h = two ? 5.8 : 3.0, dep = 8 + r() * 3, set = 2.5 + r() * 1.5, wall = opt.wall ?? M.walls[Math.floor(r() * M.walls.length)];
      // muro (frente), com o vão do portão
      const mh = opt.mh ?? 1.8 + r() * 0.5, gw = 3.0, gx = -hw + 1 + r() * (wid - gw - 2);
      b.add(boxGeo(V(0, 0, -hw), V(0.18, mh, gx), 1), M.muro, T(0, 0, 0)); b.add(boxGeo(V(0, 0, gx + gw), V(0.18, mh, hw), 1), M.muro, T(0, 0, 0));
      b.add(new THREE.PlaneGeometry(gw, mh - 0.1).rotateY(Math.PI / 2).translate(0.09, (mh - 0.1) / 2, gx + gw / 2), M.gate, T(0, 0, 0));
      b.add(boxGeo(V(0, 0, -hw), V(dep + set + 2, 1.9, -hw + 0.15), 1), M.muro, T(0, 0, 0));                                  // muro lateral
      // a casa
      b.add(boxGeo(V(set, 0, -hw + 0.6), V(set + dep, h, hw - 0.6), 1.5), wall, T(0, 0, 0));
      // janelas e porta na fachada (x = set − 0,01, olhando para a rua)
      const nWin = Math.max(1, Math.floor((wid - 2) / 3)), floors = two ? 2 : 1;
      for (let f = 0; f < floors; f++) for (let i = 0; i < nWin; i++) { const z = -hw + 1.6 + (i + 0.5) * ((wid - 3.2) / nWin), y = 1.0 + f * 2.8;
        const lit = opt.party ? 2 : (opt.lit ?? (r() < 0.12 ? 1 : 0)), mat = lit === 2 ? W2 : lit ? W1 : W0;
        b.add(quad(V(set - 0.01, y, z + 0.6), V(set - 0.01, y, z - 0.6), V(set - 0.01, y + 1.3, z - 0.6), V(set - 0.01, y + 1.3, z + 0.6)), mat, T(0, 0, 0)); }
      // telhado: de telha (duas águas) ou laje com platibanda
      if (r() < 0.6) { const rh = 1.6, x0 = set - 0.4, x1 = set + dep + 0.4, zc = 0, z0 = -hw + 0.3, z1 = hw - 0.3;
        b.add(quad(V(x0, h, z1), V(x0, h, z0), V((x0 + x1) / 2, h + rh, z0), V((x0 + x1) / 2, h + rh, z1), 3, 2), M.roof, T(0, 0, 0));
        b.add(quad(V(x1, h, z0), V(x1, h, z1), V((x0 + x1) / 2, h + rh, z1), V((x0 + x1) / 2, h + rh, z0), 3, 2), M.roof, T(0, 0, 0)); void zc; }
      else b.add(boxGeo(V(set - 0.1, h, -hw + 0.5), V(set + dep + 0.1, h + 0.5, hw - 0.5), 1.5), wall, T(0, 0, 0));
      return { T, set, hw, h };
    };
    for (const side of [1, -1]) for (let s = S0 + 10; s < S1 - 10;) { const wid = 9 + r() * 4; const sc = s + wid / 2;
      if (!lotSkip(sc, side) && !(side < 0 && sc > SEG.turn - 4 && sc < SEG.turn + 2)) lot(sc, side, wid); s += wid; }
    // a casa da festa (à direita, logo atrás do ponto de partida): janelas roxas, luzes coloridas no quintal, varal de lâmpadas no muro
    { const P = lot(-11, 1, 12, { two: true, party: true, wall: M.walls[2] });
      const bulbs = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.8, 1.0) }), bulbs2 = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 0.8, 1.8) });
      for (let i = 0; i < 24; i++) b.add(new THREE.SphereGeometry(0.05, 8, 6), i % 2 ? bulbs : bulbs2, P.T(0.1, 2.15 + 0.08 * Math.sin(i * 0.8), -5.6 + i * 0.47));
      for (const [col, z] of [["#ff3ad0", -2.5], ["#3ad6ff", 3.0]] as [string, number][]) { const L = new THREE.PointLight(col, 18, 14, 1.6); L.applyMatrix4(P.T(1.8, 2.2, z)); R.add(L); } }
    // a sua casa (à direita, logo depois da esquina): amarela, a luz da varanda acesa, o número
    { const P = lot(HOUSE_S, 1, 11, { two: false, lit: 1, wall: M.walls[1], mh: 1.0 });
      const lampM = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.7, 1.45, 1.0) });   // menos brilho: o desfoque virava um clarão atrás das cabeças
      b.add(new THREE.SphereGeometry(0.09, 10, 8), lampM, P.T(P.set - 0.2, 2.4, 1.6));
      const L = new THREE.PointLight("#ffd7a0", 9, 9, 1.6); L.applyMatrix4(P.T(P.set - 0.5, 2.3, 1.6)); R.add(L);
      b.add(quad(V(P.set - 0.02, 0, 2.3), V(P.set - 0.02, 0, 1.2), V(P.set - 0.02, 2.1, 1.2), V(P.set - 0.02, 2.1, 2.3)), M.dark, P.T(0, 0, 0)); }   // a porta

    // ---- postes (do lado direito, a cada 31 m; braço sobre a rua) ----
    for (let s = S0 + 12; s < S1; s += 31) { const q = ROAD.at(s), base = L2W([CURB_R + 0.45, 0.15, 0], q), head = L2W([-0.6, 7.4, 0], q);
      if (s > EX0 - 3 && s < EX1) continue;
      b.add(new THREE.CylinderGeometry(0.07, 0.11, 7.6, 8), M.pole, at(base[0], 3.95, base[2]));
      b.add(boxGeo(V(-0.03, -0.03, 0), V(0.03, 0.03, 1)), M.pole, (() => { const a = L2W([CURB_R + 0.45, 7.6, 0], q), dx = head[0] - a[0], dz = head[2] - a[2], len = Math.hypot(dx, dz);
        return new THREE.Matrix4().makeRotationY(Math.atan2(dx, dz)).multiply(new THREE.Matrix4().makeScale(1, 1, len)).setPosition(a[0], 7.6, a[2]); })());
      const hm = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.1, 0.22), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.0, 1.7, 1.25) })); hm.position.set(head[0], 7.4, head[2]); hm.rotation.y = q.yaw; hm.layers.set(NOINK); R.add(hm);
      this.lamps.push(V(head[0], 7.35, head[2])); }
    for (let i = 0; i < 5; i++) { const L = new THREE.SpotLight("#ffd6a6", 0, 30, 1.05, 0.65, 1.5); L.castShadow = true; L.shadow.mapSize.set(i === 0 ? 1024 : 512, i === 0 ? 1024 : 512); L.shadow.bias = -0.0005; /* todos com sombra: senão a luz atravessa o teto do carro */ R.add(L, L.target); this.lampL.push(L); }

    // ---- árvores de calçada (impostores) ----
    { const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, p: number[], sc: number) => (place[k] ??= []).push(new THREE.Matrix4().compose(V(p[0], 0.15, p[2]), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), r() * 6.28), V(sc, sc * (0.9 + r() * 0.2), sc)));
      for (let s = S0 + 20; s < S1; s += 14 + r() * 10) for (const side of [1, -1]) { if (r() < 0.45) continue; if (side > 0 && s > EX0 - 6 && s < EX1 + 2) continue; if (side > 0 && s > SEG.turn - 4 && s < SEG.turnEnd + 2) continue;
        const d = side > 0 ? CURB_R + 0.75 : LEFT - 0.75; put(r() < 0.6 ? "tree_small_02" : "island_tree_02", L2W([d, 0, 0], ROAD.at(s)), 1.1 + r() * 0.5); }
      const up = V(0, 1, 0);
      for (const [k, list] of Object.entries(place)) { const im0 = A.imp[k]; if (!im0) continue; const parts: THREE.BufferGeometry[] = [];
        for (const rot of [0, Math.PI / 2]) { const pg = new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot); const nn = pg.attributes.normal;
          for (let i = 0; i < nn.count; i++) { const v = V(nn.getX(i), nn.getY(i), nn.getZ(i)).multiplyScalar(0.45).addScaledVector(up, 0.9).normalize(); nn.setXYZ(i, v.x, v.y, v.z); } parts.push(pg); }
        const im = new THREE.InstancedMesh(mergeGeometries(parts, false)!, new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: new THREE.Color(0.7, 0.75, 0.7) }), list.length);
        list.forEach((mm, i) => im.setMatrixAt(i, mm)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true;
        im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); R.add(im); } }

    // ---- o posto 24 h (referencial: a faixa no ponto onde você entra; x para dentro do posto, −z para a frente) ----
    const QS = ROAD.at(S_EXIT), TS = (x: number, y: number, z: number, ry = 0) => atPose(QS, x, y, z, ry);
    b.add(quad(V(CURB_R, 0.02, 10), V(32, 0.02, 10), V(32, 0.02, -36), V(CURB_R, 0.02, -36), 8, 12), M.court, TS(0, 0, 0));          // o pátio
    b.add(boxGeo(V(-0.16, 0, -30), V(0, 0.15, 10)), M.curb, TS(32, 0, 0));
    // a cobertura: placa de 12 × 18 m a 5 m, quatro pilares, a faixa verde e branca, os painéis de luz embaixo
    b.add(boxGeo(V(4.5, 4.9, -24), V(16.5, 5.6, -6)), M.white, TS(0, 0, 0)); b.add(boxGeo(V(4.45, 5.0, -24.05), V(16.55, 5.3, -5.95)), M.green, TS(0, 0, 0));
    for (const [x, z] of [[7.5, -9], [13.5, -9], [7.5, -21], [13.5, -21]]) b.add(boxGeo(V(x - 0.22, 0, z - 0.22), V(x + 0.22, 4.9, z + 0.22)), M.white, TS(0, 0, 0));
    const panel = new THREE.MeshBasicMaterial({ color: new THREE.Color(4.0, 4.0, 3.8) });
    for (const x of [6.5, 10.5, 14.5]) for (const z of [-9, -15, -21]) { const pm = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.6).rotateX(Math.PI / 2), panel); pm.applyMatrix4(TS(x, 4.88, z)); pm.layers.set(NOINK); R.add(pm); }
    for (const [x, z, sh] of [[8, -10, true], [13, -10, false], [10.5, -20, false]] as [number, number, boolean][]) { const L = new THREE.SpotLight("#f4f6ff", 400, 24, 1.2, 0.7, 1.4);  /* storyboard: o posto é a cena mais clara */ const p = L2W([x, 4.85, z], QS), q = L2W([x, 0, z], QS);
      L.position.set(...p); L.target.position.set(...q); L.castShadow = sh; if (sh) { L.shadow.mapSize.set(2048, 2048); L.shadow.bias = -0.0004; } R.add(L, L.target); }
    // as ilhas e as bombas
    for (const x of [9.0, 12.0]) { b.add(boxGeo(V(x - 0.6, 0, -19), V(x + 0.6, 0.2, -11)), M.court, TS(0, 0, 0));
      for (const z of [-17, -13]) { b.add(boxGeo(V(x - 0.35, 0.2, z - 0.55), V(x + 0.35, 1.9, z + 0.55)), M.white, TS(0, 0, 0)); b.add(boxGeo(V(x - 0.36, 1.5, z - 0.56), V(x + 0.36, 1.95, z + 0.56)), M.green, TS(0, 0, 0));
        const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.22), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.4, 1.4, 0.6) })); scr.applyMatrix4(TS(x - 0.37, 1.25, z, -Math.PI / 2)); scr.layers.set(NOINK); R.add(scr);
        b.add(boxGeo(V(x + 0.36, 1.0, z - 0.2), V(x + 0.5, 1.2, z + 0.2)), M.dark, TS(0, 0, 0)); } }
    // a conveniência: caixa com a frente de vidro acesa, prateleiras, a fachada e o neon "INSCREVA-SE"
    { const X0 = 20, X1 = 30, Z0 = -26, Z1 = -8, H = 4.2;
      b.add(boxGeo(V(X0, 0, Z0), V(X1, H, Z0 + 0.2), 1.5), M.walls[0], TS(0, 0, 0)); b.add(boxGeo(V(X0, 0, Z1 - 0.2), V(X1, H, Z1), 1.5), M.walls[0], TS(0, 0, 0)); b.add(boxGeo(V(X1 - 0.2, 0, Z0), V(X1, H, Z1), 1.5), M.walls[0], TS(0, 0, 0));
      b.add(boxGeo(V(X0, H, Z0), V(X1, H + 0.3, Z1), 1.5), M.slab, TS(0, 0, 0)); b.add(boxGeo(V(X0, 3.0, Z0), V(X0 + 0.2, H, Z1), 1.5), M.walls[0], TS(0, 0, 0));
      b.add(quad(V(X0 + 0.25, 0.01, Z1), V(X1 - 0.2, 0.01, Z1), V(X1 - 0.2, 0.01, Z0), V(X0 + 0.25, 0.01, Z0), 4, 6), new THREE.MeshStandardMaterial({ color: "#d9d6cf", roughness: 0.3 }), TS(0, 0, 0));
      const inside = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 2.2, 2.0) });
      const ceil = new THREE.Mesh(new THREE.PlaneGeometry(X1 - X0 - 0.6, Z1 - Z0 - 0.6).rotateX(Math.PI / 2), inside); ceil.applyMatrix4(TS((X0 + X1) / 2, H - 0.02, (Z0 + Z1) / 2)); ceil.layers.set(NOINK); R.add(ceil);
      const shelfC = ["#c0392b", "#2e86de", "#f1c40f", "#27ae60", "#e67e22"];
      for (let i = 0; i < 4; i++) for (let k = 0; k < 3; k++) b.add(boxGeo(V(X0 + 2.5 + i * 1.8, 0, Z0 + 2 + k * 4.5), V(X0 + 3.1 + i * 1.8, 1.6, Z0 + 5.5 + k * 4.5), 1), new THREE.MeshStandardMaterial({ color: shelfC[(i + k) % 5], roughness: 0.6 }), TS(0, 0, 0));
      b.add(boxGeo(V(X0 + 0.6, 0, Z1 - 3.4), V(X0 + 1.4, 1.1, Z1 - 0.8), 1), M.dark, TS(0, 0, 0));                                            // o caixa
      const glass = new THREE.MeshPhysicalMaterial({ color: "#9fb6c8", roughness: 0.05, transparent: true, opacity: 0.25, envMap: A.env, envMapIntensity: 1.4, depthWrite: false, side: THREE.DoubleSide });
      const gm = new THREE.Mesh(new THREE.PlaneGeometry(Z1 - Z0, 3.0).rotateY(Math.PI / 2), glass); gm.applyMatrix4(TS(X0 + 0.1, 1.5, (Z0 + Z1) / 2)); gm.layers.set(NOINK); gm.renderOrder = 4; R.add(gm);
      for (let z = Z0; z <= Z1; z += 3) b.add(boxGeo(V(X0 + 0.05, 0, z - 0.05), V(X0 + 0.15, 3.0, z + 0.05)), M.dark, TS(0, 0, 0));                 // caixilhos
      const L1 = new THREE.PointLight("#f6f6ff", 60, 16, 1.4); L1.position.set(...L2W([X0 + 2.5, 3.2, (Z0 + Z1) / 2], QS)); R.add(L1);
      const sign = new THREE.Mesh(new THREE.PlaneGeometry(10, 1.25), new THREE.MeshBasicMaterial({ map: storeSignTex(), color: new THREE.Color(1.5, 1.5, 1.45) })); sign.applyMatrix4(TS(X0 - 0.02, 3.65, -12.5, -Math.PI / 2)); sign.layers.set(NOINK); R.add(sign);
      const neon = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 1.6), new THREE.MeshBasicMaterial({ map: neonTex(), transparent: true, color: new THREE.Color(3.2, 2.8, 1.6), depthWrite: false })); neon.applyMatrix4(TS(X0 - 0.05, 3.55, -20.5, -Math.PI / 2)); neon.layers.set(NOINK); R.add(neon);
      const NL = new THREE.PointLight("#ffd23a", 14, 9, 1.6); NL.position.set(...L2W([X0 - 1.2, 3.4, -20.5], QS)); R.add(NL); }
    // o totem
    { b.add(boxGeo(V(-0.12, 0, -0.12), V(0.12, 2.6, 0.12)), M.pole, TS(3.2, 0, 6)); const tm = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 3.5), new THREE.MeshBasicMaterial({ map: totemTex(), color: new THREE.Color(1.4, 1.4, 1.35) }));
      tm.applyMatrix4(TS(3.2, 4.3, 6, -Math.PI / 2 + 0.5)); tm.layers.set(NOINK); R.add(tm); const tb = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 3.5), M.dark); tb.applyMatrix4(TS(3.2, 4.3, 6.02, Math.PI / 2 + 0.5)); R.add(tb); }
    b.build(R);
    R.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.layers.set(NOINK); });   // o contorno de tinta só nos personagens

    // ---- o céu ----
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(2200, 48, 24), new THREE.MeshBasicMaterial({ map: skyTex(), side: THREE.BackSide, fog: false }));
    this.sky.layers.set(NOINK); R.add(this.sky);

    // ---- os carros ----
    this.me = this.makeCar("#2c3240", true); R.add(this.me.g);
    this.silver = this.makeCar("#b9bdc4", false); R.add(this.silver.g);
    this.police = this.makeCar("#f1f1ee", false); R.add(this.police.g);
    this.police.g.position.set(POLICE_POS.x, 0, POLICE_POS.z); this.police.g.rotation.y = POLICE_POS.yaw;
    { const pg = this.police.g, bar = new THREE.Group(); bar.position.set(0, 1.47, 0.1); pg.add(bar);
      for (const [x, col] of [[-0.28, [0.3, 0.05, 0.05]], [0.28, [0.05, 0.1, 0.35]]] as [number, number[]][]) { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(...col) }); const me = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.09, 0.24), m); me.position.x = x; me.layers.set(NOINK); bar.add(me); this.barMats.push(m);
        const L = new THREE.PointLight(x < 0 ? "#ff2a2a" : "#2a5cff", 0, 14, 1.6); L.position.set(x * 2, 1.65, 0.1); pg.add(L); this.barL.push(L); }
      for (const s of [-1, 1]) { const d = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.32), new THREE.MeshBasicMaterial({ map: policeTex(), transparent: true, polygonOffset: true, polygonOffsetFactor: -2 }));
        d.position.set(s * 0.885, 0.72, 0.15); d.rotation.y = s * Math.PI / 2; pg.add(d); }
      this.police.heads.color.setRGB(0.2, 0.2, 0.18); }
    R.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.layers.set(NOINK); });
    void untone;
  }

  /** o sedã do Blender com os materiais do mundo; o seu tem o interior (bancos, painel, volante, travas, retrovisor, o celular) */
  private makeCar(color: string, interior: boolean): CarParts {
    const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
    const env = ASSETS!.env, paint = new THREE.MeshPhysicalMaterial({ color, metalness: color === "#b9bdc4" ? 0.75 : 0.4, roughness: 0.32, clearcoat: 1.0, clearcoatRoughness: 0.05, envMap: env, envMapIntensity: color === "#b9bdc4" ? 0.55 : 1.3, side: THREE.DoubleSide });
    const dark = new THREE.MeshStandardMaterial({ color: "#141518", roughness: 0.7, side: THREE.DoubleSide });
    const seat = new THREE.MeshStandardMaterial({ color: "#26272b", roughness: 0.95 }), dash = new THREE.MeshStandardMaterial({ color: "#18191c", roughness: 0.6 }), chrome = new THREE.MeshPhysicalMaterial({ color: "#d4d8de", metalness: 1.0, roughness: 0.12, envMap: env, envMapIntensity: 1.6 });
    const trim = new THREE.MeshStandardMaterial({ color: "#0c0d0f", roughness: 0.5, side: THREE.DoubleSide });
    const glass = new THREE.MeshPhysicalMaterial({ color: "#1a2330", roughness: 0.04, envMap: env, envMapIntensity: 2.0, transparent: true, opacity: interior ? 0.36 : 0.86, depthWrite: false, side: THREE.DoubleSide });
    const heads = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.25, 0.25, 0.22) }), tail = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.25, 0.03, 0.03) });
    const MAP: Record<string, THREE.Material> = { paint, trim: new THREE.MeshPhysicalMaterial({ color: "#0b0c0e", roughness: 0.55, clearcoat: 0.3, envMap: env, envMapIntensity: 0.6 }), chrome, glass, lens_front: heads, lens_rear: tail,
      plate: new THREE.MeshStandardMaterial({ color: "#e8e8e2", roughness: 0.5 }), tire: new THREE.MeshStandardMaterial({ color: "#121214", roughness: 0.92 }),
      rim: new THREE.MeshPhysicalMaterial({ color: "#7d838b", metalness: 1.0, roughness: 0.3, envMap: env, envMapIntensity: 1.0 }), liner: new THREE.MeshStandardMaterial({ color: "#2a2738", roughness: 0.9, side: THREE.DoubleSide }) };
    const dress = (src: THREE.Object3D) => { const o = src.clone(true); o.traverse((m) => { const me = m as THREE.Mesh; if (!me.isMesh) return;
      const mats = (Array.isArray(me.material) ? me.material : [me.material]).map((mm) => MAP[mm.name] ?? MAP.trim);
      me.material = mats.length === 1 ? mats[0] : mats; me.castShadow = true; me.receiveShadow = true;
      if (mats.every((mm) => mm === glass)) { me.layers.set(NOINK); me.renderOrder = 5; } }); return o; };
    body.add(dress(this.kit.carro));
    const c = new Batch(), { x0, x1, belt } = CAR, XW = x1;
    if (interior) {
      c.add(boxGeo(V(x0 + 0.04, 0.6, -0.98), V(x1 - 0.04, belt - 0.02, -0.55)), dash);
      c.add(new THREE.BoxGeometry(2 * XW - 0.1, 0.05, 0.3).rotateX(0.35), dash, at(0, belt - 0.02, -0.72));
      c.add(new THREE.CylinderGeometry(0.2, 0.2, 0.16, 16, 1, true, -Math.PI / 2, Math.PI).rotateX(Math.PI / 2), dash, at(WHEEL[0], 0.93, -0.6));
      c.add(boxGeo(V(-0.12, 0.3, -0.8), V(0.12, 0.62, 0.35)), dash);
      c.add(new THREE.CylinderGeometry(0.02, 0.025, 0.12, 8), chrome, at(0, 0.66, 0)); c.add(new THREE.SphereGeometry(0.035, 10, 8), trim, at(0, 0.73, 0));
      c.add(boxGeo(V(x0 + 0.05, 0.27, -1.0), V(x1 - 0.05, 0.3, 1.8)), new THREE.MeshStandardMaterial({ color: "#1a1a1d", roughness: 1 }));   // o assoalho (carpete)
      c.add(boxGeo(V(x0 + 0.05, 0.3, 1.0), V(x1 - 0.05, 0.42, 1.15)), seat);                                                                  // a base do banco de trás
      for (const sx of [-0.4, 0.4]) {
        c.add(new THREE.BoxGeometry(0.52, 0.16, 0.5).rotateX(-0.08), seat, at(sx, 0.47, 0.5));
        c.add(new THREE.BoxGeometry(0.5, 0.68, 0.12).rotateX(-0.22), seat, at(sx, 0.86, 0.86));
        c.add(new THREE.BoxGeometry(0.26, 0.17, 0.09).rotateX(-0.15), seat, at(sx, 1.28, 0.95)); c.add(new THREE.CylinderGeometry(0.008, 0.008, 0.1, 6), chrome, at(sx, 1.18, 0.95)); }
      c.add(boxGeo(V(x0 + 0.08, 0.3, 1.15), V(x1 - 0.08, 0.55, 1.62)), seat); c.add(new THREE.BoxGeometry(2 * XW - 0.16, 0.5, 0.12).rotateX(-0.25), seat, at(0, 0.82, 1.68));
      for (const sx of [-0.45, 0.45]) c.add(new THREE.BoxGeometry(0.24, 0.16, 0.09).rotateX(-0.2), seat, at(sx, 1.15, 1.74));                    // encostos de cabeça de trás
      c.add(boxGeo(V(x1 - 0.08, 0.4, 1.0), V(x1 - 0.02, belt - 0.03, 1.7)), trim); c.add(boxGeo(V(x0 + 0.02, 0.4, 1.0), V(x0 + 0.08, belt - 0.03, 1.7)), trim);   // forros das portas de trás
      c.add(new THREE.CylinderGeometry(0.03, 0.03, 0.42, 8).rotateX(-1.05), dark, at(WHEEL[0], 0.84, -0.55));
      const wq = new THREE.Matrix4().makeRotationX(-0.45).setPosition(WHEEL[0], WHEEL[1], WHEEL[2]);
      c.add(new THREE.TorusGeometry(0.19, 0.022, 10, 36), trim, wq); c.add(new THREE.CylinderGeometry(0.06, 0.06, 0.04, 16).rotateX(Math.PI / 2), trim, wq);
      for (const a of [Math.PI / 2, Math.PI * 1.2, -Math.PI * 0.2]) c.add(new THREE.BoxGeometry(0.17, 0.025, 0.015).translate(0.085, 0, 0).rotateZ(a), trim, wq);
      // o retrovisor interno: a caixa e o espelho (os olhos do motorista)
      c.add(boxGeo(V(MIRROR[0] - 0.13, MIRROR[1] - 0.04, MIRROR[2] - 0.035), V(MIRROR[0] + 0.13, MIRROR[1] + 0.04, MIRROR[2] - 0.004)), dark);
      c.add(new THREE.CylinderGeometry(0.01, 0.01, 0.06, 6), dark, at(MIRROR[0], MIRROR[1] + 0.07, MIRROR[2] - 0.02));
      this.mirrorMat = new THREE.MeshBasicMaterial({ map: mirrorTex(0, false), color: new THREE.Color(1.15, 1.15, 1.2) });
      const mir = new THREE.Mesh(new THREE.PlaneGeometry(0.25, 0.073), this.mirrorMat); mir.position.set(...MIRROR); mir.rotation.y = 0.08; mir.layers.set(NOINK); body.add(mir);
      // o celular do motorista no suporte (o mapa da corrida)
      const mp = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.16), new THREE.MeshBasicMaterial({ map: ctex("drvmap29", 180, 360, (gg) => { gg.fillStyle = "#151a22"; gg.fillRect(0, 0, 180, 360); gg.strokeStyle = "#2b3442"; gg.lineWidth = 10; for (const y of [80, 200, 300]) { gg.beginPath(); gg.moveTo(0, y); gg.lineTo(180, y + 10); gg.stroke(); }
        gg.strokeStyle = "#3d8bff"; gg.lineWidth = 8; gg.beginPath(); gg.moveTo(90, 360); gg.lineTo(90, 200); gg.lineTo(180, 205); gg.stroke(); }), color: new THREE.Color(1.1, 1.1, 1.2) }));
      mp.rotation.order = "YXZ"; mp.rotation.set(-0.2, -0.42, 0); mp.position.set(0.14, 1.04, -0.6); mp.layers.set(NOINK); body.add(mp);
      c.add(new THREE.BoxGeometry(0.09, 0.172, 0.012).rotateX(-0.2), trim, new THREE.Matrix4().makeRotationY(-0.42).setPosition(0.14, 1.04, -0.608));
      // os pinos das travas (no peitoril das quatro portas)
      for (const [px, pz] of [[PIN[0], PIN[2]], [-PIN[0], PIN[2]], [PIN[0], 0.2], [-PIN[0], 0.2]]) { const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.008, 0.05, 10), chrome); pin.position.set(px, PIN[1], pz); body.add(pin); this.pins.push(pin); }
      // o seu celular: corpo, tela (textura do app), presa ao carro enquanto você está dentro e ao lado do carro depois
      const pb = new THREE.Mesh(new THREE.BoxGeometry(0.074, 0.152, 0.009), new THREE.MeshStandardMaterial({ color: "#0e0f12", roughness: 0.35, metalness: 0.3 })); pb.position.z = -0.0048; this.phone.add(pb);
      this.phoneMat = new THREE.MeshBasicMaterial({ map: phoneTex(phoneAtN(0)), color: new THREE.Color(1.5, 1.5, 1.56) });   // teste de luz 2: tela ~20% mais clara
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.068, 0.144), this.phoneMat); scr.position.z = 0.0002; scr.layers.set(NOINK); this.phone.add(scr);
      this.phone.rotation.order = "YXZ"; body.add(this.phone); body.add(this.phoneL);
      const inst = new THREE.Mesh(quad(V(WHEEL[0] - 0.16, 0.86, -0.6), V(WHEEL[0] + 0.16, 0.86, -0.6), V(WHEEL[0] + 0.16, 0.95, -0.64), V(WHEEL[0] - 0.16, 0.95, -0.64)),
        new THREE.MeshBasicMaterial({ map: ctex("inst29", 256, 80, (gg) => { gg.fillStyle = "#050608"; gg.fillRect(0, 0, 256, 80); gg.strokeStyle = "#ffcf5a"; gg.lineWidth = 3; for (const cx of [70, 186]) { gg.beginPath(); gg.arc(cx, 52, 30, Math.PI, 0); gg.stroke(); } }), color: new THREE.Color(1.2, 1.2, 1.2) }));
      inst.layers.set(NOINK); body.add(inst); this.instMat = inst.material as THREE.MeshBasicMaterial;
      // a porta de trás direita (o modelo é uma peça só): uma folha que gira na dobradiça da frente, com o vão escuro atrás
      const dpaint = new THREE.MeshPhysicalMaterial({ color, metalness: 0.4, roughness: 0.32, clearcoat: 1.0, clearcoatRoughness: 0.05, envMap: env, envMapIntensity: 1.3 });
      const leaf = new THREE.Group(); leaf.add(new THREE.Mesh(boxGeo(V(-0.05, 0.32, 0.0), V(0.0, belt, 0.92)), dpaint));
      leaf.add(new THREE.Mesh(boxGeo(V(-0.06, 0.34, 0.02), V(-0.045, belt - 0.02, 0.9)), trim));
      leaf.add(new THREE.Mesh(boxGeo(V(-0.04, belt, 0.0), V(-0.015, CAR.roof - 0.06, 0.04)), trim)); leaf.add(new THREE.Mesh(boxGeo(V(-0.04, CAR.roof - 0.08, 0.0), V(-0.015, CAR.roof - 0.05, 0.86)), trim));
      leaf.add(new THREE.Mesh(boxGeo(V(-0.035, belt, 0.04), V(-0.02, CAR.roof - 0.08, 0.86)), glass));
      leaf.traverse((m) => { (m as THREE.Mesh).castShadow = true; m.layers.set(NOINK); });
      this.door.add(leaf); this.door.position.set(x1 + 0.012, 0, 0.6); this.door.visible = false; body.add(this.door);
      this.doorHole = new THREE.Mesh(quad(V(x1 + 0.006, 0.34, 1.5), V(x1 + 0.006, 0.34, 0.62), V(x1 + 0.006, CAR.roof - 0.07, 0.62), V(x1 + 0.006, CAR.roof - 0.07, 1.5)), new THREE.MeshStandardMaterial({ color: "#0b0b0e", roughness: 1, side: THREE.DoubleSide }));
      this.doorHole.visible = false; this.doorHole.layers.set(NOINK); body.add(this.doorHole);
      this.fillL.position.set(0.1, 1.25, 0.9); body.add(this.fillL);
    } else { c.add(boxGeo(V(x0 + 0.06, 0.31, -0.9), V(x1 - 0.06, 0.62, 1.5)), dark); c.add(boxGeo(V(x0 + 0.06, 0.62, -0.9), V(x1 - 0.06, 0.95, -0.6)), dark); }
    c.build(body);
    const wheels: THREE.Object3D[] = [];
    for (const sx of [-1, 1]) for (const zz of [-1.4, 1.4]) { const w = new THREE.Group(); w.position.set(sx * 0.78, WHEEL_R, zz); const rr = dress(this.kit.roda); if (sx < 0) rr.rotation.y = Math.PI; w.add(rr); g.add(w); wheels.push(w); }
    const spots: THREE.SpotLight[] = [];
    for (const s of [-1, 1]) { const L = new THREE.SpotLight("#fff2d6", 0, 30, 0.45, 0.55, 1.2); L.position.set(s * 0.62, 0.7, CAR.z0 - 0.1); L.target.position.set(s * 0.7, 0, CAR.z0 - 26); L.castShadow = interior && s > 0; if (L.castShadow) { L.shadow.mapSize.set(1024, 1024); L.shadow.bias = -0.0004; }
      body.add(L, L.target); spots.push(L); }
    return { g, body, wheels, heads, tail, spots };
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  private poseCar(c: CarParts, q: Pose, s: number, sp: number, t: number) {
    c.g.position.set(q.x, 0, q.z); c.g.rotation.y = q.yaw;
    const k = Math.min(1, sp / 10); c.body.position.y = (0.005 * Math.sin(t * 11.0) + 0.003 * Math.sin(t * 3.1)) * k;
    const wr = s / WHEEL_R; c.wheels.forEach((w) => (w.rotation.x = -wr));
  }

  /** os carros, as travas, o celular, o retrovisor, o giroflex e as luzes dos postes, pelo tempo */
  private props(t: number, cam: THREE.PerspectiveCamera) {
    const me = this.me, sp = carSpeed(t), acc = (carSpeed(t + 0.05) - carSpeed(t - 0.05)) / 0.1;
    this.poseCar(me, carPose(t), sCar(t), sp, t);
    me.body.rotation.x = THREE.MathUtils.clamp(-acc * 0.0022, -0.012, 0.012);                       // empina na arrancada, mergulha na freada
    me.heads.color.setRGB(2.6, 2.5, 2.2); me.spots.forEach((L) => (L.intensity = 150));
    const brake = acc < -1.0 || sp < 0.05 ? 1 : 0; me.tail.color.setRGB(0.9 + 1.4 * brake, 0.06 + 0.08 * brake, 0.05 + 0.06 * brake);
    // o prata
    const sq = silverPose(t), parked = t >= T_SILVER_BACK, svel = parked ? 0 : (sSilver(t + 0.05) - sSilver(t - 0.05)) / 0.1;
    this.poseCar(this.silver, sq, parked ? 0 : sSilver(t), svel, t);
    // storyboard cenas 6 e 7: o prata de farol apagado fica recortado por uma luz azul de cima e de lado (nunca uma mancha preta)
    { const rim = TN > 26.6 && TN < 36.4 ? 1 : 0; this.silRim.intensity = 7 * rim; const p = L2W([3.2, 1.3, 2.2], sq), q2 = L2W([0, 0.7, 0], sq);   /* teste de luz: de lado e baixo (só o contorno), não de cima no capô */
      this.silRim.position.set(p[0], p[1], p[2]); this.silRim.target.position.set(q2[0], q2[1], q2[2]); if (!this.silRim.parent) this.root.add(this.silRim, this.silRim.target); }
    // a porta e o velocímetro
    { const d = doorAtN(TN); this.door.visible = d > 0.005; this.doorHole.visible = d > 0.005; this.door.rotation.y = 1.05 * d;
      const kmh = Math.round(carSpeed(t) * 3.6 / 2) * 2; this.instMat.map = instTex(kmh); }
    this.fillL.intensity = TN < 51 ? 1.3 : 0;   // teste de luz 2: mais preenchimento azul-roxo no carro
    for (const B of this.boost) { const on = TN > B.a && TN < B.b; B.L.intensity = on ? B.I : 0; if (!on) continue;
      const p = toWorld(B.p, t); B.L.position.set(p[0], p[1], p[2]);
      if (B.q && B.L instanceof THREE.SpotLight) { const q = toWorld(B.q, t); B.L.target.position.set(q[0], q[1], q[2]); if (!B.L.target.parent) this.root.add(B.L.target); }
      if (!B.L.parent) this.root.add(B.L); }
    const sl = silverLights(t); this.silver.heads.color.setRGB(0.2 + 2.6 * sl, 0.2 + 2.5 * sl, 0.18 + 2.2 * sl); this.silver.spots.forEach((L) => (L.intensity = 150 * sl));
    this.silver.tail.color.setRGB(sl > 0 ? 1.4 : 0.25, sl > 0 ? 0.08 : 0.03, sl > 0 ? 0.06 : 0.03);
    // o giroflex da viatura (vermelho e azul alternando)
    const ph = Math.floor(t * 4) % 2, fl = Math.floor(t * 16) % 2;
    this.barMats[0].color.setRGB(ph ? 3.2 * fl + 0.4 : 0.3, 0.05, 0.05); this.barMats[1].color.setRGB(0.05, 0.1, !ph ? 3.4 * fl + 0.5 : 0.35);
    this.barL[0].intensity = ph ? 10 * fl : 0; this.barL[1].intensity = !ph ? 12 * fl : 0;
    // travas
    const lk = lockAt(t); this.pins.forEach((p) => (p.position.y = PIN[1] - 0.026 * (1 - lk)));
    // o celular: na sua mão (dentro; depois lá fora, ao lado da porta), a tela pelo tempo, o tremor da vibração
    const out = TN >= 50.95, P0 = out ? PHONE_OUT : PHONE_IN, tl = out ? PHONE_OUT_TILT : PHONE_TILT, bz = buzzAt(t);
    this.phone.visible = !(TN >= 50.3 && TN < 50.95);   // na descida o celular vai junto (escondido no bolso por meio segundo)
    this.phone.position.set(P0[0] + bz, P0[1], P0[2]); this.phone.rotation.set(tl, 0, bz * 8);
    const ps = phoneAtN(TN); this.phoneMat.map = phoneTex(ps); this.phoneL.position.set(P0[0], P0[1] + 0.2, P0[2] + 0.24); this.phoneL.intensity = ps.mode === "dark" ? 0 : 0.06;
    // o retrovisor: os olhos (piscam de vez em quando)
    const blink = Math.floor(t * 30) % 97 < 3; this.mirrorMat.map = mirrorTex(driverEyesAt(t), blink);
    // os postes: os cinco mais perto da câmera acendem luz de verdade (somem antes de trocar)
    const cp = cam.position, order = this.lamps.map((p, i) => [p.distanceToSquared(cp), i] as [number, number]).sort((a, b2) => a[0] - b2[0]);
    this.lampL.forEach((L, k) => { const [d2, i] = order[k] ?? [1e9, 0], p = this.lamps[i]; L.position.copy(p); L.target.position.set(p.x, 0, p.z);
      const d = Math.sqrt(d2); L.intensity = 130 * (1 - THREE.MathUtils.smoothstep(d, 34, 52)); L.target.updateMatrixWorld(); });
    void E;
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    setTN(f / FPS); const t = TW(f / FPS);   // v2: o tempo da cena pela narração nova (TN = o tempo novo, para o celular e a porta)
    const L = { ...lightAt(2) }, K = lookAt(2);
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.012; cam.far = 5000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look);
    cam.layers.enable(NOINK);
    // dentro do carro: a luz fria da rua e a do celular no rosto; fora: noite de cidade
    const q = frameAt(t), lc = (() => { const dx = cam.position.x - q.x, dz = cam.position.z - q.z, cs = Math.cos(q.yaw), sn = Math.sin(q.yaw); return [cs * dx - sn * dz, cam.position.y, sn * dx + cs * dz]; })();
    const inCar = lc[0] > CAR.x0 && lc[0] < CAR.x1 && lc[2] > -0.9 && lc[2] < 1.9 && lc[1] < CAR.roof && lc[1] > 0.3 && t < T_OUT + 0.6;
    if (inCar) { L.lit = [0.6, 0.64, 0.8]; L.shade = [0.07, 0.08, 0.12]; L.lift = [0.035, 0.04, 0.06]; L.charTint = [0.95, 0.95, 1.0]; L.sunI = 0.3; }
    else { L.lit = [0.72, 0.7, 0.74]; L.shade = [0.07, 0.07, 0.1]; L.lift = [0.03, 0.03, 0.05]; L.charTint = [0.92, 0.9, 0.96]; L.sunI = 0.3; }
    const sunDir = V(-0.4, 0.8, -0.45).normalize();
    this.hemi.intensity = 0.32; this.sun.intensity = L.sunI;
    const Rr = 14; this.sun.position.copy(focus).addScaledVector(sunDir, 60); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 1; sc.far = 140; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(0, 0, 0); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = Math.max(L.charShade, 0.93);   /* luz própria nos personagens: o teto do carro e a noite não apagam o desenho */ CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    scene.fog = new THREE.Fog("#0a0b10", 40, 260); scene.background = new THREE.Color("#06070b");
    scene.environment = ASSETS!.env; scene.environmentIntensity = 0.16;
    this.sky.position.set(cam.position.x, 0, cam.position.z);
    this.props(t, cam);
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup("night", camInfo);
    const st: Stage = { places: [], fx: [] };
    ep29(camInfo, t, st);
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
    return focus;
  }
  reapply() { /* uma camada só */ }
}
