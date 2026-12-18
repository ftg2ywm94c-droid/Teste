// CÓPIA do personagem antigo (juliane/toon.ts, base do Pix, do pedreiro e da Juliane) só para a calibração C1 (NÃO POSTAR).
// Os episódios antigos não usam este arquivo. Ajustes (pedido do Bruno, 18/12/2026), ativados por o.rick:
// cabeça maior (~45% com o quepe), cara mínima (olho arco/pontinho, boca larga com dente em grade), braço e perna palito
// fino com bolinha preta (sem mão, sem pé), roupa bloco de cor com 3 detalhes, cabeça chapada (sem sombra/brilho de esfera).
// Our own flat 2D cartoon cast (riflemen, officer, townsfolk, kid, parent) + 2D effects, drawn on a canvas.
// Construction v2 (characters.md, our own cast): superellipse heads (pointed crown 1.75 / full jaw 2.3, chin taper,
// seeded side bulge + tilt), bean torsos, single-stroke limbs with ink-dot hands, a thick-thin plum outline weighted
// away from the light, soft painted crescents, deadpan lidded eyes, no blush, no catchlights.
// Design space 600 x 1000 units (soles at y = 975); the canvas transform scales it.
export const INK = "#241726";
export const SKIN = "#ffe2c2";
const WHITE = "#ffffff";
const MOUTH = "#5a1e28";
const TONGUE = "#e86e78";
type C3 = [number, number, number];
const SH_SKIN: C3 = [0.96, 0.86, 0.84]; // measured shadow/lit ratio on skin heads
const SH_CLOTH: C3 = [0.64, 0.66, 0.74]; // torsos: lit side -> far side ~0.65
const SH_FELT: C3 = [0.62, 0.62, 0.7];

export type Build = "adult" | "stout" | "kid" | "rick";
export type Outfit = {
  jacket: string; pants: string; boots: string; hat?: string | null; belt?: string | null; buttons?: string; rifle?: boolean;
  sash?: string; sword?: boolean; moustache?: string; skin?: string; head?: number; cap?: string; hair?: string; dress?: string;
  /** cabelo comprido (atrás da cabeça, até o ombro) */ long?: boolean; /** máscara lisa no rosto (cor) */ mask?: string;
  /** facão na mão (com vermelho escorrendo) */ machete?: boolean;
  build?: Build;
  /** calibração C1: personagem antigo com os ajustes da referência */ rick?: boolean;
  /** vídeo 22 (visual novo): bolsos no peito com aba, gola em V, gravata, cachecol, colete */
  pockets?: boolean; collar?: boolean; tie?: string; scarf?: string; vest?: string;
  /** vídeo 23: avental por cima do vestido (cor); pena no chapéu medieval (cor) */ apron?: string; feather?: string;
};
type P2 = [number, number];

const rad = (d: number) => (d * Math.PI) / 180;
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
export const mul = (c: string, m: C3) => {
  const n = parseInt(c.slice(1), 16);
  const ch = (v: number, k: number) => Math.min(255, Math.round(v * k)).toString(16).padStart(2, "0");
  return `#${ch((n >> 16) & 255, m[0])}${ch((n >> 8) & 255, m[1])}${ch(n & 255, m[2])}`;
};
export const shade = (c: string, k: number) => mul(c, [k, k, k]);
export const mix = (a: string, b: string, t: number) => {
  const A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16);
  const ch = (s: number) => Math.round(((A >> s) & 255) * (1 - t) + ((B >> s) & 255) * t).toString(16).padStart(2, "0");
  return `#${ch(16)}${ch(8)}${ch(0)}`;
};
/** deterministic per-character random in [0, 1) */
const rnd = (seed: number, k: number) => { const x = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const rotPts = (pts: P2[], a: number, cx: number, cy: number): P2[] =>
  pts.map(([x, y]) => [cx + (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), cy + (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a)]);
const rotAbout = (q: P2, a: number, c: P2): P2 => rotPts([q], a, c[0], c[1])[0];
const lerp2 = (a: P2, b: P2, t: number): P2 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
/** smooth curve from a through (near) k to b, as a polyline */
const curve = (a: P2, k: P2, b: P2, n = 10): P2[] => {
  const c: P2 = [2 * k[0] - (a[0] + b[0]) / 2, 2 * k[1] - (a[1] + b[1]) / 2], out: P2[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, s = 1 - t;
    out.push([s * s * a[0] + 2 * s * t * c[0] + t * t * b[0], s * s * a[1] + 2 * s * t * c[1] + t * t * b[1]]);
  }
  return out;
};

export const RIFLEMAN: Outfit = { jacket: "#357650", pants: "#3d4440", boots: INK, hat: "shako", belt: "#f1efe6", buttons: "#d9dde0", rifle: true };
export const OFFICER: Outfit = { ...RIFLEMAN, hat: "shako_tall", buttons: "#e8c45a", sash: "#c0353a", sword: true, moustache: "#4a3020", rifle: false, belt: null, build: "stout" };
export const KID: Outfit = { jacket: "#f08a2c", pants: "#3b5b9a", boots: "#f4f1ea", hat: "cap", cap: "#e2453c", build: "kid" };
export const PARENT: Outfit = { jacket: "#7b5ac9", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#5a3b2a" };
export const SKINS = [SKIN, "#f5c9a0", "#ecd0b6", "#c99067"];

export const soldier = (v = 0, extra: Partial<Outfit> = {}): Outfit => {
  const o: Outfit = { ...RIFLEMAN, skin: SKINS[v % 4] };
  if (v % 4 === 1) o.moustache = "#4a3426";
  if (v % 4 === 3) o.moustache = "#2a201a";
  return { ...o, ...extra };
};

export const townsfolk = (v = 0): Outfit => {
  const coats = ["#3f6fb5", "#8c3b4a", "#5d7a3a", "#b5653f", "#2f5f6a", "#7b5ac9"];
  const o: Outfit = { jacket: coats[v % 6], pants: "#3b3f52", boots: "#4a3426", skin: SKINS[v % 4] };
  return v % 2 ? { ...o, hat: "bonnet", dress: ["#d9a441", "#c25a7a", "#5a8fc2"][v % 3] } : { ...o, hat: "tophat" };
};

export class Pen {
  g: CanvasRenderingContext2D;
  ol = 12;
  /** [angle, cx, cy] rotation about (cx, cy), optional post-translation [.., dx, dy] */
  rot: number[] | null = null;
  constructor(g: CanvasRenderingContext2D) { this.g = g; }
  P(x: number, y: number): P2 {
    if (!this.rot) return [x, y];
    const r = this.rot, a = r[0], cx = r[1], cy = r[2], dx = r.length > 3 ? r[3] : 0, dy = r.length > 4 ? r[4] : 0, c = Math.cos(a), s = Math.sin(a);
    return [cx + (x - cx) * c - (y - cy) * s + dx, cy + (x - cx) * s + (y - cy) * c + dy];
  }
  path(pts: P2[], close: boolean) {
    const g = this.g;
    g.beginPath();
    pts.forEach((p, i) => { const [x, y] = this.P(p[0], p[1]); if (i) g.lineTo(x, y); else g.moveTo(x, y); });
    if (close) g.closePath();
  }
  /** filled shape with an ink outline; fill=null draws the outline only */
  poly(pts: P2[], fill: string | null, ol?: number) {
    const g = this.g, w = ol ?? this.ol;
    this.path(pts, true);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (w) { g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); }
  }
  ell(cx: number, cy: number, rx: number, ry: number, fill: string | null, ol?: number, a0 = 0, a1 = 360, rot = 0) {
    this.poly(ellPts(cx, cy, rx, ry, a0, a1, rot), fill, ol);
  }
  /** thick round-capped limb with an ink rim (effects, rope) */
  line(pts: P2[], fill: string, w: number, ink = true) {
    const g = this.g;
    g.lineCap = "round"; g.lineJoin = "round";
    if (ink) { this.path(pts, false); g.strokeStyle = INK; g.lineWidth = w + 2 * this.ol * 0.9; g.stroke(); }
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
  }
  stroke(pts: P2[], w: number, fill = INK) {
    const g = this.g;
    g.lineCap = "round"; g.lineJoin = "round";
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
  }
  arc(cx: number, cy: number, rx: number, ry: number, a0: number, a1: number, w: number, fill = INK) {
    const pts: P2[] = [];
    for (let i = 0; i <= 24; i++) pts.push([cx + rx * Math.cos(rad(a0 + ((a1 - a0) * i) / 24)), cy + ry * Math.sin(rad(a0 + ((a1 - a0) * i) / 24))]);
    this.stroke(pts, w, fill);
  }
  dot(cx: number, cy: number, r: number, fill = INK) {
    const [x, y] = this.P(cx, cy);
    this.g.beginPath(); this.g.arc(x, y, r, 0, Math.PI * 2); this.g.fillStyle = fill; this.g.fill();
  }
  /** draw with a closed shape as clip */
  clip(pts: P2[], fn: () => void) { const g = this.g; g.save(); this.path(pts, true); g.clip(); fn(); g.restore(); }
  /** flat fill + soft crescent on the side away from the light (light = canvas angle the light comes FROM).
   *  Radial ramp centred `shift` R toward the light: flat out to ~0.6 R on the far side, full shadow by ~0.8 R. */
  shadedFill(pts: P2[], base: string, shadow: string, light: number, R: number, shift = 0.45, r0 = 1.05, r1 = 1.25) {
    const g = this.g, n = pts.length;
    let cx = 0, cy = 0;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; }
    const [gx, gy] = this.P(cx + Math.cos(light) * shift * R, cy + Math.sin(light) * shift * R);
    const gr = g.createRadialGradient(gx, gy, 0, gx, gy, r1 * R);
    gr.addColorStop(0, base); gr.addColorStop(r0 / r1, base); gr.addColorStop(1, shadow);
    this.path(pts, true); g.fillStyle = gr; g.fill();
  }
  /** broad gradient across a shape along the light: lit edge = base, far edge = shadow (torsos, coats) */
  gradFill(pts: P2[], base: string, shadow: string, light: number, flat = 0.22) {
    const g = this.g, dx = Math.cos(light), dy = Math.sin(light), n = pts.length;
    let cx = 0, cy = 0, lo = Infinity, hi = -Infinity;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; const d = x * dx + y * dy; lo = Math.min(lo, d); hi = Math.max(hi, d); }
    const dc = cx * dx + cy * dy;
    const [ax, ay] = this.P(cx + dx * (hi - dc), cy + dy * (hi - dc)), [bx, by] = this.P(cx + dx * (lo - dc), cy + dy * (lo - dc));
    const gr = g.createLinearGradient(ax, ay, bx, by);
    gr.addColorStop(0, base); gr.addColorStop(flat, base); gr.addColorStop(1, shadow);
    this.path(pts, true); g.fillStyle = gr; g.fill();
  }
  /** vídeo 29 (pedido do usuário: "2D com aspectos 3D, profundidade"): volume por cima do preenchimento, dentro do contorno.
   *  Quatro camadas do desenho 3D: sombra própria mais funda no lado longe da luz, luz rebatida (fria) bem na borda escura,
   *  brilho especular suave do lado da luz e um fio de luz de recorte na borda acesa. k = força (0..1). */
  volume(pts: P2[], light: number, R: number, k = 1, spec = 0.22) {
    const g = this.g, n = pts.length, dx = Math.cos(light), dy = Math.sin(light);
    let cx = 0, cy = 0; for (const [x, y] of pts) { cx += x / n; cy += y / n; }
    this.clip(pts, () => {
      const P = (x: number, y: number) => this.P(x, y);
      // sombra própria (multiplica): degradê do centro para a borda de trás
      { const [ax, ay] = P(cx + dx * 0.15 * R, cy + dy * 0.15 * R), [bx, by] = P(cx - dx * 1.05 * R, cy - dy * 1.05 * R);
        const gr = g.createLinearGradient(ax, ay, bx, by); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.55, `rgba(40,36,70,${0.18 * k})`); gr.addColorStop(0.86, `rgba(30,26,60,${0.34 * k})`); gr.addColorStop(1, `rgba(30,26,60,${0.2 * k})`);
        g.globalCompositeOperation = "multiply"; g.fillStyle = gr; g.fillRect(0, 0, g.canvas.width, g.canvas.height); }
      // luz rebatida (tela): um fio frio na borda escura
      { const [ax, ay] = P(cx - dx * 0.78 * R, cy - dy * 0.78 * R), [bx, by] = P(cx - dx * 1.02 * R, cy - dy * 1.02 * R);
        const gr = g.createLinearGradient(ax, ay, bx, by); gr.addColorStop(0, "rgba(120,140,220,0)"); gr.addColorStop(0.7, `rgba(120,140,220,${0.22 * k})`); gr.addColorStop(1, `rgba(120,140,220,${0.1 * k})`);
        g.globalCompositeOperation = "screen"; g.fillStyle = gr; g.fillRect(0, 0, g.canvas.width, g.canvas.height); }
      // brilho especular (tela): mancha macia do lado da luz
      if (spec > 0) { const [hx, hy] = P(cx + dx * 0.42 * R, cy + dy * 0.48 * R), gr = g.createRadialGradient(hx, hy, 0, hx, hy, 0.42 * R);
        gr.addColorStop(0, `rgba(255,250,240,${spec * k})`); gr.addColorStop(1, "rgba(255,250,240,0)");
        g.globalCompositeOperation = "screen"; g.fillStyle = gr; g.fillRect(0, 0, g.canvas.width, g.canvas.height); }
      // recorte (tela): o contorno aceso só do lado da luz
      { const [ax, ay] = P(cx + dx * R, cy + dy * R), [bx, by] = P(cx, cy), gr = g.createLinearGradient(ax, ay, bx, by);
        gr.addColorStop(0, `rgba(255,244,225,${0.42 * k})`); gr.addColorStop(0.45, "rgba(255,244,225,0)");
        g.globalCompositeOperation = "screen"; this.path(pts, true); g.lineWidth = 0.13 * R; g.strokeStyle = gr; g.lineJoin = "round"; g.stroke(); }
      g.globalCompositeOperation = "source-over";
    });
  }
  /** vídeo 29: sombra de contato (oclusão) — uma elipse escura macia, recortada por um contorno (ex.: a cabeça no peito) */
  occlude(clipPts: P2[], cx: number, cy: number, rx: number, ry: number, a = 0.4) {
    const g = this.g;
    this.clip(clipPts, () => { const [x, y] = this.P(cx, cy); g.save(); g.translate(x, y); g.scale(1, ry / rx);
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx); gr.addColorStop(0, `rgba(25,20,45,${a})`); gr.addColorStop(0.6, `rgba(25,20,45,${a * 0.55})`); gr.addColorStop(1, "rgba(25,20,45,0)");
      g.globalCompositeOperation = "multiply"; g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, 7); g.fill(); g.restore(); g.globalCompositeOperation = "source-over"; });
  }
  /** thick-thin ink ring: w(θ) = w0 (1 + k cos(θ − thick)), θ from the contour centroid (canvas angles) */
  inkRing(pts: P2[], w0: number, thick: number, k = 0.45, col = INK) {
    const n = pts.length;
    let cx = 0, cy = 0;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; }
    const out: P2[] = [], inn: P2[] = [];
    pts.forEach((q, i) => {
      const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
      let nx = b[1] - a[1], ny = a[0] - b[0]; // outward normal for clockwise-on-screen contours
      const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const h = 0.5 * w0 * (1 + k * Math.cos(Math.atan2(q[1] - cy, q[0] - cx) - thick));
      out.push([q[0] + nx * h, q[1] + ny * h]); inn.push([q[0] - nx * h, q[1] - ny * h]);
    });
    const g = this.g;
    const trace = (r: P2[]) => { r.forEach(([x0, y0], i) => { const [x, y] = this.P(x0, y0); if (i) g.lineTo(x, y); else g.moveTo(x, y); }); g.closePath(); };
    g.beginPath(); trace(out); trace(inn.reverse());
    g.fillStyle = col; g.fill("evenodd");
  }
  /** flat strap with a thin ink rim (cross belts, sash, rifle, handles) */
  band(pts: P2[], fill: string, w: number, rim: number, cap: CanvasLineCap = "butt") {
    const g = this.g; g.lineCap = cap; g.lineJoin = "round";
    this.path(pts, false); g.strokeStyle = INK; g.lineWidth = w + 2 * rim; g.stroke();
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
    g.lineCap = "round";
  }
}

