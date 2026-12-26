// @ts-nocheck
// Piloto Remotion + Three.js: os 10 s iniciais do "Jarro vazio" com a mesma câmera, os mesmos bonecos (primitivas
// montadas nas posições exportadas da animation-engine) e os mesmos modelos do salão/jarro/pedestal/tigela.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RGBELoader} from 'three/examples/jsm/loaders/RGBELoader.js';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/examples/jsm/postprocessing/GTAOPass.js';
import {BokehPass} from 'three/examples/jsm/postprocessing/BokehPass.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
import {ShaderPass} from 'three/examples/jsm/postprocessing/ShaderPass.js';
// gradação final no espírito do finish.frag.glsl da engine: saturação, contraste em torno de .43, tom quente,
// teto suave dos brancos e vinheta (aplicada depois do ACES, sobre a imagem em sRGB)
const GRADE = {
  uniforms: {tDiffuse: {value: null}},
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv;
    void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb;
      float g = dot(c, vec3(.299,.587,.114));
      c = mix(vec3(g), c, 1.32);
      c *= vec3(1.05, .985, .90);
      c = (c - .43) * 1.10 + .43;
      c = min(c, vec3(.891)) + .126 * (1. - exp(-max(c - .891, 0.) * 7.98));
      vec2 m = (vUv - .5) * vec2(1.24, 1.);
      c *= 1. - .30 * pow(dot(m, m), 1.52);
      gl_FragColor = vec4(c, 1.); }`,
};
import {faceTexture, jarTexture, outfitTexture} from './paint';
import {INK, TOON, toonMat} from './toon';
import {evalRig, pushIn, RIGGED} from './rig';
const disp = (t) => { t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true; return t; };

// ------------------------------------------------------------------------------------------------ carga
let DATA = null;
export const loadAll = async () => {
  if (DATA) return DATA;
  const fr = await (await fetch(staticFile('data/frames.json'))).json();
  const meta = await (await fetch(staticFile('data/assets.json'))).json();
  const geo = {};
  for (const [nm, m] of Object.entries(meta)) {
    const buf = await (await fetch(staticFile(`data/${nm}.bin`))).arrayBuffer();
    const f = new Float32Array(buf, 0, m.nv * 7);
    geo[nm] = {pos: f.subarray(0, m.nv * 3), nrm: f.subarray(m.nv * 3, m.nv * 6), mat: f.subarray(m.nv * 6, m.nv * 7),
      tri: new Uint32Array(buf, m.nv * 7 * 4, m.nt)};
  }
  const tl = new THREE.TextureLoader();
  const T = {};
  const names = ['large_sandstone_blocks', 'large_sandstone_blocks_01', 'marble_01', 'clay_plaster', 'castle_wall_slates',
    'dirt', 'grass_path_2'];
  await Promise.all(names.flatMap((n) => ['diff', 'nor', 'rough'].map((k) => new Promise((ok) => {
    tl.load(staticFile(`tex/${n}_${k}.jpg`), (t) => {
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = 8;
      t.colorSpace = k === 'diff' ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      (T[n] ||= {})[k] = t;
      ok();
    });
  }))));
  await Promise.all(['nor', 'rough'].map((k) => new Promise((ok) => tl.load(staticFile(`tex/fabric_pattern_05_${k}.jpg`), (t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.colorSpace = THREE.NoColorSpace;
    (T.fabric ||= {})[k] = t;
    ok();
  }))));
  const hdr = await new RGBELoader().loadAsync(staticFile('tex/sky_1k.hdr'));
  hdr.mapping = THREE.EquirectangularReflectionMapping;
  const words = await (await fetch(staticFile('data/words.json'))).json();
  DATA = {fr, geo, T, hdr, words};
  return DATA;
};

// ------------------------------------------------------------------------------------------------ materiais
export const MAT = {};
export function materials(T) {
  if (MAT.ready) return MAT;
  const std = (o) => new THREE.MeshStandardMaterial(o);
  const pbr = (t, color, rough = 1, extra = {}) => std({map: t.diff, normalMap: t.nor, roughnessMap: t.rough, roughness: rough,
    color: new THREE.Color(color), ...extra});
  const jar = jarTexture();
  MAT[200] = std({map: jar, normalMap: T.clay_plaster.nor, normalScale: new THREE.Vector2(1.4, 1.4), roughnessMap: T.clay_plaster.rough,
    roughness: 0.95});
  MAT[201] = std({color: '#2a1a1e', roughness: 1});
  MAT[202] = pbr(T.large_sandstone_blocks, new THREE.Color(2.05, 1.35, 0.9), 1);             // parede
  MAT[203] = pbr(T.large_sandstone_blocks_01, new THREE.Color(1.42, 1.04, 0.74), 1);          // piso
  MAT[204] = pbr(T.marble_01, '#fff1e2', 0.9);                        // pedestal / mesinha
  MAT[109] = std({color: '#3e3a48', roughness: 0.55, metalness: 0.6});
  MAT[112] = std({color: '#7a5236', roughness: 0.8, normalMap: T.clay_plaster.nor});
  MAT[205] = pbr(T.dirt, '#9a7c94', 1);
  MAT[206] = pbr(T.dirt, '#c49072', 1);
  MAT[208] = new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.04, metalness: 0, transparent: true, opacity: 0.35,
    envMapIntensity: 1.4, clearcoat: 1});
  MAT[209] = std({color: '#56627a', roughness: 0.08, metalness: 0.1});
  MAT[210] = std({color: '#ffb84d', emissive: '#ff9a2a', emissiveIntensity: 3});
  MAT[212] = std({color: '#e0a33c', roughness: 0.3, metalness: 1});
  MAT[213] = std({color: '#c9a271', roughness: 0.8});
  MAT[214] = std({color: '#9e2e8a', roughness: 0.85, normalMap: T.fabric.nor});
  MAT[215] = std({color: '#c9a07a'});
  MAT[216] = pbr(T.castle_wall_slates, new THREE.Color(2.3, 1.85, 1.6), 1);
  MAT[217] = pbr(T.grass_path_2, new THREE.Color(1.25, 1.15, 0.6), 1);
  MAT[218] = pbr(T.dirt, new THREE.Color(2.4, 1.75, 1.3), 1);
  MAT.ink = new THREE.MeshBasicMaterial({color: '#1a1220', side: THREE.BackSide});
  MAT.limb = std({color: '#4b4760', roughness: 0.6});
  MAT.mitten = std({color: '#4a2a1c', roughness: 0.55});
  MAT.cuff = std({color: '#e2a93a', roughness: 0.3, metalness: 0.9});
  MAT.red = std({color: '#d4161f', roughness: 0.35});
  MAT.gold = std({color: '#f0b62c', roughness: 0.25, metalness: 0.9});
  MAT.fabric = (color, map) => std({color, map, normalMap: T.fabric.nor, normalScale: new THREE.Vector2(0.6, 0.6),
    roughnessMap: T.fabric.rough, roughness: 1});
  MAT.ready = true;
  return MAT;
}

// UV planar por eixo dominante (pedra/piso sem esticar, escala em metros)
const TILE = {202: 2.4, 203: 2.8, 204: 1.4, 205: 3, 206: 2, 216: 6, 217: 14, 218: 10, 112: 1.5};
function boxUV(pos, nrm, k) {
  const s = TILE[k] || 2;
  const n = pos.length / 3;
  const uv = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) {
    const ax = Math.abs(nrm[i * 3]), ay = Math.abs(nrm[i * 3 + 1]), az = Math.abs(nrm[i * 3 + 2]);
    const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2];
    let u, v;
    if (ay >= ax && ay >= az) [u, v] = [x, z];
    else if (ax >= az) [u, v] = [z, y];
    else [u, v] = [x, y];
    uv[i * 2] = u / s;
    uv[i * 2 + 1] = v / s;
  }
  return uv;
}
function jarUV(lpos) {
  const n = lpos.length / 3;
  const uv = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) {
    const x = lpos[i * 3], y = lpos[i * 3 + 1], z = lpos[i * 3 + 2];
    uv[i * 2] = (Math.atan2(z, x) + Math.PI) / (2 * Math.PI);
    uv[i * 2 + 1] = y / 1.6;
  }
  return uv;
}

const m3 = (a) => new THREE.Matrix4().set(a[0], a[1], a[2], 0, a[3], a[4], a[5], 0, a[6], a[7], a[8], 0, 0, 0, 0, 1);
const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]);

// modelo do Blender (mesmo .npz do pipeline atual) dividido por material; worldUV = uv em coordenada de mundo
const HERO_CACHE = {};
export function heroGroup(D, name, o, P, scale, staticWorld) {
  const key = name + (staticWorld ? JSON.stringify(o) : '');
  const g = D.geo[name];
  const M = m3(P).premultiply(new THREE.Matrix4().makeTranslation(o[0], o[1], o[2]));
  M.multiply(new THREE.Matrix4().makeScale(scale, scale, scale));
  if (!HERO_CACHE[key]) {
    const by = {};
    for (let i = 0; i < g.tri.length; i++) {
      const vi = g.tri[i];
      const k = Math.round(g.mat[vi]);
      (by[k] ||= []).push(vi);
    }
    const grp = new THREE.Group();
    for (const [ks, idx] of Object.entries(by)) {
      const k = +ks;
      const pos = new Float32Array(idx.length * 3), nrm = new Float32Array(idx.length * 3);
      idx.forEach((vi, j) => {
        for (let c = 0; c < 3; c++) {
          pos[j * 3 + c] = g.pos[vi * 3 + c];
          nrm[j * 3 + c] = g.nrm[vi * 3 + c];
        }
      });
      const geom = new THREE.BufferGeometry();
      geom.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      geom.setAttribute('normal', new THREE.BufferAttribute(nrm, 3));
      let uv;
      if (k === 200 || k === 201) uv = jarUV(pos);
      else {
        // uv em mundo: aplica a transformação estática para a pedra não mudar de escala entre modelos
        const wp = pos.slice(), wn = nrm.slice();
        const tv = new THREE.Vector3();
        const nm = new THREE.Matrix3().getNormalMatrix(M);
        for (let j = 0; j < idx.length; j++) {
          tv.set(pos[j * 3], pos[j * 3 + 1], pos[j * 3 + 2]).applyMatrix4(M);
          wp[j * 3] = tv.x; wp[j * 3 + 1] = tv.y; wp[j * 3 + 2] = tv.z;
          tv.set(nrm[j * 3], nrm[j * 3 + 1], nrm[j * 3 + 2]).applyMatrix3(nm);
          wn[j * 3] = tv.x; wn[j * 3 + 1] = tv.y; wn[j * 3 + 2] = tv.z;
        }
        uv = boxUV(wp, wn, k);
      }
      geom.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
      const mesh = new THREE.Mesh(geom, MAT[k] || MAT[213]);
      mesh.castShadow = k !== 195 && k !== 210;
      mesh.receiveShadow = true;
      grp.add(mesh);
    }
    HERO_CACHE[key] = grp;
  }
  const grp = HERO_CACHE[key];
  grp.matrixAutoUpdate = false;
  grp.matrix.copy(M);
  grp.matrixWorldNeedsUpdate = true;
  return grp;
}

// ------------------------------------------------------------------------------------------------ bonecos
function gridGeom(pts, rows, cols) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts), 3));
  const uv = new Float32Array(rows * cols * 2);
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    uv[(r * cols + c) * 2] = c / (cols - 1);
    uv[(r * cols + c) * 2 + 1] = r / (rows - 1);
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  const idx = [];
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < cols - 1; c++) {
    const a = r * cols + c, b = a + 1, d = a + cols, e = d + 1;
    idx.push(a, b, d, b, e, d);
  }
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// lathe da engine: x = r sin a, z = r cos a; começa em a = pi para a frente (+z) cair no meio da textura (u = 0,5)
function latheGeom(r, h, n, depth = 1) {
  const pts = [];
  for (let i = 0; i < r.length; i++) for (let j = 0; j < n; j++) {
    const a = Math.PI + (j / (n - 1)) * 2 * Math.PI;
    pts.push(r[i] * Math.sin(a), h[i], r[i] * Math.cos(a) * depth);
  }
  const g = gridGeom(pts, r.length, n);
  const hmax = Math.max(...h);
  const uv = g.attributes.uv;
  for (let i = 0; i < r.length; i++) for (let j = 0; j < n; j++) uv.setY(i * n + j, h[i] / hmax);
  return g;
}
const SPH = new THREE.SphereGeometry(1, 24, 16);
const CYL = new THREE.CylinderGeometry(1, 1, 1, 12, 1);
const BOX = new THREE.BoxGeometry(1, 1, 1);

function inkShell(geom, width) {
  const g = geom.clone();
  const p = g.attributes.position, n = g.attributes.normal;
  for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * width, p.getY(i) + n.getY(i) * width, p.getZ(i) + n.getZ(i) * width);
  return new THREE.Mesh(g, MAT.ink);
}

const FACE = {}, OUTFIT = {}, SKIN = {}, HAIRM = {};
// cores da engine (model.frag.glsl): pernas k=8 v<0 / v>0, mãos v=2, punho dourado k=11; cabelo conferido no quadro original
const LIMB = {legA: () => toonMat('legA', {tint: '#4b3f6a', kind: 2}), legB: () => toonMat('legB', {tint: '#272346', kind: 2}),
  mitten: () => toonMat('mitten', {tint: '#3b1b26', kind: 2}), cuff: () => toonMat('cuff', {tint: '#ffa92b', kind: 2})};
const HAIRC = {Rafael: '#56301f', Rival: '#40263a'};
function castGroup(D, fr) {
  const L = D.fr.local;
  const grp = new THREE.Group();
  let cur = null, rig = null, body = null, head0 = null;
  const put = (mesh, M, ink = 0) => {
    mesh.matrixAutoUpdate = false;
    mesh.matrix.copy(M);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    grp.add(mesh);
    if (ink) {
      const s = new THREE.Mesh(mesh.geometry, INK);
      s.matrixAutoUpdate = false;
      s.matrix.copy(M);
      grp.add(s);
    }
  };
  const TR = (p, R) => m3(R).premultiply(new THREE.Matrix4().makeTranslation(p[0], p[1], p[2]));
  for (const c of fr.calls) {
    const [type, k, slot] = c;
    if (type === 'hero') continue;
    if (type === 'shape' && k === 5) {
      cur = fr.mats[slot];
      const nm = cur[0];
      rig = RIGGED.has(nm) ? evalRig(nm, fr.t, D.words) : null;
      const [, , , p, R] = c;
      body = {hip: v3(p), up: new THREE.Vector3(R[1], R[4], R[7]).normalize(), s: rig ? rig.corpo_squash : 1};
      head0 = null;
    }
    const sp = cur || fr.mats[0];
    const [name, style, expr, skin, bodyC, clothes, hair, hat, cheek] = sp;
    // squash: o que está acima do quadril sobe/desce junto com o topo do corpo (cabeça, cabelo, gravata, ombros)
    const lift = (P) => {
      if (!rig || !body) return P;
      const V = v3(P), h = V.clone().sub(body.hip).dot(body.up);
      return V.add(body.up.clone().multiplyScalar((body.s - 1) * Math.min(Math.max(h, 0), 1.136))).toArray();
    };
    if (type === 'shape') {
      const [, , , p, R, r, h, n, depth] = c;
      const g = latheGeom(r, h, Math.max(n, 33), depth);
      let mat;
      if (k === 5) {
        const st = name === 'Rafael' ? 'waiter' : name === 'Rival' ? 'swept' : null;
        if (st) mat = toonMat('outfit' + st, {map: disp(outfitTexture(st)), kind: 1});
        else mat = toonMat('body' + bodyC, {tint: bodyC, kind: 1});
      } else mat = toonMat('s' + k + hat + clothes, {tint: k === 6 ? hat : clothes, kind: 1});
      const sq = k === 5 && rig ? rig.corpo_squash : 1;
      put(new THREE.Mesh(g, mat), TR(p, R).multiply(new THREE.Matrix4().makeScale(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq))), k === 5 ? 0.036 : 0.028);
    } else if (type === 'skull') {
      const [, , , head, H, who, ratio] = c;
      if (!SKIN.geo) {
        const [rows, cols] = L.skull_shape;
        const g = gridGeom(L.skull, rows, cols);
        const uv = g.attributes.uv, p = g.attributes.position;
        for (let i = 0; i < p.count; i++) {
          const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
          if (z > -0.05) uv.setXY(i, 0.5 + x / 1.1, 0.5 + y / 1.05);
          else uv.setXY(i, 0.02, 0.98);
        }
        SKIN.geo = g;
      }
      let mat, hp = head, HM = m3(H);
      if (rig) {
        mat = toonMat('rig' + name, {tint: skin, kind: 0});
        const u = mat.uniforms;
        u.uRig.value = 1;
        u.uEye.value.set(rig.olho_efetivo, rig.pupila_tamanho, rig.olhar_x, rig.olhar_y);
        u.uBrow.value.set(rig.sobrancelha_altura, rig.sobrancelha_angulo, 0, 0);
        u.uMouth.value.set(rig.boca_abertura, rig.boca_largura, rig.boca_curva, 0);
        u.uFx.value.set(rig.bochecha, rig.lagrima, rig.suor, rig.boca_ondulada);
        u.uMouth.value.w = rig.boca_assimetria;
        u.uDraw.value.set(rig.iris, rig.dentes, rig.simbolo, rig.sobrancelha_assimetria);
        u.uDraw2.value.set(rig.pele_verde, rig.olheira, 0, 0);
        // sobrancelha: um tom mais escuro que o cabelo do personagem
        const bc = new THREE.Color(HAIRC[name] || hair).convertLinearToSRGB().multiplyScalar(0.62);
        u.uBrowC.value.set(bc.r, bc.g, bc.b);
        const cc = new THREE.Color(cheek).convertLinearToSRGB();
        u.uCheek.value.set(cc.r, cc.g, cc.b);
        // cabeça: giro (eixo vertical local) e inclinação (eixo frontal local), em volta do centro da cabeça
        HM = m3(H).multiply(new THREE.Matrix4().makeRotationY(THREE.MathUtils.degToRad(rig.cabeca_giro)))
          .multiply(new THREE.Matrix4().makeRotationZ(THREE.MathUtils.degToRad(rig.cabeca_inclinacao)));
        hp = lift(head);
      } else mat = toonMat('face' + name + expr, {map: disp(faceTexture(skin, cheek, expr)), kind: 0});
      head0 = {head: v3(head), hp: v3(hp), rel: HM.clone().multiply(m3(H).transpose())};
      const M = HM.clone().premultiply(new THREE.Matrix4().makeTranslation(hp[0], hp[1], hp[2]))
        .multiply(new THREE.Matrix4().makeScale(0.962 * ratio / 1.05, 0.935, 0.962 * 0.974));
      put(new THREE.Mesh(SKIN.geo, mat), M, 0.042);
    } else if (type === 'hair') {
      const [, , , head, H, who] = c;
      const gk = 'hair' + who;
      if (!HAIRM[gk]) {
        const [rows, cols] = L[gk + '_shape'];
        HAIRM[gk] = gridGeom(L[gk], rows, cols);
      }
      const col = HAIRC[name] || hair;
      const mat = toonMat('hair' + col, {tint: col, kind: 1});
      const M = head0 ? head0.rel.clone().multiply(m3(H)).premultiply(new THREE.Matrix4().makeTranslation(head0.hp.x, head0.hp.y, head0.hp.z)) : TR(head, H);
      put(new THREE.Mesh(HAIRM[gk], mat), M, 0.023);
    } else if (type === 'ball') {
      let [, , , p, s, R] = c;
      let Mrel = null;
      if (rig && head0 && (k === 6 || k === 7) && v3(p).distanceTo(head0.head) < 1.0) {
        // volume de cabelo preso à cabeça: acompanha giro/inclinação e o squash
        const q = v3(p).sub(head0.head).applyMatrix4(head0.rel).add(head0.hp);
        p = q.toArray();
        Mrel = head0.rel;
      } else if (rig && (k === 32 || k === 48)) p = lift(p);
      let mat;
      if (k === 8) mat = slot === 2 ? LIMB.mitten() : slot < 0 ? LIMB.legA() : LIMB.legB();
      else if (k === 11) mat = LIMB.cuff();
      else if (k === 32) mat = toonMat('red', {tint: '#f31e2c', kind: 2, rim: false});
      else if (k === 48) mat = toonMat('gold', {tint: '#ffc23a', kind: 2, rim: false});
      else if (k === 6) mat = toonMat('hair' + (HAIRC[name] || hair), {tint: HAIRC[name] || hair, kind: 1});
      else if (k === 15) mat = toonMat('shoe', {tint: '#eb384e', kind: 2});
      else mat = toonMat('b' + hat, {tint: hat, kind: 1});
      const M = TR(p, R).multiply(new THREE.Matrix4().makeScale(s[0], s[1], s[2]));
      if (Mrel) {
        const Rm = Mrel.clone().multiply(m3(R));
        M.copy(Rm.premultiply(new THREE.Matrix4().makeTranslation(p[0], p[1], p[2])).multiply(new THREE.Matrix4().makeScale(s[0], s[1], s[2])));
      }
      put(new THREE.Mesh(SPH, mat), M, k === 6 || k === 7 ? 0.02 / Math.max(s[0], 0.05) * 0 : 0);
      if (k === 6 || k === 7) {
        const sh = new THREE.Mesh(SPH, INK);
        sh.matrixAutoUpdate = false;
        sh.matrix.copy(M);
        grp.add(sh);
      }
    } else if (type === 'rod') {
      const [, , , a, b, r] = c;
      const A = v3(a), B = v3(b), d = B.clone().sub(A), len = d.length();
      const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
      const M = new THREE.Matrix4().compose(A.clone().add(B).multiplyScalar(0.5), q, new THREE.Vector3(r, len, r));
      put(new THREE.Mesh(CYL, slot < 0 ? LIMB.legA() : LIMB.legB()), M);
    } else if (type === 'leg') {
      let [, , side, a, j, b, r] = c;
      if (rig && r > 0.0305) { // braço: ombro acompanha o squash do corpo (a mão fica onde a engine pôs)
        const a2 = lift(a);
        j = v3(j).add(v3(a2).sub(v3(a)).multiplyScalar(0.5)).toArray();
        a = a2;
      }
      const A = v3(a), J = v3(j), B = v3(b);
      const bend = J.clone().sub(A.clone().add(B).multiplyScalar(0.5));
      const pts = [];
      for (let i = 0; i <= 16; i++) {
        const t = i / 16;
        pts.push(A.clone().lerp(B, t).add(bend.clone().multiplyScalar(4 * t * (1 - t))));
      }
      const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, r, 10, false);
      put(new THREE.Mesh(g, side < 0 ? LIMB.legA() : LIMB.legB()), new THREE.Matrix4());
      // tampa nas pontas (articulações arredondadas)
      for (const P of [A, B]) put(new THREE.Mesh(SPH, side < 0 ? LIMB.legA() : LIMB.legB()), new THREE.Matrix4().compose(P, new THREE.Quaternion(), new THREE.Vector3(r, r, r)));
    } else if (type === 'box') {
      const [, , , p, s, R] = c;
      put(new THREE.Mesh(BOX, toonMat('gold', {tint: '#ffc23a', kind: 2, rim: false})), TR(p, R).multiply(new THREE.Matrix4().makeScale(s[0], s[1], s[2])));
    } else if (type === 'grid') {
      const [, , , rows, cols, pts] = c;
      put(new THREE.Mesh(gridGeom(pts, rows, cols), toonMat('g' + hat, {tint: hat, kind: 1})), new THREE.Matrix4(), 0.023);
    }
  }
  return grp;
}

// ------------------------------------------------------------------------------------------------ céu
export function skyDome(sunDir) {
  const g = new THREE.SphereGeometry(800, 48, 24);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {L: {value: new THREE.Vector3(...sunDir).normalize()}},
    vertexShader: 'varying vec3 vd; void main(){ vd = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 vd; uniform vec3 L;
      float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
      float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p*=2.03;a*=.5;}return s;}
      void main(){ vec3 d=normalize(vd); float h=max(d.y,0.), mu=dot(d,L);
        vec3 hor=vec3(1.1,.72,.48), mid=vec3(1.0,.55,.62), zen=vec3(.45,.40,.80);
        vec3 c=mix(hor,mid,smoothstep(0.,.22,h)); c=mix(c,zen,smoothstep(.16,.75,h));
        c=mix(c,vec3(1.18,.84,.52),.55*pow(max(mu,0.),6.)*(1.-smoothstep(0.,.5,h)));
        vec2 p=d.xz/(h+.10); float ci=fbm(p*vec2(.35,1.6));
        c=mix(c,vec3(1.1,.85,.72),.35*smoothstep(.55,.8,ci)*smoothstep(.12,.35,h));
        vec2 q=p*.32; float w=fbm(q*.7); float dens=fbm(q+1.3*w);
        float cov=smoothstep(.50,.56,dens)*smoothstep(.015,.07,h)*(1.-smoothstep(.5,.85,h));
        c=mix(c,vec3(1.15,.9,.8),cov*.8);
        c=pow(c,vec3(1.25,1.15,1.0))*vec3(1.05,0.92,0.95); gl_FragColor=vec4(c*1.05,1.); }`,
  });
  const s = new THREE.Mesh(g, m);
  s.frustumCulled = false;
  return s;
}

