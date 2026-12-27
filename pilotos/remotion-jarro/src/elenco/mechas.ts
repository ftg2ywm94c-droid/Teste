// @ts-nocheck
// Cabelo esculpido em mechas (folha de referência): cada mecha é um tubo achatado e afunilado que corre sobre o couro
// cabeludo (elipsoide da cabeça, unidades do rosto) do ponto de saída até a ponta, com volume no meio. Mechas que
// passam da cabeça (cabelo longo) continuam caindo com ondas. Todas viram uma só geometria por personagem.
import * as THREE from 'three';

const RX = 0.58, RY = 0.6, RZ = 0.5;
export const dir = (th, ph) => new THREE.Vector3(Math.sin(th) * Math.sin(ph), Math.cos(th), Math.sin(th) * Math.cos(ph));
const onHead = (d, lift) => new THREE.Vector3(d.x * RX, d.y * RY, d.z * RZ).multiplyScalar(1 + lift);
function slerp(a, b, t) {
  const c = Math.min(1, Math.max(-1, a.dot(b))), w = Math.acos(c);
  if (w < 1e-4) return a.clone();
  return a.clone().multiplyScalar(Math.sin((1 - t) * w) / Math.sin(w)).add(b.clone().multiplyScalar(Math.sin(t * w) / Math.sin(w)));
}
// mecha: {a:[th,ph], b:[th,ph], w (largura), h (espessura), vol (volume no meio), base (afastamento), queda (comprimento
// extra caindo, unid. rosto), onda, curva (desvio lateral), ponta (ponta levantada)}
export function mechaPts(m) {
  const A = dir(...m.a), B = dir(...m.b), N = 16, pts = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    let d = slerp(A, B, t);
    if (m.curva) { const side = A.clone().cross(B).normalize(); d.add(side.multiplyScalar(m.curva * Math.sin(Math.PI * t))).normalize(); }
    const lift = (m.base ?? 0.07) + (m.vol ?? 0.08) * Math.pow(Math.sin(Math.PI * Math.min(1, t * 1.15)), 0.8) + (m.ponta || 0) * t * t;
    pts.push(onHead(d, lift));
  }
  if (m.queda) {
    const last = pts[pts.length - 1].clone(), out = new THREE.Vector3(last.x, 0, last.z).normalize();
    const M = 14;
    for (let i = 1; i <= M; i++) {
      const t = i / M;
      const p = last.clone().add(new THREE.Vector3(0, -m.queda * t, 0)).add(out.clone().multiplyScalar(0.06 * Math.sin(t * Math.PI) + (m.onda || 0) * Math.sin(t * 9 + (m.fase || 0))));
      pts.push(p);
    }
  }
  return pts;
}
function tube(pts, m, P, I) {
  const K = 10, n0 = P.length / 3, L = pts.length;
  const w0 = m.w ?? 0.075, h0 = m.h ?? 0.035;
  for (let i = 0; i < L; i++) {
    const t = i / (L - 1);
    const p = pts[i], T = pts[Math.min(L - 1, i + 1)].clone().sub(pts[Math.max(0, i - 1)]).normalize();
    let nrm = new THREE.Vector3(p.x / RX, p.y / RY, p.z / RZ).normalize();
    if (p.y < -0.2 * RY) nrm = new THREE.Vector3(p.x, 0, p.z).normalize();          // parte que cai: normal para fora
    const Bn = T.clone().cross(nrm).normalize(), Nn = Bn.clone().cross(T).normalize();
    const taper = Math.pow(1 - t, 0.55) * 0.92 + 0.08, wi = w0 * taper * Math.min(1, 0.55 + t * 4), hi = h0 * taper * Math.min(1, 0.6 + t * 4);
    for (let k = 0; k < K; k++) {
      const a = (k / K) * Math.PI * 2;
      const q = p.clone().add(Bn.clone().multiplyScalar(Math.cos(a) * wi)).add(Nn.clone().multiplyScalar(Math.sin(a) * hi));
      P.push(q.x, q.y, q.z);
    }
  }
  for (let i = 0; i < L - 1; i++) for (let k = 0; k < K; k++) {
    const a = n0 + i * K + k, b = n0 + i * K + (k + 1) % K, c = a + K, d = b + K;
    I.push(a, c, b, b, c, d);
  }
  // tampa na raiz e na ponta
  const ce = (i) => { const s = new THREE.Vector3(); for (let k = 0; k < K; k++) s.add(new THREE.Vector3(P[(n0 + i * K + k) * 3], P[(n0 + i * K + k) * 3 + 1], P[(n0 + i * K + k) * 3 + 2])); return s.multiplyScalar(1 / K); };
  for (const [i, flip] of [[0, true], [L - 1, false]]) {
    const c = ce(i), ci = P.length / 3;
    P.push(c.x, c.y, c.z);
    for (let k = 0; k < K; k++) { const a = n0 + i * K + k, b = n0 + i * K + (k + 1) % K; flip ? I.push(ci, a, b) : I.push(ci, b, a); }
  }
}
export function mechasGeo(lista) {
  const P = [], I = [];
  for (const m of lista) tube(mechaPts(m), m, P, I);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setIndex(I);
  g.computeVertexNormals();
  g.setAttribute('uv', new THREE.Float32BufferAttribute(new Array((P.length / 3) * 2).fill(0), 2));
  return g;
}