const ellPts = (cx: number, cy: number, rx: number, ry: number, a0 = 0, a1 = 360, rot = 0, n = 48): P2[] => {
  const r = rad(rot), pts: P2[] = [];
  for (let i = 0; i <= n; i++) {
    const a = rad(a0 + ((a1 - a0) * i) / n), x = rx * Math.cos(a), y = ry * Math.sin(a);
    pts.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]);
  }
  return pts;
};

const rrect = (x0: number, y0: number, x1: number, y1: number, r: number, n = 8): P2[] => {
  const pts: P2[] = [];
  for (const [cx, cy, a] of [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]])
    for (let i = 0; i <= n; i++) pts.push([cx + r * Math.cos(rad(a + (90 * i) / n)), cy + r * Math.sin(rad(a + (90 * i) / n))]);
  return pts;
};

/** tapered stroke, thick end at a: brows, moustache halves */
const taper = (p: Pen, a: P2, b: P2, wa: number, wb: number, col = INK) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l;
  p.poly([[a[0] + nx * wa / 2, a[1] + ny * wa / 2], [b[0] + nx * wb / 2, b[1] + ny * wb / 2],
    [b[0] - nx * wb / 2, b[1] - ny * wb / 2], [a[0] - nx * wa / 2, a[1] - ny * wa / 2]], col, 0);
  p.dot(a[0], a[1], wa / 2, col); p.dot(b[0], b[1], wb / 2, col);
};

// ---------------- contours ----------------
export type Blob = { a: number; b: number; nTop: number; nBot: number; egg: number; asym: number; rot: number; noise: number; seed: number };

/** superellipse "bean": separate crown / jaw exponents, egg taper (neg = narrower chin), one-side bulge, soft noise.
 *  Points run right -> down -> left -> up (clockwise on screen). */
export const blobPts = (cx: number, cy: number, B: Blob, n = 72): P2[] => {
  const ph = [rnd(B.seed, 11), rnd(B.seed, 12), rnd(B.seed, 13)].map((v) => v * Math.PI * 2);
  const pts: P2[] = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), e = 2 / (s < 0 ? B.nTop : B.nBot);
    let X = Math.sign(c) * Math.abs(c) ** e;
    const Y = Math.sign(s) * Math.abs(s) ** e;
    X *= (1 + B.egg * Y) * (1 + B.asym * Math.sign(X));
    const r = 1 + B.noise * (Math.cos(2 * t + ph[0]) + 0.7 * Math.cos(3 * t + ph[1]) + 0.5 * Math.cos(4 * t + ph[2]));
    const x = B.a * X * r, y = B.b * Y * r;
    pts.push([cx + x * Math.cos(B.rot) - y * Math.sin(B.rot), cy + x * Math.sin(B.rot) + y * Math.cos(B.rot)]);
  }
  return pts;
};

/** measured head: H/W 0.94, slightly pointed crown (1.75), fuller jaw (2.3), chin taper -0.12, 8 % bulge to the facing side */
/** vídeo 22: cabeça redonda de verdade (círculo limpo, sem "batata"), como no visual de referência */
export const headBlob = (seed: number, a = 118, facing = 0): Blob => ({
  a, b: a * 0.97, nTop: 2.0, nBot: 2.05, egg: -0.02,
  asym: 0.015 * (facing || (rnd(seed, 6) < 0.5 ? -1 : 1)),
  rot: rad(3 * (rnd(seed, 7) - 0.5)), noise: 0, seed,
});

/** thickest outline direction: away from the light, pulled toward the ground (64 deg measured for upper-left light) */
export const thickAngle = (light: number) => Math.atan2(-Math.sin(light) + 0.8, -Math.cos(light));
const DEF_LIGHT = rad(-120);
/** vídeo 29: volume nos personagens (sombra própria, luz rebatida, brilho, recorte e oclusão) */
export const VOLUME = true;

// ---------------- faces ----------------
export type Expr = "neutral" | "stern" | "grin" | "laugh" | "whistle" | "nervous" | "shock" | "relief" | "relief_open" | "dazed"
  | "pained" | "smile" | "smile_closed" | "lick" | "rick_feliz" | "rick_neutro" | "rick_surpreso" | "rick_medo" | "rick_raiva"
  /** vídeo 35: um olho inchado (fechado e arroxeado) com o outro normal */ | "inchado" | "inchado_grito" | "inchado_alivio" | "inchado_firme";
type EyeK = "dot" | "small" | "lid" | "slit" | "happy" | "dash" | "squeeze" | "shock" | "shockHalf" | "spiral" | "swollen";
type MouthK = "dash" | "frown" | "smirk" | "smile" | "smileWide" | "grin" | "laugh" | "o" | "O" | "wave" | "teeth" | "lick" | "teethWide" | "line";
/** eyes [back, front], brows [inner, outer] offsets in u (+ = down), mouth kind */
const FACE: Record<Expr, { eye: [EyeK, EyeK]; brow: [number, number]; mouth: MouthK }> = {
  neutral: { eye: ["lid", "lid"], brow: [0, -1], mouth: "dash" },
  stern: { eye: ["lid", "lid"], brow: [3, -2], mouth: "frown" },
  grin: { eye: ["happy", "happy"], brow: [-3, -3], mouth: "grin" },
  laugh: { eye: ["squeeze", "squeeze"], brow: [-4, -4], mouth: "laugh" },
  whistle: { eye: ["dash", "dash"], brow: [-2, -4], mouth: "o" },
  nervous: { eye: ["small", "small"], brow: [-3, 2], mouth: "wave" },
  shock: { eye: ["shock", "shock"], brow: [-7, -6], mouth: "O" },
  relief: { eye: ["happy", "happy"], brow: [-2, 1], mouth: "smileWide" },
  relief_open: { eye: ["happy", "happy"], brow: [-2, 1], mouth: "grin" },
  dazed: { eye: ["spiral", "spiral"], brow: [-3, 2], mouth: "wave" },
  pained: { eye: ["squeeze", "lid"], brow: [-3, 2], mouth: "teeth" },
  smile: { eye: ["dot", "dot"], brow: [0, -1], mouth: "smirk" },
  smile_closed: { eye: ["happy", "happy"], brow: [0, -1], mouth: "smile" },
  lick: { eye: ["dot", "dot"], brow: [0, -1], mouth: "lick" },
  inchado: { eye: ["swollen", "small"], brow: [-3, 2], mouth: "frown" },
  inchado_grito: { eye: ["swollen", "shock"], brow: [-6, -4], mouth: "O" },
  inchado_alivio: { eye: ["swollen", "happy"], brow: [-2, 1], mouth: "smileWide" },
  inchado_firme: { eye: ["swollen", "lid"], brow: [2, -2], mouth: "dash" },
  rick_feliz: { eye: ["lid", "lid"], brow: [-2, -5], mouth: "teethWide" },
  rick_neutro: { eye: ["lid", "lid"], brow: [0, -1], mouth: "dash" },
  rick_surpreso: { eye: ["shock", "shock"], brow: [-7, -6], mouth: "O" },
  rick_medo: { eye: ["shock", "shock"], brow: [-3, 3], mouth: "wave" },
  rick_raiva: { eye: ["lid", "lid"], brow: [5, -2], mouth: "frown" },
};
const halfLid = (k: EyeK): EyeK => (k === "dot" || k === "small" ? "lid" : k === "lid" ? "slit" : k === "shock" ? "shockHalf" : k);
const eyeKind = (k: EyeK, lid: number): EyeK =>
  k === "swollen" ? k : lid >= 1 && k !== "happy" && k !== "squeeze" && k !== "spiral" ? "dash" : lid > 0 ? halfLid(k) : k;
const lidOf = (b: boolean | number | undefined) => (b === true ? 1 : Number(b) || 0);

/** vídeo 22: pálpebra por expressão: [quanto cobre de cima 0..1, inclinação (+ = bravo, canto de dentro mais baixo)] */
const LIDS: Partial<Record<Expr, [number, number]>> = { rick_feliz: [0.5, 0], rick_neutro: [0.45, 0], rick_raiva: [0.5, 0.35], neutral: [0.34, 0], stern: [0.5, 0.55], whistle: [0.58, -0.1], nervous: [0.08, -0.45],
  smile: [0.3, -0.1], lick: [0.3, 0], pained: [0.45, -0.3] };
let EXPR_NOW: Expr = "neutral";
const eyeBall = (p: Pen, x: number, ey: number, u: number, side: number, look: number, skin: string, lid: number, small: boolean) => {
  const RK = EXPR_NOW.startsWith("rick_"), rx = (RK ? 6 : 8.2) * u, ry = (RK ? 6.2 : 9.8) * u, [k0, sl] = LIDS[EXPR_NOW] ?? [0.3, 0], k = Math.min(1, k0 + lid * (1 - k0));
  if (k >= 0.97) { p.stroke([[x - rx, ey + 2 * u], [x + rx, ey + 2 * u]], 3.8 * u); return; }
  const ball: P2[] = []; for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2; ball.push([x + rx * Math.cos(a), ey + ry * Math.sin(a)]); }
  p.poly(ball, WHITE, 0);
  const px = x + look * 3.6 * u + side * 0.6 * u, py = ey + (RK ? 1.5 : 2) * u, pr = (small ? 2.6 : RK ? 3.6 : 4.2) * u;
  p.clip(ball, () => {
    p.dot(px, py, pr, INK); p.dot(px - 1.4 * u, py - 1.6 * u, 1.1 * u, WHITE);
    const yl = ey - ry + 2 * ry * k, dIn = -side * sl * 4.5 * u;   // a linha da pálpebra (canto de dentro sobe/desce)
    const lidP: P2[] = [[x - rx - 2 * u, ey - ry - 2 * u], [x + rx + 2 * u, ey - ry - 2 * u], [x + rx + 2 * u, yl - dIn], [x - rx - 2 * u, yl + dIn]];
    if (k > 0.02) { p.poly(lidP, skin, 0); p.stroke([[x - rx - 2 * u, yl + dIn], [x + rx + 2 * u, yl - dIn]], RK ? 3.4 * u : 2.8 * u); }
  });
  p.poly(ball, null, RK ? 1.4 * u : 2.6 * u);
};
const eye = (p: Pen, kind: EyeK, x: number, ey: number, u: number, side: number, look: number, skin: string, lid = 0) => {
  const lx = x + look * 3 * u, lw = 3.8 * u;
  if (EXPR_NOW.startsWith("rick_") && kind === "dot") { p.ell(x, ey, 3.6 * u, 4.6 * u, INK, 0); return; }
  if (kind === "dot" || kind === "small" || kind === "lid" || kind === "slit") { eyeBall(p, x, ey, u, side, look, skin, kind === "slit" ? Math.max(lid, 0.5) : lid, kind === "small"); return; }
  switch (kind) {
    case "dot": p.ell(lx, ey, 3.8 * u, 5.5 * u, INK, 0); break;
    case "small": p.ell(lx, ey, 3 * u, 4.4 * u, INK, 0); break;
    case "lid": p.ell(lx, ey - u, 7 * u, 6 * u, INK, 0, 0, 180); p.stroke([[x - 9 * u, ey - u], [x + 9 * u, ey - u]], lw); break;
    case "slit": p.ell(lx, ey, 7 * u, 2.6 * u, INK, 0, 0, 180); p.stroke([[x - 9 * u, ey], [x + 9 * u, ey]], lw); break;
    case "happy": p.arc(x, ey + 3 * u, 8 * u, 6 * u, 200, 340, lw); break;
    case "dash": p.stroke([[x - 8.5 * u, ey], [x + 8.5 * u, ey]], lw); break;
    case "swollen": p.ell(x, ey + 0.5 * u, 12 * u, 9.5 * u, "#b9708e", 2.4 * u); p.ell(x - 2.5 * u, ey - 3 * u, 4 * u, 2.2 * u, "#d898b0", 0); p.stroke([[x - 8 * u, ey + 1.5 * u], [x + 8 * u, ey + 2.5 * u]], lw); break;
    case "squeeze": p.stroke([[x + 6 * u * side, ey - 5 * u], [x - 6 * u * side, ey], [x + 6 * u * side, ey + 5 * u]], lw); break;
    case "shock": case "shockHalf":
      p.ell(x, ey, 11 * u, 11 * u, WHITE, 2.6 * u); p.dot(lx - side * 1.5 * u, ey + 1.5 * u, 3 * u);
      if (kind === "shockHalf") { p.ell(x, ey, 11 * u, 11 * u, skin, 0, 180, 360); p.stroke([[x - 11 * u, ey], [x + 11 * u, ey]], 2.6 * u); }
      break;
    default: {
      const s: P2[] = [];
      for (let t = 1; t < 15; t++) s.push([x + Math.cos(t * 0.9) * t * 0.55 * u, ey + Math.sin(t * 0.9) * t * 0.55 * u]);
      p.stroke(s, 2.4 * u);
    }
  }
};

/** open "D" mouth with a white teeth band (+ tongue) */
const dmouth = (p: Pen, mx: number, y: number, rx: number, ry: number, u: number, tongue = false) => {
  p.ell(mx, y, rx, ry, MOUTH, 0, 0, 180);
  p.clip([[mx - rx, y], [mx + rx, y], [mx + rx, y + 3 * u], [mx - rx, y + 3 * u]], () => p.ell(mx, y, rx, ry, WHITE, 0, 0, 180));
  if (tongue) p.ell(mx + 2 * u, y + 0.62 * ry, 0.4 * rx, 0.28 * ry, TONGUE, 0);
  p.ell(mx, y, rx, ry, null, 3 * u, 0, 180);
};

const mouth = (p: Pen, kind: MouthK, mx: number, my: number, u: number, k = 1) => {
  const mw = 4 * u;
  switch (kind) {
    case "dash": p.stroke([[mx - 5.5 * u * k, my], [mx + 5.5 * u * k, my - 0.8 * u]], mw); break;
    case "frown": p.arc(mx, my + 3 * u, 6.5 * u * k, 3.5 * u, 200, 340, mw); break;
    case "smirk": p.arc(mx + u, my - 3 * u, 7 * u * k, 4 * u, 10, 150, mw); break;
    case "smile": p.arc(mx, my - 3 * u, 8 * u * k, 4.5 * u, 20, 160, mw); break;
    case "smileWide": p.arc(mx, my - 4 * u, 11 * u * k, 6 * u, 15, 165, mw); break;
    case "grin": dmouth(p, mx, my - u, 12 * u * k, 8 * u, u); break;
    case "laugh": dmouth(p, mx, my, 16 * u * k, 11 * u, u, true); break;
    case "o": p.ell(mx + 4 * u, my, 3.5 * u, 4 * u, MOUTH, 2.8 * u); break;
    case "O": p.ell(mx, my + 2 * u, 9 * u * k, 11 * u, MOUTH, 3.2 * u); break;
    case "wave": { const s: P2[] = []; for (let i = 0; i <= 12; i++) s.push([mx - 9 * u * k + i * 1.5 * u * k, my + 1.5 * u * Math.sin(i * 1.3)]); p.stroke(s, 3 * u); break; }
    case "teeth":
      p.poly([[mx - 12 * u * k, my - 4 * u], [mx + 12 * u * k, my - 4 * u], [mx + 11 * u * k, my + 4 * u], [mx - 11 * u * k, my + 4 * u]], WHITE, 3 * u);
      for (const j of [-1, 0, 1]) p.stroke([[mx + j * 6 * u * k, my - 4 * u], [mx + j * 6 * u * k, my + 4 * u]], 1.5 * u);
      break;
    case "teethWide": {   // C1: boca larga (metade da cara) com dente em grade
      const rx = 16.5 * u * k, top = my - 3 * u, d: P2[] = [];
      for (let i = 0; i <= 16; i++) { const t = i / 16, x = mx - rx + 2 * rx * t; d.push([x, top - 5 * u * (2 * t - 1) ** 2 + 2 * u]); }   // borda de cima curva (cantos sobem)
      for (let i = 16; i >= 0; i--) { const t = i / 16, x = mx - rx + 2 * rx * t; d.push([x, top + 7.5 * u * Math.sin(Math.PI * t) - 5 * u * (2 * t - 1) ** 2 + 2 * u]); }
      p.poly(d, WHITE, 0);
      p.clip(d, () => { p.stroke([[mx - rx, top + 5.5 * u], [mx + rx, top + 5.5 * u]], 1.5 * u);
        for (let j = -3; j <= 3; j++) p.stroke([[mx + j * rx / 3.6, top], [mx + j * rx / 3.6, top + 14 * u]], 1.5 * u); });
      p.poly(d, null, 3 * u); break;
    }
    case "line": p.stroke([[mx - 11 * u * k, my + u], [mx + 11 * u * k, my + u]], mw); break;
    case "lick": p.arc(mx, my - 3 * u, 8 * u * k, 4.5 * u, 20, 160, mw); p.ell(mx + 6 * u * k, my + 3 * u, 3.6 * u, 4.6 * u, TONGUE, 2.4 * u); break;
  }
};

