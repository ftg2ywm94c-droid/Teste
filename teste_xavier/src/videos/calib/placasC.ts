// C1 (NÃO POSTAR): os textos do cenário (CLAUDE.md §16: 2-3 textos legíveis em português por cenário, contando piada ou contexto).
// Tudo desenhado em canvas com a Poppins (carregada em loadKit antes de qualquer textura).
import * as THREE from "three";
import { ctex, rng } from "./paint";

const F = (px: number) => `bold ${px}px Poppins, sans-serif`;
type G = CanvasRenderingContext2D;
const fit = (g: G, s: string, px: number, maxW: number) => { let p = px; g.font = F(p); while (g.measureText(s).width > maxW && p > 8) { p -= 2; g.font = F(p); } return p; };
const text = (g: G, s: string, x: number, y: number, px: number, col: string, maxW = 1e4, align: CanvasTextAlign = "center", stroke?: [string, number]) => {
  fit(g, s, px, maxW); g.textAlign = align; g.textBaseline = "middle";
  if (stroke) { g.lineJoin = "round"; g.strokeStyle = stroke[0]; g.lineWidth = stroke[1]; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y);
};
const rr = (g: G, x: number, y: number, w: number, h: number, r: number) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
/** sujeira leve (poeira, ferrugem nos cantos): nada de cor chapada */
const grime = (g: G, w: number, h: number, seed: number, k = 1) => {
  const r = rng(seed);
  for (let i = 0; i < 70 * k; i++) { const x = r() * w, y = r() * h, s = 6 + r() * 40; const c = g.createRadialGradient(x, y, 0, x, y, s); c.addColorStop(0, `rgba(70,55,40,${0.05 + 0.06 * r()})`); c.addColorStop(1, "rgba(70,55,40,0)"); g.fillStyle = c; g.fillRect(x - s, y - s, 2 * s, 2 * s); }
  const v = g.createLinearGradient(0, h * 0.7, 0, h); v.addColorStop(0, "rgba(60,45,30,0)"); v.addColorStop(1, `rgba(60,45,30,${0.18 * k})`); g.fillStyle = v; g.fillRect(0, 0, w, h);
};

