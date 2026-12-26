// @ts-nocheck
// Texturas pintadas em canvas (rosto, roupas, pintura do jarro). Tudo é bitmap com mapa normal/rugosidade de
// verdade (Poly Haven CC0) por cima; aqui só fica o desenho que no pipeline atual vem do look.glsl.
import * as THREE from 'three';

const mk = (w, h) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return [c, c.getContext('2d')];
};

// ruído de valor simples, determinístico
const hash = (x, y) => {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
};
const vnoise = (x, y) => {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
export const fbm = (x, y) => {
  let s = 0, a = 0.5;
  for (let i = 0; i < 5; i++) {
    s += a * vnoise(x, y);
    x *= 2.03;
    y *= 2.03;
    a *= 0.5;
  }
  return s;
};

const tex = (c, srgb = true, wrap = THREE.RepeatWrapping) => {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = wrap;
  t.wrapT = THREE.ClampToEdgeWrapping;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
};

// ---------------------------------------------------------------- jarro (mesmo desenho do jarPaint do look.glsl)
export function jarTexture() {
  const W = 2048, H = 1024;
  const [c, g] = mk(W, H);
  const img = g.createImageData(W, H);
  const d = img.data;
  const sat = (x) => Math.max(0, Math.min(1, x));
  const ss = (a, b, x) => {
    const t = sat((x - a) / (b - a));
    return t * t * (3 - 2 * t);
  };
  for (let j = 0; j < H; j++) {
    const h = (1 - j / (H - 1)) * 1.6; // altura no jarro (m)
    for (let i = 0; i < W; i++) {
      const az = (i / W) * Math.PI * 2 - Math.PI;
      let a = [0.7, 0.38, 0.24].map((x, k) => x + ([0.86, 0.54, 0.32][k] - x) * ss(0, 0.9, h));
      const n1 = 0.88 + 0.16 * fbm(az * 2 + 10, h * 3);
      a = a.map((x) => x * n1);
      const age = 0.35 * ss(0.55, 0.8, fbm(az * 3.1 + 7, h * 5 + 7));
      a = a.map((x, k) => x + ([0.58, 0.4, 0.34][k] - x) * age);
      const v = (h - 0.52) / 0.3;
      let m = 0;
      if (v > -0.12 && v < 1.12) {
        const u = (az * 12) / 6.2832;
        const fu = u - Math.floor(u) - 0.5;
        const dia = Math.abs(fu) * 2 + Math.abs(v - 0.5) * 2;
        const line = (x, w) => 1 - ss(w * 0.6, w, x);
        const sym = line(Math.abs(dia - 0.62), 0.07) + (dia < 0.22 ? 1 : 0);
        const fr = (x) => x - Math.floor(x);
        const tri = Math.abs(fr(u * 2) * 2 - 1);
        const zig = line(Math.abs(v - (0.08 + 0.06 * tri)), 0.022) + line(Math.abs(v - (0.92 - 0.06 * tri)), 0.022);
        const brd = line(Math.abs(v + 0.06), 0.02) + line(Math.abs(v - 1.06), 0.02);
        m = sat(sym + zig + brd) * (0.55 + 0.45 * ss(0.3, 0.6, fbm(az * 6, h * 14)));
      }
      a = a.map((x, k) => x + ([0.26, 0.14, 0.16][k] - x) * m);
      const v2 = Math.abs((h - 1.02) / 0.05);
      const sh = v2 < 0.5 ? 0.8 : 0;
      a = a.map((x, k) => x + ([0.3, 0.16, 0.17][k] - x) * sh);
      const cr = Math.abs(fbm(az * 1.7 + 3, h * 2.3 + 3) - 0.5);
      const crk = (cr < 0.01 ? 1 : 0) * ss(0.55, 0.7, fbm(az * 0.9 + 11, h * 0.8 + 11));
      a = a.map((x, k) => x + ([0.3, 0.18, 0.2][k] - x) * crk * 0.9);
      const o = (j * W + i) * 4;
      d[o] = 255 * sat(a[0]);
      d[o + 1] = 255 * sat(a[1]);
      d[o + 2] = 255 * sat(a[2]);
      d[o + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  return tex(c);
}

// ---------------------------------------------------------------- roupas (u = volta no corpo, frente em u=0,5)
export function outfitTexture(style) {
  const W = 1024, H = 1024;
  const [c, g] = mk(W, H);
  // v (0 embaixo .. 1 em cima) -> y do canvas
  const Y = (v) => (1 - v) * H;
  const X = (u) => u * W;
  if (style === 'waiter') {
    g.fillStyle = '#f4efe8';
    g.fillRect(0, 0, W, H);
    // V escuro do colete/camisa até o meio do peito
    g.fillStyle = '#1d1b2e';
    g.beginPath();
    g.moveTo(X(0.36), Y(1.0));
    g.lineTo(X(0.5), Y(0.42));
    g.lineTo(X(0.64), Y(1.0));
    g.closePath();
    g.fill();
    // frisos vermelhos ao lado da carreira de botões
    g.strokeStyle = '#c4202a';
    g.lineWidth = 7;
    for (const du of [-0.018, 0.018]) {
      g.beginPath();
      g.moveTo(X(0.5 + du), Y(0.86));
      g.lineTo(X(0.5 + du), Y(0.06));
      g.stroke();
    }
    g.strokeStyle = '#1d1b2e';
    g.lineWidth = 5;
    g.beginPath();
    g.moveTo(X(0.5), Y(0.42));
    g.lineTo(X(0.5), Y(0.03));
    g.stroke();
    // botões dourados
    g.fillStyle = '#d9a72a';
    for (let k = 0; k < 6; k++) {
      g.beginPath();
      g.arc(X(0.5), Y(0.38 - k * 0.06), 9, 0, Math.PI * 2);
      g.fill();
    }
    // bolsos (fendas) e barra escura
    g.lineWidth = 6;
    for (const u of [0.37, 0.63]) {
      g.beginPath();
      g.moveTo(X(u - 0.045), Y(0.33));
      g.lineTo(X(u + 0.045), Y(0.33));
      g.stroke();
    }
    g.fillStyle = '#1d1b2e';
    g.fillRect(0, Y(0.05), W, H * 0.05);
    g.setLineDash([10, 8]);
    g.strokeStyle = '#b8b2c2';
    g.lineWidth = 3;
    g.beginPath();
    g.moveTo(0, Y(0.08));
    g.lineTo(W, Y(0.08));
    g.stroke();
  } else if (style === 'swept') {
    g.fillStyle = '#8e2a7e';
    g.fillRect(0, 0, W, H);
    // faixa clara + faixa dourada em diagonal (ombro direito do boneco -> quadril esquerdo)
    const band = (off, w, col) => {
      g.fillStyle = col;
      g.beginPath();
      g.moveTo(X(0.3 + off), Y(1.05));
      g.lineTo(X(0.3 + off + w), Y(1.05));
      g.lineTo(X(0.68 + off + w), Y(0.12));
      g.lineTo(X(0.68 + off), Y(0.12));
      g.closePath();
      g.fill();
    };
    band(-0.075, 0.05, '#f1d6e0');
    band(-0.01, 0.06, '#f2b21e');
    // cinto vermelho-castanho com friso dourado
    g.fillStyle = '#a2351f';
    g.fillRect(0, Y(0.16), W, H * 0.1);
    g.fillStyle = '#f2b21e';
    g.fillRect(0, Y(0.17), W, H * 0.012);
  } else {
    g.fillStyle = '#ffffff';
    g.fillRect(0, 0, W, H);
  }
  // trama leve do tecido
  const img = g.getImageData(0, 0, W, H);
  for (let j = 0; j < H; j++)
    for (let i = 0; i < W; i++) {
      const o = (j * W + i) * 4;
      const n = 0.94 + 0.08 * fbm(i / 60, j / 60);
      img.data[o] *= n;
      img.data[o + 1] *= n;
      img.data[o + 2] *= n;
    }
  g.putImageData(img, 0, 0);
  return tex(c);
}

// ---------------------------------------------------------------- rosto (projeção frontal na cabeça)
export function faceTexture(skin, cheek, expression) {
  const S = 1024;
  const [c, g] = mk(S, S);
  g.fillStyle = skin;
  g.fillRect(0, 0, S, S);
  // coordenadas locais da cabeça (x -0,55..0,55; y -0,525..0,525) -> canvas
  const P = (x, y) => [(0.5 + x / 1.1) * S, (1 - (0.5 + y / 1.05)) * S];
  const ink = '#251533';
  // bochechas
  for (const d of [-1, 1]) {
    const [cx, cy] = P(d * 0.3, -0.19);
    const gr = g.createRadialGradient(cx, cy, 0, cx, cy, S * 0.14);
    gr.addColorStop(0, cheek + 'aa');
    gr.addColorStop(1, cheek + '00');
    g.fillStyle = gr;
    g.fillRect(cx - S * 0.15, cy - S * 0.15, S * 0.3, S * 0.3);
  }
  g.lineCap = 'round';
  g.lineJoin = 'round';
  g.strokeStyle = ink;
  g.fillStyle = ink;
  const ex = expression;
  if (ex === 'squint') {
    g.lineWidth = S * 0.024;
    for (const d of [-1, 1]) {
      const [x0, y0] = P(d * 0.23, 0.1);
      const [x1, y1] = P(d * 0.11, 0.04);
      const [x2, y2] = P(d * 0.23, -0.02);
      g.beginPath();
      g.moveTo(x0, y0);
      g.lineTo(x1, y1);
      g.lineTo(x2, y2);
      g.stroke();
    }
    // boca aberta (rindo)
    const [mx, my] = P(0, -0.2);
    g.beginPath();
    g.ellipse(mx, my, S * 0.045, S * 0.06, 0, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = '#d55a62';
    g.beginPath();
    g.ellipse(mx, my + S * 0.02, S * 0.024, S * 0.022, 0, 0, Math.PI * 2);
    g.fill();
  } else if (ex === 'blink') {
    g.lineWidth = S * 0.016;
    for (const d of [-1, 1]) {
      const [x, y] = P(d * 0.16, 0.03);
      g.beginPath();
      g.arc(x, y - S * 0.01, S * 0.04, 0.15 * Math.PI, 0.85 * Math.PI);
      g.stroke();
    }
    const [mx, my] = P(0, -0.19);
    g.beginPath();
    g.moveTo(mx - S * 0.04, my);
    g.lineTo(mx + S * 0.04, my);
    g.stroke();
  } else {
    // olhos redondos com contorno, íris e brilho (determined/neutral)
    for (const d of [-1, 1]) {
      const [x, y] = P(d * 0.175, 0.05);
      g.fillStyle = '#ffffff';
      g.beginPath();
      g.ellipse(x, y, S * 0.064, S * 0.07, 0, 0, Math.PI * 2);
      g.fill();
      g.lineWidth = S * 0.016;
      g.strokeStyle = ink;
      g.stroke();
      g.fillStyle = ink;
      g.beginPath();
      g.arc(x + d * S * 0.008, y - S * 0.004, S * 0.027, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = '#ffffff';
      g.beginPath();
      g.arc(x + d * S * 0.006 + S * 0.008, y - S * 0.014, S * 0.007, 0, Math.PI * 2);
      g.fill();
      // sobrancelha
      g.strokeStyle = ink;
      g.lineWidth = S * 0.02;
      const tilt = ex === 'determined' ? (d < 0 ? -0.03 : 0.0) : 0.0;
      const [b0x, b0y] = P(d * 0.25, 0.185);
      const [b1x, b1y] = P(d * 0.1, 0.19 - tilt);
      g.beginPath();
      g.moveTo(b0x, b0y);
      g.lineTo(b1x, b1y);
      g.stroke();
    }
    g.lineWidth = S * 0.019;
    const [mx, my] = P(0, -0.16);
    g.beginPath();
    if (ex === 'determined') g.arc(mx, my - S * 0.04, S * 0.06, 0.22 * Math.PI, 0.78 * Math.PI);
    else {
      g.moveTo(mx - S * 0.035, my);
      g.quadraticCurveTo(mx, my + S * 0.012, mx + S * 0.035, my);
    }
    g.stroke();
  }
  return tex(c, true, THREE.ClampToEdgeWrapping);
}