/** face v2 (front / 3-4). u = 1 % of the head path width W. Eyes 26u apart on the centre line, brows 20u up, mouth 20u
 *  down, everything slid toward the facing side. No blush, no catchlights. */
const faceFront = (p: Pen, cx: number, cy: number, W: number, expr: Expr, facing: number, look: number, lid: number, brim: boolean,
  skin: string, moustache?: string, stout = false, talk = 0, mask?: string) => {
  const u = W / 100, F = FACE[expr], fx = cx + 7 * u * facing;
  if (mask) { // máscara lisa genérica: oval clara, dois furos escuros, risco no lugar da boca
    const mx0 = cx + 4 * u * facing;
    p.ell(mx0, cy + 4 * u, 34 * u, 40 * u, mask, 3.5 * u);
    for (const sd of [-1, 1]) p.ell(mx0 + sd * 13 * u, cy - 4 * u, 6 * u, 3.6 * u, "#141018", 1.5 * u);
    p.stroke([[mx0 - 7 * u, cy + 22 * u], [mx0 + 7 * u, cy + 22 * u]], 2.4 * u);
    return;
  }
  const ex = (F.eye[0] === "shock" ? 12 : expr.startsWith("rick_") ? 10.5 : 13) * u, ey = cy;
  for (const side of [-1, 1]) {
    const x = fx + side * ex;
    const k0 = F.eye[(facing ? side === facing : side > 0) ? 1 : 0], ball = k0 === "dot" || k0 === "small" || k0 === "lid";
    const kind = ball ? k0 : eyeKind(k0, lid);
    EXPR_NOW = expr; eye(p, kind, x, ey, u, side, look, skin, ball ? lid : 0);
    const [dI, dO] = F.brow, by = ey - (brim ? 11.5 : 13.5) * u;   // abaixo da aba e da linha do cabelo
    if (kind === "shock" || kind === "shockHalf") p.arc(x, by - (brim ? 1 : 6) * u, 9 * u, 3 * u, 200, 340, 4 * u);
    else if (expr.startsWith("rick_")) { const bl = 6.5 * u, bx = x + side * 1.5 * u;   // C1: tracinho curto e grosso, separado, levemente arqueado
      p.stroke(curve([bx - side * bl, by + dI * 0.9 * u], [bx, by - 1.8 * u + (dI + dO) * 0.45 * u], [bx + side * bl, by + dO * 0.9 * u], 8), 3.6 * u); }
    else taper(p, [x - side * 9 * u, by + dI * 0.9 * u], [x + side * 9 * u, by + dO * 0.9 * u], 5.6 * u, 2.8 * u);
  }
  const mx = cx + 8 * u * facing, my = cy + 20 * u;
  if (talk > 0.05) p.ell(mx, my + 1.5 * u, (6.5 + 2.5 * talk) * u, (1.8 + 7.5 * talk) * u, MOUTH, 3 * u);
  else mouth(p, F.mouth, mx, my, u);
  if (moustache) for (const s of [-1, 1])
    taper(p, [mx + s * 1.5 * u, cy + 12.5 * u], [mx + s * (stout ? 19 : 15) * u, cy + (stout ? 10.5 : 15) * u], stout ? 5.5 * u : 4.5 * u, 1.6 * u, moustache);
  if (expr === "nervous" || expr === "rick_medo") p.ell(cx + 40 * u * (facing || 1), cy - 22 * u, 3 * u, 5 * u, "#9fd4ff", 2 * u);
};

/** profile face (facing screen-right): one eye, brow, nose tick, mouth near the front edge; no skin bump nose, no ear */
const faceSide = (p: Pen, hx: number, hy: number, W: number, expr: Expr, lid: number, brim: boolean, skin: string, moustache?: string, stout = false, mask?: string) => {
  const u = W / 100, F = FACE[expr], ex = hx + 27 * u, ey = hy;
  if (mask) { // máscara lisa de perfil
    p.ell(hx + 22 * u, hy + 4 * u, 22 * u, 40 * u, mask, 3.5 * u);
    p.ell(hx + 30 * u, hy - 4 * u, 4.5 * u, 3.4 * u, "#141018", 1.5 * u);
    p.stroke([[hx + 30 * u, hy + 22 * u], [hx + 40 * u, hy + 22 * u]], 2.4 * u);
    return;
  }
  const kind = eyeKind(F.eye[1], lid);
  eye(p, kind, ex, ey, u, 1, 0.6, skin);
  const by = ey - (brim ? 17 : 20) * u, [dI, dO] = F.brow;
  if (kind === "shock" || kind === "shockHalf") p.arc(ex, by - 6 * u, 9 * u, 3 * u, 200, 340, 4 * u);
  else taper(p, [ex + 8 * u, by + dI * u], [ex - 7 * u, by - u + dO * u], 5 * u, 2.5 * u);
  p.stroke([[hx + 44 * u, hy + 4 * u], [hx + 47.5 * u, hy + 9 * u], [hx + 43 * u, hy + 10 * u]], 3 * u);
  mouth(p, F.mouth, hx + 33 * u, hy + 21 * u, u, 0.62);
  if (moustache) taper(p, [hx + 41 * u, hy + 13.5 * u], [hx + 25 * u, hy + (stout ? 11.5 : 16) * u], stout ? 5.5 * u : 4.5 * u, 1.6 * u, moustache);
  if (expr === "nervous") p.ell(hx - 30 * u, hy - 24 * u, 3 * u, 5 * u, "#9fd4ff", 2 * u);
};

// ---------------- hats ----------------
const BONNET = "#e9cf8f", BONNET_BRIM = "#d6b46a";
/** parts of a hat that sit behind the head (bonnet) */
const curvePts = (q: P2[]): P2[] => {   // C1: contorno suave passando pelos pontos (Chaikin, 3 passadas)
  let a = q;
  for (let k = 0; k < 3; k++) { const b: P2[] = []; for (let i = 0; i < a.length; i++) { const p0 = a[i], p1 = a[(i + 1) % a.length];
    b.push([0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]], [0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]]); } a = b; }
  return a;
};
const hatBehind = (p: Pen, o: Outfit, H: Blob, cx: number, hc: number, light: number, thick: number, ow: number, side: boolean) => {
  if (o.hat === "quepe") for (const sd of [-1, 1]) {   // C1: cabelo escuro aparecendo dos lados, do quepe até a metade da cabeça
    const x0 = cx + sd * 0.86 * H.a, y0 = hc - 0.62 * H.b;
    p.poly(curvePts([[x0 - sd * 0.1 * H.a, y0 - 0.1 * H.b], [x0 + sd * 0.22 * H.a, y0 + 0.05 * H.b], [x0 + sd * 0.2 * H.a, y0 + 0.55 * H.b], [x0 + sd * 0.08 * H.a, y0 + 0.78 * H.b], [x0 - sd * 0.05 * H.a, y0 + 0.3 * H.b]]), "#2b2224", 0);
  }
  if (o.long && o.hair) { // cabelo comprido: uma massa arredondada atrás da cabeça descendo até os ombros
    const a = H.a * 1.1, top = hc - H.b * 1.02, bot = hc + H.b * 1.32, sx = cx - (side ? 10 * (H.a / 50) : 0);
    const pts: P2[] = [];
    for (let i = 0; i <= 16; i++) { const th = Math.PI + (i / 16) * Math.PI; pts.push([sx + a * Math.cos(th), hc + (hc - top) * Math.sin(th)]); }
    pts.push([sx + a * 1.02, bot - 6 * (H.a / 50)]);
    for (let i = 0; i <= 6; i++) pts.push([sx + a * (1 - (2 * i) / 6) * 1.02, bot + ((i % 2) ? 5 : 0) * (H.a / 50)]);
    pts.push([sx - a * 1.02, bot - 6 * (H.a / 50)]);
    p.shadedFill(pts, o.hair, mul(o.hair, SH_FELT), light, a, 0.35);
    p.inkRing(pts, ow * 0.85, thick);
  }
  if (o.hat !== "bonnet") return;
  const bb = blobPts(cx - (side ? 12 : 0) * (H.a / 50), hc - 0.07 * 2 * H.b, { ...H, a: H.a * 1.17, b: H.b * 1.13, asym: 0, egg: 0.04, seed: H.seed + 3 });
  p.shadedFill(bb, BONNET, mul(BONNET, SH_CLOTH), light, H.a * 1.17);
  p.inkRing(bb, ow * 0.85, thick);
};

