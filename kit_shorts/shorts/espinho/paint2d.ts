// Espinho · TEXTURAS DESENHADAS (canvas 2D): placas, fachadas, janelas, letreiros. Todo texto do cenário em português.
import * as THREE from "three";

const cv = (w: number, h: number) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return [c, c.getContext("2d")!] as const; };
const done = (c: HTMLCanvasElement, rep: [number, number] = [1, 1]) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep[0] !== 1 || rep[1] !== 1) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
const rnd = (s: number) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
const FONT = (px: number, w = 900) => `${w} ${px}px Arial Black, Arial, sans-serif`;

/** octógono PARE: vermelho, borda branca, letras brancas; fundo transparente */
export function pareTex(word = "PARE") {
  const [c, x] = cv(512, 512), oct = (r: number) => { x.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + (i * Math.PI) / 4; x.lineTo(256 + r * Math.cos(a), 256 + r * Math.sin(a)); } x.closePath(); };
  oct(250); x.fillStyle = "#f4f2f0"; x.fill(); oct(226); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, "#e01a2a"); g.addColorStop(1, "#b80e1c"); x.fillStyle = g; x.fill();
  x.fillStyle = "#ffffff"; x.font = FONT(150); x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(word, 256, 262, 400);
  // dois parafusos
  x.fillStyle = "#c8c8cc"; for (const y of [70, 442]) { x.beginPath(); x.arc(256, y, 9, 0, 7); x.fill(); }
  return done(c);
}
/** verso cinza do octógono (placa vista por trás) */
export function pareBackTex() { const [c, x] = cv(256, 256); x.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + (i * Math.PI) / 4; x.lineTo(128 + 124 * Math.cos(a), 128 + 124 * Math.sin(a)); } x.closePath(); x.fillStyle = "#9aa0a8"; x.fill(); return done(c); }

/** placa retangular com texto (cor, borda) */
export function plaqueTex(lines: string[], o: { w?: number; h?: number; bg: string; fg: string; border?: string; px?: number; font?: string; jitter?: boolean }) {
  const W = o.w ?? 512, H = o.h ?? 160, [c, x] = cv(W, H);
  x.fillStyle = o.bg; x.fillRect(0, 0, W, H);
  if (o.border) { x.strokeStyle = o.border; x.lineWidth = H * 0.06; x.strokeRect(H * 0.05, H * 0.05, W - H * 0.1, H - H * 0.1); }
  x.fillStyle = o.fg; x.textAlign = "center"; x.textBaseline = "middle"; const px = o.px ?? H * 0.5;
  lines.forEach((l, i) => { x.font = o.font ?? FONT(px); x.save(); x.translate(W / 2, H / 2 + (i - (lines.length - 1) / 2) * px * 1.1); if (o.jitter) x.rotate(-0.03); x.fillText(l, 0, 0, W * 0.9); x.restore(); });
  if (o.jitter) { x.strokeStyle = o.fg; x.lineWidth = 3; for (let i = 0; i < 6; i++) { const r = rnd(9 + i); x.beginPath(); const sx = W * (0.25 + 0.5 * r()); x.moveTo(sx, H * 0.62); x.lineTo(sx + 2, H * (0.72 + 0.15 * r())); x.stroke(); } }
  return done(c);
}

