// @ts-nocheck
// Teste de 5 s do boneco 2.5D (caminho 1, decisão do Bruno): Rafael recortado das referências, no palácio da rodada 1,
// câmera numérica deslizando e aproximando, 3 expressões (confiante → surpreso → gargalhada), braço gesticulando, respiração.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {loadAll, materials, heroGroup, skyDome, MAT} from './Piloto';
import {CURVA} from './Tunel';
import {makeComposer} from './post';
import {Boneco25D, carregarRig25D} from './boneco25d';

const eio = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const eoc = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);           // easeOutCubic
const ease01 = (t, a, b, f = eio) => f(Math.min(1, Math.max(0, (t - a) / (b - a))));
const lerp = (a, b, w) => a + (b - a) * w;

export const RAFAEL_POS = [-1.55, 0, 0.15];
// ------------------------------------------------------------------------------------------------ câmera numérica
// Beats: B1 0–1,6 s confiante · B2 1,6–3,3 s surpreso (palavra de impacto em 1,6 s) · B3 3,3–5,0 s gargalhada (impacto 3,3 s)
export const CAM25 = {
  p0: [0.3, 2.95, 6.0], a0: [-1.55, 1.4, 0.15], fov0: 44,
  movs: [
    {nome: 'B1 deslize p/ esquerda aproximando', t0: 0.0, t1: 2.0, curva: 'picoSuave', p: [-0.55, 2.85, 5.35], a: [-1.2, 1.45, 0.15], fov: 44},
    {nome: 'B2 push-in de reação (surpreso)', t0: 1.2, t1: 1.6, curva: 'picoSuave', dp: 'push', pct: 0.08, solta: [2.7, 3.3]},
    {nome: 'B2→B3 órbita p/ direita subindo', t0: 1.0, t1: 4.0, curva: 'picoSuave', p: [0.3, 3.05, 4.9], a: [-1.55, 1.52, 0.15], fov: 43},
    {nome: 'B3 push-in de reação (gargalhada)', t0: 2.9, t1: 3.3, curva: 'picoSuave', dp: 'push', pct: 0.08, solta: [9, 10]},
    {nome: 'B3 freio longo aproximando', t0: 3.0, t1: 5.6, curva: 'freioLongo', p: [-0.1, 2.95, 5.0], a: [-1.5, 1.45, 0.15], fov: 42},
  ],
  deriva: [
    {t0: 0, t1: 1.6, v: [-0.3, 0, 0]},      // lateral p/ esquerda 0,30 m/s
    {t0: 1.6, t1: 3.3, v: [0.32, 0, 0]},    // lateral p/ direita 0,32 m/s
    {t0: 3.3, t1: 5.0, v: [-0.2, 0, -0.22]}, // aproximação 0,22 m/s + lateral p/ esquerda 0,20 m/s
  ],
  zoom: [1.0, 1.1],                          // escala 1,00 → 1,10 pela lente ao longo do teste
};
export function cam25(t) {
  let p = CAM25.p0.slice(), a = CAM25.a0.slice(), fov = CAM25.fov0;
  let pp = CAM25.p0, pa = CAM25.a0, pf = CAM25.fov0;
  const pushes = [];
  for (const m of CAM25.movs) {
    const w = ease01(t, m.t0, m.t1, CURVA[m.curva]);
    if (m.dp === 'push') { pushes.push([m, w]); continue; }
    p = p.map((v, i) => v + (m.p[i] - pp[i]) * w); a = a.map((v, i) => v + (m.a[i] - pa[i]) * w); fov += (m.fov - pf) * w;
    pp = m.p; pa = m.a; pf = m.fov;
  }
  for (const d of CAM25.deriva) {
    const dt = Math.min(Math.max(t - d.t0, 0), d.t1 - d.t0);
    p = p.map((v, i) => v + d.v[i] * dt); a = a.map((v, i) => v + d.v[i] * dt);
  }
  for (const [m, w] of pushes) {
    const hold = 1 - ease01(t, m.solta[0], m.solta[1], CURVA.picoSuave);
    const dir = a.map((v, i) => v - p[i]);
    p = p.map((v, i) => v + dir[i] * m.pct * w * hold);
  }
  const z = lerp(CAM25.zoom[0], CAM25.zoom[1], ease01(t, 0, 5, CURVA.picoSuave));
  fov = 2 * Math.atan(Math.tan((fov * Math.PI) / 360) / z) * 180 / Math.PI;
  return {p, a, fov};
}