// ---------------- rua ----------------
export const outdoorTex = () => ctex("C_outdoor", 1024, 512, (g) => {
  const bg = g.createLinearGradient(0, 0, 0, 512); bg.addColorStop(0, "#ffd23a"); bg.addColorStop(1, "#f6b81e"); g.fillStyle = bg; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = "#1a2a4a"; g.fillRect(0, 0, 1024, 120); text(g, "FUNILARIA DO TONHO", 512, 62, 78, "#ffffff", 980);
  text(g, "BATEU?", 300, 220, 120, "#1a2a4a", 520); text(g, "A GENTE DESAMASSA.", 512, 330, 78, "#c23a2a", 960);
  text(g, "(11) 4002-8922", 512, 440, 56, "#1a2a4a", 700);
  // o carrinho amassado
  g.save(); g.translate(860, 220); g.fillStyle = "#c23a2a"; rr(g, -90, -30, 180, 60, 20); g.fill(); g.fillStyle = "#1a2a4a"; g.beginPath(); g.arc(-50, 32, 20, 0, 7); g.arc(50, 32, 20, 0, 7); g.fill();
  g.strokeStyle = "#1a2a4a"; g.lineWidth = 6; g.beginPath(); g.moveTo(80, -28); g.lineTo(64, -6); g.lineTo(84, 10); g.stroke(); g.restore();
  grime(g, 1024, 512, 11, 0.8);
});
export const dpTex = () => ctex("C_dp", 1024, 192, (g) => {
  g.fillStyle = "#14305c"; g.fillRect(0, 0, 1024, 192); g.strokeStyle = "#e8d28a"; g.lineWidth = 8; g.strokeRect(10, 10, 1004, 172);
  // brasão simples
  g.fillStyle = "#e8d28a"; g.beginPath(); g.moveTo(100, 40); g.lineTo(150, 50); g.lineTo(150, 110); g.quadraticCurveTo(150, 150, 100, 165); g.quadraticCurveTo(50, 150, 50, 110); g.lineTo(50, 50); g.closePath(); g.fill();
  g.fillStyle = "#14305c"; text(g, "★", 100, 102, 60, "#14305c");
  text(g, "DELEGACIA DE POLÍCIA", 590, 78, 76, "#ffffff", 800); text(g, "1º DISTRITO • TRÂNSITO", 590, 145, 40, "#e8d28a", 800);
});
/** a face do placar (sem os dígitos: as lâminas são peças à parte) */
export const boardTex = () => ctex("C_placar", 1024, 688, (g) => {
  g.fillStyle = "#f4f1e8"; g.fillRect(0, 0, 1024, 688);
  g.fillStyle = "#1f6f3e"; g.fillRect(0, 0, 1024, 170); text(g, "DIAS SEM ACIDENTE", 512, 92, 104, "#ffffff", 960);
  g.fillStyle = "#1b1b1b"; rr(g, 222, 200, 580, 330, 18); g.fill();
  text(g, "NESTA CIDADE", 512, 572, 52, "#1f6f3e", 900);
  text(g, "RECORDE ANTERIOR: 0 DIAS", 512, 640, 40, "#c23a2a", 900);
  for (const [x, y] of [[40, 40], [984, 40], [40, 648], [984, 648]]) { g.fillStyle = "#8a8a8a"; g.beginPath(); g.arc(x, y, 12, 0, 7); g.fill(); }
  grime(g, 1024, 688, 21, 1.0);
  const r = rng(5); for (let i = 0; i < 9; i++) { const x = r() * 1024, y = 170 + r() * 30; const c = g.createLinearGradient(x, y, x, y + 60 + r() * 80); c.addColorStop(0, "rgba(140,70,30,0.45)"); c.addColorStop(1, "rgba(140,70,30,0)"); g.fillStyle = c; g.fillRect(x, y, 5 + r() * 6, 140); }   // ferrugem escorrendo
});
/** uma lâmina de dígito do placar */
export const digitTex = (d: string) => ctex(`C_dig_${d}`, 256, 384, (g) => {
  const bg = g.createLinearGradient(0, 0, 0, 384); bg.addColorStop(0, "#2a2a2a"); bg.addColorStop(0.5, "#1a1a1a"); bg.addColorStop(1, "#262626"); g.fillStyle = bg; rr(g, 6, 6, 244, 372, 22); g.fill();
  text(g, d, 128, 200, 330, "#f6f2e6"); g.fillStyle = "rgba(0,0,0,0.6)"; g.fillRect(6, 190, 244, 5);
});
export const padariaTex = () => ctex("C_padaria", 1024, 224, (g) => {
  const bg = g.createLinearGradient(0, 0, 0, 224); bg.addColorStop(0, "#7a2a1a"); bg.addColorStop(1, "#5a1e12"); g.fillStyle = bg; g.fillRect(0, 0, 1024, 224);
  text(g, "PADARIA PÃO NOSSO", 512, 92, 92, "#ffe8b0", 980, "center", ["#2a0e08", 10]); text(g, "DESDE 1987 • PÃO QUENTE ÀS 17H", 512, 178, 40, "#ffd27a", 900);
});
export const fiadoTex = () => ctex("C_fiado", 512, 360, (g) => {
  g.fillStyle = "#fff6d8"; g.fillRect(0, 0, 512, 360); g.strokeStyle = "#c23a2a"; g.lineWidth = 12; g.strokeRect(14, 14, 484, 332);
  text(g, "FIADO", 256, 120, 120, "#c23a2a", 460); text(g, "SÓ AMANHÃ", 256, 250, 92, "#1a1a1a", 460); grime(g, 512, 360, 31, 0.5);
});
export const ruaTex = () => ctex("C_rua", 512, 160, (g) => {
  g.fillStyle = "#1e4ea8"; rr(g, 0, 0, 512, 160, 16); g.fill(); g.strokeStyle = "#ffffff"; g.lineWidth = 8; rr(g, 12, 12, 488, 136, 10); g.stroke();
  text(g, "R. DAS FLORES", 256, 70, 70, "#ffffff", 470); text(g, "CEP 01234-000", 256, 124, 28, "#dfe6ff", 470);
});
export const limiteTex = () => ctex("C_limite", 256, 256, (g) => {
  g.fillStyle = "#ffffff"; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.strokeStyle = "#d22a2a"; g.lineWidth = 28; g.beginPath(); g.arc(128, 128, 108, 0, 7); g.stroke();
  text(g, "30", 128, 120, 110, "#111111"); text(g, "km/h", 128, 186, 36, "#111111");
});
/** placa Mercosul (40 × 13 cm) */
export const plateTex = (s: string) => ctex(`C_placa_${s}`, 512, 166, (g) => {
  g.fillStyle = "#ffffff"; rr(g, 0, 0, 512, 166, 14); g.fill(); g.fillStyle = "#1e40a8"; g.fillRect(0, 0, 512, 34);
  text(g, "BRASIL", 256, 18, 24, "#ffffff"); g.fillStyle = "#1a8a3a"; g.fillRect(14, 6, 30, 22); g.strokeStyle = "#111"; g.lineWidth = 6; rr(g, 3, 3, 506, 160, 12); g.stroke();
  text(g, s, 256, 104, 104, "#111111", 480);
});
export const taxiDoorTex = () => ctex("C_taxi", 512, 256, (g) => {
  g.clearRect(0, 0, 512, 256); g.fillStyle = "#1a1a1a"; for (let i = 0; i < 16; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2 === 0) g.fillRect(i * 32, j * 24, 32, 24);
  text(g, "TÁXI DEVAGAR", 256, 110, 64, "#1a1a1a", 490); text(g, "...SE VAI AO LONGE", 256, 172, 40, "#1a1a1a", 490); text(g, "Nº 0030", 256, 222, 30, "#1a1a1a", 490);
});
export const taxiRoofTex = () => ctex("C_taxiroof", 256, 96, (g) => { g.fillStyle = "#f6f2e6"; rr(g, 0, 0, 256, 96, 18); g.fill(); text(g, "TÁXI", 128, 50, 64, "#1a1a1a"); });
export const entregaTex = () => ctex("C_entrega", 512, 512, (g) => {
  g.fillStyle = "#d8262a"; g.fillRect(0, 0, 512, 512); text(g, "ENTREGA", 256, 140, 100, "#ffffff", 480);
  text(g, "RÁPIDA", 256, 260, 100, "#ffffff", 480); g.strokeStyle = "#111"; g.lineWidth = 16; g.beginPath(); g.moveTo(70, 270); g.lineTo(440, 240); g.stroke();
  g.save(); g.translate(256, 380); g.rotate(-0.08); text(g, "SEGURA", 0, 0, 104, "#ffe24a", 480, "center", ["#111", 10]); g.restore(); grime(g, 512, 512, 41, 0.6);
});
export const faixaTex = () => ctex("C_faixa", 1024, 256, (g) => {
  g.fillStyle = "#f6f2e6"; g.fillRect(0, 0, 1024, 256); g.strokeStyle = "#1f6f3e"; g.lineWidth = 14; g.strokeRect(10, 10, 1004, 236);
  text(g, "OBRIGADO, DELEGADO!", 512, 108, 112, "#1f6f3e", 980); text(g, "30 DIAS SEM BATIDA ♥", 512, 200, 56, "#c23a2a", 980);
});
export const cartazTex = (k: number) => ctex(`C_cartaz_${k}`, 384, 256, (g) => {
  g.fillStyle = ["#ffe24a", "#ffffff", "#9ad0ff"][k % 3]; g.fillRect(0, 0, 384, 256); g.strokeStyle = "#1a1a1a"; g.lineWidth = 8; g.strokeRect(6, 6, 372, 244);
  const s = [["VALEU,", "DOUTOR!"], ["MEU SEGURO", "AGRADECE"], ["ESPINHO", "PRA SEMPRE"]][k % 3];
  text(g, s[0], 192, 90, 70, "#1a1a1a", 350); text(g, s[1], 192, 175, 70, "#c23a2a", 350);
});

