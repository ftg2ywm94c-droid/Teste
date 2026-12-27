// @ts-nocheck
// Efeitos de render da câmara (auditoria técnica de 27/12/2026). Cada item liga/desliga por --props '{"fx":"inst,pbr,refl,bloom,vol,grade"}'
// (padrão: todos ligados) para medir o custo de cada um. Tudo roda em CPU (SwiftShader/ANGLE), então os valores são contidos.
import * as THREE from 'three';
import {getInputProps} from 'remotion';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
import {ShaderPass} from 'three/examples/jsm/postprocessing/ShaderPass.js';
import {Reflector} from 'three/examples/jsm/objects/Reflector.js';

export const TODOS = ['inst', 'pbr', 'refl', 'bloom', 'vol', 'grade'];
export function lerFX() {
  const p = getInputProps() || {};
  const l = typeof p.fx === 'string' ? p.fx.split(',').map((s) => s.trim()).filter(Boolean) : TODOS;
  return Object.fromEntries(TODOS.map((k) => [k, l.includes(k)]));
}

// VALORES (declarados no relatório)
export const VAL = {
  inst: {minimo: 6},                                                       // grupos com ≥ 6 malhas iguais viram 1 InstancedMesh
  folhas: {n: 360, semente: 11},                                           // espalhamento procedural de folhas na calçada/rua
  refl: {res: 0.35, opac: 0.22, fresnel: 3.0, cor: 0xffffff},             // reflexo planar do piso epóxi do galpão
  bloom: {forca: 0.45, raio: 0.35, limiar: 2.2, res: 0.5},                 // só o que passa de 2,2 em HDR linear (emissivos, LED, giroflex); cadeia de 5 mips a partir de 1/2 resolução
  vol: {opac: 0.16, ruido: 0.35},                                         // cones de luz aditivos nas luminárias e no spot
  grade: {lift: [0.008, 0.008, 0.012], gamma: [1.0, 1.0, 0.99], gain: [1.02, 1.01, 0.99], sat: 1.06, contraste: 1.06, vinheta: 0.22},
};

// 1. INSTANCIAMENTO: malhas estáticas repetidas (mesma geometria + mesmo material) viram InstancedMesh; os subgrupos animados ficam de fora
export function instanciar(W, animados) {
  W.updateMatrixWorld(true);
  const fora = new Set(); for (const a of animados) a && a.traverse((o) => fora.add(o));
  const grupos = new Map();
  W.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || fora.has(o) || o.children.length || Array.isArray(o.material) || !o.geometry.parameters || o.material.transparent || o.isSkinnedMesh) return;
    const k = o.geometry.type + JSON.stringify(o.geometry.parameters) + '|' + o.material.uuid;
    (grupos.get(k) || grupos.set(k, []).get(k)).push(o);
  });
  let antes = 0, depois = 0;
  for (const lista of grupos.values()) {
    if (lista.length < VAL.inst.minimo) continue;
    const m0 = lista[0], im = new THREE.InstancedMesh(m0.geometry, m0.material, lista.length);
    lista.forEach((o, i) => im.setMatrixAt(i, o.matrixWorld)); im.instanceMatrix.needsUpdate = true;
    im.castShadow = lista.some((o) => o.castShadow); im.receiveShadow = lista.some((o) => o.receiveShadow); im.computeBoundingSphere();
    for (const o of lista) o.parent.remove(o);
    W.add(im); antes += lista.length; depois += 1;
  }
  return {malhas_unidas: antes, instancias: depois};
}
// espalhamento procedural (InstancedMesh): folhas secas na calçada e na beira da rua, semente fixa (mesmo resultado em todo quadro)
export function folhasProcedurais(area, matFolha) {
  const {n, semente} = VAL.folhas; let s = semente * 7919;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const geo = new THREE.PlaneGeometry(0.11, 0.07); geo.rotateX(-Math.PI / 2);
  const im = new THREE.InstancedMesh(geo, matFolha, n); const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    // mais folhas perto do meio-fio (distribuição em z concentrada)
    const x = area.x0 + rnd() * (area.x1 - area.x0), z = area.z0 + Math.pow(rnd(), 1.8) * (area.z1 - area.z0), y0 = area.y || 0;
    e.set(rnd() * 0.25, rnd() * Math.PI * 2, rnd() * 0.25); q.setFromEuler(e); const k = 0.7 + rnd() * 0.7; sc.set(k, 1, k);
    m.compose(v.set(x, y0 + 0.004 + rnd() * 0.004, z), q, sc); im.setMatrixAt(i, m);
    im.setColorAt(i, new THREE.Color().setHSL(0.07 + rnd() * 0.06, 0.55, 0.28 + rnd() * 0.18));
  }
  im.receiveShadow = true; im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere();
  return im;
}
// 2. PBR desligado (só para medir o custo): tira os mapas e deixa a cor base
export function semPBR(W) {
  W.traverse((o) => { if (!o.isMesh) return; for (const m of [].concat(o.material)) if (m.isMeshStandardMaterial) { m.map = m.normalMap = m.roughnessMap = m.metalnessMap = m.aoMap = null; m.needsUpdate = true; } });
}
// 3. REFLEXO PLANAR: Reflector em resolução reduzida (borra o reflexo como piso epóxi) misturado por Fresnel sobre o concreto
export function pisoReflexivo(w, d, W, H) {
  const {res, opac, fresnel, cor} = VAL.refl;
  const r = new Reflector(new THREE.PlaneGeometry(w, d), {textureWidth: Math.round(W * res), textureHeight: Math.round(H * res), color: cor, clipBias: 0.003});
  const m = r.material; m.transparent = true; m.depthWrite = false;
  m.uniforms.opac = {value: opac}; m.uniforms.fres = {value: fresnel};
  m.vertexShader = m.vertexShader.replace('void main() {', 'varying vec3 vMundo;\nvoid main() {\n vMundo = (modelMatrix * vec4(position, 1.0)).xyz;');
  m.fragmentShader = m.fragmentShader.replace('void main() {', 'uniform float opac; uniform float fres; varying vec3 vMundo;\nvoid main() {')
    .replace('gl_FragColor = vec4( blendOverlay( base.rgb, color ), 1.0 );',
      'vec3 vd = normalize(cameraPosition - vMundo); float f = pow(1.0 - clamp(vd.y, 0.0, 1.0), fres);\n gl_FragColor = vec4( base.rgb * color, opac * (0.35 + 0.65 * f) );');
  r.rotation.x = -Math.PI / 2; r.renderOrder = 1;
  return r;
}
// 5. LUZ VOLUMÉTRICA: cone aditivo sem escrita de profundidade; some na borda (Fresnel), no chão e tem poeira passando (ruído)
const VOL_VS = `varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying vec3 vP;
void main(){ vUv = uv; vec4 mp = modelMatrix * vec4(position,1.0); vP = mp.xyz; vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - mp.xyz); gl_Position = projectionMatrix * viewMatrix * mp; }`;
const VOL_FS = `uniform vec3 cor; uniform float opac; uniform float t; uniform float ruido; varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying vec3 vP;
float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,37.719))) * 43758.5453); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x), mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x), f.y), mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x), mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x), f.y), f.z); }
void main(){ float borda = pow(abs(dot(normalize(vN), normalize(vV))), 1.6);
  float altura = smoothstep(0.0, 0.25, vUv.y) * (0.45 + 0.55 * vUv.y);
  float p = 1.0 - ruido + ruido * n3(vP * 2.2 + vec3(0.0, -t * 0.25, t * 0.12));
  gl_FragColor = vec4(cor * opac * borda * altura * p, 1.0); }`;
