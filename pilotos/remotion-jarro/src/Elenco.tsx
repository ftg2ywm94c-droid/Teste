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
export const FOLHA = [
  {who: 'Rafael', exp: 'confiante', pose: {maoD: H(0.36, 1.4, 0.56), maoE: H(-0.36, 1.48, 0.58), cotoveloD: [-1, -0.9, 0.2], cotoveloE: [1, -0.9, 0.2], punhoD: 0.6, punhoE: 0.6}},
  {who: 'Rival', exp: 'deboche', pose: {maoD: H(-0.6, 1.8, 0.75), maoE: H(0.36, 1.05, 0.05), cotoveloE: H(1, 0, -0.2)}},
  {who: 'Prefeito', exp: 'alegria contida', pose: {maoD: H(-0.12, 1.0, -0.36), maoE: H(0.12, 1.0, -0.36), cotoveloD: H(-1, 0, -0.3), cotoveloE: H(1, 0, -0.3)}},
  {who: 'Bruno', exp: 'feliz', pose: {maoE: H(0.42, 1.5, 0.5), maoD: H(-0.3, 1.05, 0.22)}},
  {who: 'Dono', exp: 'confiante', pose: {maoD: H(-0.38, 1.05, 0.08), maoE: H(0.38, 1.05, 0.08), cotoveloD: H(-1, 0, -0.2), cotoveloE: H(1, 0, -0.2)}},
  {who: 'Hospede', exp: 'alegria contida', pose: {maoE: H(0.42, 1.82, 0.28), maoD: H(-0.05, 1.45, 0.38)}},
  {who: 'Hospede2', exp: 'gratidão', pose: {maoD: H(-0.05, 1.15, 0.36), maoE: H(0.05, 1.15, 0.36)}},
  {who: 'Motorista', exp: 'feliz', pose: {maoD: H(-0.15, 1.55, 0.6), maoE: H(0.25, 1.5, 0.55)}},
  {who: 'Cachorro'},
  {who: 'Rafael', exp: 'raiva', pose: {maoD: H(-0.5, 1.75, 0.3), maoE: H(0.5, 1.75, 0.3), cotoveloD: H(-1, -0.6, 0), cotoveloE: H(1, -0.6, 0)}},
  {who: 'Rafael', exp: 'deboche', pose: {maoD: H(-0.55, 1.75, 0.75), maoE: H(0.36, 1.05, 0.05), cotoveloE: H(1, 0, -0.2)}},
  {who: 'Rafael', exp: 'confiante', pose: {maoD: H(0.36, 1.4, 0.56), maoE: H(-0.36, 1.48, 0.58), cotoveloD: [-1, -0.9, 0.2], cotoveloE: [1, -0.9, 0.2], punhoD: 0.6, punhoE: 0.6}},
  {who: 'Rafael', exp: 'pensando', pose: {maoD: H(-0.12, 1.85, 0.5), maoE: H(0.16, 1.4, 0.55)}},
  {who: 'Rafael', exp: 'desconfiado', pose: {maoD: H(-0.38, 1.05, 0.08), maoE: H(0.38, 1.05, 0.08), cotoveloD: H(-1, 0, -0.2), cotoveloE: H(1, 0, -0.2)}},
  {who: 'Rafael', exp: 'gargalhada', pose: {maoD: H(-0.18, 1.2, 0.55), maoE: H(0.18, 1.3, 0.55)}},
  {who: 'Rafael', exp: 'desprezo', pose: {maoD: H(0.36, 1.4, 0.56), maoE: H(-0.36, 1.48, 0.58), cotoveloD: [-1, -0.9, 0.2], cotoveloE: [1, -0.9, 0.2], punhoD: 0.6, punhoE: 0.6, cabeca: {inclina: 0.18}}},
  {who: 'Rafael', exp: 'surpreso', pose: {maoD: H(-0.8, 2.3, 0.2), maoE: H(0.8, 2.3, 0.2), cotoveloD: H(-1, -1, 0), cotoveloE: H(1, -1, 0)}},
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
      p.setPose({x: 0, z: 0, giro: 0, ...item.pose}, presetRig(item.exp));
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
