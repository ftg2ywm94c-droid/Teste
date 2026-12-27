// @ts-nocheck
// Folha do elenco: um personagem por quadro em pé, enquadramento das folhas de referência (fundo creme, sombra no chão).
// Quadros 0–8: Rafael, Rival, Prefeito, Bruno, Dono, Hóspede, Hóspede 2, Motorista, cachorro. 9–16: Rafael em 8 expressões.
import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree, useFrame} from '@react-three/fiber';
import * as THREE from 'three';
import {ELENCO, Personagem, Cachorro} from './elenco';
import {presetRig} from './rig';
import {makeComposer} from './post';
import {carregarModelo, PersonagemGLB} from './elenco/glb';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {delayRender, continueRender} from 'remotion';
import {useEffect, useState} from 'react';
const GLB = ['Rafael', 'Rival', 'Prefeito', 'Bruno', 'Dono', 'Hospede', 'Hospede2', 'Motorista', 'Cachorro'];

const H = (x, y, z) => [x, y - 0.3, z];   // alvos medidos no corpo antigo (quadril 0,98): corpo novo 0,3 mais baixo
// alvos das mãos relativos ao corpo de cada personagem: x, z em unidades de k; y a partir do quadril.
// queixo(D, dx, dz): ponto logo abaixo do queixo, para mão no queixo / no rosto.
const R = (D, k) => (x, y, z) => [x * k, D.hipY + y * k, z * k];
const queixo = (D, dx = 0, dz = 0) => [dx * D.headS, D.headY - 0.66 * D.headS, (0.34 + dz) * D.headS];
const OUT = (s) => [s * 1, -0.5, 0.15];   // cotovelo para fora e para baixo
const CRUZA = (D, k) => { const r = R(D, k); return {maoD: r(0.24, 0.46, 0.44), maoE: r(-0.24, 0.52, 0.5), cotoveloD: [-1, -0.7, 0.6], cotoveloE: [1, -0.7, 0.6], punhoD: 0.7, punhoE: 0.7}; };
const CINTURA = (D, k) => { const r = R(D, k); return {maoD: r(-0.42, 0.06, 0.06), maoE: r(0.42, 0.06, 0.06), cotoveloD: [-1, 0.1, -0.5], cotoveloE: [1, 0.1, -0.5], punhoD: 0.8, punhoE: 0.8}; };
const APONTA = (D, k) => { const r = R(D, k); return {maoD: r(-0.3, 0.72, 0.85), maoE: r(0.42, 0.06, 0.06), cotoveloD: [-1, -0.6, 0], cotoveloE: [1, 0.1, -0.5], punhoE: 0.8}; };
export const FOLHA = [
  {who: 'Rafael', exp: 'confiante', pose: CRUZA},
  {who: 'Rival', exp: 'deboche', pose: APONTA},
  {who: 'Prefeito', exp: 'alegria contida', pose: (D, k) => { const r = R(D, k); return {maoD: r(-0.12, 0.12, -0.42), maoE: r(0.12, 0.12, -0.42), cotoveloD: [-1, 0, -0.4], cotoveloE: [1, 0, -0.4]}; }},
  {who: 'Bruno', exp: 'feliz', pose: (D, k) => { const r = R(D, k); return {maoE: r(0.4, 0.62, 0.55), maoD: r(-0.2, 0.08, 0.4), cotoveloE: OUT(1), cotoveloD: [-1, 0, -0.3], punhoE: 1}; }},
  {who: 'Dono', exp: 'confiante', pose: CINTURA},
  {who: 'Hospede', exp: 'alegria contida', pose: (D, k) => { const r = R(D, k); return {maoE: queixo(D, 0.32, 0.05), maoD: r(0.12, 0.42, 0.42), cotoveloE: [0.6, -1, 0.5], cotoveloD: OUT(-1)}; }},
  {who: 'Hospede2', exp: 'gratidão', pose: (D, k) => { const r = R(D, k); return {maoD: r(-0.03, 0.26, 0.44), maoE: r(0.05, 0.28, 0.46), cotoveloD: OUT(-1), cotoveloE: OUT(1)}; }},
  {who: 'Motorista', exp: 'feliz', pose: (D, k) => { const r = R(D, k); return {maoD: r(-0.08, 0.5, 0.7), maoE: r(0.26, 0.46, 0.66), cotoveloD: OUT(-1), cotoveloE: OUT(1), punhoD: 0.6}; }},
  {who: 'Cachorro'},
  {who: 'Rafael', exp: 'raiva', pose: (D, k) => { const r = R(D, k); return {maoD: r(-0.66, 0.9, 0.25), maoE: r(0.66, 0.9, 0.25), cotoveloD: [-1, -1, 0], cotoveloE: [1, -1, 0], punhoD: 1, punhoE: 1}; }},
  {who: 'Rafael', exp: 'deboche', pose: APONTA},
  {who: 'Rafael', exp: 'confiante', pose: CRUZA},
  {who: 'Rafael', exp: 'pensando', pose: (D, k) => { const r = R(D, k); return {maoD: queixo(D, -0.05, 0.08), maoE: r(0.18, 0.38, 0.46), cotoveloD: [0.2, -1, 0.6], cotoveloE: OUT(1), punhoD: 0.5, punhoE: 0.6}; }},
  {who: 'Rafael', exp: 'desconfiado', pose: CINTURA},
  {who: 'Rafael', exp: 'gargalhada', pose: (D, k) => { const r = R(D, k); return {maoD: r(-0.14, 0.2, 0.44), maoE: r(0.16, 0.3, 0.44), cotoveloD: OUT(-1), cotoveloE: OUT(1), punhoD: 0.4, punhoE: 0.4}; }},
  {who: 'Rafael', exp: 'desprezo', pose: (D, k) => ({...CRUZA(D, k), cabeca: {inclina: 0.18}})},
  {who: 'Rafael', exp: 'surpreso', pose: (D, k) => { const r = R(D, k); return {maoD: r(-0.8, 1.45, 0.25), maoE: r(0.8, 1.45, 0.25), cotoveloD: [-1, -0.6, 0], cotoveloE: [1, -0.6, 0]}; }},
];

