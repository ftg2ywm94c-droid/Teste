// @ts-nocheck
// Sombreamento dos bonecos portado do model.frag.glsl da animation-engine (rodada 2 do piloto):
// rosto com luz lateral em dois tons (keyTint/shadowTint do "dawn"), faixa de sombra do cabelo e borda escura própria;
// roupa/cabelo com dois tons arroxeado->quente; membros com o termo k>=8; borda dourada ("strip") do lado oposto à luz
// lateral, igual à engine. Contorno: casco invertido com espessura constante EM PIXELS (não afina com a distância).
import * as THREE from 'three';

export const TOON = {sun: new THREE.Vector3(-0.55, 0.62, 0.56).normalize(), gain: {value: 1.0}, sat: {value: 0.92}, rim: {value: 1.8}};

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
  vec3 ink = vec3(0.10, 0.07, 0.13);
  if (kind == 0) {            // rosto (k=4)
    float key = smoothstep(-0.49, 0.32, sweep + 0.05);
    vec3 shadowTint = vec3(0.432, 0.302, 0.459), keyTint = vec3(1.19, 0.996, 0.76);
    float band = smoothstep(0.11, 0.47, vQ.y + 0.04 * vQ.x + 0.05 * vQ.z);
    col *= mix(shadowTint, keyTint, key) * mix(vec3(1.0), vec3(0.698, 0.682, 0.831), band);
    col += vec3(0.079, 0.081, 0.123) * sat1(-n.y) * col;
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
export function toonMat(key, {tint = '#ffffff', map = null, kind = 1, rim = true} = {}) {
  if (cache[key]) return cache[key];
  const c = new THREE.Color(tint);
  // cores de entrada em espaço de tela (como na engine): sem conversão de cor do three
  const m = new THREE.ShaderMaterial({
    uniforms: {
      map: {value: map}, hasMap: {value: map ? 1 : 0}, tint: {value: new THREE.Vector3(...(c.toArray ? c.convertLinearToSRGB().toArray() : [1, 1, 1]))},
      L: {value: TOON.sun}, kind: {value: kind}, gain: TOON.gain, sat_: TOON.sat, rimGain: TOON.rim, rimOn: {value: rim ? 1 : 0},
      faceScaleY: {value: 1},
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
