// Espinho · O MUNDO: cidade + carros + luz do dia + grupo dos personagens (escala D_SCALE, apoiado na calçada).
import * as THREE from "three";
import { staticFile } from "remotion";
import { texturesReady, texBase } from "../../kit/materials";
import { applySiteLight } from "../../kit/character/paint";
import { buildCity } from "./city";
import { buildCar } from "./car";
import { mountDay, DAY } from "./lights";
import { SHOTS, D_SCALE, CURB_H, type ShotId } from "./layout";

export const mountWorld = (scene: THREE.Scene, gl: THREE.WebGLRenderer, id: ShotId) => {
  texBase(staticFile("tex/"));
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.0;
  const s = SHOTS[id], L = mountDay(scene, gl, SHOTS[id].sun), root = new THREE.Group();
  root.add(buildCity(s));
  const car = buildCar({ color: s.car.color }); car.position.set(s.car.x, 0, s.car.z); root.add(car);
  const car2 = buildCar({ color: s.car2.color }); car2.position.set(s.car2.x, 0, s.car2.z); if (id === "q08") car2.rotation.y = Math.PI / 2; root.add(car2);
  if (s.taxi) { const t = buildCar({ color: "#f3c814", taxi: true }); t.position.set(s.taxi.x, 0, s.taxi.z); t.rotation.y = -Math.PI / 2 + 0.25; root.add(t); }
  if (id === "q11") { const w = buildCar({ color: "#eceae6" }); w.position.set(-12, 0, -1.6); w.rotation.y = Math.PI / 2; root.add(w); }
  root.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.receiveShadow = true; m.castShadow = true; } });
  scene.add(root);
  const chars = new THREE.Group(); chars.scale.setScalar(D_SCALE); chars.position.y = CURB_H; scene.add(chars);
  return { root, chars, L,
    load: async () => { await L.load(staticFile("sky/kloppenheim_06_puresky_2k.hdr")); await texturesReady(); },
    update: (cam: THREE.PerspectiveCamera) => { L.light.fit(cam, 30, 14); scene.userData.camera = cam; },
    siteLight: (g: THREE.Object3D) => applySiteLight(g, { color: DAY.character.color, ambient: DAY.character.ambient, lamps: [] }) };
};
