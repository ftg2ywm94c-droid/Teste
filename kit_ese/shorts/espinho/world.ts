// Espinho · O MUNDO: todos os cenários e objetos modelados no Blender (blender/cenario.py → public/models/cena_*.glb),
// luz do kit (lights.ts). Cada lugar é um GLB; carros e objetos são GLBs separados que o three.js põe no lugar de cada plano.
// O que muda com a história (placar, teia, espinho no volante, airbag, celular, sinal) muda pelo NOME do material do Blender.
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { applySiteLight } from "../../kit/character/paint";
import { mountDay, DAY, NIGHT } from "./lights";
import { SHOTS, SEDAN, stateAt, type Shot } from "./layout";

const CARS = [...new Set(SHOTS.flatMap((s) => s.cars.map((c) => c.model)))];
const PROPS = [...new Set(SHOTS.flatMap((s) => (s.props ?? []).map((p) => p.model)))];
const MODELS = ["cidade", "lojas", "rodovia", ...CARS, ...PROPS];
const TEX = ["placar_0", "placar_1", "placar_15", "placar_30", "celular_0", "celular_1", "celular_2"];

/** estrela amarela de batida (desenho chapado de 8 pontas) */
const starGeo = (() => { const s = new THREE.Shape(), n = 8; for (let i = 0; i <= 2 * n; i++) { const a = (i / (2 * n)) * Math.PI * 2, r = i % 2 ? 0.42 : 1;
  const p = [Math.sin(a) * r, Math.cos(a) * r]; if (i === 0) s.moveTo(p[0], p[1]); else s.lineTo(p[0], p[1]); } return new THREE.ShapeGeometry(s); })();

