// Espinho · LUZ DO DIA: sol branco-quente da direita e um pouco de trás (sombra do agente cai para a esquerda e para a câmera),
// preenchimento azul do céu (sombras azul-lilás, nunca pretas), céu pintado azul-claro com nuvens brancas, HDRI só como luz de ambiente
// e reflexo, névoa clara para a profundidade. Tom: Neutral (world.ts).
import * as THREE from "three";
import { palette, mountLight, paintedSky, setSky } from "../../kit/light";

export const DAY = { sun: [0.85, 0.52, -0.2] as [number, number, number], strength: 3.9, fill: 1.15, warm: "#fff1dc", soft: 1.6,
  skyCol: "#c9dafc", groundCol: "#efe4d6", env: 0.45, fog: [25, 450] as [number, number], fogColor: "#dfe7f5",
  sky: { top: "#3f7ee0", hor: "#bcd4f4" },
  character: { shadow: "#34407e", strength: 0.5, length: 1.3, color: "#fff6ec", ambient: "#e4e6ec" } };

/** NOITE (planos 9-10): lua azul forte de cima, céu azul-marinho claro (nunca preto), lojas e postes acesos (world.ts) */
export const NIGHT = { ...DAY, strength: 0.95, fill: 0.4, warm: "#a9c2ff", skyCol: "#5a72c0", groundCol: "#3a3550", fogColor: "#2c3a66",
  sky: { top: "#0f1d4a", hor: "#3b5a9e" }, character: { ...DAY.character, color: "#c8d6ff", ambient: "#8e9ccc" } };

/** direção do sol por quadro (a referência muda o sol entre os planos: no 11 s a sombra cai para a esquerda, no 8 s para a direita) */
export function mountDay(scene: THREE.Scene, gl: THREE.WebGLRenderer, sun: [number, number, number] = DAY.sun) {
  const P = palette("#f2efe8", "#17b9a6", "#e01a2a"); P.skyTop = new THREE.Color(DAY.sky.top); P.horizon = new THREE.Color(DAY.sky.hor);
  const light = mountLight(scene, gl, P, { sun, strength: DAY.strength, fill: DAY.fill, warm: DAY.warm, soft: DAY.soft, map: 4096, skyCol: DAY.skyCol, groundCol: DAY.groundCol });
  const sky = paintedSky(scene, P, light.sunDir, { halo: 0 });
  const m = sky.material as THREE.ShaderMaterial;
  // nuvens brancas e limpas (sem cinza-azulado) e um céu que clareia devagar até o horizonte
  m.fragmentShader = m.fragmentShader.replace("vec3(0.62, 0.68, 0.82)", "vec3(0.86, 0.89, 0.96)").replace("pow(h, 0.45)", "pow(h, 0.6)")
    // nuvens maiores e mais altas, como na referência
    .replace("vec2 uv = d.xz / max(d.y + 0.12, 0.05) * 1.3;", "vec2 uv = d.xz / max(d.y + 0.12, 0.05) * 0.7 + vec2(uT, uT * 0.35);")
    .replace("uniform float uK;", "uniform float uK; uniform float uT;").replace("smoothstep(0.52, 0.72, n)", "smoothstep(0.38, 0.7, n)");
  m.uniforms.uT = { value: 0 }; m.needsUpdate = true;
  scene.fog = new THREE.Fog(new THREE.Color(DAY.fogColor), DAY.fog[0], DAY.fog[1]);
  return { light, P, sky: m,
    load: async (hdr: string) => { await setSky(scene, gl, hdr, light.sunDir, { env: DAY.env, bg: 1, blur: 0 }); scene.background = null; } };
}