/** piso de calçada: placas de concreto claro com junta, leve variação de tom e manchas (repete por placa) */
export function slabTex(seed = 3) {
  const [c, x] = cv(512, 512), r = rnd(seed);
  x.fillStyle = "#bfbec0"; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 900; i++) { const g = 190 + r() * 40; x.fillStyle = `rgba(${g},${g - 2},${g - 4},0.25)`; x.fillRect(r() * 512, r() * 512, 2 + r() * 14, 2 + r() * 14); }
  x.strokeStyle = "#8d8b8c"; x.lineWidth = 5; x.strokeRect(0, 0, 512, 512);
  return done(c);
}
/** asfalto: cinza com grão, marcas de pneu e remendos */
export function asphaltTex(seed = 7) {
  const [c, x] = cv(1024, 1024), r = rnd(seed);
  x.fillStyle = "#6f7077"; x.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 9000; i++) { const g = 90 + r() * 60; x.fillStyle = `rgba(${g},${g},${g + 4},0.35)`; x.fillRect(r() * 1024, r() * 1024, 2, 2); }
  for (let i = 0; i < 3; i++) { x.fillStyle = "rgba(60,60,66,0.35)"; x.fillRect(r() * 900, r() * 900, 80 + r() * 120, 50 + r() * 90); }
  x.strokeStyle = "rgba(50,50,56,0.18)"; x.lineWidth = 22; for (const px of [330, 690]) { x.beginPath(); x.moveTo(px, 0); x.lineTo(px + 8, 1024); x.stroke(); }
  return done(c);
}
/** janela com cortina: caixilho branco, vidro azul-céu refletindo, cortinas brancas franzidas */
export function windowTex(flag = false) {
  const [c, x] = cv(256, 384);
  const g = x.createLinearGradient(0, 0, 256, 384); g.addColorStop(0, "#bcd8f2"); g.addColorStop(0.55, "#7fa6cf"); g.addColorStop(1, "#4e6f99"); x.fillStyle = g; x.fillRect(0, 0, 256, 384);
  // cortinas
  for (const [x0, x1] of [[14, 92], [164, 242]]) { for (let i = x0; i < x1; i += 10) { x.fillStyle = (i / 10) % 2 ? "#f6f4f0" : "#dcdad8"; x.fillRect(i, 14, 10, 356); } }
  if (flag) { // bandeira do Brasil pendurada na janela
    x.fillStyle = "#1f9a4a"; x.fillRect(98, 70, 62, 44); x.fillStyle = "#f5d22e"; x.beginPath(); x.moveTo(129, 74); x.lineTo(156, 92); x.lineTo(129, 110); x.lineTo(102, 92); x.closePath(); x.fill();
    x.fillStyle = "#26408f"; x.beginPath(); x.arc(129, 92, 10, 0, 7); x.fill(); x.fillStyle = "#c8c8cc"; x.fillRect(96, 60, 3, 120); }
  x.fillStyle = "rgba(255,255,255,0.28)"; x.beginPath(); x.moveTo(30, 384); x.lineTo(120, 0); x.lineTo(150, 0); x.lineTo(60, 384); x.fill();
  x.strokeStyle = "#f8f8f6"; x.lineWidth = 14; x.strokeRect(7, 7, 242, 370); x.lineWidth = 9; x.beginPath(); x.moveTo(128, 0); x.lineTo(128, 384); x.moveTo(0, 150); x.lineTo(256, 150); x.stroke();
  return done(c);
}
/** porta de entrada de vidro escuro com caixilho */
export function doorTex() { const [c, x] = cv(256, 256); const g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, "#56657a"); g.addColorStop(1, "#2c3442"); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  x.strokeStyle = "#cfd2d6"; x.lineWidth = 10; x.strokeRect(5, 5, 246, 246); x.beginPath(); x.moveTo(128, 0); x.lineTo(128, 256); x.stroke(); x.fillStyle = "#e0c060"; x.fillRect(112, 120, 6, 30); x.fillRect(138, 120, 6, 30); return done(c); }
/** letreiro do friso: letras de metal escuras sobre o reboco */
export function friezeTex(text: string, bg = "#ebe6dc") { const [c, x] = cv(2048, 128); x.fillStyle = bg; x.fillRect(0, 0, 2048, 128);
  x.fillStyle = "#3b3a3c"; x.font = FONT(64, 700); x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(text, 1024, 66, 1960); return done(c); }
/** placar "DIAS SEM ACIDENTE / 00" */
export function scoreTex(n = "00") { const [c, x] = cv(512, 320);
  x.fillStyle = "#f3f1ea"; x.fillRect(0, 0, 512, 320); x.strokeStyle = "#1f6e45"; x.lineWidth = 22; x.strokeRect(11, 11, 490, 298);
  x.fillStyle = "#1f6e45"; x.fillRect(22, 22, 468, 70); x.fillStyle = "#ffffff"; x.font = FONT(40); x.textAlign = "center"; x.textBaseline = "middle"; x.fillText("DIAS SEM ACIDENTE", 256, 58, 450);
  x.fillStyle = "#202224"; x.fillRect(150, 112, 212, 170); x.fillStyle = "#ff3a2a"; x.font = FONT(150); x.fillText(n, 256, 200);
  x.fillStyle = "#2b2b2b"; x.font = FONT(26, 700); x.fillText("ÚLTIMO:", 82, 150); x.fillText("ONTEM", 82, 186); x.fillText("RECORDE:", 432, 150); x.fillText("2", 432, 190);
  return done(c); }