const Cena = ({item, gltf}) => {
  const {gl, scene, camera, size} = useThree();
  const obj = useMemo(() => {
    const g = new THREE.Group();
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({opacity: 0.28}));
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    g.add(floor);
    if (item.who === 'Cachorro' && gltf) {
      const d = gltf.scene.clone(true);
      d.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
      const cab = d.getObjectByName('cabeca'); if (cab) cab.rotation.set(0.12, 0.18, 0.06);
      const mand = d.getObjectByName('mandibula'); if (mand) mand.rotation.x = 0.25;
      g.add(d);
    } else if (item.who === 'Cachorro') {
      const d = new Cachorro(1.0);
      d.setPose({x: 0, z: 0, giro: 0, orelha: 0.2, boca: 0.35, cauda: 0.6});
      g.add(d.group);
    } else {
      const p = gltf ? new PersonagemGLB(ELENCO[item.who], gltf) : new Personagem(ELENCO[item.who]);
      const pz = typeof item.pose === 'function' ? item.pose(p.dims, p.k) : item.pose;
      p.setPose({x: 0, z: 0, giro: 0, ...pz}, presetRig(item.exp));
      g.add(p.group);
    }
    const l = new THREE.DirectionalLight('#fff0dc', 2.8);
    g.add(new THREE.HemisphereLight('#fff8f0', '#d8c4b0', 0.9));
    l.position.set(-3, 8, 6);
    l.castShadow = true;
    l.shadow.mapSize.set(2048, 2048);
    l.shadow.camera.left = -4; l.shadow.camera.right = 4; l.shadow.camera.top = 4; l.shadow.camera.bottom = -4;
    l.shadow.radius = 6;
    g.add(l);
    return g;
  }, [item, gltf]);
  scene.background = new THREE.Color('#f6f1ea');
  gl.toneMapping = THREE.NeutralToneMapping;
  gl.toneMappingExposure = 1.0;
  if (!scene.environment) scene.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.35;
  gl.outputColorSpace = THREE.SRGBColorSpace;
  gl.shadowMap.enabled = true;
  gl.shadowMap.type = THREE.PCFSoftShadowMap;
  const dog = item.who === 'Cachorro';
  camera.fov = 30;
  camera.aspect = size.width / size.height;
  camera.position.set(0.2, dog ? 1.0 : 1.45, dog ? 3.0 : 6.4);
  camera.lookAt(0, dog ? 0.55 : 1.33, 0);
  camera.updateProjectionMatrix();
  const comp = useMemo(() => makeComposer(gl, scene, camera, size, {ao: false}), [gl, scene, camera, size]);
  useFrame(() => comp.render(), 1);
  return <primitive object={obj} />;
};

export const Elenco: React.FC = () => {
  const f = useCurrentFrame();
  const item = FOLHA[f % FOLHA.length];
  // todos os modelos esculpidos carregam na montagem (qualquer quadro pode cair em qualquer aba do render)
  const [mods, setM] = useState(null);
  const [h] = useState(() => delayRender('modelos', {timeoutInMilliseconds: 240000}));
  useEffect(() => { Promise.all(GLB.map((n) => carregarModelo(n))).then((gs) => { setM(Object.fromEntries(GLB.map((n, i) => [n, gs[i]]))); continueRender(h); }); }, []);
  if (!mods) return <AbsoluteFill style={{background: '#f6f1ea'}} />;
  const gltf = mods[item.who] || null;
  return (
    <AbsoluteFill style={{background: '#f6f1ea'}}>
      <ThreeCanvas width={600} height={800} linear={false} flat={false} shadows gl={{antialias: true, preserveDrawingBuffer: true}}>
        <Cena item={item} gltf={gltf} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
