// @ts-nocheck
// Kit do elenco de referência (piloto, 26/12/2026): cabeça grande com o rosto paramétrico (expressoes.json), cabelo
// esculpido com borda dourada, tronco vestido com textura de tecido, braço/perna por IK de 2 ossos, mãos de luva,
// sapatos. Cada personagem é só uma ficha (src/elenco/<nome>.ts) passada para `new Personagem(ficha)`.
import * as THREE from 'three';
import {INK_REF as INK, INK_FINO, toonMat} from '../toon';
import {mechasGeo} from './mechas';

// ------------------------------------------------------------------------------------------------ texturas
function weaveCanvas() {
  const N = 256, c = document.createElement('canvas');
  c.width = c.height = N;
  const g = c.getContext('2d'), img = g.createImageData(N, N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const w = 0.5 + 0.5 * Math.sin((x / N) * Math.PI * 2 * 48) * Math.sin((y / N) * Math.PI * 2 * 48);
    const n = Math.sin(x * 0.11 + Math.sin(y * 0.07) * 3) * 0.5 + Math.sin(y * 0.05 + x * 0.013) * 0.5;
    const v = 0.9 + 0.06 * w + 0.04 * n;
    const i = (y * N + x) * 4;
    img.data[i] = img.data[i + 1] = img.data[i + 2] = Math.round(255 * Math.min(1, v));
    img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.NoColorSpace;
  return t;
}
let WEAVE = null;
const weave = () => (WEAVE ||= weaveCanvas());
// acabamento da referência (vinil/massinha de estúdio): toonMat com ref:true; brilho [força, dureza] por material
export const pano = (key, cor) => toonMat('Rpano' + key + cor, {tint: cor, map: weave(), kind: 1, ref: true, gloss: [0.05, 18]});
export const liso = (key, cor, rim = true, gloss = [0.12, 34], rimRef = 0) => toonMat('Rliso' + key + cor + gloss.join() + rimRef, {tint: cor, kind: 1, rim, ref: true, gloss, rimRef});
export const membro = (cor) => toonMat('Rmembro' + cor, {tint: cor, kind: 2, ref: true, gloss: [0.42, 60]});
export const pele = (key, cor) => toonMat('Rpele' + key + cor, {tint: cor, kind: 2, ref: true, gloss: [0.05, 14]});

// ------------------------------------------------------------------------------------------------ geometria base
export const SPH = new THREE.SphereGeometry(1, 32, 20);
export const CYL = new THREE.CylinderGeometry(1, 1, 1, 14, 1);
const HEAD_RX = 0.58, HEAD_RY = 0.6, HEAD_RZ = 0.5;          // unidades do rosto (drawFace usa vQ.xy nesta escala)
export const HEAD = (() => {
  const g = new THREE.SphereGeometry(1, 96, 64);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i);
    // queixo levemente mais largo, topo arredondado (cabeça "massinha" da referência)
    const k = 1 + 0.05 * Math.max(0, -y) - 0.02 * Math.max(0, y);
    p.setXYZ(i, p.getX(i) * HEAD_RX * k, y * HEAD_RY, p.getZ(i) * HEAD_RZ * k);
  }
  g.computeVertexNormals();
  return g;
})();

const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// cabelo: casca sobre a cabeça; abaixo da linha do cabelo os vértices entram na cabeça (borda arredondada escondida)
export function cabeloGeo(o) {
  const {frente = 0.32, lado = 0.05, tras = -0.3, volume = 0.08, topo = 0.0, franja = 0, risca = 1, espeto = 0} = o;
  const g = new THREE.SphereGeometry(1, 96, 64);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const nx = p.getX(i), ny = p.getY(i), nz = p.getZ(i);
    const phi = Math.atan2(nx, nz), c = Math.cos(phi), s = Math.sin(phi);
    let h = (c > 0 ? frente * c * c : tras * c * c) + lado * s * s;
    // franja de lado: a linha desce de um lado da testa
    if (franja && c > 0) h -= franja * c * c * sstep(-0.3, 0.9, s * risca);
    const t = sstep(h - 0.05, h + 0.03, ny);
    let r = 1.0 + (0.06 + volume * Math.max(0, ny) + topo * Math.max(0, ny) ** 4) * t;
    // fios esculpidos: ondulação suave ao longo do sentido do penteado
    // mechas sulcadas (referência): sulcos no sentido do penteado + risca lateral
    const fio = Math.sin(phi * 16 + ny * 7 * risca + 0.6 * Math.sin(phi * 3));
    r += t * (0.022 * fio * fio * Math.sign(fio) * 0.5 + 0.011 * Math.sin(phi * 31 + ny * 9 * risca));
    r -= 0.035 * t * Math.exp(-(((phi - 0.55 * risca) / 0.06) ** 2)) * sstep(0.3, 0.75, ny);
    if (espeto) r += espeto * t * Math.max(0, ny - 0.4) * (0.5 + 0.5 * Math.sin(phi * 7)) * Math.max(0, c);
    r = t > 0.001 ? r : 0.93;
    if (t < 1) r = 0.93 + (r - 0.93) * t;
    p.setXYZ(i, nx * HEAD_RX * r, ny * HEAD_RY * r, nz * HEAD_RZ * r);
  }
  g.computeVertexNormals();
  return g;
}

