// @ts-nocheck
// "Ele fechou a porta e o ar acabou" — prévia completa (57,4 s, 1080x1920, 30 fps). Cenário 100 % da biblioteca de módulos
// (src/biblioteca), elenco 2.5D do pacote aprovado (Rafael v4/v5 com cabeça travada, Rival v5), voz Luciano, legenda palavra a palavra.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {carregarTexturas, sombraContato, relogioO2} from '../biblioteca/modulos';
import {construir, MAPA} from './mundo';
import {cam, rafael, rival, pisca, cenario, SFX, DURACAO, ROSTO_M} from './roteiro.mjs';
import {escala, ancoraX, poseRafael} from '../v7/roteiro.mjs';
import PALAVRAS from './palavras.json';

const tl = new THREE.TextureLoader();
const tex = (u) => new Promise((ok) => tl.load(staticFile(u), (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; ok(t); }));
async function carregar() {
  await carregarTexturas(staticFile);
  const js = async (u) => (await fetch(staticFile(u))).json();
  const rigs = {v4: await js('v4/rafael/rig.json'), rafael: await js('v5/rafael/rig.json'), rival: await js('v5/rival/rig.json')};
  const T = {};
  for (const n of [1, 3, 6, 7, 8]) T['v4_' + n] = await tex(`v4/rafael/corpo_${n}.png`);
  for (const n of [4, 5, 7, 8, 9, 10]) T['v5_' + n] = await tex(`v5/rafael/corpo_${n}.png`);
  for (const n of [1, 2, 3, 6, 7, 8]) { T['cab_' + n] = await tex(`v4/rafael/cab_${n}.png`); T['pis_' + n] = await tex(`v4/rafael/cab_${n}_pisca.png`); }
  for (const n of [1, 2, 3, 4]) { T['rival_' + n] = await tex(`v5/rival/pose_${n}.png`); T['rival_' + n + '_p'] = await tex(`v5/rival/pose_${n}_pisca.png`); }
  return {rigs, T};
}
const plano = () => new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({transparent: true, toneMapped: false, depthWrite: false, alphaTest: 0.02}));
// personagem 2.5D: grupo no ponto de apoio, gira em y para a câmera; sombra de contato sob os pés
class Boneco {
  constructor(D, quem) {
    this.D = D; this.quem = quem; this.g = new THREE.Group(); this.corpo = new THREE.Group(); this.g.add(this.corpo);
    this.bod = plano(); this.corpo.add(this.bod); this.pesc = new THREE.Group(); this.corpo.add(this.pesc); this.cab = plano(); this.pesc.add(this.cab);
    this.sombra = sombraContato(0.62, 0.3, 0.75); this.g.add(this.sombra); this.contato = sombraContato(0.42, 0.16, 0.9); this.g.add(this.contato);
    this.bod.renderOrder = 20; this.cab.renderOrder = 21;
  }
  set(A, camPos, t) {
    const D = this.D; this.g.position.set(...A.pos);
    this.g.rotation.y = A.yaw ?? Math.atan2(camPos[0] - A.pos[0], camPos[2] - A.pos[2]);
    let P, mapa, s;
    if (this.quem === 'rafael') { P = poseRafael(D.rigs, A.corpo); s = escala(D.rigs, 'rafael', P); mapa = D.T[A.corpo.join('_')]; }
    else { P = D.rigs.rival.poses[A.pose]; s = escala(D.rigs, 'rival', P); mapa = D.T[`rival_${A.pose}${pisca('rival', t) ? '_p' : ''}`]; }
    const ax = ancoraX(this.quem, P);
    this.bod.material.map = mapa; this.bod.material.needsUpdate = true;
    this.bod.scale.set(P.w * s, P.h * s, 1); this.bod.position.set((P.w / 2 - ax) * s, (P.pes_y - P.h / 2) * s, 0);
    // respiração: 0,4 % da altura a cada 2,8 s
    this.corpo.scale.set(1, 1 + 0.004 * Math.sin(t * Math.PI * 2 / 2.8), 1);
    const sentado = this.quem === 'rafael' && A.corpo[1] === 6 && A.corpo[0] === 'v4';
    this.sombra.visible = this.contato.visible = !sentado && A.pos[1] < 0.06;
    this.sombra.position.y = 0.004 - A.pos[1]; this.contato.position.y = 0.005 - A.pos[1];
    this.cab.visible = this.quem === 'rafael';
    if (this.quem === 'rafael') {
      const H = D.rigs.v4.poses[String(A.cabeca)], hs = ROSTO_M / H.rosto[2];
      this.cab.material.map = D.T[(pisca('rafael', t) ? 'pis_' : 'cab_') + A.cabeca]; this.cab.material.needsUpdate = true;
      this.pesc.position.set((P.rosto[0] - ax) * s, (P.pes_y - P.rosto[1] - 0.98 * P.rosto[2]) * s, 0.003);
      this.pesc.rotation.z = (A.andando ? 0 : 0.6 * Math.sin(t * 0.9)) * Math.PI / 180;   // cabeça: ±0,6° de idle
      this.cab.scale.set(H.w * hs, H.h * hs, 1); this.cab.position.set((H.w / 2 - H.rosto[0]) * hs, 0.98 * ROSTO_M + (H.rosto[1] - H.h / 2) * hs, 0);
    }
  }
}
function telaPainel(ctx, W, H, estado, seg) {
  ctx.fillStyle = '#081016'; ctx.fillRect(0, 0, W, H);
  const alerta = estado === 'alerta';
  ctx.fillStyle = alerta ? '#ff3b30' : '#59e39a'; ctx.font = 'bold 34px sans-serif'; ctx.fillText(alerta ? 'PRESSÃO BAIXA' : 'CÂMARA DE TESTES 01', 26, 54);
  ctx.fillStyle = '#e8eef2'; ctx.font = 'bold 76px sans-serif'; ctx.fillText('R$ 1.000 / h', 26, 150);
  ctx.fillStyle = '#8ea0ab'; ctx.font = '28px sans-serif'; ctx.fillText(`O₂ ${String(Math.floor(Math.max(0, Math.ceil(seg)) / 60)).padStart(2, '0')}:${String(Math.max(0, Math.ceil(seg)) % 60).padStart(2, '0')}`, 26, 210);
  ctx.fillStyle = alerta ? '#ff3b30' : '#59e39a'; ctx.fillRect(26, 236, Math.max(0, (seg / 240)) * (W - 52), 18);
}
const Conteudo = ({D, frame}) => {
  const {camera, size, gl, scene} = useThree();
  const t = frame / 30;
  const M = useMemo(() => {
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05; gl.outputColorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.42;
    const {W, H} = construir();
    const rel2 = relogioO2(); rel2.position.set(2.0, 1.62, MAPA.porta.z - MAPA.porta.parede - 0.01); rel2.rotation.y = Math.PI; W.add(rel2); H.relogio2 = rel2;
    const bon = {rafael: new Boneco(D, 'rafael'), rival: new Boneco(D, 'rival')}; W.add(bon.rafael.g, bon.rival.g);
    H.corBase = {spot: H.spot.color.clone(), cam: H.luzesCamara.map((l) => l.color.clone())};
    return {W, H, bon, ultimaTela: ''};
  }, [D]);
  const c = cam(t), S = cenario(t), H = M.H;
  camera.fov = c.fov; camera.aspect = size.width / size.height; camera.near = 0.03; camera.far = 200;
  camera.position.set(...c.p); camera.up.set(0, 1, 0); camera.lookAt(...c.a); camera.updateProjectionMatrix();
  // cenário vivo
  H.porta.userData.abrir(S.ang); H.porta.userData.travar(S.trava); H.porta.userData.embacar(S.embaco);
  H.relogio.userData.mostrar(S.seg, S.estado); H.relogio2.userData.mostrar(S.seg, S.estado);
  H.cadeira.userData.tremer(t, S.treme); H.valvula.userData.girar(S.voltas); H.valvula.userData.vapor(S.vapor, t);
  H.vent.userData.girar(t * (S.vermelho > 0.5 ? 0.35 : 1)); H.giroflex.userData.ligar(t, S.vermelho);
  H.painel.userData.leds(t, S.estado === 'alerta' ? 'alerta' : 'ok');
  const chave = S.estado + Math.ceil(S.seg); if (chave !== M.ultimaTela) { M.ultimaTela = chave; H.painel.userData.tela((x, w, h) => telaPainel(x, w, h, S.estado, S.seg)); }
  H.carro.position.x = S.carro; H.carro.userData.rodar(S.carro);
  for (const a of H.arvores) a.userData.vento(t + a.position.x, 1);
  // luz vermelha: a câmara toda vai para o vermelho pulsante
  const pulso = S.vermelho * (0.75 + 0.25 * Math.sin(t * 7));
  const vermelho = new THREE.Color(0xff2a20);
  H.spot.color.copy(H.corBase.spot).lerp(vermelho, S.vermelho); H.spot.intensity = 38 * (1 - 0.45 * pulso);
  H.luzesCamara.forEach((l, i) => { l.color.copy(H.corBase.cam[i]).lerp(vermelho, S.vermelho); l.intensity = 5.5 * (1 + 0.4 * pulso); });
  // personagens (Rafael treme junto com a cadeira enquanto sentado)
  const R = rafael(t), V = rival(t);
  if (R.corpo[1] === 6 && R.corpo[0] === 'v4') { const cp = H.cadeira.userData.corpo.position; R.pos = [R.pos[0] + cp.x, R.pos[1], R.pos[2] + cp.z]; }
  M.bon.rafael.set(R, c.p, t); M.bon.rival.set(V, c.p, t);
  return <primitive object={M.W} />;
};
// legenda palavra a palavra na faixa inferior (até 3 palavras por vez, a palavra falada em amarelo)
function Legenda({t}) {
  let i = PALAVRAS.findIndex((w) => t >= w.s && t < w.e + 0.18);
  if (i < 0) { const j = PALAVRAS.findIndex((w) => w.s > t); if (j > 0 && PALAVRAS[j].s - PALAVRAS[j - 1].e < 0.5) i = j - 1; else return null; }
  const g0 = Math.floor(i / 3) * 3, grupo = PALAVRAS.slice(g0, g0 + 3);
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 1640, height: 150, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22}}>
      {grupo.map((w, k) => { const at = g0 + k === i, dito = g0 + k <= i; const sc = at ? interpolate(t - w.s, [0, 0.08, 0.16], [0.86, 1.1, 1.0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
        return <span key={k} style={{font: '900 78px "Arial Black", Arial, sans-serif', color: at ? '#ffd23a' : '#ffffff', opacity: dito ? 1 : 0.0, transform: `scale(${sc})`, display: 'inline-block',
          WebkitTextStroke: '10px #000', paintOrder: 'stroke fill', textShadow: '0 6px 10px rgba(0,0,0,0.55)', textTransform: 'uppercase'}}>{w.w.replace(/[.,:]/g, '')}</span>; })}
    </div>
  );
}
export const Camara: React.FC = () => {
  const frame = useCurrentFrame(); const {width, height} = useVideoConfig();
  const [D, setD] = useState(null); const [h] = useState(() => delayRender('camara', {timeoutInMilliseconds: 300000}));
  useEffect(() => { carregar().then((d) => { setD(d); continueRender(h); }); }, []);
  const t = frame / 30;
  return (
    <AbsoluteFill style={{backgroundColor: '#111'}}>
      {D ? <ThreeCanvas width={width} height={height} gl={{antialias: true, preserveDrawingBuffer: true}} shadows><Conteudo D={D} frame={frame} /></ThreeCanvas> : null}
      <Legenda t={t} />
      <Audio src={staticFile('camara/voz.m4a')} volume={1.0} />
      {SFX.map(([n, t0, v, loop], k) => <Sequence key={k} from={Math.round(t0 * 30)}><Audio src={staticFile(`camara/sfx/${n}.mp3`)} volume={v} loop={!!loop} /></Sequence>)}
    </AbsoluteFill>
  );
};
export const DURACAO_QUADROS = Math.round(DURACAO * 30);
