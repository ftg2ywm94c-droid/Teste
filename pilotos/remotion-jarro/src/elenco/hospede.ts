// @ts-nocheck
// Hóspede: vestido roxo até o joelho, cabelo longo ondulado castanho-escuro, salto preto.
import * as THREE from 'three';
import {roupa, liso, naCabeca, SPH} from './kit';
export default {
  nome: 'Hospede', altura: 2.7, pele: '#f6e8da', bochecha: '#ff8f98', sobrancelha: '#2a1612', ombro: 0.27,
  cabelo: {cor: '#3a2016', frente: 0.36, lado: -0.25, tras: -0.6, volume: 0.12, franja: 0.1, risca: -1},
  braco: {cor: '#fde4d2'}, membroR: 0.03, perna: {cor: '#fde4d2'}, pernaR: 0.034, mao: '#f1d3bd', sapato: '#141016', sapatoTam: [0.07, 0.07, 0.15],
  tronco(P, D) {
    roupa.tronco(P, D, '#7b3fa0', [[0.0, -0.05], [0.26, 0.0], [0.27, 0.2], [0.29, 0.45], [0.29, 0.62], [0.25, 0.76], [0.14, 0.84], [0.0, 0.88]], 'vestido');
    roupa.saia(P, D, '#7b3fa0', 0.6, 0.46);
  },
  extrasCabeca(P) {
    const m = liso('cabelo' + P.f.nome, '#3a2016');
    // cabelo longo: volume atrás e mechas laterais onduladas até o ombro
    naCabeca(P, m, SPH, [0, -0.25, -0.2], [0.62, 0.85, 0.42], [0, 0, 0], true);
    for (const s of [-1, 1]) {
      naCabeca(P, m, SPH, [s * 0.5, -0.45, 0.02], [0.17, 0.45, 0.2], [0, 0, s * 0.15], true);
      naCabeca(P, m, SPH, [s * 0.47, -0.78, 0.0], [0.15, 0.25, 0.18], [0, 0, -s * 0.2], true);
    }
  },
};