// ---------------- sala ----------------
export const chartTex = () => ctex("C_grafico", 1024, 640, (g) => {
  g.fillStyle = "#fbfbf6"; g.fillRect(0, 0, 1024, 640); text(g, "BATIDAS POR DIA", 512, 56, 64, "#1a2a4a", 900);
  g.strokeStyle = "#1a2a4a"; g.lineWidth = 6; g.beginPath(); g.moveTo(90, 110); g.lineTo(90, 560); g.lineTo(980, 560); g.stroke();
  const v = [6, 7, 5, 8, 9, 7, 10, 9, 11, 12]; v.forEach((y, i) => { const x = 120 + i * 62, h = y * 36; g.fillStyle = "#d23a2a"; g.fillRect(x, 560 - h, 44, h); });
  g.setLineDash([22, 16]); g.strokeStyle = "#1f8a4e"; g.lineWidth = 10; g.beginPath(); g.moveTo(740, 560 - 12 * 36 + 20); g.quadraticCurveTo(860, 300, 970, 548); g.stroke(); g.setLineDash([]);
  text(g, "COM ESPINHO?", 860, 250, 44, "#1f8a4e", 260);
  text(g, "SEG  TER  QUA  QUI  SEX  SÁB  DOM", 420, 600, 30, "#4a4a4a", 700);
});
export const bolaoTex = () => ctex("C_bolao", 512, 680, (g) => {
  g.fillStyle = "#fdfbf2"; g.fillRect(0, 0, 512, 680); g.strokeStyle = "#c8d4e8"; g.lineWidth = 3; for (let y = 130; y < 680; y += 52) { g.beginPath(); g.moveTo(20, y); g.lineTo(492, y); g.stroke(); }
  text(g, "BOLÃO DO ESPINHO", 256, 54, 50, "#1a2a4a", 470); text(g, "QUANTO TEMPO DURA?", 256, 100, 32, "#c23a2a", 470);
  [["SOUZA", "3 DIAS", "R$ 50"], ["PAIVA", "1 SEMANA", "R$ 20"], ["LIMA", "2 DIAS", "R$ 100"], ["ROCHA", "AMANHÃ", "R$ 10"], ["DELEGADO", "PRA SEMPRE", "R$ 500"]].forEach(([n, d, v], i) => {
    const y = 170 + i * 104; text(g, n, 30, y, 36, "#2a2a2a", 160, "left"); text(g, d, 300, y, 34, "#1a2a4a", 200); text(g, v, 490, y, 36, i === 4 ? "#1f8a4e" : "#c23a2a", 140, "right"); });
});
export const notaTex = (v: number) => ctex(`C_nota_${v}`, 256, 128, (g) => {
  const c = v === 100 ? "#4aa0d8" : v === 50 ? "#e8a040" : "#e85a8a"; g.fillStyle = c; g.fillRect(0, 0, 256, 128); g.strokeStyle = "rgba(0,0,0,0.25)"; g.lineWidth = 6; g.strokeRect(8, 8, 240, 112);
  g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.ellipse(80, 64, 40, 46, 0, 0, 7); g.fill(); text(g, `R$ ${v}`, 180, 64, 44, "#1a1a1a", 140);
});
export const canecaTex = () => ctex("C_caneca", 256, 128, (g) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, 256, 128); text(g, "MELHOR CHEFE", 128, 44, 30, "#1a2a4a", 240); text(g, "DO MUNDO*", 128, 84, 30, "#c23a2a", 240); text(g, "*segundo ele", 128, 114, 16, "#4a4a4a", 240); });
export const portaTex = () => ctex("C_porta", 512, 128, (g) => { g.fillStyle = "#e8d28a"; rr(g, 0, 0, 512, 128, 12); g.fill(); text(g, "SALA DE REUNIÃO", 256, 64, 52, "#1a2a4a", 480); });

