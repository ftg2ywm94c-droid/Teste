// @ts-nocheck
// Sombreamento dos bonecos portado do model.frag.glsl da animation-engine (rodada 2 do piloto):
// rosto com luz lateral em dois tons (keyTint/shadowTint do "dawn"), faixa de sombra do cabelo e borda escura própria;
// roupa/cabelo com dois tons arroxeado->quente; membros com o termo k>=8; borda dourada ("strip") do lado oposto à luz
// lateral, igual à engine. Contorno: casco invertido com espessura constante EM PIXELS (não afina com a distância).
import * as THREE from 'three';

export const TOON = {sun: new THREE.Vector3(-0.55, 0.62, 0.56).normalize(), gain: {value: 1.0}, sat: {value: 1.22}, rim: {value: 1.8}};

const vert = `
varying vec3 vN; varying vec3 vP; varying vec2 vUv; varying vec3 vQ;
void main(){
  vUv = uv; vQ = position;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vP = wp.xyz;
  vN = normalize(transpose(inverse(mat3(modelMatrix))) * normal);
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

const frag = `
uniform sampler2D map; uniform float hasMap; uniform vec3 tint; uniform vec3 L; uniform int kind;
uniform float gain; uniform float sat_; uniform float rimGain; uniform float rimOn; uniform float faceScaleY;
uniform float uRef; uniform vec2 uGloss; uniform float uRimRef;
uniform float uRig; uniform vec3 uBrowC; uniform vec4 uDraw; uniform vec4 uDraw2; uniform vec4 uEye; uniform vec4 uBrow; uniform vec4 uMouth; uniform vec4 uFx; uniform vec3 uCheek;
// uEye: abertura, pupila, olhar_x, olhar_y | uBrow: altura, ângulo(graus) | uMouth: abertura, largura, curva
// uFx: bochecha, lágrima, suor
float aa(float d){ float w = fwidth(d) * 0.9; return 1.0 - smoothstep(-w, w, d); }
float sdSeg(vec2 p, vec2 a, vec2 b){ vec2 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); return length(pa - ba * h); }
float dot2(vec2 v){ return dot(v, v); }
float sdHeart(vec2 p){ p.x = abs(p.x);
  if (p.y + p.x > 1.0) return sqrt(dot2(p - vec2(0.25, 0.75))) - sqrt(2.0) / 4.0;
  return sqrt(min(dot2(p - vec2(0.0, 1.0)), dot2(p - 0.5 * max(p.x + p.y, 0.0)))) * sign(p.x - p.y); }
