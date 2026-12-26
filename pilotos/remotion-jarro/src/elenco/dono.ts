// @ts-nocheck
// Dono / irmão: camisa clara, avental marrom com alças, calça marrom escura, cabelo castanho bagunçado.
import {roupa} from './kit';
export default {
  nome: 'Dono', altura: 2.8, pele: '#f6e8da', bochecha: '#f89a8c',
  cabelo: {cor: '#5a321a', frente: 0.33, lado: 0.08, tras: -0.3, volume: 0.13, topo: 0.06, franja: 0.05, risca: -1, espeto: 0.06},
  braco: {manga: '#efe9df', r: 0.078}, perna: {calca: '#4a3022', r: 0.086}, mao: '#191216', sapato: '#2a1c16',
  tronco(P, D) {
    roupa.tronco(P, D, '#efe9df');
    roupa.frente(P, '#7a4a2a', 1.7, 0.95, 0.15, 0.335, 'avental', true);
    roupa.tubo(P.hips, P, '#6a3f22', [[-0.12, 0.62, 0.32], [-0.14, 0.82, 0.2], [-0.12, 0.9, 0.0]], 0.022, 'alca');
    roupa.tubo(P.hips, P, '#6a3f22', [[0.12, 0.62, 0.32], [0.14, 0.82, 0.2], [0.12, 0.9, 0.0]], 0.022, 'alca');
  },
};