export function lathe(perfil, seg = 48, phiStart = 0, phiLen = Math.PI * 2, dob = null) {
  const pts = perfil.map(([r, y]) => new THREE.Vector2(Math.max(r, 0.001), y));
  const g = new THREE.LatheGeometry(pts, dob ? 96 : seg, phiStart, phiLen);
  if (dob) {
    // dobras/caimento: ondulação radial que cresce para baixo (saia, barra) ou vincos leves (tronco)
    const p = g.attributes.position, ys = perfil.map((q) => q[1]), y0 = Math.min(...ys), y1 = Math.max(...ys);
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = Math.hypot(x, z);
      if (r < 1e-3) continue;
      const ph = Math.atan2(x, z), t = 1 - (y - y0) / (y1 - y0 + 1e-6);
      const w = dob.amp * Math.pow(t, dob.exp ?? 1.6) * (Math.sin(ph * dob.n + 1.7 * Math.sin(ph * 3 + y * 4)) * 0.8 + 0.2 * Math.sin(ph * dob.n * 2.3 + y * 9));
      const k = (r + w) / r;
      p.setXYZ(i, x * k, y, z * k);
    }
  }
  g.computeVertexNormals();
  const uv = g.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 6, uv.getY(i) * 3);
  return g;
}

// ------------------------------------------------------------------------------------------------ IK
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
export function ik2(S, T, a, b, pole) {
  const d0 = _a.copy(T).sub(S);
  let d = d0.length();
  const dir = d0.normalize().clone();
  d = Math.min(Math.max(d, Math.abs(a - b) + 1e-3), (a + b) * 0.999);
  const cosA = (a * a + d * d - b * b) / (2 * a * d);
  const along = a * cosA, h = a * Math.sqrt(Math.max(0, 1 - cosA * cosA));
  const pd = _b.copy(pole).sub(_c.copy(dir).multiplyScalar(pole.dot(dir)));
  if (pd.lengthSq() < 1e-8) pd.set(0, 0, 1);
  pd.normalize();
  const E = S.clone().add(dir.clone().multiplyScalar(along)).add(pd.multiplyScalar(h));
  const W = S.clone().add(dir.multiplyScalar(d));
  return [E, W];
}

function segMatrix(A, B, r, M) {
  const d = _a.copy(B).sub(A), len = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return M.compose(_b.copy(A).add(B).multiplyScalar(0.5), q, _c.set(r, len, r));
}

