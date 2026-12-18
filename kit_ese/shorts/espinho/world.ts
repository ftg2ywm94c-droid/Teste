// Espinho · O MUNDO: todos os cenários e objetos modelados no Blender (blender/cenario.py → public/models/cena_*.glb),
// luz do dia do kit (lights.ts). Cada lugar é um GLB; os carros são GLBs separados que o three.js põe na rua.
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { applySiteLight } from "../../kit/character/paint";
import { mountDay, DAY } from "./lights";
import { RED_CAR, GREEN_CAR, redCarZ, type Shot } from "./layout";

const MODELS = ["cena_cidade", "cena_" + RED_CAR.model, "cena_" + GREEN_CAR.model] as const;

export const mountWorld = (scene: THREE.Scene, gl: THREE.WebGLRenderer) => {
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.0;
  const L = mountDay(scene, gl, [0.75, 0.55, 0.4]), root = new THREE.Group(); scene.add(root);
  const M: Record<string, THREE.Object3D> = {};
  const lamps = { green: [] as THREE.MeshStandardMaterial[], amber: [] as THREE.MeshStandardMaterial[] };
  let fitFor = "";
  return { root, L,
    load: async () => {
      await L.load(staticFile("sky/kloppenheim_06_puresky_2k.hdr"));
      const loader = new GLTFLoader();
      await Promise.all(MODELS.map(async (n) => {
        const g = (await loader.loadAsync(staticFile(`models/${n}.glb`))).scene;
        g.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; m.receiveShadow = true; m.castShadow = m.name !== "asfalto";
          const mt = m.material as THREE.MeshStandardMaterial; if (mt.map) mt.map.anisotropy = 8;
          // placas pintadas: tinta fosca, sem o reflexo do céu que lavava o vermelho para rosa
          if (mt.name === "pare" || mt.name === "porfavor") { mt.roughness = 1; mt.metalness = 0; mt.envMapIntensity = 0.35; }
          if (mt.name === "luz_verde") lamps.green.push(mt);
          if (mt.name.startsWith("lente_") && mt.name.includes("5a4010")) lamps.amber.push(mt); });
        M[n] = g; g.visible = false; root.add(g); }));
    },
    /** monta o lugar do plano no quadro F: o que aparece, onde ficam os carros, o que se mexe */
    update: (shot: Shot, F: number, cam: THREE.PerspectiveCamera) => {
      Object.values(M).forEach((o) => { o.visible = false; });
      if (shot.place === "cidade") {
        M.cena_cidade.visible = true;
        const red = M["cena_" + RED_CAR.model], grn = M["cena_" + GREEN_CAR.model];
        red.visible = true; red.position.set(RED_CAR.x, 0, redCarZ(F));
        grn.visible = true; grn.position.set(GREEN_CAR.x, 0, GREEN_CAR.z);
        const amber = F >= 290;
        lamps.green.forEach((m) => { m.emissiveIntensity = amber ? 0 : 6; m.color.set(amber ? "#103018" : "#40ff80"); });
        lamps.amber.forEach((m) => { m.emissive.set(amber ? "#ffb020" : "#000000"); m.emissiveIntensity = amber ? 5 : 0; m.color.set(amber ? "#ffc040" : "#5a4010"); });
      }
      L.sky.uniforms.uT.value = F * 0.004;
      // sombra ajustada UMA vez por plano (câmera do meio do plano): reajustar a cada quadro faz a sombra cintilar
      if (fitFor !== shot.id) { const c = shot.cam((shot.f0 + shot.f1) / 2), fc = cam.clone(); fc.position.set(...c.pos); fc.lookAt(new THREE.Vector3(...c.target)); fc.fov = c.fov;
        fc.updateProjectionMatrix(); fc.updateMatrixWorld(); L.light.fit(fc, 30, 14); fitFor = shot.id; }
      scene.userData.camera = cam;
    },
    siteLight: (g: THREE.Object3D) => applySiteLight(g, { color: DAY.character.color, ambient: DAY.character.ambient, lamps: [] }) };
};
