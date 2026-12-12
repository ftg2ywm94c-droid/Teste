// Vídeo 32 "O Pix que voltou duas vezes": o mundo 3D (§14: PBR com texturas CC0 do Poly Haven, HDRIs de céu, árvores por
// impostores; só o personagem é desenhado). Q: o quarto (manhã quente, noite com luar e abajur, "dias depois" frio, fim quente);
// R: a rua do bairro de manhã (sol baixo e quente, sombras azul-violeta). O celular é 3D, com a tela desenhada (UI genérica, sem
// banco real; teal do Pix só como acento). O golpista não tem rosto: uma sombra violeta-escura na parede (nunca preta) e mensagens.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { Kit, V, Batch, boxGeo, quad } from "./build";
import { ctex, rng } from "./paint";
import { CHAR } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stageSetup, Stage } from "./cast";
import { ep32, pullK } from "./cast32";
import {
  FPS, SETS, SetId, W, Q, R, shotAt, cam32, N, smooth, clamp01, lerp3, ROOM, BED, STAND, WIN, SEAT, WALL_L, WALL_R, screenAt, Screen,
  phonePose, PHONE_W, PHONE_H, buzzAt, MSGS, KEY, SENDER, shadowL, shadowR, keyCardsAt, contestAt, flyAt, bubblesAt, momAt, youAt, type V3, type LightName,
} from "./f32";

type Tex = { map: THREE.Texture; nor: THREE.Texture; rough: THREE.Texture };
type Imp = { tex: THREE.Texture; w: number; h: number; base: number };
type HdrName = "day" | "night" | "overcast" | "dusk";
let DUVET: THREE.BufferGeometry | null = null;
let ASSETS: { imp: Record<string, Imp>; tex: Record<string, Tex>; hdr: Record<HdrName, THREE.Texture> } | null = null;
const TEXS: [string, string][] = [["brown_planks_04", "raio"], ["painted_plaster_wall", "corrida"], ["concrete_pavement", "corrida"],
  ["asphalt_02", "corrida"], ["red_brick_03", "corrida"], ["clay_roof_tiles_02", "corrida"], ["wood_table_001", "carteiro"]];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const tl = new THREE.TextureLoader(), hl = new HDRLoader();
    const tex = (f: string, srgb: boolean) => tl.loadAsync(staticFile(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
    const hdr = (f: string) => hl.loadAsync(staticFile(f)).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; return t; });
    kitP = Promise.all([
      fetch(staticFile("gps/env/impostores.json")).then((r) => r.json() as Promise<Record<string, { w: number; h: number; base: number }>>).then((meta) =>
        Promise.all(Object.entries(meta).filter(([n]) => ["tree_small_02", "island_tree_02", "shrub_01"].includes(n)).map(([n, m]) =>
          tl.loadAsync(staticFile(`gps/env/${n}.png`)).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [n, { tex: t, ...m }] as const; })))),
      Promise.all(TEXS.map(([n, d]) => Promise.all([tex(`${d}/ph/${n}/${n}_diff_1k.jpg`, true), tex(`${d}/ph/${n}/${n}_nor_gl_1k.jpg`, false), tex(`${d}/ph/${n}/${n}_rough_1k.jpg`, false)]).then(([map, nor, rough]) => [n, { map, nor, rough }] as const))),
      hdr("carteiro/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_night_puresky/qwantani_night_puresky_2k.hdr"),
      hdr("raio/ph/kloofendal_overcast_puresky/kloofendal_overcast_puresky_2k.hdr"),
      hdr("carteiro/ph/qwantani_dusk_2_puresky/qwantani_dusk_2_puresky_2k.hdr"),
    ]).then(([ms, ts, day, night, overcast, dusk]) => {
      ASSETS = { imp: Object.fromEntries(ms), tex: Object.fromEntries(ts), hdr: { day, night, overcast, dusk } };
      return {} as Kit; });
    // o cobertor simulado como tecido no Blender (projeto_videos3d/v2/ep32/blender/cobertor32.py), já na posição do quarto
    const dl = new GLTFLoader().loadAsync(staticFile("pix/cobertor32.glb")).then((g) => { g.scene.updateMatrixWorld(true); g.scene.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) DUVET = m.geometry.clone().applyMatrix4(m.matrixWorld); }); });
    kitP = Promise.all([kitP, dl]).then(([kk]) => kk);
  }
  return kitP;
};

const M = (id: SetId, x: number, y: number, z: number, ry = 0) => { const o = SETS[id]; return new THREE.Matrix4().makeRotationY(ry).setPosition(o[0] + x, o[1] + y, o[2] + z); };

// ---------------- telas e cartões desenhados ----------------
const TEAL = "#32bcad", INKC = "#16181d", GRAY = "#6b7180", RED = "#e0453a", YEL = "#ffd23a";
const font = (g: CanvasRenderingContext2D, w: number, px: number) => { g.font = `${w} ${px}px Poppins, sans-serif`; };
/** quebra o texto em linhas de até maxW px */
const wrap = (g: CanvasRenderingContext2D, txt: string, maxW: number) => { const out: string[] = []; let line = "";
  for (const w of txt.split(" ")) { const t = line ? line + " " + w : w; if (g.measureText(t).width > maxW && line) { out.push(line); line = w; } else line = t; } if (line) out.push(line); return out; };
const avatar = (g: CanvasRenderingContext2D, x: number, y: number, r: number) => {   // sem rosto: só um círculo cinza com a silhueta
  g.fillStyle = "#c9ccd4"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip();
  g.fillStyle = "#8a8f9c"; g.beginPath(); g.arc(x, y - r * 0.18, r * 0.38, 0, 7); g.fill(); g.beginPath(); g.ellipse(x, y + r * 0.78, r * 0.7, r * 0.5, 0, 0, 7); g.fill(); g.restore(); };
const pixIcon = (g: CanvasRenderingContext2D, x: number, y: number, s: number, col = TEAL) => {   // losango genérico (não é a marca)
  g.fillStyle = col; g.beginPath(); g.moveTo(x, y - s); g.lineTo(x + s, y); g.lineTo(x, y + s); g.lineTo(x - s, y); g.closePath(); g.fill();
  g.fillStyle = "#ffffff"; g.beginPath(); g.moveTo(x, y - s * 0.42); g.lineTo(x + s * 0.42, y); g.lineTo(x, y + s * 0.42); g.lineTo(x - s * 0.42, y); g.closePath(); g.fill(); };
const SW = 432, SH = 896;
const statusBar = (g: CanvasRenderingContext2D, clock: string, dark = false) => {
  g.fillStyle = dark ? "#ffffff" : INKC; font(g, 600, 26); g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(clock, 34, 36);
  g.fillRect(SW - 78, 26, 40, 20); g.fillRect(SW - 36, 31, 4, 10); for (let i = 0; i < 4; i++) g.fillRect(SW - 140 + i * 11, 44 - (i + 1) * 5, 7, (i + 1) * 5); };
const appHeader = (g: CanvasRenderingContext2D, title: string) => {
  g.fillStyle = "#ffffff"; g.fillRect(0, 64, SW, 96); g.fillStyle = INKC; font(g, 700, 34); g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(title, 34, 112);
  g.fillStyle = "#e6e8ee"; g.fillRect(0, 158, SW, 3); };
