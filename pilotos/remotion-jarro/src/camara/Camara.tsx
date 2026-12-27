// @ts-nocheck
// "Ele fechou a porta e o ar acabou" — prévia completa (57,4 s, 1080x1920, 30 fps). Cenário 100 % da biblioteca de módulos
// (src/biblioteca), elenco 2.5D do pacote aprovado (Rafael v4/v5 com cabeça travada, Rival v5), voz Luciano, legenda palavra a palavra.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, getInputProps, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree, useFrame} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {carregarTexturas, sombraContato, relogioO2} from '../biblioteca/modulos';
import {construir, MAPA} from './mundo';
import {lerFX, VAL, instanciar, folhasProcedurais, semPBR, pisoReflexivo, coneLuz, montarComposer} from './fx';
import {cam, rafael, rival, pisca, cenario, DURACAO, ROSTO_M, SENTADO} from './roteiro.mjs';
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
  // pacote-camara-v2: Rafael sentado e na válvula (com volante em camada própria), Rival correndo
  rigs.v2 = await js('v2camara/rig.json');
  T.rafael_sentado_1 = await tex('v2camara/rafael_sentado_1.png'); T.rafael_sentado_1_p = await tex('v2camara/rafael_sentado_1_pisca.png');
  for (const k of [1, 2, 3]) { T['rafael_valv_' + k] = await tex(`v2camara/rafael_valv_${k}.png`); T['rafael_valv_' + k + '_vol'] = await tex(`v2camara/rafael_valv_${k}_volante.png`); }
  for (const k of [1, 2, 3, 4]) { T['rival_corre_' + k] = await tex(`v2camara/rival_corre_${k}.png`); T['rival_corre_' + k + '_p'] = await tex(`v2camara/rival_corre_${k}_pisca.png`); }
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
    this.volG = new THREE.Group(); this.volR = new THREE.Group(); this.vol = plano(); this.volR.add(this.vol); this.volG.add(this.volR); this.corpo.add(this.volG); this.vol.renderOrder = 19;
  }
  set(A, camPos, t, camRight, voltas = 0) {
    const D = this.D; this.g.position.set(...A.pos);
    this.g.rotation.y = A.yaw ?? Math.atan2(camPos[0] - A.pos[0], camPos[2] - A.pos[2]);
    let P, mapa, s, ax, v2 = false;
    if (this.quem === 'rafael' && A.corpo[0] === 'v2') {
      v2 = true; P = D.rigs.v2.poses[A.corpo[1]]; s = ROSTO_M / P.rosto[2]; if (A.corpo[1] === 'rafael_sentado_1') s *= SENTADO.k;
      mapa = D.T[A.corpo[1] + (A.corpo[1] === 'rafael_sentado_1' && pisca('rafael', t) ? '_p' : '')]; ax = P.rosto[0];
    } else if (this.quem === 'rafael') { P = poseRafael(D.rigs, A.corpo); s = escala(D.rigs, 'rafael', P); mapa = D.T[A.corpo.join('_')]; ax = ancoraX('rafael', P); }
    else if (String(A.pose).startsWith('corre')) { P = D.rigs.v2.poses['rival_' + A.pose]; s = escala(D.rigs, 'rival', P); mapa = D.T[`rival_${A.pose}${pisca('rival', t) ? '_p' : ''}`]; ax = P.centro_x; }
    else { P = D.rigs.rival.poses[A.pose]; s = escala(D.rigs, 'rival', P); mapa = D.T[`rival_${A.pose}${pisca('rival', t) ? '_p' : ''}`]; ax = ancoraX('rival', P); }
    // desenho de perfil andando/correndo olha para a direita: espelha quando o movimento vai para a esquerda da tela
    const flip = A.dir && camRight && (A.dir[0] * camRight[0] + A.dir[1] * camRight[2]) < 0 ? -1 : 1;
    this.bod.material.map = mapa; this.bod.material.needsUpdate = true;
    this.bod.scale.set(P.w * s * flip, P.h * s, 1); this.bod.position.set((P.w / 2 - ax) * s * flip, (P.pes_y - P.h / 2) * s, 0);
    this.corpo.scale.set(1, 1 + 0.004 * Math.sin(t * Math.PI * 2 / 2.8), 1);
    // volante desenhado (válvula): camada própria girando no plano da roda (elipse -> círculo -> gira -> elipse)
    const V = v2 && P.volante; this.volG.visible = !!V;
    if (V) {
      const m = D.T[A.corpo[1] + '_vol'], k = V.eb / V.ea; this.vol.material.map = m; this.vol.material.needsUpdate = true;
      this.volG.position.set((V.cubo[0] - ax) * s, (P.pes_y - V.cubo[1]) * s, -0.002); this.volG.scale.set(1 / k, 1, 1);
      this.volR.rotation.z = voltas * Math.PI * 2;
      this.vol.scale.set(V.w * s * k, V.h * s, 1); this.vol.position.set((V.w / 2 - V.c[0]) * s * k, (V.c[1] - V.h / 2) * s, 0);
    }
    const sentado = v2 && A.corpo[1] === 'rafael_sentado_1';
    this.sombra.visible = !sentado && A.pos[1] < 0.06; this.contato.visible = A.pos[1] < 0.06;
    this.sombra.position.y = 0.004 - A.pos[1]; this.contato.position.y = 0.005 - A.pos[1];
    this.contato.position.x = sentado ? 0.37 : 0; this.contato.scale.set(sentado ? 0.7 : 1, 1, 1);
    this.cab.visible = this.quem === 'rafael' && !v2;
    if (this.cab.visible) {
      const H = D.rigs.v4.poses[String(A.cabeca)], hs = ROSTO_M / H.rosto[2];
      this.cab.material.map = D.T[(pisca('rafael', t) ? 'pis_' : 'cab_') + A.cabeca]; this.cab.material.needsUpdate = true;
      this.pesc.position.set((P.rosto[0] - ax) * s * flip, (P.pes_y - P.rosto[1] - 0.98 * P.rosto[2]) * s, 0.003);
      this.pesc.rotation.z = (A.andando ? 0 : 0.6 * Math.sin(t * 0.9)) * Math.PI / 180;
      this.cab.scale.set(H.w * hs, H.h * hs, 1); this.cab.position.set((H.w / 2 - H.rosto[0]) * hs, 0.98 * ROSTO_M + (H.rosto[1] - H.h / 2) * hs, 0);
    }
  }
}
function telaPainel(ctx, W, H, estado, seg) {
  ctx.fillStyle = '#081016'; ctx.fillRect(0, 0, W, H);
  const alerta = estado === 'alerta';
  ctx.fillStyle = alerta ? '#ff3b30' : '#59e39a'; ctx.font = 'bold 34px sans-serif'; ctx.fillText(alerta ? 'PRESSÃO ALTA' : 'CÂMARA DE TESTES 01', 26, 54);
  ctx.fillStyle = '#e8eef2'; ctx.font = 'bold 76px sans-serif'; ctx.fillText('R$ 1.000', 26, 150); ctx.font = 'bold 30px sans-serif'; ctx.fillStyle = '#8ea0ab'; ctx.fillText('SE FICAR 4 MINUTOS', 300, 150);
  ctx.fillStyle = '#8ea0ab'; ctx.font = '28px sans-serif'; ctx.fillText(`O₂ ${String(Math.floor(Math.max(0, Math.ceil(seg)) / 60)).padStart(2, '0')}:${String(Math.max(0, Math.ceil(seg)) % 60).padStart(2, '0')}`, 26, 210);
  ctx.fillStyle = alerta ? '#ff3b30' : '#59e39a'; ctx.fillRect(26, 236, Math.max(0, (seg / 240)) * (W - 52), 18);
}
const Conteudo = ({D, frame, onInfo}) => {
  const {camera, size, gl, scene} = useThree();
  const t = frame / 30;
  const M = useMemo(() => {
    gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05; gl.outputColorSpace = THREE.SRGBColorSpace;
    const pm = new THREE.PMREMGenerator(gl); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.42;
    const {W, H} = construir();
    const fx = lerFX(), info: any = {fx};
    // 2. PBR (ligado = mapas cor/normal/rugosidade/metal/AO da biblioteca; desligado só para medir o custo)
    if (!fx.pbr) semPBR(W);
    // 1. instanciamento: folhas procedurais + união das malhas estáticas repetidas (rebites, estantes, juntas, luminárias)
    if (fx.inst) {
      W.add(folhasProcedurais({x0: -14, x1: 14, z0: -8.15, z1: -11.0, y: 0.12}, new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.85, side: THREE.DoubleSide})));
      info.inst = instanciar(W, Object.values(H).flat());
    }
    // 3. reflexo planar no piso epóxi do galpão
    if (fx.refl) { const r = pisoReflexivo(13.9, 5.5, size.width * gl.getPixelRatio(), size.height * gl.getPixelRatio()); r.position.set(0, 0.012, -5.2); W.add(r); }
    // 5. luz volumétrica: cones nas 8 luminárias do galpão, nas 2 calhas e no spot da câmara
    H.cones = []; H.conesCamara = [];
    if (fx.vol) {
      for (const [x, z] of [[-4.5, -4.0], [-1.5, -4.0], [1.5, -4.0], [4.5, -4.0], [-4.5, -6.8], [-1.5, -6.8], [1.5, -6.8], [4.5, -6.8]]) {
        const c = coneLuz(0.3, 1.25, 4.45, 0xfff1df); c.position.set(x, 4.56, z); c.scale.set(2.0, 1, 1); W.add(c); H.cones.push(c); }
      for (const x of [-1.3, 1.3]) { const c = coneLuz(0.1, 0.7, 3.9, 0xe6efff); c.position.set(x, 3.98, 0.7); c.scale.set(1, 1, 2.6); W.add(c); H.conesCamara.push(c); }
      const sc = coneLuz(0.07, 1.25, 4.0, 0xf3f7ff); sc.position.set(0.4, 3.85, 1.1);
      const dir = new THREE.Vector3(0.2, -3.85, -1.3).normalize(); sc.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir); W.add(sc); H.conesCamara.push(sc);
    }
    let calls = 0; W.traverse((o) => { if (o.isMesh || o.isPoints || o.isLine) calls++; }); info.objetos_desenhaveis = calls;
    const bon = {rafael: new Boneco(D, 'rafael'), rival: new Boneco(D, 'rival')}; W.add(bon.rafael.g, bon.rival.g);
    H.corBase = {spot: H.spot.color.clone(), cam: H.luzesCamara.map((l) => l.color.clone())};
    H.canosBase = H.canosTremem.map((c) => c.position.clone());
    const composer = montarComposer(gl, scene, camera, size, fx);
    return {W, H, bon, ultimaTela: '', composer, info};
  }, [D]);
  useFrame(() => { gl.info.autoReset = false; gl.info.reset(); M.composer.render(); M.info.draw_calls = gl.info.render.calls; M.info.triangulos = gl.info.render.triangles; }, 1);
  useEffect(() => { if (onInfo) setTimeout(() => onInfo({...M.info}), 50); }, [frame]);
  const pc = (getInputProps() || {}).cam; const c = pc ? {...cam(t), ...pc} : cam(t), S = cenario(t), H = M.H;   // cam = câmera de inspeção só para frame de auditoria
  camera.fov = c.fov; camera.aspect = size.width / size.height; camera.near = 0.03; camera.far = 200;
  camera.position.set(...c.p); camera.up.set(0, 1, 0); camera.lookAt(...c.a); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const fw = [c.a[0] - c.p[0], c.a[2] - c.p[2]], fl = Math.hypot(...fw), camRight = [-fw[1] / fl, 0, fw[0] / fl];
  // cenário vivo
  H.porta.userData.abrir(S.ang); H.porta.userData.travar(S.trava); H.porta.userData.embacar(S.embaco);
  H.relogio.userData.mostrar(S.seg, S.estado); H.bandeira.userData.mostrar(S.seg, S.estado);
  H.manometro.userData.pressao(S.P, t); H.sensor.userData.pisar(S.sensor); H.saida.userData.fechar(S.saida);
  H.vent.userData.girar(t); H.fitas.userData.fluxo(S.fluxo, t); H.particulas.userData.mover(t, 1);
  H.giroflex.userData.ligar(t, S.vermelho); H.painel.userData.leds(t, S.estado === 'alerta' ? 'alerta' : 'ok');
  H.valvula3d.visible = S.valvula3d; H.jato.userData.soprar(S.jato, t, camera); H.papelada.userData.ar(S.papel, t);
  H.canosTremem.forEach((cn, i) => { cn.position.copy(H.canosBase[i]); cn.position.x += S.vibra * 0.006 * Math.sin(t * 57 + i); cn.position.y += S.vibra * 0.004 * Math.sin(t * 43 + 2 * i); });
  const chave = S.estado + Math.ceil(S.seg); if (chave !== M.ultimaTela) { M.ultimaTela = chave; H.painel.userData.tela((x, w, h) => telaPainel(x, w, h, S.estado, S.seg)); }
  H.carro.position.x = S.carro; H.carro.userData.rodar(S.carro); H.carro2.position.x = S.carro2; H.carro2.userData.rodar(-S.carro2);
  H.empilhadeira.position.x = S.empX; H.empilhadeira.userData.rodar(-S.empX, t);
  for (const a of H.arvores) a.userData.vento(t + a.position.x, 1);
  const pulso = S.vermelho * (0.75 + 0.25 * Math.sin(t * 7));
  const vermelho = new THREE.Color(0xff2a20);
  H.spot.color.copy(H.corBase.spot).lerp(vermelho, S.vermelho); H.spot.intensity = 38 * (1 - 0.45 * pulso);
  H.luzesCamara.forEach((l, i) => { l.color.copy(H.corBase.cam[i]).lerp(vermelho, S.vermelho); l.intensity = 5.5 * (1 + 0.4 * pulso); });
  for (const c of H.cones) c.material.uniforms.t.value = t;
  for (const c of H.conesCamara) { c.material.uniforms.t.value = t; c.material.uniforms.cor.value.copy(c.userData.base).lerp(vermelho, S.vermelho); c.material.uniforms.opac.value = 0.6 * VAL.vol.opac * (1 - 0.35 * pulso); }
  const R = rafael(t), V = rival(t);
  M.bon.rafael.set(R, c.p, t, camRight, S.voltas); M.bon.rival.set(V, c.p, t, camRight);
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
  const dbg = !!(getInputProps() || {}).debug; const [info, setInfo] = useState(null);
  return (
    <AbsoluteFill style={{backgroundColor: '#111'}}>
      {dbg ? <div style={{position: 'absolute', zIndex: 9, left: 20, top: 20, right: 20, font: '28px monospace', color: '#0f0', background: '#000c', whiteSpace: 'pre-wrap'}}>{info ? JSON.stringify(info, null, 1) : 'sem info'}</div> : null}
      {D ? <ThreeCanvas width={width} height={height} gl={{antialias: true, preserveDrawingBuffer: true}} shadows><Conteudo D={D} frame={frame} onInfo={dbg ? setInfo : null} /></ThreeCanvas> : null}
      <Legenda t={t} />
      <Audio src={staticFile('camara2/mix.m4a')} volume={1.0} />
    </AbsoluteFill>
  );
};
export const DURACAO_QUADROS = Math.round(DURACAO * 30);
