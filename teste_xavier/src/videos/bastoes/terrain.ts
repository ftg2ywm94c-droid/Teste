// Terreno HD (pedido do usuário após o vídeo 22): grama, terra e ponte com textura de perto, relevo (bumpMap) e
// variação no mundo (sem repetição visível do ladrilho). Vale para os próximos vídeos (ESTILO §5 / §10).
//  - grassHD2: ladrilho de 4 m em 2048 px (512 px/m, antes 85 px/m), lâminas em 3 camadas, trevo, terra entre as
//    lâminas, folhas secas, flores e pedrinhas; bump do mesmo desenho.
//  - dirtHD2: estrada de terra (ladrilho 4 m x largura da estrada): sulcos de roda com marca de pneu, crista com
//    capim, bordas com grama invadindo, pedrinhas com sombra e brilho, rachaduras; bump.
//  - groundVary(): manchas de cor no MUNDO (ruído em x,z), para o ladrilho não se repetir de longe.
//  - tuftTex + tufts(): tufos de capim 3D (instanciados, sem contorno) perto do caminho da câmera.
//  - plankDeck(): deck de tábuas separadas (vão entre elas, pequeno desalinho), vigas e corda no corrimão.
import * as THREE from "three";
import { rng } from "./paint";
import { quad, boxGeo, Batch } from "./build";
import { twoTone } from "./shade";

type G = CanvasRenderingContext2D;
type R = () => number;
const TAU = Math.PI * 2;
const U = (r: R, a: number, b: number) => a + (b - a) * r();
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

const cache2 = new Map<string, [THREE.CanvasTexture, THREE.CanvasTexture]>();
/** cor + relevo desenhados juntos (mesma sequência aleatória): draw recebe as duas telas */
export const ctex2 = (key: string, w: number, h: number, seed: number, draw: (c: G, b: G, r: R) => void) => {
  let t = cache2.get(key);
  if (!t) {
    const mk = () => { const cv = document.createElement("canvas"); cv.width = w; cv.height = h; return cv; };
    const cc = mk(), cb = mk();
    draw(cc.getContext("2d")!, cb.getContext("2d")!, rng(seed));
    const tc = new THREE.CanvasTexture(cc), tb = new THREE.CanvasTexture(cb);
    tc.colorSpace = THREE.SRGBColorSpace; tb.colorSpace = THREE.NoColorSpace;
    for (const x of [tc, tb]) { x.anisotropy = 16; x.wrapS = x.wrapT = THREE.RepeatWrapping; x.generateMipmaps = true; }
    t = [tc, tb]; cache2.set(key, t);
  }
  return t;
};
/** marca que atravessa a borda aparece do outro lado (ladrilho sem emenda) */
const wrap2 = (W: number, H: number, x: number, y: number, rad: number, fn: (x: number, y: number) => void) => {
  for (const ox of [0, -W, W]) for (const oy of [0, -H, H]) {
    const X = x + ox, Y = y + oy;
    if (X + rad > 0 && X - rad < W && Y + rad > 0 && Y - rad < H) fn(X, Y);
  }
};
const blotch = (g: G, x: number, y: number, rad: number, rgb: string, a: number) => {
  const gr = g.createRadialGradient(x, y, 0, x, y, rad);
  gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(1, `rgba(${rgb},0)`);
  g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
};
/** uma lâmina de capim: forma afinando até a ponta, levemente curva */
const blade = (g: G, x: number, y: number, h: number, w: number, lean: number, col: string) => {
  g.fillStyle = col; g.beginPath();
  g.moveTo(x - w / 2, y);
  g.quadraticCurveTo(x - w * 0.3 + lean * 0.45, y - h * 0.55, x + lean, y - h);
  g.quadraticCurveTo(x + w * 0.3 + lean * 0.5, y - h * 0.5, x + w / 2, y);
  g.closePath(); g.fill();
};
/** pedrinha: sombra embaixo, corpo, brilho em cima (e no relevo: alto) */
const pebble = (c: G, b: G, x: number, y: number, rx: number, ry: number, rot: number, col: string, ink: boolean) => {
  c.save(); c.translate(x, y); c.rotate(rot);
  c.fillStyle = "rgba(60,40,25,0.35)"; c.beginPath(); c.ellipse(rx * 0.25, ry * 0.45, rx * 1.05, ry * 0.9, 0, 0, TAU); c.fill();
  c.fillStyle = col; c.beginPath(); c.ellipse(0, 0, rx, ry, 0, 0, TAU); c.fill();
  if (ink) { c.strokeStyle = "rgba(45,32,30,0.55)"; c.lineWidth = Math.max(1, rx * 0.16); c.stroke(); }
  c.fillStyle = "rgba(255,240,215,0.28)"; c.beginPath(); c.ellipse(-rx * 0.3, -ry * 0.35, rx * 0.4, ry * 0.28, 0, 0, TAU); c.fill();
  c.restore();
  b.save(); b.translate(x, y); b.rotate(rot);
  const gr = b.createRadialGradient(0, 0, 0, 0, 0, rx); gr.addColorStop(0, "#f0f0f0"); gr.addColorStop(1, "#909090");
  b.fillStyle = gr; b.beginPath(); b.ellipse(0, 0, rx, ry, 0, 0, TAU); b.fill(); b.restore();
};