const hatOn = (p: Pen, o: Outfit, hp: P2[], H: Blob, cx: number, hc: number, light: number, seed: number, facing: number, side: boolean) => {
  const W = 2 * H.a, HH = 2 * H.b, u = W / 100, crown = hc - H.b, ow = 0.85 * 6.2 * u;
  const a = H.rot + rad(4 * (rnd(seed, 20) - 0.5)); // tilt with the head, +-2 deg extra
  const R = (pts: P2[]) => rotPts(pts, a, cx, hc);
  const sag = (yb: number, wb: number): P2[] => {
    const base: P2[] = [];
    for (let i = 0; i <= 12; i++) { const t = i / 12; base.push([cx + wb * (2 * t - 1), yb + 3 * u * (1 - (2 * t - 1) ** 2)]); }
    return base;
  };
  if (o.hat === "shako" || o.hat === "shako_tall") {
    const tall = o.hat === "shako_tall", yb = crown + 0.25 * HH, ht = (tall ? 0.66 : 0.56) * HH, wb = 46 * u, wt = 52 * u;
    const body = R([...sag(yb, wb).reverse(), [cx - wt, yb - ht], [cx + wt, yb - ht]]);
    p.shadedFill(body, "#3a3d47", "#24262d", light, wt, 0.4);
    if (tall) p.clip(body, () => p.band(R([[cx - wt - 5 * u, yb - ht + 0.07 * HH], [cx + wt + 5 * u, yb - ht + 0.07 * HH]]), "#e8c45a", 0.06 * HH, 1.5 * u));
    p.poly(body, null, ow);
    const deg = (a * 180) / Math.PI;
    if (side) {
      p.poly(R([[cx + 36 * u, yb - 1 * u], [cx + 60 * u, yb + 8 * u], [cx + 34 * u, yb + 6 * u]]), "#16171b", 2.5 * u);
      const [tx, ty] = R([[cx + 24 * u, yb - ht - 6 * u]])[0];
      p.ell(tx, ty, 7 * u, 7 * u, "#2b7a4b", 2.5 * u);
    } else {
      const [px, py] = R([[cx + 3 * u * facing, yb + 3 * u]])[0];
      p.ell(px, py, 34 * u, 0.045 * HH, "#16171b", 2.5 * u, 0, 180, deg); // peak
      const [bx, by] = R([[cx, yb - 0.45 * ht]])[0];
      p.ell(bx, by, 7 * u, 6 * u, tall ? "#e8c45a" : "#c9ccd2", 2 * u, 0, 360, deg); // badge plate
      p.arc(bx, by, 3.5 * u, 2.8 * u, 200, 500, 1.6 * u);
      const [tx, ty] = R([[cx, yb - ht - 6 * u]])[0];
      p.ell(tx, ty, 7 * u, 7 * u, "#2b7a4b", 2.5 * u); // green tuft
    }
  } else if (o.hat === "quepe") {   // C1: quepe com altura: topo branco largo com sombra embaixo, faixa preta grossa, filete e distintivo dourados
    const deg = (a * 180) / Math.PI, yb = crown + 0.2 * HH, bh = 0.11 * HH, wb = 0.88 * H.a;
    const [tx, ty] = R([[cx, yb - bh - 0.07 * HH]])[0];
    const topo = R([[cx - 0.9 * H.a, yb - bh + 0.01 * HH], [cx - 1.06 * H.a, yb - bh - 0.1 * HH], [cx - 0.7 * H.a, yb - bh - 0.2 * HH], [cx + 0.7 * H.a, yb - bh - 0.21 * HH],
      [cx + 1.06 * H.a, yb - bh - 0.11 * HH], [cx + 0.9 * H.a, yb - bh + 0.01 * HH]]);
    p.poly(curvePts(topo), "#f7f7f5", ow * 0.9);
    p.clip(curvePts(topo), () => { p.ell(tx, ty + 0.085 * HH, 1.1 * H.a, 0.07 * HH, "#cfd4dd", 0, 0, 360, deg); p.ell(tx - 0.2 * H.a, ty - 0.08 * HH, 0.6 * H.a, 0.04 * HH, "#ffffff", 0, 0, 360, deg); });
    p.poly(curvePts(topo), null, ow * 0.9);
    const band = R([[cx - wb, yb - bh], [cx + wb, yb - bh], [cx + wb * 0.97, yb], [cx - wb * 0.97, yb]]);
    p.poly(band, "#18181c", ow * 0.8);
    p.stroke(R([[cx - wb + 2 * u, yb - 0.58 * bh], [cx + wb - 2 * u, yb - 0.58 * bh]]), 1.4 * u, "#e8b828");
    const [bx, by] = R([[cx, yb - 0.5 * bh]])[0];
    p.poly([[bx, by - 6.5 * u], [bx + 5.5 * u, by - 3 * u], [bx + 4.5 * u, by + 4 * u], [bx, by + 6.5 * u], [bx - 4.5 * u, by + 4 * u], [bx - 5.5 * u, by - 3 * u]], "#e8b828", 1.6 * u);
  } else if (o.hat === "cap" || o.hat === "hair") {
    const cut = crown + (o.hat === "cap" ? 0.3 : 0.33) * HH;
    const keep = (x: number, y: number) => y < cut || (side && o.hat === "hair" && x < cx - 6 * u && y < hc + 0.42 * H.b);
    // start the arc at the first kept point after a dropped one, so the kept run is contiguous and the cut closes it
    const n = hp.length, startIdx = Math.max(0, hp.findIndex(([x, y], i) => keep(x, y) && !keep(hp[(i + n - 1) % n][0], hp[(i + n - 1) % n][1])));
    const arc = [...hp.slice(startIdx), ...hp.slice(0, startIdx)].filter(([x, y]) => keep(x, y))
      .map(([x, y]) => [cx + (x - cx) * 1.03, hc + (y - hc) * 1.03] as P2);
    if (arc.length < 3) return;
    if (o.hat === "hair") { // scalloped lower edge
      const [x0, y0] = arc[arc.length - 1], [x1, y1] = arc[0];
      for (let i = 1; i < 6; i++) arc.push([x0 + ((x1 - x0) * i) / 6, y0 + ((y1 - y0) * i) / 6 + (i % 2 ? 4 * u : 0)]);
    }
    const col = o.hat === "cap" ? o.cap! : o.hair!;
    p.shadedFill(arc, col, mul(col, SH_FELT), light, H.a, 0.35);
    if (VOLUME) p.volume(arc, light, H.a, 0.9, o.hat === "hair" ? 0.3 : 0.18);
    p.poly(arc, null, ow);
    if (o.hat === "hair") {
      const s = side ? -1 : facing || 1;
      p.stroke([[cx + s * 10 * u, cut - 30 * u], [cx + s * 2 * u, cut - 12 * u]], 1.2 * u);
    }
    if (o.hat === "cap") {
      const deg = (a * 180) / Math.PI;
      if (side) p.poly(R([[cx + 40 * u, cut - 2 * u], [cx + 74 * u, cut + 4 * u], [cx + 40 * u, cut + 6 * u]]), shade(col, 0.8), ow);
      else {
        const s = facing || (rnd(seed, 21) < 0.5 ? -1 : 1), [px, py] = R([[cx + s * 4 * u, cut + 1.5 * u]])[0];
        p.ell(px, py, 34 * u, 0.1 * HH, shade(col, 0.85), 0.5 * ow, 0, 180, deg);
      }
    }
  } else if (o.hat === "helmet") {   // vídeo 22: capacete M1 (1944): cúpula verde-oliva um pouco maior que a cabeça, aba fina e jugular
    const cut = crown + 0.31 * HH, col = o.cap ?? "#5f6b3c";
    const n = hp.length, keep = (x: number, y: number) => y < cut;
    const startIdx = Math.max(0, hp.findIndex(([x, y], i) => keep(x, y) && !keep(hp[(i + n - 1) % n][0], hp[(i + n - 1) % n][1])));
    const arc = [...hp.slice(startIdx), ...hp.slice(0, startIdx)].filter(([x, y]) => keep(x, y))
      .map(([x, y]) => [cx + (x - cx) * 1.12, hc + (y - hc) * 1.1 - 2 * u] as P2);
    if (arc.length < 3) return;
    p.shadedFill(arc, col, mul(col, SH_FELT), light, H.a, 0.35);
    p.clip(arc, () => { const net = mul(col, [0.68, 0.7, 0.62]);   // a rede de camuflagem por cima da cúpula
      for (let k = -6; k <= 6; k++) { p.stroke([[cx + k * 11 * u - 30 * u, crown - 10 * u], [cx + k * 11 * u + 30 * u, cut + 4 * u]], 1.3 * u, net); p.stroke([[cx + k * 11 * u + 30 * u, crown - 10 * u], [cx + k * 11 * u - 30 * u, cut + 4 * u]], 1.3 * u, net); } });
    p.poly(arc, null, ow);
    const deg = (a * 180) / Math.PI, [rx, ry] = R([[cx + (side ? 6 * u : 0), cut + 0.5 * u]])[0];
    p.ell(rx, ry, 0.56 * W, 0.05 * HH, shade(col, 0.85), 0.5 * ow, 0, 360, deg);          // a aba
    const [hx, hy] = R([[cx - (side ? 4 * u : 14 * u), crown + 0.12 * HH]])[0];
    p.ell(hx, hy, 9 * u, 4 * u, "rgba(255,255,240,0.28)", 0, 0, 360, deg - 20);       // brilho na cúpula
    if (!side) for (const sx of [-1, 1]) p.stroke(R([[cx + sx * 0.46 * W, cut + 2 * u], [cx + sx * 0.36 * W, hc + 0.62 * H.b]]), 1.6 * u, "#3b3324");
    else p.stroke(R([[cx + 2 * u, cut + 2 * u], [cx + 8 * u, hc + 0.6 * H.b]]), 1.6 * u, "#3b3324");
  } else if (o.hat === "hardhat") {  // vídeo 34: capacete de obra (cúpula lisa e brilhante, friso no meio, aba curta na frente)
    const cut = crown + 0.32 * HH, col = o.cap ?? "#f2c230", deg = (a * 180) / Math.PI;
    const n = hp.length, keep = (x: number, y: number) => y < cut;
    const startIdx = Math.max(0, hp.findIndex(([x, y], i) => keep(x, y) && !keep(hp[(i + n - 1) % n][0], hp[(i + n - 1) % n][1])));
    const arc = [...hp.slice(startIdx), ...hp.slice(0, startIdx)].filter(([x, y]) => keep(x, y))
      .map(([x, y]) => [cx + (x - cx) * 1.1, hc + (y - hc) * 1.12 - 3 * u] as P2);
    if (arc.length < 3) return;
    p.shadedFill(arc, col, mul(col, SH_FELT), light, H.a, 0.3);
    p.clip(arc, () => p.band(R([[cx + (side ? 4 * u : 0), crown - 14 * u], [cx + (side ? 4 * u : 0), cut + 4 * u]]), mul(col, [0.86, 0.84, 0.8]), 9 * u, 1.3 * u));   // o friso do meio
    p.poly(arc, null, ow);
    const [rx, ry] = R([[cx + (side ? 10 * u : 0), cut + 0.5 * u]])[0];
    p.ell(rx, ry, side ? 0.6 * W : 0.56 * W, 0.045 * HH, mul(col, [0.9, 0.88, 0.84]), 0.5 * ow, 0, 360, deg);   // a aba
    const [hx, hy] = R([[cx - (side ? 2 * u : 16 * u), crown + 0.1 * HH]])[0];
    p.ell(hx, hy, 10 * u, 4.5 * u, "rgba(255,255,255,0.45)", 0, 0, 360, deg - 20);     // brilho do plástico
  } else if (o.hat === "beret") {    // vídeo 22: boina francesa, caída para um lado, com o "cabinho" em cima
    const col = o.cap ?? "#2c2f3d", deg = (a * 180) / Math.PI, s2 = side ? 1 : facing || 1;
    const [bx, by] = R([[cx + s2 * 8 * u, crown + 0.07 * HH]])[0];
    p.ell(bx, by, 0.5 * W, 0.13 * HH, col, ow, 0, 360, deg + s2 * 6);
    p.ell(bx - s2 * 6 * u, by - 0.03 * HH, 0.36 * W, 0.06 * HH, mul(col, [1.25, 1.25, 1.3]), 0, 0, 360, deg + s2 * 6);
    const [tx, ty] = R([[cx + s2 * 6 * u, crown - 0.05 * HH]])[0];
    p.ell(tx, ty, 3 * u, 5 * u, col, 1.6 * u, 0, 360, deg);
  } else if (o.hat === "medieval") {   // vídeo 23: gorro mole de feltro (séc. XIII), rolo na base e pena opcional
    const col = o.cap ?? "#3f5d3a", deg = (a * 180) / Math.PI, s2 = side ? 1 : facing || 1;
    const [bx, by] = R([[cx + s2 * 4 * u, crown + 0.02 * HH]])[0];
    p.ell(bx + s2 * 5 * u, by - 0.06 * HH, 0.4 * W, 0.17 * HH, col, ow, 0, 360, deg + s2 * 10);
    p.ell(bx + s2 * 2 * u, by - 0.1 * HH, 0.24 * W, 0.07 * HH, mul(col, [1.22, 1.22, 1.2]), 0, 0, 360, deg + s2 * 10);
    const [rx, ry] = R([[cx, crown + 0.12 * HH]])[0];
    p.ell(rx, ry, 0.47 * W, 0.075 * HH, mul(col, [0.78, 0.78, 0.8]), ow, 0, 360, deg);
    if (o.feather) { const f0 = R([[cx - s2 * 0.18 * W, crown + 0.04 * HH]])[0], f1 = R([[cx - s2 * 0.5 * W, crown - 0.32 * HH]])[0];
      p.band([f0, [(f0[0] + f1[0]) / 2 - s2 * 6 * u, (f0[1] + f1[1]) / 2], f1], o.feather, 7 * u, 1.6 * u, "round"); }
  } else if (o.hat === "ranger") {   // vídeo 31: chapéu de guarda-parque (copa com o vinco "Montana" em pico, aba larga e reta, fita)
    const col = o.cap ?? "#8a6a3a", deg = (a * 180) / Math.PI, yb = crown + 0.2 * HH, ht = 0.42 * HH, wb = 0.36 * W, wt = 0.22 * W;
    const [bx, by] = R([[cx + (side ? 4 * u : 0), yb + 1.5 * u]])[0];
    p.ell(bx, by, 0.66 * W, 0.075 * HH, mul(col, [0.82, 0.8, 0.78]), ow, 0, 360, deg);                                  // a aba larga
    const body = R([[cx - wb, yb], [cx - wt, yb - 0.82 * ht], [cx - 0.09 * W, yb - ht], [cx, yb - 0.84 * ht], [cx + 0.09 * W, yb - ht], [cx + wt, yb - 0.82 * ht], [cx + wb, yb]]);
    p.shadedFill(body, col, mul(col, SH_FELT), light, wb, 0.4);
    p.clip(body, () => p.band(R([[cx - wb - 4 * u, yb - 0.08 * HH], [cx + wb + 4 * u, yb - 0.08 * HH]]), "#4a3420", 0.07 * HH, 0.8 * u));   // a fita
    p.poly(body, null, ow);
    p.stroke(R([[cx, yb - 0.84 * ht], [cx, yb - 0.45 * ht]]), 1.3 * u, mul(col, [0.6, 0.58, 0.55]));                       // o vinco da frente
  } else if (o.hat === "tophat") {
    const yb = crown + 0.22 * HH, ht = 0.8 * HH, wb = 0.31 * W, wt = 0.33 * W, col = "#2e2a36";
    const body = R([...sag(yb, wb).reverse(), [cx - wt, yb - ht], [cx + wt, yb - ht]]);
    p.shadedFill(body, col, mul(col, SH_FELT), light, wt, 0.4);
    p.clip(body, () => p.band(R([[cx - wt - 4 * u, yb - 0.13 * HH], [cx + wt + 4 * u, yb - 0.13 * HH]]), shade(o.jacket, 0.9), 0.14 * HH, 0.8 * u));
    p.poly(body, null, ow);
    const [bx, by] = R([[cx, yb + 1 * u]])[0];
    p.ell(bx, by, 0.45 * W, 0.05 * HH, "#1d1b22", ow, 0, 360, (a * 180) / Math.PI);
  } else if (o.hat === "bonnet") {
    const [bx, by] = R([[cx + (side ? 6 * u : 0), crown + 0.16 * HH]])[0];
    p.arc(bx, by, 0.5 * W, 0.2 * HH, 200, 340, 7 * u, BONNET_BRIM);
    p.arc(bx, by, 0.5 * W + 3.5 * u, 0.2 * HH + 3.5 * u, 200, 340, 1.2 * u);
    const cy = hc + H.b * 0.98;
    p.stroke([[cx - 14 * u, cy - 4 * u], [cx, cy + 2 * u], [cx + 14 * u, cy - 4 * u]], 2 * u, BONNET_BRIM);
  }
};

// ---------------- bodies ----------------
export type Arms = [P2[], P2[]];
/** held prop; for the hammer the number is the strike 0 (raised) .. 1 (struck) */
const skinHand = (o: Outfit) => o.skin ?? "#ffe2c2";
export type Prop = null | "icecream" | "shako" | ["hammer", number] | "phone" | "phoneLit" | ["keys", number, number] | ["keys", number, number, number];

const BUILD: Record<Build, { a: number; torso: number; legs: number; tw: number }> = {
  adult: { a: 150, torso: 0.98, legs: 0.85, tw: 0.92 },   // vídeo 22: cabeça maior, corpo mais parrudo, perna mais curta
  stout: { a: 118, torso: 1.15, legs: 1.32, tw: 0.92 },
  kid: { a: 112, torso: 0.85, legs: 1.0, tw: 0.72 },
  rick: { a: 172, torso: 0.62, legs: 0.78, tw: 0.74 },   // C1: cabeça ~45% (com o quepe), corpo ~25%, pernas ~30%
};

export type FrontOpts = {
  phase?: number; expr?: Expr; mode?: "march" | "stroll" | "stand" | "sit" | "fall" | "walk" | "run"; look?: number; blink?: boolean | number; lift?: number;
  /** vídeo 31 (walk/run): degrau por passo em unidades do desenho (+ subindo, - descendo); 0 no chão */ rise?: number;
  prop?: Prop; tilt?: number; headTilt?: number; wave?: number;
  /** vídeo 32: ganho extra do balanço (braço livre e peso de um pé para o outro); 1 = padrão */ swingK?: number;
  /** vídeo 22: os dois braços para cima segurando algo acima da cabeça (0..1) */ liftArms?: number;
  /** vídeo 22: braço direito dobrado mostrando o músculo (0..1) */ flex?: number;
  /** falando: abertura da boca 0..1 (sincronizada com a voz do personagem) */ talk?: number;
  /** vídeo 23: a mão vai até um ponto do desenho (unidades do canvas 600x1000): R = braço do lado +x, L = do lado -x.
   *  O cast calcula o ponto a partir de um objeto 3D (o bastão), então a mão encosta nele de qualquer ângulo. */
  reachR?: [number, number]; reachL?: [number, number];
  /** sentado: altura do assento acima da sola, em unidades do desenho (quadril no assento, pés no chão, joelho dobrado) */
  seatH?: number;
  /** vídeo 27: visto por trás (a nuca): sem rosto, com as orelhas; os braços vão para a frente, atrás do corpo */
  back?: boolean;
  /** canvas angle the key light comes FROM (painted crescent + thick outline side) */
  light?: number; facing?: -1 | 0 | 1; seed?: number;
};

const footStroke = (p: Pen, a: P2, b: P2, w: number, col: string) => {
  if (col !== INK) p.stroke([a, b], w + 3, INK);
  p.stroke([a, b], w, col);
};

/** facão segurado pela mão (hx, hy), lâmina para baixo e um pouco para fora (dir = ±1), com vermelho escuro escorrendo e duas gotas */
const machete = (p: Pen, hx: number, hy: number, u: number, HH: number, dir: number) => {
  const y0 = hy + 10 * u, L = 1.12 * HH, BLOOD = "#8e0f18";
  p.band([[hx, hy - 6 * u], [hx + dir * 1.5 * u, y0 + 3 * u]], "#3a2418", 6.5 * u, 1.6 * u, "round");          // cabo
  const A: P2 = [hx - dir * 4 * u, y0], B: P2 = [hx + dir * 4 * u, y0], C: P2 = [hx + dir * 24 * u, y0 + L * 0.9], D: P2 = [hx + dir * 2 * u, y0 + L];
  p.poly([A, B, C, D], "#aeb6c0", 2.2 * u);                                                                    // lâmina
  p.stroke([[hx + dir * 1.2 * u, y0 + 4 * u], [hx + dir * 7 * u, y0 + L * 0.85]], 1.2 * u, "#e4e9ef");          // brilho do fio
  const k = 0.55, lA = lerp2(A, D, k), lB = lerp2(B, C, k);
  p.poly([lA, lB, [C[0], C[1]], [D[0], D[1]]], BLOOD, 0);                                                         // vermelho na ponta
  p.poly([lA, [lA[0] + dir * 2 * u, lA[1] - 9 * u], [lA[0] + dir * 4 * u, lA[1]]], BLOOD, 0);                   // escorrendo para cima no fio
  p.poly([A, B, C, D], null, 2.2 * u);
  p.ell(D[0] + dir * 3 * u, D[1] + 9 * u, 3.6 * u, 5 * u, BLOOD, 0);                                          // gotas caindo
  p.ell(D[0] + dir * 5 * u, D[1] + 24 * u, 2.6 * u, 3.6 * u, BLOOD, 0);
  p.dot(hx, hy, 5.5 * u);                                                                                         // a mão por cima do cabo
};

