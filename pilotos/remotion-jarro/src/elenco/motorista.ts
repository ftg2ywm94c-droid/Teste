// @ts-nocheck
// Motorista: uniforme azul-marinho, gravata, quepe com emblema dourado.
import * as THREE from 'three';
import {roupa, liso, naCabeca, SPH} from './kit';
export default {
  nome: 'Motorista', altura: 2.8, pele: '#f6e8da', bochecha: '#f89a8c',
  cabelo: {cor: '#45261a', frente: 0.3, lado: 0.0, tras: -0.3, volume: 0.03, franja: 0, risca: 1},
  braco: {manga: '#1f2a4a', r: 0.08}, perna: {calca: '#1f2a4a', r: 0.086}, mao: '#191216', sapato: '#100c10',
  tronco(P, D) {
    roupa.tronco(P, D, '#1f2a4a');
    roupa.frente(P, '#e9eef5', 0.4, 0.24, 0.72, 0.318, 'camisa');
    roupa.tubo(P.hips, P, '#151c33', [[0, 0.8, 0.27], [0, 0.62, 0.325], [0, 0.46, 0.34]], 0.026, 'gravata', true);
    for (const y of [0.5, 0.33, 0.16]) roupa.bola(P.hips, P, '#e3b03a', [0.05, y, 0.325], [0.022, 0.022, 0.012], 'botao');
  },
  extrasCabeca(P) {
    const m = liso('quepe' + P.f.nome, '#1f2a4a');
    naCabeca(P, m, new THREE.CylinderGeometry(0.66, 0.6, 0.26, 40), [0, 0.5, -0.02], [1, 1, 0.92], [-0.12, 0, 0], true);
    naCabeca(P, liso('aba' + P.f.nome, '#11152a'), new THREE.CylinderGeometry(1, 1, 0.025, 40, 1, false, -0.85, 1.7), [0, 0.37, 0.18], [0.5, 1, 0.5], [-0.05, 0, 0], true);
    naCabeca(P, liso('emblema' + P.f.nome, '#e3b03a'), SPH, [0, 0.52, 0.6], [0.07, 0.06, 0.02], [0, 0, 0]);
  },
};
