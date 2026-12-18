// Espinho · CARRO: sedã desenhado em código. Perfil lateral extrudado na largura (com chanfro), cabine de vidro, rodas com aro,
// lanterna traseira contínua acesa, retrovisores. Nariz para −z (a traseira olha para a câmera). Metros; origem no chão, centro do carro.
import * as THREE from "three";
import { Builder } from "../../kit/builder";
import { worldMat } from "../../kit/light";
import { CAR } from "./layout";
import * as T from "./paint2d";

const prof = (pts: [number, number][], w: number, bevel: number) => {
  const s = new THREE.Shape(pts.map(([z, y]) => new THREE.Vector2(z, y)));
  const g = new THREE.ExtrudeGeometry(s, { depth: w - 2 * bevel, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.8, bevelSegments: 4, curveSegments: 12 });
  g.rotateY(-Math.PI / 2); g.translate((w - 2 * bevel) / 2, 0, 0); return g;
};
// perfil da lataria (z, y): traseira em +z, nariz em −z
/** caixa de roda: meio arco acima da roda (z do eixo), de trás para a frente */
const arch = (zw: number, r = CAR.wheelR + 0.08): [number, number][] => Array.from({ length: 13 }, (_, i) => { const a = (i / 12) * Math.PI; return [zw + r * Math.cos(a), CAR.wheelR - 0.02 + r * Math.sin(a)] as [number, number]; });
const BODY: [number, number][] = [[2.42, 0.32], [2.47, 0.58], [2.42, 0.86], [2.1, 0.96], [1.3, 1.0], [-1.2, 0.95], [-2.0, 0.84], [-2.4, 0.68], [-2.46, 0.45], [-2.38, 0.3], [-2.0, 0.24],
  ...arch(-CAR.axle).reverse(), ...arch(CAR.axle).reverse(), [2.0, 0.24]];
const CABIN: [number, number][] = [[1.8, 0.97], [0.75, 1.37], [-0.35, 1.39], [-1.38, 0.93]];

export function buildCar(o: { color: string; taxi?: boolean }) {
  // pintura com verniz (reflete o céu da cena) e vidro escuro espelhado
  const g = new THREE.Group(), paint = new THREE.MeshPhysicalMaterial({ color: o.color, roughness: 0.38, metalness: 0.15, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 1.6 });
  const body = new THREE.Mesh(prof(BODY, CAR.wid, 0.12), paint); body.castShadow = body.receiveShadow = true; g.add(body);
  const glass = new THREE.MeshPhysicalMaterial({ color: "#1a222e", roughness: 0.05, metalness: 0.3, clearcoat: 1, envMapIntensity: 2.2 });
  const cab = new THREE.Mesh(prof(CABIN, CAR.wid - 0.26, 0.1), glass); cab.castShadow = true; g.add(cab);
  // coluna do teto na cor do carro (faixa sobre o vidro)
  const roof = new THREE.Mesh(prof([[0.7, 1.33], [0.6, 1.39], [-0.3, 1.41], [-0.3, 1.36]], CAR.wid - 0.36, 0.05), paint); g.add(roof);
  const B = new Builder(), tire = worldMat("#17181c"), rim = worldMat("#8f959e", { shine: 1 }), hub = worldMat("#2c2f36", { shine: 0.6 });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const x = sx * (CAR.wid / 2 - 0.14), z = sz * CAR.axle, R = CAR.wheelR - 0.01;
    B.cyl(R, 0.24, tire, x, R, z, [0, 0, Math.PI / 2], 32);
    B.cyl(R * 0.7, 0.02, rim, x + sx * 0.121, R, z, [0, 0, Math.PI / 2], 28);
    B.cyl(R * 0.2, 0.03, hub, x + sx * 0.132, R, z, [0, 0, Math.PI / 2], 12);
    for (let k = 0; k < 5; k++) B.box(0.02, R * 1.3, 0.05, rim, x + sx * 0.13, R, z, 0, [(k * Math.PI) / 5, 0, 0]);
  }
  // arcos das rodas escuros (sombra dentro do para-lama)
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) B.cyl(CAR.wheelR + 0.07, 0.05, worldMat("#0e0f12"), sx * (CAR.wid / 2 - 0.03), CAR.wheelR, sz * CAR.axle, [0, 0, Math.PI / 2], 28);
  // lanterna traseira contínua + placa
  const red = worldMat("#ff2a3a", { emissive: "#ff1a2a", e: 1.6 });
  B.box(CAR.wid - 0.2, 0.07, 0.04, red, 0, 0.86, 2.4, 0.01); B.box(CAR.wid - 0.6, 0.035, 0.04, worldMat("#ffffff", { emissive: "#ffffff", e: 0.6 }), 0, 0.79, 2.42, 0.005);
  B.box(0.52, 0.12, 0.02, worldMat("#f4f4f2"), 0, 0.48, 2.46, 0.005);
  // farol
  B.box(CAR.wid - 0.3, 0.05, 0.04, worldMat("#eef4ff", { emissive: "#ffffff", e: 0.8 }), 0, 0.78, -2.33, 0.01);
  // retrovisores (o da calçada é onde o agente apoia a mão)
  for (const sx of [-1, 1]) { B.box(0.2, 0.12, 0.12, paint, sx * (CAR.wid / 2 + 0.08), CAR.belt + 0.04, -0.85, 0.04); B.box(0.08, 0.04, 0.06, paint, sx * (CAR.wid / 2 - 0.02), CAR.belt - 0.02, -0.8, 0.01); }
  // maçanetas
  for (const sx of [-1, 1]) for (const z of [-0.2, 0.9]) B.box(0.02, 0.03, 0.18, worldMat("#d0d3d8", { shine: 1 }), sx * (CAR.wid / 2 + 0.005), 0.85, z, 0.005);
  g.add(B.done());
  if (o.taxi) {
    const ch = worldMat("#ffffff", { map: T.checkerTex() });
    for (const sx of [-1, 1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.12), ch); p.position.set(sx * (CAR.wid / 2 + 0.006), 0.72, 0.1); p.rotation.y = sx * Math.PI / 2; g.add(p); }
    const sign = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.22, 0.28), [worldMat("#f6f3e6"), worldMat("#f6f3e6"), worldMat("#f6f3e6"), worldMat("#f6f3e6"),
      worldMat("#ffffff", { map: T.plaqueTex(["TÁXI"], { w: 256, h: 80, bg: "#f6f3e6", fg: "#1c1c20", px: 54 }), emissive: "#fff4c0", e: 0.2 }), worldMat("#f6f3e6")]);
    sign.position.set(0, 1.57, 0.0); sign.rotation.y = Math.PI / 2; g.add(sign);
  }
  return g;
}