// ------------------------------------------------------------------------------------------------ cena
const SceneContent = ({D, frame}) => {
  const {gl, scene, camera, size} = useThree();
  const fr = D.fr.frames[Math.min(frame, D.fr.frames.length - 1)];
  const sun = D.fr.sun;

  const world = useMemo(() => {
    materials(D.T);
    const g = new THREE.Group();
    for (const c of D.fr.static) g.add(heroGroup(D, c[1], c[2], c[3], c[4], true));
    // chão de fora (terra batida) e céu
    const ground = new THREE.PlaneGeometry(240, 120);
    ground.rotateX(-Math.PI / 2);
    ground.translate(0, -0.01, -28);
    const uv = ground.attributes.uv, p = ground.attributes.position;
    for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 10, p.getZ(i) / 10);
    const gm = new THREE.Mesh(ground, MAT[218]);
    gm.receiveShadow = true;
    g.add(gm);
    g.add(skyDome(sun));
    return g;
  }, [D]);

  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromEquirectangular(D.hdr).texture;
    scene.environmentIntensity = 0.35;
    scene.fog = new THREE.Fog('#ffc2a6', 14, 160);
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.18;
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.PCFSoftShadowMap;
    gl.outputColorSpace = THREE.SRGBColorSpace;
  }, [gl, scene, D]);

  const light = useMemo(() => {
    const l = new THREE.DirectionalLight('#ffc48a', 3.9);
    l.castShadow = true;
    l.shadow.mapSize.set(4096, 4096);
    l.shadow.camera.left = -11; l.shadow.camera.right = 11; l.shadow.camera.top = 11; l.shadow.camera.bottom = -11;
    l.shadow.camera.near = 1; l.shadow.camera.far = 80;
    l.shadow.bias = -0.0004; l.shadow.normalBias = 0.03;
    l.shadow.radius = 4;
    const c = new THREE.Vector3(0, 0, -1.5);
    l.position.copy(c.clone().add(new THREE.Vector3(...sun).normalize().multiplyScalar(40)));
    l.target.position.copy(c);
    return l;
  }, [sun]);

  const dyn = useMemo(() => {
    const g = new THREE.Group();
    for (const c of fr.calls) if (c[0] === 'hero') g.add(heroGroup(D, c[1], c[2], c[3], c[4], false));
    const cg = castGroup(D, fr);
    g.add(cg);
    g.userData.cast = cg;
    return g;
  }, [D, frame]);
  useEffect(() => () => {
    const keep = new Set([SPH, CYL, BOX, SKIN.geo, ...Object.values(HAIRM)]);
    dyn.userData.cast.traverse((o) => o.isMesh && !keep.has(o.geometry) && o.geometry.dispose());
  }, [dyn]);

  // câmera = a mesma da engine (olho, direção, campo de visão vertical)
  camera.fov = fr.fov;
  camera.near = 0.06;
  camera.far = 1200;
  camera.aspect = size.width / size.height;
  const pin = pushIn(fr.t, D.words);
  const eyeP = [0, 1, 2].map((i) => fr.eye[i] + fr.dir[i] * fr.focus * pin);
  camera.position.set(...eyeP);
  camera.up.set(...fr.up);
  camera.lookAt(eyeP[0] + fr.dir[0], eyeP[1] + fr.dir[1], eyeP[2] + fr.dir[2]);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();

  const composer = useMemo(() => {
    const W = size.width * gl.getPixelRatio(), H = size.height * gl.getPixelRatio();
    const rt = new THREE.WebGLRenderTarget(W, H, {samples: 4, type: THREE.HalfFloatType});
    const c = new EffectComposer(gl, rt);
    c.addPass(new RenderPass(scene, camera));
    const ao = new GTAOPass(scene, camera, W, H);
    ao.updateGtaoMaterial({radius: 0.6, distanceExponent: 1.5, thickness: 1.2, scale: 1.0, samples: 16});
    ao.blendIntensity = 0.85;
    c.addPass(ao);
    const bokeh = new BokehPass(scene, camera, {focus: 9, aperture: 0.0016, maxblur: 0.0045});
    c.addPass(bokeh);
    c.addPass(new OutputPass());
    c.bokeh = bokeh;
    return c;
  }, [gl, scene, camera, size]);
  composer.bokeh.uniforms.focus.value = fr.focus;

  useFrame(() => {
    composer.render();
  }, 1);

  return (
    <>
      <primitive object={world} />
      <primitive object={light} />
      <primitive object={light.target} />
      <hemisphereLight args={['#ffc0c8', '#8a5a6a', 0.5]} />
      <primitive object={dyn} />
    </>
  );
};

export const Piloto: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const [D, setD] = useState(DATA);
  const [handle] = useState(() => (DATA ? null : delayRender('carregando dados', {timeoutInMilliseconds: 240000})));
  useEffect(() => {
    if (D) return;
    loadAll().then((d) => {
      setD(d);
      continueRender(handle);
    });
  }, []);
  return (
    <AbsoluteFill style={{backgroundColor: '#f0c2a8'}}>
      {D ? (
        <ThreeCanvas width={width} height={height} linear={false} flat={false} shadows
          gl={{antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: true}}
          camera={{fov: 50, near: 0.06, far: 1200, position: [0, 3, 8]}}>
          <SceneContent D={D} frame={frame} />
        </ThreeCanvas>
      ) : null}
    </AbsoluteFill>
  );
};
