// C1 (NÃO POSTAR): o sedã (lataria do Blender, projeto_videos3d/blender/carro27.py) com pintura de verdade (verniz que reflete
// o mapa de ambiente da própria cena, poeira leve na rugosidade), a porta do motorista que abre (recorte no shader + folha da porta),
// e o interior detalhado: painel aceso, relógio, volante com o espinho de aço, bancos com pesponto, copo no suporte, celular, retrovisor.
import * as THREE from "three";
import { V, boxGeo } from "./build";
import { NOINK } from "./ink";
import { dashTex, phoneTex, copoTex, seatTex, dustTex, plateTex, taxiDoorTex, taxiRoofTex } from "./placasC";
import { CAR, WHEEL_R, STEER, STEER_TILT, SPIKE_L } from "./fC";

export type CarParts = {
  g: THREE.Group; body: THREE.Group; wheels: THREE.Object3D[]; door: THREE.Group; doorK: { value: number };
  paint: THREE.MeshPhysicalMaterial; spike: THREE.Group; steer: THREE.Group; dash?: THREE.Mesh; phone?: THREE.Mesh; blinkers: THREE.Mesh[];
  setDash: (kmh: number, clock: string) => void; setPhone: (k: number) => void;
};
/** a região da porta do motorista (local do carro): o shader descarta a lataria aqui quando a porta abre */
const DOOR = { x: -0.5, y0: 0.33, y1: 1.34, z0: -0.92, z1: 0.6 };   // o teto é curvo (1,38–1,42): o recorte para abaixo dele
const holeIt = (m: THREE.Material, k: { value: number }) => {
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uDoor = k;
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vCarP;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvCarP = position;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vCarP; uniform float uDoor;")
      .replace("void main() {", `void main() {\n if (uDoor > 0.5 && vCarP.x < ${DOOR.x.toFixed(2)} && vCarP.y > ${DOOR.y0.toFixed(2)} && vCarP.y < ${DOOR.y1.toFixed(2)} && vCarP.z > ${DOOR.z0.toFixed(2)} && vCarP.z < ${DOOR.z1.toFixed(2)}) discard;`);
  };
  m.customProgramCacheKey = () => "porta";
};