// ------------------------------------------------------------------------------------------------ personagem
export class Personagem {
  constructor(f) {
    this.f = f;
    const H = f.altura || 2.8, k = H / 2.8;
    this.k = k;
    this.dims = {
      // proporção da folha de referência: cabeça ~40 % da altura, corpo ~38 %, pernas ~22 % (sapato incluso)
      headS: (f.cabeca || 0.83) * 1.12 * k, hipY: (f.quadril || 0.66) * k, hipX: 0.13 * k,
      shX: (f.ombro || 0.3) * k, upper: (f.bracoL || 0.4) * k, fore: (f.bracoL || 0.4) * 0.95 * k, thigh: ((f.quadril || 0.66) - 0.08) * 0.52 * k, shin: ((f.quadril || 0.66) - 0.08) * 0.5 * k,
      ankleY: 0.08 * k, footX: 0.15 * k, limbR: (f.membroR || 0.034) * k, legR: (f.pernaR || 0.04) * k,
    };
    const D = this.dims;
    D.topo = (f.topoCorpo || 0.9) * k;                                   // topo do tronco acima do quadril
    D.neckY = D.hipY + D.topo - 0.1 * k;
    D.headY = D.hipY + D.topo - 0.13 * k + 0.6 * D.headS;               // a cabeça encosta no tronco (sem pescoço)
    D.shY = D.hipY + 0.64 * k;
    D.alturaReal = D.headY + 0.6 * D.headS;
    this.group = new THREE.Group();
    this.root = new THREE.Group();                       // pés: posição no chão + giro
    this.hips = new THREE.Group();                       // quadril: altura, inclinação, squash
    this.neck = new THREE.Group();
    this.headPivot = new THREE.Group();
    this.group.add(this.root);
    this.root.add(this.hips);
    this.hips.position.y = D.hipY;
    this.hips.add(this.neck);
    this.neck.position.y = D.neckY - D.hipY;
    this.neck.add(this.headPivot);
    const add = (parent, geo, mat, ink = false, M = null) => {
      const m = new THREE.Mesh(geo, mat);
      m.castShadow = m.receiveShadow = true;
      if (M) { m.matrixAutoUpdate = false; m.matrix.copy(M); }
      parent.add(m);
      if (ink) {
        const s = new THREE.Mesh(geo, INK);
        if (M) { s.matrixAutoUpdate = false; s.matrix.copy(M); }
        parent.add(s);
      }
      return m;
    };
    this.add = add;
    // cabeça + rosto
    this.head = new THREE.Group();
    this.head.position.y = D.headY - D.neckY;
    this.head.scale.set(D.headS * (f.largura || 1.1), D.headS, D.headS * 1.04);   // cabeça mais larga que alta (folha)
    this.headPivot.add(this.head);
    this.faceMat = toonMat('Rrosto' + f.nome, {tint: f.pele, kind: 0, ref: true, gloss: [0.06, 14]});
    add(this.head, HEAD, this.faceMat, true);
    // nariz esculpido: bolinha baixa no centro do rosto (sem linha desenhada)
    add(this.head, SPH, pele('nariz' + f.nome, f.pele), false,
      new THREE.Matrix4().compose(new THREE.Vector3(0, -0.15, zRosto(0, -0.15) - 0.018), new THREE.Quaternion(), new THREE.Vector3(0.05, 0.042, 0.04)));
    if (f.cabelo) {
      // base do cabelo (casca baixa, um tom mais escura: dá profundidade entre as mechas) + mechas esculpidas
      const base = new THREE.Color(f.cabelo.cor).multiplyScalar(0.72).getStyle();
      add(this.head, cabeloGeo({...f.cabelo, volume: Math.min(f.cabelo.volume ?? 0.08, 0.04), topo: 0, espeto: 0}), liso('cabeloBase' + f.nome, base, true, [0.2, 30], 0.3), true);
      if (f.mechas) {
        const m = new THREE.Mesh(mechasGeo(f.mechas), liso('cabelo' + f.nome, f.cabelo.cor, true, [0.34, 46], 0.6));
        m.castShadow = m.receiveShadow = true;
        this.head.add(m);
        const o = new THREE.Mesh(m.geometry, INK_FINO); this.head.add(o);
      }
    }
    // tronco (local ao quadril: y=0 no quadril)
    if (f.tronco) f.tronco(this, D);
    if (f.extrasCabeca) f.extrasCabeca(this, D);
    // membros: segmentos reposicionados a cada quadro
    const mk = (geo, mat, ink = false) => {
      const m = new THREE.Mesh(geo, mat);
      m.castShadow = m.receiveShadow = true;
      m.matrixAutoUpdate = false;
      this.group.add(m);
      let s = null;
      if (ink) { s = new THREE.Mesh(geo, INK); s.matrixAutoUpdate = false; this.group.add(s); }
      return [m, s];
    };
    const bm = f.braco?.manga ? pano('manga' + f.nome, f.braco.manga) : membro(f.braco?.cor || '#1c1418');
    const lm = f.perna?.calca ? pano('calca' + f.nome, f.perna.calca) : membro(f.perna?.cor || '#1c1418');
    const hm = membro(f.mao || '#1c1418'), sm = liso('sapato' + f.nome, f.sapato || '#1c1418');
    const ink = !!f.braco?.manga;
    this.limbs = {};
    for (const side of [-1, 1]) {
      this.limbs[side] = {
        up: mk(CYL, bm, ink), fo: mk(CYL, bm, ink), el: mk(SPH, bm), sh: mk(SPH, bm),
        hand: mk(SPH, hm), thumb: mk(SPH, hm), f1: mk(SPH, hm), f2: mk(SPH, hm), f3: mk(SPH, hm),
        th: mk(CYL, lm, !!f.perna?.calca), sn: mk(CYL, lm, !!f.perna?.calca), kn: mk(SPH, lm), hp: mk(SPH, lm),
        shoe: mk(SPH, sm, true), cuff: f.perna?.barra ? mk(SPH, liso('barra' + f.nome, f.perna.barra)) : null,
      };
    }
    this.M = new THREE.Matrix4();
  }

