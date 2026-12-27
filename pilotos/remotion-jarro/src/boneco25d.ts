// @ts-nocheck
// Boneco 2.5D: o personagem É a imagem de referência do Bruno, recortada (tools/recortar.py) e articulada.
// Peças: tronco (base), cabeça trocável por expressão, braços e pernas com pivô no ombro/quadril (tools/rig25d.py).
// Cada peça é um plano com a textura recortada; o boneco inteiro gira para a câmera (billboard no eixo y),
// então a câmera pode viajar com parallax entre planos de profundidade sem o recorte aparecer de lado.
import * as THREE from 'three';
import {staticFile} from 'remotion';

const cacheTex = {};
function tex(arq) {
  if (!cacheTex[arq]) cacheTex[arq] = new Promise((res, rej) => new THREE.TextureLoader().load(staticFile(arq), (t) => {
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
    res(t);
  }, undefined, rej));
  return cacheTex[arq];
}

export async function carregarRig25D(base = 'recorte/rig.json') {
  const rig = await (await fetch(staticFile(base))).json();
  const todas = [rig.tronco, ...Object.values(rig.cabecas), ...Object.values(rig.bracos), ...Object.values(rig.pernas)];
  await Promise.all(todas.map(async (p) => { p.tex = await tex(p.arq); }));
  return rig;
}

// sombra de contato: mancha radial macia (canvas), multiplicada no chão
let SOMBRA = null;
function texSombra() {
  if (SOMBRA) return SOMBRA;
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'); const gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(0.45, 'rgba(0,0,0,0.55)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  SOMBRA = new THREE.CanvasTexture(c); return SOMBRA;
}