float sdEll(vec2 p, vec2 r){ return (length(p / r) - 1.0) * min(r.x, r.y); }
vec3 drawFace(vec3 col, vec2 f, float sh){
  // Desenho do rosto pelas folhas de referência do Bruno (26/12/2026): olho oval grande com contorno grosso inteiro,
  // íris marrom grande com pupila e 2 brilhos, pálpebra pesada com área própria e linha reta; sobrancelha grossa
  // afunilada (Bézier) com assimetria; boca com interior, língua, dentes (topo, cerrados ou sorriso), brilho no lábio;
  // extras: lágrima, suor, veia de raiva, lâmpada, linhas de susto, bolha de sono, olheira, pele esverdeada.
  vec3 ink = mix(vec3(0.07, 0.05, 0.08), vec3(0.13, 0.07, 0.05), uRef);
  float W = 0.0125;
  float irisSt = uDraw.x, teethSt = uDraw.y, sym = uDraw.z, basym = uDraw.w;
  float green = uDraw2.x, bags = uDraw2.y;
  col = mix(col, col * vec3(0.80, 1.02, 0.78), green * smoothstep(0.25, -0.25, f.y));
  for (int s = -1; s <= 1; s += 2) {
    vec2 c = vec2(float(s) * 0.31, -0.19);
    float g = exp(-dot(f - c, f - c) / (0.075 * 0.075));
    col = mix(col, uCheek * sh, g * (0.06 + 0.42 * uFx.x) * (1.0 - green) * mix(1.0, 0.55, uRef));
  }
  float o = uEye.x;
  float ang = radians(uBrow.y);
  for (int s = -1; s <= 1; s += 2) {
    float sx = float(s);
    vec2 ec = mix(vec2(sx * 0.195, -0.02), vec2(sx * 0.172, -0.075), uRef);
    float rx = mix(0.114, 0.086, uRef) * (1.0 + 0.06 * smoothstep(0.75, 1.05, o)), ry = rx * mix(1.3, 1.22, uRef);
    vec2 q = f - ec;
    float lx = q.x * sx;
    // olheira
    if (bags > 0.01) col = mix(col, col * vec3(0.72, 0.66, 0.70), bags * 0.7 * aa(sdEll(q + vec2(0.0, ry * 0.95), vec2(rx * 0.9, ry * 0.32))) * (1.0 - aa(sdEll(q, vec2(rx, ry)))));
    if (o < 0.12) {                                   // fechado: arco (sorriso = para cima, demais = para baixo)
      float bend = uMouth.z > 0.3 ? 1.0 : -1.0;
      float squeeze = uBrow.x < -0.3 ? 1.0 : 0.0;     // dor: olho espremido em ">"
      float xn = clamp(q.x / rx, -1.0, 1.0);
      float yc = squeeze > 0.5 ? (abs(q.x) < rx ? 0.0 : 0.0) : bend * 0.35 * ry * (1.0 - xn * xn) - 0.1 * ry;
      float d;
      if (squeeze > 0.5) {
        vec2 tip = vec2(-sx * rx * 0.7, 0.0);
        d = min(sdSeg(q, vec2(sx * rx, 0.045), tip), sdSeg(q, vec2(sx * rx, -0.045), tip)) - W * 1.05;
      } else d = max(abs(q.y - yc) - W * 1.1, abs(q.x) - rx * 1.02);
      col = mix(col, ink, aa(d));
      if (squeeze < 0.5) for (int k = 0; k < 2; k++) {
        float ax = sx * rx * (0.70 + 0.28 * float(k));
        vec2 a0 = vec2(ax, bend * 0.35 * ry * (1.0 - pow(ax / rx, 2.0)) - 0.1 * ry);
        col = mix(col, ink, aa(sdSeg(q, a0, a0 + vec2(sx * 0.026, 0.014 - 0.01 * bend)) - W * 0.55));
      }
    } else {
      float cover = clamp((0.47 - o) / 0.40, 0.0, 0.95);
      float lidY = ry - cover * 1.9 * ry;
      float xn = clamp(q.x / rx, -1.0, 1.0);
      float yl = lidY + 0.10 * ry * (1.0 - xn * xn) * (1.0 - cover) - lx * tan(ang) * 0.5 * cover;
      if (cover < 0.01) yl = ry * 2.0;
      float d = sdEll(q, vec2(rx, ry));
      float inE = aa(d);
      float vis = inE * aa(q.y - yl);
      vec3 white = vec3(1.0, 0.99, 0.975) * mix(0.84, 1.0, smoothstep(0.0, 0.45 * ry, min(yl, ry) - q.y));
      col = mix(col, white * mix(0.93, 1.0, sh), vis);
      // íris
      float ri = mix(0.56, 0.80, uRef) * rx;
      vec2 pc = vec2(uEye.z * (rx - ri) * 0.9, uEye.w * (ry - ri) * 0.75 - 0.10 * ry * cover);
      float di = length(q - pc) - ri;
      if (irisSt > 2.5) {                               // só um ponto (susto)
        col = mix(col, ink, aa(length(q - pc) - ri * 0.22) * vis);
      } else {
        vec3 iris = mix(mix(vec3(0.50, 0.28, 0.11), vec3(0.27, 0.14, 0.05), smoothstep(-ri, 0.0, di)),
                        mix(vec3(0.42, 0.23, 0.10), vec3(0.16, 0.08, 0.035), smoothstep(-ri * 0.9, 0.0, di) + 0.25 * smoothstep(0.0, ri, q.y - pc.y)), uRef);
        col = mix(col, iris, aa(di) * vis);
        col = mix(col, vec3(0.22, 0.11, 0.05), aa(abs(di) - 0.005) * vis);
        vec2 pq = q - pc;
        if (irisSt > 0.5 && irisSt < 1.5) {              // coração
          float hd = sdHeart(pq / (ri * 0.95) + vec2(0.0, 0.55)) * ri * 0.95;
          col = mix(col, vec3(1.0, 0.33, 0.45), aa(hd) * vis);
        } else {
          col = mix(col, vec3(0.03, 0.02, 0.03), aa(length(pq) - ri * (0.30 + 0.5 * uEye.y)) * vis);
        }
        float hs = irisSt > 1.5 ? 1.35 : 1.0;
        col = mix(col, vec3(1.0), aa(length(pq - vec2(0.34, 0.40) * ri) - ri * 0.30 * hs) * vis);
        col = mix(col, vec3(1.0), aa(length(pq + vec2(0.30, 0.36) * ri) - ri * 0.13 * hs) * vis);
        if (irisSt > 1.5) col = mix(col, vec3(1.0), aa(length(pq - vec2(-0.38, 0.30) * ri) - ri * 0.10) * vis);
      }
      // lágrima acumulada no olho (brilho úmido embaixo)
      if (uFx.y > 0.25) col = mix(col, vec3(0.62, 0.84, 1.0), aa(sdEll(q + vec2(0.0, ry * 0.78), vec2(rx * 0.8, ry * 0.2 * uFx.y))) * vis * 0.85);
      // pálpebra pesada: área acinzentada acima da linha
      float lidZone = aa(d) * (1.0 - aa(q.y - yl));
      col = mix(col, mix(col, vec3(0.80, 0.76, 0.74), 0.55) * sh, lidZone * step(0.01, cover));
      // contorno grosso inteiro + linha da pálpebra
      if (uRef > 0.5) {
        // referência: contorno fino marrom + linha de cílios grossa só em cima (sem anel grosso inteiro)
        col = mix(col, ink, aa(abs(d) - W * 0.32) * 0.85);
        col = mix(col, vec3(0.06, 0.035, 0.03), aa(abs(d) - W * 1.25) * smoothstep(0.05 * ry, 0.5 * ry, q.y) * step(0.0, d + W * 1.25));
        col = mix(col, vec3(0.06, 0.035, 0.03), aa(abs(d) - W * 0.9) * smoothstep(0.05 * ry, 0.5 * ry, q.y));
      } else col = mix(col, ink, aa(abs(d) - W));
      float halfw = rx * sqrt(max(0.0, 1.0 - pow(clamp(yl / ry, -1.0, 1.0), 2.0)));
      float dl = max(abs(q.y - yl) - W * 1.2, abs(q.x) - halfw - W * 1.6);
      if (cover > 0.01) col = mix(col, ink, aa(dl));
      // cílios curtos no canto externo superior
      float ly = cover > 0.01 ? yl : 0.0;
      for (int k = 0; k < 2; k++) {
        if (uRef > 0.5 && k == 1) break;
        vec2 a0;
        if (cover > 0.01) a0 = vec2(sx * halfw * (0.92 + 0.12 * float(k)), lidY - (sx * halfw) * sx * tan(ang) * 0.5 * cover);
        else { float t = 0.55 + 0.22 * float(k); a0 = vec2(sx * rx * sin(t), ry * cos(t)); }
        vec2 dir = normalize(vec2(sx * (0.8 + 0.6 * float(k)), 1.0));
        col = mix(col, ink, aa(sdSeg(q, a0, a0 + dir * 0.022) - W * 0.45));
      }
    }
    // sobrancelha
    float alt = uBrow.x + basym * 0.45 * sx, angd = uBrow.y - basym * 6.0 * sx;
    float hl = 0.108 - 0.018 * max(alt, 0.0);
    float by = ec.y + mix(0.188, 0.17, uRef) + 0.055 * alt;
    float ta = tan(radians(angd)) * hl;
    float arch = max(0.0, 0.022 + 0.026 * max(alt, 0.0) - 0.024 * smoothstep(0.0, 18.0, -angd) - 0.004 * smoothstep(0.0, 18.0, angd));
    vec2 P0 = vec2(sx * (0.195 - hl), by + ta), P2 = vec2(sx * (0.195 + hl), by - ta);
    vec2 P1 = 0.5 * (P0 + P2) + vec2(0.0, 2.0 * arch);
    float db = 1e3;
    vec2 prev = P0;
    for (int k = 1; k <= 10; k++) {
      float t = float(k) / 10.0, tm = (float(k) - 0.5) / 10.0;
      vec2 cur = mix(mix(P0, P1, t), mix(P1, P2, t), t);
      float th = (0.009 + 0.0168 * pow(sin(3.14159 * tm), 0.6) + 0.003 * (1.0 - tm)) * mix(1.0, 0.62, uRef);
      db = min(db, sdSeg(f, prev, cur) - th);
      prev = cur;
    }
    col = mix(col, mix(uBrowC, vec3(0.25, 0.42, 0.18), green * 0.7) * sh, aa(db));
    // lágrima escorrendo
    if (uFx.y > 0.01) {
      vec2 a = ec + vec2(sx * 0.035, -ry * 0.9), b = a + vec2(sx * 0.012, -0.18 * uFx.y);
      float dt = sdSeg(f, a, b) - 0.015 * (0.6 + 0.4 * uFx.y);
      dt = min(dt, length(f - b - vec2(0.0, -0.012)) - 0.022 * uFx.y);
      col = mix(col, vec3(0.58, 0.82, 1.0), aa(dt) * 0.95);
      col = mix(col, vec3(0.25, 0.48, 0.78), aa(abs(dt) - 0.004) * 0.8);
    }
    // linhas de susto ao lado dos olhos
    if (sym > 2.5 && sym < 3.5) for (int k = -1; k <= 1; k++) {
      vec2 a = ec + vec2(sx * (rx + 0.035), float(k) * 0.05), dir = vec2(sx, float(k) * 0.45);
      col = mix(col, ink, aa(sdSeg(f, a, a + normalize(dir) * 0.045) - W * 0.5));
    }
  }
  // boca
  float wid = uMouth.y, op = uMouth.x, cv = uMouth.z, asym = uMouth.w, wav = uFx.w;
  float hw = 0.048 + 0.132 * wid;
  vec2 m = f - vec2(0.0, mix(-0.26, -0.30, uRef));
  float xx = clamp(m.x / hw, -1.0, 1.0);
  float yc = cv * 0.052 * (xx * xx - 1.0) + asym * (0.055 * smoothstep(-0.2, 1.0, xx) - 0.012) + wav * 0.013 * sin(xx * 9.42) * (1.0 - xx * xx);
  vec3 lipHi = mix(col, vec3(1.0, 0.92, 0.88), 0.4);
  vec3 inside = mix(vec3(0.36, 0.06, 0.09), vec3(0.30, 0.42, 0.10), green * 0.5) * sh;
  if (teethSt > 0.5 && teethSt < 1.5 && op >= 0.04) {
    // dentes cerrados (raiva contida, dor, ciúme): faixa branca com linha no meio e contorno
    float H = 0.035 + 0.07 * op;
    float d = max(abs(m.x) - hw, abs(m.y - yc) - H * 0.5 * (0.55 + 0.45 * sqrt(max(0.0, 1.0 - xx * xx))));
    col = mix(col, vec3(1.0, 0.98, 0.95) * sh, aa(d));
    col = mix(col, ink * 1.5, aa(max(abs(m.y - yc) - 0.004, d)) * 0.8);
    for (int k = -2; k <= 2; k++) col = mix(col, ink * 1.5, aa(max(abs(m.x - float(k) * hw * 0.38) - 0.003, d + 0.006)) * 0.55);
    col = mix(col, ink, aa(abs(d) - W * 0.9));
  } else if (op < 0.06) {
    float th = W * (0.75 + 0.35 * (1.0 - xx * xx)) * mix(1.0, 0.6, uRef);
    float d = max(abs(m.y - yc) - th, abs(m.x) - hw * mix(1.0, 0.85, uRef));
    col = mix(col, mix(ink, vec3(0.36, 0.14, 0.11), uRef), aa(d));
    for (int s = -1; s <= 1; s += 2) {
      float sx = float(s);
      vec2 cR = vec2(sx * hw, asym * (0.055 * smoothstep(-0.2, 1.0, sx) - 0.012));
      vec2 tip = cR + (cv > 0.35 ? vec2(sx * 0.016, 0.02) : vec2(sx * 0.008, -0.014 * sign(cv + 0.001)));
      col = mix(col, ink, aa(sdSeg(m, cR, tip) - W * 0.6));
    }
    if (cv > 0.6) col = mix(col, lipHi, aa(sdEll(m - vec2(0.0, yc - 0.032), vec2(hw * 0.3, 0.006))) * 0.6);
  } else {
    float oness = 1.0 - smoothstep(0.32, 0.5, wid);
    float rect = smoothstep(0.55, 0.8, wid) * smoothstep(0.3, 0.7, op) * (1.0 - smoothstep(0.15, 0.55, cv));
    float pw = mix(2.0, 5.0, rect);
    float prof = pow(max(0.0, 1.0 - pow(abs(xx), pw)), 1.0 / pw);
    float H = 0.23 * op;
    float top = yc + H * (0.06 + 0.5 * oness + 0.32 * rect - 0.06 * max(cv, 0.0)) * prof;
    float bot = yc - H * prof;
    float d = max(abs(m.x) - hw, max(m.y - top, bot - m.y));
    col = mix(col, inside, aa(d));
    float tH = (top - bot) * (teethSt > 1.5 ? 0.42 : 0.26) * max(smoothstep(0.30, 0.45, op), step(1.5, teethSt));
    col = mix(col, vec3(1.0, 0.98, 0.95) * sh, aa(max(d, top - tH - m.y)));
    float bH = (top - bot) * 0.16 * rect;
    col = mix(col, vec3(1.0, 0.98, 0.95) * sh, aa(max(d, m.y - bot - bH)));
    float dt = max(d, sdEll(m - vec2(0.0, bot + 0.035 * op + 0.012), vec2(hw * 0.62, 0.06 * op + 0.012)));
    col = mix(col, mix(vec3(0.95, 0.47, 0.52), vec3(0.55, 0.75, 0.35), green * 0.8) * sh, aa(dt));
    col = mix(col, ink, aa(abs(d) - W * 0.95));
    col = mix(col, lipHi, aa(sdEll(m - vec2(0.0, bot - 0.027), vec2(hw * 0.35, 0.007))) * 0.8);
  }
  // suor
  if (uFx.z > 0.01) {
    vec2 c = f - vec2(0.37, 0.20);
    float r = 0.036 * (0.5 + 0.5 * uFx.z);
    float d = length(c - vec2(0.0, -r * 0.2)) - r;
    d = min(d, sdSeg(c, vec2(0.0, r * 1.3), vec2(0.0, 0.0)) - r * 0.45);
    col = mix(col, vec3(0.62, 0.85, 1.0), aa(d));
    col = mix(col, vec3(0.25, 0.48, 0.78), aa(abs(d) - 0.005) * 0.8);
  }
  // veia de raiva (4 arcos vermelhos)
  if (sym > 0.5 && sym < 1.5) {
    vec2 c = f - vec2(0.31, 0.27);
    float d = 1e3;
    for (int k = 0; k < 4; k++) {
      float a = 0.785 + 1.5708 * float(k);
      vec2 u = vec2(cos(a), sin(a));
      vec2 p = c - u * 0.03;
      float dd = abs(length(p - u * 0.03) - 0.022) - 0.007;
      dd = max(dd, dot(p, u) - 0.012);
      d = min(d, dd);
    }
    col = mix(col, vec3(0.92, 0.12, 0.12), aa(d));
  }
  // lâmpada da ideia
  if (sym > 1.5 && sym < 2.5) {
    vec2 c = f - vec2(0.33, 0.24);
    float d = length(c) - 0.045;
    float base = max(abs(c.x) - 0.018, abs(c.y + 0.058) - 0.014);
    col = mix(col, vec3(1.0, 0.86, 0.25), aa(d));
    col = mix(col, ink, aa(abs(d) - 0.005));
    col = mix(col, vec3(0.45, 0.45, 0.5), aa(base));
    for (int k = 0; k < 5; k++) {
      float a = 0.5 + 0.55 * float(k);
      vec2 u = vec2(cos(a), sin(a));
      col = mix(col, vec3(1.0, 0.75, 0.1), aa(sdSeg(c, u * 0.062, u * 0.085) - 0.005));
    }
  }
  // bolha de sono
  if (sym > 3.5 && sym < 4.5) {
    vec2 c = f - vec2(0.17, -0.20);
    float d = length(c) - 0.04;
    col = mix(col, vec3(0.75, 0.88, 1.0), aa(d) * 0.75);
    col = mix(col, vec3(0.35, 0.55, 0.8), aa(abs(d) - 0.004));
    col = mix(col, vec3(1.0), aa(length(c - vec2(0.013, 0.015)) - 0.009));
  }
  return col;
}