  // pose: {x, z, giro, desce, inclina:[frente, lado], cabeca:{giro, inclina, frente}, maoE, maoD (alvos no mundo ou null),
  //        cotoveloE/D (polo), pes:[[x,z],[x,z]] opcional}; rig: parâmetros de evalRig
  setPose(P, rig) {
    const D = this.dims, f = this.f;
    this.root.position.set(P.x, 0, P.z);
    this.root.rotation.set(0, P.giro || 0, 0);
    const sq = rig ? rig.corpo_squash : 1;
    this.hips.position.set(P.dx || 0, D.hipY - (P.desce || 0), P.dz || 0);
    this.hips.rotation.set((P.inclina?.[0] || 0), 0, -(P.inclina?.[1] || 0), 'YXZ');
    this.hips.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
    const hc = P.cabeca || {};
    const g = THREE.MathUtils.degToRad((rig?.cabeca_giro || 0)) + (hc.giro || 0);
    const r = THREE.MathUtils.degToRad((rig?.cabeca_inclinacao || 0)) + (hc.inclina || 0);
    this.headPivot.rotation.set(hc.frente || 0, g, -r, 'YXZ');
    this.headPivot.scale.set(Math.sqrt(sq), 1 / sq, Math.sqrt(sq));   // a cabeça não estica com o squash
    if (rig) this.applyFace(rig);
    this.group.updateMatrixWorld(true);
    // membros
    const hipW = this.hips.matrixWorld, rootW = this.root.matrixWorld;
    for (const side of [-1, 1]) {
      const L = this.limbs[side];
      const S = new THREE.Vector3(side * D.shX, D.shY - D.hipY, 0).applyMatrix4(hipW);
      const rest = new THREE.Vector3(side * (D.shX + 0.1 * this.k), D.shY - D.hipY - (D.upper + D.fore) * 0.93, 0.06 * this.k).applyMatrix4(hipW);
      const tgt = (side < 0 ? P.maoD : P.maoE);
      const w = side < 0 ? (P.pesoD ?? (P.maoD ? 1 : 0)) : (P.pesoE ?? (P.maoE ? 1 : 0));
      const T = tgt ? rest.clone().lerp(new THREE.Vector3(...tgt), w) : rest;
      const poleL = side < 0 ? P.cotoveloD : P.cotoveloE;
      const pole = poleL ? new THREE.Vector3(...poleL) : new THREE.Vector3(side * 0.6, -0.3, -0.6).transformDirection(rootW);
      const [E, Wr] = ik2(S, T, D.upper, D.fore, pole);
      const ar = f.braco?.manga ? (f.braco.r || 0.075) * this.k : D.limbR;
      this.put(L.up, segMatrix(S, E, ar, this.M));
      this.put(L.fo, segMatrix(E, Wr, ar * 0.92, this.M));
      this.put(L.el, this.M.compose(E, new THREE.Quaternion(), _c.setScalar(ar * 0.96)));
      this.put(L.sh, this.M.compose(S, new THREE.Quaternion(), _c.setScalar(ar * 1.05)));
      const fd = Wr.clone().sub(E).normalize();
      const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), fd);
      const hr = 0.085 * this.k;
      const Hc = Wr.clone().add(fd.clone().multiplyScalar(hr * 0.6));
      this.put(L.hand, this.M.compose(Hc, q, _c.set(hr, hr * 1.15, hr * 0.85)));
      const th = new THREE.Vector3(-side * 0.7, 0.2, 0.5).transformDirection(rootW).multiplyScalar(hr * 0.9);
      this.put(L.thumb, this.M.compose(Hc.clone().add(th), q, _c.set(hr * 0.42, hr * 0.55, hr * 0.42)));
      // dedos de luva (3 gordinhos na frente da mão, como na folha); punho fechado = encolhidos
      const fist = (side < 0 ? P.punhoD : P.punhoE) ?? 0;
      const side3 = new THREE.Vector3(1, 0, 0).applyQuaternion(q), fwd = fd.clone();
      for (const [i, key] of [[-1, 'f1'], [0, 'f2'], [1, 'f3']]) {
        const c = Hc.clone().add(side3.clone().multiplyScalar(i * hr * 0.55)).add(fwd.clone().multiplyScalar(hr * (0.95 - 0.55 * fist - 0.1 * Math.abs(i))));
        this.put(L[key], this.M.compose(c, q, _c.set(hr * 0.3, hr * (0.55 - 0.25 * fist), hr * 0.3)));
      }
      L.handW = Hc;
      // pernas: pé plantado no chão (posição do pé no espaço do root), joelho por IK
      const Hp = new THREE.Vector3(side * D.hipX, 0, 0).applyMatrix4(hipW);
      const pf = P.pes ? new THREE.Vector3(P.pes[side < 0 ? 0 : 1][0], D.ankleY, P.pes[side < 0 ? 0 : 1][1])
        : new THREE.Vector3(side * D.footX, D.ankleY, 0).applyMatrix4(rootW);
      const kpole = new THREE.Vector3(0, 0, 1).transformDirection(rootW);
      const [K, A] = ik2(Hp, pf, D.thigh, D.shin, kpole);
      const lr = f.perna?.calca ? (f.perna.r || 0.085) * this.k : D.legR;
      this.put(L.th, segMatrix(Hp, K, lr, this.M));
      this.put(L.sn, segMatrix(K, A, lr * (f.perna?.calca ? 0.9 : 1), this.M));
      this.put(L.kn, this.M.compose(K, new THREE.Quaternion(), _c.setScalar(lr * 0.97)));
      this.put(L.hp, this.M.compose(Hp, new THREE.Quaternion(), _c.setScalar(lr)));
      const yaw = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), (P.giro || 0) + side * 0.12);
      const sz = f.sapatoTam || [0.11, 0.075, 0.17];
      this.put(L.shoe, this.M.compose(new THREE.Vector3(A.x, sz[1] * this.k, A.z).add(new THREE.Vector3(0, 0, 0.05 * this.k).applyQuaternion(yaw)), yaw, _c.set(sz[0] * this.k, sz[1] * this.k, sz[2] * this.k)));
      if (L.cuff) this.put(L.cuff, this.M.compose(A.clone().setY(A.y + 0.02 * this.k), yaw, _c.set(lr * 1.15, 0.04 * this.k, lr * 1.15)));
      L.footW = A;
    }
  }

  put([m, s], M) {
    m.matrix.copy(M);
    m.matrixWorldNeedsUpdate = true;
    if (s) { s.matrix.copy(M); s.matrixWorldNeedsUpdate = true; }
  }

  applyFace(rig) {
    const u = this.faceMat.uniforms, f = this.f;
    u.uRig.value = 1;
    u.uEye.value.set(rig.olho_efetivo, rig.pupila_tamanho, rig.olhar_x, rig.olhar_y);
    u.uBrow.value.set(rig.sobrancelha_altura, rig.sobrancelha_angulo, 0, 0);
    u.uMouth.value.set(rig.boca_abertura, rig.boca_largura, rig.boca_curva, rig.boca_assimetria || 0);
    u.uFx.value.set(rig.bochecha, rig.lagrima, rig.suor, rig.boca_ondulada || 0);
    u.uDraw.value.set(rig.iris || 0, rig.dentes || 0, rig.simbolo || 0, rig.sobrancelha_assimetria || 0);
    u.uDraw2.value.set(rig.pele_verde || 0, rig.olheira || 0, 0, 0);
    const cc = new THREE.Color(f.bochecha || '#ff8a8a').convertLinearToSRGB();
    u.uCheek.value.set(cc.r, cc.g, cc.b);
    const bc = new THREE.Color(f.sobrancelha || f.cabelo?.cor || '#3a2418').convertLinearToSRGB().multiplyScalar(f.sobrancelha ? 1 : 0.62);
    u.uBrowC.value.set(bc.r, bc.g, bc.b);
  }

  // pontos do rosto/cabeça no mundo (para contato exato com o jarro)
  headPoints(step = 7) {
    const out = [];
    this.head.updateMatrixWorld(true);
    for (const m of this.head.children) {
      if (!m.isMesh || m.material === INK) continue;
      const p = m.geometry.attributes.position, M = m.matrixWorld;
      for (let i = 0; i < p.count; i += step) out.push(new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i)).applyMatrix4(M));
    }
    return out;
  }
}

