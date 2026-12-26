// @ts-nocheck
// Rival: túnica magenta com faixa dourada transpassada, calça preta, cabelo preto penteado com topete.
import {roupa} from './kit';
export default {
  nome: 'Rival', altura: 2.8, pele: '#f6e8da', bochecha: '#f59a8e', sobrancelha: '#15101a',
  cabelo: {cor: '#1b1620', frente: 0.33, lado: 0.1, tras: -0.3, volume: 0.14, topo: 0.12, franja: 0.06, risca: -1, espeto: 0.12},
  braco: {manga: '#9c1b5c', r: 0.075}, perna: {calca: '#1c1820', r: 0.085}, mao: '#191216', sapato: '#15111a',
  tronco(P, D) {
    roupa.tronco(P, D, '#9c1b5c', [[0.0, -0.32], [0.34, -0.3], [0.33, -0.1], [0.31, 0.1], [0.32, 0.4], [0.31, 0.62], [0.27, 0.78], [0.16, 0.86], [0.0, 0.9]]);
    // gola transpassada
    roupa.tubo(P.hips, P, '#7d1248', [[-0.17, 0.82, 0.18], [-0.02, 0.6, 0.31], [0.14, 0.32, 0.31]], 0.022, 'gola', true);
    // faixa dourada: ombro direito → quadril esquerdo, e cinto com nó e pontas
    roupa.tubo(P.hips, P, '#e0a52c', [[-0.24, 0.78, 0.12], [-0.08, 0.55, 0.33], [0.12, 0.25, 0.33], [0.3, 0.05, 0.12]], 0.045, 'faixa', true);
    roupa.tubo(P.hips, P, '#d49a26', [[0.33, 0.04, 0.0], [0.2, 0.05, 0.27], [0, 0.04, 0.33], [-0.2, 0.05, 0.27], [-0.33, 0.04, 0.0], [-0.2, 0.04, -0.27], [0, 0.05, -0.33], [0.2, 0.04, -0.27], [0.33, 0.04, 0.0]], 0.035, 'cinto', true);
    roupa.bola(P.hips, P, '#e0a52c', [0.2, 0.04, 0.29], [0.06, 0.05, 0.04], 'no', true);
    roupa.tubo(P.hips, P, '#e0a52c', [[0.2, 0.02, 0.3], [0.23, -0.12, 0.33], [0.22, -0.3, 0.33]], 0.028, 'ponta', true);
  },
};
