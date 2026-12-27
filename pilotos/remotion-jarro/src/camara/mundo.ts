// @ts-nocheck
// Mundo do vídeo "Ele fechou a porta e o ar acabou" (v2): montado SÓ com módulos da biblioteca (src/biblioteca/modulos.ts).
// 4 ambientes no mesmo mapa (m): GALPÃO do laboratório (exterior da câmara: estantes, empilhadeira, portão para a rua),
// CORREDOR/vão da porta-cofre, DENTRO da câmara (x [-2,6; 2,6], z [-2,0; 3,4], pé-direito 3,2) e CLOSE da válvula (parede direita).
// Objetos-herói desta cena: manômetro (pressão) + sensor de piso que dispara a porta.
import * as THREE from 'three';
import {parede, piso, porta, mesa, cadeira, cano, painel, valvula, veiculo, arvore, poste, relogioO2, dinheiro, giroflex, ventilador,
  manometro, sensorPiso, saidaAr, papelada, estante, empilhadeira, jatoVapor, fitasVento, particulasAr, relogioBandeira,
  caixa, mat, luz} from '../biblioteca/modulos';

export const MAPA = {
  camara: {x0: -2.6, x1: 2.6, z0: -2.0, z1: 3.4, h: 4.0},
  corredor: {x0: -7, x1: 7, z0: -8.0, z1: -2.4, h: 4.6},
  porta: {x: 0, z: -2.0, D: 2.1, cy: 1.09, parede: 0.4},
  cadeira: [0.75, 0, 0.0],                 // gira +90°: a frente olha para +x (para o manômetro)
  mesa: [-1.35, 0, 0.95],
  painel: [2.4, 0, -0.6],
  manometro: [2.6, 1.45, 0.12],
  valvula: {cubo: [2.6 - 0.69, 1.135, 1.35], parede: 2.6},   // volante a 0,69 m da parede (medido no desenho aprovado)
  sensor: [-0.55, 0, -0.75],
  saida: [-0.9, 2.35, 3.4],
  ventilador: [0, 3.98, 0.9],
  relogio: [0, 2.72, -1.99],
  bandeira: [1.9, 2.75, -2.97],
  empilhadeiraZ: -3.65,
};
export const USADOS = [];
const usa = (m) => { USADOS.push(m.userData.modulo); return m; };

