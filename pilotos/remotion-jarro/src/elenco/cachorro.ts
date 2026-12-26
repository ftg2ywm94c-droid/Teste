// @ts-nocheck
// Cachorro caramelo sentado: corpo, peito claro, cabeça, focinho, orelhas caídas que levantam (orelha 0..1),
// mandíbula que abre no latido (boca 0..1), olhos grandes com íris e brilho, rabo que abana.
import * as THREE from 'three';
import {INK, toonMat} from '../toon';
import {SPH, CYL} from './kit';

const C = '#c98a3e', CLARO = '#f1d9b0', ESC = '#9a5f26';
const mat = (k, c, kind = 1, rim = true) => toonMat('dog' + k + c, {tint: c, kind, rim});

export default {nome: 'Cachorro'};

export class Cachorro {
  constructor(escala = 1) {
    this.group = new THREE.Group();
    this.root = new THREE.Group();
    this.group.add(this.root);
    this.root.scale.setScalar(escala);
    const add = (parent, geo, m, pos, esc, eul = [0, 0, 0], ink = true) => {
      const me = new THREE.Mesh(geo, m);
      me.position.set(...pos); me.scale.set(...esc); me.rotation.set(...eul);
      me.castShadow = me.receiveShadow = true;
      parent.add(me);
      if (ink) {
        const s = new THREE.Mesh(geo, INK);
        s.position.copy(me.position); s.scale.copy(me.scale); s.rotation.copy(me.rotation);
        parent.add(s);
      }
      return me;
    };
    const R = this.root;
    // corpo sentado (inclinado para trás), coxas, peito
    add(R, SPH, mat('c', C), [0, 0.42, -0.12], [0.3, 0.4, 0.36], [-0.35, 0, 0]);
    for (const s of [-1, 1]) {
      add(R, SPH, mat('c', C), [s * 0.2, 0.2, -0.12], [0.14, 0.2, 0.28], [0, 0, 0]);
      add(R, SPH, mat('p', ESC, 2), [s * 0.2, 0.05, 0.1], [0.09, 0.05, 0.13], [0, 0, 0]);     // pata traseira
      add(R, CYL, mat('c', C), [s * 0.11, 0.3, 0.14], [0.06, 0.5, 0.06], [0.08, 0, 0], false); // pata dianteira
      add(R, SPH, mat('p', ESC, 2), [s * 0.11, 0.05, 0.2], [0.075, 0.05, 0.1], [0, 0, 0]);
    }
    add(R, SPH, mat('peito', CLARO), [0, 0.55, 0.12], [0.2, 0.28, 0.14], [-0.2, 0, 0], false);
    // rabo
    this.tail = new THREE.Group();
    this.tail.position.set(0, 0.12, -0.42);
    R.add(this.tail);
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0, 0), new THREE.Vector3(0.05, 0.05, -0.18), new THREE.Vector3(0.12, 0.2, -0.28)]);
    add(this.tail, new THREE.TubeGeometry(curve, 24, 0.05, 10, false), mat('c', C), [0, 0, 0], [1, 1, 1]);
    // cabeça
    this.head = new THREE.Group();
    this.head.position.set(0, 0.82, 0.08);
    R.add(this.head);
    const Hd = this.head;
    add(Hd, SPH, mat('c', C), [0, 0.08, 0], [0.24, 0.22, 0.22]);
    add(Hd, SPH, mat('foc', CLARO), [0, -0.0, 0.18], [0.13, 0.09, 0.13]);
    add(Hd, SPH, mat('nariz', '#1b1416', 2, false), [0, 0.05, 0.31], [0.045, 0.035, 0.03], [0, 0, 0], false);
    this.jaw = new THREE.Group();
    this.jaw.position.set(0, -0.04, 0.12);
    Hd.add(this.jaw);
    add(this.jaw, SPH, mat('foc', CLARO), [0, -0.03, 0.08], [0.1, 0.045, 0.1]);
    this.tongue = add(this.jaw, SPH, mat('lingua', '#f07484', 2, false), [0, -0.01, 0.12], [0.05, 0.02, 0.07], [0, 0, 0], false);
    this.mouthIn = add(Hd, SPH, mat('boca', '#5a1218', 2, false), [0, -0.05, 0.2], [0.075, 0.03, 0.06], [0, 0, 0], false);
    // olhos
    this.eyes = [];
    for (const s of [-1, 1]) {
      const e = new THREE.Group();
      e.position.set(s * 0.1, 0.13, 0.17);
      Hd.add(e);
      add(e, SPH, mat('olho', '#fffaf4', 2, false), [0, 0, 0], [0.06, 0.07, 0.04]);
      const iris = add(e, SPH, mat('iris', '#5a3214', 2, false), [0, 0, 0.03], [0.036, 0.042, 0.015], [0, 0, 0], false);
      add(e, SPH, mat('pupila', '#0d0a0c', 2, false), [0, 0, 0.04], [0.02, 0.024, 0.01], [0, 0, 0], false);
      add(e, SPH, mat('brilho', '#ffffff', 2, false), [0.012, 0.016, 0.047], [0.009, 0.009, 0.005], [0, 0, 0], false);
      this.eyes.push(e);
      add(Hd, SPH, mat('sobr', ESC), [s * 0.1, 0.22, 0.17], [0.05, 0.016, 0.02], [0, 0, -s * 0.15], false);
    }
    // orelhas (pivô no topo da cabeça)
    this.ears = [];
    for (const s of [-1, 1]) {
      const p = new THREE.Group();
      p.position.set(s * 0.17, 0.24, -0.02);
      Hd.add(p);
      add(p, SPH, mat('orelha', ESC), [s * 0.05, -0.12, 0], [0.07, 0.15, 0.04], [0, 0, s * 0.25]);
      this.ears.push([p, s]);
    }
  }
  // pose: {x, z, giro, orelha 0..1, boca 0..1, cabecaGiro, cabecaInclina, cauda (fase), olhar [x,y]}
  setPose(P) {
    this.root.position.set(P.x, 0, P.z);
    this.root.rotation.y = P.giro || 0;
    this.head.rotation.set(-(P.cabecaFrente || 0) - 0.25 * (P.boca || 0), P.cabecaGiro || 0, P.cabecaInclina || 0, 'YXZ');
    for (const [p, s] of this.ears) p.rotation.set(-0.2 * (P.orelha || 0), 0, s * (0.15 + 1.6 * (P.orelha || 0)));
    this.jaw.rotation.x = 0.55 * (P.boca || 0);
    this.mouthIn.scale.y = 0.03 + 0.05 * (P.boca || 0);
    this.tail.rotation.set(0, 0.6 * Math.sin(P.cauda || 0), 0);
    for (const e of this.eyes) {
      e.children.forEach((c, i) => { if (i >= 1) { c.position.x = (P.olhar?.[0] || 0) * 0.02 + (i === 3 ? 0.012 : 0); } });
    }
    this.group.updateMatrixWorld(true);
  }
}
