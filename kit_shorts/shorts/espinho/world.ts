// Espinho · O MUNDO: cenário e objetos modelados no Blender (blender/cenario.py → public/models/cena_<quadro>.glb),
// luz do dia do kit e grupo dos personagens (escala D_SCALE, apoiado na calçada).
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { applySiteLight } from "../../kit/character/paint";
import { mountDay, DAY } from "./lights";
import { SHOTS, D_SCALE, CURB_H, type ShotId } from "./layout";

export const mountWorld = (scene: THREE.Scene, gl: THREE.WebGLRenderer, id: ShotId) => {
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.0;
  const L = mountDay(scene, gl, SHOTS[id].sun), root = new THREE.Group(); scene.add(root);
  const chars = new THREE.Group(); chars.scale.setScalar(D_SCALE); chars.position.y = CURB_H; scene.add(chars);
  return { root, chars, L,
    load: async () => {
      await L.load(staticFile("sky/kloppenheim_06_puresky_2k.hdr"));
      const g = await new GLTFLoader().loadAsync(staticFile(`models/cena_${id}.glb`));
      g.scene.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return;
        m.receiveShadow = true; m.castShadow = m.name !== "asfalto";
        const mt = m.material as THREE.MeshStandardMaterial; if (mt.map) mt.map.anisotropy = 8; });
      root.add(g.scene);
    },
    update: (cam: THREE.PerspectiveCamera) => { L.light.fit(cam, 30, 14); scene.userData.camera = cam; },
    siteLight: (g: THREE.Object3D) => applySiteLight(g, { color: DAY.character.color, ambient: DAY.character.ambient, lamps: [] }) };
};
