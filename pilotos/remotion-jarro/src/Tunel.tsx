// @ts-nocheck
// Cena de teste "Ele ouviu o túnel no jarro" (15 s): palácio da rodada 1 + elenco de referência (src/elenco),
// câmera numérica por beat, expressões por tempo (roteiro-tunel.json) e som ambiente simples.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useFrame, useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {loadAll, materials, heroGroup, skyDome, MAT} from './Piloto';
import {ELENCO, Personagem, Cachorro} from './elenco';
import {evalRig} from './rig';
import {makeComposer} from './post';
import ROT from '../roteiro-tunel.json';

// ------------------------------------------------------------------------------------------------ curvas
function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = (t) => ((ax * t + bx) * t + cx) * t, Y = (t) => ((ay * t + by) * t + cy) * t, dX = (t) => (3 * ax * t + 2 * bx) * t + cx;
  return (x) => {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    let t = x;
    for (let i = 0; i < 8; i++) { const d = X(t) - x; if (Math.abs(d) < 1e-6) break; t -= d / (dX(t) || 1e-6); }
    return Y(Math.min(1, Math.max(0, t)));
  };
}
export const CURVA = {pico: bezier(0.825, 0, 0.15, 1), picoSuave: bezier(0.695, 0, 0.29, 1), freioLongo: bezier(0.35, 0, 0, 1)};
const eio = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const ease01 = (t, a, b, f = eio) => f(Math.min(1, Math.max(0, (t - a) / (b - a))));
const lerp = (a, b, w) => a + (b - a) * w;
const lerp3 = (a, b, w) => [lerp(a[0], b[0], w), lerp(a[1], b[1], w), lerp(a[2], b[2], w)];

// ------------------------------------------------------------------------------------------------ câmera
// Posição/alvo = início + soma de movimentos (cada um com janela e curva própria, sobrepostos) + deriva contínua.
export const CAM = {
  p0: [-0.45, 3.0, 4.6], a0: [-0.55, 1.7, -0.6], fov0: 44,
  movs: [
    {nome: 'B1 push-in de reação (realização)', t0: 0.10, t1: 0.50, curva: 'picoSuave', dp: 'push', pct: 0.10},
    {nome: 'B1 grua lenta descendo p/ esquerda', t0: 0.30, t1: 3.20, curva: 'picoSuave', p: [-0.75, 2.8, 4.45], a: [-0.62, 1.75, -0.62], fov: 44},
    {nome: 'B2 abre deslizando p/ direita e sobe', t0: 2.60, t1: 5.40, curva: 'picoSuave', p: [-0.28, 3.4, 6.92], a: [-0.78, 1.4, -1.58], fov: 46},
    {nome: 'B2 órbita lenta p/ direita', t0: 3.70, t1: 8.10, curva: 'picoSuave', p: [0.95, 3.3, 6.5], a: [-0.95, 1.45, -1.6], fov: 46},
    {nome: 'B3 empurrão p/ o jarro, desliza p/ esquerda', t0: 7.05, t1: 9.10, curva: 'picoSuave', p: [-0.84, 2.85, 5.02], a: [-1.04, 1.75, -1.18], fov: 45},
    {nome: 'B3 push-in de reação (choque do rival)', t0: 8.70, t1: 9.10, curva: 'picoSuave', dp: 'push', pct: 0.10},
    {nome: 'B3 órbita lenta p/ esquerda', t0: 7.80, t1: 12.20, curva: 'picoSuave', p: [-1.7, 2.95, 4.75], a: [-1.3, 1.8, -1.0], fov: 45},
    {nome: 'B4 freio longo até a frente do Rafael', t0: 11.00, t1: 12.90, curva: 'freioLongo', p: [-1.6, 3.1, 3.95], a: [-1.4, 1.95, -0.05], fov: 44},
  ],
  // deriva: velocidade constante por trecho (m/s), sentido alternado entre beats vizinhos
  deriva: [
    {t0: 0, t1: 2.8, v: [0.0, 0.0, -0.15]},          // aproximação 0,15 m/s
    {t0: 2.8, t1: 7.8, v: [0.22, 0.0, 0.0]},         // lateral p/ direita 0,22 m/s
    {t0: 7.8, t1: 11.8, v: [-0.2, 0.0, 0.0]},        // lateral p/ esquerda 0,20 m/s
    {t0: 11.8, t1: 15.0, v: [0.0, 0.0, -0.12]},      // aproximação 0,12 m/s (escala 1,00→1,10)
  ],
};
export function camAt(t) {
  let p = CAM.p0.slice(), a = CAM.a0.slice(), fov = CAM.fov0;
  let prevP = CAM.p0, prevA = CAM.a0, prevF = CAM.fov0;
  const pushes = [];
  for (const m of CAM.movs) {
    const w = ease01(t, m.t0, m.t1, CURVA[m.curva]);
    if (m.dp === 'push') { pushes.push([m, w]); continue; }
    p = p.map((v, i) => v + (m.p[i] - prevP[i]) * w);
    a = a.map((v, i) => v + (m.a[i] - prevA[i]) * w);
    fov += (m.fov - prevF) * w;
    prevP = m.p; prevA = m.a; prevF = m.fov;
  }
  // deriva integrada
  for (const d of CAM.deriva) {
    const dt = Math.min(Math.max(t - d.t0, 0), d.t1 - d.t0);
    p = p.map((v, i) => v + d.v[i] * dt);
    a = a.map((v, i) => v + d.v[i] * dt);
  }
  // push-in: avança uma fração da distância ao alvo e segura até o próximo movimento
  for (const [m, w] of pushes) {
    const hold = m.t1 < 5 ? 1 - ease01(t, 2.6, 3.4) : 1 - ease01(t, 11.0, 12.2);
    const dir = a.map((v, i) => v - p[i]);
    p = p.map((v, i) => v + dir[i] * m.pct * w * hold);
  }
  return {p, a, fov};
}

