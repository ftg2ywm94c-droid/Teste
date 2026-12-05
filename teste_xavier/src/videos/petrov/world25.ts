// Vídeo 25 "O alarme dos 5 mísseis": um mundo só, posado pelo tempo do vídeo (f25.ts).
// O bunker de alerta (concreto pintado, piso de linóleo, luminárias fluorescentes, dutos no teto, a tela grande do mapa,
// a fileira de consoles, a plataforma do oficial com a mesa, o telefone, o diário de bordo e a pasta, o osciloscópio do radar
// em terra, o relógio de parede, as sirenes giratórias) e a órbita (a Terra com nuvens, o satélite, o sol rasante).
import * as THREE from "three";
import { Batch, boxGeo, V, lam, Kit, quad } from "./build";
import { ctex, rng } from "./paint";
import { lightAt, lookAt } from "./lights";
import { TONE, CHAR, CLOUD, untone, twoTone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep25, handsetPos } from "./cast25";
import { FPS, camAt } from "./story";
import { ROOM, SCREEN, PLAT, DESK, PHONE, LOGBOOK, SCOPE, CLOCK, ROW_Z, ORB, EARTH_R, EARTH_C, SAT, GLINT, SUN_ORB,
  alarmOn, missiles, blinkOn, folderAt, beaconAt, E, TEL_C, TEL_A, TEL_LEN, LENS, LENS_R, PORTAL_IN } from "./f25";

import terraDia from "./terra25_dia.jpg";
import terraNuvens from "./terra25_nuvens.jpg";
/** a Terra toon (tools/terra_toon25.py: Solar System Scope, CC BY 4.0, dados da NASA), carregada antes do primeiro quadro */
let TERRA: { dia: THREE.Texture; nuvens: THREE.Texture } | null = null;
export const loadKit = async (): Promise<Kit> => {
  if (!TERRA) { const L = new THREE.TextureLoader(); const [dia, nuvens] = await Promise.all([L.loadAsync(terraDia), L.loadAsync(terraNuvens)]);
    dia.colorSpace = THREE.SRGBColorSpace; dia.anisotropy = 8; nuvens.anisotropy = 8; TERRA = { dia, nuvens }; }
  return {};
};

const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
const c01 = (x: number) => Math.max(0, Math.min(1, x));

