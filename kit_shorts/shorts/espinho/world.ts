// Espinho · O MUNDO: cenário e objetos modelados no Blender (blender/cenario.py → public/models/cena_<quadro>.glb),
// luz do dia do kit e grupo dos personagens (escala D_SCALE, apoiado na calçada).
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { applySiteLight } from "../../kit/character/paint";
import { mountDay, DAY } from "./lights";
import { SHOTS, D_SCALE, CURB_H, FRAMES, camAt, type ShotId } from "./layout";

export const mountWorld = (scene: THREE.Scene, gl: THREE.WebGLRenderer, id: ShotId) => {
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.0;
  const L = mountDay(scene, gl, SHOTS[id].sun), root = new THREE.Group(); scene.add(root);
  const chars = new THREE.Group(); chars.scale.setScalar(D_SCALE); chars.position.y = CURB_H; scene.add(chars);
  // luz rebatida do asfalto embaixo do carro da frente: a sombra fica azul-lilás, nunca preta (look_and_light: preto ≤ 3 %)
  const car = SHOTS[id].car, bounce = new THREE.PointLight("#b9a6d8", 12, 3, 1.5); bounce.position.set(car.x + 0.45, 0.2, car.z); scene.add(bounce);
  let fitCam: THREE.PerspectiveCamera | null = null;
  const passer = new THREE.Group(), lamps = { green: [] as THREE.MeshStandardMaterial[], amber: [] as THREE.MeshStandardMaterial[] };
  return { root, chars, L,
    load: async () => {
      await L.load(staticFile("sky/kloppenheim_06_puresky_2k.hdr"));
      const g = await new GLTFLoader().loadAsync(staticFile(`models/cena_${id}.glb`));
      g.scene.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return;
        m.receiveShadow = true; m.castShadow = m.name !== "asfalto";
        const mt = m.material as THREE.MeshStandardMaterial; if (mt.map) mt.map.anisotropy = 8; });
      root.add(g.scene);
      g.scene.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; const n = (m.material as THREE.Material).name;
        if (n === "luz_verde") lamps.green.push(m.material as THREE.MeshStandardMaterial);
        if (n.startsWith("lente_") && n.includes("5a4010")) lamps.amber.push(m.material as THREE.MeshStandardMaterial); });
      // carro que passa ao fundo (mesmo construtor de carro do Blender, exportado sozinho)
      const f = await new GLTFLoader().loadAsync(staticFile("models/cena_fundo.glb"));
      f.scene.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
      passer.add(f.scene); root.add(passer);
    },
    /** o que se mexe no mundo (kit: ≥ 3 coisas vivas no externo): carro passando, nuvens andando, semáforo trocando */
    update: (cam: THREE.PerspectiveCamera, F = 0) => {
      passer.position.set(0.7, 0, -13 - F * 0.26);
      L.sky.uniforms.uT.value = F * 0.004;
      const amber = F >= 52;
      lamps.green.forEach((m) => { m.emissiveIntensity = amber ? 0 : 6; m.color.set(amber ? "#103018" : "#40ff80"); });
      lamps.amber.forEach((m) => { m.emissive.set(amber ? "#ffb020" : "#000000"); m.emissiveIntensity = amber ? 5 : 0; m.color.set(amber ? "#ffc040" : "#5a4010"); });
      // mapa de sombra ajustado UMA vez (câmera do meio do plano): reajustar a cada quadro fazia a sombra e as janelas cintilarem
      if (!fitCam) { const c = camAt(SHOTS[id], (FRAMES - 1) / 2); fitCam = cam.clone(); fitCam.position.set(...c.pos); fitCam.lookAt(new THREE.Vector3(...c.target)); fitCam.updateProjectionMatrix(); fitCam.updateMatrixWorld(); }
      L.light.fit(fitCam, 30, 14); scene.userData.camera = cam; },
    siteLight: (g: THREE.Object3D) => applySiteLight(g, { color: DAY.character.color, ambient: DAY.character.ambient, lamps: [] }) };
};