// ---------------- grama ----------------
const GR_DARK = ["#3f7d25", "#4a8a2b", "#467f2a"], GR_MID = ["#5f9f35", "#67a83a", "#5a9a33", "#70ad3e"], GR_LIT = ["#86c04c", "#93c957", "#7cb846", "#9ccf5f"];
const drawGrass = (c: G, b: G, r: R, S: number, density = 1) => {
  c.fillStyle = "#5f9c36"; c.fillRect(0, 0, S, S);
  b.fillStyle = "#6a6a6a"; b.fillRect(0, 0, S, S);
  for (let i = 0; i < 30; i++) { // manchas grandes dentro do ladrilho (claro / escuro / amarelado)
    const x = U(r, 0, S), y = U(r, 0, S), rad = U(r, 160, 480), k = r();
    wrap2(S, S, x, y, rad, (X, Y) => blotch(c, X, Y, rad, k < 0.4 ? "140,196,80" : k < 0.8 ? "52,110,30" : "170,170,80", 0.22));
  }
  for (let i = 0; i < 700 * density; i++) { // terra aparecendo entre as lâminas
    const x = U(r, 0, S), y = U(r, 0, S), s = U(r, 1.5, 4);
    c.fillStyle = r() < 0.5 ? "rgba(92,70,40,0.55)" : "rgba(60,80,30,0.6)"; c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill();
    b.fillStyle = "#3a3a3a"; b.beginPath(); b.arc(x, y, s, 0, TAU); b.fill();
  }
  for (let i = 0; i < 46; i++) { // trevos
    const x = U(r, 0, S), y = U(r, 0, S);
    wrap2(S, S, x, y, 40, (X, Y) => { for (let k = 0; k < 7; k++) { const a = U(r, 0, TAU), d = U(r, 4, 26), lr = U(r, 4, 7);
      for (let l = 0; l < 3; l++) { const la = a + (l * TAU) / 3, lx = X + Math.cos(a) * d + Math.cos(la) * lr * 0.8, ly = Y + Math.sin(a) * d + Math.sin(la) * lr * 0.8;
        c.fillStyle = "#4f9a3a"; c.beginPath(); c.arc(lx, ly, lr, 0, TAU); c.fill();
        c.fillStyle = "rgba(200,240,170,0.25)"; c.beginPath(); c.arc(lx - lr * 0.3, ly - lr * 0.3, lr * 0.4, 0, TAU); c.fill();
        b.fillStyle = "#a0a0a0"; b.beginPath(); b.arc(lx, ly, lr, 0, TAU); b.fill(); } } });
  }
  // lâminas em 3 camadas: fundo escuro, meio, frente clara (a frente cobre a de trás: dá profundidade)
  const pass = (n: number, cols: string[], hmin: number, hmax: number, bumpTip: string) => {
    for (let i = 0; i < n * density; i++) {
      const x = U(r, 0, S), y = U(r, 0, S), h = U(r, hmin, hmax), w = U(r, 4.5, 8), lean = U(r, -0.45, 0.45) * h;
      const dry = r() < 0.035, col = dry ? (r() < 0.5 ? "#b8b05a" : "#a39a4c") : cols[Math.floor(r() * cols.length)];
      wrap2(S, S, x, y, h + 8, (X, Y) => {
        blade(c, X, Y, h, w, lean, col);
        const gb = b.createLinearGradient(X, Y, X + lean, Y - h); gb.addColorStop(0, "#505050"); gb.addColorStop(1, bumpTip);
        blade(b, X, Y, h, w, lean, gb as unknown as string);
      });
    }
  };
  pass(5200, GR_DARK, 20, 44, "#8a8a8a");
  pass(6200, GR_MID, 26, 56, "#b0b0b0");
  pass(3600, GR_LIT, 22, 50, "#d8d8d8");
  for (let i = 0; i < 26; i++) { // florzinhas
    const x = U(r, 0, S), y = U(r, 0, S), col = ["#f7f3e8", "#f4d24a", "#f7f3e8", "#e9b4d0"][i % 4];
    wrap2(S, S, x, y, 12, (X, Y) => { for (let p = 0; p < 5; p++) { const a = (p * TAU) / 5; c.fillStyle = col; c.beginPath(); c.arc(X + Math.cos(a) * 4.2, Y + Math.sin(a) * 4.2, 3.4, 0, TAU); c.fill(); }
      c.fillStyle = "#e8a92e"; c.beginPath(); c.arc(X, Y, 2.4, 0, TAU); c.fill(); });
  }
  for (let i = 0; i < 24; i++) { const x = U(r, 30, S - 30), y = U(r, 30, S - 30); pebble(c, b, x, y, U(r, 4, 9), U(r, 3, 6), U(r, 0, 3), ["#a59c8c", "#8e877a", "#b3ab9b"][i % 3], false); }
};
/** 4 m por ladrilho em 2048 px */
export const grassHD2 = () => ctex2("grassHD2", 2048, 2048, 2201, (c, b, r) => drawGrass(c, b, r, 2048));

