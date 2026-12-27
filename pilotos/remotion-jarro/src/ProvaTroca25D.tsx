// @ts-nocheck
// Prova da troca de cabeça (etapa 1 do pacote): câmera parada, fundo verde liso, Rafael sem respiração;
// a cabeça troca a cada 10 quadros pelas 8 expressões. O script tools/medir_troca.py mede o disco do crânio
// em cada quadro renderizado: diâmetro e centro não podem mudar na troca.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Boneco25D, carregarRig25D} from './boneco25d';

export const ORDEM = ['confiante', 'surpreso', 'gargalhada', 'furia', 'deboche', 'ouvindo', 'superior', 'desprezo'];
const Conteudo = ({rig, frame}) => {
  const {camera, size, gl} = useThree();
  gl.outputColorSpace = THREE.SRGBColorSpace; gl.toneMapping = THREE.NoToneMapping;
  const raf = useMemo(() => new Boneco25D(rig, {altura: 2.7, x: 0, z: 0}), [rig]);
  camera.fov = 30; camera.aspect = size.width / size.height; camera.position.set(0, 1.9, 6.2);
  camera.lookAt(0, 1.75, 0); camera.updateProjectionMatrix();
  const exp = ORDEM[Math.floor(frame / 10) % ORDEM.length];
  raf.setPose({respira: 0, balanco: 0, pulo: 0, cabeca: {exp, inclina: 0, pop: 0}, bracoE: {peca: 'repouso', rot: 0}, bracoD: {peca: 'repouso', rot: 0}, camera: camera.position, semSombra: true});
  // quadros 80–159: só a cabeça (corpo escondido), para medir o disco inteiro sem o tronco cobrir o queixo
  const so = frame >= 80;
  for (const sl of [raf.tronco, raf.bracoD, raf.bracoE, raf.pernaD, raf.pernaE]) sl.mesh.visible = !so;
  raf.sombra.visible = !so; raf.pes.forEach((m) => (m.visible = !so));
  return <primitive object={raf.group} />;
};
export const ProvaTroca25D: React.FC = () => {
  const frame = useCurrentFrame(); const {width, height} = useVideoConfig();
  const [rig, setRig] = useState(null); const [h] = useState(() => delayRender('rig'));
  useEffect(() => { carregarRig25D().then((r) => { setRig(r); continueRender(h); }); }, []);
  return (
    <AbsoluteFill style={{backgroundColor: '#00b140'}}>
      {rig ? <ThreeCanvas width={width} height={height} linear={false} flat gl={{antialias: true, preserveDrawingBuffer: true, alpha: true}}>
        <Conteudo rig={rig} frame={frame} />
      </ThreeCanvas> : null}
    </AbsoluteFill>
  );
};
