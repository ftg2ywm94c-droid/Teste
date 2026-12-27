// @ts-nocheck
// Mundo do vídeo "Ele fechou a porta e o ar acabou": montado SÓ com módulos da biblioteca (src/biblioteca/modulos.ts).
// Mapa (m): câmara de testes x [-2,6; 2,6], z [-2,0; 3,4], pé-direito 3,2; parede da porta z = -2,0 (dentro) a -2,4 (fora);
// corredor do laboratório x [-7; 7], z [-6,0; -2,4], pé-direito 3,4, janelas para a rua; rua lá fora (z < -6,4) com árvores,
// postes e um carro passando. Objeto-herói novo: relógio de O2 + válvula de alívio atrás do painel.
import * as THREE from 'three';
import {parede, piso, porta, janela, mesa, cadeira, cano, painel, valvula, veiculo, arvore, poste, relogioO2, dinheiro, giroflex, ventilador,
  caixa, mat, liso, luz, sombraContato} from '../biblioteca/modulos';

export const MAPA = {
  camara: {x0: -2.6, x1: 2.6, z0: -2.0, z1: 3.4, h: 3.2},
  corredor: {x0: -7, x1: 7, z0: -8.0, z1: -2.4, h: 3.4},
  porta: {x: 0, z: -2.0, D: 2.1, cy: 1.09, parede: 0.4},
  cadeira: [0.8, 0, -0.1],
  mesa: [-0.6, 0, 1.0],
  painel: [2.4, 0, -0.6],
  valvula: [2.6, 0.942, -1.45],
  relogio: [0, 2.72, -1.99],
};
export const USADOS = [];   // módulos usados (para o relatório)
const usa = (m) => { USADOS.push(m.userData.modulo); return m; };

