// @ts-nocheck
// Folha da biblioteca: todos os módulos lado a lado sobre o piso, com nome e medida (still 1920x1080).
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {CATALOGO, carregarTexturas, piso} from './modulos';

export function ambiente(gl, scene, intens = 0.6) {
  const pm = new THREE.PMREMGenerator(gl); const env = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environment = env; scene.environmentIntensity = intens; return env;
}
const COLS = 6, DX = 5.2, DZ = 5.6;
const pos = (i) => [((i % COLS) - (COLS - 1) / 2) * DX, 0, (Math.floor(i / COLS) - 1) * DZ];
const Cena = ({onProj}) => {
  const {scene, gl, camera, size} = useThree();
  const g = useMemo(() => {
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;
    ambiente(gl, scene, 0.55); scene.background = new THREE.Color(0x2b3036);
    const G = new THREE.Group();
    const p = piso(COLS * DX + 2, 3 * DZ + 2, {mat: 'concreto_piso'}); G.add(p);
    CATALOGO.forEach(([nome, f], i) => { const m = f(); m.position.set(...pos(i)); if (nome === 'porta') m.position.z -= 0.5; if (nome === 'valvula' || nome === 'relogio_o2') m.position.y = 1.0; if (nome === 'ventilador') m.position.y = 1.5; if (nome === 'dinheiro') { m.scale.setScalar(4); } G.add(m); });
    const sol = new THREE.DirectionalLight(0xfff2de, 2.2); sol.position.set(-12, 22, 14); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
    Object.assign(sol.shadow.camera, {left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 70}); G.add(sol);
    G.add(new THREE.HemisphereLight(0xdfe8f0, 0x3a3530, 0.6));
    return G;
  }, []);
  camera.fov = 36; camera.aspect = size.width / size.height; camera.position.set(0, 20, 24); camera.lookAt(0, 0.5, 1.2); camera.updateProjectionMatrix();
  useEffect(() => { camera.updateMatrixWorld(); onProj(CATALOGO.map(([n], i) => { const v = new THREE.Vector3(...pos(i)); v.z += 2.0; v.project(camera); return [n, (v.x + 1) / 2 * size.width, (1 - v.y) / 2 * size.height]; })); }, []);
  return <primitive object={g} />;
};
export const BibliotecaFolha: React.FC = () => {
  const [ok, setOk] = useState(false); const [h] = useState(() => delayRender('tex', {timeoutInMilliseconds: 240000}));
  const [rot, setRot] = useState([]); const [h2] = useState(() => delayRender('rotulos'));
  useEffect(() => { carregarTexturas(staticFile).then(() => { setOk(true); continueRender(h); }); }, []);
  useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#222'}}>
      {ok ? <ThreeCanvas width={1920} height={1080} gl={{antialias: true, preserveDrawingBuffer: true}} shadows><Cena onProj={(r) => { setRot(r); continueRender(h2); }} /></ThreeCanvas> : null}
      {rot.map(([n, x, y]) => <div key={n} style={{position: 'absolute', left: x - 90, top: y, width: 180, textAlign: 'center', color: '#fff', font: 'bold 22px sans-serif', textShadow: '0 2px 4px #000'}}>{n}</div>)}
    </AbsoluteFill>
  );
};