// ------------------------------------------------------------------------------------------------ atuação
export function pose25(t) {
  const resp = 0.5 + 0.5 * Math.sin(t * 2 * Math.PI / 2.8);          // respiração: ciclo de 2,8 s
  const bal = 0.012 * Math.sin(t * 2 * Math.PI / 3.6);               // balanço 0,7°
  // cabeça: trocas no quadro da palavra de impacto (1,6 s e 3,3 s), cruzamento de 130 ms, pop com 10 % de overshoot
  const trocas = [[0, 'confiante'], [1.6, 'surpreso'], [3.3, 'gargalhada']];
  // troca seca no quadro da palavra (recorte não dissolve bem) + pop de escala: 0,97 no corte, pico 1,045 em 90 ms
  // (overshoot), assenta em 1,00 aos 200 ms (easeOutCubic)
  let exp = 'confiante', pop = 0;
  for (const [ti, e] of trocas) if (t >= ti) {
    exp = e;
    const dt = t - ti;
    if (ti > 0 && dt < 0.2) pop = dt < 0.09 ? lerp(-0.03, 0.045, eoc(dt / 0.09)) : lerp(0.045, 0, eoc((dt - 0.09) / 0.11));
  }
  const expB = null, mix = 1;
  // gargalhada: corpo pula de leve no ritmo do riso (3,5 Hz), cabeça vai para trás
  const ri = ease01(t, 3.25, 3.45);
  const pulo = ri * 0.022 * Math.abs(Math.sin(t * Math.PI * 3.5));
  const inclina = lerp(0.035, -0.025, ease01(t, 1.55, 1.75, eoc)) * (1 - ri) + ri * (-0.05 + 0.03 * Math.sin(t * Math.PI * 7));
  // braço direito da tela: sobe girando no ombro (1,25–1,6 s), troca para a mão aberta acenando, gesticula, desce (3,0–3,4 s)
  const sobe = ease01(t, 1.25, 1.6, CURVA.picoSuave), desce = ease01(t, 3.0, 3.38, CURVA.picoSuave);
  let bracoE;
  if (t < 1.6) bracoE = {peca: 'repouso', rot: 2.6 * sobe};
  else if (t < 3.19) bracoE = {peca: 'acena', rot: 0.14 * Math.sin((t - 1.6) * 2 * Math.PI * 1.6) * ease01(t, 1.6, 1.8) - 2.6 * Math.max(0, desce - 0) * 0};
  else bracoE = {peca: 'repouso', rot: 2.6 * (1 - desce)};
  if (t >= 3.0 && t < 3.19) bracoE.rot += -0.9 * ease01(t, 3.0, 3.19, eio);           // começa a descer ainda na mão aberta
  // braço esquerdo da tela: acompanha a respiração; na gargalhada vai para a barriga (palma para cima)
  const bracoD = {peca: 'repouso', rot: 0.03 * Math.sin(t * 2 * Math.PI / 2.8) + ri * 0.08 * Math.sin(t * Math.PI * 7)};
  return {respira: resp, balanco: bal, pulo, cabeca: {exp, expB, mix, inclina, pop}, bracoE, bracoD, frente: {E: t >= 1.6 && t < 3.19}};
}

