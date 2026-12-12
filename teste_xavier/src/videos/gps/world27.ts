// Vídeo 27 "Vire à direita": um mundo só, posado pelo tempo do vídeo (f27.ts).
// A rodovia à noite (asfalto, faixa amarela, acostamento, balizadores, cerca, mato, árvores, morros e céu com lua), o seu carro
// (anda de verdade: rodas, faróis com luz e sombra, painel, volante, o celular com o GPS no suporte, o rádio), a placa velha sem
// nome, a estradinha de terra que sai à direita, o carro parado no acostamento e o outdoor sombrio do "INSCREVA-SE" (§12),
// com refletores que piscam e uma lâmpada queimada (pedido do usuário).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { staticFile } from "remotion";
import { Batch, boxGeo, V, lam, Kit, quad } from "./build";
import { ctex, rng } from "./paint";
import { lightAt, lookAt } from "./lights";
import { TONE, CHAR, CLOUD, untone, twoTone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep27 } from "./cast27";
import { FPS, camAt } from "./story";
import { ROAD, LANE_X, DIRT, SIGN, PARKED, BILLBOARD, BB_YAW, CAR, WHEEL_R, WHEEL, PHONE, PHONE_YAW, RADIO, Z_TURN1,
  carZ, wheelRot, gpsAt, GpsState, radioAt, parkedLightsAt, bbLampAt, carSpeed } from "./f27";

/** os assets carregados: o sedã do Blender (public/gps/carro27.glb), a vegetação reduzida (public/gps/env/*.glb), as texturas PBR e os HDRIs
 *  (public/gps/ph, CC0 do Poly Haven; tools/fetch_polyhaven27.py e blender/reduzir27.py) */