// ---------------- estrada de terra ----------------
/** u ao longo da estrada (ladrilho de 4 m), v atravessando a estrada inteira (y 0 e 2048 = as bordas com grama) */
export const dirtHD2 = () => ctex2("dirtHD2", 2048, 2048, 2203, (c, b, r) => {
  const S = 2048;
  c.fillStyle = "#b38a5d"; c.fillRect(0, 0, S, S);
  b.fillStyle = "#808080"; b.fillRect(0, 0, S, S);
  for (let i = 0; i < 70; i++) { const x = U(r, 0, S), y = U(r, 0, S), rad = U(r, 80, 320), k = r();
    wrap2(S, S, x, y, rad, (X, Y) => blotch(c, X, Y, rad, k < 0.5 ? "212,178,128" : k < 0.85 ? "140,100,62" : "120,110,70", 0.2)); }
  // sulcos das rodas (mais fundos, mais lisos, com marca de pneu)
  for (const yc of [640, 1408]) {
    for (let x = -40; x < S + 40; x += 8) { const w = 150 + 14 * Math.sin(x * 0.006 + yc), y = yc + 10 * Math.sin(x * 0.004 + yc * 0.1);
      c.fillStyle = "rgba(128,92,58,0.16)"; c.fillRect(x, y - w / 2, 8, w);
      const gb = b.createLinearGradient(0, y - w / 2, 0, y + w / 2); gb.addColorStop(0, "rgba(128,128,128,0)"); gb.addColorStop(0.5, "rgba(40,40,40,0.5)"); gb.addColorStop(1, "rgba(128,128,128,0)");
      b.fillStyle = gb; b.fillRect(x, y - w / 2, 8, w); }
    for (let x = 0; x < S; x += 22) for (const o of [-40, 0, 40]) { // marca do pneu
      c.fillStyle = "rgba(95,66,40,0.18)"; c.fillRect(x, yc + o - 9, 9, 18);
      b.fillStyle = "rgba(30,30,30,0.25)"; b.fillRect(x, yc + o - 9, 9, 18); }
    c.strokeStyle = "rgba(230,200,150,0.35)"; c.lineWidth = 3; // borda do sulco pega luz
    for (const s of [-1, 1]) { c.beginPath(); for (let x = 0; x <= S; x += 32) { const y = yc + s * 80 + 10 * Math.sin(x * 0.004 + yc * 0.1); if (x) c.lineTo(x, y); else c.moveTo(x, y); } c.stroke(); }
  }
  // crista do meio com capim ralo, bordas com a grama invadindo
  const edge = (y0: number, y1: number, n: number) => { for (let i = 0; i < n; i++) {
    const t = r(), y = y0 + (y1 - y0) * Math.pow(t, 1.8), x = U(r, 0, S), h = U(r, 18, 46), w = U(r, 4, 7), lean = U(r, -0.4, 0.4) * h;
    const col = [...GR_DARK, ...GR_MID, ...GR_LIT, "#a7a052"][Math.floor(r() * 11)];
    wrap2(S, S, x, y, h, (X, Y) => { blade(c, X, Y, h, w, lean, col); blade(b, X, Y, h, w, lean, "#c8c8c8"); }); } };
  c.fillStyle = "#6a9c3a"; c.fillRect(0, 0, S, 46); c.fillRect(0, S - 46, S, 46);
  edge(0, 230, 2600); edge(S, S - 230, 2600);
  for (let i = 0; i < 520; i++) { const x = U(r, 0, S), y = 1024 + U(r, -70, 70), h = U(r, 14, 34), lean = U(r, -0.4, 0.4) * h; wrap2(S, S, x, y, h, (X, Y) => { blade(c, X, Y, h, 5, lean, ["#6a9a38", "#7fae45", "#a7a052"][i % 3]); blade(b, X, Y, h, 5, lean, "#bcbcbc"); }); }
  // rachaduras de terra seca (fora dos sulcos)
  for (let i = 0; i < 30; i++) { let x = U(r, 0, S), y = [U(r, 280, 520), U(r, 800, 940), U(r, 1110, 1270), U(r, 1530, 1780)][i % 4], a = U(r, 0, TAU);
    c.strokeStyle = "rgba(92,62,38,0.55)"; b.strokeStyle = "rgba(30,30,30,0.7)"; c.lineWidth = b.lineWidth = U(r, 1.5, 3);
    c.beginPath(); b.beginPath(); c.moveTo(x, y); b.moveTo(x, y);
    for (let k = 0; k < 7; k++) { a += U(r, -0.7, 0.7); x += Math.cos(a) * U(r, 12, 30); y += Math.sin(a) * U(r, 12, 30); c.lineTo(x, y); b.lineTo(x, y); }
    c.stroke(); b.stroke(); }
  for (let i = 0; i < 7000; i++) { const x = U(r, 0, S), y = U(r, 40, S - 40), s = U(r, 1, 3); // grãos
    c.fillStyle = ["rgba(140,100,65,.5)", "rgba(220,190,140,.5)", "rgba(110,80,50,.45)"][i % 3]; c.fillRect(x, y, s, s * 0.8); }
  for (let i = 0; i < 420; i++) { const y = U(r, 80, S - 80), rut = Math.min(Math.abs(y - 640), Math.abs(y - 1408)) < 60 ? 0.35 : 1;
    if (r() > rut) continue; const x = U(r, 20, S - 20), rx = U(r, 3, 13);
    pebble(c, b, x, y, rx, rx * U(r, 0.6, 0.9), U(r, 0, 3), ["#9a8670", "#857563", "#a8977f", "#8f7b62", "#ae9e86"][i % 5], rx > 9); }
});