export const bodyFront = (p: Pen, o: Outfit, opts: FrontOpts) => {
  const { phase = 0, expr = "neutral", mode = "march", look = 0, blink = false, lift = 60, prop = null, tilt = 0, headTilt = 0, wave, liftArms, flex,
    light = DEF_LIGHT, facing = 0, seed = 1, seatH, talk = 0 } = opts;
  const Bd = BUILD[o.build ?? "adult"], skin = o.skin ?? SKIN, two = Math.PI * 2, lid = lidOf(blink);
  const H = headBlob(seed, Bd.a, facing), W = 2 * H.a, HH = 2 * H.b, u = W / 100;
  const tall = (1 + Bd.torso + Bd.legs) * HH, sole = 975;
  // body bob 5 % (march) / 3 % (stroll) of the height, lowest at contact (phase 0 and 0.5)
  const GAIT = mode === "walk" || mode === "run", RUN = mode === "run";
  const bob = mode === "march" ? 0.025 * tall * Math.cos(2 * two * phase) : mode === "stroll" ? 0.015 * tall * Math.cos(2 * two * phase)
    : GAIT ? (RUN ? -0.03 : 0.02) * tall * Math.cos(2 * two * phase) : 0;   // andar: quadril mais baixo no apoio; correr: mais alto no voo
  const torsoBot = mode === "sit" ? sole - (seatH ?? 0.2 * HH) : sole - Bd.legs * HH + bob;
  const chin = torsoBot - Bd.torso * HH, hc = chin - H.b, crown = hc - H.b, hipY = torsoBot - 0.12 * HH;
  const thick = thickAngle(light), ow = 6.2 * u;
  const legCol = mix(o.pants, INK, 0.2), armCol = mix(o.jacket, INK, 0.12), footCol = o.boots;
  const legW = 8.5 * u, footW = 9 * u;
  const legS = (pts: P2[]) => { if (o.rick) { p.stroke(pts, 3 * u, "#2a2224"); return; } p.stroke(pts, legW + 3.4 * u, INK); p.stroke(pts, legW, legCol); };
  // C1: sem pé desenhado: bolinha preta pequena na ponta do palito
  const foot = (pp: Pen, a: P2, b: P2, w: number, col: string) => { if (o.rick) { const fx0 = a[0] + (b[0] - a[0]) * 3 / 16, sd = Math.sign(b[0] - a[0]) || 1; pp.ell(fx0 + sd * 2.5 * u, a[1] + 0.5 * u, 5.5 * u, 3.2 * u, "#2a2224", 0); } else footStroke(pp, a, b, w, col); };
  // ---- legs + feet (not rotated) ----
  p.rot = null;
  if (mode === "sit") {
    for (const side of [-1, 1]) {
      // com seatH: coxa vindo para a frente (encurtada de frente), joelho na beira do assento, canela descendo até o pé no chão
      const h: P2 = [300 + side * 15 * u, hipY], k: P2 = seatH ? [300 + side * 40 * u, torsoBot + 0.1 * HH] : [300 + side * 36 * u, hipY + 0.2 * HH],
        f: P2 = seatH ? [300 + side * 36 * u, sole - 8 * u] : [300 + side * 44 * u, sole - 8 * u];
      legS(seatH ? [k, [k[0] - side * 2 * u, (k[1] + f[1]) / 2], f] : curve(h, k, f));
      foot(p, [f[0] - side * 2 * u, f[1]], [f[0] + side * 12 * u, f[1] - 5 * u], footW, footCol);
    }
    if (seatH) { // o colo: as duas coxas vindo pra frente sobre o assento, joelhos afastados (lê como sentado de frente)
      const kneeY = torsoBot + 0.1 * HH, lapTop = torsoBot - 0.05 * HH;
      p.poly([[300 - 30 * u, lapTop], [300 + 30 * u, lapTop], [300 + 47 * u, kneeY + 6 * u], [300 + 33 * u, kneeY + 10 * u], [300, kneeY - 2 * u],
        [300 - 33 * u, kneeY + 10 * u], [300 - 47 * u, kneeY + 6 * u]], mix(o.pants, INK, 0.3), 4 * u);
    }
  } else if (mode === "fall") {
    const legs: [P2, P2, P2][] = [
      [[300 - 15 * u, hipY], [300 - 46 * u, hipY + 0.5 * HH], [300 - 70 * u, hipY + 0.72 * HH]],
      [[300 + 15 * u, hipY], [300 + 50 * u, hipY + 0.45 * HH], [300 + 76 * u, hipY + 0.22 * HH]],
    ];
    legs.forEach(([h, k, f], i) => {
      legS(curve(h, k, f));
      foot(p, f, [f[0] + (i ? 14 : -14) * u, f[1] + (i ? -6 : 4) * u], footW, footCol);
    });
  } else if (o.dress) {
    for (const side of [-1, 1]) {
      const fx = 300 + side * 12 * u, fy = sole - 4 * u;
      legS([[fx, sole - 0.4 * HH], [fx + side * u, fy]]);
      foot(p, [fx - side * 3 * u, fy], [fx + side * 12 * u, fy + u], footW, footCol);
    }
  } else if (GAIT) {
    // vídeo 31: ciclo de andar de frente (ou de costas). Cada pé: metade do ciclo plantado (desliza para trás exatamente como o
    // corpo avança, então no mundo fica parado) e metade no ar (ciclóide: sai e pousa com velocidade zero), joelho dobrando.
    // Profundidade -> tela: pé da frente um pouco mais baixo e maior (de costas, o contrário). Degraus: o pé plantado desce
    // (subindo) ou sobe (descendo) um degrau enquanto o corpo passa por ele.
    const R = opts.rise ?? 0, LH = (RUN ? 0.24 : 0.15) * HH + Math.abs(R) * 0.35, PD = (RUN ? 12 : 9) * u * (opts.back ? -1 : 1);
    const legLen = sole - 4 * u - hipY;
    const feet = ([[-1, 0], [1, 0.5]] as const).map(([side, ph]) => {
      const c = (((phase + ph) % 1) + 1) % 1, st = c < 0.5, s = st ? c / 0.5 : (c - 0.5) / 0.5, cy = s - Math.sin(two * s) / two;
      const z = st ? 1 - 2 * s : -1 + 2 * cy;
      const lift = st ? 0 : Math.sin(Math.PI * s) * LH;
      const yr = st ? -R / 2 + R * s : R / 2 - R * cy;
      return { side, z, fx: 300 + side * (19 + 2 * z) * u, fy: sole - 4 * u + yr + z * PD - lift };
    });
    feet.sort((a, b) => (opts.back ? b.z - a.z : a.z - b.z));   // o pé mais perto da câmera por cima
    for (const f of feet) {
      const hx = 300 + f.side * 15 * u, d = Math.max(1, f.fy - hipY), bend = Math.sqrt(Math.max(0, legLen * legLen - d * d));
      const k: P2 = [(hx + f.fx) / 2 + f.side * (1.5 * u + bend * 0.32), (hipY + f.fy) / 2 - bend * 0.18];
      legS(curve([hx, hipY], k, [f.fx, f.fy]));
      const fw = 1 + 0.1 * f.z * (opts.back ? -1 : 1);
      foot(p, [f.fx - f.side * 3 * u * fw, f.fy], [f.fx + f.side * 13 * u * fw, f.fy + 0.5 * u], footW * fw, footCol);
    }
  } else {
    const L = mode === "march" ? lift * 1.25 : mode === "stroll" ? lift * 0.55 : 0;
    for (const [side, ph] of [[-1, 0], [1, 0.5]] as const) {
      const up = Math.max(0, Math.sin(two * (phase + ph))) * L;
      const hx = 300 + side * 15 * u, fx = 300 + side * (o.rick ? 16 : 22) * u, fy = sole - 4 * u - up;
      const k: P2 = [(hx + fx) / 2 + side * (1.5 * u + up * 0.16), (hipY + fy) / 2 - up * 0.08];
      legS(curve([hx, hipY], k, [fx, fy]));
      foot(p, [fx - side * 3 * u, fy], [fx + side * 13 * u, fy + 0.5 * u], footW, footCol);
    }
  }
  // ---- upper body: rotates about the hips (tilt + a small weight-shift sway on every step) ----
  const swingK = opts.swingK ?? 1;
  const sway = mode === "march" ? 1.6 * Math.sin(two * phase) : mode === "stroll" ? 1.0 * Math.sin(two * phase) : GAIT ? (RUN ? 2.2 : 1.4) * swingK * Math.cos(two * phase) : 0;
  const A = tilt + sway;
  p.rot = A ? [rad(A), 300, hipY] : null;
  const dress = !!o.dress && mode !== "sit" && mode !== "fall";
  const T: Blob = { a: ((Bd.tw / 2) * W) / 1.06, b: 0.5 * (torsoBot - (chin - 0.25 * HH)), nTop: o.rick ? 4.2 : 2.2, nBot: o.rick ? 3.6 : 2.6, /* C1: bloco (quase retângulo), não barriga */ egg: o.build === "stout" ? 0.17 : 0.12,
    asym: 0.04 * facing, rot: 0, noise: 0.006, seed: seed + 7 };
  const tcx = 300 + 3 * u * facing, tcy = torsoBot - T.b, tp = blobPts(tcx, tcy, T);
  const sh = (side: number): P2 => [tcx + side * 0.85 * T.a, chin + 0.12 * HH];
  const hang = (side: number, fwd: number): [P2, P2, P2] => {
    const S = sh(side), ex = tcx + side * (1.12 * T.a + 4 * u);
    const g = (GAIT ? (RUN ? 3.4 : 2.4) : 1) * swingK;   // vídeo 31: braços em oposição às pernas, bem visíveis (a mão da frente vem para o centro e sobe)
    const hx = ex + side * 3 * u - side * 6 * u * g * Math.max(0, fwd) + side * 4 * u * g * Math.max(0, -fwd);
    const el = GAIT ? Math.max(0, fwd) * (RUN ? 0.16 : 0.08) * HH : 0;
    if (o.rick) return [S, [ex + side * 6 * u, S[1] + 0.34 * HH], [ex + side * 9 * u, chin + 0.78 * HH]];
    return [S, [ex + side * (GAIT ? 3 * u * Math.max(0, -fwd) : 0), S[1] + 0.48 * HH - el], [hx, chin + 1.04 * HH - Math.abs(fwd) * 9 * u * g - el * 1.6]];
  };
  const sw = mode === "march" || mode === "stroll" ? Math.sin(two * phase) : GAIT ? Math.cos(two * phase) : 0;   // walk: braço direito à frente com o pé esquerdo
  // rifle at the order: butt by the right hip, held by the hanging right hand, muzzle past the crown
  const R0: P2 = [300 + 47 * u, torsoBot + 0.12 * HH], R1: P2 = [300 + 64 * u, crown - 0.32 * HH];
  const rifle = !!o.rifle && (mode === "march" || mode === "stand" || mode === "stroll");
  type Arm = { pts: [P2, P2, P2]; front: boolean };
  const arms: Arm[] = [];
  if (mode === "sit" && seatH && !opts.reachR && !opts.reachL) for (const side of [-1, 1]) arms.push({ pts: [sh(side), [tcx + side * (1.05 * T.a + 6 * u), sh(side)[1] + 0.42 * HH], [300 + side * 38 * u, torsoBot + 0.06 * HH]], front: true }); // mãos nos joelhos
  else if (mode === "sit" && !opts.reachR && !opts.reachL) for (const side of [-1, 1]) arms.push({ pts: [sh(side), [tcx + side * (1.1 * T.a + 6 * u), sh(side)[1] + 0.4 * HH], [tcx + side * (1.2 * T.a + 10 * u), torsoBot + 0.04 * HH]], front: false });
  else if (mode === "fall") for (const side of [-1, 1]) arms.push({ pts: [sh(side), [tcx + side * (1.15 * T.a + 12 * u), sh(side)[1] - 0.25 * HH], [tcx + side * (1.3 * T.a + 24 * u), sh(side)[1] - 0.68 * HH]], front: false });
  else if (liftArms !== undefined) for (const side of [-1, 1]) {   // vídeo 22: segurando o tanque no alto
    const S = sh(side), k = clamp(liftArms, 0, 1);
    const E = lerp2([tcx + side * (1.12 * T.a + 6 * u), S[1] + 0.4 * HH], [tcx + side * (1.15 * T.a + 16 * u), S[1] - 0.2 * HH], k);
    const Hd = lerp2([tcx + side * (0.9 * T.a), S[1] + 0.62 * HH], [tcx + side * (0.85 * T.a + 6 * u), S[1] - 0.72 * HH], k);
    arms.push({ pts: [S, E, Hd], front: false });
  }
  else {
    const reachArm = (side: number, H0: P2) => {   // vídeo 23: o braço vai até o ponto (cotovelo para fora e para baixo)
      const S = sh(side), dx = H0[0] - S[0], dy = H0[1] - S[1], L = Math.hypot(dx, dy), maxL = (o.rick ? 1.4 : 1.05) * HH;
      const H: P2 = L > maxL ? [S[0] + (dx * maxL) / L, S[1] + (dy * maxL) / L] : H0;
      const E: P2 = o.rick && Math.abs(H[1] - S[1]) < 0.2 * HH ? [(S[0] + H[0]) / 2, (S[1] + H[1]) / 2 + 0.04 * HH]   // C1: braço esticado, curva leve
        : [(S[0] + H[0]) / 2 + side * 8 * u, (S[1] + H[1]) / 2 + 0.16 * HH];
      return { pts: [S, E, H] as [P2, P2, P2], front: !opts.back };
    };
    if (opts.reachL) arms.push(reachArm(-1, opts.reachL));
    else arms.push({ pts: prop === "shako" ? hang(-1, 0) : hang(-1, -sw), front: false });
    if (opts.reachR) arms.push(reachArm(1, opts.reachR)); else
    if (rifle) {
      const G = lerp2(R0, R1, 0.1);
      arms.push({ pts: [sh(1), [tcx + 1.12 * T.a + 5 * u, sh(1)[1] + 0.45 * HH], G], front: false });
    } else if (flex !== undefined) {   // vídeo 22: "os americanos são muito fortes": o braço dobrado, punho para cima
      const S = sh(1), k = clamp(flex, 0, 1);
      const E = lerp2([tcx + 1.12 * T.a + 5 * u, S[1] + 0.46 * HH], [tcx + 1.15 * T.a + 0.42 * HH, S[1] + 0.02 * HH], k);
      const Hd = lerp2([tcx + 1.02 * T.a + 6 * u, S[1] + 0.86 * HH], [tcx + 1.1 * T.a + 0.36 * HH, S[1] - 0.46 * HH], k);
      arms.push({ pts: [S, E, Hd], front: true });
      if (k > 0.6) p.ell(lerp2(S, E, 0.55)[0], lerp2(S, E, 0.55)[1] - 6 * u, 13 * u, 9 * u, armCol, 2 * u);   // o "muque"
    } else if (wave !== undefined) {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.1 * T.a + 10 * u + 3 * u * wave, S[1] - 0.22 * HH], [tcx + 1.18 * T.a + 16 * u + 12 * u * wave, S[1] - 0.6 * HH]], front: false });
    } else if (prop === "phone" || prop === "phoneLit") {   // piloto: o celular seguro na mão direita, na altura do peito
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.1 * T.a + 6 * u, S[1] + 0.48 * HH], [tcx + 0.62 * T.a, S[1] + 0.3 * HH]], front: true });
    } else if (prop === "icecream") {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.05 * T.a + 4 * u, S[1] + 0.45 * HH], [tcx + 0.5 * T.a, S[1] + 0.4 * HH]], front: true });
    } else if (Array.isArray(prop) && prop[0] === "keys") {   // piloto: o braço caído, a mão um pouco à frente, segurando o chaveiro
      const S = sh(1);
      // vídeo 21: 4º valor = levantar o braço (0 caído, 1 estendido para o lado na altura do ombro, apontando)
      const k = clamp((prop as number[])[3] ?? 0, 0, 1), kk = k * k * (3 - 2 * k);
      const E = lerp2([tcx + 1.12 * T.a + 5 * u, S[1] + 0.46 * HH], [tcx + 1.1 * T.a + 0.42 * HH, S[1] + 0.02 * HH], kk);
      const Hd = lerp2([tcx + 1.02 * T.a + 6 * u, S[1] + 0.86 * HH], [tcx + 1.1 * T.a + 0.86 * HH, S[1] - 0.04 * HH], kk);
      arms.push({ pts: [S, E, Hd], front: true });
    } else if (Array.isArray(prop)) {
      const S = sh(1), k = clamp(prop[1], 0, 1);
      const E = lerp2([tcx + 1.1 * T.a + 10 * u, S[1] - 0.15 * HH], [tcx + 1.2 * T.a + 10 * u, S[1] + 0.3 * HH], k);
      const Hd = lerp2([tcx + 1.15 * T.a + 14 * u, S[1] - 0.55 * HH], [tcx + 1.45 * T.a + 22 * u, S[1] + 0.35 * HH], k);
      arms.push({ pts: [S, E, Hd], front: true });
    } else arms.push({ pts: hang(1, sw), front: false });
  }
  const drawArm = (a: Arm) => { const c = curve(a.pts[0], a.pts[1], a.pts[2]);
    if (o.rick) { p.stroke(c, 3 * u, "#2a2224"); p.dot(a.pts[2][0], a.pts[2][1], 4.4 * u, "#2a2224"); return; }   // C1: palito fino + bolinha, sem mão
    p.stroke(c, 12 * u, INK); p.stroke(c, 8.4 * u, armCol);
    p.dot(a.pts[2][0], a.pts[2][1], 8 * u, INK); p.dot(a.pts[2][0], a.pts[2][1], 5.8 * u, skinHand(o)); };   // vídeo 22: braço grosso com manga e mão na cor da pele
  // behind the body: rifle, sword, arms
  if (rifle) {
    p.band([R0, R1], "#7a4b2a", 5 * u, 1.5 * u, "round");
    p.band([lerp2(R0, R1, 0.6), R1], "#8d949c", 2.4 * u, 1.2 * u, "round");
  }
  if (o.sword && mode !== "sit") {
    const s0: P2 = [tcx - 0.75 * T.a, torsoBot - 0.2 * HH];
    p.band([s0, [s0[0] - Math.sin(rad(25)) * 0.8 * HH, s0[1] + Math.cos(rad(25)) * 0.8 * HH]], "#c9ccd2", 3 * u, 1.2 * u, "round");
  }
  for (const a of arms) if (!a.front) drawArm(a);
  // torso / dress: shaded fill -> clothing clipped to it -> thick-thin ink ring
  if (dress) {
    const D: Blob = { a: 0.5 * W * 0.98, b: 0.5 * ((sole - 0.35 * HH) - (chin - 0.2 * HH)), nTop: 2.0, nBot: 3.0, egg: 0.35, asym: 0.03 * facing, rot: 0, noise: 0.006, seed: seed + 9 };
    const dp = blobPts(300, sole - 0.35 * HH - D.b, D);
    p.gradFill(dp, o.dress!, mul(o.dress!, SH_CLOTH), light);
    p.inkRing(dp, ow, thick);
    if (o.apron) {   // vídeo 23: avental com bolso (a moleira guarda a metade do bastão nele)
      const ax0 = tcx - 0.3 * W, ax1 = tcx + 0.3 * W, ay0 = chin + 0.42 * HH, ay1 = sole - 0.5 * HH;
      const ap: P2[] = [[ax0 + 4 * u, ay0], [ax1 - 4 * u, ay0], [ax1, ay1 - 10 * u], [ax1 - 12 * u, ay1], [ax0 + 12 * u, ay1], [ax0, ay1 - 10 * u]];
      p.clip(dp, () => { p.gradFill(ap, o.apron!, mul(o.apron!, SH_CLOTH), light); p.poly(ap, null, 2.6 * u); });
      const py = ay0 + 0.42 * (ay1 - ay0);
      p.poly([[tcx - 0.15 * W, py], [tcx + 0.15 * W, py], [tcx + 0.14 * W, py + 0.16 * HH], [tcx - 0.14 * W, py + 0.16 * HH]], mul(o.apron, [0.9, 0.9, 0.88]), 2.4 * u);
    }
    const Sw: Blob = { a: 0.37 * W, b: 0.3 * HH, nTop: 2.2, nBot: 2.4, egg: 0.1, asym: 0, rot: 0, noise: 0.006, seed: seed + 8 };
    const sp = blobPts(300, chin + 0.12 * HH, Sw);
    p.gradFill(sp, o.jacket, mul(o.jacket, SH_CLOTH), light);
    p.inkRing(sp, ow * 0.9, thick);
  } else {
    p.gradFill(tp, o.jacket, mul(o.jacket, SH_CLOTH), light);
    p.clip(tp, () => {
      if (o.rick) {   // C1: colete = bloco de cor com 3 detalhes: duas faixas prateadas, zíper, cinto preto com fivela branca
        for (const y of [chin + 0.2 * HH, chin + 0.31 * HH]) p.poly([[tcx - 2 * T.a, y], [tcx + 2 * T.a, y], [tcx + 2 * T.a, y + 0.045 * HH], [tcx - 2 * T.a, y + 0.045 * HH]], "#cfd4da", 0);
        p.stroke([[tcx, chin + 0.02 * HH], [tcx, torsoBot - 0.1 * HH]], 1.6 * u);
        p.poly([[tcx - 2 * T.a, torsoBot - 0.1 * HH], [tcx + 2 * T.a, torsoBot - 0.1 * HH], [tcx + 2 * T.a, torsoBot + 0.1 * HH], [tcx - 2 * T.a, torsoBot + 0.1 * HH]], "#17171b", 0);
        p.poly([[tcx - 4 * u, torsoBot - 0.085 * HH], [tcx + 4 * u, torsoBot - 0.085 * HH], [tcx + 4 * u, torsoBot - 0.025 * HH], [tcx - 4 * u, torsoBot - 0.025 * HH]], "#ffffff", 1.2 * u);
        p.poly([[tcx - 9 * u, chin - 0.06 * HH], [tcx + 9 * u, chin - 0.06 * HH], [tcx, chin + 0.09 * HH]], "#2e3448", 1.4 * u);        // gola em V: camisa escura
        p.poly([[tcx + 0.32 * T.a, chin + 0.06 * HH], [tcx + 0.66 * T.a, chin + 0.06 * HH], [tcx + 0.66 * T.a, chin + 0.15 * HH], [tcx + 0.32 * T.a, chin + 0.15 * HH]], null, 1.1 * u);   // bolso
        return;
      }
      if (o.belt) {
        for (const s of [-1, 1]) p.band([[tcx - s * 0.75 * T.a, chin - 0.05 * HH], [tcx + s * 0.8 * T.a, torsoBot - 0.1 * HH]], o.belt!, 5.5 * u, 1.8 * u);
        const xc = tcx + 0.025 * T.a, yc = chin - 0.05 * HH + (torsoBot - 0.1 * HH - (chin - 0.05 * HH)) * (0.75 / 1.55);
        p.poly([[xc - 3.5 * u, yc - 3.5 * u], [xc + 3.5 * u, yc - 3.5 * u], [xc + 3.5 * u, yc + 3.5 * u], [xc - 3.5 * u, yc + 3.5 * u]], "#d9dde0", 1.5 * u);
      }
      if (o.sash) p.band([[tcx - 1.3 * T.a, torsoBot - 0.32 * HH], [tcx + 1.3 * T.a, torsoBot - 0.32 * HH]], o.sash, 0.13 * HH, 1.8 * u);
      // vídeo 22: dobras do tecido (dois traços claros/escuros dos lados), gola, colete, gravata, bolsos, cachecol
      const lit = mul(o.jacket, [1.18, 1.18, 1.15]), drk = mul(o.jacket, [0.7, 0.7, 0.72]);
      p.stroke([[tcx - 0.72 * T.a, chin + 0.45 * HH], [tcx - 0.6 * T.a, chin + 0.62 * HH], [tcx - 0.66 * T.a, chin + 0.78 * HH]], 2.2 * u, drk);
      p.stroke([[tcx + 0.7 * T.a, chin + 0.3 * HH], [tcx + 0.62 * T.a, chin + 0.46 * HH]], 2.2 * u, lit);
      if (o.vest) { for (const sd of [-1, 1]) p.poly([[tcx + sd * 0.12 * T.a, chin + 0.02 * HH], [tcx + sd * 0.62 * T.a, chin + 0.02 * HH], [tcx + sd * 0.7 * T.a, torsoBot], [tcx + sd * 0.05 * T.a, torsoBot]], o.vest, 2.4 * u); }
      if (o.collar) for (const sd of [-1, 1]) p.poly([[tcx, chin + 0.2 * HH], [tcx + sd * 0.34 * T.a, chin - 0.04 * HH], [tcx + sd * 0.5 * T.a, chin + 0.06 * HH], [tcx + sd * 0.14 * T.a, chin + 0.28 * HH]], mul(o.jacket, [0.86, 0.86, 0.86]), 2.4 * u);
      if (o.tie) { p.poly([[tcx - 4 * u, chin + 0.04 * HH], [tcx + 4 * u, chin + 0.04 * HH], [tcx + 6 * u, chin + 0.42 * HH], [tcx, chin + 0.5 * HH], [tcx - 6 * u, chin + 0.42 * HH]], o.tie, 2.2 * u);
        p.poly([[tcx - 5 * u, chin - 0.01 * HH], [tcx + 5 * u, chin - 0.01 * HH], [tcx + 3.5 * u, chin + 0.07 * HH], [tcx - 3.5 * u, chin + 0.07 * HH]], o.tie, 2.2 * u); }
      if (o.pockets) for (const sd of [-1, 1]) { const px = tcx + sd * 0.42 * T.a, py = chin + 0.26 * HH;
        p.poly([[px - 9 * u, py], [px + 9 * u, py], [px + 8.5 * u, py + 0.16 * HH], [px - 8.5 * u, py + 0.16 * HH]], mul(o.jacket, [0.92, 0.92, 0.92]), 2.2 * u);
        p.poly([[px - 10 * u, py - 1.5 * u], [px + 10 * u, py - 1.5 * u], [px + 9 * u, py + 0.06 * HH], [px, py + 0.08 * HH], [px - 9 * u, py + 0.06 * HH]], mul(o.jacket, [1.08, 1.08, 1.06]), 2.2 * u);
        p.dot(px, py + 0.05 * HH, 2.2 * u, o.buttons ?? INK); }
      for (let i = 0; i < 4; i++) {
        const y = chin + 0.12 * HH + i * 0.2 * HH;
        if (o.sash && Math.abs(y - (torsoBot - 0.32 * HH)) < 0.08 * HH) continue;
        p.dot(tcx + 2 * u * facing, y, 2.2 * u + 0.8 * u, INK); p.dot(tcx + 2 * u * facing, y, 2.2 * u, o.buttons ?? shade(o.jacket, 0.7));
      }
    });
    if (o.sash) { const s = facing || 1; p.poly([[tcx + s * 0.55 * T.a, torsoBot - 0.3 * HH], [tcx + s * 0.75 * T.a, torsoBot + 0.05 * HH], [tcx + s * 0.45 * T.a, torsoBot + 0.02 * HH]], o.sash, 1.6 * u); }
    if (VOLUME) { p.volume(tp, light, 1.25 * T.a, 0.85, 0.1); p.occlude(tp, tcx, chin + 0.02 * HH, 0.95 * T.a, 0.17 * HH, opts.back ? 0.25 : 0.42); }   // a cabeça faz sombra no peito
    p.inkRing(tp, o.rick ? ow * 0.55 : ow, thick);
    if (o.rick) p.poly([[tcx - 0.98 * T.a, torsoBot - 0.14 * HH], [tcx - 0.8 * T.a, torsoBot - 0.14 * HH], [tcx - 0.8 * T.a, torsoBot - 0.02 * HH], [tcx - 0.98 * T.a, torsoBot - 0.02 * HH]], "#f08a24", 1.4 * u);   // coldre laranja
    if (o.scarf) { p.band([[tcx - 0.42 * T.a, chin + 0.03 * HH], [tcx + 0.42 * T.a, chin + 0.03 * HH]], o.scarf, 0.09 * HH, 2.4 * u, "round");
      p.poly([[tcx + 0.18 * T.a, chin + 0.05 * HH], [tcx + 0.36 * T.a, chin + 0.05 * HH], [tcx + 0.4 * T.a, chin + 0.36 * HH], [tcx + 0.22 * T.a, chin + 0.33 * HH]], o.scarf, 2.4 * u); }
  }
  // in front of the body: hands holding props
  for (const a of arms) if (a.front) {
    drawArm(a);
    const [hx, hy] = a.pts[2];
    if (prop === "icecream") {
      p.poly([[hx - 8 * u, hy - 12 * u], [hx + 8 * u, hy - 12 * u], [hx, hy + 7 * u]], "#e0a35a", 1.8 * u);
      p.ell(hx, hy - 19 * u, 11 * u, 10 * u, "#f7c6d9", 2.2 * u);
      p.dot(hx, hy, 5.5 * u);
    } else if (prop === "phone" || prop === "phoneLit") {
      // a câmera está NA FRENTE de quem segura: vê as COSTAS do aparelho (capinha, bloco de câmeras, LED da lanterna) e os
      // quatro dedos dando a volta na borda de fora; o polegar fica do lado da tela (escondido). Leve inclinação na mão.
      const g = p.g, pw = 21 * u, ph = 40 * u, cx2 = hx - 2 * u, cy2 = hy - ph * 0.32, ang2 = rad(-7);
      const lit = prop === "phoneLit", sk = skinHand(o), skD = mul(sk, [0.82, 0.8, 0.8]);
      g.save(); g.translate(cx2, cy2); g.rotate(ang2);
      // palma por trás (a base da mão aparece na borda de fora, embaixo)
      g.fillStyle = skD; g.strokeStyle = INK; g.lineWidth = 1.8 * u;
      g.beginPath(); g.ellipse(pw * 0.42, ph * 0.3, 7.5 * u, 10 * u, -0.3, 0, 7); g.fill(); g.stroke();
      // o aparelho: corpo com quina arredondada, borda mais clara (espessura) e reflexo
      g.fillStyle = "#4a4f5c"; g.beginPath(); g.roundRect(-pw / 2 - 1.2 * u, -ph / 2, pw + 1.2 * u, ph, 4.5 * u); g.fill();
      g.fillStyle = "#2b2f39"; g.beginPath(); g.roundRect(-pw / 2, -ph / 2, pw, ph, 4.2 * u); g.fill();
      g.lineWidth = 2.0 * u; g.strokeStyle = INK; g.beginPath(); g.roundRect(-pw / 2 - 1.2 * u, -ph / 2, pw + 1.2 * u, ph, 4.5 * u); g.stroke();
      g.fillStyle = "rgba(255,255,255,0.10)"; g.beginPath(); g.moveTo(-pw / 2 + 3 * u, -ph / 2 + 2 * u); g.lineTo(-pw / 2 + 7 * u, -ph / 2 + 2 * u); g.lineTo(-pw / 2 + 3 * u, ph / 2 - 8 * u); g.closePath(); g.fill();
      // bloco de câmeras (canto de cima, do lado de dentro) + LED da lanterna
      const bx0 = -pw / 2 + 2.6 * u, by0 = -ph / 2 + 2.6 * u;
      g.fillStyle = "#1c1f26"; g.beginPath(); g.roundRect(bx0, by0, 10.5 * u, 11 * u, 3 * u); g.fill(); g.lineWidth = 1.2 * u; g.stroke();
      for (const [lx, ly] of [[bx0 + 3.2 * u, by0 + 3.2 * u], [bx0 + 3.2 * u, by0 + 7.8 * u]]) { g.fillStyle = "#0b0c10"; g.beginPath(); g.arc(lx, ly, 2.2 * u, 0, 7); g.fill(); g.strokeStyle = "#6c7280"; g.lineWidth = 0.9 * u; g.stroke(); }
      const lx = bx0 + 7.8 * u, ly = by0 + 3.2 * u;
      if (lit) { const gr = g.createRadialGradient(lx, ly, 0, lx, ly, 9 * u); gr.addColorStop(0, "rgba(255,255,245,1)"); gr.addColorStop(0.35, "rgba(240,248,255,0.75)"); gr.addColorStop(1, "rgba(220,235,255,0)"); g.fillStyle = gr; g.beginPath(); g.arc(lx, ly, 9 * u, 0, 7); g.fill(); }
      g.fillStyle = lit ? "#ffffff" : "#c9b98a"; g.beginPath(); g.arc(lx, ly, 1.5 * u, 0, 7); g.fill();
      // os quatro dedos: saem da borda de fora e deitam sobre as costas do aparelho (pontas arredondadas, unha clarinha)
      for (let k = 0; k < 4; k++) {
        const fy = -ph * 0.02 + k * 4.6 * u, fl = (k === 3 ? 6.5 : 9) * u, fx1 = pw / 2 + 1.5 * u, fx0 = fx1 - fl;
        g.fillStyle = sk; g.strokeStyle = INK; g.lineWidth = 1.5 * u;
        g.beginPath(); g.roundRect(fx0, fy, fl + 2.5 * u, 4.2 * u, 2.1 * u); g.fill(); g.stroke();
        g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.ellipse(fx0 + 2.2 * u, fy + 2.1 * u, 1.2 * u, 1.0 * u, 0, 0, 7); g.fill();
      }
      g.restore();
    } else if (Array.isArray(prop) && prop[0] === "keys") {
      // a argola enganchada no indicador (o dedo passa POR DENTRO dela), as duas chaves penduradas balançando e um brilho
      const g = p.g, sway = prop[1], glint = prop[2], sk = skinHand(o);
      const rx = hx + 2 * u, ry = hy + 6 * u;
      g.save(); g.translate(rx, ry); g.rotate(sway * 0.35);
      g.strokeStyle = "#c9ccd2"; g.lineWidth = 2.2 * u; g.beginPath(); g.arc(0, 4 * u, 6.5 * u, Math.PI * 0.9, Math.PI * 2.1); g.stroke();   // metade de trás da argola
      for (const [a, L] of [[0.28, 24], [-0.22, 20]] as const) { g.save(); g.translate(0, 10 * u); g.rotate(a);
        g.fillStyle = "#e0b64a"; g.strokeStyle = INK; g.lineWidth = 1.4 * u; g.beginPath(); g.arc(0, 3.5 * u, 4.2 * u, 0, 7); g.fill(); g.stroke();
        g.beginPath(); g.rect(-1.6 * u, 7 * u, 3.2 * u, L * u * 0.62); g.fill(); g.stroke();
        for (let k = 0; k < 3; k++) { g.beginPath(); g.rect(1.6 * u, (10 + k * 3.6) * u, 2.4 * u, 1.8 * u); g.fill(); g.stroke(); }
        g.restore(); }
      g.restore();
      p.ell(hx, hy, 6.2 * u, 5.4 * u, sk, 1.8 * u);                                     // a mão fechada
      p.ell(hx + 3.5 * u, hy + 4.5 * u, 2.6 * u, 3.6 * u, sk, 1.4 * u);                   // o indicador dobrado
      g.save(); g.translate(rx, ry); g.rotate(sway * 0.35); g.strokeStyle = "#c9ccd2"; g.lineWidth = 2.2 * u;
      g.beginPath(); g.arc(0, 4 * u, 6.5 * u, Math.PI * 0.1, Math.PI * 0.9); g.stroke(); g.restore();          // metade da frente da argola, por cima do dedo
      if (glint > 0) { g.save(); g.translate(rx + 4 * u, ry + 20 * u); g.fillStyle = `rgba(255,255,240,${glint})`; g.beginPath();
        for (let k = 0; k < 8; k++) { const a = (k * Math.PI) / 4, r = k % 2 ? 1.2 * u : 6 * u; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.fill(); g.restore(); }
    } else if (Array.isArray(prop)) {
      const ang = rad(-70 + 105 * clamp(prop[1], 0, 1));
      const Rh = (pts: P2[]) => rotPts(pts, ang, hx, hy);
      p.band(Rh([[hx, hy + 12 * u], [hx, hy - 44 * u]]), "#8a5a34", 5 * u, 1.5 * u, "round");
      p.poly(Rh([[hx - 12 * u, hy - 58 * u], [hx + 20 * u, hy - 58 * u], [hx + 20 * u, hy - 42 * u], [hx - 12 * u, hy - 42 * u]]), "#7d848c", 2.2 * u);
      p.dot(hx, hy, 5.5 * u);
    }
  }
  if (o.machete && (mode === "stand" || mode === "march" || mode === "stroll")) { const [mx, my] = arms[arms.length - 1].pts[2]; machete(p, mx, my, u, HH, 1); }
  if (prop === "shako") { // carried by the left hand
    const [hx, hy] = arms[0].pts[2];
    p.poly([[hx - 14 * u, hy + 3 * u], [hx + 14 * u, hy + 3 * u], [hx + 16 * u, hy + 30 * u], [hx - 16 * u, hy + 30 * u]], "#3a3d47", 2.2 * u);
    p.ell(hx, hy + 31 * u, 3.5 * u, 3.5 * u, "#2b7a4b", 1.5 * u);
    p.dot(hx, hy, 5.5 * u);
  }
  // ---- head: rotates with the body, plus its own tilt about the chin ----
  const bodyRot = p.rot;
  const Ah = A + headTilt, [cpx, cpy] = rotAbout([300, chin], rad(A), [300, hipY]);
  p.rot = Ah ? [rad(Ah), 300, chin, cpx - 300, cpy - chin] : null;
  hatBehind(p, o, H, 300, hc, light, thick, ow, false);
  const hp = blobPts(300, hc, H);
  if (o.rick) p.poly(hp, skin, 0);   // C1: cabeça chapada, sem sombra nem brilho de esfera
  else p.shadedFill(hp, skin, mul(skin, SH_SKIN), light, H.a);
  const owH = o.rick ? ow * 0.72 : ow;   // C1: contorno da cabeça na espessura da referência
  // rosto chapado e limpo (referência Ricks Clips, 05/12): o volume fica no corpo e no cabelo, nunca na pele do rosto
  p.inkRing(hp, owH, thick);
  hatOn(p, o, hp, H, 300, hc, light, seed, facing, false);
  const brim = !!o.hat && o.hat !== "hair" && o.hat !== "bonnet" && o.hat !== "cap";
  if (opts.back) {   // a nuca: as orelhas dos lados e uma dobra de pele em cima do pescoço
    // v2 (02/12): visto por trás a cabeça fica na contraluz da tela: miolo na sombra e só a borda acesa (não lê como rosto vazio)
    const hin = hp.map(([x, y]) => [300 + (x - 300) * 0.86, hc + 0.03 * HH + (y - hc) * 0.88] as P2);
    p.shadedFill(hin, shade(mul(skin, SH_SKIN), 0.62), shade(mul(skin, SH_SKIN), 0.45), light, H.a);
    for (const sd of [-1, 1]) p.ell(300 + sd * 0.95 * H.a, hc + 0.06 * HH, 0.075 * W, 0.12 * W, mul(skin, SH_SKIN), 2.4 * u);
    p.stroke([[300 - 0.16 * W, hc + 0.36 * HH], [300, hc + 0.39 * HH], [300 + 0.16 * W, hc + 0.36 * HH]], 1.8 * u, INK);
  } else faceFront(p, 300, hc, W, expr, facing, look, lid, brim, skin, o.moustache, o.build === "stout", talk, o.mask);
  // V35: mão acima do queixo (na boca, no ombro sob o cabelo) fica na frente da cabeça: redesenha o antebraço e a mão por cima
  p.rot = bodyRot;
  if (!opts.back) for (const a of arms) if (a.front && a.pts[2][1] < chin + 0.06 * HH) {
    const c = curve(a.pts[0], a.pts[1], a.pts[2]), fa = c.slice(Math.floor(c.length * 0.7));
    if (o.rick) { p.stroke(fa, 3 * u, "#2a2224"); p.dot(a.pts[2][0], a.pts[2][1], 4.4 * u, "#2a2224"); continue; }
    p.stroke(fa, 12 * u, INK); p.stroke(fa, 8.4 * u, armCol); p.dot(a.pts[2][0], a.pts[2][1], 8 * u, INK); p.dot(a.pts[2][0], a.pts[2][1], 5.8 * u, skinHand(o));
  }
  p.rot = null;
};

