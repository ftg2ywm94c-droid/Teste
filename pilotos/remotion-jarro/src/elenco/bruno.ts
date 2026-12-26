// @ts-nocheck
// Bruno: boné preto, moletom azul-acinzentado com capuz e bolso, calça jeans, tênis branco.
import * as THREE from 'three';
import {roupa, liso, naCabeca, SPH} from './kit';
export default {
  nome: 'Bruno', altura: 2.8, pele: '#f6e8da', bochecha: '#f89a8c', sobrancelha: '#1a1418',
  cabelo: {cor: '#1e181c', frente: 0.2, lado: -0.05, tras: -0.3, volume: 0.02, franja: 0, risca: 1},
  braco: {manga: '#6f86a3', r: 0.085}, perna: {calca: '#4a6fa0', r: 0.088}, mao: '#191216', sapato: '#f2f0ec', sapatoTam: [0.12, 0.08, 0.19],
  tronco(P, D) {
    roupa.tronco(P, D, '#6f86a3', [[0.0, -0.12], [0.32, -0.1], [0.35, 0.1], [0.36, 0.4], [0.34, 0.62], [0.29, 0.78], [0.18, 0.86], [0.0, 0.9]]);
    roupa.tubo(P.hips, P, '#61789a', [[-0.22, 0.8, -0.05], [-0.15, 0.86, -0.22], [0, 0.88, -0.27], [0.15, 0.86, -0.22], [0.22, 0.8, -0.05]], 0.07, 'capuz', true);
    roupa.frente(P, '#647b98', 0.9, 0.16, 0.12, 0.36, 'bolso', true);
    roupa.tubo(P.hips, P, '#e9e6e0', [[-0.05, 0.8, 0.27], [-0.06, 0.62, 0.33]], 0.01, 'cordao');
    roupa.tubo(P.hips, P, '#e9e6e0', [[0.05, 0.8, 0.27], [0.06, 0.62, 0.33]], 0.01, 'cordao');
  },
  extrasCabeca(P) {
    const m = liso('bone' + P.f.nome, '#1c1a1e');
    naCabeca(P, m, new THREE.SphereGeometry(1, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.52), [0, 0.1, 0], [0.63, 0.56, 0.56], [0, 0, 0], true);
    naCabeca(P, m, new THREE.CylinderGeometry(1, 1, 0.02, 40, 1, false, -0.9, 1.8), [0, 0.13, 0.25], [0.5, 1, 0.55], [-0.1, 0, 0], true);
  },
};