// ---------------- variação no mundo (anti-repetição) ----------------
/** escurece / clareia / amarela o chão em manchas de 6 m e 20 m, pelo x,z do MUNDO (usa uCamWorld do shade.ts) */
export const groundVary = <T extends THREE.MeshLambertMaterial>(m: T, amp = 0.13, dry = 0.08): T => {
  const prev = m.onBeforeCompile.bind(m), prevKey = m.customProgramCacheKey.bind(m);
  m.onBeforeCompile = (sh, rd) => {
    prev(sh, rd);
    sh.fragmentShader = sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
    {
      vec3 wpG = ( uCamWorld * vec4( -vViewPosition, 1.0 ) ).xyz;
      float nA = cnoise( wpG.xz / 20.0 + 3.1 ), nB = cnoise( wpG.xz / 6.0 + 11.7 ), nC = cnoise( wpG.xz / 2.2 - 5.3 );
      float v = 0.5 * nA + 0.33 * nB + 0.17 * nC;
      diffuseColor.rgb *= 1.0 + ${amp.toFixed(3)} * ( v - 0.5 ) * 2.0;
      float d = smoothstep( 0.62, 0.8, nA * 0.6 + nC * 0.4 );
      diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 1.12, 1.04, 0.72 ), ${dry.toFixed(3)} * 6.0 * d );
    }`);
  };
  m.customProgramCacheKey = () => prevKey() + "_gv" + amp.toFixed(3);
  return m;
};

// ---------------- tufos 3D ----------------
export const tuftTex = () => ctex2("tuft22", 256, 256, 2207, (c, _b, r) => {
  c.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 26; i++) { const x = 128 + U(r, -78, 78), h = U(r, 120, 236), lean = U(r, -0.35, 0.35) * h;
    blade(c, x, 256, h, U(r, 9, 15), lean, [...GR_DARK, ...GR_MID, ...GR_MID, ...GR_LIT][Math.floor(r() * 11)]); }
})[0];
/** tufos instanciados (duas lâminas cruzadas) perto do caminho da câmera; keep(x,z) = false onde não pode */
export const tufts = (parent: THREE.Object3D, path: [number, number, number][], keep: (x: number, z: number) => boolean, mat: THREE.Material, seed = 22, near = 13, n = 9000) => {
  // duas lâminas cruzadas, cada uma com frente e verso como faces próprias (só FrontSide): com DoubleSide o verso
  // virava a normal para baixo e o tufo saía azul-escuro (cor de sombra do two-tone)
  const r = rng(seed), g1 = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
  const merged = mergeTwo(mergeTwo(g1, g1.clone().rotateY(Math.PI)), mergeTwo(g1.clone().rotateY(Math.PI / 2), g1.clone().rotateY(-Math.PI / 2)));
  const im = new THREE.InstancedMesh(merged, mat, n); let k = 0;
  const pts = path.filter((p) => p[1] < 7);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3();
  for (let tries = 0; tries < n * 6 && k < n; tries++) {
    const c = pts[Math.floor(r() * pts.length)], a = r() * TAU, d = Math.sqrt(r()) * near;
    const x = c[0] + Math.cos(a) * d, z = c[2] + Math.sin(a) * d;
    if (!keep(x, z)) continue;
    const w = U(r, 0.22, 0.42), h = U(r, 0.08, 0.16);
    q.setFromAxisAngle(V(0, 1, 0), r() * TAU); s.set(w, h, w); p.set(x, 0, z);
    im.setMatrixAt(k++, m.compose(p, q, s));
  }
  im.count = k; im.castShadow = false; im.receiveShadow = true; im.frustumCulled = false;
  parent.add(im); return im;
};
const mergeTwo = (a: THREE.BufferGeometry, b: THREE.BufferGeometry) => {
  const out = new THREE.BufferGeometry(), A = a.toNonIndexed(), B = b.toNonIndexed();
  for (const name of ["position", "normal", "uv"]) {
    const x = A.attributes[name], y = B.attributes[name];
    const arr = new Float32Array(x.array.length + y.array.length); arr.set(x.array as Float32Array); arr.set(y.array as Float32Array, x.array.length);
    out.setAttribute(name, new THREE.BufferAttribute(arr, x.itemSize));
  }
  for (let i = 0; i < out.attributes.normal.count; i++) out.attributes.normal.setXYZ(i, 0, 1, 0);   // luz como o chão
  return out;
};
export const tuftMat = () => twoTone(new THREE.MeshLambertMaterial({ map: tuftTex(), alphaTest: 0.5, side: THREE.FrontSide }));

// ---------------- ponte de tábuas ----------------
/** deck de tábuas separadas ao longo de z: cada tábua atravessa a ponte (x), 0,24 m de largura, vão de 2,5 cm,
 *  desalinho de poucos milímetros; vigas embaixo e corda entre os postes. topMat usa um ladrilho de 8 tábuas. */
export const plankDeck = (b: Batch, cx: number, z0: number, z1: number, y: number, half: number, topMat: THREE.Material, sideMat: THREE.Material, beamMat: THREE.Material, seed = 31) => {
  const r = rng(seed), W = 0.24, GAP = 0.025, T = 0.05;
  for (let z = z0, i = 0; z + W <= z1; z += W + GAP, i++) {
    const dy = U(r, -0.004, 0.004), dx = U(r, -0.03, 0.03), hl = half + U(r, -0.04, 0.04), yaw = U(r, -0.01, 0.01);
    const board = Math.floor(r() * 8), v0 = 1 - (board + 1) / 8 + 0.013, v1 = 1 - board / 8 - 0.013, u0 = r(), u1 = u0 + (2 * hl) / 8;
    const yt = y + T + dy, m = new THREE.Matrix4().makeRotationY(yaw).setPosition(cx + dx, 0, z + W / 2);
    b.add(quad(V(-hl, yt, W / 2), V(hl, yt, W / 2), V(hl, yt, -W / 2), V(-hl, yt, -W / 2), u1, v0, u0, v1), topMat, m);
    b.add(boxGeo(V(-hl, y + dy, -W / 2), V(hl, yt - 0.001, W / 2)), sideMat, m);
  }
  for (const sx of [-0.62, 0.62]) b.add(boxGeo(V(cx + sx * half - 0.09, y - 0.22, z0), V(cx + sx * half + 0.09, y, z1)), beamMat);
};
/** corda entre postes (dois segmentos por vão, com barriga) */
export const ropeRail = (b: Batch, x: number, z0: number, z1: number, step: number, yTop: number, mat: THREE.Material) => {
  for (let z = z0; z + step <= z1 + 1e-6; z += step) {
    const pts = [V(x, yTop, z), V(x, yTop - 0.09, z + step / 2), V(x, yTop, z + step)];
    for (let k = 0; k < 2; k++) {
      const a = pts[k], c = pts[k + 1], len = a.distanceTo(c), mid = a.clone().add(c).multiplyScalar(0.5);
      const g = new THREE.CylinderGeometry(0.018, 0.018, len, 6).rotateX(Math.PI / 2);
      const m = new THREE.Matrix4().lookAt(a, c, V(0, 1, 0)).setPosition(mid);
      b.add(g, mat, m);
    }
  }
};