export const mountWorld = (scene: THREE.Scene, gl: THREE.WebGLRenderer) => {
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.0;
  const L = mountDay(scene, gl, [0.75, 0.55, 0.4]), root = new THREE.Group(); scene.add(root);
  const M: Record<string, THREE.Object3D> = {}, T: Record<string, THREE.Texture> = {};
  /** malhas por nome de material, por modelo */
  const byMat: Record<string, Record<string, THREE.Mesh[]>> = {};
  const emissive: { m: THREE.MeshStandardMaterial; k: number }[] = [];
  const office = new THREE.PointLight("#fff1dc", 0, 14, 1.4); office.position.set(28.8, 6.8, -31.5); scene.add(office);
  // luz de teto do carro (a cena da ideia, à noite): a fonte se vê, a luzinha do forro acesa sobre o chefe
  const dome = new THREE.PointLight("#ffe2b8", 0, 3.5, 1.6); scene.add(dome);
  const nightLamps = [new THREE.PointLight("#ffc98a", 0, 18, 1.2), new THREE.PointLight("#ffc98a", 0, 18, 1.2)]; nightLamps.forEach((l) => scene.add(l));
  // efeitos: estrela de batida (sempre de frente para a câmera) e fumaça cinza que sobe e some
  const star = new THREE.Mesh(starGeo, new THREE.MeshBasicMaterial({ color: "#ffd21e", toneMapped: false, side: THREE.DoubleSide, transparent: true }));
  const starInk = new THREE.Mesh(starGeo, new THREE.MeshBasicMaterial({ color: "#2a1a10", side: THREE.DoubleSide, transparent: true }));
  const smoke = Array.from({ length: 6 }, () => new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), new THREE.MeshStandardMaterial({ color: "#d9dbe2", roughness: 1, transparent: true })));
  [star, starInk, ...smoke].forEach((o) => { o.visible = false; scene.add(o); });
  let fitFor = "", night: boolean | null = null;
  const setNight = (on: boolean) => { if (night === on) return; night = on;
    const P = on ? NIGHT : DAY;
    L.light.sun.color.set(P.warm); L.light.sun.intensity = P.strength; L.light.sky.color.set(P.skyCol); L.light.sky.groundColor.set(P.groundCol); L.light.sky.intensity = P.fill;
    (L.sky.uniforms.uA.value as THREE.Color).set(P.sky.top); (L.sky.uniforms.uH.value as THREE.Color).set(P.sky.hor);
    (scene.fog as THREE.Fog).color.set(P.fogColor); scene.environmentIntensity = on ? 0.07 : DAY.env; gl.toneMappingExposure = on ? 0.9 : 1.0;
    emissive.forEach(({ m, k }) => { m.emissiveIntensity = on ? k * 2.6 : k; });
    nightLamps.forEach((l) => { l.intensity = on ? 7 : 0; }); };
  return { root, L, M,
    load: async () => {
      await L.load(staticFile("sky/kloppenheim_06_puresky_2k.hdr"));
      const loader = new GLTFLoader(), tl = new THREE.TextureLoader();
      await Promise.all(TEX.map(async (n) => { const t = await tl.loadAsync(staticFile(`tex/espinho/${n}.png`)); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; T[n] = t; }));
      await Promise.all(MODELS.map(async (n) => {
        const g = (await loader.loadAsync(staticFile(`models/cena_${n}.glb`))).scene, bm: Record<string, THREE.Mesh[]> = (byMat[n] = {});
        g.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; m.receiveShadow = true; m.castShadow = m.name !== "asfalto";
          const mt = m.material as THREE.MeshStandardMaterial; if (mt.map) mt.map.anisotropy = 8;
          (bm[mt.name] ??= []).push(m);
          // placas pintadas: tinta fosca, sem o reflexo do céu que lavava o vermelho para rosa
          // espinho de aço: brilha mesmo de noite (pouco metal, um pouco de luz própria fria)
          if (mt.name === "espinho") { mt.metalness = 0.55; mt.roughness = 0.22; mt.emissive = new THREE.Color("#8a96b0"); mt.emissiveIntensity = 0.35; }
          if (mt.name === "pare" || mt.name === "porfavor") { mt.roughness = 1; mt.metalness = 0; mt.envMapIntensity = 0.35; }
          if (mt.emissiveIntensity > 0 && mt.emissive && (mt.emissive.r + mt.emissive.g + mt.emissive.b) > 0 && !emissive.some((e) => e.m === mt)) emissive.push({ m: mt, k: mt.emissiveIntensity }); });
        // airbag: escala em torno do próprio centro
        (bm.airbag ?? []).forEach((a) => { a.geometry.computeBoundingBox(); a.userData.c = a.geometry.boundingBox!.getCenter(new THREE.Vector3()); a.userData.p0 = a.position.clone(); });
        M[n] = g; g.visible = false; root.add(g); }));
    },
    /** monta o lugar do plano no quadro F: o que aparece, onde ficam os carros e objetos, o estado da história, a luz, os efeitos */
    update: (shot: Shot, F: number, cam: THREE.PerspectiveCamera) => {
      Object.values(M).forEach((o) => { o.visible = false; });
      const st = stateAt(F, shot);
      if (shot.place === "cidade") { M.cidade.visible = true; if (shot.lojas) M.lojas.visible = true; } else M.rodovia.visible = true;
      for (const c of shot.cars) { const o = M[c.model], p = c.at(F); o.visible = true; o.position.set(p.x, p.y, p.z); o.rotation.set(0, p.yaw, 0); }
      for (const c of shot.props ?? []) { const o = M[c.model], p = c.at(F); o.visible = p.y > -10; o.position.set(p.x, p.y, p.z); o.rotation.set(0, p.yaw, 0); }
      // placar, teia e ninho
      const city = byMat.cidade;
      (city.placar_numero ?? []).forEach((m) => { const mt = m.material as THREE.MeshStandardMaterial, t = T["placar_" + st.placar]; if (mt.map !== t) { mt.map = t; mt.emissiveMap = t; mt.needsUpdate = true; } });
      ["teia", "ninho", "ninho_ovo"].forEach((k) => (city[k] ?? []).forEach((m) => { m.visible = !!st.teia; }));
      // semáforo: verde → amarelo (s04) → vermelho (prova, s20)
      const sem = st.semaforo === "vermelho" ? "r" : shot.id === "s04" && F >= 290 ? "a" : shot.id === "s05" || shot.id === "s06" ? "a" : "g";
      (city.luz_verde ?? []).forEach((m) => { const mt = m.material as THREE.MeshStandardMaterial; mt.emissiveIntensity = sem === "g" ? 6 : 0; mt.color.set(sem === "g" ? "#40ff80" : "#103018"); });
      Object.keys(city).filter((k) => k.startsWith("lente_")).forEach((k) => { const red = k.includes("5a1010"), amb = k.includes("5a4010"), on = (red && sem === "r") || (amb && sem === "a");
        city[k].forEach((m) => { const mt = m.material as THREE.MeshStandardMaterial; mt.emissive.set(on ? (red ? "#ff2a1a" : "#ffb020") : "#000000"); mt.emissiveIntensity = on ? 5 : 0;
          mt.color.set(on ? (red ? "#ff5040" : "#ffc040") : red ? "#5a1010" : "#5a4010"); }); });
      // interior do carro do motorista: espinho, airbag e celular
      for (const n of CARS.filter((c) => c.endsWith("_int"))) { const b = byMat[n];
        ["espinho", "espinho_base"].forEach((k) => (b[k] ?? []).forEach((m) => { m.visible = !!st.espinho; }));
        (b.airbag ?? []).forEach((m) => { const k = st.airbag ?? 1, c = m.userData.c as THREE.Vector3; m.visible = !st.espinho; m.scale.setScalar(k);
          // estoura para trás, na direção do motorista (+z do carro)
          const p0 = m.userData.p0 as THREE.Vector3; m.position.set(p0.x + c.x * (1 - k), p0.y + c.y * (1 - k), p0.z + c.z * (1 - k) + 0.042 * (k - 1)); });
        (b.celular_tela ?? []).forEach((m) => { const mt = m.material as THREE.MeshStandardMaterial, t = T["celular_" + (st.celular ?? 0)]; if (mt.map !== t) { mt.map = t; mt.emissiveMap = t; mt.needsUpdate = true; } }); }
      // luz: noite e escritório
      setNight(!!shot.night);
      office.intensity = st.escritorio ? 30 : 0;
      { const c = shot.night ? shot.cars.find((k) => k.model.endsWith("_int"))?.at(F) : undefined;
        dome.intensity = c ? 2.2 : 0; if (c) { const s = Math.sin(c.yaw), co = Math.cos(c.yaw), p = [-0.2, 1.38, -0.35]; dome.position.set(c.x + p[0] * co + p[2] * s, c.y + p[1], c.z - p[0] * s + p[2] * co); } }
      if (shot.night) { const c = cam.position; nightLamps[0].position.set(9.0, 5.5, c.z - 3); nightLamps[1].position.set(9.0, 5.5, c.z - 14); }
      // efeitos
      [star, starInk, ...smoke].forEach((o) => { o.visible = false; });
      for (const fx of shot.fx ?? []) { const a = F - fx.f0; if (a < 0 || a > 26) continue;
        if (fx.kind === "estrela") { const k = 0.55 * (a < 4 ? a / 4 : 1) * (1 - Math.max(0, a - 16) / 10), q = cam.quaternion;
          star.position.set(...fx.at); star.quaternion.copy(q); star.scale.setScalar(k); star.visible = k > 0.01;
          starInk.position.copy(star.position).addScaledVector(new THREE.Vector3(0, 0, -1).applyQuaternion(q), 0.01); starInk.quaternion.copy(q); starInk.scale.setScalar(k * 1.14); starInk.visible = star.visible; }
        else smoke.forEach((s, i) => { const t = a / 26, ang = i * 1.05; s.visible = true; s.position.set(fx.at[0] + Math.cos(ang) * 0.35 * t, fx.at[1] + 0.9 * t + 0.08 * i, fx.at[2] + Math.sin(ang) * 0.35 * t);
          s.scale.setScalar(0.18 + 0.35 * t); (s.material as THREE.MeshStandardMaterial).opacity = 0.85 * (1 - t); }); }
      L.sky.uniforms.uT.value = F * 0.004;
      // sombra ajustada UMA vez por plano (câmera do meio do plano): reajustar a cada quadro faz a sombra cintilar
      if (fitFor !== shot.id) { const c = shot.cam((shot.f0 + shot.f1) / 2), fc = cam.clone(); fc.position.set(...c.pos); fc.lookAt(new THREE.Vector3(...c.target)); fc.fov = c.fov;
        fc.updateProjectionMatrix(); fc.updateMatrixWorld(); L.light.fit(fc, shot.place === "rodovia" ? 60 : 30, 14); fitFor = shot.id; }
      scene.userData.camera = cam;
    },
    siteLight: (g: THREE.Object3D, isNight: boolean) => { const P = isNight ? NIGHT : DAY; applySiteLight(g, { color: P.character.color, ambient: P.character.ambient, lamps: [] }); } };
};
export { SEDAN };
