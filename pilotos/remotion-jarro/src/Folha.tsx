// @ts-nocheck
// Folha de conferência: uma cabeça de frente por quadro, cada quadro um preset de expressoes.json (ordem das folhas).
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {INK, toonMat} from './toon';
import {NOMES, presetRig} from './rig';

const GEO = (() => {
  const g = new THREE.SphereGeometry(1, 96, 64);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * 0.58, p.getY(i) * 0.6, p.getZ(i) * 0.5);
  g.computeVertexNormals();
  return g;
})();

const Head = ({name}) => {
  const P = presetRig(name);
  const mat = toonMat('folha', {tint: '#ffd8b8', kind: 0});
  const u = mat.uniforms;
  u.uRig.value = 1;
  u.uEye.value.set(P.olho_efetivo, P.pupila_tamanho, P.olhar_x, P.olhar_y);
  u.uBrow.value.set(P.sobrancelha_altura, P.sobrancelha_angulo, 0, 0);
  u.uMouth.value.set(P.boca_abertura, P.boca_largura, P.boca_curva, P.boca_assimetria);
  u.uFx.value.set(P.bochecha, P.lagrima, P.suor, P.boca_ondulada);
  u.uDraw.value.set(P.iris, P.dentes, P.simbolo, P.sobrancelha_assimetria);
  u.uDraw2.value.set(P.pele_verde, P.olheira, 0, 0);
  u.uCheek.value.set(1.0, 0.55, 0.55);
  u.uBrowC.value.set(0.21, 0.12, 0.08);
  return (
    <group>
      <mesh geometry={GEO} material={mat} />
      <mesh geometry={GEO} material={INK} />
    </group>
  );
};

export const Folha: React.FC = () => {
  const f = useCurrentFrame();
  const name = NOMES[f % NOMES.length];
  return (
    <AbsoluteFill style={{background: '#efe7dc'}}>
      <ThreeCanvas width={540} height={600} orthographic camera={{zoom: 380, position: [0, 0, 5]}}>
        <Head name={name} />
      </ThreeCanvas>
      <div style={{position: 'absolute', bottom: 8, width: '100%', textAlign: 'center', fontSize: 30, fontFamily: 'sans-serif', color: '#222'}}>{(f + 1) + '. ' + name}</div>
    </AbsoluteFill>
  );
};