// ------------------------------------------------------------------------------------------------ jarro (contato)
const JAR = {x: 0, z: -0.7, y0: 0.72};
const PERFIL = [[0, 0.38], [0.16, 0.425], [0.3, 0.49], [0.48, 0.56], [0.55, 0.62], [0.66, 0.613], [0.82, 0.56], [0.98, 0.48], [1.1, 0.476], [1.22, 0.47], [1.3, 0.36], [1.38, 0.2], [1.44, 0.225], [1.5, 0.237]];
export function rJar(yw) {
  const y = yw - JAR.y0;
  if (y < 0 || y > 1.5) return -1;
  for (let i = 1; i < PERFIL.length; i++) if (y <= PERFIL[i][0]) {
    const [y0, r0] = PERFIL[i - 1], [y1, r1] = PERFIL[i];
    return r0 + (r1 - r0) * (y - y0) / (y1 - y0);
  }
  return 0.237;
}
const penetra = (pts) => {
  let d = -1e9;
  for (const v of pts) { const r = rJar(v.y); if (r > 0) d = Math.max(d, r - Math.hypot(v.x - JAR.x, v.z - JAR.z)); }
  return d;
};
// ponto na superfície do jarro, na altura y, na direção do ângulo (rad, a partir de +x no plano xz)
const naSuperficie = (y, ang, folga) => { const r = rJar(y) + folga; return [JAR.x + Math.cos(ang) * r, y, JAR.z + Math.sin(ang) * r]; };

