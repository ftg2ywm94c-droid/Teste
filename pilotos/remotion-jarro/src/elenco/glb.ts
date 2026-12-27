// @ts-nocheck
// Elenco esculpido no Blender 5.2.6 (public/modelos/<nome>.glb) dentro do Three.js: a pose continua no kit (IK de
// braço/perna), e cabeça, rosto, cabelo, roupa, luvas e sapatos vêm do modelo. Expressão = pesos das shape keys
// (rigToKeys: mesma lógica de blender/esculpir.py preset_weights), olhar move o grupo da íris.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {staticFile} from 'remotion';
import {Personagem} from './kit';

const cache = {};
export function carregarModelo(nome) {
  const k = nome.toLowerCase();
  if (!cache[k]) cache[k] = new Promise((res, rej) => new GLTFLoader().load(staticFile('modelos/' + k + '.glb'), res, undefined, rej));
  return cache[k];
}

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export function rigToKeys(r, s) {
  const L = r.leitura || 1;
  const o = r.olho_efetivo ?? r.olho_abertura;
  const basym = r.sobrancelha_assimetria || 0;
  const alt = r.sobrancelha_altura + basym * 0.45 * s, ang = r.sobrancelha_angulo - basym * 6 * s;
  const op = r.boca_abertura, wid = r.boca_largura, cv = r.boca_curva;
  const cover = clamp((0.8 - o) / 0.75) ** 1.4;
  const happy = clamp((cv - 0.4) / 0.6) * clamp((0.2 - o) / 0.1);
  const angry = clamp(-ang / 22);
  return {
    olho_fecha: cover * (1 - happy) * (1 - 0.6 * angry),
    olho_raiva: clamp((-ang - 8) / 14) * clamp((0.6 - o) / 0.3) * (1 - happy),
    olho_feliz: happy,
    sobr_sobe: clamp(alt), sobr_desce: clamp(-alt), sobr_raiva: clamp(-ang / 22), sobr_triste: clamp(ang / 20),
    boca_abre: clamp((op - 0.04) / 0.96), boca_larga: clamp((wid - 0.5) / 0.5), boca_estreita: clamp((0.5 - wid) / 0.5),
    boca_sorri: clamp((cv - 0.12) / 0.88), boca_triste: clamp((0.12 - cv) / 1.12),
    boca_assim: clamp(r.boca_assimetria || 0), boca_ondula: clamp(r.boca_ondulada || 0),
    rel_bochecha: clamp(cv) * clamp(op * 2 + 0.3) * 0.9 + clamp((r.bochecha || 0) - 0.5) * 0.4,
    rel_franze: clamp((-ang - 12) / 10), rel_testa: clamp(alt) * 0.8,
  };
}