export const makeCar = (src: { carro: THREE.Object3D; roda: THREE.Object3D }, o: { color: string; interior?: boolean; plate?: string; taxi?: boolean; seed?: number }): CarParts => {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const doorK = { value: 0 };
  const paint = new THREE.MeshPhysicalMaterial({ color: o.color, metalness: 0.35, roughness: 0.32, roughnessMap: dustTex(), clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 1.1 });
  const glass = new THREE.MeshPhysicalMaterial({ color: "#1c2630", metalness: 0.0, roughness: 0.03, transparent: true, opacity: 0.32, envMapIntensity: 1.6, side: THREE.DoubleSide, depthWrite: false });
  const chrome = new THREE.MeshStandardMaterial({ color: "#e8ecf2", metalness: 1, roughness: 0.12 });
  const trim = new THREE.MeshStandardMaterial({ color: "#141416", roughness: 0.6, metalness: 0.2 });
  const MAP: Record<string, THREE.Material> = {
    paint, glass, chrome, trim, rim: new THREE.MeshStandardMaterial({ color: "#b8bcc4", metalness: 1, roughness: 0.22 }),
    tire: new THREE.MeshStandardMaterial({ color: "#1a1a1c", roughness: 0.9 }), plate: new THREE.MeshStandardMaterial({ color: "#f2f2ee", roughness: 0.5 }),
    lens_front: new THREE.MeshPhysicalMaterial({ color: "#f4f4ee", roughness: 0.05, emissive: "#fff6dc", emissiveIntensity: 0.15, clearcoat: 1 }),
    lens_rear: new THREE.MeshPhysicalMaterial({ color: "#a01010", roughness: 0.1, emissive: "#ff2010", emissiveIntensity: 0.2, clearcoat: 1 }),
  };
  if (o.interior) for (const m of [paint, glass, chrome, trim]) holeIt(m, doorK);
  const dress = (s: THREE.Object3D) => { const c = s.clone(true); c.traverse((m) => { const me = m as THREE.Mesh; if (!me.isMesh) return;
    const mats = (Array.isArray(me.material) ? me.material : [me.material]).map((mm) => MAP[mm.name] ?? trim);
    me.material = mats.length === 1 ? mats[0] : mats; me.castShadow = true; me.receiveShadow = true;
    if (mats.every((mm) => mm === glass)) { me.layers.set(NOINK); me.renderOrder = 5; me.castShadow = false; } }); return c; };
  body.add(dress(src.carro));
  const wheels: THREE.Object3D[] = [];
  for (const sx of [-1, 1]) for (const zz of [-1.4, 1.4]) { const w = new THREE.Group(); w.position.set(sx * 0.78, WHEEL_R, zz); const r = dress(src.roda); if (sx < 0) r.rotation.y = Math.PI; w.add(r); g.add(w); wheels.push(w); }
  // placas Mercosul (frente e trás)
  if (o.plate) for (const [z, ry] of [[-2.352, Math.PI], [2.292, 0]] as [number, number][]) {
    const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.13), new THREE.MeshStandardMaterial({ map: plateTex(o.plate), roughness: 0.45, metalness: 0.1 })); pm.position.set(0, 0.49, z); pm.rotation.y = ry; pm.layers.set(NOINK); body.add(pm); }
  const blinkers: THREE.Mesh[] = [];
  for (const [x, z] of [[-0.82, -2.27], [0.82, -2.27], [-0.84, 2.24], [0.84, 2.24]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.05, 0.03), new THREE.MeshStandardMaterial({ color: "#ff9a1a", emissive: "#ff8a10", emissiveIntensity: 0 })); b.position.set(x, 0.72, z); b.layers.set(NOINK); body.add(b); blinkers.push(b); }
  if (o.taxi) {
    const sign = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.16, 0.2), [trim, trim, trim, trim, new THREE.MeshStandardMaterial({ map: taxiRoofTex(), emissive: "#fff2c8", emissiveIntensity: 0.4, emissiveMap: taxiRoofTex() }), new THREE.MeshStandardMaterial({ map: taxiRoofTex() })]);
    sign.position.set(0, 1.51, 0.3); sign.castShadow = true; body.add(sign);
    for (const s of [-1, 1]) { const d = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.62), new THREE.MeshStandardMaterial({ map: taxiDoorTex(), transparent: true, roughness: 0.35 })); d.position.set(s * 0.968, 0.66, 0.15); d.rotation.y = s * Math.PI / 2; d.layers.set(NOINK); body.add(d); }
  }
  // ---- a porta do motorista (folha separada, dobradiça na frente) ----
  const door = new THREE.Group(); door.position.set(-0.93, 0, DOOR.z0); body.add(door);
  { const leaf = new THREE.Group(); door.add(leaf);
    const panel = new THREE.Mesh(boxGeo(V(-0.05, 0.34, 0.0), V(0.0, 0.96, DOOR.z1 - DOOR.z0)), paint); panel.castShadow = true; leaf.add(panel);
    const inner = new THREE.Mesh(boxGeo(V(0.0, 0.36, 0.02), V(0.03, 0.94, DOOR.z1 - DOOR.z0 - 0.02)), new THREE.MeshStandardMaterial({ map: seatTex(), roughness: 0.7 })); leaf.add(inner);
    const frame = new THREE.Mesh(boxGeo(V(-0.04, 0.96, 0.02), V(-0.01, 1.38, 0.05)), trim); leaf.add(frame);
    const win = new THREE.Mesh(new THREE.PlaneGeometry(DOOR.z1 - DOOR.z0 - 0.1, 0.4), glass); win.rotation.y = Math.PI / 2; win.position.set(-0.025, 1.17, (DOOR.z1 - DOOR.z0) / 2 + 0.02); win.layers.set(NOINK); leaf.add(win);
    const handle = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.03, 0.14), chrome); handle.position.set(-0.06, 0.86, 1.2); leaf.add(handle); }
  door.visible = false;
  // ---- o volante e o espinho ----
  const steer = new THREE.Group(); steer.position.set(...STEER); steer.rotation.x = Math.PI / 2 - STEER_TILT; body.add(steer);   // eixo +y do grupo aponta para o motorista
  const leather = new THREE.MeshStandardMaterial({ color: "#1e1c1a", roughness: 0.55 });
  { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.185, 0.022, 14, 48), leather); ring.rotation.x = Math.PI / 2; steer.add(ring);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.05, 24), leather); steer.add(hub);
    for (const a of [Math.PI / 2, Math.PI * 7 / 6, Math.PI * 11 / 6]) { const sp = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.025, 0.04), leather); sp.position.set(0.09 * Math.cos(a), 0, 0.09 * Math.sin(a)); sp.rotation.y = -a; steer.add(sp); }
    const col = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.045, 0.32, 12), trim); col.position.set(0, -0.17, 0); steer.add(col);
    for (const k of [0, 1, 2]) { const st = new THREE.Mesh(new THREE.TorusGeometry(0.185, 0.0035, 4, 48, Math.PI * 0.6), new THREE.MeshStandardMaterial({ color: "#c8a46a" })); st.rotation.x = Math.PI / 2; st.rotation.z = k * 2.1; st.position.y = 0.022; steer.add(st); } }   // pesponto no couro
  const spike = new THREE.Group(); steer.add(spike);
  { const base = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.03, 24), chrome); base.position.y = 0.04; spike.add(base);
    for (let k = 0; k < 6; k++) { const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.012, 8), chrome); const a = (k / 6) * Math.PI * 2; bolt.position.set(0.036 * Math.cos(a), 0.06, 0.036 * Math.sin(a)); spike.add(bolt); }
    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.03, SPIKE_L, 32), new THREE.MeshPhysicalMaterial({ color: "#f2f4f8", metalness: 1, roughness: 0.06, clearcoat: 1 })); cone.position.y = 0.055 + SPIKE_L / 2; cone.castShadow = true; spike.add(cone); }
  let dash: THREE.Mesh | undefined, phone: THREE.Mesh | undefined;
  if (o.interior) {
    const soft = new THREE.MeshStandardMaterial({ color: "#2a2724", roughness: 0.8 }), seat = new THREE.MeshStandardMaterial({ map: seatTex(), roughness: 0.62 });
    const add = (geo: THREE.BufferGeometry, m: THREE.Material, p?: [number, number, number], r?: [number, number, number]) => { const me = new THREE.Mesh(geo, m); if (p) me.position.set(...p); if (r) me.rotation.set(...r); me.castShadow = true; me.receiveShadow = true; body.add(me); return me; };
    add(boxGeo(V(-0.86, 0.3, -1.05), V(0.86, 0.32, 1.9)), soft);                                   // assoalho
    add(boxGeo(V(-0.86, 0.62, -1.08), V(0.86, 0.98, -0.66)), soft);                                // painel
    add(boxGeo(V(-0.86, 0.96, -1.1), V(0.86, 1.0, -0.78)), new THREE.MeshStandardMaterial({ color: "#1c1a18", roughness: 0.4 }));   // tampo
    add(boxGeo(V(-0.12, 0.32, -0.66), V(0.12, 0.62, 0.55)), soft);                                 // console central
    for (const x of [-0.4, 0.4]) {                                                                 // bancos com pesponto
      add(boxGeo(V(x - 0.24, 0.32, 0.22), V(x + 0.24, 0.5, 0.78)), seat);
      add(boxGeo(V(x - 0.25, 0.5, 0.0), V(x + 0.25, 1.1, 0.14)), seat, [0, 0, 0.72], [0.2, 0, 0]);
      add(boxGeo(V(x - 0.12, 1.12, 0.0), V(x + 0.12, 1.3, 0.1)), seat, [0, 0, 0.76], [0.2, 0, 0]);
    }
    add(boxGeo(V(-0.85, 0.32, 1.2), V(0.85, 0.52, 1.75)), seat); add(boxGeo(V(-0.85, 0.52, 1.72), V(0.85, 1.05, 1.88)), seat);   // banco de trás
    dash = add(new THREE.PlaneGeometry(0.36, 0.12), new THREE.MeshBasicMaterial({ map: dashTex(12, "07:42"), toneMapped: false }), [-0.4, 0.88, -0.655], [-0.25, 0, 0]); dash.layers.set(NOINK);
    const scr = add(new THREE.PlaneGeometry(0.2, 0.12), new THREE.MeshBasicMaterial({ color: "#16324a", toneMapped: false }), [0, 0.86, -0.655], [-0.3, 0, 0]); scr.layers.set(NOINK);
    // copo no suporte
    const cup = new THREE.Group(); cup.position.set(0, 0.62, 0.1); body.add(cup);
    { const holder = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.04, 20, 1, true), trim); cup.add(holder);
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.032, 0.13, 20), new THREE.MeshStandardMaterial({ map: copoTex(), roughness: 0.6 })); c.position.y = 0.05; c.castShadow = true; cup.add(c);
      const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.044, 0.044, 0.015, 20), new THREE.MeshStandardMaterial({ color: "#f2efe8", roughness: 0.4 })); lid.position.y = 0.122; cup.add(lid); }
    // celular no suporte do painel
    phone = add(new THREE.PlaneGeometry(0.075, 0.15), new THREE.MeshBasicMaterial({ map: phoneTex(0), toneMapped: false }), [0.2, 1.08, -0.75], [-0.15, -0.2, 0]); phone.layers.set(NOINK);
    add(new THREE.BoxGeometry(0.085, 0.16, 0.012), trim, [0.2, 1.08, -0.758], [-0.15, -0.2, 0]);
    add(new THREE.CylinderGeometry(0.01, 0.01, 0.1, 8), trim, [0.2, 1.0, -0.78]);
    // retrovisor interno
    add(new THREE.BoxGeometry(0.24, 0.07, 0.03), trim, [0, 1.33, -0.24]);
    const mir = add(new THREE.PlaneGeometry(0.22, 0.055), new THREE.MeshStandardMaterial({ color: "#c8d0d8", metalness: 1, roughness: 0.04 }), [0, 1.33, -0.224]); mir.layers.set(NOINK);
    // laterais internas e teto (forro claro)
    add(boxGeo(V(-0.88, 1.38, -0.9), V(0.88, 1.41, 1.9)), new THREE.MeshStandardMaterial({ color: "#c8c0b4", roughness: 0.95 }));
    add(boxGeo(V(0.82, 0.32, -0.9), V(0.86, 0.95, 1.9)), seat);
  }
  return {
    g, body, wheels, door, doorK, paint, spike, steer, dash, phone, blinkers,
    setDash: (kmh, clock) => { if (dash) { const m = dash.material as THREE.MeshBasicMaterial, t = dashTex(kmh, clock); if (m.map !== t) { m.map = t; m.needsUpdate = true; } } },
    setPhone: (k) => { if (phone) { const m = phone.material as THREE.MeshBasicMaterial, t = phoneTex(k); if (m.map !== t) { m.map = t; m.needsUpdate = true; } } },
  };
};
/** abre a porta do motorista (0..1) */
export const setDoor = (c: CarParts, k: number) => { c.doorK.value = k > 0.01 ? 1 : 0; c.door.visible = k > 0.01; c.door.rotation.y = -1.15 * k; };

