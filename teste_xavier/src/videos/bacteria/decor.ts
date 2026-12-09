// Texturas HD de cenário (pedido do usuário no vídeo 23: "melhora a textura do ambiente, das paredes, da mesa").
// Cada uma vem com o relevo (bumpMap) desenhado junto. Escala: o ladrilho cobre N metros (comentado em cada uma).
//  - ashlarHD: parede de pedra em blocos grandes (2 m, 1024 px/m): fiadas desencontradas, cor por bloco, cinzel, furinhos, quinas lascadas
//  - brickHD2: tijolo real (2 m): 0,23 x 0,075 m, cores variadas, argamassa funda, fuligem (versão "suja" para o porão)
//  - flagHD: piso de lajes grandes irregulares (3 m), rachaduras, gasto no meio
//  - clothHD: pano xadrez do Tesouro com trama de tecido (2 m)
//  - velvetHD: veludo vermelho capitonê com botões (1 m); giltHD: dourado com ornamento (1 m)
//  - tapestryHD: tapeçaria (2 x 3 m, sem brasão real): bordas, losangos, árvore estilizada
//  - plankFloorHD: tábua larga e escura (para a Câmara)
//  - wallVary(): escurece a base da parede (umidade) e mancha por x,z do mundo
import * as THREE from "three";
import { ctex2 } from "./terrain";

type G = CanvasRenderingContext2D;
type R = () => number;
const U = (r: R, a: number, b: number) => a + (b - a) * r();
const TAU = Math.PI * 2;
const hex = (h: string, k: number, dh = 0) => { const n = parseInt(h.slice(1), 16); const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v, i) => Math.max(0, Math.min(255, Math.round(v * k + (i === 0 ? dh : i === 2 ? -dh : 0)))));
  return `rgb(${c[0]},${c[1]},${c[2]})`; };
const speck = (g: G, r: R, x0: number, y0: number, w: number, h: number, n: number, cols: string[], s0 = 1, s1 = 3) => {
  for (let i = 0; i < n; i++) { g.fillStyle = cols[i % cols.length]; const s = U(r, s0, s1); g.fillRect(x0 + r() * w, y0 + r() * h, s, s * U(r, 0.6, 1.2)); } };
const soft = (g: G, x: number, y: number, rad: number, rgba: string) => { const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, rgba); gr.addColorStop(1, rgba.replace(/[\d.]+\)$/, "0)")); g.fillStyle = gr; g.fillRect(x - rad, y - rad, 2 * rad, 2 * rad); };

