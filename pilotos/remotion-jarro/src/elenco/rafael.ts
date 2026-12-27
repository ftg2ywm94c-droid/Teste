// @ts-nocheck
// Rafael: protagonista. Corpo de feijão branco, laço vermelho, cabelo castanho com franja de lado, braço/perna de palito.
import * as THREE from 'three';
import {roupa, liso, naCabeca, SPH} from './kit';
export default {
  nome: 'Rafael', altura: 2.8, pele: '#f8efe6', bochecha: '#ff9a92',
  cabelo: {cor: '#6a3c22', frente: 0.5, lado: -0.05, tras: -0.45, volume: 0.17, topo: 0.04, franja: 0.26, risca: 1}, topoCorpo: 0.98,
  braco: {cor: '#191216'}, perna: {cor: '#191216'}, membroR: 0.042, pernaR: 0.05, ombro: 0.47, bracoL: 0.5, mao: '#191216', sapato: '#191216', sapatoTam: [0.12, 0.08, 0.17],
  tronco(P, D) {
    roupa.feijao(P, D, '#f4efe7');
    // laço vermelho
    roupa.bolaRot(P.hips, P, '#d8202a', [-0.075, 0.8, 0.3], [0.075, 0.05, 0.035], [0, 0, 0.25], 'laco', true);
    roupa.bolaRot(P.hips, P, '#d8202a', [0.075, 0.8, 0.3], [0.075, 0.05, 0.035], [0, 0, -0.25], 'laco', true);
    roupa.bola(P.hips, P, '#b5141d', [0, 0.8, 0.325], [0.03, 0.032, 0.025], 'no', true);
  },
};