export type SideOpts = {
  phase?: number; expr?: Expr; mode?: "march" | "stand" | "swing" | "push"; blink?: boolean | number; stomp?: number; pose?: number;
  /** step length as a multiple of 0.8 m (370 units): matches 1.6 m/s at 2 steps/s; scale by the view's foreshortening */
  stride?: number; light?: number; seed?: number;
  /** push mode: where the hands land at pose 1, in final canvas units (e.g. the swing kid's back) */
  hand?: [number, number];
};

/** two-bone leg, knee bending forward (+x) */
const ik = (hip: P2, ank: P2, l1: number, l2: number): P2 => {
  const dx = ank[0] - hip[0], dy = ank[1] - hip[1], d = clamp(Math.hypot(dx, dy), 1, l1 + l2 - 0.01);
  const A = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), k = Math.atan2(dy, dx) - A;
  return [hip[0] + l1 * Math.cos(k), hip[1] + l1 * Math.sin(k)];
};

/** hip height of the seated kid in `swing` mode (design units); swingKid seats the torso bottom on the plank */
const SWING_HIP = 733;

/** side view facing screen-right; march footfalls land at phase 0 (near foot) and 0.5 (far foot), like the front view.
 *  The stance foot is planted: it slides back at exactly the walking speed while the hip rises and falls over it. */