/** fachada de prédio residencial: andares de janelas com arco (bege/rosado) */
export function facadeTex(o: { floors: number; cols: number; wall: string; trim: string; arch?: boolean; seed?: number; band?: string }) {
  const W = 128 * o.cols, H = 128 * o.floors, [c, x] = cv(W, H), r = rnd(o.seed ?? 5);
  x.fillStyle = o.wall; x.fillRect(0, 0, W, H);
  for (let i = 0; i < 2500; i++) { x.fillStyle = `rgba(${r() < 0.5 ? "255,255,255" : "80,60,50"},0.05)`; x.fillRect(r() * W, r() * H, 3 + r() * 9, 3 + r() * 9); }
  if (o.band) { x.fillStyle = o.band; x.fillRect(0, 0, W, 46); }
  for (let f = 0; f < o.floors; f++) { x.fillStyle = o.trim; x.fillRect(0, f * 128 + 120, W, 8);
    for (let k = 0; k < o.cols; k++) { const x0 = k * 128 + 34, y0 = f * 128 + 26, w = 60, h = 78;
      const g = x.createLinearGradient(0, y0, 0, y0 + h); g.addColorStop(0, "#a9c4e6"); g.addColorStop(1, "#42597e"); x.fillStyle = g;
      x.beginPath(); if (o.arch) { x.moveTo(x0, y0 + h); x.lineTo(x0, y0 + w / 2); x.arc(x0 + w / 2, y0 + w / 2, w / 2, Math.PI, 0); x.lineTo(x0 + w, y0 + h); } else x.rect(x0, y0, w, h); x.closePath(); x.fill();
      x.strokeStyle = o.trim; x.lineWidth = 6; x.stroke(); x.beginPath(); x.moveTo(x0 + w / 2, y0 + (o.arch ? 8 : 0)); x.lineTo(x0 + w / 2, y0 + h); x.stroke();
      if (r() < 0.25) { x.fillStyle = "rgba(240,236,228,0.9)"; x.fillRect(x0 + 4, y0 + h * 0.35, w - 8, h * 0.6); } } }
  return done(c);
}
/** arranha-céu: faixas de janela horizontais (vidro azulado) */
export function towerTex(o: { wall: string; glass: string; rows: number; cols: number }) {
  const [c, x] = cv(256, 1024); x.fillStyle = o.wall; x.fillRect(0, 0, 256, 1024);
  const rh = 1024 / o.rows, cw = 256 / o.cols;
  for (let i = 0; i < o.rows; i++) for (let k = 0; k < o.cols; k++) { x.fillStyle = o.glass; x.globalAlpha = 0.75 + 0.25 * ((i * 7 + k * 3) % 5) / 5; x.fillRect(k * cw + cw * 0.12, i * rh + rh * 0.22, cw * 0.76, rh * 0.56); }
  x.globalAlpha = 1; return done(c);
}
/** listra quadriculada do táxi */
export function checkerTex() { const [c, x] = cv(512, 64); x.fillStyle = "#f4f4f2"; x.fillRect(0, 0, 512, 64); x.fillStyle = "#1c1c20"; for (let i = 0; i < 32; i++) for (let j = 0; j < 4; j++) if ((i + j) % 2) x.fillRect(i * 16, j * 16, 16, 16); return done(c); }
/** listras vermelho/branco diagonais da barreira */
export function barrierTex() { const [c, x] = cv(512, 64); x.fillStyle = "#f6f4f2"; x.fillRect(0, 0, 512, 64); x.fillStyle = "#d4282c"; for (let i = -2; i < 16; i++) { x.beginPath(); x.moveTo(i * 40, 64); x.lineTo(i * 40 + 20, 64); x.lineTo(i * 40 + 44, 0); x.lineTo(i * 40 + 24, 0); x.fill(); } return done(c); }
/** placa de rua verde com nome */
export function streetTex(name: string) { return plaqueTex([name], { w: 512, h: 96, bg: "#1f7a46", fg: "#ffffff", border: "#ffffff", px: 52 }); }
