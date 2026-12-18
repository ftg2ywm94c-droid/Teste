// Espinho (C1, calibração, NÃO POSTAR) · LAYOUT: onde fica cada coisa, em números (metros). Sem three.js.
// Eixos: x para a direita, y para cima, z para a câmera (a câmera olha para −z). Calçada a 0,15 m; rua a 0.
// Personagens em D (largura da cabeça): 1 D = D_SCALE m.
export const FPS = 30, FRAMES = 60, WIDTH = 1080, HEIGHT = 1920;
export const D_SCALE = 0.5;
export const m2D = (m: number) => m / D_SCALE;
export const CURB_H = 0.15, ROAD_X = 4.6;          // rua B: |x| < 4.6, calçadas fora
export const ROAD_C: [number, number] = [-6.0, 2.0]; // rua C (à esquerda): z de −6 a 2, para x < −4.6

export type ShotId = "q11" | "q08";
export type Shot = { pos: [number, number, number]; target: [number, number, number]; fov: number;
  /** canto frontal esquerdo da Secretaria (x, z): o quarteirão do fundo inteiro anda junto */ secX: number; secZ: number;
  agent: [number, number]; car: { x: number; z: number; color: string }; car2: { x: number; z: number; color: string };
  taxi?: { x: number; z: number }; pole: [number, number]; expr: "feliz" | "bravo"; sun: [number, number, number] };

/** cada quadro da referência tem a sua câmera (pontos medidos na referência) */
export const SHOTS: Record<ShotId, Shot> = {
  // poses resolvidas por mínimos quadrados a partir de 11 pontos medidos em cada quadro da referência (erro médio 16 px no 11 s, 6 px no 8 s)
  q11: { pos: [-6.73, 1.51, 9.49], target: [-1.59, 1.71, 0.92], fov: 67.8, secX: 10.98, secZ: -28.2, agent: [-4.85, 5.82],
    car: { x: -3.05, z: 4.1, color: "#C3123E" }, car2: { x: -3.05, z: -2.3, color: "#3D5A48" }, pole: [-5.46, 3.56], expr: "feliz", sun: [0.75, 0.55, 0.4] },
  q08: { pos: [-6.9, 1.9, 6.92], target: [-2.73, 1.8, -2.17], fov: 68.1, secX: 13.8, secZ: -37.2, agent: [-4.85, 3.2],
    car: { x: -3.05, z: -2.54, color: "#3D5A48" }, car2: { x: -10.5, z: -4.2, color: "#E8E8E8" }, taxi: { x: -8.75, z: 2.9 }, pole: [-5.6, 2.28], expr: "bravo", sun: [-0.75, 0.55, -0.35] },
};
/** a câmera desliza um pouco (nunca parada): 4 cm e 0,3° ao longo do trecho */
export const camAt = (s: Shot, F: number) => { const k = F / (FRAMES - 1);
  return { pos: [s.pos[0] + 0.04 * k, s.pos[1], s.pos[2] - 0.04 * k] as [number, number, number], target: s.target, fov: s.fov }; };

// ---------- carro (sedã desenhado em código) ----------
export const CAR = { len: 4.8, wid: 1.84, belt: 0.98, roof: 1.42, wheelR: 0.36, axle: 1.45, track: 0.8 };
/** ponta do retrovisor do lado da calçada (x−), onde a mão do agente apoia: carro com o nariz para −z */
export const mirrorTop = (c: { x: number; z: number }) => [c.x - CAR.wid / 2 - 0.17, CAR.belt + 0.1, c.z - 0.85] as [number, number, number];