varying vec3 vN; varying vec3 vP; varying vec2 vUv; varying vec3 vQ;
float sat1(float x){ return clamp(x, 0.0, 1.0); }
void main(){
  vec3 V = normalize(cameraPosition - vP);
  vec3 n = normalize(vN);
  if (!gl_FrontFacing) n = -n;
  float nv = sat1(dot(n, V)), nl = dot(n, L);
  vec3 sideLight = L - V * dot(L, V);
  float sweep = dot(n, normalize(sideLight + vec3(0.0, 0.001, 0.0)));
  vec3 col = tint;
  if (hasMap > 0.5) col *= texture2D(map, vUv).rgb;
  if (uRef > 0.5) {
    if (hasMap > 0.5) {                        // relevo do tecido: normal perturbada pela trama (derivadas de tela)
      float hgt = dot(texture2D(map, vUv).rgb, vec3(0.333));
      vec3 dpx = dFdx(vP), dpy = dFdy(vP);
      float dhx = dFdx(hgt), dhy = dFdy(hgt);
      vec3 r1 = cross(dpy, n), r2 = cross(n, dpx);
      float det = dot(dpx, r1);
      vec3 grad = sign(det) * (dhx * r1 + dhy * r2);
      n = normalize(abs(det) * n - 0.35 * grad);
      nl = dot(n, L);
      col = tint * mix(1.0, texture2D(map, vUv).r, 0.6);
    }
    // acabamento da referência: vinil/massinha com luz de estúdio macia (difusa envolvente + céu/chão + brilho)
    if (kind == 0 && uRig > 0.5 && vQ.z > -0.02) col = drawFace(col, vQ.xy, 1.0);
    vec3 Hh = normalize(L + V);
    float wrap = sat1((nl + 0.5) / 1.5);
    float diff = wrap * wrap * (3.0 - 2.0 * wrap);
    vec3 amb = mix(vec3(0.60, 0.50, 0.45), vec3(0.93, 0.94, 1.0), 0.5 + 0.5 * n.y);
    float ao = mix(0.74, 1.0, smoothstep(0.0, 0.65, nv));
    vec3 c = col * (0.50 * amb + 0.66 * diff * vec3(1.0, 0.95, 0.88)) * ao;
    if (kind == 0) c += col * vec3(0.12, 0.04, 0.0) * (1.0 - abs(nl)) * 0.9;   // calor na passagem luz/sombra
    c += uGloss.x * pow(sat1(dot(n, Hh)), uGloss.y) * vec3(1.0, 0.97, 0.92);
    c += 0.07 * pow(1.0 - nv, 3.0) * vec3(1.0, 0.95, 0.9) * diff;
    if (uRimRef > 0.0) {                       // borda dourada de luz (cabelo), do lado oposto à luz principal
      float kick = smoothstep(0.0, 0.6, -sweep + 0.35 * n.y) * (1.0 - smoothstep(0.25, 0.6, nv));
      c = mix(c, vec3(1.25, 0.86, 0.42), uRimRef * kick);
    }
    gl_FragColor = vec4(pow(max(c, 0.0), vec3(2.2)) * gain, 1.0);
    return;
  }
  vec3 ink = vec3(0.10, 0.07, 0.13);
  if (kind == 0) {            // rosto (k=4)
    float key = smoothstep(-0.49, 0.32, sweep + 0.05);
    vec3 shadowTint = vec3(0.432, 0.302, 0.459), keyTint = vec3(1.19, 0.996, 0.76);
    float band = smoothstep(0.11, 0.47, vQ.y + 0.04 * vQ.x + 0.05 * vQ.z);
    if (uRig > 0.5) {
      // pele quente uniforme: sombra quente suave só nas bordas (sem o degradê roxo embaixo)
      float edge = 1.0 - smoothstep(0.18, 0.62, nv);
      vec3 warmSh = vec3(0.86, 0.66, 0.58);
      col *= mix(vec3(1.10, 0.985, 0.86), vec3(1.16, 0.99, 0.80), key) * mix(vec3(1.0), warmSh, edge * mix(0.85, 0.45, key));
      col *= mix(vec3(1.0), vec3(0.90, 0.82, 0.78), band * 0.6);
      if (vQ.z > -0.02) col = drawFace(col, vQ.xy, mix(0.88, 1.0, key));
    } else {
    col *= mix(shadowTint, keyTint, key) * mix(vec3(1.0), vec3(0.698, 0.682, 0.831), band);
    col += vec3(0.079, 0.081, 0.123) * sat1(-n.y) * col;
    }
    col = mix(col, ink, 1.0 - smoothstep(0.042, 0.104, nv + 0.034 * vQ.y));
  } else if (kind == 1) {     // roupa, cabelo, chapéu (k=5..7)
    col *= mix(vec3(0.48, 0.462, 0.677), vec3(1.16, 1.057, 0.981), smoothstep(-0.63, 0.43, sweep));
  } else {                    // membros, mãos, botões (k>=8)
    float high = pow(sat1(dot(normalize(V + L), n)), 46.0);
    float rim = (1.0 - smoothstep(0.08, 0.38, nv)) * smoothstep(-0.46, 0.63, nl + 0.17 * n.y);
    col = col * (0.83 + 0.216 * nl) + 0.21 * high * vec3(1.0, 0.75, 0.3) + 0.12 * rim * vec3(1.38, 1.05, 0.62);
  }
  col *= vec3(1.076, 0.959, 0.879);                      // grade quente do fim de tarde (dawn)
  col += vec3(0.035, 0.058, 0.094) * sat1(n.y) * col;    // céu preenchendo por cima
  if (rimOn > 0.5) {                                     // borda dourada (strip) da engine
    float kicker = smoothstep(0.04, 0.55, -sweep + 0.26 * n.y);
    float line = kicker * (1.0 - smoothstep(0.36, 0.55, nv));
    vec3 strip = vec3(1.73, 1.051, 0.419);
    float inten = kind == 0 ? smoothstep(0.081, 0.16, nv) * 0.91 : (kind == 2 ? 0.63 : 0.87);
    col = mix(col, strip, rimGain * line * inten);
  }
  float g = dot(col, vec3(0.299, 0.587, 0.114));
  col = mix(vec3(g), col, sat_);
  gl_FragColor = vec4(pow(max(col, 0.0), vec3(2.2)) * gain, 1.0);
}`;

const cache = {};
export function toonMat(key, {tint = '#ffffff', map = null, kind = 1, rim = true, ref = false, gloss = null, rimRef = 0} = {}) {
  if (cache[key]) return cache[key];
  const c = new THREE.Color(tint);
  // cores de entrada em espaço de tela (como na engine): sem conversão de cor do three
  const m = new THREE.ShaderMaterial({
    uniforms: {
      map: {value: map}, hasMap: {value: map ? 1 : 0}, tint: {value: new THREE.Vector3(...(c.toArray ? c.convertLinearToSRGB().toArray() : [1, 1, 1]))},
      L: {value: TOON.sun}, kind: {value: kind}, gain: TOON.gain, sat_: TOON.sat, rimGain: TOON.rim, rimOn: {value: rim ? 1 : 0},
      faceScaleY: {value: 1}, uRef: {value: ref ? 1 : 0}, uRimRef: {value: rimRef},
      uGloss: {value: new THREE.Vector2(...(gloss || (kind === 2 ? [0.32, 48] : kind === 0 ? [0.05, 16] : [0.04, 22])))},
      uRig: {value: 0}, uEye: {value: new THREE.Vector4(0.5, 0.5, 0, 0)}, uBrow: {value: new THREE.Vector4()},
      uMouth: {value: new THREE.Vector4(0.05, 0.5, 0.1, 0)}, uFx: {value: new THREE.Vector4(0.35, 0, 0, 0)},
      uCheek: {value: new THREE.Vector3(1.0, 0.55, 0.55)}, uBrowC: {value: new THREE.Vector3(0.2, 0.1, 0.07)}, uDraw: {value: new THREE.Vector4()}, uDraw2: {value: new THREE.Vector4()},
    },
    vertexShader: vert, fragmentShader: frag,
  });
  cache[key] = m;
  return m;
}

// contorno: casco de faces de trás deslocado no espaço da tela por `px` pixels (na largura de 1080)
const inkVert = `
uniform vec2 res; uniform float px;
void main(){
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vec3 nw = normalize(transpose(inverse(mat3(modelMatrix))) * normal);
  vec4 c = projectionMatrix * viewMatrix * wp;
  vec4 c2 = projectionMatrix * viewMatrix * vec4(wp.xyz + nw * 0.02, 1.0);
  vec2 d = c2.xy / c2.w - c.xy / c.w;
  float l = length(d);
  d = l > 1e-6 ? d / l : vec2(0.0);
  c.xy += d * px * 2.0 / res * c.w;
  gl_Position = c;
}`;
export const INK = new THREE.ShaderMaterial({
  uniforms: {res: {value: new THREE.Vector2(1080, 1920)}, px: {value: 8.5}},
  vertexShader: inkVert,
  fragmentShader: 'void main(){ gl_FragColor = vec4(pow(vec3(0.10,0.07,0.13), vec3(2.2)), 1.0); }',
  side: THREE.BackSide,
});

// contorno fino da referência (1,6 px na largura de 1080, marrom-escuro)
export const INK_REF = new THREE.ShaderMaterial({
  uniforms: {res: {value: new THREE.Vector2(1080, 1920)}, px: {value: 3.6}},
  vertexShader: inkVert,
  fragmentShader: 'void main(){ gl_FragColor = vec4(pow(vec3(0.12,0.08,0.07), vec3(2.2)), 1.0); }',
  side: THREE.BackSide,
});

export const INK_FINO = new THREE.ShaderMaterial({
  uniforms: {res: {value: new THREE.Vector2(1080, 1920)}, px: {value: 1.4}},
  vertexShader: inkVert,
  fragmentShader: 'void main(){ gl_FragColor = vec4(pow(vec3(0.12,0.08,0.07), vec3(2.2)), 1.0); }',
  side: THREE.BackSide,
});
