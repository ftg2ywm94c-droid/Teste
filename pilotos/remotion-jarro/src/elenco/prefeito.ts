// @ts-nocheck
// Prefeito: cabelo grisalho com entradas, bigode, terno escuro, camisa branca e gravata vermelha.
import * as THREE from 'three';
import {roupa, liso, naCabeca, SPH, zRosto} from './kit';
export default {
  nome: 'Prefeito', altura: 2.75, pele: '#f6e8da', bochecha: '#f39486', sobrancelha: '#7d7a7c', cabeca: 0.86,
  cabelo: {cor: '#a6a3a4', frente: 0.46, lado: 0.02, tras: -0.3, volume: 0.07, franja: 0, risca: 1},
  braco: {manga: '#24262f', r: 0.08}, perna: {calca: '#24262f', r: 0.088}, mao: '#191216', sapato: '#120e12',
  tronco(P, D) {
    roupa.tronco(P, D, '#24262f', [[0.0, -0.12], [0.3, -0.1], [0.34, 0.1], [0.35, 0.4], [0.33, 0.62], [0.28, 0.78], [0.16, 0.86], [0.0, 0.9]]);
    roupa.frente(P, '#f2eee8', 0.55, 0.36, 0.64, 0.322, 'camisa');
    roupa.tubo(P.hips, P, '#c21f26', [[0, 0.8, 0.27], [0, 0.6, 0.33], [0, 0.42, 0.345]], 0.03, 'gravata', true);
    roupa.tubo(P.hips, P, '#1b1d25', [[-0.15, 0.8, 0.22], [-0.1, 0.55, 0.335], [-0.02, 0.36, 0.35]], 0.02, 'lapela', true);
    roupa.tubo(P.hips, P, '#1b1d25', [[0.15, 0.8, 0.22], [0.1, 0.55, 0.335], [0.02, 0.36, 0.35]], 0.02, 'lapela', true);
  },
  extrasCabeca(P) {
    const m = liso('bigode' + P.f.nome, '#5c5658');
    for (const s of [-1, 1]) naCabeca(P, m, SPH, [s * 0.075, -0.175, zRosto(0.075, -0.175) + 0.005], [0.095, 0.045, 0.04], [0, 0, s * 0.35], true);
  },
};