// ------------------------------------------------------------------------------------------------ poses
const ANG_R = Math.PI - 0.12;      // lado do Rafael (−x, um pouco para a câmera)
const MAO_JARRO = naSuperficie(1.38, ANG_R + 0.32, 0.075);
function batida(t) {               // 0 = mão encostada no jarro, 1 = afastada; batidas em 8,6 e 9,0 s
  let v = 0;
  for (const tb of [8.6, 9.0]) {
    const u = t - (tb - 0.16);
    if (u > 0 && u < 0.16) v = Math.max(v, Math.sin((u / 0.16) * Math.PI / 2 + Math.PI / 2));   // volta e bate
    if (u >= -0.16 && u <= 0) v = Math.max(v, Math.sin(((u + 0.16) / 0.16) * Math.PI / 2));    // recua
  }
  return v;
}
export function poseRafael(t) {
  const em = 1 - ease01(t, 11.7, 12.5);          // 1 = curvado ouvindo, 0 = em pé de frente
  const b = batida(t);
  const out = 0.2 * b;
  const mao = [MAO_JARRO[0] - out * 0.95, MAO_JARRO[1] + out * 0.15, MAO_JARRO[2] + out * 0.25];
  const respira = 0.012 * Math.sin(t * 2 * Math.PI / 2.8);
  return {
    x: -1.5, z: -0.5, giro: lerp(0.18, 0.05, 1 - em), desce: 0.28 * em + respira * em, inclina: [0.05 * em, 0.5 * em],
    cabeca: {inclina: -0.36 * em, giro: lerp(0.15, 0.0, 1 - em), frente: lerp(-0.12, 0.05, em)},
    pes: [[-1.68, -0.48], [-1.33, -0.5]],
    maoE: mao, pesoE: em, cotoveloE: [0.3, -1, 0.4],
    maoD: [-1.35, 1.0, -0.25], pesoD: em * 0.8,
  };
}
export function poseRival(t) {
  const ap = ease01(t, 3.9, 4.3) * (1 - ease01(t, 7.6, 8.0));    // aponta para o jarro
  const ch = ease01(t, 9.0, 9.15) * (1 - ease01(t, 11.8, 12.3));  // choque: mãos sobem
  const hu = ease01(t, 12.2, 12.6);                               // humilhação: murcha
  return {
    x: 0.3, z: -4.6, giro: -0.08, desce: 0.06 * hu, inclina: [0.18 * hu - 0.06 * ch, 0],
    cabeca: {frente: 0.28 * hu - 0.1 * ch},
    maoD: ap > 0.01 ? [0.0, 1.8, -3.75] : (ch > 0.01 ? [-0.25, 2.3, -4.35] : null), pesoD: Math.max(ap, ch),
    maoE: ch > 0.01 ? [0.85, 2.3, -4.4] : [0.68, 1.02, -4.55], pesoE: ch > 0.01 ? ch : 1 - hu * 0.5, cotoveloE: [1, -0.2, -0.3],
  };
}
export function posePrefeito(t) {
  const inc = ease01(t, 9.2, 9.5) * (1 - ease01(t, 11.9, 12.5));
  return {
    x: -1.95, z: -5.4, giro: 0.42, inclina: [-0.08 * inc, 0], cabeca: {frente: -0.08 * inc},
    maoD: [-2.22, 1.0, -5.67], maoE: [-1.99, 1.0, -5.76], cotoveloD: [-1, 0, -0.4], cotoveloE: [1, 0, -0.4],
  };
}
export function poseCachorro(t) {
  const orelha = ease01(t, 9.05, 9.2, CURVA.freioLongo) * (1 - ease01(t, 11.5, 12.2) * 0.6);
  const lat = t > 9.4 && t < 9.85 ? Math.sin(((t - 9.4) / 0.45) * Math.PI) : 0;
  return {x: 0.3, z: 0.78, giro: -2.0, orelha, boca: Math.max(0.15, lat),
    cabecaGiro: lerp(-0.3, 0.9, Math.max(ease01(t, 9.3, 9.5) * 0.6, ease01(t, 12.0, 12.6))), cabecaFrente: -0.35 + 0.2 * lat, cauda: t * 9, olhar: [0, 0]};
}