// ------------------------------------------------------------------------------------------------ penteados
const rnd = (s) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const lerp = (a, b, t) => a + (b - a) * t;
// risca lateral: mechas saem da risca (ph0) e varrem para os dois lados; franja cruza a testa
export function riscaLateral({ph0 = -0.55, n = 22, frente = 1.02, lado = 1.62, nuca = 2.25, vol = 0.09, w = 0.085, h = 0.036, franja = 0.25, seed = 1} = {}) {
  const L = [];
  const s = Math.sign(ph0) || -1;
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1), j = rnd(seed + i);
    const th0 = lerp(frente - 0.12, -0.6, u);                 // ao longo da risca, da testa até depois do topo
    const a = th0 >= 0 ? [Math.max(0.05, th0), ph0] : [Math.max(0.05, -th0), ph0 + Math.PI];
    // lado largo (varre para o lado oposto da risca)
    const thE = lerp(frente + 0.05, nuca, u * u), phE = -s * lerp(0.35 + franja, 2.4, u) + (j - 0.5) * 0.15;
    L.push({a, b: [thE, phE], w: w * (0.85 + 0.3 * j), h, vol: vol * (1.1 - 0.4 * u), curva: 0.05 * (j - 0.5)});
    // lado curto
    if (u > 0.08) L.push({a, b: [lerp(lado - 0.05, nuca, u), s * lerp(1.3, 2.7, u) + (j - 0.5) * 0.12], w: w * 0.85, h, vol: vol * 0.55});
  }
  // nuca
  for (let i = 0; i < 9; i++) { const j = rnd(seed * 3 + i), ph = Math.PI + (i - 4) * 0.33; L.push({a: [0.45, ph * 0.98], b: [nuca + 0.05, ph + (j - 0.5) * 0.2], w, h, vol: vol * 0.5}); }
  return L;
}
// topete: mechas da testa sobem e vão para trás com muito volume; uma mecha cai na testa
export function topete({n = 18, vol = 0.24, w = 0.09, h = 0.045, lado = 1.55, nuca = 2.2, cai = true, seed = 2} = {}) {
  const L = [];
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1), j = rnd(seed + i), ph = lerp(-1.25, 1.25, u);
    L.push({a: [1.0 + 0.08 * Math.abs(ph), ph * 0.8], b: [lerp(1.9, 2.3, j), Math.PI - ph * 0.6], w, h, vol: vol * (1 - 0.45 * Math.abs(ph) / 1.25), base: 0.06});
  }
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) L.push({a: [0.9 + i * 0.12, s * 1.15], b: [lado + i * 0.12, s * (1.8 + i * 0.2)], w: w * 0.9, h, vol: 0.06});
  if (cai) L.push({a: [0.55, 0.35], b: [1.25, -0.25], w: w * 0.8, h, vol: 0.16, curva: 0.08});
  return L;
}
// bagunçado: mechas curtas em várias direções com ponta levantada
export function baguncado({n = 34, vol = 0.12, w = 0.085, h = 0.04, seed = 5} = {}) {
  const L = [];
  for (let i = 0; i < n; i++) {
    const j = rnd(seed + i), k = rnd(seed * 7 + i), th = lerp(0.1, 1.25, Math.sqrt(j)), ph = k * Math.PI * 2;
    const dth = 0.45 + 0.2 * rnd(i + 9), dph = (rnd(i + 3) - 0.5) * 0.9;
    const front = Math.cos(ph) > 0.3;
    L.push({a: [th, ph], b: [Math.min(front ? 1.05 : 1.9, th + dth), ph + dph], w, h, vol, ponta: 0.09 * rnd(i + 21)});
  }
  return L;
}
// longo ondulado: risca + mechas caindo até o peito
export function longo({ph0 = 0.45, n = 26, queda = 1.15, onda = 0.035, w = 0.1, h = 0.045, seed = 7} = {}) {
  const L = riscaLateral({ph0, n: 14, vol: 0.1, w, h, frente: 1.05, nuca: 1.9, franja: 0.35, seed});
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1), j = rnd(seed + i), ph = lerp(-2.9, 2.9, u);
    if (Math.abs(ph) < 0.95) continue;                       // a frente fica livre (rosto)
    L.push({a: [0.35, ph0 + (ph > 0 ? 0.3 : -0.3)], b: [1.95, ph], w, h, vol: 0.1, queda: queda * (0.85 + 0.3 * j), onda, fase: j * 6});
  }
  return L;
}
// coque alto: mechas penteadas para trás até o coque
export function coque({n = 24, w = 0.08, h = 0.035} = {}) {
  const L = [];
  for (let i = 0; i < n; i++) { const u = i / (n - 1), ph = lerp(-2.6, 2.6, u); L.push({a: [lerp(1.2, 1.9, Math.abs(ph) / 2.6), ph], b: [0.55, Math.PI], w, h, vol: 0.06}); }
  return L;
}