// ---------------- oficina ----------------
export const caixaTex = () => ctex("C_caixa", 512, 384, (g) => {
  g.fillStyle = "#c89a5a"; g.fillRect(0, 0, 512, 384); const r = rng(9); for (let i = 0; i < 160; i++) { g.strokeStyle = `rgba(120,80,40,${0.1 + 0.15 * r()})`; g.lineWidth = 1 + r() * 2; g.beginPath(); const y = r() * 384; g.moveTo(0, y); g.lineTo(512, y + (r() - 0.5) * 10); g.stroke(); }
  g.fillStyle = "#c23a2a"; g.fillRect(0, 40, 512, 90); text(g, "ESPINHOS DE AÇO", 256, 86, 60, "#ffffff", 490);
  text(g, "QTD: 5.000", 256, 186, 72, "#1a1a1a", 490); text(g, "FRÁGIL: O MOTORISTA", 256, 268, 36, "#1a1a1a", 490);
  g.strokeStyle = "#1a1a1a"; g.lineWidth = 6; g.beginPath(); g.moveTo(200, 340); g.lineTo(220, 310); g.lineTo(240, 340); g.moveTo(280, 340); g.lineTo(300, 310); g.lineTo(320, 340); g.stroke();
  text(g, "ESTE LADO PRA CIMA", 256, 362, 22, "#1a1a1a", 490); grime(g, 512, 384, 51, 0.7);
});
export const oficinaTex = () => ctex("C_oficina", 1024, 200, (g) => { g.fillStyle = "#1a1a1a"; g.fillRect(0, 0, 1024, 200); text(g, "OFICINA DO TONHO", 512, 82, 100, "#ffd23a", 980); text(g, "MECÂNICA • FUNILARIA • ESPINHOS", 512, 162, 40, "#ffffff", 980); grime(g, 1024, 200, 61, 0.6); });
export const milagreTex = () => ctex("C_milagre", 512, 320, (g) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, 512, 320); g.strokeStyle = "#1a1a1a"; g.lineWidth = 10; g.strokeRect(10, 10, 492, 300); text(g, "NÃO FAZEMOS", 256, 90, 64, "#1a1a1a", 470); text(g, "FIADO", 256, 168, 70, "#c23a2a", 470); text(g, "NEM MILAGRE", 256, 248, 64, "#1a1a1a", 470); grime(g, 512, 320, 71, 0.8); });
export const calendTex = () => ctex("C_calend", 256, 320, (g) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, 256, 320); g.fillStyle = "#c23a2a"; g.fillRect(0, 0, 256, 70); text(g, "DEZEMBRO", 128, 36, 34, "#ffffff", 240);
  for (let i = 0; i < 31; i++) { const x = 22 + (i % 7) * 35, y = 96 + Math.floor(i / 7) * 44; text(g, `${i + 1}`, x + 10, y, 20, i === 30 ? "#c23a2a" : "#2a2a2a", 40); if (i < 30) { g.strokeStyle = "#c23a2a"; g.lineWidth = 2; g.beginPath(); g.moveTo(x - 2, y - 10); g.lineTo(x + 22, y + 10); g.stroke(); } } });