type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
let ASSETS: { imp: Record<string, Imp>; tex: Record<string, Tex>; env: THREE.Texture; sky: THREE.Texture } | null = null;
const ENVM = ["fir_tree_01", "island_tree_02", "tree_small_02", "shrub_01", "shrub_03", "grass_medium_01", "grass_medium_02", "fern_02", "dead_tree_trunk", "boulder_01"];
const TEXS = ["asphalt_02", "rocky_trail", "aerial_grass_rock", "forrest_ground_01", "brown_mud_leaves_01"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const gl = new GLTFLoader(), tl = new THREE.TextureLoader(), hl = new HDRLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const hdr = (f: string) => hl.loadAsync(staticFile(f)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; });
    kitP = Promise.all([
      gl.loadAsync(staticFile("gps/carro27.glb")),
      fetch(staticFile("gps/env/impostores.json")).then((r) => r.json() as Promise<Record<string, { w: number; h: number; base: number }>>).then((meta) =>
        Promise.all(Object.entries(meta).map(([n, m]) => tl.loadAsync(staticFile(`gps/env/${n}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [n, { tex: t, ...m }] as const; })))),
      Promise.all(TEXS.map((n) => Promise.all([tex(`gps/ph/${n}/${n}_diff_1k.jpg`, true), tex(`gps/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`gps/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hdr("gps/ph/narrow_moonlit_road/narrow_moonlit_road_2k.hdr"), hdr("gps/ph/qwantani_night_puresky/qwantani_night_puresky_2k.hdr"),
    ]).then(([car, ms, ts, env, sky]) => {
      ASSETS = { imp: Object.fromEntries(ms), tex: Object.fromEntries(ts), env, sky };
      const k: Kit = {}; car.scene.traverse((o) => { if (o.name === "carro" || o.name === "roda") k[o.name] = o; }); return k; });
  }
  return kitP;
};

const at = (x: number, y: number, z: number, ry = 0) => new THREE.Matrix4().makeRotationY(ry).setPosition(x, y, z);
const NIGHT = "#070a14";

// ---------------- texturas ----------------
/** asfalto de 7 × 20 m: grão, remendos, faixas de borda brancas e a central amarela tracejada */
const roadTex = () => ctex("road27", 512, 1464, (g, r) => {
  const W = 512, H = 1464, px = W / 7; g.fillStyle = "#34363a"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 26000; i++) { const c = r() < 0.5 ? "20,20,22" : "120,120,124"; g.fillStyle = `rgba(${c},${0.05 + r() * 0.12})`; g.fillRect(r() * W, r() * H, 1 + r() * 2, 1 + r() * 2); }
  for (let i = 0; i < 6; i++) { g.fillStyle = `rgba(20,20,24,${0.06 + r() * 0.07})`; const w = 30 + r() * 140, h = 40 + r() * 200; g.fillRect(r() * (W - w), r() * (H - h), w, h); }   // remendos
  for (let i = 0; i < 4; i++) { g.strokeStyle = "rgba(15,15,18,0.55)"; g.lineWidth = 2; g.beginPath(); let x = r() * W, y = r() * H; g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 40; y += 20 + r() * 30; g.lineTo(x, y); } g.stroke(); }   // trincas
  g.fillStyle = "rgba(228,228,220,0.85)"; g.fillRect(0.12 * px, 0, 0.13 * px, H); g.fillRect(W - 0.25 * px, 0, 0.13 * px, H);                                // bordas
  g.fillStyle = "rgba(226,178,40,0.9)"; for (let y = 0; y < H; y += H / 2) g.fillRect(W / 2 - 0.06 * px, y, 0.12 * px, H * 0.2);                                   // tracejada (4 m a cada 10 m)
  for (let i = 0; i < 1400; i++) { g.fillStyle = "rgba(52,54,58,0.6)"; g.fillRect(r() * W, r() * H, 2, 2); }                                                    // faixas gastas
});
const shoulderTex = () => ctex("shoulder27", 256, 512, (g, r) => {
  g.fillStyle = "#3e3c38"; g.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 7000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "22,20,18" : "130,124,110"},${0.06 + r() * 0.12})`; g.fillRect(r() * 256, r() * 512, 1 + r() * 3, 1 + r() * 3); }
});
const groundTex = () => ctex("ground27", 1024, 1024, (g, r) => {
  g.fillStyle = "#1f2a1c"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 9000; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? "12,18,10" : "70,88,52"},${0.12 + r() * 0.2})`; g.lineWidth = 1 + r() * 2; const x = r() * 1024, y = r() * 1024; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 8, y - 6 - r() * 16); g.stroke(); }
});
const dirtTex = () => ctex("dirt27", 512, 512, (g, r) => {
  g.fillStyle = "#4a3e30"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "40,30,20" : "140,118,88"},${0.08 + r() * 0.14})`; g.fillRect(r() * 512, r() * 512, 1 + r() * 3, 1 + r() * 3); }
  for (const y of [150, 362]) { g.fillStyle = "rgba(38,30,22,0.35)"; g.fillRect(0, y - 18, 512, 36); }                                                         // sulcos dos pneus
  g.fillStyle = "rgba(48,64,36,0.7)"; for (let i = 0; i < 400; i++) g.fillRect(r() * 512, 230 + (r() - 0.5) * 70, 2, 6 + r() * 10);                              // mato no meio
});
/** o céu: degradê noturno, estrelas, a lua e uma faixa de nuvens */
const skyTex = () => ctex("sky27", 2048, 1024, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, "#03050d"); gr.addColorStop(0.42, "#0b1226"); gr.addColorStop(0.5, "#172038"); gr.addColorStop(0.53, "#0a0d16"); gr.addColorStop(1, "#05060a");
  g.fillStyle = gr; g.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < 1100; i++) { const y = r() * 500, a = 0.25 + r() * 0.7; g.fillStyle = `rgba(230,236,255,${a * (1 - y / 560)})`; const s = r() < 0.06 ? 3 : r() < 0.3 ? 2 : 1; g.fillRect(r() * 2048, y, s, s); }
  for (let i = 0; i < 9; i++) { const x = r() * 2048, y = 300 + r() * 160, w = 200 + r() * 400; const cg = g.createRadialGradient(x, y, 0, x, y, w); cg.addColorStop(0, "rgba(40,50,80,0.35)"); cg.addColorStop(1, "rgba(40,50,80,0)"); g.fillStyle = cg; g.fillRect(x - w, y - w / 3, 2 * w, w / 1.5); }
  const mx = 1460, my = 210, glow = g.createRadialGradient(mx, my, 0, mx, my, 140); glow.addColorStop(0, "rgba(200,215,255,0.55)"); glow.addColorStop(1, "rgba(200,215,255,0)"); g.fillStyle = glow; g.fillRect(mx - 140, my - 140, 280, 280);
  g.fillStyle = "#eef1f8"; g.beginPath(); g.arc(mx, my, 34, 0, 7); g.fill(); g.fillStyle = "rgba(150,160,185,0.5)"; for (const [dx, dy, rr] of [[-10, -8, 8], [12, 6, 6], [-4, 14, 5]]) { g.beginPath(); g.arc(mx + dx, my + dy, rr, 0, 7); g.fill(); }
});
/** a placa velha: verde desbotada, o nome raspado, ferrugem escorrendo */
const signTex = () => ctex("sign27", 640, 400, (g, r) => {
  g.fillStyle = "#2f4a36"; g.fillRect(0, 0, 640, 400); g.strokeStyle = "#cfd6c8"; g.lineWidth = 12; g.strokeRect(18, 18, 604, 364);
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(200,210,190,${0.1 + r() * 0.2})`; g.fillRect(90 + r() * 440, 120 + r() * 120, 8 + r() * 40, 4 + r() * 18); }    // as letras raspadas
  for (let i = 0; i < 14; i++) { const x = r() * 640, y = r() * 200; const gr = g.createLinearGradient(x, y, x, y + 160 + r() * 160); gr.addColorStop(0, "rgba(120,60,20,0.7)"); gr.addColorStop(1, "rgba(120,60,20,0)"); g.fillStyle = gr; g.fillRect(x, y, 6 + r() * 14, 320); }
  for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(90,50,24,${0.4 + r() * 0.4})`; g.beginPath(); g.arc(r() * 640, r() * 400, 4 + r() * 16, 0, 7); g.fill(); }
  g.fillStyle = "#1a1c18"; for (const [x, y] of [[300, 210], [340, 190], [322, 236], [292, 180]]) { g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); }                   // furos de tiro antigos
});
/** o outdoor sombrio: papel preto gasto, "INSCREVA-SE" em letras sujas que descascam e escorrem, o sino e a linha de baixo */
const billboardTex = () => ctex("bb27", 2048, 1024, (g, r) => {
  const W = 2048, H = 1024; g.fillStyle = "#121014"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "60,56,52" : "8,6,8"},${0.2 + r() * 0.3})`; g.fillRect(r() * W, 0, 20 + r() * 120, H); }               // tiras de papel
  for (let i = 0; i < 18; i++) { const x = r() * W, y = r() * H, w = 60 + r() * 260, h = 40 + r() * 200; g.fillStyle = `rgba(70,62,54,${0.3 + r() * 0.3})`; g.fillRect(x, y, w, h); }   // pedaços rasgados
  g.font = "900 300px Poppins, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillStyle = "rgba(120,10,14,0.55)"; g.fillText("INSCREVA-SE", W / 2 + 10, 440 + 12);                                                                     // sombra vermelho-escura
  g.fillStyle = "#d8d2c4"; g.fillText("INSCREVA-SE", W / 2, 440);
  // escorridos das letras
  for (let i = 0; i < 46; i++) { const x = 230 + r() * (W - 460), y = 520 + r() * 20, h = 40 + r() * 260, w = 6 + r() * 12; const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, "rgba(216,210,196,0.9)"); gr.addColorStop(1, "rgba(216,210,196,0)"); g.fillStyle = gr; g.fillRect(x, y, w, h); g.beginPath(); g.arc(x + w / 2, y + h * 0.82, w * 0.7, 0, 7); g.fill(); }
  // descascado: buracos escuros dentro das letras
  for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(18,16,20,${0.6 + r() * 0.4})`; g.beginPath(); g.ellipse(200 + r() * (W - 400), 300 + r() * 280, 6 + r() * 30, 4 + r() * 18, r() * 3, 0, 7); g.fill(); }
  // o sino e a linha de baixo
  const bx = 300, by = 820; g.fillStyle = "#b9b2a2"; g.beginPath(); g.moveTo(bx - 70, by + 60); g.quadraticCurveTo(bx - 56, by + 36, bx - 54, by - 12); g.arc(bx, by - 12, 54, Math.PI, 0); g.quadraticCurveTo(bx + 56, by + 36, bx + 70, by + 60); g.closePath(); g.fill(); g.beginPath(); g.arc(bx, by + 78, 18, 0, 7); g.fill();
  g.font = "700 100px Poppins, sans-serif"; g.textAlign = "left"; g.fillStyle = "#a59c8a"; g.fillText("PRA NÃO PERDER A PARTE 2", 420, 830);
  // sujeira e mofo por cima
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "40,44,30"},${0.08 + r() * 0.18})`; g.fillRect(r() * W, r() * H, 2 + r() * 6, 2 + r() * 6); }
  for (let i = 0; i < 12; i++) { const x = r() * W, gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, "rgba(20,14,10,0.0)"); gr.addColorStop(0.3, "rgba(30,20,12,0.45)"); gr.addColorStop(1, "rgba(30,20,12,0.1)"); g.fillStyle = gr; g.fillRect(x, 0, 10 + r() * 30, H); }   // ferrugem escorrendo da moldura
});
/** a tela do GPS (modo escuro, sem marca): faixa de cima com a seta e a distância, o mapa, a barra de sinal */
const gpsTex = (s: GpsState) => ctex(`gps27_${s.mode}_${s.dist.toFixed(1)}_${s.arrow}_${s.signal}_${s.blink ? 1 : 0}`, 360, 720, (g) => {
  const W = 360, H = 720; g.fillStyle = "#14181f"; g.fillRect(0, 0, W, H);
  // mapa: quadras escuras, a estrada reta (cinza) e, no modo "virar", a rota azul que dobra para a direita no vazio
  g.fillStyle = "#1b2029"; for (let y = 140; y < H; y += 90) for (let x = 10; x < W; x += 110) g.fillRect(x, y, 90, 70);
  g.fillStyle = "#202631"; g.fillRect(0, 140, W, H);
  g.fillStyle = "#3a414e"; g.fillRect(W / 2 - 16, 140, 32, H);
  const off = s.mode === "nosignal" || s.mode === "now";
  const blue = off ? "#2c4f86" : "#3d8bff", turnY = s.mode === "turn" || s.mode === "now" || s.mode === "nosignal" ? Math.max(200, 560 - s.dist * 1.6) : -1;
  g.strokeStyle = blue; g.lineWidth = 16; g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); g.moveTo(W / 2, 640);
  if (turnY > 0 && s.arrow === "right") { g.lineTo(W / 2, turnY); g.lineTo(W + 20, turnY); } else if (s.arrow === "uturn") { g.lineTo(W / 2, 420); g.arc(W / 2 + 40, 420, 40, Math.PI, 0); g.lineTo(W / 2 + 80, 640); } else g.lineTo(W / 2, 140);
  g.stroke();
  // o carro (seta branca)
  g.fillStyle = "#ffffff"; g.beginPath(); g.moveTo(W / 2, 600); g.lineTo(W / 2 + 18, 648); g.lineTo(W / 2, 638); g.lineTo(W / 2 - 18, 648); g.closePath(); g.fill();
  // faixa de cima
  const band = s.mode === "recalc" ? "#4a4f58" : s.mode === "now" ? (s.blink ? "#d43a2a" : "#7a1e16") : off ? "#3a4a3e" : "#1f8a4c";
  g.fillStyle = band; g.fillRect(0, 34, W, 104);
  g.fillStyle = "#ffffff"; g.strokeStyle = "#ffffff"; g.lineWidth = 9;
  const ax = 58, ay = 88;
  if (s.mode === "recalc") { g.beginPath(); g.arc(ax, ay, 22, 0.3, 5.6); g.stroke(); g.font = "600 30px Poppins, sans-serif"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText("Recalculando…", 100, ay); }
  else {
    if (s.arrow === "right") { if (!s.blink) { g.beginPath(); g.moveTo(ax - 14, ay + 26); g.lineTo(ax - 14, ay - 4); g.lineTo(ax + 16, ay - 4); g.stroke(); g.beginPath(); g.moveTo(ax + 14, ay - 18); g.lineTo(ax + 30, ay - 4); g.lineTo(ax + 14, ay + 10); g.closePath(); g.fill(); } }
    else if (s.arrow === "uturn") { g.beginPath(); g.moveTo(ax + 14, ay + 26); g.lineTo(ax + 14, ay - 6); g.arc(ax, ay - 6, 14, 0, Math.PI, true); g.lineTo(ax - 14, ay + 14); g.stroke(); g.beginPath(); g.moveTo(ax - 26, ay + 8); g.lineTo(ax - 14, ay + 26); g.lineTo(ax - 2, ay + 8); g.closePath(); g.fill(); }
    else { g.beginPath(); g.moveTo(ax, ay + 26); g.lineTo(ax, ay - 14); g.stroke(); g.beginPath(); g.moveTo(ax - 15, ay - 8); g.lineTo(ax, ay - 28); g.lineTo(ax + 15, ay - 8); g.closePath(); g.fill(); }
    g.textAlign = "left"; g.textBaseline = "middle";
    const big = s.mode === "now" ? "VIRE AGORA" : s.arrow === "uturn" ? "Retorne" : s.mode === "straight" ? `${s.dist.toFixed(1).replace(".", ",")} km` : `${Math.round(s.dist)} m`;
    const small = s.mode === "now" ? "à direita" : s.arrow === "uturn" ? "e vire à direita" : s.mode === "straight" ? "Siga em frente" : "Vire à direita";
    g.font = `700 ${s.mode === "now" ? 40 : 46}px Poppins, sans-serif`; g.fillText(big, 100, ay - 14); g.font = "500 24px Poppins, sans-serif"; g.fillText(small, 102, ay + 26);
  }
  // barra de status: hora e sinal
  g.fillStyle = "#0c0e12"; g.fillRect(0, 0, W, 34); g.fillStyle = "#d9dde4"; g.font = "600 20px Poppins, sans-serif"; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText("1:10", 14, 18);
  for (let i = 0; i < 4; i++) { g.fillStyle = i < s.signal ? "#d9dde4" : "#3a3e46"; g.fillRect(W - 70 + i * 13, 26 - (i + 1) * 5, 9, (i + 1) * 5); }
  if (s.signal === 0) { g.strokeStyle = "#e0463a"; g.lineWidth = 3; g.beginPath(); g.moveTo(W - 78, 6); g.lineTo(W - 18, 30); g.stroke(); }
  if (s.mode === "nosignal" || s.mode === "now") { g.fillStyle = "rgba(10,12,16,0.65)"; g.fillRect(0, 140, W, 440); g.fillStyle = "#c8ccd4"; g.font = "600 26px Poppins, sans-serif"; g.textAlign = "center"; g.fillText("Sem sinal de GPS", W / 2, 330); }
  // rodapé: chegada
  g.fillStyle = "#0e1116"; g.fillRect(0, H - 70, W, 70); g.fillStyle = "#9aa3b0"; g.font = "500 22px Poppins, sans-serif"; g.textAlign = "center"; g.fillText(s.mode === "nosignal" || s.mode === "now" ? "— : —" : "Chegada 1:24 · 14 km", W / 2, H - 34);
});
/** o rádio: "FM 98,7" em âmbar; chiando, só ruído */
const radioTex = (noise: number, k: number) => ctex(`radio27_${noise}_${k}`, 256, 96, (g, r) => {
  g.fillStyle = "#120c06"; g.fillRect(0, 0, 256, 96);
  if (!noise) { g.fillStyle = "#ffb43a"; g.font = "bold 44px 'Courier New', monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("FM 98.7", 128, 50); }
  else { for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,180,58,${r() * 0.8})`; g.fillRect(r() * 256, r() * 96, 2 + r() * 4, 2); } g.fillStyle = "#ffb43a"; g.font = "bold 30px 'Courier New', monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(k % 2 ? "-- . --" : "--.-- ", 128, 50); }
});