export function coneLuz(rTopo, rBase, alt, cor) {
  const geo = new THREE.CylinderGeometry(rTopo, rBase, alt, 40, 1, true); geo.translate(0, -alt / 2, 0);
  const m = new THREE.ShaderMaterial({vertexShader: VOL_VS, fragmentShader: VOL_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: {cor: {value: new THREE.Color(cor)}, opac: {value: VAL.vol.opac}, t: {value: 0}, ruido: {value: VAL.vol.ruido}}});
  const c = new THREE.Mesh(geo, m); c.renderOrder = 5; c.castShadow = c.receiveShadow = false; c.userData.base = new THREE.Color(cor);
  return c;
}
// 6. COLOR GRADING: lift/gamma/gain + saturação + contraste + vinheta, aplicado depois do ACES (espaço de saída). Neutro de propósito
// (regra COR: padrão da rodada 1, realista; sem laranja forte).
const GRADE = {
  uniforms: {tDiffuse: {value: null}, lift: {value: new THREE.Vector3(...VAL.grade.lift)}, gam: {value: new THREE.Vector3(...VAL.grade.gamma)}, gain: {value: new THREE.Vector3(...VAL.grade.gain)},
    sat: {value: VAL.grade.sat}, con: {value: VAL.grade.contraste}, vin: {value: VAL.grade.vinheta}, asp: {value: 1080 / 1920}},
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec3 lift; uniform vec3 gam; uniform vec3 gain; uniform float sat; uniform float con; uniform float vin; uniform float asp; varying vec2 vUv;
  void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = c.rgb;
    x = gain * (x + lift * (1.0 - x)); x = pow(max(x, 0.0), 1.0 / gam);
    float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, sat);
    x = (x - 0.5) * con + 0.5;
    vec2 d = (vUv - 0.5) * vec2(asp, 1.0) * 1.6; x *= 1.0 - vin * smoothstep(0.35, 1.0, dot(d, d));
    gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }`,
};
export function montarComposer(gl, scene, camera, size, fx) {
  const W = size.width * gl.getPixelRatio(), H = size.height * gl.getPixelRatio();
  const rt = new THREE.WebGLRenderTarget(W, H, {samples: 4, type: THREE.HalfFloatType});
  const c = new EffectComposer(gl, rt);
  c.addPass(new RenderPass(scene, camera));
  if (fx.bloom) c.addPass(new UnrealBloomPass(new THREE.Vector2(W * VAL.bloom.res, H * VAL.bloom.res), VAL.bloom.forca, VAL.bloom.raio, VAL.bloom.limiar));
  c.addPass(new OutputPass());
  if (fx.grade) { const g = new ShaderPass(GRADE); g.uniforms.asp.value = W / H; c.addPass(g); }
  return c;
}