// ---------------- carro ----------------
/** o painel aceso: velocímetro (agulha baixa), relógio, odômetro */
export const dashTex = (kmh: number, clock: string) => ctex(`C_painel_${kmh}_${clock}`, 768, 256, (g) => {
  g.fillStyle = "#07090c"; g.fillRect(0, 0, 768, 256);
  for (const [cx, lab] of [[170, "km/h"], [598, "rpm x1000"]] as [number, string][]) {
    const gr = g.createRadialGradient(cx, 140, 20, cx, 140, 110); gr.addColorStop(0, "#0e2a3a"); gr.addColorStop(1, "#05080c"); g.fillStyle = gr; g.beginPath(); g.arc(cx, 140, 108, 0, 7); g.fill();
    g.strokeStyle = "#3ad0ff"; g.lineWidth = 5; g.beginPath(); g.arc(cx, 140, 100, Math.PI * 0.75, Math.PI * 2.25); g.stroke();
    for (let i = 0; i <= 12; i++) { const a = Math.PI * 0.75 + (i / 12) * Math.PI * 1.5; g.strokeStyle = "#cfefff"; g.lineWidth = 3; g.beginPath(); g.moveTo(cx + 84 * Math.cos(a), 140 + 84 * Math.sin(a)); g.lineTo(cx + 98 * Math.cos(a), 140 + 98 * Math.sin(a)); g.stroke(); }
    const val = cx < 400 ? kmh / 220 : 0.12, a = Math.PI * 0.75 + val * Math.PI * 1.5; g.strokeStyle = "#ff4a2a"; g.lineWidth = 7; g.beginPath(); g.moveTo(cx, 140); g.lineTo(cx + 88 * Math.cos(a), 140 + 88 * Math.sin(a)); g.stroke();
    text(g, lab, cx, 200, 22, "#8ad8ff");
  }
  text(g, `${kmh}`, 170, 150, 54, "#ffffff"); text(g, clock, 384, 60, 54, "#ffffff"); text(g, "ODO 048.215", 384, 120, 26, "#8ad8ff"); text(g, "CINTO ✓", 384, 170, 26, "#7aff9a");
  text(g, "VÁ COM CALMA", 384, 220, 22, "#ffd23a");
});
export const phoneTex = (k: number) => ctex(`C_cel_${k}`, 256, 512, (g) => {
  g.fillStyle = "#0b0b10"; rr(g, 0, 0, 256, 512, 34); g.fill(); const bg = g.createLinearGradient(0, 0, 0, 512); bg.addColorStop(0, "#5a4ad8"); bg.addColorStop(1, "#d85aa8"); g.fillStyle = bg; rr(g, 10, 10, 236, 492, 28); g.fill();
  text(g, k ? "07:58" : "07:42", 128, 110, 66, "#ffffff"); text(g, k ? "DIA 31, SEM ESPINHO" : "SEGUNDA, DIA 1", 128, 160, 20, "#ffffff", 220);
  const msgs = k ? [["CHEFE", "Hoje sem espinho!"], ["MÃE", "Vai devagar, filho"]] : [["MÃE", "Vai devagar, filho"], ["CHEFE", "Atrasado de novo??"]];
  msgs.forEach(([a, b], i) => { const y = 220 + i * 110; g.fillStyle = "rgba(255,255,255,0.9)"; rr(g, 20, y, 216, 92, 18); g.fill(); text(g, a, 36, y + 26, 20, "#5a4ad8", 190, "left"); text(g, b, 36, y + 62, 22, "#1a1a1a", 190, "left"); });
});
export const copoTex = () => ctex("C_copo", 256, 128, (g) => { g.fillStyle = "#f6f2e6"; g.fillRect(0, 0, 256, 128); g.fillStyle = "#7a2a1a"; g.fillRect(0, 34, 256, 60); text(g, "PÃO NOSSO", 128, 64, 34, "#ffe8b0", 240); });
/** costura do banco: couro escuro com pesponto */
export const seatTex = () => ctex("C_banco", 256, 256, (g) => {
  g.fillStyle = "#2a2622"; g.fillRect(0, 0, 256, 256); const r = rng(77); for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(255,255,255,${0.02 * r()})`; g.fillRect(r() * 256, r() * 256, 2, 2); }
  g.strokeStyle = "#c8a46a"; g.lineWidth = 2; g.setLineDash([7, 6]); for (const x of [40, 216]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); } for (const y of [60, 128, 196]) { g.beginPath(); g.moveTo(40, y); g.lineTo(216, y); g.stroke(); }
});
/** poeira leve na pintura (rugosidade) */
export const dustTex = () => { const t = ctex("C_poeira", 512, 512, (g) => {
  g.fillStyle = "#2a2a2a"; g.fillRect(0, 0, 512, 512); const r = rng(88); for (let i = 0; i < 900; i++) { const x = r() * 512, y = r() * 512, s = 2 + r() * 14; g.fillStyle = `rgba(200,200,200,${0.05 + 0.12 * r()})`; g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); }
  const v = g.createLinearGradient(0, 300, 0, 512); v.addColorStop(0, "rgba(200,200,200,0)"); v.addColorStop(1, "rgba(200,200,200,0.35)"); g.fillStyle = v; g.fillRect(0, 0, 512, 512); });
  t.colorSpace = THREE.NoColorSpace; return t; };

// ---------------- asfalto e paredes ----------------
/** remendos e marcas de pneu (camada transparente por cima do asfalto) */
export const roadDecalTex = () => ctex("C_asfalto_marcas", 1024, 4096, (g) => {
  g.clearRect(0, 0, 1024, 4096); const r = rng(101);
  for (let k = 0; k < 9; k++) { const x = 100 + r() * 820, y = r() * 4000, w = 90 + r() * 220, h = 120 + r() * 380; g.fillStyle = k % 3 ? "rgba(20,20,22,0.55)" : "rgba(120,118,112,0.45)";
    g.beginPath(); g.moveTo(x, y); for (let i = 0; i < 10; i++) g.lineTo(x + (i % 2 ? w : w * 0.92) + (r() - 0.5) * 16, y + (i / 9) * h); g.lineTo(x - 10, y + h); g.closePath(); g.fill();
    g.strokeStyle = "rgba(10,10,10,0.5)"; g.lineWidth = 4; g.stroke(); }
  for (let k = 0; k < 14; k++) { const x = 180 + r() * 660, y = r() * 4000, L = 300 + r() * 900; g.strokeStyle = `rgba(10,10,10,${0.12 + 0.18 * r()})`; g.lineWidth = 26 + r() * 14;
    g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + (r() - 0.5) * 120, y + L * 0.3, x + (r() - 0.5) * 160, y + L * 0.6, x + (r() - 0.5) * 220, y + L); g.stroke();
    g.beginPath(); g.moveTo(x + 150, y); g.bezierCurveTo(x + 150 + (r() - 0.5) * 120, y + L * 0.3, x + 150 + (r() - 0.5) * 160, y + L * 0.6, x + 150 + (r() - 0.5) * 220, y + L); g.stroke(); }
  for (let k = 0; k < 40; k++) { const x = r() * 1024, y = r() * 4096; g.strokeStyle = "rgba(15,15,15,0.5)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); for (let i = 0; i < 6; i++) g.lineTo(x + (r() - 0.5) * 80, y + i * 18 + r() * 10); g.stroke(); }   // rachaduras
});
/** sujeira de fachada: escorrido embaixo das janelas e barra de pó no rodapé */
export const facadeGrimeTex = (seed: number) => ctex(`C_sujeira_${seed}`, 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512); const r = rng(seed);
  const v = g.createLinearGradient(0, 380, 0, 512); v.addColorStop(0, "rgba(40,30,20,0)"); v.addColorStop(1, "rgba(40,30,20,0.4)"); g.fillStyle = v; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 26; i++) { const x = r() * 512, y = r() * 300, L = 40 + r() * 160; const c = g.createLinearGradient(x, y, x, y + L); c.addColorStop(0, "rgba(40,30,20,0.22)"); c.addColorStop(1, "rgba(40,30,20,0)"); g.fillStyle = c; g.fillRect(x, y, 3 + r() * 8, L); }
  for (let i = 0; i < 40; i++) { const x = r() * 512, y = r() * 512, s = 10 + r() * 50, c = g.createRadialGradient(x, y, 0, x, y, s); c.addColorStop(0, "rgba(50,40,30,0.08)"); c.addColorStop(1, "rgba(50,40,30,0)"); g.fillStyle = c; g.fillRect(x - s, y - s, 2 * s, 2 * s); }
});
export const awningTex = (a: string, b: string) => ctex(`C_toldo_${a}${b}`, 512, 256, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(i * 64, 0, 64, 256); } const v = g.createLinearGradient(0, 0, 0, 256); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,0.18)"); g.fillStyle = v; g.fillRect(0, 0, 512, 256); });
export const windowTex = (seed: number) => ctex(`C_janela_${seed}`, 256, 256, (g) => {   // o que se vê atrás do vidro: cortina, luz, móveis
  const r = rng(seed); g.fillStyle = ["#3a3028", "#2a3038", "#403428"][seed % 3]; g.fillRect(0, 0, 256, 256);
  g.fillStyle = ["#e8d8b8", "#c8d8e8", "#f0c8a8", "#d8e8c8"][seed % 4]; g.fillRect(0, 0, 70 + r() * 30, 256); g.fillRect(256 - 60 - r() * 30, 0, 90, 256);
  const c = g.createRadialGradient(128, 40, 0, 128, 40, 120); c.addColorStop(0, "rgba(255,230,180,0.35)"); c.addColorStop(1, "rgba(255,230,180,0)"); g.fillStyle = c; g.fillRect(0, 0, 256, 256);
});
export const blindsTex = () => ctex("C_persiana", 256, 512, (g) => { g.clearRect(0, 0, 256, 512); for (let y = 0; y < 512; y += 32) { g.fillStyle = "#f2efe6"; g.fillRect(0, y, 256, 20); g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, y + 18, 256, 3); } });
export const leafTex = () => ctex("C_folha", 96, 128, (g) => { g.clearRect(0, 0, 96, 128); g.fillStyle = "#d08a2a"; g.strokeStyle = "#1c1814"; g.lineWidth = 4; g.beginPath(); g.moveTo(48, 6); g.bezierCurveTo(90, 40, 82, 96, 48, 122); g.bezierCurveTo(14, 96, 6, 40, 48, 6); g.fill(); g.stroke(); g.beginPath(); g.moveTo(48, 12); g.lineTo(48, 118); g.stroke(); });
export const nestTex = () => ctex("C_ninho", 256, 160, (g) => {
  g.clearRect(0, 0, 256, 160); const r = rng(5); for (let i = 0; i < 260; i++) { const a = r() * Math.PI, R = 60 + r() * 60; g.strokeStyle = ["#7a5a32", "#9a7a4a", "#5a4026", "#b89a62"][i % 4]; g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(128 + Math.cos(a) * R, 110 + Math.sin(a) * 30 - 20); g.lineTo(128 + Math.cos(a + 0.6) * R * 0.9, 110 + Math.sin(a + 0.6) * 30 - 10); g.stroke(); }
  for (const x of [104, 136, 120]) { g.fillStyle = "#cfe8f0"; g.strokeStyle = "#1c1814"; g.lineWidth = 3; g.beginPath(); g.ellipse(x, 86, 14, 18, 0, 0, 7); g.fill(); g.stroke(); }
});
export const birdTex = () => ctex("C_passaro", 160, 128, (g) => { g.clearRect(0, 0, 160, 128); g.fillStyle = "#6a4a3a"; g.strokeStyle = "#1c1814"; g.lineWidth = 5; g.beginPath(); g.ellipse(80, 76, 44, 30, 0, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.arc(112, 52, 20, 0, 7); g.fill(); g.stroke(); g.fillStyle = "#e8a040"; g.beginPath(); g.moveTo(130, 52); g.lineTo(150, 58); g.lineTo(130, 62); g.fill(); g.fillStyle = "#111"; g.beginPath(); g.arc(116, 48, 4, 0, 7); g.fill(); });
export const shadesTex = () => ctex("C_oculos", 256, 96, (g) => { g.clearRect(0, 0, 256, 96); g.fillStyle = "#0c0c10"; g.strokeStyle = "#0c0c10"; g.lineWidth = 10; rr(g, 16, 22, 100, 58, 20); g.fill(); rr(g, 140, 22, 100, 58, 20); g.fill(); g.beginPath(); g.moveTo(112, 40); g.lineTo(144, 40); g.stroke();
  g.fillStyle = "rgba(120,220,255,0.75)"; g.beginPath(); g.moveTo(34, 34); g.lineTo(62, 34); g.lineTo(40, 66); g.closePath(); g.fill(); g.beginPath(); g.moveTo(158, 34); g.lineTo(186, 34); g.lineTo(164, 66); g.closePath(); g.fill(); });
export const sweatTex = () => ctex("C_suor", 64, 96, (g) => { g.clearRect(0, 0, 64, 96); g.fillStyle = "#9fd4ff"; g.strokeStyle = "#1c1814"; g.lineWidth = 4; g.beginPath(); g.moveTo(32, 6); g.bezierCurveTo(58, 50, 56, 88, 32, 88); g.bezierCurveTo(8, 88, 6, 50, 32, 6); g.fill(); g.stroke(); });