// ---------------- o mapa-múndi (contornos aproximados, lon/lat) ----------------
const LANDS: [number, number][][] = [
  [[-168, 66], [-140, 70], [-100, 72], [-80, 73], [-62, 60], [-55, 50], [-66, 44], [-75, 35], [-81, 25], [-97, 26], [-105, 22], [-95, 16], [-83, 9], [-80, 8], [-92, 15], [-106, 23], [-112, 30], [-118, 34], [-124, 40], [-124, 48], [-130, 55], [-150, 60], [-165, 62]],
  [[-55, 60], [-45, 60], [-20, 70], [-20, 82], [-60, 82], [-70, 76]],
  [[-80, 8], [-60, 10], [-50, 0], [-35, -7], [-40, -22], [-58, -38], [-68, -55], [-75, -45], [-72, -20], [-81, -5]],
  [[-10, 36], [-9, 43], [0, 50], [5, 53], [10, 57], [5, 62], [15, 69], [30, 71], [60, 70], [80, 73], [110, 77], [140, 72], [180, 68], [180, 62], [160, 58], [142, 47], [130, 42], [122, 30], [120, 22], [108, 15], [100, 6], [98, 16], [90, 22], [80, 10], [72, 20], [60, 25], [50, 28], [45, 13], [35, 30], [28, 37], [20, 40], [12, 44], [5, 43], [-5, 36]],
  [[-17, 15], [-10, 30], [10, 37], [32, 31], [43, 12], [51, 11], [40, -15], [32, -28], [20, -35], [12, -17], [9, 4], [-8, 5], [-17, 10]],
  [[114, -22], [130, -12], [142, -11], [153, -28], [146, -39], [135, -35], [115, -34]],
];
const LAUNCH: [number, number] = [-111, 47.5], MOSCOW: [number, number] = [37.6, 55.7];
/** a tela do mapa: calma (verde) ou em alarme (vermelha, letreiro СТАРТ piscando, n trajetórias) */
const screenTex = (mode: "calm" | "alarm", n: number, blink: boolean) => ctex(`scr25_${mode}_${n}_${blink ? 1 : 0}`, 2048, 694, (g, r) => {
  const W = 2048, H = 694, px = (lon: number) => ((lon + 180) / 360) * W, py = (lat: number) => ((85 - lat) / 145) * H;
  const alarm = mode === "alarm";
  g.fillStyle = alarm ? "#1a0608" : "#04121a"; g.fillRect(0, 0, W, H);
  g.strokeStyle = alarm ? "rgba(255,90,80,0.16)" : "rgba(80,220,200,0.14)"; g.lineWidth = 2;
  for (let lon = -180; lon <= 180; lon += 15) { g.beginPath(); g.moveTo(px(lon), 0); g.lineTo(px(lon), H); g.stroke(); }
  for (let lat = -60; lat <= 85; lat += 15) { g.beginPath(); g.moveTo(0, py(lat)); g.lineTo(W, py(lat)); g.stroke(); }
  for (const L of LANDS) { g.beginPath(); L.forEach(([lo, la], i) => (i ? g.lineTo(px(lo), py(la)) : g.moveTo(px(lo), py(la)))); g.closePath();
    g.fillStyle = alarm ? "rgba(140,30,30,0.55)" : "rgba(30,110,100,0.5)"; g.fill(); g.strokeStyle = alarm ? "#ff7a6a" : "#7ef0d8"; g.lineWidth = 4; g.stroke(); }
  // a base de lançamento (EUA) e Moscou
  const dot = (p: [number, number], c: string, s: number) => { g.fillStyle = c; g.beginPath(); g.arc(px(p[0]), py(p[1]), s, 0, 7); g.fill(); };
  dot(MOSCOW, alarm ? "#ffd2c8" : "#d8fff4", 10);
  if (alarm) {
    for (let k = 0; k < n; k++) { const a: [number, number] = [LAUNCH[0] + (k - 2) * 2.2, LAUNCH[1] + (k % 2) * 1.6];
      g.strokeStyle = "#ff3a2a"; g.lineWidth = 6; g.setLineDash([22, 12]); g.beginPath(); g.moveTo(px(a[0]), py(a[1]));
      g.quadraticCurveTo(px(-40 + k * 3), py(84), px(MOSCOW[0]), py(MOSCOW[1])); g.stroke(); g.setLineDash([]); dot(a, "#ffe14a", 12); }
    // o letreiro "СТАРТ" (lançamento) e o número de mísseis
    if (blink) { g.fillStyle = "#e01414"; g.fillRect(W / 2 - 330, 34, 660, 170); g.strokeStyle = "#ffd0c8"; g.lineWidth = 8; g.strokeRect(W / 2 - 330, 34, 660, 170);
      g.fillStyle = "#fff4ee"; g.font = "bold 132px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("СТАРТ", W / 2, 124); }
    g.fillStyle = "#2a0606"; g.fillRect(W - 300, 420, 240, 220); g.strokeStyle = "#ff5a4a"; g.lineWidth = 6; g.strokeRect(W - 300, 420, 240, 220);
    g.fillStyle = "#ff4a3a"; g.font = "bold 180px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(String(n), W - 180, 540);
  } else {
    g.fillStyle = "rgba(120,255,220,0.85)"; g.font = "bold 46px Poppins, sans-serif"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText("ОКО · 26.09.1983", 60, 60);
  }
  for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(255,255,255,${0.015 + r() * 0.03})`; g.fillRect(0, r() * H, W, 1); }   // linhas de varredura
});
/** a imagem do satélite na tela (42,5–43,5 s): o limbo da Terra com nuvens e o brilho do sol, como a órbita logo depois */
const satViewTex = () => ctex("satview25", 2048, 694, (g, r) => {
  const W = 2048, H = 694; g.fillStyle = "#000206"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(255,255,255,${0.3 + r() * 0.6})`; g.fillRect(r() * W, r() * H * 0.45, 2, 2); }
  const cx = W * 0.5, cy = H * 2.9, R0 = H * 2.6;
  const gr = g.createRadialGradient(cx, cy, R0 * 0.8, cx, cy, R0 * 1.03); gr.addColorStop(0, "#1c4f86"); gr.addColorStop(0.95, "#2a6aa8"); gr.addColorStop(0.985, "#8fc4ff"); gr.addColorStop(1, "rgba(120,180,255,0)");
  g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R0 * 1.03, 0, 7); g.fill();
  g.save(); g.beginPath(); g.arc(cx, cy, R0, 0, 7); g.clip();
  for (let i = 0; i < 900; i++) { const x = r() * W, y = H * 0.35 + r() * H * 0.65, rr = 6 + r() * 40; const gg = g.createRadialGradient(x, y, 0, x, y, rr); gg.addColorStop(0, `rgba(255,255,255,${0.2 + r() * 0.35})`); gg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gg; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  g.restore();
  const gx = W * 0.46, gy = H * 0.62, gl = g.createRadialGradient(gx, gy, 0, gx, gy, 160); gl.addColorStop(0, "rgba(255,255,250,1)"); gl.addColorStop(0.3, "rgba(255,240,210,0.6)"); gl.addColorStop(1, "rgba(255,230,200,0)"); g.fillStyle = gl; g.fillRect(gx - 160, gy - 160, 320, 320);
});
/** concreto pintado (verde-acinzentado embaixo, creme em cima), com juntas das placas e manchas */
const wallTex = () => ctex("wall25", 2048, 1024, (g, r) => {
  g.fillStyle = "#b9bfa6"; g.fillRect(0, 0, 2048, 1024); g.fillStyle = "#6f7c63"; g.fillRect(0, 560, 2048, 464);
  g.fillStyle = "#4d5845"; g.fillRect(0, 548, 2048, 14);
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "40,44,36" : "255,255,240"},${0.02 + r() * 0.05})`; const x = r() * 2048, y = r() * 1024; g.beginPath(); g.arc(x, y, 2 + r() * 14, 0, 7); g.fill(); }
  for (let x = 0; x <= 2048; x += 512) { g.fillStyle = "rgba(30,34,28,0.45)"; g.fillRect(x - 3, 0, 6, 1024); }
  g.fillStyle = "rgba(30,34,28,0.3)"; g.fillRect(0, 300, 2048, 4);
  for (let i = 0; i < 40; i++) { const x = r() * 2048; const gr = g.createLinearGradient(0, 560, 0, 1024); gr.addColorStop(0, "rgba(40,36,30,0.0)"); gr.addColorStop(1, "rgba(40,36,30,0.18)"); g.fillStyle = gr; g.fillRect(x, 560, 8 + r() * 30, 464); }
});
/** piso de linóleo em placas (verde-escuro e cinza, alternado), com marcas de uso */
const floorTex = () => ctex("floor25", 2048, 2048, (g, r) => {
  const n = 8, s = 2048 / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? "#4e5a4c" : "#6b7462"; g.fillRect(i * s, j * s, s, s);
    for (let k = 0; k < 60; k++) { g.fillStyle = `rgba(${r() < 0.5 ? "20,24,20" : "220,230,210"},${0.02 + r() * 0.04})`; g.fillRect(i * s + r() * s, j * s + r() * s, 2 + r() * 40, 1 + r() * 3); } }
  g.strokeStyle = "rgba(20,22,18,0.6)"; g.lineWidth = 3; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, 2048); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(2048, i * s); g.stroke(); }
});
/** painel de console: cinza com fileiras de botões, mostradores e lâmpadas (as acesas vão na camada emissiva) */
const panelTex = () => ctex("panel25", 1024, 512, (g, r) => {
  g.fillStyle = "#59605e"; g.fillRect(0, 0, 1024, 512);
  g.strokeStyle = "#2c302f"; g.lineWidth = 6; g.strokeRect(10, 10, 1004, 492);
  for (let k = 0; k < 4; k++) { const x = 60 + k * 240; g.fillStyle = "#e9e6d8"; g.beginPath(); g.arc(x + 60, 140, 58, 0, 7); g.fill(); g.strokeStyle = "#1e2120"; g.lineWidth = 6; g.stroke();
    for (let i = 0; i < 12; i++) { const a = -2.4 + (i / 11) * 4.8; g.lineWidth = 3; g.beginPath(); g.moveTo(x + 60 + Math.sin(a) * 44, 140 - Math.cos(a) * 44); g.lineTo(x + 60 + Math.sin(a) * 54, 140 - Math.cos(a) * 54); g.stroke(); }
    g.strokeStyle = "#b8322a"; g.lineWidth = 5; g.beginPath(); g.moveTo(x + 60, 140); const a = -1.6 + r() * 3.2; g.lineTo(x + 60 + Math.sin(a) * 46, 140 - Math.cos(a) * 46); g.stroke(); }
  for (let row = 0; row < 3; row++) for (let i = 0; i < 18; i++) { const x = 50 + i * 52, y = 270 + row * 70; g.fillStyle = ["#2a2e2d", "#3a403e", "#1c1f1e"][(i + row) % 3]; g.fillRect(x, y, 36, 40); g.fillStyle = "rgba(255,255,255,0.15)"; g.fillRect(x + 3, y + 3, 30, 6); }
});
/** o osciloscópio do radar em terra: verde, anéis e a varredura (vazia: nada) */
const scopeTex = () => ctex("scope25", 512, 512, (g) => {
  const gr = g.createRadialGradient(256, 256, 10, 256, 256, 250); gr.addColorStop(0, "#0b2a14"); gr.addColorStop(1, "#04140a"); g.fillStyle = gr; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill();
  g.strokeStyle = "rgba(90,255,140,0.45)"; g.lineWidth = 3; for (const rr of [60, 120, 180, 240]) { g.beginPath(); g.arc(256, 256, rr, 0, 7); g.stroke(); }
  g.beginPath(); g.moveTo(16, 256); g.lineTo(496, 256); g.moveTo(256, 16); g.lineTo(256, 496); g.stroke();
});
const sweepTex = () => ctex("sweep25", 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512);
  for (let k = 0; k < 60; k++) { const a0 = -Math.PI / 2 - (k / 60) * 1.1; g.fillStyle = `rgba(120,255,150,${0.55 * (1 - k / 60) ** 2})`; g.beginPath(); g.moveTo(256, 256); g.arc(256, 256, 246, a0 - 0.02, a0 + 0.001); g.closePath(); g.fill(); }
  g.strokeStyle = "rgba(200,255,210,0.95)"; g.lineWidth = 5; g.beginPath(); g.moveTo(256, 256); g.lineTo(256, 10); g.stroke();
});
const dialTex = () => ctex("dial25", 512, 512, (g) => {
  g.fillStyle = "#f3f0e4"; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill();
  g.strokeStyle = "#1c1a1a"; g.lineWidth = 18; g.beginPath(); g.arc(256, 256, 238, 0, 7); g.stroke();
  for (let i = 0; i < 60; i++) { const a = (i / 60) * Math.PI * 2, r0 = i % 5 ? 212 : 196; g.lineWidth = i % 5 ? 4 : 10; g.beginPath(); g.moveTo(256 + Math.sin(a) * r0, 256 - Math.cos(a) * r0); g.lineTo(256 + Math.sin(a) * 224, 256 - Math.cos(a) * 224); g.stroke(); }
  g.fillStyle = "#1c1a1a"; g.font = "bold 54px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  for (let i = 1; i <= 12; i++) { const a = (i / 12) * Math.PI * 2; g.fillText(String(i), 256 + Math.sin(a) * 156, 256 - Math.cos(a) * 156); }
});
const coverTex = (key: string, col: string, text: string, stamp: boolean) => ctex(key, 512, 640, (g, r) => {
  g.fillStyle = col; g.fillRect(0, 0, 512, 640);
  for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(0,0,0,${0.02 + r() * 0.05})`; g.fillRect(r() * 512, r() * 640, 1 + r() * 3, 4 + r() * 20); }
  g.strokeStyle = "rgba(0,0,0,0.35)"; g.lineWidth = 6; g.strokeRect(20, 20, 472, 600);
  g.fillStyle = "rgba(20,18,16,0.85)"; g.font = "bold 46px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 256, 150);
  if (stamp) { g.save(); g.translate(256, 380); g.rotate(-0.18); g.strokeStyle = "#c01818"; g.lineWidth = 12; g.strokeRect(-200, -62, 400, 124); g.fillStyle = "#c01818"; g.font = "bold 70px Poppins, sans-serif"; g.fillText("СЕКРЕТНО", 0, 6); g.restore(); }
});
const pageTex = () => ctex("page25", 1024, 640, (g, r) => {
  g.fillStyle = "#efe9d8"; g.fillRect(0, 0, 1024, 640); g.fillStyle = "#c9bfa6"; g.fillRect(508, 0, 8, 640);
  for (let side = 0; side < 2; side++) for (let i = 0; i < 18; i++) { g.strokeStyle = "rgba(60,80,140,0.35)"; g.lineWidth = 2; const y = 60 + i * 30, x0 = 40 + side * 512; g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 + 430, y); g.stroke();
    if (side === 0 || i < 7) { g.strokeStyle = "rgba(30,30,50,0.75)"; g.lineWidth = 3; g.beginPath(); g.moveTo(x0 + 6, y - 6); let x = x0 + 6; while (x < x0 + 60 + r() * 360) { x += 8 + r() * 14; g.lineTo(x, y - 6 - r() * 10); } g.stroke(); } }
});
const signTex = () => ctex("placa_inscrevase25", 1024, 360, (g, r) => {
  const W = 1024, H = 360; g.fillStyle = "#2d3a2c"; g.fillRect(0, 0, W, H); g.strokeStyle = "#e9b913"; g.lineWidth = 12; g.strokeRect(20, 20, W - 40, H - 40);
  const bx = 150, by = 180; g.fillStyle = "#e9b913";
  g.beginPath(); g.moveTo(bx - 56, by + 50); g.quadraticCurveTo(bx - 46, by + 32, bx - 44, by - 8); g.arc(bx, by - 8, 44, Math.PI, 0); g.quadraticCurveTo(bx + 46, by + 32, bx + 56, by + 50); g.closePath(); g.fill();
  g.beginPath(); g.arc(bx, by + 64, 16, 0, 7); g.fill();
  g.font = "bold 92px Poppins, sans-serif"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText("INSCREVA-SE", 236, H / 2);
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(45,58,44,${0.3 + r() * 0.4})`; g.fillRect(r() * W, r() * H, 6 + r() * 24, 2 + r() * 3); }
});
// ---- órbita ----
const earthTex = () => ctex("earth25b", 2048, 1024, (g, r) => {
  const W = 2048, H = 1024, px = (lon: number) => ((lon + 180) / 360) * W, py = (lat: number) => ((90 - lat) / 180) * H;
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, "#14365e"); gr.addColorStop(0.5, "#1c4f86"); gr.addColorStop(1, "#14365e"); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (const L of LANDS) { g.beginPath(); L.forEach(([lo, la], i) => (i ? g.lineTo(px(lo), py(la)) : g.moveTo(px(lo), py(la)))); g.closePath(); g.fillStyle = "#5d7a4a"; g.fill();
    g.save(); g.clip(); for (let i = 0; i < 900; i++) { g.fillStyle = ["#6a8a4a", "#8a7a52", "#3f6a36", "#9a8a5e"][i % 4]; g.globalAlpha = 0.35; g.beginPath(); g.arc(r() * W, r() * H, 6 + r() * 26, 0, 7); g.fill(); } g.restore(); g.globalAlpha = 1; }
  g.fillStyle = "#e8eef4"; g.fillRect(0, 0, W, py(72)); g.fillRect(0, py(-68), W, H);
});
const cloudTex = () => ctex("clouds25c", 4096, 2048, (g, r) => {   // pente fino: nuvens em faixas, pequenas e alongadas (as bolhas grandes viravam borrão)
  g.clearRect(0, 0, 4096, 2048);
  for (let i = 0; i < 9000; i++) { const lat = (r() - 0.5) * 140 + (r() < 0.5 ? 25 : -25) * r(), x = r() * 4096, y = ((90 - lat) / 180) * 2048;
    const rx = 8 + r() * 30, ry = 3 + r() * 9, a = 0.18 + r() * 0.45; g.save(); g.translate(x, y); g.rotate((r() - 0.5) * 0.5); g.scale(rx, ry);
    const gg = g.createRadialGradient(0, 0, 0, 0, 0, 1); gg.addColorStop(0, `rgba(255,255,255,${a})`); gg.addColorStop(0.7, `rgba(255,255,255,${a * 0.5})`); gg.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gg; g.beginPath(); g.arc(0, 0, 1, 0, 7); g.fill(); g.restore(); }
});
const glowTex = () => ctex("glow25", 256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.2, "rgba(255,250,235,0.85)"); gr.addColorStop(0.5, "rgba(255,230,190,0.25)"); gr.addColorStop(1, "rgba(255,220,180,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
const solarTex = () => ctex("solar25", 512, 256, (g) => { g.fillStyle = "#1a2a5a"; g.fillRect(0, 0, 512, 256); g.strokeStyle = "#8fa6d8"; g.lineWidth = 3;
  for (let x = 0; x <= 512; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); } for (let y = 0; y <= 256; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); } });

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private screenMat!: THREE.MeshBasicMaterial; private screenGlow = new THREE.PointLight("#ff3020", 0, 16, 1.6);
  private beacons: { g: THREE.Group; light: THREE.SpotLight; lamp: THREE.MeshBasicMaterial }[] = [];
  private fluo: THREE.MeshBasicMaterial[] = []; private fluoL: THREE.PointLight[] = [];
  private deskL = new THREE.PointLight("#ffd9a0", 0, 4.5, 1.8);
  private sweep!: THREE.Mesh; private scopeL = new THREE.PointLight("#60ff90", 0, 2.2, 2);
  private handset = new THREE.Group(); private cord!: THREE.Mesh; private cordBase = new THREE.Vector3();
  private folder = new THREE.Group();
  private clockM = new THREE.Group(); private clockH = new THREE.Group();
  private lampsOn!: THREE.MeshBasicMaterial;
  private orbit = new THREE.Group(); private bunker = new THREE.Group();
  private clouds!: THREE.Mesh; private glint!: THREE.Sprite; private stars!: THREE.Points; private sunSprite!: THREE.Sprite;

  constructor(_kit: Kit) {
    const R = this.root;
    R.add(this.bunker, this.orbit);
    // ---- céu (só aparece na órbita: preto com o brilho da atmosfera embaixo) ----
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
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(2600, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 0.4);
    this.sun = new THREE.DirectionalLight("#eef4ff", 2.0); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);

    // ---- materiais ----
    const M: Record<string, THREE.Material> = {};
    M.wall = lam("wall25", () => ({ map: wallTex() }));
    M.floor = lam("floor25", () => ({ map: floorTex() }));
    M.ceil = lam("ceil25", () => ({ color: "#9a9e92" }));
    M.concrete = lam("concrete25", () => ({ color: "#8a8f82" }));
    M.steel = twoTone(new THREE.MeshPhongMaterial({ color: "#6e7672", specular: "#c8d0cc", shininess: 40 }));
    M.steelD = twoTone(new THREE.MeshPhongMaterial({ color: "#6e7672", specular: "#c8d0cc", shininess: 40, side: THREE.DoubleSide }));   // v3: o tubo aberto do telescópio
    M.dark = lam("dark25", () => ({ color: "#2b2f2e" }));
    M.console = lam("console25", () => ({ color: "#7b827e" }));
    M.panel = lam("panel25", () => ({ map: panelTex() }));
    M.desk = lam("desk25", () => ({ color: "#6a5a46" }));
    M.deskTop = lam("deskTop25", () => ({ color: "#3e4a40" }));
    M.rail = twoTone(new THREE.MeshPhongMaterial({ color: "#c9c3a6", specular: "#ffffff", shininess: 50 }));
    M.pipe = twoTone(new THREE.MeshPhongMaterial({ color: "#8a9488", specular: "#e0e6e0", shininess: 30 }));
    M.pipeR = lam("pipeR25", () => ({ color: "#8a2e24" }));
    M.phone = twoTone(new THREE.MeshPhongMaterial({ color: "#c81e1e", specular: "#ffc8c0", shininess: 60 }));
    M.black = lam("black25", () => ({ color: "#161516" }));
    M.book = lam("book25", () => ({ map: coverTex("bookCover25", "#3a4a72", "ЖУРНАЛ", false) }));
    M.page = lam("page25", () => ({ map: pageTex() }));
    M.folder = lam("folder25", () => ({ map: coverTex("folder25", "#c9a86a", "ДЕЛО", true), side: THREE.DoubleSide }));
    M.dial = lam("dial25", () => ({ map: dialTex() }));
    M.sign = lam("sign25", () => ({ map: signTex() }));
    M.lampShade = twoTone(new THREE.MeshPhongMaterial({ color: "#2f4a3a", specular: "#a0c0b0", shininess: 40 }));
    this.lampsOn = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.3, 0.5) });
    const lampG = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.4, 1.8, 0.6) }), lampR = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 0.3, 0.2) });

    const b = new Batch();
    const { x0, x1, z0, z1, h } = ROOM;
    // ---- a sala: piso, paredes, teto (faces para dentro) ----
    b.add(quad(V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0), V(x0, 0, z0), (x1 - x0) / 8, (z1 - z0) / 8), M.floor);
    b.add(quad(V(x1, 0, z1), V(x0, 0, z1), V(x0, h, z1), V(x1, h, z1), (x1 - x0) / 9, 1), M.wall);
    b.add(quad(V(x0, 0, z0), V(x1, 0, z0), V(x1, h, z0), V(x0, h, z0), (x1 - x0) / 9, 1), M.wall);
    b.add(quad(V(x0, 0, z1), V(x0, 0, z0), V(x0, h, z0), V(x0, h, z1), (z1 - z0) / 9, 1), M.wall);
    b.add(quad(V(x1, 0, z0), V(x1, 0, z1), V(x1, h, z1), V(x1, h, z0), (z1 - z0) / 9, 1), M.wall);
    b.add(quad(V(x0, h, z0), V(x1, h, z0), V(x1, h, z1), V(x0, h, z1)), M.ceil);
    // vigas e dutos no teto
    for (let z = z0 + 1.5; z < z1; z += 3.4) b.add(boxGeo(V(x0, h - 0.45, z - 0.18), V(x1, h, z + 0.18)), M.concrete);
    for (const [px, col] of [[-6.5, M.pipe], [-6.0, M.pipeR], [6.2, M.pipe], [6.7, M.pipe]] as [number, THREE.Material][]) b.add(new THREE.CylinderGeometry(0.13, 0.13, z1 - z0, 14).rotateX(Math.PI / 2), col, at(px, h - 0.75, (z0 + z1) / 2));
    // luminárias fluorescentes (caixa + tubo emissivo); cada uma com uma luz pontual fraca
    for (let z = z0 + 3.2; z < z1 - 1; z += 3.4) for (const lx of [-4.5, 0, 4.5]) {
      b.add(boxGeo(V(lx - 0.75, h - 0.62, z - 0.22), V(lx + 0.75, h - 0.48, z + 0.22)), M.steel);
      const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.6, 1.7) }); const tube = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.05, 0.3), m); tube.position.set(lx, h - 0.64, z); tube.layers.set(NOINK); this.bunker.add(tube); this.fluo.push(m);
      if (lx === 0) { const L = new THREE.PointLight("#e8f2ff", 0, 9, 1.5); L.position.set(lx, h - 0.9, z); this.bunker.add(L); this.fluoL.push(L); }
    }
    // ---- a tela grande do mapa (moldura de aço e a imagem emissiva) ----
    const S = SCREEN;
    b.add(boxGeo(V(S.x0 - 0.35, S.y0 - 0.35, S.z - 0.05), V(S.x1 + 0.35, S.y1 + 0.35, ROOM.z1)), M.dark);
    this.screenMat = new THREE.MeshBasicMaterial({ map: screenTex("alarm", 1, true), color: new THREE.Color(1.25, 1.25, 1.25) });
    const scr = new THREE.Mesh(quad(V(S.x1, S.y0, S.z - 0.06), V(S.x0, S.y0, S.z - 0.06), V(S.x0, S.y1, S.z - 0.06), V(S.x1, S.y1, S.z - 0.06)), this.screenMat);
    this.bunker.add(scr); this.screenGlow.position.set(0, 3.5, S.z - 2.2); this.bunker.add(this.screenGlow);
    // ---- a fileira de consoles dos operadores (nível de baixo) ----
    const consoleUnit = (cx: number, cz: number, w: number) => {
      b.add(boxGeo(V(cx - w / 2, 0, cz - 0.35), V(cx + w / 2, 0.78, cz + 0.45)), M.console);
      const pg = quad(V(cx - w / 2, 0.78, cz - 0.35), V(cx + w / 2, 0.78, cz - 0.35), V(cx + w / 2, 1.25, cz + 0.2), V(cx - w / 2, 1.25, cz + 0.2));
      b.add(pg, M.panel);
      b.add(boxGeo(V(cx - w / 2, 1.25, cz + 0.2), V(cx + w / 2, 1.6, cz + 0.45)), M.console);
      const r = rng(Math.round(cx * 10 + cz));
      for (let i = 0; i < 9; i++) { const lx = cx - w / 2 + 0.12 + (i / 8) * (w - 0.24); const m = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.04, 0.012), [lampG, lampR, this.lampsOn][Math.floor(r() * 3)]); m.position.set(lx, 1.45, cz + 0.195); m.layers.set(NOINK); this.bunker.add(m); }
    };
    for (let cx = -6; cx <= 6; cx += 2.4) consoleUnit(cx, ROW_Z, 2.2);
    for (let cx = -4.8; cx <= 4.8; cx += 2.4) consoleUnit(cx, ROW_Z + 2.4, 2.2);
    // ---- a plataforma do oficial (degrau, frente de aço, corrimão) ----
    b.add(boxGeo(V(PLAT.x0, 0, PLAT.z0), V(PLAT.x1, PLAT.y, PLAT.z1), 2), M.concrete);
    b.add(quad(V(PLAT.x0, PLAT.y + 0.002, PLAT.z1), V(PLAT.x1, PLAT.y + 0.002, PLAT.z1), V(PLAT.x1, PLAT.y + 0.002, PLAT.z0), V(PLAT.x0, PLAT.y + 0.002, PLAT.z0), (PLAT.x1 - PLAT.x0) / 8, (PLAT.z1 - PLAT.z0) / 8), M.floor);
    for (let x = PLAT.x0 + 0.1; x <= PLAT.x1 - 0.05; x += 1.5) b.add(new THREE.CylinderGeometry(0.03, 0.03, 1.0, 10), M.rail, at(x, PLAT.y + 0.5, PLAT.z1 - 0.06));
    b.add(new THREE.CylinderGeometry(0.035, 0.035, PLAT.x1 - PLAT.x0, 12).rotateZ(Math.PI / 2), M.rail, at(0, PLAT.y + 1.0, PLAT.z1 - 0.06));
    for (let i = 0; i < 4; i++) b.add(boxGeo(V(PLAT.x1 + 0.0, (PLAT.y / 4) * i, PLAT.z0 + 1 + 0.0), V(PLAT.x1 + 0.3 * (4 - i), (PLAT.y / 4) * (i + 1), PLAT.z0 + 2.4)), M.concrete);
    // ---- a mesa dele (tampo verde, gaveteiros) ----
    b.add(boxGeo(V(DESK.x0, PLAT.y, DESK.z0 + 0.1), V(DESK.x0 + 0.5, DESK.top - 0.04, DESK.z1)), M.desk);
    b.add(boxGeo(V(DESK.x1 - 0.5, PLAT.y, DESK.z0 + 0.1), V(DESK.x1, DESK.top - 0.04, DESK.z1)), M.desk);
    b.add(boxGeo(V(DESK.x0, DESK.top - 0.04, DESK.z0), V(DESK.x1, DESK.top, DESK.z1)), M.deskTop);
    b.add(boxGeo(V(DESK.x0 + 0.5, DESK.top - 0.35, DESK.z1 - 0.05), V(DESK.x1 - 0.5, DESK.top - 0.04, DESK.z1)), M.desk);   // painel da frente (para o lado da tela)
    // um pequeno painel de comando na mesa (sem nenhum "botão vermelho" de lançar: ele não lança nada)
    b.add(boxGeo(V(-0.25, DESK.top, DESK.z1 - 0.28), V(0.45, DESK.top + 0.12, DESK.z1 - 0.06)), M.console);
    b.add(quad(V(-0.25, DESK.top + 0.12, DESK.z1 - 0.28), V(0.45, DESK.top + 0.12, DESK.z1 - 0.28), V(0.45, DESK.top + 0.12, DESK.z1 - 0.06), V(-0.25, DESK.top + 0.12, DESK.z1 - 0.06)), M.panel);
    // o telefone (base vermelha com gancho); o fone é separado (anda)
    const [phx, phy, phz] = PHONE;
    b.add(boxGeo(V(phx - 0.12, phy, phz - 0.1), V(phx + 0.12, phy + 0.07, phz + 0.1)), M.phone);
    b.add(boxGeo(V(phx - 0.1, phy + 0.07, phz - 0.06), V(phx + 0.1, phy + 0.085, phz + 0.06)), M.phone);
    b.add(new THREE.CylinderGeometry(0.045, 0.045, 0.012, 20), M.black, at(phx, phy + 0.09, phz + 0.0));
    { const hb = new Batch(); hb.add(boxGeo(V(-0.11, -0.015, -0.025), V(0.11, 0.015, 0.025)), M.phone);
      for (const s of [-1, 1]) hb.add(new THREE.CylinderGeometry(0.035, 0.03, 0.04, 16).rotateZ(Math.PI / 2).translate(0, 0, 0).rotateZ(Math.PI / 2), M.phone, at(s * 0.1, -0.02, 0));
      hb.build(this.handset); this.bunker.add(this.handset); }
    this.cordBase.set(phx - 0.12, phy + 0.03, phz);
    this.cord = new THREE.Mesh(new THREE.BufferGeometry(), M.black); this.cord.castShadow = true; this.bunker.add(this.cord);
    // o diário de bordo aberto e a pasta "СЕКРЕТНО" (dobradiça na borda esquerda)
    const [lbx, lby, lbz] = LOGBOOK;
    b.add(boxGeo(V(lbx - 0.24, lby, lbz - 0.16), V(lbx + 0.24, lby + 0.025, lbz + 0.16)), M.book);
    b.add(quad(V(lbx - 0.23, lby + 0.027, lbz + 0.15), V(lbx + 0.23, lby + 0.027, lbz + 0.15), V(lbx + 0.23, lby + 0.027, lbz - 0.15), V(lbx - 0.23, lby + 0.027, lbz - 0.15)), M.page);
    { const fm = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.006, 0.34).translate(0.25, 0, 0), M.folder); fm.castShadow = true; this.folder.add(fm); this.folder.position.set(lbx - 0.25, lby + 0.03, lbz); this.bunker.add(this.folder); }
    // luminária de mesa (haste e cúpula verde)
    b.add(new THREE.CylinderGeometry(0.1, 0.11, 0.03, 18), M.lampShade, at(-1.15, DESK.top, 2.15));
    b.add(new THREE.CylinderGeometry(0.012, 0.012, 0.42, 8).rotateX(0.35), M.steel, at(-1.15, DESK.top + 0.2, 2.08));
    b.add(new THREE.CylinderGeometry(0.05, 0.16, 0.14, 20, 1, true), M.lampShade, at(-1.15, DESK.top + 0.42, 1.96));
    this.deskL.position.set(-1.15, DESK.top + 0.32, 1.96); this.bunker.add(this.deskL);
    // cinzeiro, caneta e xícara (detalhes)
    b.add(new THREE.CylinderGeometry(0.06, 0.05, 0.03, 16), M.steel, at(0.15, DESK.top, 1.75));
    b.add(new THREE.CylinderGeometry(0.04, 0.035, 0.08, 16), lam("cup25", () => ({ color: "#efece2" })), at(-1.0, DESK.top, 1.7));
    b.add(new THREE.CylinderGeometry(0.005, 0.005, 0.14, 6).rotateZ(Math.PI / 2).rotateY(0.4), M.black, at(-0.2, DESK.top + 0.035, 1.82));
    // ---- o console do radar em terra (osciloscópio redondo, virado para +x, à esquerda da mesa) ----
    const [sx, sy, sz] = SCOPE;
    b.add(boxGeo(V(sx - 0.55, PLAT.y, sz - 0.6), V(sx + 0.05, sy + 0.55, sz + 0.6)), M.console);
    b.add(quad(V(sx + 0.051, PLAT.y + 0.2, sz + 0.6), V(sx + 0.051, PLAT.y + 0.2, sz - 0.6), V(sx + 0.051, sy - 0.32, sz - 0.6), V(sx + 0.051, sy - 0.32, sz + 0.6)), M.panel);
    b.add(new THREE.CylinderGeometry(0.36, 0.36, 0.08, 40).rotateZ(Math.PI / 2), M.dark, at(sx + 0.08, sy, sz));
    { const scope = new THREE.Mesh(new THREE.CircleGeometry(0.3, 48).rotateY(Math.PI / 2), new THREE.MeshBasicMaterial({ map: scopeTex(), color: new THREE.Color(1.2, 1.2, 1.2) })); scope.position.set(sx + 0.125, sy, sz); this.bunker.add(scope);
      this.sweep = new THREE.Mesh(new THREE.CircleGeometry(0.3, 48), new THREE.MeshBasicMaterial({ map: sweepTex(), transparent: true, depthWrite: false, color: new THREE.Color(1.6, 1.6, 1.6) }));
      this.sweep.position.set(sx + 0.13, sy, sz); this.sweep.rotation.y = Math.PI / 2; this.sweep.layers.set(NOINK); this.bunker.add(this.sweep);
      this.scopeL.position.set(sx + 0.5, sy, sz); this.bunker.add(this.scopeL); }
    // ---- o relógio de parede (parede sul, atrás dele, virado para +z) ----
    { const [cx, cy, cz] = CLOCK, R0 = 0.62;
      b.add(new THREE.CylinderGeometry(R0 + 0.06, R0 + 0.06, 0.1, 40).rotateX(Math.PI / 2), M.dark, at(cx, cy, cz + 0.05));
      const d = new THREE.Mesh(new THREE.CircleGeometry(R0, 48), M.dial); d.position.set(cx, cy, cz + 0.105); this.bunker.add(d);
      const hand = (g: THREE.Group, len: number, w: number) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, len, 0.012).translate(0, len / 2 - 0.05, 0), M.black); m.castShadow = true; g.add(m); g.position.set(cx, cy, cz + 0.12); this.bunker.add(g); };
      hand(this.clockH, 0.34, 0.05); hand(this.clockM, 0.52, 0.032); }
    // a placa INSCREVA-SE (§12), discreta, na parede leste
    b.add(quad(V(ROOM.x1 - 0.02, 2.2, 5.6), V(ROOM.x1 - 0.02, 2.2, 7.1), V(ROOM.x1 - 0.02, 2.73, 7.1), V(ROOM.x1 - 0.02, 2.73, 5.6)), M.sign);
    // armários de aço, extintor e cabos no chão (detalhes da sala)
    for (const cz of [-2.6, -1.3]) b.add(boxGeo(V(ROOM.x0, 0, cz), V(ROOM.x0 + 0.6, 2.1, cz + 1.2)), M.console);
    b.add(new THREE.CylinderGeometry(0.09, 0.09, 0.55, 16), lam("ext25", () => ({ color: "#b01c1c" })), at(ROOM.x1 - 0.2, 0.25, 9.6));
    b.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-6, 0.02, ROW_Z + 0.6), V(-3, 0.03, 4.2), V(-3.4, 0.03, 3.6)]), 30, 0.035, 6), M.black);
    // ---- as sirenes giratórias (duas, no alto das paredes laterais) ----
    for (const [bx, bz, ry] of [[ROOM.x0 + 0.25, 8.0, Math.PI / 2], [ROOM.x1 - 0.25, 8.0, -Math.PI / 2], [ROOM.x0 + 0.25, 0.5, Math.PI / 2]] as [number, number, number][]) {
      b.add(boxGeo(V(bx - 0.16, 4.7, bz - 0.16), V(bx + 0.16, 4.82, bz + 0.16)), M.dark);
      const lamp = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 0.25, 0.15), transparent: true, opacity: 0.95 });
      const dome = new THREE.Mesh(new THREE.SphereGeometry(0.15, 18, 12, 0, Math.PI * 2, 0, Math.PI / 2), lamp); dome.position.set(bx, 4.82, bz); dome.layers.set(NOINK); this.bunker.add(dome);
      const g = new THREE.Group(); g.position.set(bx, 4.9, bz); const L = new THREE.SpotLight("#ff2a1a", 0, 18, 0.55, 0.6, 1.2); L.position.set(0, 0, 0); L.target.position.set(4, -1.5, 0); g.add(L, L.target); this.bunker.add(g);
      this.beacons.push({ g, light: L, lamp }); void ry;
    }
    b.build(this.bunker);

    // ---- a órbita: Terra, nuvens, atmosfera, estrelas, satélite, o sol ----
    const earth = new THREE.Mesh(new THREE.SphereGeometry(EARTH_R, 192, 96), lam("earth25toon", () => ({ map: TERRA ? TERRA.dia : earthTex() })));
    earth.position.set(...EARTH_C); earth.rotation.set(-2.2516, -0.3899, 3.1261); earth.receiveShadow = false; this.orbit.add(earth);   // Montana (47° N, 110° O) embaixo da câmera, o norte para o fundo
    this.clouds = new THREE.Mesh(new THREE.SphereGeometry(EARTH_R + 6, 192, 96), twoTone(new THREE.MeshLambertMaterial(TERRA ? { color: "#ffffff", alphaMap: TERRA.nuvens, transparent: true, depthWrite: false } : { map: cloudTex(), transparent: true, depthWrite: false })));
    this.clouds.position.set(...EARTH_C); this.clouds.rotation.copy(earth.rotation); this.clouds.layers.set(NOINK); this.orbit.add(this.clouds);
    const atm = new THREE.Mesh(new THREE.SphereGeometry(EARTH_R + 14, 96, 48), new THREE.ShaderMaterial({   // pente fino: só a borda brilha (fresnel), sem véu branco por cima da Terra
      vertexShader: "varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }",
      fragmentShader: "varying vec3 vN; varying vec3 vV; void main(){ float r = pow(1.0 - max(dot(vN, vV), 0.0), 4.0); gl_FragColor = vec4(vec3(0.45, 0.7, 1.6) * r * 1.6, r); }",
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    atm.position.set(...EARTH_C); atm.layers.set(NOINK); this.orbit.add(atm);
    { const n = 2200, pos = new Float32Array(n * 3), r = rng(2501); for (let i = 0; i < n; i++) { const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(1 - u * u); pos.set([s * Math.cos(a) * 2400, Math.abs(u) * 2400 * 0.9 + 100, s * Math.sin(a) * 2400], i * 3); }
      const gg = new THREE.BufferGeometry(); gg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.stars = new THREE.Points(gg, new THREE.PointsMaterial({ color: new THREE.Color(1.3, 1.3, 1.4), size: 2.2, sizeAttenuation: false, depthWrite: false })); this.stars.layers.set(NOINK); this.stars.frustumCulled = false; this.orbit.add(this.stars); }
    { const sb = new Batch(), [sx2, sy2, sz2] = SAT, gold = twoTone(new THREE.MeshPhongMaterial({ color: "#d8a84a", specular: "#fff0c0", shininess: 80 }));
      const sol = lam("solar25", () => ({ map: solarTex() }));
      sb.add(new THREE.CylinderGeometry(0.55, 0.55, 1.8, 24).rotateZ(Math.PI / 2), gold, at(sx2, sy2, sz2));
      // v3: o telescópio aponta para o brilho nas nuvens (TEL_A); a boca larga fica para esse lado, com a lente logo dentro
      { const qa = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...TEL_A));
        const tube = new THREE.CylinderGeometry(0.42, 0.3, TEL_LEN, 28, 1, true).applyQuaternion(qa);
        sb.add(tube, M.steelD, at(...TEL_C));
        sb.add(new THREE.CylinderGeometry(0.3, 0.3, 0.01, 28).translate(0, -TEL_LEN / 2, 0).applyQuaternion(qa), M.steel, at(...TEL_C));
        const lens = new THREE.Mesh(new THREE.CircleGeometry(LENS_R + 0.02, 64), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.03, 0.07, 0.14) }));
        lens.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...TEL_A)); lens.position.set(...LENS); this.orbit.add(lens);
        // o reflexo do sol, do brilho nas nuvens até a lente (o "sinal" que a câmera segue)
        const g0 = new THREE.Vector3(...GLINT), l0 = new THREE.Vector3(...LENS), len = g0.distanceTo(l0);
        const ray = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 2.5, len, 24, 1, true).translate(0, -len / 2, 0),
          new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.35, 1.05), transparent: true, opacity: 0.13, blending: THREE.AdditiveBlending, depthWrite: false }));
        ray.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...TEL_A).negate()); ray.position.copy(l0); ray.layers.set(NOINK); this.orbit.add(ray); }
      for (const s of [-1, 1]) { sb.add(boxGeo(V(sx2 + s * 0.9, sy2 - 0.02, sz2 - 0.05), V(sx2 + s * 1.1, sy2 + 0.02, sz2 + 0.05)), M.steel);
        sb.add(boxGeo(V(Math.min(sx2 + s * 1.1, sx2 + s * 3.9), sy2 - 0.012, sz2 - 0.75), V(Math.max(sx2 + s * 1.1, sx2 + s * 3.9), sy2 + 0.012, sz2 + 0.75)), sol); }
      sb.add(new THREE.CylinderGeometry(0.01, 0.01, 1.4, 6), M.steel, at(sx2 - 0.4, sy2 + 0.5, sz2)); sb.build(this.orbit); }
    this.glint = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: new THREE.Color(7.0, 6.4, 5.2), depthWrite: false, fog: false, transparent: true }));
    this.glint.position.set(...GLINT); this.glint.scale.set(80, 20, 1); this.glint.layers.set(NOINK); this.orbit.add(this.glint);   // brilho achatado sobre o topo das nuvens (reflexo), não uma bola
    this.sunSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: new THREE.Color(8, 7.4, 6.0), depthWrite: false, fog: false }));
    this.sunSprite.scale.set(160, 160, 1); this.sunSprite.layers.set(NOINK); this.orbit.add(this.sunSprite);
    void ORB; void E;
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** a tela, as sirenes, o osciloscópio, o relógio, o fone, a pasta, pelo tempo */
  private props(t: number, right: THREE.Vector3) {
    const al = alarmOn(t), n = missiles(t);
    this.screenMat.map = t > PORTAL_IN[0] && t < 46.4 ? satViewTex() : al ? screenTex("alarm", n, blinkOn(t)) : screenTex("calm", 0, false);
    const win = t >= PORTAL_IN[0] && t < 46.4;   // v3: a tela vira a janela para a órbita (luz azulada da Terra)
    this.screenGlow.color.set(al ? "#ff3020" : win ? "#9cc4ff" : "#40e0c0"); this.screenGlow.intensity = al ? (blinkOn(t) ? 9 : 4) : win ? 3.2 : 2.5;
    const bk = beaconAt(t);
    this.beacons.forEach((B, i) => { B.g.rotation.y = t * 5.2 + i * 2.1; B.light.intensity = al ? 26 : 0; B.lamp.color.setRGB(al ? 0.6 + 1.9 * bk : 0.35, al ? 0.08 + 0.2 * bk : 0.05, al ? 0.05 + 0.1 * bk : 0.04); });
    // fluorescentes: fracas no alarme (a sala fica vermelha), normais depois
    this.fluo.forEach((m) => m.color.setRGB(al ? 0.9 : 1.6, al ? 0.95 : 1.65, al ? 1.0 : 1.7));
    this.fluoL.forEach((L) => (L.intensity = al ? 3 : 7));
    this.deskL.intensity = 2.2;
    this.sweep.rotation.x = -t * 3.4; this.scopeL.intensity = 1.2;
    // relógio: pouco depois da meia-noite (sem horário exato na fala; o mostrador anda com o vídeo)
    const mn = 14 + t / 60, hr = mn / 60;
    this.clockM.rotation.z = -(mn / 60) * Math.PI * 2; this.clockH.rotation.z = -(hr / 12) * Math.PI * 2;
    // o fone e o fio
    const hp = handsetPos(t, right); this.handset.position.set(...hp);
    this.handset.rotation.set(0, 0, 0); const hk = c01((hp[1] - PHONE[1] - 0.1) / 0.3); this.handset.rotation.z = 1.35 * hk; this.handset.rotation.y = -0.2 * hk;
    { const a = this.cordBase.clone(), c = V(hp[0] - 0.09 * (1 - hk), hp[1] - 0.03, hp[2]), mid = a.clone().lerp(c, 0.5); mid.y -= 0.12 + 0.1 * hk;
      const g = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, c), 24, 0.006, 5); this.cord.geometry.dispose(); this.cord.geometry = g; }
    // a pasta fecha por cima do diário
    this.folder.rotation.z = Math.PI * (1 - folderAt(t)) * 0.98;
    // a órbita
    this.glint.material.opacity = 0.5 + 0.5 * Math.sin(t * 7) ** 2;
    void LOGBOOK;
  }

  /** v3: duas camadas (bunker e órbita) desenham no mesmo quadro e dividem os uniforms globais: cada uma repõe os seus */
  private snap: Record<string, any>[] = [];
  reapply() { [TONE, CHAR, CLOUD].forEach((U, i) => { const S = this.snap[i]; if (!S) return; for (const [k, u] of Object.entries(U) as [string, { value: any }][]) { if (typeof u.value === "number") u.value = S[k]; else u.value.copy(S[k]); } }); }
  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, orb = id === 2;
    const L = { ...lightAt(2) }, K = lookAt(2);
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = id === 2 ? 0.4 : 0.012; cam.far = 5200; cam.updateProjectionMatrix(); cam.updateMatrixWorld();   // órbita: near maior (sem z-fighting nuvem x Terra)
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    this.bunker.visible = !orb; this.orbit.visible = orb;
    // luz: no bunker, o "sol" é o teto de fluorescentes (de cima); na órbita, o sol rasante
    const al = alarmOn(t);
    if (orb) { L.lit = [1.05, 1.0, 0.95]; L.shade = [0.03, 0.035, 0.07]; L.lift = [0.0, 0.0, 0.02]; L.charTint = [1, 1, 1]; L.sunI = 3.0; }
    else if (al) { L.lit = [0.72, 0.74, 0.86]; L.shade = [0.12, 0.1, 0.14]; L.lift = [0.04, 0.02, 0.03]; L.charTint = [0.9, 0.74, 0.76]; L.sunI = 1.6; }
    else { L.lit = [1.22, 1.2, 1.12]; L.shade = [0.2, 0.2, 0.24]; L.lift = [0.05, 0.05, 0.07]; L.charTint = [1.0, 0.97, 0.95]; L.sunI = 2.2; }
    const sunDir = orb ? V(...SUN_ORB).normalize() : V(0.18, 1, 0.32).normalize();
    this.hemi.intensity = 0.25; this.sun.color.set(orb ? "#fff2dc" : "#eef4ff"); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.6 + 4, 6, orb ? 30 : 22);
    this.sun.position.copy(focus).addScaledVector(sunDir, orb ? 300 : 40); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 1; sc.far = orb ? 700 : 80; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(0, 0, 0); TONE.uSat.value = orb ? 0.95 : K.sat;
    const bk = beaconAt(t);
    CHAR.uCharTint.value.set(L.charTint[0] + (orb ? 0 : 0.25 * bk), L.charTint[1], L.charTint[2]); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    ["#000005", "#02030a", "#020208", "#010106", "#000003"].forEach((h, i) => untone(h, su["c" + i].value)); su.e.value.set(0.05, 0.2, 0.5, 1.2);
    this.sky.position.copy(cam.position); this.sky.visible = orb;
    scene.fog = null; scene.background = new THREE.Color(orb ? "#000004" : "#101210");
    this.sunSprite.position.copy(cam.position).addScaledVector(sunDir, 2000);
    this.stars.position.set(cam.position.x, 0, cam.position.z);
    this.clouds.rotation.set(-2.2516, -0.3899 + t * 0.0008, 3.1261);
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    this.props(t, right);
    // ---- elenco ----
    const camInfo = { pos: cam.position, right };
    stageSetup("night", camInfo);
    const st: Stage = { places: [], fx: [] };
    if (!orb) ep25(camInfo, t, st);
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
    this.snap = [TONE, CHAR, CLOUD].map((U) => Object.fromEntries(Object.entries(U).map(([k, u]) => [k, typeof u.value === "number" ? u.value : u.value.clone()])));
    return focus;
  }
}