export const bodySide = (p: Pen, o: Outfit, opts: SideOpts) => {
  const { phase = 0, expr = "neutral", mode = "march", blink = false, stomp = 1, pose = 0, stride = 1, light = DEF_LIGHT, seed = 1 } = opts;
  const Bd = BUILD[o.build ?? "adult"], skin = o.skin ?? SKIN, two = Math.PI * 2, lid = lidOf(blink);
  const H: Blob = { ...headBlob(seed, Bd.a, 1), asym: 0.12, rot: rad(3 + 3 * (rnd(seed, 7) - 0.5)) };
  const W = 2 * H.a, HH = 2 * H.b, u = W / 100, sole = 975, ankY = sole - 4 * u;
  const thick = thickAngle(light), ow = 6.2 * u;
  const legLen = (Bd.legs + 0.12) * HH - 4 * u, l1 = legLen / 2, l2 = legLen / 2;
  const nearCol = mix(o.pants, INK, 0.55), farCol = mix(o.pants, INK, 0.75), footCol = o.boots;
  type LegS = { ank: P2; pitch: number; near: boolean };
  const legs: LegS[] = [];
  let hipY = ankY - legLen * 0.995, lean = 0, nearFwd = 0;
  if (mode === "march") {
    const S = 370 * stride, liftH = Math.max(22, 40 + 70 * (stomp - 1));
    const st = (ph: number) => {
      const c = (((phase + ph) % 1) + 1) % 1;
      if (c < 0.5) { const s = c / 0.5; return { x: S / 2 - S * s, h: 0, stance: true, s }; }
      const s = (c - 0.5) / 0.5; // swing: cycloid in world space, so the foot leaves and lands at zero ground speed
      return { x: -S / 2 + S * s - (S / Math.PI) * Math.sin(2 * Math.PI * s), h: liftH * Math.sin(Math.PI * s), stance: false, s };
    };
    const nL = st(0), fL = st(0.5), stance = nL.stance ? nL : fL;
    const Leff = legLen * (1 - 0.035 * Math.sin(Math.PI * stance.s));
    hipY = ankY - Math.sqrt(Math.max(1, Leff * Leff - stance.x * stance.x));
    for (const [L, near] of [[fL, false], [nL, true]] as const)
      legs.push({ ank: [300 + L.x, ankY - L.h], pitch: L.stance ? 0 : rad(35 * Math.sin(Math.PI * L.s) * (1 - 1.6 * L.s)), near });
    lean = 4 + 3 * Math.cos(2 * two * phase); // 7 deg at contact, 1 deg at passing
    nearFwd = nL.x / (S / 2);
  } else if (mode === "push") {
    hipY = ankY - 0.87 * legLen;
    legs.push({ ank: [300 - 0.5 * legLen, ankY], pitch: rad(-8), near: false }, { ank: [300 + 0.32 * legLen, ankY], pitch: 0, near: true });
    lean = 14 * pose;
  } else if (mode === "swing") {
    hipY = SWING_HIP;
    const a = rad(60 * pose);
    for (const [dx, near] of [[-6, false], [0, true]] as const) {
      const knee: P2 = [300 + l1 * 0.98 + dx * u, hipY + 6 * u];
      legs.push({ ank: [knee[0] + l2 * Math.sin(a), knee[1] + l2 * Math.cos(a)], pitch: -a * 0.5, near });
    }
  } else {
    legs.push({ ank: [300 - 4 * u, ankY], pitch: 0, near: false }, { ank: [300 + 4 * u, ankY], pitch: 0, near: true });
  }
  const torsoBot = hipY + 0.12 * HH, chin = torsoBot - Bd.torso * HH, hc = chin - H.b, crown = hc - H.b, hip: P2 = [300, hipY];
  p.rot = null;
  for (const L of legs) {
    const knee = mode === "swing" ? ([300 + l1 * 0.98 + (L.near ? 0 : -6 * u), hipY + 6 * u] as P2) : ik(hip, L.ank, l1, l2);
    const hp0: P2 = [300 + (L.near ? 0 : -5 * u), hipY];
    p.stroke([hp0, knee, L.ank], 5.8 * u, L.near ? nearCol : farCol);
    const c = Math.cos(L.pitch), s = Math.sin(L.pitch);
    footStroke(p, [L.ank[0] - 3 * u * c, L.ank[1] - 3 * u * s], [L.ank[0] + 13 * u * c, L.ank[1] + 13 * u * s + 0.5 * u],
      7.5 * u, L.near ? footCol : footCol === INK ? INK : shade(footCol, 0.82));
  }
  // ---- upper body leans about the hip ----
  p.rot = lean ? [rad(lean), 300, hipY] : null;
  const T: Blob = { a: (o.build === "stout" ? 0.36 : 0.31) * W, b: 0.5 * (torsoBot - (chin - 0.25 * HH)), nTop: 2.2, nBot: 2.5, egg: 0.1, asym: 0.06,
    rot: 0, noise: 0.006, seed: seed + 7 };
  const tcx = 300 + 2 * u, tcy = torsoBot - T.b, tp = blobPts(tcx, tcy, T);
  const armCol = mix(o.jacket, INK, 0.5), farArm = mix(o.jacket, INK, 0.68);
  const S: P2 = [tcx + 0.05 * T.a, chin + 0.14 * HH], aLen = 0.95 * HH;
  const swingArm = (ang: number): [P2, P2, P2] => {
    const e: P2 = [S[0] + Math.sin(ang) * aLen * 0.5, S[1] + Math.cos(ang) * aLen * 0.5], a2 = ang + rad(16) * Math.sign(ang || 1);
    return [S, e, [e[0] + Math.sin(a2) * aLen * 0.5, e[1] + Math.cos(a2) * aLen * 0.5]];
  };
  const rifle = !!o.rifle && (mode === "march" || mode === "stand");
  const B0: P2 = [tcx + 0.72 * T.a, chin + 0.58 * HH], B1: P2 = [tcx - 0.95 * T.a - 22 * u, crown - 0.4 * HH];
  let near: [P2, P2, P2], far: [P2, P2, P2] | null;
  if (mode === "swing") { near = [S, [S[0] + 12 * u, S[1] - 0.16 * HH], [300 + 6 * u, chin - 0.3 * HH]]; far = [S, [S[0] + 8 * u, S[1] - 0.18 * HH], [300 + 2 * u, chin - 0.36 * HH]]; }
  else if (mode === "push") {
    const reach = 0.55 * HH + 0.45 * HH * pose;
    let hN: P2 = [S[0] + reach, S[1] + 0.06 * HH];
    if (opts.hand) {
      // target is in final canvas units; the arm is drawn inside the lean rotation, so undo it
      const th = -rad(lean), dx = opts.hand[0] - 300, dy = opts.hand[1] - hipY;
      const tg: P2 = [300 + dx * Math.cos(th) - dy * Math.sin(th), hipY + dx * Math.sin(th) + dy * Math.cos(th)];
      hN = [hN[0] + (tg[0] - hN[0]) * pose, hN[1] + (tg[1] - hN[1]) * pose];
    }
    near = [S, [(S[0] + hN[0]) / 2, (S[1] + hN[1]) / 2 + 0.06 * HH], hN];
    far = [S, [(S[0] + hN[0]) / 2 - 4 * u, (S[1] + hN[1]) / 2 - 0.02 * HH], [hN[0] - 6 * u, hN[1] - 0.08 * HH]];
  } else if (rifle) { near = [S, [S[0] - 4 * u, S[1] + 0.42 * HH], B0]; far = mode === "march" ? swingArm(rad(30) * nearFwd) : swingArm(0); }
  else { near = swingArm(rad(-30) * nearFwd); far = mode === "march" ? swingArm(rad(30) * nearFwd) : null; }
  if (far) { p.stroke(curve(far[0], far[1], far[2]), 5.2 * u, farArm); p.dot(far[2][0], far[2][1], 5.5 * u); }
  p.gradFill(tp, o.jacket, mul(o.jacket, SH_CLOTH), light);
  p.clip(tp, () => {
    if (o.belt) p.band([[tcx - 0.65 * T.a, chin - 0.05 * HH], [tcx + 0.75 * T.a, torsoBot - 0.1 * HH]], o.belt!, 5.5 * u, 1.8 * u);
    if (o.sash) p.band([[tcx - 1.3 * T.a, torsoBot - 0.32 * HH], [tcx + 1.3 * T.a, torsoBot - 0.32 * HH]], o.sash, 0.13 * HH, 1.8 * u);
    if (!o.dress) for (let i = 0; i < 3; i++) { const y = chin + 0.16 * HH + i * 0.24 * HH; p.dot(tcx + 0.8 * T.a, y, 3 * u, INK); p.dot(tcx + 0.8 * T.a, y, 2.2 * u, o.buttons ?? shade(o.jacket, 0.7)); }
  });
  p.inkRing(tp, ow, thick);
  if (rifle) {
    p.band([B0, B1], "#7a4b2a", 5 * u, 1.5 * u, "round");
    p.band([lerp2(B0, B1, 0.6), B1], "#8d949c", 2.4 * u, 1.2 * u, "round");
  }
  p.stroke(curve(near[0], near[1], near[2]), 5.2 * u, armCol); p.dot(near[2][0], near[2][1], 5.5 * u);
  if (o.machete && (mode === "stand" || mode === "march")) machete(p, near[2][0], near[2][1], u, HH, 1);
  // ---- head ----
  const hx = 300 + 4 * u;
  hatBehind(p, o, H, hx, hc, light, thick, ow, true);
  const hp = blobPts(hx, hc, H);
  p.shadedFill(hp, skin, mul(skin, SH_SKIN), light, H.a);
  p.inkRing(hp, ow, thick);
  hatOn(p, o, hp, H, hx, hc, light, seed, 1, true);
  const brim = !!o.hat && o.hat !== "hair" && o.hat !== "bonnet" && o.hat !== "cap";
  faceSide(p, hx, hc, W, expr, lid, brim, skin, o.moustache, o.build === "stout", o.mask);
  p.rot = null;
};

