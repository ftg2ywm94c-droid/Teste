// Espinho (C1, calibração, NÃO POSTAR) · LAYOUT: onde e quando, só números (sem three.js). Metros.
// Eixos do mundo (os mesmos do Blender exportado em y-up): x para a direita da rua, y para cima, z para o sul (a câmera do cruzamento olha para −z).
// Personagens em D (largura da cabeça): 1 D = D_SCALE m; cada personagem fica num grupo apoiado no chão do seu lugar.
import WORDS_RAW from "./audio/words_pt.json";

export const FPS = 30, FRAMES = 1823, WIDTH = 1080, HEIGHT = 1920;
export const D_SCALE = 0.5;
export const m2D = (m: number) => m / D_SCALE;
export const CURB_H = 0.15, ROAD_X = 4.6;
/** palavras da voz (relógio de tudo), em quadros */
export const WORDS = (WORDS_RAW as { w: string; s: number; e: number }[]).map((w) => ({ t: w.w, f0: Math.round(w.s * FPS), f1: Math.round(w.e * FPS) }));

export type V3 = [number, number, number];
export type Cam = { pos: V3; target: V3; fov: number; roll?: number };
export type Place = "cidade" | "rodovia" | "interior" | "escritorio";
export type Shot = { id: string; f0: number; f1: number; place: Place; night?: boolean; cam: (F: number) => Cam };

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const ease = (t: number) => { const k = Math.min(1, Math.max(0, t)); return k * k * (3 - 2 * k); };
/** câmera que viaja de A para B ao longo do plano (sempre em movimento, devagar) */
const move = (f0: number, f1: number, a: Cam, b: Cam) => (F: number): Cam => { const t = ease((F - f0) / Math.max(1, f1 - f0)) * 0.85 + ((F - f0) / Math.max(1, f1 - f0)) * 0.15;
  return { pos: lerp3(a.pos, b.pos, t), target: lerp3(a.target, b.target, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll ?? 0, b.roll ?? 0, t) }; };

// ---------- marcas da cidade (cruzamento do prédio verde) ----------
export const POLE: [number, number] = [-5.46, 3.56];
/** o chefe na calçada esquerda, ao lado do poste de PARE */
export const CHIEF_AT: [number, number] = [-4.9, 5.5];
/** carro vermelho que bate atrás dele (na rua B, nariz para −z) */
export const RED_CAR = { model: "carro_esporte_vermelho", x: 2.1, z: 1.5, len: 5.3, speed: 0.06 };
/** cones do Blender (cenario.py cone()): x, z, deitado? — o carro e o chefe não podem entrar neles */
export const CONES: [number, number][] = [[POLE[0] + 0.7, POLE[1] - 0.5], [POLE[0] + 1.9, POLE[1] - 0.4], [-2.2, POLE[1] - 3.5]];
/** cavaletes com PARE / POR FAVOR em volta do chefe (cenario.py cavalete()): x, z */
export const STANDS: [number, number][] = [[-4.05, 4.1], [-2.9, 2.1], [-6.5, 4.3], [-3.75, 6.5]];
export const redCarZ = (F: number) => RED_CAR.z - (F - 256) * RED_CAR.speed;
export const GREEN_CAR = { model: "carro_seda_verde", x: -2.9, z: -6.5, len: 4.7 };

// ---------- os planos (por enquanto o do quadro do cenário; os 22 entram na animação) ----------
export const SHOTS: Shot[] = [
  { id: "s04", f0: 256, f1: 307, place: "cidade",
    cam: move(256, 307, { pos: [-5.75, 0.95, 9.1], target: [-3.7, 1.6, 1.0], fov: 71 }, { pos: [-5.35, 1.0, 8.35], target: [-3.75, 1.6, 0.8], fov: 69 }) },
];
export const shotAt = (F: number) => SHOTS.find((s) => F >= s.f0 && F <= s.f1) ?? SHOTS[0];
