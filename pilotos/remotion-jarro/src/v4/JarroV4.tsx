// @ts-nocheck
// Cena de teste "Jarro 15 s" com o pacote aprovado v4: palácio = imagem aprovada cena-palacio (sem o Rafael embutido),
// projetada num corredor 3D para a câmera andar com parallax; Rafael = poses da imagem aprovada poses-simples, recortadas
// e articuladas em 2.5D (corpo por pose, cabeça trocável normalizada, piscar, respiração, inclinação no pescoço).
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {cam, atuacao, RAF, ALTURA, BATIDAS} from './roteiro.mjs';

const tl = new THREE.TextureLoader();
const tex = (u) => new Promise((ok) => tl.load(staticFile(u), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; ok(t); }));
async function carregar() {
  const J = await (await fetch(staticFile('v4/corredor.json'))).json();
  const rig = await (await fetch(staticFile('v4/rafael/rig.json'))).json();
  const T = {palacio: await tex('v4/palacio_limpo.png')};
  for (const k of Object.keys(rig.poses)) {
    T['pose_' + k] = await tex(`v4/rafael/pose_${k}.png`);
    if (k !== '5') { T['corpo_' + k] = await tex(`v4/rafael/corpo_${k}.png`); T['cab_' + k] = await tex(`v4/rafael/cab_${k}.png`); T['pis_' + k] = await tex(`v4/rafael/cab_${k}_pisca.png`); }
  }
  return {J, rig, T};
}
const plano = (map, ro) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({map, transparent: true, toneMapped: false, depthWrite: false}));
  m.renderOrder = ro; return m;
};
function sombraTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(25,14,6,1)'); r.addColorStop(0.55, 'rgba(25,14,6,0.55)'); r.addColorStop(1, 'rgba(25,14,6,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
// boneco 2.5D: escala única (1,7 m = altura da pose 1 na folha), cabeça sempre do mesmo tamanho e no mesmo ponto
class Rafael {
  constructor(D) {
    this.D = D; const P1 = D.rig.poses['1'];
    this.s = ALTURA / (P1.pes_y - 12); this.R = P1.rosto[2];           // m por px; raio-padrão do rosto (px)
    this.g = new THREE.Group(); this.g.position.set(...RAF);
    this.corpo = new THREE.Group(); this.g.add(this.corpo);
    this.bod = plano(D.T.pose_1, 10); this.corpo.add(this.bod);
    this.pesc = new THREE.Group(); this.corpo.add(this.pesc);
    this.cab = plano(D.T.cab_1, 11); this.pesc.add(this.cab);
    const st = sombraTex();
    const mk = (o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({map: st, transparent: true, opacity: o, depthWrite: false, toneMapped: false}));
      m.rotation.x = -Math.PI / 2; m.renderOrder = 5; return m; };
    this.sombra = mk(0.78); this.sombra.scale.set(0.8, 0.26, 1); this.sombra.position.set(0, 0.004, 0); this.g.add(this.sombra);
    // sombra projetada: a luz da imagem vem do fundo à esquerda (janelas) -> sombra alongada para a frente e à direita
    this.proj = mk(0.38); this.proj.scale.set(0.55, 1.5, 1); this.proj.position.set(0.32, 0.003, 0.55); this.proj.rotation.z = -0.5; this.g.add(this.proj);
  }
  set(A, camPos) {
    const D = this.D, s = this.s, k = String(A.corpo), P = D.rig.poses[k];
    // yaw para a câmera (billboard só em y)
    this.g.rotation.y = Math.atan2(camPos[0] - RAF[0], camPos[2] - RAF[2]);
    const temCab = A.cabeca != null;
    this.bod.material.map = temCab ? D.T['corpo_' + k] : D.T['pose_' + k];
    this.bod.scale.set(P.w * s, P.h * s, 1);
    this.bod.position.set((P.w / 2 - P.centro_x) * s, (P.pes_y - P.h / 2) * s, 0);
    // respiração: o corpo estica 0,6 % a partir dos pés; balanço gira nos pés; tranco da batida
    this.corpo.scale.set(1, 1 + 0.006 * A.resp, 1); this.corpo.rotation.z = A.bal; this.corpo.position.x = A.tranco;
    this.cab.visible = temCab;
    if (temCab) {
      const H = D.rig.poses[String(A.cabeca)], kk = this.R / H.rosto[2];
      this.cab.material.map = D.T[(A.pisca ? 'pis_' : 'cab_') + A.cabeca];
      // pescoço (pivô) = base do rosto do corpo atual; a cabeça encaixa o centro do rosto 0,98 R acima dele
      const nx = (P.rosto[0] - P.centro_x) * s, ny = (P.pes_y - P.rosto[1] - 0.98 * P.rosto[2]) * s;
      this.pesc.position.set(nx, ny, 0.002); this.pesc.rotation.z = -A.inc * Math.PI / 180;
      this.cab.scale.set(H.w * s * kk, H.h * s * kk, 1);
      this.cab.position.set((H.w / 2 - H.rosto[0]) * s * kk, (0.98 * this.R + (H.rosto[1] - H.h / 2) * kk) * s, 0);
    }
  }
}
const Conteudo = ({D, frame}) => {
  const {camera, size, gl} = useThree();
  gl.toneMapping = THREE.NoToneMapping; gl.outputColorSpace = THREE.SRGBColorSpace;
  const t = frame / 30;
  const mundo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(D.J.pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(D.J.uv, 2));
    g.setIndex(D.J.tri);
    return new THREE.Mesh(g, new THREE.MeshBasicMaterial({map: D.T.palacio, toneMapped: false}));
  }, [D]);
  const raf = useMemo(() => new Rafael(D), [D]);
  const c = cam(t);
  camera.fov = c.fov; camera.aspect = size.width / size.height; camera.near = 0.05; camera.far = 200;
  camera.position.set(...c.p); camera.up.set(0, 1, 0); camera.lookAt(...c.a); camera.updateProjectionMatrix();
  raf.set(atuacao(t), c.p);
  return (<><primitive object={mundo} /><primitive object={raf.g} /></>);
};
export const JarroV4: React.FC = () => {
  const frame = useCurrentFrame(); const {width, height} = useVideoConfig();
  const [D, setD] = useState(null); const [h] = useState(() => delayRender('v4', {timeoutInMilliseconds: 240000}));
  useEffect(() => { carregar().then((d) => { setD(d); continueRender(h); }); }, []);
  return (
    <AbsoluteFill style={{backgroundColor: '#3a2a1a'}}>
      {D ? <ThreeCanvas width={width} height={height} linear flat gl={{antialias: true, preserveDrawingBuffer: true}}>
        <Conteudo D={D} frame={frame} />
      </ThreeCanvas> : null}
      <Audio src={staticFile('sfx/amb_salao.mp3')} volume={0.35} />
      <Sequence from={6}><Audio src={staticFile('sfx/orelha_barro.mp3')} volume={0.8} /></Sequence>
      <Sequence from={102}><Audio src={staticFile('sfx/jarro_zumbe.mp3')} volume={0.45} /></Sequence>
      {BATIDAS.map((b) => <Sequence key={b} from={Math.round(b * 30)}><Audio src={staticFile('sfx/batida_oca.mp3')} volume={1.0} /></Sequence>)}
    </AbsoluteFill>
  );
};