/** rope + seat + seated kid on a 700 x 2300 canvas; the pivot is design (350, 20); kid drawn at 0.92 scale */
export const swingKid = (p: Pen, o: Outfit, kick: number, expr: Expr, light = DEF_LIGHT, blink: number = 0) => {
  const rope = 1830, k = 1.1, HH = 2 * headBlob(5, BUILD[o.build ?? "adult"].a, 1).b;
  // two ropes from the pivot to the ends of a wide plank, the kid framed between them: a single rope behind the kid
  // ended at the cap and read as a hanging. Far rope behind the kid, near rope drawn over (clear of the face).
  const seat = rope + 18, x0 = 150, x1 = 550;
  p.line([[350, 20], [x0 + 16, seat + 4]], "#a07a4c", 10);
  p.poly(rrect(x0, seat, x1, seat + 36, 10), "#b5653f", 9);
  const g = p.g;
  g.save();
  g.translate(350 - 300 * k, rope + 18 - (SWING_HIP + 0.12 * HH) * k);
  g.scale(k, k);
  bodySide(new Pen(g), o, { expr, mode: "swing", pose: kick, light, seed: 5, blink });
  g.restore();
  p.line([[350, 20], [x1 - 16, seat + 4]], "#a07a4c", 10);
};

// ---------------- effects ----------------
export const fxNote = (p: Pen, kind: number, col = "#1f2a44") => {
  p.ell(70, 200, 46, 34, col, 8, 0, 360, -20);
  p.stroke([[110, 190], [110, 40]], 14);
  if (kind === 0) p.poly([[110, 40], [170, 70], [170, 110], [110, 82]], col, 8);
  else {
    p.ell(150, 170, 40, 30, col, 8, 0, 360, -20);
    p.stroke([[186, 160], [186, 20]], 14);
    p.poly([[110, 40], [186, 20], [186, 50], [110, 70]], col, 8);
  }
};

/** spark / impact star on a 500 x 500 canvas; t in 0..1 */
export const fxBurst = (p: Pen, t: number, col = "#fff3b0", rays = 10, r0 = 40, r1 = 230) => {
  const c = 250, e = 1 - (1 - t) ** 3;
  for (let i = 0; i < rays; i++) {
    const a = rad((i * 360) / rays + 7 * (i % 2)), ra = r0 + (r1 - r0) * e * (0.75 + 0.25 * (i % 2));
    p.poly([[c + r0 * 0.5 * Math.cos(a + 0.18), c + r0 * 0.5 * Math.sin(a + 0.18)], [c + ra * Math.cos(a), c + ra * Math.sin(a)],
      [c + r0 * 0.5 * Math.cos(a - 0.18), c + r0 * 0.5 * Math.sin(a - 0.18)]], col, Math.max(3, 8 * (1 - t)));
  }
  if (t < 0.5) p.ell(c, c, r0 * (1.4 - t), r0 * (1.4 - t), WHITE, 8);
};

/** water splash crown on an 800 x 800 canvas; t in 0..1 */
export const fxSplash = (p: Pen, t: number) => {
  const c = 400, size = 800, rise = Math.sin(Math.min(1, t * 1.3) * Math.PI);
  const blue = "#bfe8ff", deep = "#6cc0f0";
  if (rise > 0.02) {
    const pts: P2[] = [];
    for (let i = 0; i < 19; i++) {
      const h = (i % 2 ? 260 : 130) * rise * (0.7 + 0.3 * Math.sin(i * 1.7));
      pts.push([c - 330 + (660 * i) / 18, size - 120 - h]);
    }
    p.poly([...pts, [c + 330, size - 90], [c - 330, size - 90]], blue, 10);
    p.ell(c, size - 100, 360, 46, deep, 10);
  }
  for (let i = 0; i < 8; i++) {
    const a = rad(200 + i * 18), d = 120 + 380 * t, y = size - 160 + d * Math.sin(a) + 520 * t * t, r = 26 * (1 - t) + 6;
    if (t > 0.08 && y < size - 40) p.ell(c + d * Math.cos(a), y, r, r * 1.25, blue, 7);
  }
};

/** dust puff on a 300 x 300 canvas; t in 0..1 */
export const fxPuff = (p: Pen, t: number) => {
  for (let i = 0; i < 5; i++) {
    const a = rad(160 + i * 55), d = 40 + 70 * t, r = (34 + 20 * (i % 2)) * (1 - 0.6 * t);
    p.ell(150 + d * Math.cos(a), 180 + d * 0.45 * Math.sin(a), r, r * 0.8, `rgba(238,225,205,${(1 - t).toFixed(3)})`, 0);
  }
};

/** circling stars on a 420 x 210 canvas */
export const fxStars = (p: Pen, t: number) => {
  for (let i = 0; i < 4; i++) {
    const a = t * Math.PI * 2 + (i * Math.PI) / 2, x = 210 + 150 * Math.cos(a), y = 110 + 40 * Math.sin(a), pts: P2[] = [];
    for (let k = 0; k < 10; k++) { const r = k % 2 ? 14 : 34, b = rad(k * 36 - 90); pts.push([x + r * Math.cos(b), y + r * Math.sin(b)]); }
    p.poly(pts, "#ffd84a", 6);
  }
};

/** three jittering strain ticks on a 300 x 300 canvas */
export const fxCreak = (p: Pen, t: number) => {
  const j = 6 * Math.sin(t * 40);
  for (const a of [-30, 0, 30]) {
    const b = rad(a - 90);
    p.stroke([[150 + 70 * Math.cos(b) + j, 230 + 70 * Math.sin(b)], [150 + 100 * Math.cos(b) + 10 + j, 230 + 100 * Math.sin(b)],
      [150 + 130 * Math.cos(b) + j, 230 + 130 * Math.sin(b)]], 10);
  }
};

/** flat water ring (drawn top-down) on a 600 x 600 canvas; t in 0..1 */
export const fxRing = (p: Pen, t: number) => {
  // thin light water rings (white crest, pale blue trailing rings), thinning as they spread
  const g = p.g;
  for (let k = 0; k < 3; k++) {
    const u = t - k * 0.22;
    if (u <= 0 || u >= 1) continue;
    g.beginPath(); g.ellipse(300, 300, 60 + 230 * u, 60 + 230 * u, 0, 0, Math.PI * 2);
    g.strokeStyle = k === 0 ? "#f6fcff" : "#cfe8fa"; g.lineWidth = 9 * (1 - u) + 3; g.stroke();
  }
};

/** text-free sign on a 700 x 520 canvas: "no marching in step on the bridge". A bridge (deck + arch + piers), four
 *  identical pairs of marching legs in the same stride (in step), a bold red X over all of it. */
export const fxSign = (p: Pen) => {
  const g = p.g, RED = "#d42f2f";
  p.poly(rrect(14, 14, 686, 506, 40), "#f6ecd2", 0);
  p.poly(rrect(14, 14, 686, 506, 40), null, 14);
  // bridge: deck, stone arch underneath, two piers
  p.poly(rrect(70, 352, 630, 384, 8), "#8a5a3a", 9);
  g.beginPath(); g.moveTo(112, 470); g.quadraticCurveTo(350, 300, 588, 470);
  g.strokeStyle = INK; g.lineWidth = 16; g.lineCap = "round"; g.stroke();
  for (const x of [88, 612]) p.poly(rrect(x - 16, 384, x + 16, 470, 4), "#8a5a3a", 9);
  // four identical soldiers' legs mid-stride: same leg forward on every one = in step
  for (const x of [150, 278, 406, 534]) {
    p.poly(rrect(x - 30, 150, x + 30, 214, 14), "#357650", 9);                  // coat hem
    p.stroke([[x - 8, 210], [x + 34, 262], [x + 46, 338]], 15, INK);           // front leg
    p.stroke([[x + 6, 210], [x - 12, 274], [x - 36, 336]], 15, INK);           // back leg
    p.poly(rrect(x + 30, 330, x + 74, 350, 9), INK, 0);                          // boots point forward
    p.poly(rrect(x - 52, 328, x - 8, 348, 9), INK, 0);
  }
  // big red X
  for (const [a, b] of [[[96, 70], [604, 452]], [[604, 70], [96, 452]]] as [[number, number], [number, number]][]) {
    p.stroke([a, b], 58, "#ffffff");
    p.stroke([a, b], 42, RED);
  }
};

/** soft cartoon cloud on a 600 x 300 canvas */
export const fxCloud = (p: Pen, seed: number) => {
  const blobs: [number, number, number][] = [[150, 190, 80], [250, 150, 105], [360, 160, 95], [450, 195, 70], [300, 210, 90]];
  for (const [x, y, r] of blobs) p.ell(x + ((seed * 37) % 20) - 10, y, r, r * 0.8, "#ffffff", 0);
  p.ell(300, 235, 230, 40, "#ffffff", 0);
};

/** cast shadow on a 128 x 256 canvas: dark soft contact pool at the feet (y 205) and a softer tail that runs up the
 *  canvas = away from the sun, fading with distance; multiply colour (sRGB-encoded linear ratio), white = no change */
export const fxShadow = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 256);
  g.save(); g.filter = "blur(9px)";
  const lg = g.createLinearGradient(0, 205, 0, 22);
  lg.addColorStop(0, mix(col, WHITE, 0.08)); lg.addColorStop(0.55, mix(col, WHITE, 0.3)); lg.addColorStop(1, mix(col, WHITE, 0.85));
  g.fillStyle = lg;
  g.beginPath(); g.moveTo(40, 205); g.bezierCurveTo(36, 120, 46, 50, 64, 30); g.bezierCurveTo(82, 50, 92, 120, 88, 205); g.closePath(); g.fill();
  g.fillStyle = col; g.beginPath(); g.ellipse(64, 205, 30, 17, 0, 0, Math.PI * 2); g.fill();
  g.restore();
};

/** tight contact shadow right under the feet on a 128 x 128 canvas: dark core, short fall-off (multiply colour) */
export const fxContact = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 128);
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [r, k] of [[0, 0], [0.32, 0.02], [0.5, 0.22], [0.66, 0.58], [0.82, 0.88], [1, 1]] as const) gr.addColorStop(r, mix(col, WHITE, k));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
};

/** floating wooden plank, side-on, on a 320 x 110 canvas */
export const fxPlank = (p: Pen) => {
  p.poly(rrect(14, 30, 306, 78, 10), "#a8744a", 9);
  p.line([[40, 46], [150, 44], [270, 50]], "#7d5234", 4);
  p.line([[60, 62], [200, 64], [284, 60]], "#7d5234", 4);
  p.dot(36, 54, 5, INK); p.dot(284, 54, 5, INK);
};

/** floating marching drum (no text) on a 260 x 240 canvas: white shell, red hoops, ink zig-zag cord */
export const fxDrum = (p: Pen) => {
  p.poly(rrect(40, 70, 220, 190, 16), "#f1ece0", 9);
  p.poly(rrect(32, 58, 228, 86, 12), "#c9373a", 8);
  p.poly(rrect(32, 176, 228, 204, 12), "#c9373a", 8);
  p.line([[52, 88], [82, 172], [112, 88], [142, 172], [172, 88], [202, 172]], INK, 6);
  p.ell(130, 58, 98, 18, "#f7f3ea", 8);
};

/** soft ground contact blob on a 128 x 128 canvas, multiply colour (sRGB-encoded linear ratio) in the centre */
export const fxBlob = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 128);
  // soft contact shadow: flat core, then a long smooth (roughly gaussian) fall-off to white = no change
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [r, k] of [[0, 0], [0.5, 0.04], [0.64, 0.18], [0.76, 0.42], [0.87, 0.72], [0.95, 0.92], [1, 1]] as const) gr.addColorStop(r, mix(col, WHITE, k));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
};