export function construir() {
  const W = new THREE.Group(); const H = {};
  const C = MAPA.camara, K = MAPA.corredor, P = MAPA.porta;
  // ---------------- DENTRO DA CÂMARA
  const pc = usa(piso(C.x1 - C.x0, C.z1 - C.z0, {mat: 'grade_piso'})); pc.position.set(0, 0, (C.z0 + C.z1) / 2); W.add(pc);
  const vao = {x: 0, y: 0, w: 2 * (P.D / 2 + 0.42), h: 2 * (P.D / 2 + 0.42)};
  const pd = usa(parede(C.x1 - C.x0, C.h, {mat: 'aco_placas', e: 0.2, vaos: [vao], led: 0xffe0b0, ledY: C.h - 0.1, ledI: 3.0})); pd.position.set(0, 0, C.z0); W.add(pd);
  const pf = usa(parede(C.x1 - C.x0, C.h, {mat: 'aco_placas', e: 0.2, led: 0xffe0b0, ledY: C.h - 0.1, ledI: 3.0})); pf.position.set(0, 0, C.z1); pf.rotation.y = Math.PI; W.add(pf);
  const pe = usa(parede(C.z1 - C.z0, C.h, {mat: 'aco_placas', e: 0.2, led: 0xbfdcff, ledY: 0.18, ledI: 3.0})); pe.position.set(C.x0, 0, (C.z0 + C.z1) / 2); pe.rotation.y = Math.PI / 2; W.add(pe);
  const pdir = usa(parede(C.z1 - C.z0, C.h, {mat: 'aco_placas', e: 0.2, led: 0xbfdcff, ledY: 0.18, ledI: 3.0})); pdir.position.set(C.x1, 0, (C.z0 + C.z1) / 2); pdir.rotation.y = -Math.PI / 2; W.add(pdir);
  W.add(caixa(C.x1 - C.x0 + 0.4, 0.15, C.z1 - C.z0 + 0.4, mat('aco_placas', {cor: 0xd8dce0}), [0, C.h + 0.075, (C.z0 + C.z1) / 2]));
  for (const x of [-1.3, 1.3]) { const l = caixa(0.12, 0.02, 4.2, luz(0xf4f8ff, 3.4), [x, C.h - 0.012, 0.7]); l.castShadow = false; W.add(l); }
  // ventilador no teto empurrando ar para baixo (fitas + poeira mostram o fluxo) e a saída de ar com grade, que fecha com a porta
  const vent = usa(ventilador(0.3)); vent.position.set(...MAPA.ventilador); W.add(vent); H.vent = vent;
  const fit = usa(fitasVento(8, {r: 0.3, L: 0.42})); fit.position.set(MAPA.ventilador[0], MAPA.ventilador[1] - 0.05, MAPA.ventilador[2]); W.add(fit); H.fitas = fit;
  const par = usa(particulasAr(420, 4.6, 3.8, 4.8)); par.position.set(0, 0, 0.9); W.add(par); H.particulas = par;
  const sd = usa(saidaAr({w: 0.9, h: 0.6})); sd.position.set(...MAPA.saida); sd.rotation.y = Math.PI; W.add(sd); H.saida = sd;
  W.add(usa(cano([[MAPA.saida[0], MAPA.saida[1] + 0.35, C.z1 - 0.1], [MAPA.saida[0], C.h - 0.15, C.z1 - 0.1], [C.x0 + 0.1, C.h - 0.15, C.z1 - 0.1]], 0.09)));
  // porta-cofre + relógio de O2 + giroflex
  const dp = usa(porta({tipo: 'cofre', D: P.D, parede: P.parede, lado_de_fora: 'concreto_pintado'})); dp.position.set(P.x, 0, P.z); W.add(dp); H.porta = dp;
  const rel = usa(relogioO2()); rel.position.set(...MAPA.relogio); W.add(rel); H.relogio = rel;
  const gf = usa(giroflex()); gf.position.set(1.55, 2.95, C.z0 + 0.02); gf.rotation.x = Math.PI / 2; W.add(gf); H.giroflex = gf;
  // cadeira (frente para o manômetro), mesa com o dinheiro, papelada no chão, sensor de piso entre a porta e a mesa
  const cd = usa(cadeira({assento: 0.45})); cd.position.set(...MAPA.cadeira); cd.rotation.y = Math.PI / 2; W.add(cd); H.cadeira = cd;
  const ms = usa(mesa(1.0, 0.6)); ms.position.set(...MAPA.mesa); W.add(ms);
  const din = usa(dinheiro(5)); din.position.set(MAPA.mesa[0] + 0.1, 0.75, MAPA.mesa[2] - 0.05); din.rotation.y = 0.25; W.add(din); H.dinheiro = din;
  const pap = usa(papelada(6)); pap.position.set(-1.0, 0.0, 0.05); W.add(pap); H.papelada = pap;
  const sen = usa(sensorPiso({l: 0.8})); sen.position.set(...MAPA.sensor); W.add(sen); H.sensor = sen;
  // parede direita: painel (perto da porta), manômetro e, atrás do painel, a válvula vermelha (cano de 0,69 m até o volante)
  const pn = usa(painel(0.8, 1.9, 0.35, {mat: 'aco_escovado', cor: 0x9aa4ad})); pn.position.set(...MAPA.painel); pn.rotation.y = -Math.PI / 2; W.add(pn); H.painel = pn;
  const mn = usa(manometro({r: 0.22})); mn.position.set(MAPA.manometro[0] - 0.005, MAPA.manometro[1], MAPA.manometro[2]); mn.rotation.y = -Math.PI / 2; W.add(mn); H.manometro = mn;
  const V = MAPA.valvula, valvG = new THREE.Group(); W.add(valvG); H.valvula3d = valvG;
  const vv = usa(valvula(0.2)); vv.position.set(V.cubo[0] + 0.38, V.cubo[1], V.cubo[2]); vv.rotation.y = -Math.PI / 2; valvG.add(vv); H.valvula = vv;
  valvG.add(usa(cano([[V.parede, V.cubo[1], V.cubo[2]], [V.cubo[0] + 0.38, V.cubo[1], V.cubo[2]]], 0.1)));
  W.add(usa(cano([[C.x1 - 0.12, C.h - 0.25, C.z1 - 0.3], [C.x1 - 0.12, C.h - 0.25, V.cubo[2]], [C.x1 - 0.12, V.cubo[1] + 0.3, V.cubo[2]]], 0.06)));
  W.add(usa(cano([[C.x1 - 0.12, MAPA.manometro[1] - 0.3, MAPA.manometro[2]], [C.x1 - 0.12, 0.25, MAPA.manometro[2]], [C.x1 - 0.12, 0.25, -1.6]], 0.04)));
  const canoTreme = usa(cano([[C.x0 + 0.1, C.h - 0.2, C.z0 + 0.3], [C.x0 + 0.1, C.h - 0.2, C.z1 - 0.3]], 0.08)); W.add(canoTreme);
  const canoTreme2 = usa(cano([[C.x0 + 0.3, C.h - 0.35, C.z0 + 0.12], [-1.6, C.h - 0.35, C.z0 + 0.12], [-1.6, 0.25, C.z0 + 0.12]], 0.045)); W.add(canoTreme2);
  H.canosTremem = [canoTreme, canoTreme2];
  const jato = usa(jatoVapor({alcance: 1.7})); jato.position.set(V.parede - 0.25, V.cubo[1] + 0.12, V.cubo[2] - 0.12); jato.rotation.y = Math.PI * 0.82; W.add(jato); H.jato = jato;
  // ---------------- GALPÃO DO LABORATÓRIO (lado de fora da câmara)
  const pk = usa(piso(K.x1 - K.x0, K.z1 - K.z0, {mat: 'concreto_piso'})); pk.position.set(0, 0, (K.z0 + K.z1) / 2); W.add(pk);
  const pkd = usa(parede(K.x1 - K.x0, K.h, {mat: 'concreto_pintado', e: 0.2, vaos: [vao], rebites: false, painel: 2.4})); pkd.position.set(0, 0, K.z1); pkd.rotation.y = Math.PI; W.add(pkd);
  const portao = {x: 2.6, y: 0, w: 4.6, h: 3.4};
  const pkf = usa(parede(K.x1 - K.x0, K.h, {mat: 'chapa_azul', e: 0.25, vaos: [portao], rebites: false, painel: 2.0})); pkf.position.set(0, 0, K.z0); W.add(pkf);
  W.add(caixa(4.8, 0.25, 0.3, mat('faixa_alerta'), [portao.x, portao.h + 0.12, K.z0 - 0.1]));
  for (const s of [-1, 1]) { const pl = usa(parede(K.z1 - K.z0, K.h, {mat: 'concreto_pintado', e: 0.2, rebites: false})); pl.position.set(s * K.x1, 0, (K.z0 + K.z1) / 2); pl.rotation.y = -s * Math.PI / 2; W.add(pl); }
  W.add(caixa(K.x1 - K.x0 + 0.4, 0.15, K.z1 - K.z0 + 0.4, mat('concreto_pintado'), [0, K.h + 0.075, (K.z0 + K.z1) / 2]));
  for (const [x, z] of [[-4.5, -4.0], [-1.5, -4.0], [1.5, -4.0], [4.5, -4.0], [-4.5, -6.8], [-1.5, -6.8], [1.5, -6.8], [4.5, -6.8]]) { const l = caixa(1.4, 0.04, 0.25, luz(0xfff6e8, 3.4), [x, K.h - 0.03, z]); l.castShadow = false; W.add(l); }
  for (const [x, z, r, sem] of [[-6.4, -4.4, Math.PI / 2, 2], [-6.4, -7.0, Math.PI / 2, 5], [6.4, -6.2, -Math.PI / 2, 3], [-3.6, -7.45, 0, 7]]) { const e = usa(estante({semente: sem})); e.position.set(x, 0, z); e.rotation.y = r; W.add(e); }
  for (const z of [-3.15, -6.3]) W.add(caixa(13.6, 0.004, 0.1, mat('faixa_alerta'), [0, 0.003, z]));
  const faixa = caixa(2.94, 0.006, 0.5, mat('faixa_alerta'), [0, 0.004, K.z1 - 0.25]); W.add(faixa);
  const pk2 = usa(painel(0.7, 1.6, 0.3, {cor: 0xe6e9ec})); pk2.position.set(3.4, 0, K.z1 - 0.15); pk2.rotation.y = Math.PI; W.add(pk2);
  W.add(usa(cano([[K.x0 + 0.2, K.h - 0.35, K.z1 - 0.3], [K.x1 - 0.2, K.h - 0.35, K.z1 - 0.3]], 0.11)));
  W.add(usa(cano([[K.x0 + 0.2, K.h - 0.65, K.z1 - 0.3], [K.x1 - 0.2, K.h - 0.65, K.z1 - 0.3]], 0.06, {cor: 0xd9b23a, mat: 'metal_pintado'})));
  const band = usa(relogioBandeira()); band.position.set(...MAPA.bandeira); band.rotation.y = -Math.PI / 2; W.add(band); H.bandeira = band;
  const emp = usa(empilhadeira()); emp.position.set(4.4, 0, MAPA.empilhadeiraZ); emp.rotation.y = Math.PI; W.add(emp); H.empilhadeira = emp;
  // ---------------- RUA (vista pelo portão)
  W.add(caixa(60, 0.05, 24, mat('asfalto'), [0, -0.05, -20.4]));
  W.add(caixa(60, 0.12, 3, mat('concreto_piso'), [0, 0.06, -9.6]));
  for (const [x, z, h, sem] of [[-8, -11.3, 6, 3], [-2.5, -11.6, 5.2, 9], [3.5, -11.2, 6.5, 5], [9, -11.5, 5.5, 7], [-5.5, -19, 7, 11], [5, -19.5, 6.8, 13], [1.2, -18.0, 6.0, 4]]) {
    const a = usa(arvore(h, {semente: sem})); a.position.set(x, 0.12, z); W.add(a); (H.arvores ||= []).push(a);
  }
  for (const x of [-11, 0.5, 12]) { const p = usa(poste(6)); p.position.set(x, 0.12, -11.0); p.rotation.y = -Math.PI / 2; W.add(p); }
  const car = usa(veiculo({cor: 0x1f5fa8})); car.position.set(-30, 0, -14.5); W.add(car); H.carro = car;
  const car2 = usa(veiculo({cor: 0xc23b2b})); car2.position.set(30, 0, -17.5); car2.rotation.y = Math.PI; W.add(car2); H.carro2 = car2;
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 v; void main(){ v = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 v; void main(){ float h = clamp(v.y*1.6+0.15,0.,1.); vec3 c = mix(vec3(0.93,0.95,0.97), vec3(0.42,0.63,0.88), h); gl_FragColor = vec4(c,1.); }'}));
  W.add(ceu);
  // ---------------- LUZES
  const sol = new THREE.DirectionalLight(0xfff0d8, 3.2); sol.position.set(-8, 14, -26); sol.target.position.set(0, 0, -5); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, {left: -12, right: 12, top: 10, bottom: -10, near: 5, far: 60}); sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.02;
  W.add(sol, sol.target);
  W.add(new THREE.HemisphereLight(0xe6eef5, 0x4a4540, 0.45));
  [[-4.5, -4.0], [0, -3.6], [4.5, -4.0], [-3.0, -6.8], [3.0, -6.8]].forEach(([x, z]) => { const l = new THREE.PointLight(0xfff1df, 11, 10, 1.4); l.position.set(x, K.h - 0.4, z); W.add(l); });
  const sp = new THREE.SpotLight(0xf3f7ff, 38, 9, 1.05, 0.55, 1.3); sp.position.set(0.4, C.h - 0.15, 1.1); sp.target.position.set(0.6, 0, -0.2); sp.castShadow = true; sp.shadow.mapSize.set(1536, 1536); sp.shadow.bias = -0.0005; sp.shadow.normalBias = 0.02;
  W.add(sp, sp.target); H.spot = sp;
  H.luzesCamara = [[-1.4, 2.7, 1.9], [1.5, 2.7, -1.0], [0, 2.4, -1.4], [0.6, 2.7, 2.6], [1.9, 2.6, 0.9]].map((p) => { const l = new THREE.PointLight(0xdfeaff, 5.5, 7, 1.5); l.position.set(...p); W.add(l); return l; });
  W.traverse((o) => { if (o.isMesh && o.material && (o.material.transparent || o.material.isMeshBasicMaterial)) o.castShadow = false; });
  return {W, H};
}