export function construir() {
  const W = new THREE.Group(); const H = {};
  const C = MAPA.camara, K = MAPA.corredor, P = MAPA.porta;
  // ---------------- CÂMARA
  const pc = usa(piso(C.x1 - C.x0, C.z1 - C.z0, {mat: 'grade_piso'})); pc.position.set(0, 0, (C.z0 + C.z1) / 2); W.add(pc);
  const vao = {x: 0, y: 0, w: 2 * (P.D / 2 + 0.42), h: 2 * (P.D / 2 + 0.42)};
  const pd = usa(parede(C.x1 - C.x0, C.h, {mat: 'aco_placas', e: 0.2, vaos: [vao], led: 0xffe0b0, ledY: C.h - 0.1})); pd.position.set(0, 0, C.z0); W.add(pd); H.ledPorta = pd.userData.led;
  const pf = usa(parede(C.x1 - C.x0, C.h, {mat: 'aco_placas', e: 0.2, led: 0xffe0b0, ledY: C.h - 0.1})); pf.position.set(0, 0, C.z1); pf.rotation.y = Math.PI; W.add(pf);
  const pe = usa(parede(C.z1 - C.z0, C.h, {mat: 'aco_placas', e: 0.2, led: 0xbfdcff, ledY: 0.18})); pe.position.set(C.x0, 0, (C.z0 + C.z1) / 2); pe.rotation.y = Math.PI / 2; W.add(pe); H.ledE = pe.userData.led;
  const pdir = usa(parede(C.z1 - C.z0, C.h, {mat: 'aco_placas', e: 0.2, led: 0xbfdcff, ledY: 0.18})); pdir.position.set(C.x1, 0, (C.z0 + C.z1) / 2); pdir.rotation.y = -Math.PI / 2; W.add(pdir); H.ledD = pdir.userData.led;
  const teto = caixa(C.x1 - C.x0 + 0.4, 0.15, C.z1 - C.z0 + 0.4, mat('aco_placas', {cor: 0xd8dce0}), [0, C.h + 0.075, (C.z0 + C.z1) / 2]); W.add(teto);
  for (const x of [-1.3, 1.3]) { const l = caixa(0.12, 0.02, 4.2, luz(0xf4f8ff, 2.4), [x, C.h - 0.012, 0.7]); l.castShadow = false; W.add(l); }
  const vent = usa(ventilador(0.3)); vent.position.set(0, C.h - 0.02, 0.9); W.add(vent); H.vent = vent;
  // porta-cofre (anel no batente, folha com vidro), espelho de concreto do lado do corredor
  const dp = usa(porta({tipo: 'cofre', D: P.D, parede: P.parede, lado_de_fora: 'concreto_pintado'})); dp.position.set(P.x, 0, P.z); W.add(dp); H.porta = dp;
  // relógio de O2 acima da porta + giroflex
  const rel = usa(relogioO2()); rel.position.set(...MAPA.relogio); W.add(rel); H.relogio = rel;
  const gf = usa(giroflex()); gf.position.set(1.55, 2.95, C.z0 + 0.02); gf.rotation.x = Math.PI / 2; W.add(gf); H.giroflex = gf;
  // cadeira, mesa com o dinheiro, painel e válvula atrás dele
  const cd = usa(cadeira({assento: 0.45})); cd.position.set(...MAPA.cadeira); W.add(cd); H.cadeira = cd;
  const ms = usa(mesa(1.0, 0.6)); ms.position.set(...MAPA.mesa); W.add(ms);
  const din = usa(dinheiro(5)); din.position.set(MAPA.mesa[0] + 0.15, 0.75, MAPA.mesa[2] + 0.02); din.rotation.y = 0.25; W.add(din); H.dinheiro = din;
  const pn = usa(painel(0.8, 1.9, 0.35)); pn.position.set(...MAPA.painel); pn.rotation.y = -Math.PI / 2; W.add(pn); H.painel = pn;
  const vv = usa(valvula(0.2)); vv.position.set(...MAPA.valvula); vv.rotation.y = -Math.PI / 2; W.add(vv); H.valvula = vv;
  W.add(usa(cano([[C.x1 - 0.12, C.h - 0.25, C.z1 - 0.3], [C.x1 - 0.12, C.h - 0.25, MAPA.valvula[2]], [C.x1 - 0.12, MAPA.valvula[1] + 0.3, MAPA.valvula[2]]], 0.06)));
  W.add(usa(cano([[C.x1 - 0.12, MAPA.valvula[1] - 0.25, MAPA.valvula[2]], [C.x1 - 0.12, 0.3, MAPA.valvula[2]], [C.x1 - 0.12, 0.3, MAPA.valvula[2] + 0.5]], 0.05)));
  W.add(usa(cano([[C.x0 + 0.1, C.h - 0.2, C.z0 + 0.3], [C.x0 + 0.1, C.h - 0.2, C.z1 - 0.3]], 0.08)));
  W.add(usa(cano([[C.x0 + 0.3, C.h - 0.35, C.z0 + 0.12], [-1.6, C.h - 0.35, C.z0 + 0.12], [-1.6, 0.25, C.z0 + 0.12]], 0.045)));
  // ---------------- CORREDOR
  const pk = usa(piso(K.x1 - K.x0, K.z1 - K.z0, {mat: 'concreto_piso'})); pk.position.set(0, 0, (K.z0 + K.z1) / 2); W.add(pk);
  const pkd = usa(parede(K.x1 - K.x0, K.h, {mat: 'concreto_pintado', e: 0.2, vaos: [vao], rebites: false, painel: 2.4})); pkd.position.set(0, 0, K.z1); pkd.rotation.y = Math.PI; W.add(pkd);
  const jan = [-4.6, -1.6, 1.6, 4.6];
  const pkf = usa(parede(K.x1 - K.x0, K.h, {mat: 'concreto_pintado', e: 0.25, vaos: jan.map((x) => ({x, y: 0.9, w: 1.6, h: 1.5})), rebites: false, painel: 3.0})); pkf.position.set(0, 0, K.z0); W.add(pkf);
  for (const x of jan) { const j = usa(janela(1.6, 1.5, {y0: 0.9, opac: 0.12})); j.position.set(x, 0, K.z0 - 0.12); W.add(j); }
  for (const s of [-1, 1]) { const pl = usa(parede(K.z1 - K.z0, K.h, {mat: 'concreto_pintado', e: 0.2, rebites: false})); pl.position.set(s * K.x1, 0, (K.z0 + K.z1) / 2); pl.rotation.y = -s * Math.PI / 2; W.add(pl); }
  W.add(caixa(K.x1 - K.x0 + 0.4, 0.15, K.z1 - K.z0 + 0.4, mat('concreto_pintado'), [0, K.h + 0.075, (K.z0 + K.z1) / 2]));
  for (const [x, z] of [[-4.5, -4.2], [-1.5, -4.2], [1.5, -4.2], [4.5, -4.2], [-2.2, -6.6], [2.2, -6.6]]) { const l = caixa(1.2, 0.03, 0.3, luz(0xfff6e8, 2.2), [x, K.h - 0.02, z]); l.castShadow = false; W.add(l); }
  const pk2 = usa(painel(0.7, 1.6, 0.3, {cor: 0xe6e9ec})); pk2.position.set(3.4, 0, K.z1 - 0.15); pk2.rotation.y = Math.PI; W.add(pk2);
  const mk = usa(mesa(1.4, 0.7)); mk.position.set(-3.9, 0, K.z0 + 0.5); W.add(mk);
  W.add(usa(cano([[K.x0 + 0.2, K.h - 0.3, K.z0 + 0.25], [K.x1 - 0.2, K.h - 0.3, K.z0 + 0.25]], 0.09)));
  W.add(usa(cano([[K.x0 + 0.2, K.h - 0.55, K.z0 + 0.25], [K.x1 - 0.2, K.h - 0.55, K.z0 + 0.25]], 0.05, {cor: 0xd9b23a, mat: 'metal_pintado'})));
  const faixa = caixa(2.94, 0.006, 0.5, mat('faixa_alerta'), [0, 0.004, K.z1 - 0.25]); W.add(faixa);
  // ---------------- RUA (lá fora, vista pelas janelas)
  const rua = caixa(60, 0.05, 24, mat('asfalto'), [0, -0.05, -20.4]); W.add(rua);
  const calc = caixa(60, 0.12, 3, mat('concreto_piso'), [0, 0.06, -9.9]); W.add(calc);
  for (const [x, z, h, sem] of [[-8, -11.3, 6, 3], [-2.5, -11.6, 5.2, 9], [3.5, -11.2, 6.5, 5], [9, -11.5, 5.5, 7], [-5.5, -19, 7, 11], [5, -19.5, 6.8, 13]]) {
    const a = usa(arvore(h, {semente: sem})); a.position.set(x, 0.12, z); W.add(a); (H.arvores ||= []).push(a);
  }
  for (const x of [-11, 0.5, 12]) { const p = usa(poste(6)); p.position.set(x, 0.12, -11.0); p.rotation.y = -Math.PI / 2; W.add(p); }
  const car = usa(veiculo({cor: 0x1f5fa8})); car.position.set(-30, 0, -14.5); W.add(car); H.carro = car;
  // céu: cúpula com degradê
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 v; void main(){ v = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 v; void main(){ float h = clamp(v.y*1.6+0.15,0.,1.); vec3 c = mix(vec3(0.93,0.95,0.97), vec3(0.42,0.63,0.88), h); gl_FragColor = vec4(c,1.); }'}));
  W.add(ceu);
  // ---------------- LUZES
  const sol = new THREE.DirectionalLight(0xfff0d8, 3.2); sol.position.set(-8, 14, -26); sol.target.position.set(0, 0, -5); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, {left: -12, right: 12, top: 10, bottom: -10, near: 5, far: 60}); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  W.add(sol, sol.target); H.sol = sol;
  W.add(new THREE.HemisphereLight(0xe6eef5, 0x4a4540, 0.45));
  H.luzesCorredor = [[-4.5, -4.2], [0, -4.0], [4.5, -4.2], [-2.2, -6.6], [2.2, -6.6]].map(([x, z]) => { const l = new THREE.PointLight(0xfff1df, 9, 9, 1.4); l.position.set(x, K.h - 0.3, z); W.add(l); return l; });
  const sp = new THREE.SpotLight(0xf3f7ff, 38, 9, 1.05, 0.55, 1.3); sp.position.set(0.4, C.h - 0.15, 1.1); sp.target.position.set(0.5, 0, -0.4); sp.castShadow = true; sp.shadow.mapSize.set(1536, 1536); sp.shadow.bias = -0.0005; sp.shadow.normalBias = 0.02;
  W.add(sp, sp.target); H.spot = sp;
  H.luzesCamara = [[-1.4, 2.7, 1.9], [1.5, 2.7, -1.0], [0, 2.4, -1.4], [0.6, 2.7, 2.6]].map((p) => { const l = new THREE.PointLight(0xdfeaff, 5.5, 7, 1.5); l.position.set(...p); W.add(l); return l; });
  W.traverse((o) => { if (o.isMesh && o.material && (o.material.transparent || o.material.isMeshBasicMaterial)) o.castShadow = false; });
  return {W, H};
}