const screenKey = (s: Screen) => s.k === "chat" ? `chat_${s.n}_${s.typing ? 1 : 0}` : s.k === "pix" ? `pix_${s.step}` : s.k === "lock" ? `lock_${s.clock}_${s.notif ? 1 : 0}` : s.k === "detail" ? `detail_${s.glow}` : s.k;
const screenTex = (s: Screen) => ctex(`tela32_${screenKey(s)}`, 540, 1120, (g) => {
  g.scale(1.25, 1.25); g.textBaseline = "middle";
  if (s.k === "off") { g.fillStyle = "#050507"; g.fillRect(0, 0, SW, SH); g.fillStyle = "rgba(140,150,180,0.10)"; g.beginPath(); g.moveTo(60, 0); g.lineTo(200, 0); g.lineTo(40, SH); g.lineTo(0, SH); g.lineTo(0, 160); g.fill(); return; }
  if (s.k === "lock") {
    const gr = g.createLinearGradient(0, 0, 0, SH); gr.addColorStop(0, s.notif ? "#3b4a7a" : "#1a2244"); gr.addColorStop(1, s.notif ? "#c7835a" : "#30264a"); g.fillStyle = gr; g.fillRect(0, 0, SW, SH);
    statusBar(g, "", true); g.fillStyle = "#ffffff"; font(g, 300, 120); g.textAlign = "center"; g.fillText(s.clock, SW / 2, 220);
    font(g, 500, 30); g.fillText(s.notif ? "segunda-feira" : "quinta-feira", SW / 2, 300);
    if (s.notif) {   // a notificação: grande e legível
      g.fillStyle = "rgba(255,255,255,0.94)"; g.beginPath(); g.roundRect(20, 360, SW - 40, 280, 34); g.fill();
      pixIcon(g, 64, 418, 24); g.fillStyle = GRAY; font(g, 600, 30); g.textAlign = "left"; g.fillText("Pix recebido", 102, 418);
      g.fillStyle = INKC; font(g, 800, 58); g.fillText("R$ 1.000,00", 40, 505);
      g.fillStyle = GRAY; font(g, 700, 36); g.fillText(`de ${SENDER}`, 40, 585);
    }
    return;
  }
  g.fillStyle = "#f4f5f8"; g.fillRect(0, 0, SW, SH); statusBar(g, "07:13");
  if (s.k === "saldo") {
    appHeader(g, "Minha conta"); g.fillStyle = GRAY; font(g, 600, 30); g.textAlign = "left"; g.fillText("Pix recebido agora", 40, 240);
    g.fillStyle = TEAL; font(g, 800, 62); g.fillText("+ R$ 1.000,00", 26, 330);
    g.fillStyle = "#ffffff"; g.beginPath(); g.roundRect(26, 420, SW - 52, 250, 30); g.fill(); avatar(g, 100, 545, 50);
    g.fillStyle = GRAY; font(g, 600, 28); g.fillText("Recebido de", 172, 505); g.fillStyle = INKC; font(g, 800, 46); g.fillText(SENDER, 172, 560);
    g.fillStyle = RED; font(g, 700, 26); g.fillText("Desconhecido", 172, 615);
    return;
  }
  if (s.k === "chat") {
    g.fillStyle = "#ffffff"; g.fillRect(0, 64, SW, 120); avatar(g, 84, 124, 40); g.fillStyle = INKC; font(g, 800, 38); g.textAlign = "left"; g.fillText(SENDER, 142, 110);
    g.fillStyle = GRAY; font(g, 500, 24); g.fillText(s.typing ? "digitando..." : "online", 142, 148); g.fillStyle = "#e6e8ee"; g.fillRect(0, 183, SW, 3);
    // as mensagens, de baixo para cima (a última embaixo); só as que cabem
    const items: { h: number; draw: (y: number) => void }[] = [];
    for (let i = 0; i < s.n; i++) {
      const txt = MSGS[i];
      if (txt === "KEY") { items.push({ h: 176, draw: (y) => { g.fillStyle = "#ffffff"; g.strokeStyle = TEAL; g.lineWidth = 5; g.beginPath(); g.roundRect(22, y, SW - 90, 160, 26); g.fill(); g.stroke();
        pixIcon(g, 70, y + 52, 20); g.fillStyle = GRAY; font(g, 600, 26); g.textAlign = "left"; g.fillText("Chave Pix do irmão", 104, y + 52);
        g.fillStyle = INKC; font(g, 800, 28); g.fillText(KEY, 38, y + 116); } }); continue; }
      const big = i === 0 || i === 3 || txt === "URGENTE"; font(g, big ? 700 : 600, big ? 40 : 38);
      const lines = wrap(g, txt, SW - 140), lh = big ? 50 : 48, h = lines.length * lh + 40;
      items.push({ h: h + 18, draw: (y) => { font(g, big ? 700 : 600, big ? 40 : 38); const w = Math.min(SW - 70, Math.max(...lines.map((l) => g.measureText(l).width)) + 56);
        g.fillStyle = txt === "URGENTE" ? "#ffe3df" : "#ffffff"; g.beginPath(); g.roundRect(22, y, w, h, 28); g.fill();
        g.fillStyle = txt === "URGENTE" ? RED : INKC; g.textAlign = "left"; lines.forEach((l, k) => g.fillText(l, 50, y + 20 + lh / 2 + k * lh)); } });
    }
    if (s.typing) items.push({ h: 90, draw: (y) => { g.fillStyle = "#ffffff"; g.beginPath(); g.roundRect(22, y, 140, 70, 30); g.fill(); g.fillStyle = "#9aa0ad"; for (let k = 0; k < 3; k++) { g.beginPath(); g.arc(62 + k * 30, y + 35, 9, 0, 7); g.fill(); } } });
    let y = SH - 120; for (let i = items.length - 1; i >= 0; i--) { y -= items[i].h; if (y < 196) break; items[i].draw(y); }
    g.fillStyle = "#ffffff"; g.fillRect(0, SH - 100, SW, 100); g.fillStyle = "#eceef3"; g.beginPath(); g.roundRect(22, SH - 82, SW - 44, 64, 32); g.fill();
    return;
  }
  if (s.k === "pix") {
    appHeader(g, s.step < 2 ? "Novo Pix" : "Comprovante");
    if (s.step < 2) {
      g.fillStyle = GRAY; font(g, 600, 30); g.textAlign = "left"; g.fillText("Para", 40, 235); g.fillStyle = INKC; font(g, 800, 34); g.fillText(KEY, 30, 290);
      g.fillStyle = GRAY; font(g, 600, 30); g.fillText("Valor", 40, 390); g.fillStyle = INKC; font(g, 800, 66); g.fillText("R$ 1.000,00", 30, 470);
      g.fillStyle = "#e9ecef"; g.beginPath(); g.roundRect(26, 560, SW - 52, 110, 24); g.fill(); g.fillStyle = GRAY; font(g, 600, 28); g.fillText("Mensagem: devolução", 52, 615);
      g.fillStyle = s.step === 1 ? "#24978b" : TEAL; g.beginPath(); g.roundRect(26, 760, SW - 52, 120, 60); g.fill();
      g.fillStyle = "#ffffff"; font(g, 800, 44); g.textAlign = "center"; g.fillText("Confirmar", SW / 2, 820);
      if (s.step === 1) { g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.arc(SW / 2 + 60, 830, 46, 0, 7); g.fill(); }
    } else {
      g.fillStyle = TEAL; g.beginPath(); g.arc(SW / 2, 330, 90, 0, 7); g.fill(); g.strokeStyle = "#ffffff"; g.lineWidth = 18; g.lineCap = "round"; g.lineJoin = "round";
      g.beginPath(); g.moveTo(SW / 2 - 42, 332); g.lineTo(SW / 2 - 8, 366); g.lineTo(SW / 2 + 46, 300); g.stroke();
      g.fillStyle = INKC; font(g, 800, 56); g.textAlign = "center"; g.fillText("Pix enviado", SW / 2, 500);
      font(g, 800, 56); g.fillText("R$ 1.000,00", SW / 2, 590); g.fillStyle = GRAY; font(g, 600, 26); g.fillText("para " + KEY, SW / 2, 660);
    }
    return;
  }
  if (s.k === "debit") {
    appHeader(g, "Minha conta"); g.fillStyle = GRAY; font(g, 600, 30); g.textAlign = "left"; g.fillText("Hoje", 40, 240);
    g.fillStyle = "#ffffff"; g.beginPath(); g.roundRect(26, 280, SW - 52, 360, 30); g.fill();
    g.fillStyle = RED; font(g, 800, 58); g.fillText("− R$ 1.000,00", 40, 380);
    g.fillStyle = INKC; font(g, 700, 34); g.fillText("Devolução solicitada", 46, 470); g.fillText("pelo pagador", 46, 516);
    g.fillStyle = GRAY; font(g, 600, 28); g.fillText(`Pix de ${SENDER}`, 46, 585);
    return;
  }
  // detail: o Pix recebido do começo, com o botão Devolver
  appHeader(g, "Pix recebido"); avatar(g, SW / 2, 290, 64);
  g.fillStyle = INKC; font(g, 800, 62); g.textAlign = "center"; g.fillText("R$ 1.000,00", SW / 2, 445); g.fillStyle = GRAY; font(g, 600, 32); g.fillText(`de ${SENDER}`, SW / 2, 515);
  if (s.glow) { const gr = g.createRadialGradient(SW / 2, 760, 20, SW / 2, 760, 260); gr.addColorStop(0, "rgba(50,188,173,0.55)"); gr.addColorStop(1, "rgba(50,188,173,0)"); g.fillStyle = gr; g.fillRect(0, 520, SW, 480); }
  g.fillStyle = TEAL; g.beginPath(); g.roundRect(24, 640, SW - 48, 140, 70); g.fill(); g.fillStyle = "#ffffff"; font(g, 800, 62); g.fillText("Devolver", SW / 2, 712);
  g.fillStyle = GRAY; font(g, 600, 24); g.fillText("o dinheiro volta pra mesma conta", SW / 2, 820);
});
/** a sombra do golpista na parede: violeta-escura, bordas macias, nunca preta. pose: celular na mão / apontando / escolhendo */
type ShadowPose = "phone" | "point" | "pick" | "down";
const shadowTex = (pose: ShadowPose) => ctex(`sombra32_${pose}`, 512, 640, (g) => {
  g.clearRect(0, 0, 512, 640); g.filter = "blur(7px)"; g.fillStyle = "rgba(58,44,104,1)";
  g.beginPath(); g.ellipse(250, 170, 74, 88, 0, 0, 7); g.fill();                                     // cabeça
  g.beginPath(); g.moveTo(110, 640); g.quadraticCurveTo(120, 300, 250, 285); g.quadraticCurveTo(380, 300, 390, 640); g.closePath(); g.fill();   // ombros e tronco
  g.lineCap = "round"; g.strokeStyle = "rgba(58,44,104,1)"; g.lineWidth = 46;
  if (pose === "phone") { g.beginPath(); g.moveTo(360, 360); g.quadraticCurveTo(430, 300, 360, 220); g.stroke(); g.fillRect(330, 150, 50, 92); }
  else if (pose === "point") { g.beginPath(); g.moveTo(360, 360); g.lineTo(500, 300); g.stroke(); g.lineWidth = 18; g.beginPath(); g.moveTo(490, 300); g.lineTo(512, 292); g.stroke(); }
  else if (pose === "pick") { g.beginPath(); g.moveTo(360, 360); g.quadraticCurveTo(450, 330, 470, 210); g.stroke(); g.lineWidth = 18; g.beginPath(); g.moveTo(470, 215); g.lineTo(482, 160); g.stroke(); }
  else { g.beginPath(); g.moveTo(360, 360); g.lineTo(380, 560); g.stroke(); }
  g.filter = "none";
});
const KEYS_MASK = ["•••••@gmail.com", "(11) 9••••-••12", "•••.•••.•••-••", "chave aleatória", "•••••@hotmail.com", "SUA CHAVE"];
const keyCardTex = (i: number, lit: boolean) => ctex(`chave32_${i}_${lit ? 1 : 0}`, 420, 130, (g) => {
  g.clearRect(0, 0, 420, 130); g.fillStyle = lit ? "#ffffff" : "rgba(236,238,244,0.92)"; g.beginPath(); g.roundRect(6, 6, 408, 118, 26); g.fill();
  if (lit) { g.strokeStyle = TEAL; g.lineWidth = 10; g.stroke(); }
  pixIcon(g, 56, 65, 22, lit ? TEAL : "#9aa0ad"); g.fillStyle = lit ? INKC : "#6b7180"; let fs = lit ? 54 : 38; font(g, lit ? 800 : 600, fs); while (fs > 24 && g.measureText(KEYS_MASK[i]).width > 306) { fs -= 2; font(g, lit ? 800 : 600, fs); } g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(KEYS_MASK[i], 96, 66);
});
const cardTex = (key: string, w: number, h: number, l1: string, l2: string, c2: string) => ctex(key, w, h, (g) => {
  g.clearRect(0, 0, w, h); g.fillStyle = "#ffffff"; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 32); g.fill(); g.strokeStyle = TEAL; g.lineWidth = 8; g.stroke();
  pixIcon(g, 62, h / 2, 26); g.textAlign = "left"; g.textBaseline = "middle"; g.fillStyle = INKC; font(g, 700, 44); g.fillText(l1, 110, h / 2 - 32, w - 130); g.fillStyle = c2; font(g, 800, 54); g.fillText(l2, 110, h / 2 + 30, w - 130);
});
const twoTex = () => ctex("dois32", 300, 220, (g) => { g.clearRect(0, 0, 300, 220); font(g, 900, 190); g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 22; g.strokeStyle = INKC; g.strokeText("2×", 150, 115); g.fillStyle = YEL; g.fillText("2×", 150, 115); });
const bubbleTex = (txt: string) => ctex(`balao32_${txt}`, 640, 200, (g) => {
  g.clearRect(0, 0, 640, 200); font(g, 800, txt.length > 14 ? 64 : 84); const w = Math.min(620, g.measureText(txt).width + 80), x0 = (640 - w) / 2, urg = txt === "URGENTE";
  g.fillStyle = urg ? "#ffe3df" : "#ffffff"; g.strokeStyle = INKC; g.lineWidth = 8; g.beginPath(); g.roundRect(x0, 14, w, 140, 44); g.fill(); g.stroke();
  g.beginPath(); g.moveTo(x0 + 60, 150); g.lineTo(x0 + 44, 192); g.lineTo(x0 + 100, 152); g.fillStyle = urg ? "#ffe3df" : "#ffffff"; g.fill(); g.stroke();
  g.fillStyle = urg ? RED : INKC; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 320, 86);
});
/** o balão de pensamento com a foto da mãe (desenho 2D, sorrindo; sem nome) */
const momTex = () => ctex("mae32", 520, 560, (g) => {
  g.clearRect(0, 0, 520, 560); g.fillStyle = "#ffffff"; g.strokeStyle = INKC; g.lineWidth = 9;
  for (const [x, y, r] of [[120, 520, 18], [170, 470, 28]] as [number, number, number][]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); }
  g.beginPath(); for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, x = 270 + 205 * Math.cos(a), y = 215 + 185 * Math.sin(a); g.moveTo(x + 52, y); g.arc(x, y, 52, 0, 7); } g.fill();
  g.beginPath(); g.ellipse(270, 215, 215, 195, 0, 0, 7); g.fill(); g.stroke();
  // a mãe: cabelo grisalho em coque, rosto redondo, olhos de ponto, sorriso, blusa
  g.fillStyle = "#c86a8a"; g.beginPath(); g.ellipse(270, 360, 120, 60, 0, Math.PI, 0); g.fill(); g.stroke();
  g.fillStyle = "#9a948e"; g.beginPath(); g.arc(270, 95, 36, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.arc(270, 205, 108, Math.PI * 1.05, Math.PI * 1.95); g.fill();
  g.fillStyle = "#f0c9a6"; g.beginPath(); g.arc(270, 215, 95, 0, 7); g.fill(); g.stroke();
  g.fillStyle = "#9a948e"; g.beginPath(); g.ellipse(270, 140, 98, 40, 0, Math.PI, 0); g.fill();
  g.fillStyle = INKC; for (const x of [235, 305]) { g.beginPath(); g.arc(x, 210, 10, 0, 7); g.fill(); }
  g.lineWidth = 8; g.lineCap = "round"; g.beginPath(); g.arc(270, 238, 36, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke();
  g.fillStyle = "rgba(240,120,120,0.35)"; for (const x of [215, 325]) { g.beginPath(); g.arc(x, 250, 18, 0, 7); g.fill(); }
});
/** o "lá fora" visto pela janela: céu de manhã / noite / dia frio */
const outsideTex = (k: "manha" | "noite" | "frio") => ctex(`fora32_${k}`, 256, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256);
  if (k === "manha") { gr.addColorStop(0, "#9fc4f0"); gr.addColorStop(0.7, "#ffe2b8"); gr.addColorStop(1, "#ffd49a"); }
  else if (k === "noite") { gr.addColorStop(0, "#0e1530"); gr.addColorStop(1, "#27305c"); }
  else { gr.addColorStop(0, "#c5d2e6"); gr.addColorStop(1, "#e6ecf4"); }
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  if (k === "noite") { g.fillStyle = "#f4f2e6"; g.beginPath(); g.arc(70, 70, 22, 0, 7); g.fill(); }
  g.fillStyle = k === "noite" ? "#0a0f22" : "rgba(80,96,120,0.55)"; for (let i = 0; i < 6; i++) g.fillRect(i * 46, 190 - (i % 3) * 22, 40, 80);   // prédios ao longe
});