// ---------------- pedra em blocos ----------------
const LIME = ["#cdbb9c", "#c4b08f", "#d6c6a8", "#bba684", "#d1bd9a", "#c8b593", "#b9a17f"];
export const ashlarHD = (key = "ashlar23", pal = LIME, mortar = "#8e7d66") => ctex2(key, 2048, 2048, 2311, (c, b, r) => {
  const S = 2048, rowH = 300, M = 9;                       // fiada de 0,29 m, junta de ~9 mm
  c.fillStyle = mortar; c.fillRect(0, 0, S, S); b.fillStyle = "#3a3a3a"; b.fillRect(0, 0, S, S);
  for (let row = 0; row * rowH < S; row++) {
    let x = -U(r, 0, 500); const y = row * rowH;
    while (x < S) { const w = U(r, 420, 820), col = pal[Math.floor(r() * pal.length)], k = U(r, 0.92, 1.06);
      const draw = (xx: number) => {
        const x0 = xx + M / 2, y0 = y + M / 2, ww = w - M, hh = rowH - M, ch = U(r, 4, 14);
        const pth = () => { c.beginPath(); c.moveTo(x0 + ch, y0); c.lineTo(x0 + ww - ch * 0.6, y0); c.lineTo(x0 + ww, y0 + ch); c.lineTo(x0 + ww, y0 + hh - ch * 0.8); c.lineTo(x0 + ww - ch, y0 + hh); c.lineTo(x0 + ch * 0.7, y0 + hh); c.lineTo(x0, y0 + hh - ch); c.lineTo(x0, y0 + ch * 0.5); c.closePath(); };
        pth(); const gr = c.createLinearGradient(x0, y0, x0 + ww * 0.3, y0 + hh); gr.addColorStop(0, hex(col, k * 1.06)); gr.addColorStop(1, hex(col, k * 0.93)); c.fillStyle = gr; c.fill();
        c.save(); pth(); c.clip();
        for (let i = 0; i < 5; i++) soft(c, x0 + r() * ww, y0 + r() * hh, U(r, 40, 140), r() < 0.5 ? "rgba(255,245,225,0.14)" : "rgba(90,70,50,0.12)");
        for (let i = 0; i < 70; i++) { const sx = x0 + r() * ww, sy = y0 + r() * hh, l = U(r, 10, 30), a = U(r, -0.5, 0.5) + 0.9; c.strokeStyle = r() < 0.5 ? "rgba(255,248,230,0.22)" : "rgba(70,55,40,0.2)"; c.lineWidth = 1.6;
          c.beginPath(); c.moveTo(sx, sy); c.lineTo(sx + l * Math.cos(a), sy + l * Math.sin(a)); c.stroke(); }   // marcas de cinzel
        speck(c, r, x0, y0, ww, hh, 260, ["rgba(70,55,40,.45)", "rgba(255,250,235,.35)", "rgba(110,95,75,.4)"], 1.5, 4);
        c.strokeStyle = "rgba(255,248,232,0.35)"; c.lineWidth = 3; c.beginPath(); c.moveTo(x0 + ch, y0 + 2); c.lineTo(x0 + ww - ch, y0 + 2); c.stroke();   // aresta de cima pega luz
        c.strokeStyle = "rgba(60,45,30,0.35)"; c.lineWidth = 4; c.beginPath(); c.moveTo(x0 + ch, y0 + hh - 2); c.lineTo(x0 + ww - ch, y0 + hh - 2); c.stroke();
        c.restore();
        // relevo: o bloco alto, mais alto no meio, furinhos
        pth(); const gb = b.createRadialGradient(x0 + ww / 2, y0 + hh / 2, 10, x0 + ww / 2, y0 + hh / 2, ww * 0.6); gb.addColorStop(0, "#d8d8d8"); gb.addColorStop(1, "#b0b0b0");
        b.save(); b.beginPath(); b.moveTo(x0 + ch, y0); b.lineTo(x0 + ww - ch * 0.6, y0); b.lineTo(x0 + ww, y0 + ch); b.lineTo(x0 + ww, y0 + hh - ch * 0.8); b.lineTo(x0 + ww - ch, y0 + hh); b.lineTo(x0 + ch * 0.7, y0 + hh); b.lineTo(x0, y0 + hh - ch); b.lineTo(x0, y0 + ch * 0.5); b.closePath();
        b.fillStyle = gb; b.fill(); b.clip(); speck(b, r, x0, y0, ww, hh, 160, ["#7a7a7a", "#909090"], 2, 5); b.restore();
      };
      draw(x); if (x + w > S) draw(x - S); if (x < 0) draw(x + S);
      x += w; }
  }
});
/** parede: mancha escura de umidade na base (até ~1,2 m) e variação em x,z (usa uCamWorld do shade.ts) */
export const wallVary = <T extends THREE.MeshLambertMaterial>(m: T, base = 0.0, damp = 0.22, amp = 0.1): T => {
  const prev = m.onBeforeCompile.bind(m), prevKey = m.customProgramCacheKey.bind(m);
  m.onBeforeCompile = (sh, rd) => {
    prev(sh, rd);
    sh.fragmentShader = sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
    {
      vec3 wpW = ( uCamWorld * vec4( -vViewPosition, 1.0 ) ).xyz;
      float n = cnoise( vec2( wpW.x + wpW.z, wpW.y ) / 1.7 + 4.2 ) * 0.6 + cnoise( vec2( wpW.x - wpW.z, wpW.y * 1.7 ) / 0.6 ) * 0.4;
      float h = wpW.y - ${base.toFixed(2)};
      float d = ( 1.0 - smoothstep( 0.0, 1.3 + 0.5 * n, h ) ) * ${damp.toFixed(3)};
      diffuseColor.rgb *= ( 1.0 - d ) * ( 1.0 + ${amp.toFixed(3)} * ( n - 0.5 ) * 2.0 );
      diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 0.86, 0.92, 0.78 ), d * 0.8 );   // um pouco de limo
    }`);
  };
  m.customProgramCacheKey = () => prevKey() + "_wv" + base.toFixed(2) + damp.toFixed(3);
  return m;
};

// ---------------- tijolo ----------------
export const brickHD2 = (dirty = false) => ctex2(dirty ? "brick23d" : "brick23", 2048, 2048, dirty ? 2313 : 2312, (c, b, r) => {
  const S = 2048, bw = 236, bh = 80, M = 12, cols = ["#b5583a", "#a44c33", "#c0643f", "#9a4630", "#b86a48", "#8f3f2c", "#c2724c"];
  c.fillStyle = dirty ? "#7f7466" : "#b9ab95"; c.fillRect(0, 0, S, S); b.fillStyle = "#353535"; b.fillRect(0, 0, S, S);
  speck(c, r, 0, 0, S, S, 9000, ["rgba(60,50,40,.35)", "rgba(220,210,190,.3)"], 1, 3);
  for (let row = 0; row * bh < S; row++) for (let i = -1; i * bw < S + bw; i++) {
    const x = i * bw + (row % 2) * (bw / 2) + U(r, -3, 3), y = row * bh, col = cols[Math.floor(r() * cols.length)], k = U(r, 0.85, 1.08);
    const x0 = x + M / 2, y0 = y + M / 2, w = bw - M, h = bh - M;
    const one = (xx: number) => {
      c.fillStyle = hex(col, k); c.beginPath(); c.roundRect(xx, y0, w, h, 6); c.fill();
      c.save(); c.beginPath(); c.roundRect(xx, y0, w, h, 6); c.clip();
      soft(c, xx + r() * w, y0 + r() * h, U(r, 30, 90), r() < 0.5 ? "rgba(255,220,190,0.18)" : "rgba(60,25,15,0.2)");
      speck(c, r, xx, y0, w, h, 90, ["rgba(50,20,10,.4)", "rgba(255,225,200,.3)", "rgba(30,20,15,.35)"], 1.5, 3.5);
      c.fillStyle = "rgba(255,230,205,0.22)"; c.fillRect(xx + 4, y0 + 2, w - 8, 4);
      c.fillStyle = "rgba(40,15,8,0.25)"; c.fillRect(xx + 4, y0 + h - 6, w - 8, 5);
      c.restore();
      b.fillStyle = "#c8c8c8"; b.beginPath(); b.roundRect(xx, y0, w, h, 8); b.fill(); speck(b, r, xx, y0, w, h, 40, ["#8a8a8a"], 2, 5);
    };
    one(x0); if (x0 + w > S) one(x0 - S);
  }
  if (dirty) { for (let i = 0; i < 26; i++) soft(c, r() * S, U(r, 0, S * 0.6), U(r, 160, 420), "rgba(25,18,14,0.32)");   // fuligem (mais em cima)
    const gr = c.createLinearGradient(0, 0, 0, S); gr.addColorStop(0, "rgba(20,14,10,0.45)"); gr.addColorStop(0.6, "rgba(20,14,10,0.08)"); gr.addColorStop(1, "rgba(20,14,10,0)"); c.fillStyle = gr; c.fillRect(0, 0, S, S); }
});

// ---------------- piso de lajes ----------------
export const flagHD = () => ctex2("flag23", 2048, 2048, 2314, (c, b, r) => {
  const S = 2048, cols = ["#b9ab93", "#ad9f87", "#c3b59c", "#a69780", "#b4a58c", "#9e8f78"];
  c.fillStyle = "#6f6352"; c.fillRect(0, 0, S, S); b.fillStyle = "#3a3a3a"; b.fillRect(0, 0, S, S);
  const rows = [0, 520, 1010, 1560, 2048];
  for (let i = 0; i < rows.length - 1; i++) { let x = -U(r, 0, 400); const y0 = rows[i], y1 = rows[i + 1];
    while (x < S) { const w = U(r, 480, 900), col = cols[Math.floor(r() * cols.length)];
      const one = (xx: number) => { const p = [[xx + 8 + U(r, 0, 10), y0 + 8 + U(r, 0, 8)], [xx + w - 8 - U(r, 0, 10), y0 + 8 + U(r, 0, 8)], [xx + w - 8 - U(r, 0, 10), y1 - 8 - U(r, 0, 8)], [xx + 8 + U(r, 0, 10), y1 - 8 - U(r, 0, 8)]];
        const path = (g: G) => { g.beginPath(); p.forEach(([px, py], k) => (k ? g.lineTo(px, py) : g.moveTo(px, py))); g.closePath(); };
        path(c); c.fillStyle = hex(col, U(r, 0.9, 1.05)); c.fill(); c.save(); path(c); c.clip();
        soft(c, xx + w / 2, (y0 + y1) / 2, w * 0.45, "rgba(255,245,225,0.16)");   // gasto (mais claro e liso) no meio
        for (let k = 0; k < 6; k++) soft(c, xx + r() * w, y0 + r() * (y1 - y0), U(r, 60, 200), r() < 0.5 ? "rgba(60,48,35,0.18)" : "rgba(255,245,230,0.12)");
        speck(c, r, xx, y0, w, y1 - y0, 700, ["rgba(60,50,40,.4)", "rgba(250,245,230,.3)", "rgba(110,95,80,.4)"], 1.5, 4.5);
        if (r() < 0.45) { let cx = xx + U(r, 0.2, 0.8) * w, cy = y0 + 10, a = U(r, 1.2, 1.9); c.strokeStyle = "rgba(55,42,30,0.7)"; c.lineWidth = 2.5; b.strokeStyle = "#202020"; b.lineWidth = 4;
          c.beginPath(); b.beginPath(); c.moveTo(cx, cy); b.moveTo(cx, cy); for (let k = 0; k < 9; k++) { a += U(r, -0.5, 0.5); cx += 40 * Math.cos(a); cy += 40 * Math.sin(a); c.lineTo(cx, cy); b.lineTo(cx, cy); } c.stroke(); b.stroke(); }
        c.restore(); path(b); b.fillStyle = "#c0c0c0"; b.fill(); };
      one(x); if (x + w > S) one(x - S); x += w; } }
});

// ---------------- pano xadrez com trama ----------------
export const clothHD = () => ctex2("cloth23", 2048, 2048, 2315, (c, b, r) => {
  const S = 2048, q = 256;
  for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { c.fillStyle = (i + j) % 2 ? "#2d5c3a" : "#24492f"; c.fillRect(i * q, j * q, q, q); }
  for (let y = 0; y < S; y += 4) { c.fillStyle = y % 8 ? "rgba(255,255,255,0.035)" : "rgba(0,0,0,0.06)"; c.fillRect(0, y, S, 2); }   // trama
  for (let x = 0; x < S; x += 4) { c.fillStyle = x % 8 ? "rgba(255,255,255,0.03)" : "rgba(0,0,0,0.05)"; c.fillRect(x, 0, 2, S); }
  for (let i = 0; i < 40; i++) soft(c, r() * S, r() * S, U(r, 80, 260), r() < 0.5 ? "rgba(120,170,120,0.08)" : "rgba(0,0,0,0.1)");   // dobras e gasto
  c.strokeStyle = "rgba(225,205,140,0.75)"; c.lineWidth = 6; c.setLineDash([14, 8]);
  for (let i = 0; i <= 8; i++) { c.beginPath(); c.moveTo(i * q, 0); c.lineTo(i * q, S); c.stroke(); c.beginPath(); c.moveTo(0, i * q); c.lineTo(S, i * q); c.stroke(); }   // costura (linha bordada)
  c.setLineDash([]);
  b.fillStyle = "#808080"; b.fillRect(0, 0, S, S); for (let y = 0; y < S; y += 4) { b.fillStyle = y % 8 ? "#8c8c8c" : "#747474"; b.fillRect(0, y, S, 2); }
  for (let i = 0; i <= 8; i++) { b.fillStyle = "#a8a8a8"; b.fillRect(i * q - 3, 0, 6, S); b.fillRect(0, i * q - 3, S, 6); }
});

// ---------------- veludo capitonê e dourado ----------------
export const velvetHD = () => ctex2("velvet23", 1024, 1024, 2316, (c, b, r) => {
  const S = 1024, n = 4, s = S / n;
  c.fillStyle = "#8e1f2c"; c.fillRect(0, 0, S, S); b.fillStyle = "#606060"; b.fillRect(0, 0, S, S);
  for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) { const x = i * s + (j % 2) * s / 2, y = j * s;
    for (const [xx, yy] of [[x, y], [x - S, y], [x, y - S]]) { soft(c, xx, yy, s * 0.62, "rgba(210,70,85,0.55)"); const gb = b.createRadialGradient(xx, yy, 0, xx, yy, s * 0.6); gb.addColorStop(0, "#e0e0e0"); gb.addColorStop(1, "rgba(96,96,96,0)"); b.fillStyle = gb; b.fillRect(xx - s, yy - s, 2 * s, 2 * s); } }
  for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) { const x = i * s + ((j + 1) % 2) * s / 2, y = j * s + s / 2;   // os botões no fundo das "almofadas"
    c.fillStyle = "#4a0d16"; c.beginPath(); c.arc(x % S, y % S, 13, 0, TAU); c.fill(); c.fillStyle = "rgba(255,180,180,0.4)"; c.beginPath(); c.arc(x % S - 4, y % S - 4, 4, 0, TAU); c.fill();
    b.fillStyle = "#303030"; b.beginPath(); b.arc(x % S, y % S, 18, 0, TAU); b.fill(); }
  speck(c, r, 0, 0, S, S, 6000, ["rgba(255,150,160,.08)", "rgba(40,0,10,.12)"], 1, 2);
});
export const giltHD = () => ctex2("gilt23", 1024, 1024, 2317, (c, b, r) => {
  const S = 1024; const gr = c.createLinearGradient(0, 0, S, S); gr.addColorStop(0, "#e6c265"); gr.addColorStop(0.5, "#b88a2e"); gr.addColorStop(1, "#e1bb5c"); c.fillStyle = gr; c.fillRect(0, 0, S, S);
  b.fillStyle = "#707070"; b.fillRect(0, 0, S, S);
  c.lineWidth = 10; b.lineWidth = 14;
  for (let k = 0; k < 4; k++) { const y = 128 + k * 256; c.strokeStyle = "#8a6218"; b.strokeStyle = "#d0d0d0";
    for (const g of [c, b]) { g.beginPath(); for (let x = 0; x <= S; x += 8) g.lineTo(x, y + 40 * Math.sin((x / S) * TAU * 4)); g.stroke(); }
    for (let x = 64; x < S; x += 128) { c.fillStyle = "#f7df92"; c.beginPath(); c.arc(x, y + 40 * Math.sin((x / S) * TAU * 4), 14, 0, TAU); c.fill(); } }
  speck(c, r, 0, 0, S, S, 3000, ["rgba(255,250,200,.25)", "rgba(90,60,10,.2)"], 1, 3);
});

// ---------------- tapeçaria (sem brasão real) ----------------
export const tapestryHD = (k: number) => ctex2("tap23_" + k, 1024, 1536, 2320 + k, (c, b, r) => {
  const W = 1024, H = 1536, base = ["#6e1f2a", "#1f3a5e", "#2f5232"][k % 3], acc = "#d9b25a";
  c.fillStyle = base; c.fillRect(0, 0, W, H);
  for (let y = 0; y < H; y += 3) { c.fillStyle = y % 6 ? "rgba(255,255,255,0.04)" : "rgba(0,0,0,0.07)"; c.fillRect(0, y, W, 2); }
  c.strokeStyle = acc; c.lineWidth = 26; c.strokeRect(50, 50, W - 100, H - 160);
  c.lineWidth = 8; c.strokeRect(96, 96, W - 192, H - 252);
  for (let y = 260; y < H - 300; y += 220) for (let x = 230; x < W - 150; x += 280) { c.fillStyle = "rgba(217,178,90,0.85)"; c.beginPath(); c.moveTo(x, y - 70); c.lineTo(x + 60, y); c.lineTo(x, y + 70); c.lineTo(x - 60, y); c.closePath(); c.fill();
    c.fillStyle = base; c.beginPath(); c.arc(x, y, 20, 0, TAU); c.fill(); }
  // árvore estilizada no meio
  c.fillStyle = "#e8cf86"; c.fillRect(W / 2 - 18, H * 0.45, 36, H * 0.32);
  for (let i = 0; i < 5; i++) { c.beginPath(); c.ellipse(W / 2, H * 0.45 - i * 70, 220 - i * 35, 70, 0, 0, TAU); c.fill(); }
  for (let x = 60; x < W - 40; x += 34) { c.strokeStyle = acc; c.lineWidth = 8; c.beginPath(); c.moveTo(x, H - 110); c.lineTo(x + 4, H - 20); c.stroke(); }   // franja
  speck(c, r, 0, 0, W, H, 9000, ["rgba(0,0,0,.1)", "rgba(255,240,200,.08)"], 1, 3);
  b.fillStyle = "#808080"; b.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 3) { b.fillStyle = y % 6 ? "#8a8a8a" : "#707070"; b.fillRect(0, y, W, 2); }
});

// ---------------- tábua larga escura ----------------
export const plankFloorHD = () => ctex2("plankF23", 2048, 2048, 2318, (c, b, r) => {
  const S = 2048, bw = 256, cols = ["#6a4630", "#5e3e2a", "#734d34", "#583a27", "#6f4a31"];
  for (let i = 0; i < S / bw; i++) { let y = -U(r, 0, 900);
    while (y < S) { const len = U(r, 900, 1600), col = cols[Math.floor(r() * cols.length)];
      const one = (yy: number) => { c.fillStyle = hex(col, U(r, 0.9, 1.08)); c.fillRect(i * bw + 4, yy + 4, bw - 8, len - 8);
        for (let k = 0; k < 14; k++) { const x = i * bw + U(r, 16, bw - 16); c.strokeStyle = r() < 0.3 ? "rgba(255,220,180,0.12)" : "rgba(30,15,8,0.25)"; c.lineWidth = U(r, 1.5, 4);
          c.beginPath(); c.moveTo(x, yy + 8); c.bezierCurveTo(x + U(r, -10, 10), yy + len / 3, x + U(r, -10, 10), yy + (2 * len) / 3, x + U(r, -6, 6), yy + len - 8); c.stroke(); }
        for (const ny of [yy + 30, yy + len - 30]) for (const nx of [i * bw + 40, i * bw + bw - 40]) { c.fillStyle = "#2a1a10"; c.beginPath(); c.arc(nx, ny, 7, 0, TAU); c.fill(); }
        b.fillStyle = "#b8b8b8"; b.fillRect(i * bw + 4, yy + 4, bw - 8, len - 8); };
      one(y); if (y + len > S) one(y - S); y += len; } }
  c.fillStyle = "rgba(255,230,190,0.08)"; c.fillRect(0, 0, S, S);
});

// ---------------- folhagem: copa com tufos de folhas e luz por cima ----------------
export const leafHD = (k: number) => ctex2("leaf23_" + k, 1024, 1024, 2330 + k, (c, b, r) => {
  const S = 1024, base = ["#4f9a3f", "#3f8a35", "#62a84a"][k % 3];
  c.fillStyle = base; c.fillRect(0, 0, S, S); b.fillStyle = "#606060"; b.fillRect(0, 0, S, S);
  for (let i = 0; i < 900; i++) { const x = r() * S, y = r() * S, rr = U(r, 14, 34), a = r() * TAU, lit = r();
    for (const [xx, yy] of [[x, y], [x - S, y], [x, y - S], [x - S, y - S]]) {
      c.fillStyle = lit < 0.35 ? "rgba(255,255,220,0.18)" : lit < 0.7 ? "rgba(20,50,20,0.22)" : "rgba(120,170,80,0.25)";
      c.beginPath(); c.ellipse(xx, yy, rr, rr * 0.55, a, 0, TAU); c.fill();
      c.strokeStyle = "rgba(20,40,15,0.25)"; c.lineWidth = 1.5; c.beginPath(); c.moveTo(xx - rr * Math.cos(a) * 0.8, yy - rr * Math.sin(a) * 0.8); c.lineTo(xx + rr * Math.cos(a) * 0.8, yy + rr * Math.sin(a) * 0.8); c.stroke();
      b.fillStyle = lit < 0.5 ? "#9a9a9a" : "#505050"; b.beginPath(); b.ellipse(xx, yy, rr, rr * 0.55, a, 0, TAU); b.fill(); } }
});