// ------------------------------------------------------------------------------------------------ cena
const Conteudo = ({D, rig, frame}) => {
  const {gl, scene, camera, size} = useThree();
  const t = frame / 30;
  const sun = D.fr.sun;
  const world = useMemo(() => {
    materials(D.T);
    const g = new THREE.Group();
    for (const c of D.fr.static) g.add(heroGroup(D, c[1], c[2], c[3], c[4], true));
    for (const c of D.fr.frames[0].calls) if (c[0] === 'hero' && c[1] !== 'agua') g.add(heroGroup(D, c[1], c[2], c[3], c[4], true));
    const ground = new THREE.PlaneGeometry(240, 120);
    ground.rotateX(-Math.PI / 2); ground.translate(0, -0.01, -28);
    const uv = ground.attributes.uv, p = ground.attributes.position;
    for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 10, p.getZ(i) / 10);
    const gm = new THREE.Mesh(ground, MAT[218]); gm.receiveShadow = true; g.add(gm);
    g.add(skyDome(sun));
    return g;
  }, [D]);
  const rafael = useMemo(() => new Boneco25D(rig, {altura: 2.7, x: RAFAEL_POS[0], z: RAFAEL_POS[2]}), [rig]);
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromEquirectangular(D.hdr).texture;
    scene.environmentIntensity = 0.35;
    scene.fog = new THREE.Fog('#ffc2a6', 14, 160);
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.18;
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
    gl.outputColorSpace = THREE.SRGBColorSpace;
  }, [gl, scene, D]);
  const light = useMemo(() => {
    const l = new THREE.DirectionalLight('#ffc48a', 3.9);
    l.castShadow = true; l.shadow.mapSize.set(4096, 4096);
    l.shadow.camera.left = -9; l.shadow.camera.right = 9; l.shadow.camera.top = 9; l.shadow.camera.bottom = -9;
    l.shadow.camera.near = 1; l.shadow.camera.far = 80; l.shadow.bias = -0.0004; l.shadow.normalBias = 0.03; l.shadow.radius = 4;
    const c = new THREE.Vector3(-0.5, 0, -2);
    l.position.copy(c.clone().add(new THREE.Vector3(...sun).normalize().multiplyScalar(40))); l.target.position.copy(c);
    return l;
  }, [sun]);
  const c = cam25(t);
  camera.fov = c.fov; camera.near = 0.06; camera.far = 1200; camera.aspect = size.width / size.height;
  camera.position.set(...c.p); camera.up.set(0, 1, 0); camera.lookAt(...c.a);
  camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  rafael.setPose({...pose25(t), camera: camera.position});
  const comp = useMemo(() => makeComposer(gl, scene, camera, size, {bokeh: true, ao: false}), [gl, scene, camera, size]);
  comp.bokeh.uniforms.focus.value = Math.hypot(RAFAEL_POS[0] - c.p[0], 1.6 - c.p[1], RAFAEL_POS[2] - c.p[2]);
  comp.bokeh.uniforms.aperture.value = 0.0012;
  useFrame(() => comp.render(), 1);
  return (
    <>
      <primitive object={world} />
      <primitive object={light} />
      <primitive object={light.target} />
      <hemisphereLight args={['#ffc0c8', '#8a5a6a', 0.5]} />
      <primitive object={rafael.group} />
    </>
  );
};

export const Teste25D: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const [st, setSt] = useState(null);
  const [handle] = useState(() => delayRender('carregando', {timeoutInMilliseconds: 240000}));
  useEffect(() => { Promise.all([loadAll(), carregarRig25D()]).then(([D, rig]) => { setSt({D, rig}); continueRender(handle); }); }, []);
  return (
    <AbsoluteFill style={{backgroundColor: '#f0c2a8'}}>
      {st ? (
        <ThreeCanvas width={width} height={height} linear={false} flat={false} shadows
          gl={{antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: true}}
          camera={{fov: 45, near: 0.06, far: 1200, position: [0, 3, 8]}}>
          <Conteudo D={st.D} rig={st.rig} frame={frame} />
        </ThreeCanvas>
      ) : null}
    </AbsoluteFill>
  );
};
