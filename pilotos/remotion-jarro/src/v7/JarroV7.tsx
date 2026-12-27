// @ts-nocheck
// Cena "Jarro 15 s" v7 (escala real, elenco no piso livre) com o pacote aprovado v6: palácio aprovado (limpo) projetado num corredor 3D (parallax), Rafael 2.5D
// (corpos das folhas v4/v5 + cabeças da v4 com tamanho travado), Rival e Prefeito com as poses inteiras aprovadas.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {cam, atuacao, ELENCO, BATIDAS, RAFAEL, RIVAL, PREFEITO, escala, ancoraX, poseRafael, ROSTO_M, escalaX} from './roteiro.mjs';

const tl = new THREE.TextureLoader();
const tex = (u) => new Promise((ok) => tl.load(staticFile(u), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; ok(t); }));
async function carregar() {
  const js = async (u) => (await fetch(staticFile(u))).json();
  const J = await js('v7/corredor.json');
  const rigs = {v4: await js('v4/rafael/rig.json'), rafael: await js('v5/rafael/rig.json'), rafael6: await js('v6/rafael/rig.json'), rival: await js('v5/rival/rig.json'), prefeito: await js('v6/prefeito/rig.json')};
  const T = {palacio: await tex('v7/palacio_limpo.png')};
  for (const [, c] of RAFAEL) { const k = c.join('_'); if (!T[k]) T[k] = await tex(c[0] === 'v4' ? `v4/rafael/pose_${c[1]}.png` : `${c[0]}/rafael/corpo_${c[1]}.png`); }
  for (const h of new Set(RAFAEL.map((x) => x[2]).filter((x) => x != null))) { T['cab_' + h] = await tex(`v4/rafael/cab_${h}.png`); T['pis_' + h] = await tex(`v4/rafael/cab_${h}_pisca.png`); }
  for (const [q, L] of [['rival', RIVAL], ['prefeito', PREFEITO]]) for (const k of new Set(L.map((x) => x[1]))) {
    const d = q === 'prefeito' ? 'v6' : 'v5'; T[`${q}_${k}`] = await tex(`${d}/${q}/pose_${k}.png`); T[`${q}_${k}_p`] = await tex(`${d}/${q}/pose_${k}_pisca.png`); }
  return {J, rigs, T};
}
const plano = (map) => new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({map, transparent: true, toneMapped: false, depthWrite: false, depthTest: false}));
let _st = null;
function sombraTex() {
  if (_st) return _st; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(25,14,6,1)'); r.addColorStop(0.55, 'rgba(25,14,6,0.55)'); r.addColorStop(1, 'rgba(25,14,6,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return (_st = new THREE.CanvasTexture(c));
}
// personagem genérico: grupo nos pés, billboard em y, sombra de contato + sombra projetada (luz das janelas ao fundo)
class Boneco {
  constructor(D, quem) {
    this.D = D; this.quem = quem; this.s = escala(D.rigs, quem);
    this.g = new THREE.Group(); this.g.position.set(...ELENCO[quem].pos);
    this.corpo = new THREE.Group(); this.g.add(this.corpo);
    this.bod = plano(null); this.corpo.add(this.bod);
    this.pesc = new THREE.Group(); this.corpo.add(this.pesc); this.cab = plano(null); this.pesc.add(this.cab);
    const mk = (o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({map: sombraTex(), transparent: true, opacity: o, depthWrite: false, depthTest: false, toneMapped: false}));
      m.rotation.x = -Math.PI / 2; return m; };
    this.sombra = mk(0.78); this.sombra.scale.set(0.8, 0.26, 1); this.sombra.position.y = 0.004; this.g.add(this.sombra);
    // v7: sombra de contato escura e justa sob os pés (oclusão onde o pé encosta no chão)
    this.contato = mk(0.95); this.contato.scale.set(0.5, 0.14, 1); this.contato.position.y = 0.005; this.g.add(this.contato);
    this.proj = mk(0.38); this.proj.scale.set(0.55, 1.5, 1); this.proj.position.set(0.32, 0.003, 0.55); this.proj.rotation.z = -0.5; this.g.add(this.proj);
  }
  ordem(base) { this.sombra.renderOrder = 1; this.proj.renderOrder = 1; this.contato.renderOrder = 2; this.bod.renderOrder = base; this.cab.renderOrder = base + 1; }
  set(A, camPos) {
    const D = this.D, pos = ELENCO[this.quem].pos; let s = this.s;
    this.g.rotation.y = Math.atan2(camPos[0] - pos[0], camPos[2] - pos[2]);
    let P, mapa, cabeca = null;
    if (this.quem === 'rafael') {
      P = poseRafael(D.rigs, A.corpo); s = escala(D.rigs, 'rafael', P);
      mapa = D.T[A.corpo.join('_')]; cabeca = A.cabeca;
    } else { P = D.rigs[this.quem].poses[A.pose]; mapa = D.T[`${this.quem}_${A.pose}${A.pisca ? '_p' : ''}`]; }
    const ax = ancoraX(this.quem, P), sx = this.quem === 'rafael' ? escalaX(P) : 1;
    this.bod.material.map = mapa; this.bod.material.needsUpdate = true;
    this.bod.scale.set(P.w * s * sx, P.h * s, 1); this.bod.position.set((P.w / 2 - ax) * s * sx, (P.pes_y - P.h / 2) * s, 0);
    this.corpo.scale.set(1, 1 + 0.006 * A.resp, 1); this.corpo.rotation.z = A.bal; this.corpo.position.y = A.tranco || 0;
    this.cab.visible = cabeca != null;
    if (cabeca != null) {   // cabeça da v4: sempre o mesmo raio de rosto, centro 0,98 R acima do pescoço do corpo atual
      const H = D.rigs.v4.poses[String(cabeca)], hs = ROSTO_M / H.rosto[2];   // cabeça sempre com raio de rosto 29,8 cm
      this.cab.material.map = D.T[(A.pisca ? 'pis_' : 'cab_') + cabeca]; this.cab.material.needsUpdate = true;
      this.pesc.position.set((P.rosto[0] - ax) * s * sx, (P.pes_y - P.rosto[1] - 0.98 * P.rosto[2]) * s, 0.002);
      this.pesc.rotation.z = -A.inc * Math.PI / 180;
      this.cab.scale.set(H.w * hs, H.h * hs, 1);
      this.cab.position.set((H.w / 2 - H.rosto[0]) * hs, 0.98 * ROSTO_M + (H.rosto[1] - H.h / 2) * hs, 0);
    }
  }
}
const Conteudo = ({D, frame}) => {
  const {camera, size, gl} = useThree();
  gl.toneMapping = THREE.NoToneMapping; gl.outputColorSpace = THREE.SRGBColorSpace;
  const t = frame / 30;
  const mundo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(D.J.pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(D.J.uv, 2)); g.setIndex(D.J.tri);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({map: D.T.palacio, toneMapped: false})); m.renderOrder = 0; return m;
  }, [D]);
  const bon = useMemo(() => ({rafael: new Boneco(D, 'rafael'), rival: new Boneco(D, 'rival'), prefeito: new Boneco(D, 'prefeito')}), [D]);
  const c = cam(t);
  camera.fov = c.fov; camera.aspect = size.width / size.height; camera.near = 0.05; camera.far = 200;
  camera.position.set(...c.p); camera.up.set(0, 1, 0); camera.lookAt(...c.a); camera.updateProjectionMatrix();
  const A = atuacao(t);
  // profundidade: quem está mais longe é desenhado antes (o da frente cobre o de trás)
  const ord = Object.keys(bon).sort((a, b) => { const d = (q) => Math.hypot(...ELENCO[q].pos.map((v, i) => v - c.p[i])); return d(b) - d(a); });
  ord.forEach((q, i) => { bon[q].ordem(10 + i * 10); bon[q].set(A[q], c.p); });
  return (<><primitive object={mundo} />{ord.map((q) => <primitive key={q} object={bon[q].g} />)}</>);
};
export const JarroV7: React.FC = () => {
  const frame = useCurrentFrame(); const {width, height} = useVideoConfig();
  const [D, setD] = useState(null); const [h] = useState(() => delayRender('v7', {timeoutInMilliseconds: 240000}));
  useEffect(() => { carregar().then((d) => { setD(d); continueRender(h); }); }, []);
  return (
    <AbsoluteFill style={{backgroundColor: '#3a2a1a'}}>
      {D ? <ThreeCanvas width={width} height={height} linear flat gl={{antialias: true, preserveDrawingBuffer: true}}><Conteudo D={D} frame={frame} /></ThreeCanvas> : null}
      <Audio src={staticFile('sfx/amb_salao.mp3')} volume={0.35} />
      <Sequence from={6}><Audio src={staticFile('sfx/orelha_barro.mp3')} volume={0.8} /></Sequence>
      <Sequence from={102}><Audio src={staticFile('sfx/jarro_zumbe.mp3')} volume={0.45} /></Sequence>
      {BATIDAS.map((b) => <Sequence key={b} from={Math.round(b * 30)}><Audio src={staticFile('sfx/batida_oca.mp3')} volume={1.0} /></Sequence>)}
    </AbsoluteFill>
  );
};