export class PersonagemGLB extends Personagem {
  constructor(ficha, gltf) {
    super({...ficha, cabelo: null, extrasCabeca: null, tronco: null});
    const src = gltf.scene.clone(true);
    // materiais: um material por mesh (morph + cor) e sombras
    src.traverse((o) => {
      if (o.isMesh) {
        o.castShadow = o.receiveShadow = true;
        o.material = o.material.clone();
        o.material.envMapIntensity = 0.9;
        // peças da boca coladas na pele: sempre por cima dela (viés de profundidade), em camadas
        const camada = {boca: 1, lingua: 2, dentes: 3, labioS: 4, labioI: 4}[o.name];
        if (camada) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = -2 * camada; o.material.polygonOffsetUnits = -8 * camada; o.renderOrder = camada; }
      }
    });
    const find = (n) => src.getObjectByName(n);
    // cabeça: remove a cabeça procedural e põe a esculpida (unidades do rosto, largura já embutida)
    this.head.clear();
    this.head.scale.setScalar(this.dims.headS);
    const cab = find('cabeca');
    for (const c of [...cab.children]) this.head.add(c);
    // tronco esculpido no quadril
    const q = find('quadril');
    for (const c of [...q.children]) { c.scale.multiplyScalar(this.k); c.position.multiplyScalar(this.k); this.hips.add(c); }
    // malhas com shape keys do rosto, por lado
    this.faceMeshes = [];
    this.head.traverse((o) => { if (o.isMesh && o.morphTargetDictionary) this.faceMeshes.push(o); });
    this.iris = {D: this.head.getObjectByName('iris_D'), E: this.head.getObjectByName('iris_E')};
    this.pup = {D: this.head.getObjectByName('pupila_D'), E: this.head.getObjectByName('pupila_E')};
    // luvas e sapatos esculpidos no lugar das esferas
    const mao = find('mao_D'), sap = find('sapato_D');
    for (const side of [-1, 1]) {
      const L = this.limbs[side];
      for (const key of ['hand', 'thumb', 'f1', 'f2', 'f3', 'shoe']) if (L[key]) for (const m of L[key]) if (m) m.visible = false;
      const h = mao.clone(); h.material = mao.material.clone(); h.matrixAutoUpdate = false; h.castShadow = true;
      const sh = sap.clone(); sh.matrixAutoUpdate = false; sh.castShadow = true;
      this.group.add(h); this.group.add(sh);
      L.glbHand = h; L.glbShoe = sh;
    }
    this.glbTronco = q;
  }

  setPose(P, rig) {
    super.setPose(P, rig);
    const k = this.k, R = new THREE.Matrix4(), S = new THREE.Vector3();
    for (const side of [-1, 1]) {
      const L = this.limbs[side];
      // mão: o kit deixou a matriz da esfera em L.hand[0]; usa só posição/rotação dela
      const pos = new THREE.Vector3(), quat = new THREE.Quaternion(), sc = new THREE.Vector3();
      L.hand[0].matrix.decompose(pos, quat, sc);
      // eixo +y da luva = antebraço; recua o pulso
      const fd = new THREE.Vector3(0, 1, 0).applyQuaternion(quat);
      const wrist = pos.clone().sub(fd.multiplyScalar(0.05 * k));
      const twist = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), side < 0 ? -Math.PI / 2 : Math.PI / 2);
      const qq = quat.clone().multiply(twist);
      L.glbHand.matrix.compose(wrist, qq, S.set(side < 0 ? -1.15 * k : 1.15 * k, 1.15 * k, 1.15 * k));
      const fist = (side < 0 ? P.punhoD : P.punhoE) ?? 0;
      if (L.glbHand.morphTargetInfluences) L.glbHand.morphTargetInfluences[0] = fist;
      L.shoe[0].matrix.decompose(pos, quat, sc);
      L.glbShoe.matrix.compose(new THREE.Vector3(pos.x, 0, pos.z), quat, S.set(k, k, k));
      L.glbHand.matrixWorldNeedsUpdate = true; L.glbShoe.matrixWorldNeedsUpdate = true;
    }
  }

  applyFace(rig) {
    if (!this.faceMeshes) return;
    for (const m of this.faceMeshes) {
      const side = m.name.endsWith('_D') ? -1 : 1;
      const w = rigToKeys(rig, side);
      const d = m.morphTargetDictionary, inf = m.morphTargetInfluences;
      // preset (ou mistura de presets) da biblioteca: usa a forma esculpida de cada um (expr_<nome>),
      // que guarda o desenho exato da folha; o relevo da cabeça (rel_*) continua vindo dos parâmetros
      const mixP = rig.__mix || (rig.__preset ? [[rig.__preset, 1]] : null);
      if (mixP && d['expr_' + mixP[0][0]] !== undefined) {
        for (const key in d) inf[d[key]] = key.startsWith('rel_') ? (w[key] ?? 0) : 0;
        for (const [n, k] of mixP) if (d['expr_' + n] !== undefined) inf[d['expr_' + n]] += k;
      } else for (const key in d) inf[d[key]] = w[key] ?? 0;
    }
    for (const [lado, s] of [['D', -1], ['E', 1]]) {
      const g = this.iris[lado];
      if (g) g.position.set((rig.olhar_x || 0) * 0.045, (rig.olhar_y || 0) * 0.04, 0);
      const p = this.pup[lado];
      if (p) p.scale.setScalar(0.75 + 0.5 * (rig.pupila_tamanho ?? 0.5));
    }
  }
}
