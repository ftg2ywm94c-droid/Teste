// @ts-nocheck
// Hóspede 2: senhora de cabelo grisalho em coque, óculos redondos, cardigã rosa, saia verde-azulada longa.
import * as THREE from 'three';
import {roupa, liso, naCabeca, SPH, zRosto} from './kit';
export default {
  nome: 'Hospede2', altura: 2.6, pele: '#f6e8da', bochecha: '#f49388', sobrancelha: '#8c8686', ombro: 0.28,
  cabelo: {cor: '#b7b2ae', frente: 0.34, lado: 0.0, tras: -0.25, volume: 0.12, franja: 0, risca: 1},
  braco: {manga: '#d79aa2', r: 0.075}, perna: {cor: '#2a2224'}, mao: '#191216', sapato: '#161214',
  tronco(P, D) {
    roupa.tronco(P, D, '#d79aa2', [[0.0, -0.1], [0.3, -0.08], [0.33, 0.1], [0.34, 0.4], [0.32, 0.62], [0.27, 0.78], [0.16, 0.86], [0.0, 0.9]], 'cardiga');
    roupa.saia(P, D, '#3f8f86', 0.8, 0.4);
  },
  extrasCabeca(P) {
    naCabeca(P, liso('coque' + P.f.nome, '#b7b2ae'), SPH, [0, 0.62, -0.12], [0.26, 0.2, 0.24], [0.3, 0, 0], true);
    const g = liso('oculos' + P.f.nome, '#3a2a22', false);
    const ring = new THREE.TorusGeometry(0.15, 0.016, 10, 40);
    for (const s of [-1, 1]) naCabeca(P, g, ring, [s * 0.195, -0.02, zRosto(0.195, -0.02) + 0.035], [1, 1.12, 1], [0, s * 0.25, 0]);
    naCabeca(P, g, new THREE.CylinderGeometry(0.012, 0.012, 0.09, 8), [0, 0.0, zRosto(0, 0) + 0.04], [1, 1, 1], [0, 0, Math.PI / 2]);
  },
};