export class Boneco25D {
  constructor(rig, {altura = 2.6, x = 0, z = 0} = {}) {
    this.rig = rig;
    const C = rig.corpo;
    this.k = altura / (C.pes_y - 215);                 // metros por pixel da folha do corpo (cabeça no topo em y≈215)
    this.P = (px, py) => new THREE.Vector2((px - C.centro_x) * this.k, (C.pes_y - py) * this.k);
    this.group = new THREE.Group();
    this.group.position.set(x, 0, z);
    this.corpo = new THREE.Group();                  // pivô nos pés: balanço e respiração
    this.group.add(this.corpo);
    this.pecas = {};
    // sombras de contato (no chão, fora do billboard do corpo: ficam deitadas)
    const sm = (o) => new THREE.MeshBasicMaterial({map: texSombra(), color: '#2a1408', transparent: true, opacity: o, depthWrite: false, toneMapped: false, fog: false});
    this.sombra = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), sm(0.42));
    this.sombra.rotation.x = -Math.PI / 2; this.sombra.position.y = 0.006; this.sombra.scale.set(1.15, 0.5, 1); this.sombra.renderOrder = 0;
    this.group.add(this.sombra);
    this.pes = [-1, 1].map(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), sm(0.6)); m.rotation.x = -Math.PI / 2; m.position.y = 0.008; m.scale.set(0.34, 0.16, 1); this.group.add(m); return m; });
    // peças
    this.pernaD = this.slot('pernaD', 1); this.pernaE = this.slot('pernaE', 1);
    this.bracoD = this.slot('bracoD', 2); this.bracoE = this.slot('bracoE', 2);
    this.tronco = this.slot('tronco', 3);
    this.cabecaA = this.slot('cabecaA', 6); this.cabecaB = this.slot('cabecaB', 7);
    this.setPeca(this.tronco, rig.tronco);
    this.setPeca(this.pernaD, rig.pernas.reta_e); this.setPeca(this.pernaE, rig.pernas.reta_d);
  }

  slot(nome, ordem) {
    const holder = new THREE.Group();
    const mat = new THREE.MeshBasicMaterial({transparent: true, depthWrite: false, toneMapped: false, fog: false, side: THREE.DoubleSide});
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat);
    mesh.renderOrder = ordem; mesh.position.z = ordem * 0.004;
    mesh.castShadow = true;
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, alphaTest: 0.5});
    holder.add(mesh);
    this.corpo.add(holder);
    const s = {holder, mesh, mat, peca: null, ordem};
    this.pecas[nome] = s;
    return s;
  }

  // troca a imagem do slot: plano no tamanho da peça (em metros) com o pivô na origem do holder
  setPeca(s, p, espelho = false) {
    if (s.peca === p && s.espelho === espelho) return;
    s.peca = p; s.espelho = espelho;
    const k = this.k * p.esc, w = p.w * k, h = p.h * k;
    s.mesh.scale.set(w * (espelho ? -1 : 1), h, 1);
    const ox = (p.w / 2 - p.piv[0]) * k, oy = (p.piv[1] - p.h / 2) * k;
    s.mesh.position.x = espelho ? -ox : ox; s.mesh.position.y = oy;
    s.mat.map = p.tex; s.mat.needsUpdate = true;
    s.mesh.customDepthMaterial.map = p.tex; s.mesh.customDepthMaterial.needsUpdate = true;
  }

  // pose: {respira 0..1 (fase), balanco rad, pulo m, cabeca: {exp, expB, mix 0..1, inclina rad, pop}, bracoD/E: {peca, rot rad, espelho},
  //        frente: {D: bool, E: bool} (braço na frente do tronco), camera: Vector3 (billboard)}
  setPose(P) {
    const R = this.rig, C = R.corpo;
    if (P.camera) {
      const dx = P.camera.x - this.group.position.x, dz = P.camera.z - this.group.position.z;
      this.group.rotation.y = Math.atan2(dx, dz) * (P.giraCamera ?? 1);
    }
    const br = P.respira || 0;                 // 0..1: peito sobe 0,9 % (respiração visível, sem tremer)
    this.corpo.rotation.z = P.balanco || 0;
    this.corpo.position.y = P.pulo || 0;
    // tronco: escala só em y a partir da base; cabeça e ombros sobem junto com o topo
    const base = this.P(...C.tronco_base);
    this.tronco.holder.position.set(base.x, base.y, 0);
    this.tronco.holder.scale.set(1 - 0.004 * br, 1 + 0.009 * br, 1);
    const sobe = (py) => (C.tronco_base[1] - py) * this.k * 0.009 * br;
    // pernas
    const qd = this.P(...C.quadril_d), qe = this.P(...C.quadril_e);
    this.pernaD.holder.position.set(qd.x, qd.y, 0); this.pernaE.holder.position.set(qe.x, qe.y, 0);
    // braços: D = lado esquerdo da tela (espelhado), E = lado direito da tela
    for (const [lado, s, om] of [['D', this.bracoD, C.ombro_d], ['E', this.bracoE, C.ombro_e]]) {
      const b = P['braco' + lado] || {peca: 'repouso'};
      this.setPeca(s, R.bracos[b.peca], lado === 'D' ? !b.espelho : !!b.espelho);
      const o = this.P(...om);
      s.holder.position.set(o.x, o.y + sobe(om[1]), 0);
      s.holder.rotation.z = (b.rot || 0) * (lado === 'D' ? -1 : 1);
      const frente = P.frente?.[lado];
      s.mesh.renderOrder = frente ? 5 : 2; s.mesh.position.z = (frente ? 5 : 2) * 0.004;
      s.mat.opacity = b.opacidade ?? 1;
    }
    // cabeça: troca seca no quadro (cabeças normalizadas: mesmo disco do crânio e mesmo pivô de pescoço)
    const hc = P.cabeca || {exp: 'confiante'};
    const n = this.P(...C.pescoco);
    for (const s of [this.cabecaA, this.cabecaB]) {
      s.holder.position.set(n.x, n.y + sobe(C.pescoco[1]), 0);
      s.holder.rotation.z = hc.inclina || 0;
    }
    const mix = hc.mix ?? 1;
    this.setPeca(this.cabecaA, R.cabecas[hc.exp]);
    this.setPeca(this.cabecaB, R.cabecas[hc.expB || hc.exp]);
    this.cabecaA.mat.opacity = 1; this.cabecaB.mat.opacity = hc.expB ? mix : 0;
    this.cabecaB.mesh.visible = !!hc.expB && mix > 0.001;
    // pacote 26/12: trocar expressão nunca muda tamanho nem posição -> escala da cabeça travada em 1 (sem "pop")
    this.cabecaA.holder.scale.setScalar(1); this.cabecaB.holder.scale.setScalar(1);
    // sombra de contato: segue a pose (com pulo, encolhe e clareia)
    const lev = Math.max(0, P.pulo || 0);
    this.sombra.material.opacity = 0.42 * Math.max(0.3, 1 - lev * 3);
    const pe = [this.P(C.quadril_d[0] - 18, C.pes_y), this.P(C.quadril_e[0] + 18, C.pes_y)];
    this.pes.forEach((m, i) => {
      m.position.x = pe[i].x; m.position.z = 0.02;
      m.material.opacity = 0.6 * Math.max(0.25, 1 - lev * 4);
    });
    this.sombra.position.z = 0.02;
  }
}