type Light = { hdr: HdrName; envI: number; dir: V3; sunI: number; sunCol: string; sky: string; gnd: string; hemiI: number; fog: [string, number, number]; char: V3; side: V3; stage: "day" | "night"; skyTint: V3; fill: number; out: "manha" | "noite" | "frio" };
const LIGHTS: Record<LightName, Light> = {
  manha: { hdr: "day", envI: 0.35, dir: [0.42, 0.3, -0.86], sunI: 3.6, sunCol: "#ffc68a", sky: "#c2c8ff", gnd: "#7a6050", hemiI: 1.6, fog: ["#d8c8b8", 30, 300], char: [1.05, 1.0, 0.95], side: [0.86, 0.84, 1.0], stage: "day", skyTint: [1, 1, 1], fill: 1.1, out: "manha" },
  noite: { hdr: "night", envI: 0, dir: [0.3, 0.45, -0.84], sunI: 1.3, sunCol: "#8fa6ff", sky: "#6a76c8", gnd: "#2e2846", hemiI: 2.5, fog: ["#1c2038", 30, 300], char: [0.97, 0.93, 1.0], side: [0.74, 0.78, 1.0], stage: "night", skyTint: [0.25, 0.27, 0.4], fill: 2.4, out: "noite" },
  frio: { hdr: "overcast", envI: 0.35, dir: [0.35, 0.42, -0.84], sunI: 1.7, sunCol: "#e2e8ff", sky: "#bcc6ea", gnd: "#6a6460", hemiI: 2.1, fog: ["#c8ccd8", 30, 300], char: [1.0, 1.0, 1.02], side: [0.84, 0.86, 1.0], stage: "day", skyTint: [1, 1, 1], fill: 1.2, out: "frio" },
  quente: { hdr: "dusk", envI: 0.4, dir: [0.48, 0.24, -0.85], sunI: 3.4, sunCol: "#ffb874", sky: "#c4c0f0", gnd: "#7a5a48", hemiI: 1.6, fog: ["#d8c0b0", 30, 300], char: [1.05, 0.99, 0.94], side: [0.86, 0.82, 1.0], stage: "day", skyTint: [1, 1, 1], fill: 1.0, out: "manha" },
  rua: { hdr: "day", envI: 0.55, dir: [-0.48, 0.42, 0.77], sunI: 3.3, sunCol: "#ffd09a", sky: "#9cc0ff", gnd: "#6a5a48", hemiI: 1.3, fog: ["#c3d0e4", 40, 420], char: [1.04, 1.0, 0.96], side: [0.84, 0.84, 1.0], stage: "day", skyTint: [1, 1, 1], fill: 0.6, out: "manha" },
};

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private frustum = new THREE.Frustum(); private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();
  private G: Record<SetId, THREE.Group> = { Q: new THREE.Group(), R: new THREE.Group() };
  private sun = new THREE.DirectionalLight("#ffc68a", 3); private hemi = new THREE.HemisphereLight("#c2c8ff", "#7a6050", 1.5);
  private charFill = new THREE.PointLight("#9aa4ff", 0, 6, 1.4);
  private lampL = new THREE.PointLight("#ffb46a", 0, 7, 1.4); private lampMat!: THREE.MeshBasicMaterial;
  private phoneL = new THREE.PointLight("#bfe8ff", 0, 1.6, 1.6);
  private winL = new THREE.SpotLight("#ffd9a8", 0, 9, 0.9, 0.8, 1.2);
  private sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 48, 24), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false }));
  private outside!: THREE.MeshBasicMaterial;
  private phone = new THREE.Group(); private screenMat!: THREE.MeshBasicMaterial;
  private shadowLm!: THREE.Mesh; private shadowRm!: THREE.Mesh;
  private keyCards: THREE.Mesh[] = []; private contest!: THREE.Mesh; private flies: THREE.Mesh[] = []; private two!: THREE.Mesh;
  private bubbles: THREE.Mesh[] = []; private mom!: THREE.Mesh; private blanket!: THREE.Mesh; private duvet!: THREE.Mesh;

  constructor(_kit: Kit) {
    const As = ASSETS!, Rt = this.root;
    for (const g of Object.values(this.G)) Rt.add(g);
    Rt.add(this.sun, this.sun.target, this.hemi, this.charFill, this.lampL, this.phoneL, this.winL, this.winL.target);
    this.sky.layers.set(NOINK); this.sky.renderOrder = -10; this.sky.frustumCulled = false; Rt.add(this.sky);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02;
    const pbr = (key: string, rep: number, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => {
      const t = As.tex[key], cl = (x: THREE.Texture) => { const c = x.clone(); c.repeat.set(rep, rep); c.needsUpdate = true; return c; };
      return new THREE.MeshStandardMaterial({ map: cl(t.map), normalMap: cl(t.nor), roughnessMap: cl(t.rough), roughness: 1, ...ex });
    };
    const r = rng(3232);
    const solid = (c: string, ro = 0.85, ex: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: ro, ...ex });

    // ================= Q: o quarto =================
    { const b = new Batch(), T = (x: number, y: number, z: number, ry = 0) => M("Q", x, y, z, ry);
      const floor = pbr("brown_planks_04", 2.2, { color: new THREE.Color(0.95, 0.86, 0.76) });
      const wall = pbr("painted_plaster_wall", 1.5, { color: new THREE.Color(0.98, 0.9, 0.8) });
      const wallL = pbr("painted_plaster_wall", 1.3, { color: new THREE.Color(0.96, 0.93, 0.92) });
      const { x0, x1, z0, z1, h } = ROOM;
      b.add(quad(V(x0, 0, z1), V(x1, 0, z1), V(x1, 0, z0), V(x0, 0, z0), 1, 1), floor, T(0, 0, 0));
      b.add(quad(V(x0, h, z0), V(x1, h, z0), V(x1, h, z1), V(x0, h, z1), 1, 1), solid("#efe6da", 0.95), T(0, 0, 0));
      // parede do fundo com o vão da janela
      const fw = (a: number, c: number, y0: number, y1: number) => b.add(boxGeo(V(a, y0, z0 - 0.15), V(c, y1, z0), 1.2), wall, T(0, 0, 0));
      fw(x0, WIN.x0, 0, h); fw(WIN.x1, x1, 0, h); fw(WIN.x0, WIN.x1, 0, WIN.y0); fw(WIN.x0, WIN.x1, WIN.y1, h);
      b.add(boxGeo(V(x0 - 0.15, 0, z0), V(x0, h, z1), 1.2), wallL, T(0, 0, 0));            // esquerda (a da sombra)
      b.add(boxGeo(V(x1, 0, z0), V(x1 + 0.15, h, z1), 1.2), wall, T(0, 0, 0));             // direita (atrás de você)
      // rodapé
      const base = solid("#f4efe6", 0.6);
      b.add(boxGeo(V(x0, 0, z0), V(x1, 0.09, z0 + 0.015)), base, T(0, 0, 0)); b.add(boxGeo(V(x0, 0, z0), V(x0 + 0.015, 0.09, z1)), base, T(0, 0, 0)); b.add(boxGeo(V(x1 - 0.015, 0, z0), V(x1, 0.09, z1)), base, T(0, 0, 0));
      // a janela: moldura, peitoril, o "lá fora", cortinas
      const frame = solid("#f6f2ea", 0.5);
      b.add(boxGeo(V(WIN.x0 - 0.06, WIN.y0 - 0.06, z0 - 0.05), V(WIN.x1 + 0.06, WIN.y0, z0 + 0.08)), frame, T(0, 0, 0));
      b.add(boxGeo(V((WIN.x0 + WIN.x1) / 2 - 0.025, WIN.y0, z0 - 0.08), V((WIN.x0 + WIN.x1) / 2 + 0.025, WIN.y1, z0 - 0.04)), frame, T(0, 0, 0));
      this.outside = new THREE.MeshBasicMaterial({ map: outsideTex("manha"), fog: false, toneMapped: false });
      const om = new THREE.Mesh(new THREE.PlaneGeometry(WIN.x1 - WIN.x0 + 0.4, WIN.y1 - WIN.y0 + 0.4), this.outside); om.applyMatrix4(T((WIN.x0 + WIN.x1) / 2, (WIN.y0 + WIN.y1) / 2, z0 - 0.6)); om.layers.set(NOINK); this.G.Q.add(om);
      const curtain = solid("#d9a441", 0.95, { side: THREE.DoubleSide });   // mostarda (detalhe quente)
      for (const cx of [WIN.x0 - 0.12, WIN.x1 + 0.12]) b.add(boxGeo(V(cx - 0.16, 0.9, z0 + 0.04), V(cx + 0.16, h - 0.08, z0 + 0.1)), curtain, T(0, 0, 0));
      // a cama (encostada na parede direita)
      const wood = solid("#c89b6c", 0.55), woodTop = pbr("wood_table_001", 1, { color: new THREE.Color(1.25, 1.1, 0.95) });
      b.add(boxGeo(V(BED.x0, 0.12, BED.z0), V(BED.x1 - 0.02, 0.36, BED.z1)), wood, T(0, 0, 0));
      for (const [x, z] of [[BED.x0 + 0.05, BED.z1 - 0.05], [BED.x0 + 0.05, BED.z0 + 0.05]]) b.add(boxGeo(V(x - 0.04, 0, z - 0.04), V(x + 0.04, 0.12, z + 0.04)), wood, T(0, 0, 0));
      b.add(boxGeo(V(BED.x0, 0.36, BED.z0 - 0.02), V(BED.x1 - 0.02, 1.05, BED.z0 + 0.06)), wood, T(0, 0, 0));      // cabeceira
      b.add(boxGeo(V(BED.x0 + 0.03, 0.36, BED.z0 + 0.06), V(BED.x1 - 0.05, BED.top, BED.z1 - 0.03)), solid("#efebe3", 0.95), T(0, 0, 0));   // colchão
      b.add(new THREE.CapsuleGeometry(0.11, 0.5, 6, 12).rotateZ(Math.PI / 2), solid("#f7f4ee", 0.95), T((BED.x0 + BED.x1) / 2, BED.top + 0.09, BED.z0 + 0.32));   // travesseiro
      // o cobertor: dobrado no pé da cama (de dia) / sobre você (deitado)
      this.blanket = new THREE.Mesh(boxGeo(V(BED.x0 - 0.02, 0, -1.25), V(BED.x1 - 0.03, 0.14, BED.z1 + 0.02), 0, true), solid("#5a6a8c", 0.95));
      this.blanket.position.set(0, BED.top - 0.02, 0); this.blanket.castShadow = this.blanket.receiveShadow = true; this.G.Q.add(this.blanket);
      // deitado: o cobertor de tecido simulado no Blender, caído sobre o corpo (pernas e quadril do cartão ficam por baixo)
      this.duvet = new THREE.Mesh(DUVET!, solid("#5a6a8c", 0.95)); this.duvet.position.set(...Q([0, 0, 0])); this.duvet.castShadow = this.duvet.receiveShadow = true; this.G.Q.add(this.duvet);
      // o criado-mudo e o abajur
      b.add(boxGeo(V(STAND.x0, 0, STAND.z0), V(STAND.x1, STAND.top - 0.03, STAND.z1)), solid("#ece6dc", 0.6), T(0, 0, 0)); b.add(boxGeo(V(STAND.x0 - 0.01, STAND.top - 0.03, STAND.z0 - 0.01), V(STAND.x1 + 0.01, STAND.top, STAND.z1 + 0.01)), woodTop, T(0, 0, 0));
      b.add(boxGeo(V(STAND.x0 + 0.03, 0.32, STAND.z1), V(STAND.x1 - 0.03, 0.34, STAND.z1 + 0.005)), solid("#3a2c22"), T(0, 0, 0));
      b.add(new THREE.CylinderGeometry(0.05, 0.07, 0.28, 16), solid("#d8cfc0", 0.6), T(STAND.x0 + 0.12, STAND.top + 0.14, STAND.z0 + 0.14));
      this.lampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.95, 0.85, 0.7) });
      const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.15, 0.18, 20, 1, true), this.lampMat); shade.applyMatrix4(T(STAND.x0 + 0.12, STAND.top + 0.36, STAND.z0 + 0.14)); shade.layers.set(NOINK); this.G.Q.add(shade);
      this.lampL.position.set(...Q([STAND.x0 + 0.12, STAND.top + 0.34, STAND.z0 + 0.2]));
      // tapete, uma planta no canto (o verde só no detalhe), um quadro na parede do fundo à esquerda, uma estante baixa
      b.add(boxGeo(V(-0.6, 0, -1.4), V(1.1, 0.012, 0.6)), solid("#9a6a5c", 0.98), T(0, 0, 0));   // tapete (terracota apagado)
      b.add(new THREE.CylinderGeometry(0.17, 0.13, 0.36, 16), solid("#c9b49a", 0.8), T(-1.85, 0.18, -1.85));
      const qm = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.46), new THREE.MeshStandardMaterial({ map: ctex("quadro32", 256, 192, (g) => { const gr = g.createLinearGradient(0, 0, 0, 192); gr.addColorStop(0, "#f2b36c"); gr.addColorStop(1, "#e07a54"); g.fillStyle = gr; g.fillRect(0, 0, 256, 192); g.fillStyle = "#5a4a8a"; g.beginPath(); g.moveTo(0, 192); g.lineTo(90, 90); g.lineTo(170, 192); g.fill(); g.fillStyle = "#ffe9a8"; g.beginPath(); g.arc(190, 60, 26, 0, 7); g.fill(); }), roughness: 0.7 }));
      qm.applyMatrix4(T(-0.9, 1.6, z0 + 0.02)); this.G.Q.add(qm); b.add(boxGeo(V(-1.24, 1.34, z0), V(-0.56, 1.86, z0 + 0.015)), solid("#2d2a33", 0.5), T(0, 0, 0));
      b.add(boxGeo(V(-2.15, 0, 1.2), V(-1.75, 0.9, 2.6)), wood, T(0, 0, 0));   // cômoda na parede esquerda, perto da câmera
      b.build(this.G.Q);
      { const im0 = As.imp.shrub_01; if (im0) { const sm = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.7 * im0.h / im0.w).translate(0, 0.36 + 0.35 * im0.h / im0.w, 0), new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: new THREE.Color(0.8, 0.85, 0.75) }));
        sm.applyMatrix4(T(-1.85, 0, -1.85, 0.6)); sm.castShadow = true; this.G.Q.add(sm); const s2 = sm.clone(); s2.rotation.y += Math.PI / 2; this.G.Q.add(s2); } }
      void r; }

    // a luz da janela (preenche o quarto a partir da janela) e o fill nos personagens
    this.winL.castShadow = false;

    // ================= a sombra, os cartões, os balões =================
    const plane = (w: number, h: number, map: THREE.Texture, ro = 6) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false, toneMapped: false })); m.renderOrder = ro; m.layers.set(NOINK); m.visible = false; Rt.add(m); return m; };
    this.shadowLm = plane(0.9, 1.12, shadowTex("phone"), 2); this.shadowLm.position.set(...Q([WALL_L + 0.01, 1.28, 0.05])); this.shadowLm.rotation.y = Math.PI / 2;
    this.shadowRm = plane(1.2, 1.5, shadowTex("point"), 2); this.shadowRm.position.set(...Q([WALL_R - 0.01, 1.42, -0.55])); this.shadowRm.rotation.y = -Math.PI / 2;
    for (const m of [this.shadowLm, this.shadowRm]) { const mt = m.material as THREE.MeshBasicMaterial; mt.blending = THREE.NormalBlending; mt.polygonOffset = true; mt.polygonOffsetFactor = -2; }
    for (let i = 0; i < 6; i++) { const m = plane(0.68, 0.21, keyCardTex(i, false), 7); this.keyCards.push(m); }
    this.contest = plane(1.05, 0.29, cardTex("contesta32", 760, 210, "Contestação aceita", "R$ 1.000,00 devolvido", TEAL), 7);
    for (let i = 0; i < 2; i++) this.flies.push(plane(0.86, 0.287, cardTex("voa32", 600, 200, "Pix", "R$ 1.000,00", INKC), 8));
    this.two = plane(0.5, 0.37, twoTex(), 9);
    for (let i = 0; i < 4; i++) this.bubbles.push(plane(0.64, 0.2, bubbleTex(MSGS[1]), 8));
    this.mom = plane(0.48, 0.52, momTex(), 8);

    // ================= o celular =================
    { const body = new THREE.Mesh(new THREE.BoxGeometry(PHONE_W + 0.006, PHONE_H + 0.006, 0.009), new THREE.MeshStandardMaterial({ color: "#1b1d22", roughness: 0.35, metalness: 0.4 })); body.position.z = -0.0048; body.castShadow = true; this.phone.add(body);
      this.screenMat = new THREE.MeshBasicMaterial({ map: screenTex({ k: "off" }), toneMapped: false, fog: false });
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(PHONE_W, PHONE_H), this.screenMat); scr.position.z = 0.0003; scr.layers.set(NOINK); this.phone.add(scr);
      this.phone.traverse((o) => o.layers.set(NOINK)); Rt.add(this.phone); }

    // ================= R: a rua do bairro =================
    { const b = new Batch(), T = (x: number, y: number, z: number, ry = 0) => M("R", x, y, z, ry);
      const walk = pbr("concrete_pavement", 1, { color: new THREE.Color(0.86, 0.84, 0.8) }), road = pbr("asphalt_02", 1, { color: new THREE.Color(0.7, 0.7, 0.72) });
      const curb = solid("#a7a29a", 0.9), white = solid("#efefe8", 0.6, { polygonOffset: true, polygonOffsetFactor: -2 });
      const Z0 = -60, Z1 = 60;
      const strip = (xa: number, xb: number, y: number, mat: THREE.Material, uv: number) => { const g = quad(V(xa, y, Z1), V(xb, y, Z1), V(xb, y, Z0), V(xa, y, Z0), (xb - xa) / uv, (Z1 - Z0) / uv); b.add(g, mat, T(0, 0, 0)); };
      strip(-1.3, 1.3, 0.15, walk, 2.5); strip(1.3, 8.3, 0, road, 4); strip(8.3, 10.9, 0.15, walk, 2.5); strip(-60, -1.3, 0.15, walk, 2.5);
      b.add(boxGeo(V(1.22, 0, Z0), V(1.3, 0.15, Z1)), curb, T(0, 0, 0)); b.add(boxGeo(V(8.3, 0, Z0), V(8.38, 0.15, Z1)), curb, T(0, 0, 0));
      for (let x = 1.6; x < 8.1; x += 0.8) b.add(boxGeo(V(x, 0.002, 3.0), V(x + 0.45, 0.006, 5.6)), white, T(0, 0, 0));          // a faixa de pedestre
      for (let z = Z0; z < Z1; z += 7) b.add(boxGeo(V(4.74, 0.002, z), V(4.86, 0.006, z + 3.5)), solid("#d9b44a", 0.7, { polygonOffset: true, polygonOffsetFactor: -2 }), T(0, 0, 0));
      // os lotes do seu lado (x < -1,3): muro com portão e a casa atrás; e do outro lado da rua (x > 10,9)
      const walls = [pbr("painted_plaster_wall", 1.5, { color: new THREE.Color(1.0, 0.97, 0.9) }), pbr("painted_plaster_wall", 1.5, { color: new THREE.Color(1.05, 0.85, 0.8) }), pbr("painted_plaster_wall", 1.5, { color: new THREE.Color(1.1, 0.95, 0.62) }), pbr("red_brick_03", 1.5, { color: new THREE.Color(0.9, 0.78, 0.72) }), pbr("painted_plaster_wall", 1.5, { color: new THREE.Color(0.82, 0.88, 0.95) })];
      const roof = pbr("clay_roof_tiles_02", 2, { color: new THREE.Color(0.85, 0.72, 0.66) }), gate = solid("#2b2d33", 0.5, { metalness: 0.5 }), winM = solid("#3a4a5e", 0.2, { metalness: 0.3 });
      const lot = (side: number, z: number, wid: number) => {
        const xw = side < 0 ? -1.3 : 10.9, dir = side < 0 ? -1 : 1, wall = walls[Math.floor(r() * walls.length)], mh = 1.7 + r() * 0.4, gz = z - wid / 2 + 1 + r() * (wid - 4);
        b.add(boxGeo(V(Math.min(xw, xw + dir * 0.18), 0.15, z - wid / 2), V(Math.max(xw, xw + dir * 0.18), mh, gz), 1.2), wall, T(0, 0, 0));
        b.add(boxGeo(V(Math.min(xw, xw + dir * 0.18), 0.15, gz + 2.6), V(Math.max(xw, xw + dir * 0.18), mh, z + wid / 2), 1.2), wall, T(0, 0, 0));
        for (let k = 0; k < 13; k++) b.add(boxGeo(V(xw + dir * 0.06 - 0.02, 0.15, gz + 0.1 + k * 0.2), V(xw + dir * 0.06 + 0.02, mh - 0.1, gz + 0.14 + k * 0.2)), gate, T(0, 0, 0));
        const set = 3 + r() * 1.5, dep = 7, hh2 = r() < 0.4 ? 5.6 : 3.0, xa = xw + dir * set, xb = xw + dir * (set + dep);
        b.add(boxGeo(V(Math.min(xa, xb), 0.15, z - wid / 2 + 0.5), V(Math.max(xa, xb), hh2, z + wid / 2 - 0.5), 1.5), wall, T(0, 0, 0));
        for (let f = 0; f < (hh2 > 4 ? 2 : 1); f++) for (const wz of [z - wid / 4, z + wid / 4]) b.add(boxGeo(V(xa - dir * 0.02 - 0.01, 1.1 + f * 2.6, wz - 0.6), V(xa - dir * 0.02 + 0.01, 2.3 + f * 2.6, wz + 0.6)), winM, T(0, 0, 0));
        b.add(quad(V(xa - dir * 0.4, hh2, z + wid / 2), V(xa - dir * 0.4, hh2, z - wid / 2), V((xa + xb) / 2, hh2 + 1.5, z - wid / 2), V((xa + xb) / 2, hh2 + 1.5, z + wid / 2), 3, 2), roof, T(0, 0, 0));
        b.add(quad(V(xb + dir * 0.4, hh2, z - wid / 2), V(xb + dir * 0.4, hh2, z + wid / 2), V((xa + xb) / 2, hh2 + 1.5, z + wid / 2), V((xa + xb) / 2, hh2 + 1.5, z - wid / 2), 3, 2), roof, T(0, 0, 0));
      };
      for (const side of [-1, 1]) for (let z = Z0 + 5; z < Z1 - 5;) { const wid = 9 + r() * 4; lot(side, z + wid / 2, wid); z += wid; }
      // postes
      const pole = solid("#7a7c80", 0.5, { metalness: 0.5 });
      for (let z = Z0 + 21; z < Z1; z += 26) { b.add(new THREE.CylinderGeometry(0.07, 0.1, 7.2, 8), pole, T(1.05, 3.75, z)); b.add(boxGeo(V(1.05, 7.1, z - 0.04), V(3.2, 7.18, z + 0.04)), pole, T(0, 0, 0)); }
      b.build(this.G.R);
      // árvores de calçada (impostores)
      const place: Record<string, THREE.Matrix4[]> = {};
      const put = (k: string, x: number, z: number, sc: number) => (place[k] ??= []).push(new THREE.Matrix4().compose(V(SETS.R[0] + x, 0.15, z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), r() * 6.28), V(sc, sc * (0.9 + r() * 0.2), sc)));
      for (let z = Z0 + 6; z < Z1; z += 11 + r() * 6) { if (Math.abs(z - 1) < 6) continue; put(r() < 0.6 ? "tree_small_02" : "island_tree_02", 0.95, z, 1.0 + r() * 0.4); if (r() < 0.6) put("tree_small_02", 9.3, z + 4, 1.1 + r() * 0.4); }
      const up = V(0, 1, 0);
      for (const [k, list] of Object.entries(place)) { const im0 = As.imp[k]; if (!im0) continue; const parts: THREE.BufferGeometry[] = [];
        for (const rot of [0, Math.PI / 2]) { const pg = new THREE.PlaneGeometry(im0.w, im0.h).translate(0, im0.h / 2 + im0.base, 0).rotateY(rot); const nn = pg.attributes.normal;
          for (let i = 0; i < nn.count; i++) { const v = V(nn.getX(i), nn.getY(i), nn.getZ(i)).multiplyScalar(0.45).addScaledVector(up, 0.9).normalize(); nn.setXYZ(i, v.x, v.y, v.z); } parts.push(pg); }
        const im = new THREE.InstancedMesh(mergeGeometries(parts, false)!, new THREE.MeshStandardMaterial({ map: im0.tex, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: new THREE.Color(0.75, 0.78, 0.7) }), list.length);
        list.forEach((mm, i) => im.setMatrixAt(i, mm)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = true; im.receiveShadow = true;
        im.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: im0.tex, alphaTest: 0.42 }); this.G.R.add(im); } }

    Rt.traverse((o) => { if ((o as THREE.Mesh).isMesh && !o.layers.isEnabled(NOINK)) o.layers.set(NOINK); });
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(_id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, shot = shotAt(t), set = shot.set;
    const c = cam32(t);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.near = 0.02; cam.far = 3000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    for (const k of Object.keys(this.G) as SetId[]) this.G[k].visible = k === set;

    // ---- luz ----
    const L = LIGHTS[shot.light], As = ASSETS!;
    const dir = V(...L.dir).normalize();
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    this.sun.position.copy(focus).addScaledVector(dir, 60); this.sun.target.position.copy(focus);
    const s = this.sun.shadow.camera; s.left = -10; s.right = 10; s.top = 10; s.bottom = -10; s.near = 1; s.far = 160; s.updateProjectionMatrix();
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.gnd); this.hemi.intensity = L.hemiI;
    const env = As.hdr[L.hdr];
    scene.background = new THREE.Color("#000000");
    { const sm = this.sky.material as THREE.MeshBasicMaterial; if (sm.map !== env) { sm.map = env; sm.needsUpdate = true; } sm.color.setRGB(...L.skyTint); this.sky.position.copy(cam.position); this.sky.visible = set === "R"; }
    scene.environment = L.envI > 0 ? env : null; scene.environmentIntensity = L.envI;
    scene.fog = new THREE.Fog(L.fog[0], L.fog[1], L.fog[2]);
    CHAR.uCharTint.value.set(...L.char); CHAR.uCharShade.value = 0.94; CHAR.uGrad.value = 0.1; CHAR.uBodyGrad.value = 0.22; CHAR.uSideTint.value.set(...L.side);
    { const om = this.outside; const tx = outsideTex(L.out); if (om.map !== tx) { om.map = tx; om.needsUpdate = true; } om.color.setScalar(L.out === "manha" ? 1.25 : L.out === "noite" ? 1.0 : 1.15); }
    // o quarto: luz da janela para dentro, o abajur à noite, o preenchimento azul constante no personagem
    const night = shot.light === "noite";
    if (set === "Q") { this.winL.position.set(...Q([1.45, 2.0, -2.0])); this.winL.target.position.set(...Q([0.6, 0.4, 0.4])); this.winL.color.set(night ? "#7f93ff" : L.sunCol); this.winL.intensity = night ? 9 : shot.light === "frio" ? 10 : 16; }
    else this.winL.intensity = 0;
    this.lampL.intensity = set === "Q" && night ? 7 : 0; this.lampMat.color.setRGB(...((night ? [2.2, 1.7, 1.1] : [0.95, 0.88, 0.76]) as V3));
    { const tc = cam.position.clone().sub(focus); tc.y = 0; tc.normalize(); this.charFill.position.copy(focus).addScaledVector(tc, 1.4).add(V(0, 0.6, 0)); this.charFill.intensity = L.fill; }

    // ---- o celular ----
    const ph = phonePose(t), bz = buzzAt(t), scr = screenAt(t);
    { const n = V(...ph.n), up = V(...ph.up), x = up.clone().cross(n).normalize(); this.m4.makeBasis(x, up, n);
      this.phone.quaternion.setFromRotationMatrix(this.m4); this.phone.position.set(ph.p[0] + bz * x.x, ph.p[1] + bz * x.y, ph.p[2] + bz * x.z);
      this.phone.visible = (set === "Q") === (ph.p[0] < 200);
      const tx = screenTex(scr); if (this.screenMat.map !== tx) { this.screenMat.map = tx; this.screenMat.needsUpdate = true; }
      const lit = scr.k !== "off"; this.screenMat.color.setScalar(shot.pov ? 1.0 : 1.15);
      this.phoneL.position.copy(this.phone.position).addScaledVector(n, 0.25); this.phoneL.intensity = lit ? (night ? 1.4 : 0.5) : 0; }
    // o cobertor: sobre você quando deitado, dobrado no pé da cama quando não
    { const y = youAt(t), lie = y.mode === "lie"; this.blanket.visible = !lie; this.duvet.visible = lie; this.blanket.scale.set(1, 1, 0.35); this.blanket.position.z = -0.75;
      // sentado: o celular acompanha a homotetia do cartão (mesma imagem, mas na frente da cama)
      if (y.mode === "sit" && set === "Q" && ph.p[0] < 200) { const k = pullK({ pos: cam.position } as never, y.p[0], y.p[1], y.p[2]); this.phone.position.sub(cam.position).multiplyScalar(k).add(cam.position); this.phone.scale.setScalar(k); this.phoneL.position.sub(cam.position).multiplyScalar(k).add(cam.position); } else this.phone.scale.setScalar(1); }

    // ---- a sombra e os cartões (parede esquerda), a sombra atrás de você (direita) ----
    const sL = shadowL(t), sR = shadowR(t), kc = keyCardsAt(t);
    { const m = this.shadowLm, mt = m.material as THREE.MeshBasicMaterial; m.visible = set === "Q" && sL > 0.001; mt.opacity = 0.72 * sL;
      const pose: "phone" | "pick" | "down" = t > 32.9 && t < 36.55 ? (t > 33.8 ? "pick" : "phone") : t > 47.48 && t < 48.0 ? "down" : "phone";
      const tx = shadowTex(pose); if (mt.map !== tx) { mt.map = tx; mt.needsUpdate = true; } const gs = t > 32.9 && t < 36.55 ? 0.75 + 0.3 * smooth((t - 32.9) / 1.2) : 1.0; m.scale.setScalar(gs); }
    { const m = this.shadowRm; m.visible = set === "Q" && sR > 0.001; (m.material as THREE.MeshBasicMaterial).opacity = 0.7 * sR; }
    this.keyCards.forEach((m, i) => { m.visible = set === "Q" && kc.on && i < kc.n; if (!m.visible) return; const mine = i === 5;
      m.position.set(...Q([WALL_L + 0.03, 1.95 - 0.3 * Math.floor(i / 2), i % 2 ? -1.14 : -0.40])); m.rotation.set(0, Math.PI / 2, 0);
      const lit = mine && kc.mine > 0.5, mt = m.material as THREE.MeshBasicMaterial, tx = keyCardTex(i, lit); if (mt.map !== tx) { mt.map = tx; mt.needsUpdate = true; }
      m.scale.setScalar(mine ? 1 + 0.2 * kc.mine : 1); mt.opacity = mine ? 1 : 1 - 0.5 * kc.mine; });
    { const k = contestAt(t), m = this.contest; m.visible = set === "Q" && k > 0.001; if (m.visible) { m.position.set(...Q([WALL_L + 0.04, 2.0, -0.85])); m.rotation.set(0, Math.PI / 2, 0); (m.material as THREE.MeshBasicMaterial).opacity = k; m.scale.setScalar(0.85 + 0.15 * k); } }
    { const fl = flyAt(t), from = V(...phonePose(t).p), to = V(...Q([WALL_L + 0.32, 1.7, -0.35]));
      [fl.a, fl.b].forEach((u, i) => { const m = this.flies[i]; m.visible = set === "Q" && t > 48.0 && t < 51.45 && u > 0; if (!m.visible) return;
        const p = from.clone().lerp(to, smooth(u)); p.y += 0.5 * Math.sin(Math.PI * u); m.position.copy(u >= 1 ? to.clone().add(V(0.02, -0.2 * i, 0.15 * i)) : p);
        m.quaternion.copy(cam.quaternion); m.rotateZ(0.25 * Math.sin(u * 6)); m.scale.setScalar(0.8 + 0.4 * Math.sin(Math.PI * Math.min(1, u))); });
      const m2 = this.two; m2.visible = set === "Q" && fl.two > 0; if (m2.visible) { m2.position.set(...Q([WALL_L + 0.3, 2.05, -0.7])); m2.quaternion.copy(cam.quaternion); m2.scale.setScalar(0.6 + 0.5 * fl.two); } }
    // lado da tela onde há espaço: do personagem para o centro do quadro
    const toward = (p: V3) => { const r = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0); const sgn = Math.sign((focus.x - p[0]) * r.x + (focus.z - p[2]) * r.z) || 1; return r.multiplyScalar(sgn); };
    // ---- balões na rua (saem do celular e sobem ao lado da sua cabeça) e o pensamento com a mãe ----
    { const bs = bubblesAt(t), y = youAt(t); this.bubbles.forEach((m, k) => { const bb = bs[k]; m.visible = set === "R" && !!bb; if (!bb) return;
        const mt = m.material as THREE.MeshBasicMaterial, tx = bubbleTex(bb.txt); if (mt.map !== tx) { mt.map = tx; mt.needsUpdate = true; }
        const right = toward(y.p), pop = smooth(bb.age / 0.25), rise = Math.min(0.12, bb.age * 0.08);
        m.position.set(y.p[0], y.p[1] + 1.42 + 0.2 * k + rise, y.p[2]).addScaledVector(right, 0.52); m.quaternion.copy(cam.quaternion); m.scale.setScalar(0.4 + 0.6 * pop);
        mt.opacity = 1 - smooth((bb.age - 2.2) / 0.4); });
      const mk = momAt(t), m = this.mom; m.visible = set === "R" && mk > 0.001; if (m.visible) { const right = toward(y.p); m.position.set(y.p[0], y.p[1] + 1.62, y.p[2]).addScaledVector(right, 0.5); m.quaternion.copy(cam.quaternion); m.scale.setScalar(0.5 + 0.5 * mk); (m.material as THREE.MeshBasicMaterial).opacity = mk; } }

    // ---- o personagem ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const camInfo = { pos: cam.position, right };
    stageSetup(L.stage, camInfo);
    const st: Stage = { places: [], fx: [] };
    ep32(camInfo, t, st);
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0; const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++); const [w, hh, kk] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, hh, kk, p.draw); a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      if (p.quat) a.mesh.quaternion.set(...p.quat); else a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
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
    void N; void clamp01; void lerp3; void W; void R; void SEAT;
    return focus;
  }
  reapply() { /* uma camada só */ }
}