// ------------------------------------------------------------------------------------------------ cena
const Conteudo = ({D, frame}) => {
  const {gl, scene, camera, size} = useThree();
  const t = frame / 30;
  const sun = D.fr.sun;
  const world = useMemo(() => {
    materials(D.T);
    const g = new THREE.Group();
    for (const c of D.fr.static) g.add(heroGroup(D, c[1], c[2], c[3], c[4], true));
    for (const c of D.fr.frames[0].calls) if (c[0] === 'hero' && c[1] !== 'agua') g.add(heroGroup(D, c[1], c[2], c[3], c[4], true));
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
  const elenco = useMemo(() => ({
    Rafael: new Personagem(ELENCO.Rafael), Rival: new Personagem(ELENCO.Rival), Prefeito: new Personagem(ELENCO.Prefeito),
    dog: new Cachorro(1.0),
  }), []);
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
    l.shadow.camera.left = -9; l.shadow.camera.right = 9; l.shadow.camera.top = 9; l.shadow.camera.bottom = -9;
    l.shadow.camera.near = 1; l.shadow.camera.far = 80;
    l.shadow.bias = -0.0004; l.shadow.normalBias = 0.03;
    l.shadow.radius = 4;
    const c = new THREE.Vector3(-0.5, 0, -2);
    l.position.copy(c.clone().add(new THREE.Vector3(...sun).normalize().multiplyScalar(40)));
    l.target.position.copy(c);
    return l;
  }, [sun]);

  // poses + expressões do quadro
  const R = elenco.Rafael, pr = poseRafael(t);
  R.setPose(pr, evalRig('Rafael', t, null, ROT, 'tunel'));
  // contato exato: a cabeça encosta no jarro sem atravessar (desloca o quadril; os pés ficam plantados)
  if (pr.desce > 0.02) {
    for (let i = 0; i < 4; i++) {
      const d = penetra(R.headPoints(9));
      pr.dx = (pr.dx || 0) - d * 0.98;
      R.setPose(pr, evalRig('Rafael', t, null, ROT, 'tunel'));
    }
  }
  elenco.Rival.setPose(poseRival(t), evalRig('Rival', t, null, ROT, 'tunel'));
  elenco.Prefeito.setPose(posePrefeito(t), evalRig('Prefeito', t, null, ROT, 'tunel'));
  elenco.dog.setPose(poseCachorro(t));

  const c = camAt(t);
  camera.fov = c.fov;
  camera.near = 0.06;
  camera.far = 1200;
  camera.aspect = size.width / size.height;
  camera.position.set(...c.p);
  camera.up.set(0, 1, 0);
  camera.lookAt(...c.a);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  const comp = useMemo(() => makeComposer(gl, scene, camera, size, {bokeh: true}), [gl, scene, camera, size]);
  comp.bokeh.uniforms.focus.value = Math.hypot(c.a[0] - c.p[0], c.a[1] - c.p[1], c.a[2] - c.p[2]);
  useFrame(() => comp.render(), 1);
  return (
    <>
      <primitive object={world} />
      <primitive object={light} />
      <primitive object={light.target} />
      <hemisphereLight args={['#ffc0c8', '#8a5a6a', 0.5]} />
      <primitive object={elenco.Rafael.group} />
      <primitive object={elenco.Rival.group} />
      <primitive object={elenco.Prefeito.group} />
      <primitive object={elenco.dog.group} />
    </>
  );
};

export const Tunel: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const [D, setD] = useState(null);
  const [handle] = useState(() => delayRender('carregando', {timeoutInMilliseconds: 240000}));
  useEffect(() => { loadAll().then((d) => { setD(d); continueRender(handle); }); }, []);
  const sfx = (src, from, vol = 1, dur = 450) => (
    <Sequence from={Math.round(from * 30)} durationInFrames={Math.round(dur * 30)}><Audio src={staticFile(src)} volume={vol} /></Sequence>
  );
  return (
    <AbsoluteFill style={{backgroundColor: '#f0c2a8'}}>
      {D ? (
        <ThreeCanvas width={width} height={height} linear={false} flat={false} shadows
          gl={{antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: true}}
          camera={{fov: 45, near: 0.06, far: 1200, position: [0, 3, 8]}}>
          <Conteudo D={D} frame={frame} />
        </ThreeCanvas>
      ) : null}
      {sfx('sfx/amb_salao.mp3', 0, 0.35)}
      {sfx('sfx/orelha_barro.mp3', 0.05, 0.7)}
      {sfx('sfx/amb_tunel.mp3', 3.2, 0.55, 5.6)}
      {sfx('sfx/jarro_zumbe.mp3', 5.2, 0.5)}
      {sfx('sfx/batida_oca.mp3', 8.6, 1.0)}
      {sfx('sfx/batida_oca.mp3', 9.0, 1.0)}
      {sfx('sfx/amb_tunel.mp3', 9.05, 0.8)}
      {sfx('sfx/latido.mp3', 9.4, 0.85)}
    </AbsoluteFill>
  );
};