// ======================================================================================================================
// C1 v2 (comparação com a referência): o carro de verdade. CarConcept (Khronos glTF-Sample-Assets, CC-BY 4.0, Eric Chadwick /
// Darmstadt Graphics Group, a partir do modelo CC0 de "Unity Fan"), preparado por projeto_videos3d/blender/carro_conceito_prep.py:
// frente para −z, chão em 0, volante no banco do motorista (x<0), nós "porta" (dobradiça), "volante" (+Y = para o motorista), "roda_*".
// Sem contorno de tinta no 3D (como na referência): só o personagem tem traço.
export const HI = { scale: 1.18, steer: [-0.482, 0.686, -1.004] as [number, number, number], tilt: 0.349, ringR: 0.205, seat: [-0.48, 0.06, -0.34] as [number, number, number], seatH: 0.45,
  wheelR: 0.36, roof: 1.22, hinge: [-1.25, 0.66, -1.02] as [number, number, number] };
export const makeCarHi = (src: THREE.Object3D, o: { color: string; plate?: string; taxi?: boolean; interior?: boolean; dark?: string }): CarParts => {
  const g = new THREE.Group(), body = src.clone(true); g.add(body);
  const paint = new THREE.MeshPhysicalMaterial({ color: o.color, metalness: 0.45, roughness: 0.28, roughnessMap: dustTex(), clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.25 });
  const paint2 = new THREE.MeshPhysicalMaterial({ color: o.dark ?? "#1c1e22", metalness: 0.4, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.08 });
  const glassMats = new Set<THREE.Material>();
  const rep: Record<string, THREE.Material> = {};
  body.traverse((m) => { const me = m as THREE.Mesh; if (!me.isMesh) return;
    if (me.name.includes("License") || me.name.includes("Emblem")) { me.visible = false; return; }   // sem logotipos
    const swap = (mm: THREE.Material) => { const n = mm.name;
      if (n.startsWith("Paint 1")) return paint; if (n.startsWith("Paint 2")) return paint2;
      if (n === "Glass" || (mm as THREE.MeshPhysicalMaterial).transmission > 0) { if (!rep[n]) { const gm = (mm as THREE.MeshStandardMaterial).clone() as THREE.MeshPhysicalMaterial; gm.transmission = 0; gm.transparent = true; gm.opacity = 0.28; gm.color.set("#16202a"); gm.roughness = 0.02; gm.metalness = 0; gm.envMapIntensity = 1.6; gm.depthWrite = false; gm.side = THREE.DoubleSide; rep[n] = gm; glassMats.add(gm); } return rep[n]; }
      return mm; };
    me.material = Array.isArray(me.material) ? me.material.map(swap) : swap(me.material);
    me.castShadow = true; me.receiveShadow = true; me.layers.set(NOINK);
    const mats = Array.isArray(me.material) ? me.material : [me.material]; if (mats.every((x) => glassMats.has(x))) { me.renderOrder = 5; me.castShadow = false; } });
  const find = (n: string) => body.getObjectByName(n)!;
  const wheels = ["roda_FrontL", "roda_FrontR", "roda_RearL", "roda_RearR"].map((n) => { const w = find(n); const spinG = new THREE.Group(); while (w.children.length) spinG.add(w.children[0]); w.add(spinG); return w; });
  const door = find("porta") as THREE.Group, steer = find("volante") as THREE.Group;
  const doorK = { value: 0 };
  // espinho no centro do volante (o nó tem a escala do carro: o espinho volta ao tamanho real)
  const chrome = new THREE.MeshStandardMaterial({ color: "#e8ecf2", metalness: 1, roughness: 0.12 });
  const spike = new THREE.Group(); spike.scale.setScalar(1 / HI.scale); steer.add(spike);
  { const base = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.03, 32), chrome); base.position.y = 0.04; spike.add(base);
    for (let k = 0; k < 6; k++) { const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.012, 8), chrome); const a = (k / 6) * Math.PI * 2; bolt.position.set(0.036 * Math.cos(a), 0.06, 0.036 * Math.sin(a)); spike.add(bolt); }
    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.03, SPIKE_L, 48), new THREE.MeshPhysicalMaterial({ color: "#f2f4f8", metalness: 1, roughness: 0.05, clearcoat: 1 })); cone.position.y = 0.055 + SPIKE_L / 2; cone.castShadow = true; spike.add(cone);
    spike.traverse((x) => x.layers.set(NOINK)); }
  // placas Mercosul
  if (o.plate) for (const [z, ry, y] of [[-2.74, Math.PI, 0.42], [2.4, 0, 0.62]] as [number, number, number][]) {
    const pm = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.13), new THREE.MeshStandardMaterial({ map: plateTex(o.plate), roughness: 0.45, metalness: 0.1 })); pm.position.set(0, y, z); pm.rotation.y = ry; pm.layers.set(NOINK); g.add(pm); }
  const blinkers: THREE.Mesh[] = [];
  for (const [x, z] of [[-0.95, -2.55], [0.95, -2.55], [-0.95, 2.3], [0.95, 2.3]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), new THREE.MeshStandardMaterial({ color: "#ff9a1a", emissive: "#ff8a10", emissiveIntensity: 0 })); b.position.set(x, 0.62, z); b.layers.set(NOINK); g.add(b); blinkers.push(b); }
  if (o.taxi) {
    const trim = new THREE.MeshStandardMaterial({ color: "#141416", roughness: 0.6 });
    const sign = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.2, 0.24), [trim, trim, trim, trim, new THREE.MeshStandardMaterial({ map: taxiRoofTex(), emissive: "#fff2c8", emissiveIntensity: 0.5, emissiveMap: taxiRoofTex() }), new THREE.MeshStandardMaterial({ map: taxiRoofTex() })]);
    sign.position.set(0, HI.roof + 0.14, 0.15); sign.castShadow = true; sign.layers.set(NOINK); g.add(sign);
    for (const s of [-1, 1]) { const d = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.48), new THREE.MeshStandardMaterial({ map: taxiDoorTex(), transparent: true, roughness: 0.3, polygonOffset: true, polygonOffsetFactor: -4 })); d.position.set(s * 1.315, 0.5, -0.1); d.rotation.y = s * Math.PI / 2; d.layers.set(NOINK); g.add(d); }
  }
  // painel aceso e celular (o painel do modelo é preto: as telas ficam por cima)
  let dash: THREE.Mesh | undefined, phone: THREE.Mesh | undefined;
  if (o.interior) {
    const n = new THREE.Vector3(0, Math.sin(HI.tilt), Math.cos(HI.tilt));
    dash = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.11), new THREE.MeshBasicMaterial({ map: dashTex(12, "07:42"), toneMapped: false })); dash.position.set(HI.steer[0], 0.86, -1.3); dash.rotation.x = -0.45; dash.layers.set(NOINK); g.add(dash);
    phone = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.15), new THREE.MeshBasicMaterial({ map: phoneTex(0), toneMapped: false })); phone.position.set(0.05, 0.98, -1.38); phone.rotation.set(-0.2, -0.25, 0); phone.layers.set(NOINK); g.add(phone);
    const ph = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.16, 0.012), new THREE.MeshStandardMaterial({ color: "#141416", roughness: 0.5 })); ph.position.copy(phone.position).add(new THREE.Vector3(0.002, 0, -0.008)); ph.rotation.copy(phone.rotation); ph.layers.set(NOINK); g.add(ph);
    const cup = new THREE.Group(); cup.position.set(0, 0.5, -0.55); g.add(cup);
    { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.032, 0.13, 24), new THREE.MeshStandardMaterial({ map: copoTex(), roughness: 0.6 })); c.position.y = 0.05; c.castShadow = true; cup.add(c);
      const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.044, 0.044, 0.015, 24), new THREE.MeshStandardMaterial({ color: "#f2efe8", roughness: 0.4 })); lid.position.y = 0.122; cup.add(lid); cup.traverse((x) => x.layers.set(NOINK)); }
    void n; void seatTex;
  }
  return {
    g, body: body as THREE.Group, wheels, door, doorK, paint, spike, steer, dash, phone, blinkers,
    setDash: (kmh, clock) => { if (dash) { const m = dash.material as THREE.MeshBasicMaterial, t = dashTex(kmh, clock); if (m.map !== t) { m.map = t; m.needsUpdate = true; } } },
    setPhone: (k) => { if (phone) { const m = phone.material as THREE.MeshBasicMaterial, t = phoneTex(k); if (m.map !== t) { m.map = t; m.needsUpdate = true; } } },
  };
};
/** abre a porta do motorista do carro de verdade (0..1) */
export const setDoorHi = (c: CarParts, k: number) => { c.door.rotation.y = -1.15 * k; };
export const spinHi = (c: CarParts, v: number, t: number) => { c.wheels.forEach((w) => { w.children[0].rotation.x = -t * v / HI.wheelR; }); };