// peças de roupa reutilizáveis (todas locais ao quadril, y=0 no quadril)
export const roupa = {
  feijao(P, D, cor) {
    const k = P.k;
    P.add(P.hips, lathe([[0.0, -0.1], [0.22, -0.085], [0.36, 0.0], [0.43, 0.17], [0.445, 0.33], [0.415, 0.55], [0.345, 0.75], [0.22, 0.9], [0.0, 0.97]].map(([r, y]) => [r * k, y * k])), toonMat('Rfeijao' + cor, {tint: cor, kind: 2, ref: true, gloss: [0.06, 18], map: weave()}), true);
    // costura lateral do feijão (folha): pesponto em relevo dos dois lados
    for (const s of [-1, 1]) roupa.tubo(P.hips, P, '#e2dacd', [[s * 0.43, 0.15, 0.04], [s * 0.445, 0.33, 0.05], [s * 0.41, 0.56, 0.05], [s * 0.33, 0.77, 0.04]], 0.008, 'costura');
  },
  tronco(P, D, cor, perfil = null, key = 'tronco', dob = {n: 7, amp: 0.012, exp: 1.2}) {
    const k = P.k;
    const pr = perfil || [[0.0, -0.1], [0.26, -0.08], [0.31, 0.1], [0.32, 0.4], [0.31, 0.62], [0.27, 0.78], [0.16, 0.86], [0.0, 0.9]];
    P.add(P.hips, lathe(pr.map(([r, y]) => [r * k, y * k]), 48, 0, Math.PI * 2, dob), pano(key + P.f.nome, cor), true);
  },
  saia(P, D, cor, comp = 0.55, abre = 0.42, dob = {n: 9, amp: 0.05, exp: 1.8}) {
    const k = P.k;
    P.add(P.hips, lathe([[0.0, -comp - 0.02], [abre * 0.97, -comp - 0.02], [abre, -comp], [abre * 0.8, -comp * 0.5], [0.31, 0.0], [0.28, 0.12]].map(([r, y]) => [r * k, y * k]), 48, 0, Math.PI * 2, dob), pano('saia' + P.f.nome, cor), true);
  },
  frente(P, cor, w, h, y, z = 0.31, key = 'frente', ink = false) {         // placa curva na frente do tronco
    const k = P.k;
    const g = new THREE.CylinderGeometry(z * k, z * k, h * k, 24, 1, true, -w / 2, w);
    g.translate(0, y * k, 0);
    P.add(P.hips, g, pano(key + P.f.nome, cor), ink);
  },
  bola(parent, P, cor, pos, esc, key, ink = false, kind = 'liso') {
    const M = new THREE.Matrix4().compose(new THREE.Vector3(...pos).multiplyScalar(P.k), new THREE.Quaternion(), new THREE.Vector3(...esc).multiplyScalar(P.k));
    return P.add(parent, SPH, kind === 'pano' ? pano(key + P.f.nome, cor) : liso(key + P.f.nome, cor), ink, M);
  },
  bolaRot(parent, P, cor, pos, esc, eul, key, ink = false) {
    const M = new THREE.Matrix4().compose(new THREE.Vector3(...pos).multiplyScalar(P.k), new THREE.Quaternion().setFromEuler(new THREE.Euler(...eul)), new THREE.Vector3(...esc).multiplyScalar(P.k));
    return P.add(parent, SPH, liso(key + P.f.nome, cor), ink, M);
  },
  tubo(parent, P, cor, pts, r, key, ink = false) {
    const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p).multiplyScalar(P.k)));
    return P.add(parent, new THREE.TubeGeometry(curve, 48, r * P.k, 10, false), liso(key + P.f.nome, cor), ink);
  },
};

// peça presa na cabeça, em unidades do rosto (x ±0.58, y ±0.6, z ±0.5)
export function naCabeca(P, mat, geo, pos, esc, eul = [0, 0, 0], ink = false) {
  const M = new THREE.Matrix4().compose(new THREE.Vector3(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(...eul)), new THREE.Vector3(...esc));
  return P.add(P.head, geo, mat, ink, M);
}
// ponto na superfície da frente do rosto (para óculos, bigode)
export const zRosto = (x, y) => 0.5 * Math.sqrt(Math.max(0, 1 - (x / 0.58) ** 2 - (y / 0.6) ** 2));