/** o reflexo da noite nos carros (equiretangular): céu azul-escuro, faixa do horizonte, a lua e brilhos quentes ao longe */
let ENV: THREE.Texture | null = null;
const nightEnv = () => { if (!ENV) { ENV = ctex("env27", 1024, 512, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, "#0a1024"); gr.addColorStop(0.45, "#25304e"); gr.addColorStop(0.5, "#4a5570"); gr.addColorStop(0.53, "#10131a"); gr.addColorStop(1, "#050506");
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  const glow = (x: number, y: number, rr: number, c: string) => { const q = g.createRadialGradient(x, y, 0, x, y, rr); q.addColorStop(0, c); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.fillRect(x - rr, y - rr, 2 * rr, 2 * rr); };
  glow(730, 105, 60, "rgba(235,240,255,1)"); glow(730, 105, 16, "rgba(255,255,255,1)");
  for (let i = 0; i < 7; i++) glow(r() * 1024, 250 + r() * 14, 26 + r() * 30, "rgba(255,190,120,0.55)");
  g.fillStyle = "rgba(200,215,255,0.9)"; g.fillRect(0, 252, 1024, 3);
}); ENV.mapping = THREE.EquirectangularReflectionMapping; } return ENV; };

type CarParts = { g: THREE.Group; body: THREE.Group; wheels: THREE.Object3D[]; heads: THREE.MeshBasicMaterial; spots: THREE.SpotLight[]; beams: THREE.MeshBasicMaterial[] };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private me!: CarParts; private other!: CarParts;
  private gpsMat!: THREE.MeshBasicMaterial; private radioMat!: THREE.MeshBasicMaterial;
  private phoneL = new THREE.PointLight("#7fb0ff", 0, 1.6, 1.6);
  private bbLamps: { mat: THREE.MeshBasicMaterial; L: THREE.SpotLight }[] = [];
  private sky!: THREE.Mesh;

  private kit: Kit;
  constructor(kit: Kit) {
    this.kit = kit;
    const R = this.root;
    this.hemi = new THREE.HemisphereLight("#7d8fc4", "#1a1c14", 0.3);
    this.sun = new THREE.DirectionalLight("#b9c8ff", 0.6); this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);

    // materiais realistas (PBR, texturas CC0 do Poly Haven); o personagem continua desenhado (cartão)
    const A = ASSETS!, M: Record<string, THREE.Material> = {};
    const pbr = (key: string, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ map: A.tex[key].map, normalMap: A.tex[key].nor, roughnessMap: A.tex[key].rough, roughness: 1, normalScale: new THREE.Vector2(1, 1), ...ex });
    M.road = pbr("asphalt_02", { color: new THREE.Color(0.72, 0.72, 0.74) });
    M.shoulder = pbr("rocky_trail", { color: new THREE.Color(0.6, 0.58, 0.55) });
    M.ground = pbr("aerial_grass_rock", { color: new THREE.Color(0.55, 0.6, 0.5) });
    M.ground2 = pbr("forrest_ground_01", { color: new THREE.Color(0.6, 0.6, 0.55) });
    M.dirt = pbr("rocky_trail", { color: new THREE.Color(0.95, 0.8, 0.62) });   // v2: terra batida clara (a de folhas sumia no mato à noite)
    M.lineW = new THREE.MeshStandardMaterial({ color: "#d8d8d0", roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2 });
    M.lineY = new THREE.MeshStandardMaterial({ color: "#d9a92a", roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2 });
    M.post = new THREE.MeshStandardMaterial({ color: "#5a4a38", roughness: 0.95 }); M.wire = new THREE.MeshStandardMaterial({ color: "#3a3a3a", roughness: 0.6, metalness: 0.6 });
    M.white = new THREE.MeshStandardMaterial({ color: "#d9d9d2", roughness: 0.6 }); M.metal = new THREE.MeshStandardMaterial({ color: "#6a6e72", roughness: 0.45, metalness: 0.8 });
    M.rust = new THREE.MeshStandardMaterial({ color: "#5a3a26", roughness: 0.85, metalness: 0.4 });
    M.hill = new THREE.MeshStandardMaterial({ color: "#070a0c", roughness: 1 });
    M.sign = new THREE.MeshStandardMaterial({ map: signTex(), roughness: 0.75, metalness: 0.25 });
    M.bb = new THREE.MeshStandardMaterial({ map: billboardTex(), roughness: 0.9 });
    M.reflector = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.0, 0.3) });

    const b = new Batch();
    // ---- chão, rodovia (faixas pintadas por cima), acostamentos, estradinha ----
    const { half, shoulder, z0, z1 } = ROAD;
    b.add(quad(V(-260, -0.03, z1 + 300), V(260, -0.03, z1 + 300), V(260, -0.03, z0 - 300), V(-260, -0.03, z0 - 300), 520 / 5, (z1 - z0 + 600) / 5), M.ground);
    for (const s of [-1, 1]) { const xa = s * shoulder, xb = s * (shoulder + 7); b.add(quad(V(Math.min(xa, xb), -0.012, z1), V(Math.max(xa, xb), -0.012, z1), V(Math.max(xa, xb), -0.012, z0), V(Math.min(xa, xb), -0.012, z0), 2, (z1 - z0) / 3.5), M.ground2); }
    b.add(quad(V(-half, 0, z1), V(half, 0, z1), V(half, 0, z0), V(-half, 0, z0), 2, (z1 - z0) / 3.5), M.road);
    for (const s of [-1, 1]) { const a = s * half, c = s * shoulder; b.add(quad(V(Math.min(a, c), -0.005, z1), V(Math.max(a, c), -0.005, z1), V(Math.max(a, c), -0.005, z0), V(Math.min(a, c), -0.005, z0), 1, (z1 - z0) / 2.5), M.shoulder); }
    for (const s of [-1, 1]) b.add(quad(V(s * (half - 0.25) - 0.06, 0.004, z1), V(s * (half - 0.25) + 0.06, 0.004, z1), V(s * (half - 0.25) + 0.06, 0.004, z0), V(s * (half - 0.25) - 0.06, 0.004, z0)), M.lineW);
    for (let z = z0; z < z1; z += 10) b.add(quad(V(-0.06, 0.004, z + 4), V(0.06, 0.004, z + 4), V(0.06, 0.004, z), V(-0.06, 0.004, z)), M.lineY);
    { const w = DIRT.w / 2; b.add(quad(V(DIRT.x0, 0.0, DIRT.z + w), V(DIRT.x1, 0.0, DIRT.z + w), V(DIRT.x1, 0.0, DIRT.z - w), V(DIRT.x0, 0.0, DIRT.z - w), (DIRT.x1 - DIRT.x0) / 3.4, 1), M.dirt);
      b.add(quad(V(half, -0.002, DIRT.z + w + 1.6), V(DIRT.x0, -0.001, DIRT.z + w), V(DIRT.x0, -0.001, DIRT.z - w), V(half, -0.002, DIRT.z - w - 1.6), 0.8, 1.6), M.dirt); }
    // ---- cerca, balizadores ----
    const r = rng(2727);
    const nearDirt = (x: number, z: number) => x > shoulder - 0.8 && Math.abs(z - DIRT.z) < DIRT.w / 2 + 1.5;
    const nearBB = (x: number, z: number) => Math.hypot(x - BILLBOARD[0], z - BILLBOARD[2]) < 5.5;
    const nearPark = (x: number, z: number) => x > 2 && x < 8 && Math.abs(z - PARKED[2]) < 3.5;
    const nearSign = (x: number, z: number) => Math.hypot(x - SIGN[0], z - SIGN[2]) < 1.6;
    for (let z = z0; z < z1; z += 3.5) for (const s of [-1, 1]) { const x = s * 9.0; if (s > 0 && Math.abs(z - DIRT.z) < 3) continue; b.add(new THREE.CylinderGeometry(0.05, 0.06, 1.3, 6), M.post, at(x, 0.62, z)); }
    for (const s of [-1, 1]) for (const y of [0.55, 0.95]) { const x = s * 9.0;
      if (s > 0) { b.add(boxGeo(V(x - 0.006, y, DIRT.z + 3), V(x + 0.006, y + 0.008, z1)), M.wire); b.add(boxGeo(V(x - 0.006, y, z0), V(x + 0.006, y + 0.008, DIRT.z - 3)), M.wire); }
      else b.add(boxGeo(V(x - 0.006, y, z0), V(x + 0.006, y + 0.008, z1)), M.wire); }
    for (let z = z0; z < z1; z += 25) for (const s of [-1, 1]) { const x = s * (shoulder + 0.25); if (nearDirt(x, z)) continue;
      b.add(boxGeo(V(x - 0.06, 0, z - 0.06), V(x + 0.06, 1.0, z + 0.06)), M.white); b.add(boxGeo(V(x - 0.065, 0.78, z - 0.02), V(x + 0.065, 0.9, z + 0.065)), M.reflector); }
    b.add(boxGeo(V(-0.06, 0, -0.06), V(0.06, 1.0, 0.06)), M.white, new THREE.Matrix4().makeRotationZ(0.25).setPosition(shoulder + 0.4, 0, Z_TURN1));
    // ---- vegetação de verdade (modelos do Poly Haven, instanciados por trechos de 40 m: só os trechos na tela são desenhados) ----
    { const place: Record<string, THREE.Matrix4[]> = {};
      // escala por tipo [largura, altura]: os modelos do Poly Haven vêm pequenos para uma beira de estrada (capim de 35 cm, árvore de 3,5 m)
      const KS: Record<string, [number, number]> = { grass_medium_01: [0.55, 2.0], grass_medium_02: [1.4, 2.0], fern_02: [1.3, 1.8], shrub_01: [1.6, 2.8], shrub_03: [1.8, 2.8],
        dead_tree_trunk: [1, 1], island_tree_02: [2.2, 2.6], tree_small_02: [1.9, 2.1], fir_tree_01: [0.75, 0.75], boulder_01: [1, 1] };
      const put = (k: string, x: number, z: number, sc: number) => { if (nearDirt(x, z) || nearBB(x, z) || nearPark(x, z) || nearSign(x, z)) return; const [kw, kh] = KS[k] ?? [1, 1];
        (place[k] ??= []).push(new THREE.Matrix4().compose(V(x, 0, z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), r() * 6.28), V(sc * kw, sc * kh * (0.85 + r() * 0.3), sc * kw))); };
      for (let z = z0; z < z1; z += 0.8) for (const s of [-1, 1]) {
        put(r() < 0.35 ? "grass_medium_01" : "grass_medium_02", s * (shoulder + 0.2 + r() * 6), z + r() * 0.8, 0.9 + r() * 0.6);
        if (r() < 0.6) put("grass_medium_02", s * (shoulder + 0.1 + r() * 1.5), z + r() * 0.8, 0.8 + r() * 0.5);
        if (r() < 0.12) put("fern_02", s * (shoulder + 1 + r() * 7), z + r(), 0.8 + r() * 0.5);
        if (r() < 0.22) put(r() < 0.5 ? "shrub_01" : "shrub_03", s * (shoulder + 2 + r() * 12), z + r(), 0.7 + r() * 0.6); }
      for (let z = z0; z < z1; z += 3.4) for (const s of [-1, 1]) { if (r() < 0.6) { const x = s * (12 + r() * 45), kind = r(); put(kind < 0.55 ? "fir_tree_01" : kind < 0.8 ? "island_tree_02" : "tree_small_02", x, z + r() * 3.4, 0.8 + r() * 0.5); }
        if (r() < 0.04) put("dead_tree_trunk", s * (8 + r() * 10), z, 0.8 + r() * 0.4); if (r() < 0.05) put("boulder_01", s * (7 + r() * 12), z, 0.5 + r() * 0.7); }
      for (let x = DIRT.x0 + 3; x < DIRT.x1; x += 2.2) for (const s of [-1, 1]) { const zz = DIRT.z + s * (DIRT.w / 2 + 1.0 + r() * 2.5);
        (place["fir_tree_01"] ??= []).push(new THREE.Matrix4().compose(V(x + r(), 0, zz), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), r() * 6.28), V(0.7, 0.7 + r() * 0.2, 0.7)));
        (place["grass_medium_02"] ??= []).push(new THREE.Matrix4().compose(V(x + r(), 0, DIRT.z + s * (DIRT.w / 2 + 0.3 + r() * 0.6)), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), r() * 6.28), V(1.4, 2.0, 1.4))); }
      // dois planos cruzados por planta, com a imagem renderizada no Blender; normais inclinadas para cima (a luz da lua e dos
      // faróis acende as duas faces por igual) e corte por alfa
      const CH = 40, up = V(0, 1, 0);
      for (const [k, list] of Object.entries(place)) { const im0 = A.imp[k]; if (!im0) continue;
        const parts: THREE.BufferGeometry[] = [];
        for (const rot of [0, Math.PI / 2]) { const pg = new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot); const nn = pg.attributes.normal;
          for (let i = 0; i < nn.count; i++) { const v = V(nn.getX(i), nn.getY(i), nn.getZ(i)).multiplyScalar(0.45).addScaledVector(up, 0.9).normalize(); nn.setXYZ(i, v.x, v.y, v.z); } parts.push(pg); }
        const geo = mergeGeometries(parts, false)!;
        const mat = new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: new THREE.Color(0.75, 0.8, 0.75) });
        const chunks = new Map<number, THREE.Matrix4[]>(); for (const m of list) { const e = m.elements, key = Math.floor(e[14] / CH) * 1000 + Math.floor(e[12] / CH); (chunks.get(key) ?? chunks.set(key, []).get(key)!).push(m); }
        for (const mats of chunks.values()) { const im = new THREE.InstancedMesh(geo, mat, mats.length); mats.forEach((m, i) => im.setMatrixAt(i, m)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere();
          im.castShadow = k.includes("tree"); im.receiveShadow = false; im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); R.add(im); } } }

    // ---- a placa velha sem nome ----
    { const [sx, , sz] = SIGN, yaw = -0.25;
      for (const dx of [-0.6, 0.6]) b.add(new THREE.CylinderGeometry(0.04, 0.045, 2.6, 8), M.rust, at(sx + dx * Math.cos(yaw), 1.3, sz - dx * Math.sin(yaw)));
      const m = new THREE.Matrix4().makeRotationY(yaw).multiply(new THREE.Matrix4().makeRotationZ(0.05)).setPosition(sx, 2.05, sz + 0.06);
      b.add(quad(V(-0.8, -0.5, 0), V(0.8, -0.5, 0), V(0.8, 0.5, 0), V(-0.8, 0.5, 0)), M.sign, m);
      b.add(boxGeo(V(-0.82, -0.52, -0.03), V(0.82, 0.52, -0.002)), M.rust, m); }

    // ---- o outdoor ----
    { const [bx, , bz] = BILLBOARD, rot = new THREE.Matrix4().makeRotationY(BB_YAW), T = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(bx, 0, bz).multiply(rot).multiply(new THREE.Matrix4().makeTranslation(x, y, z));
      for (const dx of [-1.8, 1.8]) b.add(boxGeo(V(-0.12, 0, -0.12), V(0.12, 4.1, 0.12)), M.metal, T(dx, 0, -0.2));
      b.add(boxGeo(V(-3.2, -0.15, -0.12), V(3.2, 3.15, 0)), M.rust, T(0, 4.0, -0.02));                                    // a moldura
      b.add(quad(V(-3, 0, 0), V(3, 0, 0), V(3, 3, 0), V(-3, 3, 0)), M.bb, T(0, 4.0, 0.005));                              // o painel
      b.add(boxGeo(V(-3.2, -0.06, 0), V(3.2, 0.0, 0.7)), M.metal, T(0, 3.86, 0));                                          // a passarela
      for (let i = 0; i < 4; i++) { const lx = -2.25 + i * 1.5;
        b.add(boxGeo(V(-0.03, 0, -0.03), V(0.03, 0.04, 1.0)), M.metal, T(lx, 7.08, 0));                                    // o braço
        const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.2, 1.7) });
        const head = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 0.18, 12), mat); head.applyMatrix4(T(lx, 7.02, 1.0)); head.layers.set(NOINK); R.add(head);
        const L = new THREE.SpotLight("#ffe8c0", 0, 14, 0.75, 0.55, 1.4); L.applyMatrix4(T(lx, 6.95, 1.0)); L.target.applyMatrix4(T(lx * 0.9, 4.6, 0)); R.add(L, L.target);
        this.bbLamps.push({ mat, L }); }
      // a fiação pendurada de um braço a outro
      b.add(boxGeo(V(-2.3, 7.0, 0.6), V(2.3, 7.015, 0.615)), M.wire, T(0, 0, 0).multiply(new THREE.Matrix4().makeTranslation(0, -7.0, 0)).multiply(new THREE.Matrix4().makeTranslation(0, 7.0, 0)));
    }
    b.build(R);
    // o contorno de tinta só no personagem (cartão): o mundo realista fica sem linha
    R.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.layers.set(NOINK); });

    // ---- o céu (esfera grande, sem tinta) ----
    { this.sky = new THREE.Mesh(new THREE.SphereGeometry(2200, 48, 24), new THREE.MeshBasicMaterial({ map: skyTex(), side: THREE.BackSide, fog: false, color: new THREE.Color(0.9, 0.9, 0.95) }));
      this.sky.layers.set(NOINK); R.add(this.sky); }

    // ---- os dois carros ----
    this.me = this.makeCar("#8a2a2e", true); R.add(this.me.g);
    this.other = this.makeCar("#1f2124", false); R.add(this.other.g);
    this.other.g.position.set(PARKED[0], 0, PARKED[2]); this.other.g.rotation.y = Math.PI; this.other.spots.forEach((L) => (L.distance = 70));   // de frente para +z (para você)
    R.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.layers.set(NOINK); });   // os carros também sem linha
    void rng;
  }

  /** um sedã simples por painéis (dá para a câmera entrar): lataria, vidros, rodas, faróis com luz, lanternas; o seu tem o interior */
  private makeCar(color: string, interior: boolean): CarParts {
    // o sedã do Blender (carroceria, estufa, vidros, faróis, grade, para-choques, retrovisores); os materiais são trocados pelos do
    // mundo (tom do desenho, tinta da carroceria por carro, faróis e lanternas acesos pelo tempo, vidro sem tinta)
    const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
    const env = ASSETS!.env, paint = new THREE.MeshPhysicalMaterial({ color, metalness: 0.4, roughness: 0.35, clearcoat: 1.0, clearcoatRoughness: 0.05, envMap: env, envMapIntensity: 1.4, side: THREE.DoubleSide });
    const dark = new THREE.MeshStandardMaterial({ color: "#141518", roughness: 0.7, side: THREE.DoubleSide });
    const seat = new THREE.MeshStandardMaterial({ color: "#222326", roughness: 0.95, envMapIntensity: 0.15 }), dash = new THREE.MeshStandardMaterial({ color: "#18191c", roughness: 0.6, metalness: 0.05 }), chrome = new THREE.MeshPhysicalMaterial({ color: "#d4d8de", metalness: 1.0, roughness: 0.12, envMap: ASSETS!.env, envMapIntensity: 1.6 });
    const trim = new THREE.MeshStandardMaterial({ color: "#0c0d0f", roughness: 0.5, side: THREE.DoubleSide });
    const glass = new THREE.MeshPhysicalMaterial({ color: "#1a2330", metalness: 0, roughness: 0.04, envMap: ASSETS!.env, envMapIntensity: 2.2, transparent: true, opacity: interior ? 0.42 : 0.82, depthWrite: false, side: THREE.DoubleSide });
    const heads = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.25, 0.25, 0.22) });
    const tail = new THREE.MeshBasicMaterial({ color: new THREE.Color(interior ? 1.7 : 0.25, interior ? 0.1 : 0.03, interior ? 0.08 : 0.03) });
    const MAP: Record<string, THREE.Material> = { paint, trim: new THREE.MeshPhysicalMaterial({ color: "#0b0c0e", roughness: 0.55, metalness: 0.0, clearcoat: 0.3, envMap: env, envMapIntensity: 0.6 }), chrome, glass, lens_front: heads, lens_rear: tail,
      plate: lam("plate27", () => ({ color: "#e8e8e2" })), tire: new THREE.MeshStandardMaterial({ color: "#121214", roughness: 0.92, envMap: env, envMapIntensity: 0.3 }),
      rim: new THREE.MeshPhysicalMaterial({ color: "#7d838b", metalness: 1.0, roughness: 0.3, envMap: env, envMapIntensity: 1.0 }),
      liner: lam("liner27", () => ({ color: "#08090a", side: THREE.DoubleSide })) };
    const dress = (src: THREE.Object3D) => { const o = src.clone(true); o.traverse((m) => { const me = m as THREE.Mesh; if (!me.isMesh) return;
      const mats = (Array.isArray(me.material) ? me.material : [me.material]).map((mm) => MAP[mm.name] ?? MAP.trim);
      me.material = mats.length === 1 ? mats[0] : mats; me.castShadow = true; me.receiveShadow = true;
      if (mats.some((mm) => mm === glass || mm === heads || mm === tail)) { if (mats.every((mm) => mm === glass)) { me.layers.set(NOINK); me.renderOrder = 5; } } }); return o; };
    const shell = dress(this.kit.carro); shell.position.set(0, 0, 0); body.add(shell);
    const c = new Batch(), { x0, x1, z0, belt } = CAR, XW = x1;
    // ---- interior ----
    if (interior) {
      c.add(boxGeo(V(x0 + 0.04, 0.6, -0.98), V(x1 - 0.04, belt - 0.02, -0.55)), dash);                                      // painel
      c.add(new THREE.BoxGeometry(2 * XW - 0.1, 0.05, 0.3).rotateX(0.35), dash, at(0, belt - 0.02, -0.72));                   // o tampo inclinado do painel
      c.add(new THREE.CylinderGeometry(0.2, 0.2, 0.16, 16, 1, true, -Math.PI / 2, Math.PI).rotateX(Math.PI / 2), dash, at(WHEEL[0], 0.93, -0.6));   // a capela dos instrumentos
      c.add(boxGeo(V(-0.12, 0.3, -0.8), V(0.12, 0.62, 0.35)), dash);                                                         // console
      c.add(new THREE.CylinderGeometry(0.02, 0.025, 0.12, 8), chrome, at(0.0, 0.66, 0.0)); c.add(new THREE.SphereGeometry(0.035, 10, 8), trim, at(0, 0.73, 0.0));   // alavanca do câmbio
      for (const sx of [-0.4, 0.4]) {
        c.add(new THREE.BoxGeometry(0.52, 0.16, 0.5).rotateX(-0.08), seat, at(sx, 0.47, 0.5));                                // assento
        c.add(new THREE.BoxGeometry(0.5, 0.68, 0.12).rotateX(-0.22), seat, at(sx, 0.86, 0.86));                               // encosto
        c.add(new THREE.BoxGeometry(0.26, 0.17, 0.09).rotateX(-0.15), seat, at(sx, 1.28, 0.95)); c.add(new THREE.CylinderGeometry(0.008, 0.008, 0.1, 6), chrome, at(sx, 1.18, 0.95)); }
      c.add(boxGeo(V(x0 + 0.08, 0.3, 1.15), V(x1 - 0.08, 0.55, 1.62)), seat); c.add(new THREE.BoxGeometry(2 * XW - 0.16, 0.5, 0.12).rotateX(-0.25), seat, at(0, 0.82, 1.68));   // banco de trás
      c.add(new THREE.CylinderGeometry(0.03, 0.03, 0.42, 8).rotateX(-1.05), dark, at(WHEEL[0], 0.84, -0.55));                // coluna da direção
      const wq = new THREE.Matrix4().makeRotationX(-0.45).setPosition(WHEEL[0], WHEEL[1], WHEEL[2]);
      c.add(new THREE.TorusGeometry(0.19, 0.022, 10, 36), trim, wq); c.add(new THREE.CylinderGeometry(0.06, 0.06, 0.04, 16).rotateX(Math.PI / 2), trim, wq);   // o volante e o centro
      for (const a of [Math.PI / 2, Math.PI * 1.2, -Math.PI * 0.2]) c.add(new THREE.BoxGeometry(0.17, 0.025, 0.015).translate(0.085, 0, 0).rotateZ(a), trim, wq);
      c.add(boxGeo(V(-0.11, 1.3, -0.27), V(0.11, 1.36, -0.24)), dark); c.add(new THREE.CylinderGeometry(0.01, 0.01, 0.06, 6), dark, at(0, 1.38, -0.25));   // retrovisor interno
      // o celular no suporte (o corpo; a tela vai à parte) e a presilha
      c.add(new THREE.BoxGeometry(0.09, 0.172, 0.012).rotateX(-0.2), trim, new THREE.Matrix4().makeRotationY(PHONE_YAW).setPosition(PHONE[0], PHONE[1], PHONE[2] - 0.008));
      c.add(new THREE.CylinderGeometry(0.008, 0.008, 0.12, 6), dark, at(PHONE[0] + 0.02, PHONE[1] - 0.12, PHONE[2] - 0.04));
      // o quadro de instrumentos aceso
      const inst = new THREE.Mesh(quad(V(WHEEL[0] - 0.16, 0.86, -0.6), V(WHEEL[0] + 0.16, 0.86, -0.6), V(WHEEL[0] + 0.16, 0.95, -0.64), V(WHEEL[0] - 0.16, 0.95, -0.64)),
        new THREE.MeshBasicMaterial({ map: ctex("inst27", 256, 80, (gg) => { gg.fillStyle = "#050608"; gg.fillRect(0, 0, 256, 80); gg.strokeStyle = "#6fb4ff"; gg.lineWidth = 3; for (const cx of [70, 186]) { gg.beginPath(); gg.arc(cx, 52, 30, Math.PI, 0); gg.stroke(); } gg.fillStyle = "#6fb4ff"; gg.font = "bold 20px monospace"; gg.textAlign = "center"; gg.fillText("86", 70, 60); gg.fillText("3", 186, 60); }), color: new THREE.Color(1.3, 1.3, 1.4) }));
      inst.layers.set(NOINK); body.add(inst);
      this.gpsMat = new THREE.MeshBasicMaterial({ map: gpsTex(gpsAt(0)), color: new THREE.Color(1.25, 1.25, 1.3) });
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.16), this.gpsMat); scr.rotation.order = "YXZ"; scr.rotation.set(-0.2, PHONE_YAW, 0); scr.position.set(PHONE[0], PHONE[1], PHONE[2] - 0.0005); scr.layers.set(NOINK); body.add(scr);
      this.radioMat = new THREE.MeshBasicMaterial({ map: radioTex(0, 0), color: new THREE.Color(1.3, 1.2, 1.1) });
      const rd = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.06), this.radioMat); rd.position.set(RADIO[0], RADIO[1], RADIO[2] + 0.086); rd.rotation.x = -0.25; rd.layers.set(NOINK); body.add(rd);
      this.phoneL.position.set(PHONE[0] - 0.12, PHONE[1] + 0.04, PHONE[2] + 0.25); body.add(this.phoneL);
    } else { c.add(boxGeo(V(x0 + 0.06, 0.31, -0.9), V(x1 - 0.06, 0.62, 1.5)), dark); c.add(boxGeo(V(x0 + 0.06, 0.62, -0.9), V(x1 - 0.06, 0.95, -0.6)), dark); }
    c.build(body);
    // ---- as rodas do Blender (giram em x) ----
    const wheels: THREE.Object3D[] = [];
    for (const sx of [-1, 1]) for (const zz of [-1.4, 1.4]) { const w = new THREE.Group(); w.position.set(sx * 0.78, WHEEL_R, zz); const r = dress(this.kit.roda); r.position.set(0, 0, 0); if (sx < 0) r.rotation.y = Math.PI; w.add(r); g.add(w); wheels.push(w); }
    // os faróis de verdade: dois spots (um com sombra)
    const spots: THREE.SpotLight[] = [], beams: THREE.MeshBasicMaterial[] = [];
    for (const s of [-1, 1]) { const L = new THREE.SpotLight("#fff2d6", 0, 26, 0.42, 0.55, 1.2); L.position.set(s * 0.62, 0.7, z0 - 0.1); L.target.position.set(s * 0.7, 0, z0 - 26); L.castShadow = s > 0; if (s > 0) { L.shadow.mapSize.set(2048, 2048); L.shadow.bias = -0.0004; }
      body.add(L, L.target); spots.push(L); }
    return { g, body, wheels, heads, spots, beams };
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** o carro, as rodas, os faróis, o GPS, o rádio, o carro parado e o outdoor, pelo tempo */
  private props(t: number) {
    const me = this.me, zc = carZ(t), sp = carSpeed(t);
    me.g.position.set(LANE_X, 0, zc);
    me.body.position.y = 0.006 * Math.sin(t * 11.0) * Math.min(1, sp / 10) + 0.004 * Math.sin(t * 3.1) * Math.min(1, sp / 10);   // a lataria balança na estrada
    me.body.rotation.x = -0.004 * Math.min(1, Math.max(0, (t - 23.4) / 0.5)) * (t < 30 ? 1 : 0);                                     // mergulha na freada
    const wr = wheelRot(t); me.wheels.forEach((w) => (w.rotation.x = -wr));
    me.heads.color.setRGB(2.6, 2.5, 2.2); me.spots.forEach((L) => (L.intensity = 150)); me.beams.forEach((m) => (m.opacity = 0.9));
    this.gpsMat.map = gpsTex(gpsAt(t));
    const ra = radioAt(t); this.radioMat.map = radioTex(ra, Math.floor(t * 8));
    this.phoneL.intensity = 0.9;
    const pl = parkedLightsAt(t), o = this.other;
    o.heads.color.setRGB(0.2 + 3.0 * pl, 0.2 + 2.9 * pl, 0.18 + 2.5 * pl); o.spots.forEach((L) => (L.intensity = 170 * pl)); o.beams.forEach((m) => (m.opacity = 1.0 * pl));
    this.bbLamps.forEach(({ mat, L }, i) => { const k = bbLampAt(i, t); L.intensity = 60 * k; mat.color.setRGB(0.05 + 2.4 * k, 0.045 + 2.2 * k, 0.04 + 1.7 * k); });
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS;
    const L = { ...lightAt(2) }, K = lookAt(2);
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.012; cam.far = 5000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look);
    cam.layers.enable(NOINK);
    // a luz: noite de lua (fria, escura); dentro do carro, a luz azul da tela no rosto
    const lp = V(cam.position.x - LANE_X, cam.position.y, cam.position.z - carZ(t));
    const inCar = lp.x > CAR.x0 && lp.x < CAR.x1 && lp.z > -0.9 && lp.z < 1.6 && lp.y < CAR.roof && lp.y > 0.3;
    if (inCar) { L.lit = [0.62, 0.68, 0.86]; L.shade = [0.07, 0.08, 0.13]; L.lift = [0.03, 0.035, 0.06]; L.charTint = [0.82, 0.88, 1.06]; L.sunI = 0.5; }
    else { L.lit = [0.66, 0.7, 0.86]; L.shade = [0.06, 0.07, 0.11]; L.lift = [0.025, 0.03, 0.05]; L.charTint = [0.84, 0.88, 1.02]; L.sunI = 0.42; }
    // a lua: luz alta e fria, de lado (sombras longas); a caixa de sombra segue o foco
    const sunDir = V(-0.45, 0.75, -0.5).normalize();
    this.hemi.intensity = 0.25; this.sun.intensity = L.sunI;
    const Rr = 16;
    this.sun.position.copy(focus).addScaledVector(sunDir, 60); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 1; sc.far = 140; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(0, 0, 0); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    scene.fog = new THREE.Fog("#06080d", 45, 330); scene.background = new THREE.Color("#05070c");
    scene.environment = ASSETS!.env; scene.environmentIntensity = 0.18; scene.environmentRotation.set(0, 0.6, 0);
    this.sky.position.set(cam.position.x, 0, cam.position.z);
    this.props(t);
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup("night", camInfo);
    const st: Stage = { places: [], fx: [] };
    ep27(camInfo, t, st);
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
