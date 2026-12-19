// Espinho (C1, calibração, NÃO POSTAR) · LAYOUT: onde e quando, só números e funções puras (sem three.js).
// Metros. Eixos do mundo (os mesmos do Blender exportado em y-up): x para a direita da rua B, y para cima, z para o "sul".
// Câmera: padrão MEDIDO na referência (medicao_referencia.md): plano lento de 1-2 s com aproximação lenta, ligado ao próximo
// por uma viagem rápida de ~0,7 s; cortes secos só na troca de lugar.
import WORDS_RAW from "./audio/words_pt.json";
import RITMO from "./ritmo_referencia.json";
import { stepWalk, type StepPlan } from "../../kit/character/motion";

export const FPS = 30, FRAMES = 1823, WIDTH = 1080, HEIGHT = 1920;
export const D_SCALE = 0.5;
export const m2D = (m: number) => m / D_SCALE;
export const CURB_H = 0.15, ROAD_X = 4.6;
/** palavras da voz (relógio de tudo), em quadros */
export const WORDS = (WORDS_RAW as { w: string; s: number; e: number }[]).map((w) => ({ t: w.w, f0: Math.round(w.s * FPS), f1: Math.round(w.e * FPS) }));

export type V3 = [number, number, number];
/** legenda (rodada 2: menor, fixa na faixa segura de baixo): 1-2 palavras por vez; a caixa que ela ocupa na tela (px, 1080×1920) */
export const CAPTION = { font: 64, stroke: 9, bottom: 250, line: 76, charW: 0.74 };
export const CHUNKS = (() => { const out: { t: string; f0: number; f1: number }[] = []; let i = 0;
  while (i < WORDS.length) { const a = WORDS[i], b = WORDS[i + 1];
    const pair = b && a.t.length + b.t.length <= 11 && !/[.,?!:]$/.test(a.t) && b.f0 - a.f1 < 6;
    out.push(pair ? { t: `${a.t} ${b.t}`, f0: a.f0, f1: b.f1 } : { ...a }); i += pair ? 2 : 1; }
  return out.map((c, k) => ({ ...c, t: c.t.replace(/[.,:]$/, ""), f1: Math.max(c.f1, (out[k + 1]?.f0 ?? c.f1 + 8) - 1) })); })();
export const captionBox = (t: string) => { const w = t.length * CAPTION.charW * CAPTION.font + 2 * CAPTION.stroke, y1 = 1920 - CAPTION.bottom + 6;
  return { x0: 540 - w / 2, x1: 540 + w / 2, y0: y1 - CAPTION.line - 6, y1 }; };
export type Cam = { pos: V3; target: V3; fov: number; roll?: number };
export type CarPose = { x: number; y: number; z: number; yaw: number };
export type Place = "rodovia" | "cidade";
export type FX = { kind: "estrela" | "fumaca"; f0: number; at: V3 };
export type State = { placar?: "0" | "1" | "15" | "30"; teia?: boolean; espinho?: boolean; airbag?: number; celular?: 0 | 1 | 2 | 3; semaforo?: "verde" | "amarelo" | "vermelho"; escritorio?: boolean };
export type CarOn = { model: string; at: (F: number) => CarPose };
export type PropOn = { model: string; at: (F: number) => CarPose };
export type Shot = { id: string; f0: number; f1: number; place: Place; night?: boolean; lojas?: boolean; parked?: boolean; drill?: boolean; fade?: "branco" | "noite" | "manha";
  cam: (F: number) => Cam; cars: CarOn[]; props?: PropOn[]; fx?: FX[]; state?: (F: number) => State };

// ---------- ferramentas ----------
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const cl = (t: number) => Math.min(1, Math.max(0, t));
export const ease = (t: number) => { const k = cl(t); return k * k * k * (k * (6 * k - 15) + 10); };
export const ramp01 = (F: number, a: number, b: number) => cl((F - a) / (b - a));
/** chave de câmera: travel = viagem rápida (acelera e freia); sem travel = deriva lenta e linear (o plano "parado" da referência) */
export type K = { f: number; pos: V3; target: V3; fov: number; travel?: boolean };
export const path = (ks: K[]) => (F: number): Cam => {
  if (F <= ks[0].f) return { pos: ks[0].pos, target: ks[0].target, fov: ks[0].fov };
  for (let i = 0; i < ks.length - 1; i++) { const a = ks[i], b = ks[i + 1];
    if (F <= b.f) { const t = (F - a.f) / (b.f - a.f), e = b.travel ? ease(t) : t;
      return { pos: lerp3(a.pos, b.pos, e), target: lerp3(a.target, b.target, e), fov: lerp(a.fov, b.fov, e) }; } }
  const z = ks[ks.length - 1]; return { pos: z.pos, target: z.target, fov: z.fov };
};
/** ponto no espaço do carro (nariz para −z) → mundo */
export const carToWorld = (c: CarPose, p: V3): V3 => { const s = Math.sin(c.yaw), co = Math.cos(c.yaw);
  return [c.x + p[0] * co + p[2] * s, c.y + p[1], c.z - p[0] * s + p[2] * co]; };
/** câmera presa no carro (chaves no espaço do carro) */
const inCar = (car: (F: number) => CarPose, ks: K[]) => { const P = path(ks); return (F: number): Cam => { const c = P(F), k = car(F);
  return { pos: carToWorld(k, c.pos), target: carToWorld(k, c.target), fov: c.fov }; }; };
const parked = (x: number, z: number, yaw = 0, y = 0) => () => ({ x, y, z, yaw });

// ---------- medidas dos modelos do Blender (cenario.py) ----------
/** sedã: L 4,7; bancos da frente em z −0,42 + 0,35; volante (−0,38, 1,0, −0,54) inclinado 0,45; celular (0,28, 0,96, −0,71) */
export const SEDAN = { L: 4.7, W: 1.84, seatY: 0.62, seatZ: -0.07, driverX: -0.38, wheel: [-0.38, 1.0, -0.543] as V3, wheelR: 0.18, wheelTilt: 0.45,
  phone: [0.28, 0.96, -0.706] as V3, airbag: [-0.38, 0.974, -0.489] as V3, roofIn: 1.46 };
export const SPORT = { L: 5.3, W: 1.84 };
/** cidade: poste das placas, Secretaria (placar e escritório), faixa de pedestre, semáforo */
export const POLE: [number, number] = [-5.46, 3.56];
/** furadeira no espaço do carro: ponta da broca, eixo (da ponta para trás) e o cabo (onde a mão segura) */
export const DRILL = (F: number) => { const C: V3 = [-0.38, 1.0, -0.543], X: V3 = [1, 0, 0], Y: V3 = [0, Math.cos(0.45), Math.sin(0.45)], N: V3 = [0, -Math.sin(0.45), Math.cos(0.45)];
  const screw: V3 = [0, 1, 2].map((i) => C[i] + 0.0247 * X[i] + 0.0247 * Y[i] + 0.07 * N[i]) as V3, d0 = [0.62, -0.02, 0.78];
  const away = ease((F - 784) / 14), jit = F < 784 && F % 4 < 2 ? 0.0015 : 0;
  const tip: V3 = [screw[0] + 0.12 * away + jit, screw[1] - 0.1 * away, screw[2] + 0.2 * away], dir0: V3 = [d0[0], d0[1] + 0.5 * away, d0[2]];
  const l = Math.hypot(...dir0), dir: V3 = [dir0[0] / l, dir0[1] / l, dir0[2] / l];
  // "cima" da furadeira: o vertical do mundo sem a parte do eixo
  const k = dir[1], up0: V3 = [-dir[0] * k, 1 - dir[1] * k, -dir[2] * k], lu = Math.hypot(...up0), up: V3 = [up0[0] / lu, up0[1] / lu, up0[2] / lu];
  const grip: V3 = [0, 1, 2].map((i) => tip[i] + 0.19 * dir[i] - 0.075 * up[i]) as V3;
  return { tip, dir, up, grip }; };
/** ponta do espinho (m, carro): 23 cm do cubo, ao longo do eixo do volante */
export const SPIKE_TIP: V3 = [-0.38, 1.0 - 0.23 * Math.sin(0.45), -0.543 + 0.23 * Math.cos(0.45)];
export const BLITZ: [number, number] = [0.35, -0.8];
export const SEC = { x0: 10.98, zf: -28.2, FL: 3.7 };
export const PLACAR: V3 = [21.78, 5.85, -27.78];
export const OFFICE = { xa: 25.36, xb: 32.23, za: -28.52, zb: -34.4, y0: 3.72, desk: [29.1, -30.92] as [number, number], box: [26.66, -29.92] as [number, number], door: [25.4, -31.76] as [number, number] };
export const CROSSWALK_Z = -15.1;
export const SEMAFORO: V3 = [7.9, 5.6, -19.8];
/** cones do Blender (cenario.py cone()): x, z */
export const CONES: [number, number][] = [[POLE[0] + 0.7, POLE[1] - 0.5], [POLE[0] + 1.9, POLE[1] - 1.6], [-2.2, POLE[1] - 3.5]];
/** rodovia: tabuleiro a 9 m, faixas em z ±1,85 e ±5,55; pátio de batidos e outdoor no chão (z 12-40) */
export const DECK_Y = 9.0;

// ---------- marcas dos personagens (m) ----------
export const CHIEF_AT: [number, number] = [-4.85, 5.05];            // na beira da calçada, ao lado do poste (medido na referência)
export const TAXI_AT: [number, number] = [3.3, 12.0];
export const CHIEF_TAXI: [number, number] = [4.95, 13.4];           // agachado ao lado da roda traseira do táxi
export const TAXISTA_AT: [number, number] = [5.7, 10.3];
export const CROWD_TAXI = Array.from({ length: 12 }, (_, i) => [6.3 + (i % 4) * 0.75 + (i >= 8 ? 0.3 : 0), 15.8 - Math.floor(i / 4) * 1.1 - (i % 2) * 0.35] as [number, number]);
export const CROWD_SEC = Array.from({ length: 12 }, (_, i) => [24.2 + (i % 6) * 0.9 + (i >= 6 ? 0.45 : 0), -23.2 + Math.floor(i / 6) * 1.2] as [number, number]);
export const CHIEF_PLACAR: [number, number] = [19.9, -22.6];
/** rodada 2: o chefe em pé na marquise da entrada, ao lado do número do placar (cenario.py: marquise 5,0 × 1,5 m, topo a 3,71 m) */
export const MARQUISE = { x: 23.9, z: -27.3, y: 3.71, x0: 19.28, x1: 24.28, z0: -28.2, z1: -26.7 };
/** cadeira do escritório (cenario.py: mx − 0,1, mz + 0,7; assento a 0,55 m) */
export const CHAIR: [number, number] = [28.995, -30.22];
export const REPORTER_AT: [number, number] = [26.0, -31.7];
export const CHIEF_OFFICE: [number, number] = [28.4, -32.1];
export const OLD_LADY = { from: [-2.2, CROSSWALK_Z] as [number, number], steps: 12, L: 1.0, f0: 1515 };

// ---------- carros que andam ----------
const HERO_RODOVIA = (F: number): CarPose => ({ x: 46 - 1.15 * F, y: DECK_Y, z: 1.85, yaw: Math.PI / 2 });
/** gancho (rodada 2): avenida da cidade cheia, o carro azul correndo a ~80 km/h na faixa da direita */
export const HERO_AV = (F: number): CarPose => ({ x: 1.25, y: 0, z: 28 - 0.75 * F, yaw: 0 });
/** carros parados junto ao meio-fio (cena_estacionados.glb, cenario.py): x, z, comprimento */
export const PARKED: [number, number, number][] = [[-3.75, 26.0, 4.7], [-3.75, 19.5, 5.3], [-3.75, 13.0, 4.7], [-3.75, 7.0, 4.7], [-3.75, -11.0, 5.3], [3.75, 26.5, 4.7], [3.75, 20.5, 5.3], [3.75, -9.8, 4.7]];
/** o laranja vem e bate no verde parado (5 cm de folga no quadro 420): centro em −7,6 + 2,35 + 2,65 + 0,05 = −2,55 */
const ORANGE_S6 = (F: number): CarPose => ({ x: -0.6, y: 0, z: F < 420 ? -2.55 + (420 - F) * 0.72 : -2.55 + 0.3 * ease((F - 420) / 6), yaw: 0 });
const GREEN_S6 = (F: number): CarPose => ({ x: 0.2, y: 0, z: -7.6 - 0.55 * ease((F - 420) / 8), yaw: 0 });
export const TAXI_S8 = (F: number): CarPose => ({ x: TAXI_AT[0], y: 0, z: F < 570 ? TAXI_AT[1] : F < 590 ? TAXI_AT[1] - 0.5 * 0.0465 * (F - 570) ** 2 : 2.7 + 0.25 * ease((F - 590) / 5), yaw: 0 });
const WHITE_S8: CarPose = { x: 3.3, y: 0, z: -2.05, yaw: 0 };
/** carro do motorista (dia): anda na rua B, faixa da direita, para −z */
const HERO_DIA = (F: number): CarPose => { let z: number;
  if (F < 1270) z = 22 - (F - 1224) * 0.3;                                  // devagar, em dúvida
  else if (F < 1374) z = 22 - 46 * 0.3 - (F - 1270) * 0.3 - 0.25 * Math.max(0, F - 1300) * ease((F - 1300) / 30);   // airbag, depois confiante
  else z = HERO_DIA(1373.999).z - (F - 1374) * 0.5;                         // óculos (rápido)
  return { x: 2.3, y: 0, z, yaw: 0 }; };
export const HERO_FIM = (F: number): CarPose => ({ x: 2.3, y: 0, z: 18 - (F - 1635) * 0.28, yaw: 0 });   // 30 km/h ≈ 0,28 m/quadro
/** táxi que freia para a velhinha: para 0,6 m antes da faixa */
const TAXI_S20 = (F: number): CarPose => { const stop = CROSSWALK_Z + 0.6 + 4.7 / 2, z0 = stop + 9;
  return { x: 2.3, y: 0, z: lerp(z0, stop, ease((F - 1515) / 38)), yaw: 0 }; };
/** fila lenta da cidade devagar */
const slowLane = (x: number, z0: number, dir: 1 | -1, v = 0.28) => (F: number): CarPose => ({ x, y: 0, z: z0 - dir * (F - 1451) * v, yaw: dir > 0 ? 0 : Math.PI });

// ---------- os planos ----------
const RUA_S5: CarOn[] = [{ model: "carro_esporte_vermelho", at: parked(-3.3, 6.5) }, { model: "carro_esporte_laranja", at: ORANGE_S6 }, { model: "carro_seda_verde", at: GREEN_S6 }];
const A0: K = { f: 256, pos: [-7.85, 1.21, 9.84], target: [-2.85, 1.95, 0.4], fov: 43.5 };   // quadro aprovado (parada 3)
const A1: K = { f: 307, pos: [-7.2, 1.27, 8.62], target: [-2.85, 1.95, 0.4], fov: 43 };
/** dentro do carro (rodada 2): do banco do passageiro, como na referência; o motorista inteiro no banco (tronco, cinto, mãos no volante) */
const INT = (f: number, travel = false, push = 0): K => ({ f, pos: [0.42 - push * 0.06, 1.38, 0.25 - push * 0.05], target: [-0.36, 0.81, -0.36], fov: 70 - push * 3, travel });

export const SHOTS: Shot[] = [
  // 1 · gancho: rodovia elevada, carros correndo (drone acompanhando)
  { id: "s01a", f0: 0, f1: 24, place: "cidade", lojas: true, parked: true, cars: [
      { model: "carro_seda_azul_int", at: HERO_AV },
      { model: "carro_seda_amarelo_taxi", at: (F) => ({ x: 1.25, y: 0, z: 16 - 0.7 * F, yaw: 0 }) },
      { model: "carro_esporte_vermelho", at: (F) => ({ x: 1.25, y: 0, z: 39.5 - 0.78 * F, yaw: 0 }) },
      { model: "carro_esporte_laranja", at: (F) => ({ x: -0.95, y: 0, z: -14 + 0.8 * F, yaw: Math.PI }) },
      { model: "carro_seda_prata", at: (F) => ({ x: -0.95, y: 0, z: 2 + 0.75 * F, yaw: Math.PI }) },
      { model: "carro_seda_verde", at: (F) => ({ x: -0.95, y: 0, z: -30 + 0.85 * F, yaw: Math.PI }) }],
    cam: (F) => { const h = HERO_AV(F); return { pos: [h.x + 5, 9, h.z - 9], target: [h.x, 0.6, h.z + 1.5], fov: 50 }; } },
  // 1 · o motorista suando, cinto no peito; o carro bate (corte duro na batida)
  { id: "s01b", f0: 25, f1: 82, place: "cidade", lojas: true, parked: true, cars: [{ model: "carro_seda_azul_int", at: HERO_AV },
      { model: "carro_seda_amarelo_taxi", at: (F) => ({ x: 1.25, y: 0, z: 16 - 0.7 * F, yaw: 0 }) },
      { model: "carro_seda_prata", at: (F) => ({ x: -0.95, y: 0, z: 2 + 0.75 * F, yaw: Math.PI }) }],
    cam: inCar(HERO_AV, [INT(56), INT(94, false, 1.2)]), state: () => ({ espinho: true }) },
  // 1 · pátio de batidos com o outdoor da oficina
  { id: "s01c", f0: 83, f1: 161, place: "rodovia", cars: [{ model: "carro_seda_azul", at: parked(15.5, 25.5, 0.7) }],
    fx: [{ kind: "estrela", f0: 95, at: [15.2, 1.2, 27.2] }, { kind: "fumaca", f0: 95, at: [15.0, 1.0, 26.8] }],
    cam: path([{ f: 95, pos: [4.5, 1.8, 45], target: [13.5, 4.8, 20], fov: 48 }, { f: 120, pos: [5.5, 1.9, 42.5], target: [13.5, 4.8, 20], fov: 46 }]) },
  // 2-3 · voo sobre a cidade até o cruzamento do prédio verde (uma viagem contínua; entra com dissolve)
  { id: "s02", f0: 162, f1: 234, place: "cidade", fade: "branco",
    cars: [{ model: "carro_esporte_vermelho", at: parked(-3.3, 6.5) }, { model: "carro_seda_verde", at: parked(0.2, -7.6) } ],
    cam: path([{ f: 121, pos: [-55, 62, 85], target: [2, 0, -12], fov: 50 }, { f: 205, pos: [-18, 14, 32], target: [-1, 3, -8], fov: 46, travel: true },
      { ...A0, f: 255, travel: true }]) },
  // 4 · o chefe na calçada (o quadro aprovado)
  { id: "s04", f0: 235, f1: 296, place: "cidade", cars: [{ model: "carro_esporte_vermelho", at: parked(-3.3, 6.5) }, { model: "carro_seda_verde", at: parked(0.2, -7.6) }],
    cam: path([A0, A1]) },
  // 5 · as tentativas: PARE, POR FAVOR, barreira (viagens curtas entre elas)
  { id: "s05", f0: 297, f1: 396, place: "cidade", cars: RUA_S5,
    cam: path([{ ...A1, f: 308 }, { f: 322, pos: [-7.05, 1.35, 8.3], target: [-5.46, 3.1, 3.56], fov: 40, travel: true }, { f: 346, pos: [-6.9, 1.38, 8.0], target: [-5.46, 3.1, 3.56], fov: 39 },
      { f: 356, pos: [-7.0, 1.15, 7.7], target: [-5.3, 1.35, 3.56], fov: 40, travel: true }, { f: 362, pos: [-6.95, 1.15, 7.55], target: [-5.3, 1.35, 3.56], fov: 40 },
      { f: 372, pos: [-6.7, 1.3, 7.6], target: [BLITZ[0] + 0.3, 1.3, BLITZ[1]], fov: 40, travel: true }, { f: 396, pos: [-6.45, 1.32, 7.2], target: [BLITZ[0] + 0.3, 1.3, BLITZ[1]], fov: 38 }]) },
  // 6 · 1º revés: o carro laranja bate atrás dele
  { id: "s06", f0: 397, f1: 480, place: "cidade", cars: RUA_S5,
    fx: [{ kind: "estrela", f0: 420, at: [-0.6, 1.1, -5.2] }, { kind: "fumaca", f0: 420, at: [-0.6, 0.9, -4.8] }],
    cam: path([{ f: 397, pos: [-7.5, 1.25, 9.2], target: [-3.0, 1.7, 0.0], fov: 43 }, { f: 454, pos: [-6.8, 1.35, 7.6], target: [-3.6, 1.85, 0.6], fov: 37 }]) },
  // 7 · insiste: troca pneu e freio do táxi (rua do táxi, com as lojas)
  { id: "s07", f0: 481, f1: 514, place: "cidade", lojas: true, parked: true, cars: [{ model: "carro_seda_amarelo_taxi", at: parked(TAXI_AT[0], TAXI_AT[1]) }, { model: "carro_seda_branco", at: () => WHITE_S8 }],
    cam: path([{ f: 455, pos: [7.4, 0.6, 17.4], target: [4.4, 0.8, 13.2], fov: 45 }, { f: 490, pos: [7.2, 0.6, 17.0], target: [4.4, 0.8, 13.2], fov: 44 },
      { f: 499, pos: [6.6, 0.55, 16.1], target: [4.35, 0.5, 13.4], fov: 40, travel: true }, { f: 514, pos: [6.5, 0.55, 15.9], target: [4.35, 0.5, 13.4], fov: 40 },
      { f: 522, pos: [6.5, 0.75, 15.6], target: [4.6, 0.85, 13.3], fov: 38, travel: true }, { f: 535, pos: [6.4, 0.78, 15.4], target: [4.6, 0.85, 13.3], fov: 37 }]) },
  // 8 · zombaria 1 + 2º revés: a calçada ri; o táxi sai e bate no carro branco
  { id: "s08", f0: 515, f1: 631, place: "cidade", lojas: true, parked: true, cars: [{ model: "carro_seda_amarelo_taxi_int", at: TAXI_S8 }, { model: "carro_seda_branco", at: () => WHITE_S8 }],
    fx: [{ kind: "estrela", f0: 590, at: [3.3, 1.1, 0.4] }, { kind: "fumaca", f0: 590, at: [3.3, 0.9, 0.7] }],
    cam: path([{ f: 536, pos: [-2.6, 2.3, 21.0], target: [6.6, 1.1, 12.0], fov: 46 }, { f: 568, pos: [-2.4, 2.25, 20.2], target: [6.6, 1.1, 12.0], fov: 45 },
      { f: 584, pos: [-2.2, 2.1, 9.5], target: [3.3, 1.0, -1.0], fov: 42, travel: true }, { f: 611, pos: [-2.0, 2.0, 8.6], target: [3.3, 1.0, -1.0], fov: 40 }]) },
  // 9 · virada (noite): o chefe empurra o carrinho de ferramentas pela calçada das lojas fechadas
  { id: "s09", f0: 632, f1: 706, place: "cidade", night: true, lojas: true, parked: true, cars: [],
    props: [{ model: "carrinho", at: (F) => cartAt(F) }],
    cam: (F) => { const z = chiefCartZ(F); return { pos: [3.6 + 0.004 * (F - 612), 1.2, z + 2.9], target: [6.3, 1.0, z - 0.6], fov: 46 }; } },
  // 10 · a ideia: atravessa o vidro do carro; espinho parafusado no centro do volante; suor, depois o sorriso
  { id: "s10", f0: 707, f1: 825, place: "cidade", night: true, lojas: true, parked: true, drill: true, cars: [{ model: "carro_seda_azul_int", at: parked(3.3, 4.0) }],
    cam: inCar(parked(3.3, 4.0), [{ f: 695, pos: [-0.25, 1.45, -5.6], target: [-0.38, 1.1, -0.3], fov: 50 }, { f: 718, pos: [-0.25, 1.4, -4.9], target: [-0.38, 1.1, -0.3], fov: 50 },
      { f: 736, pos: [0.0, 1.2, -0.84], target: [-0.38, 1.05, -0.4], fov: 56, travel: true }, { f: 741, pos: [0.04, 1.18, -0.8], target: [-0.38, 1.05, -0.4], fov: 56 },
      { f: 750, pos: [0.42, 1.13, -0.66], target: [-0.38, 1.04, -0.4], fov: 46, travel: true }, { f: 782, pos: [0.4, 1.13, -0.6], target: [-0.38, 1.05, -0.36], fov: 44 },
      { f: 796, pos: INT(796).pos, target: INT(796).target, fov: 58, travel: true }, { ...INT(825, false, 0.6) }]),
    state: () => ({ espinho: true }) },
  // 11 · zombaria 2 (manhã): escritório, caixa de espinhos; pela persiana, a multidão protestando lá embaixo
  { id: "s11", f0: 826, f1: 924, place: "cidade", cars: [{ model: "carro_seda_verde", at: parked(0.2, -7.6) }],
    props: [{ model: "cartazes", at: () => ({ x: 25.0, y: CURB_H, z: -22.2, yaw: 0 }) }],
    cam: path([{ f: 826, pos: [31.6, 5.3, -33.7], target: [26.7, 4.0, -29.9], fov: 50 }, { f: 862, pos: [31.2, 5.25, -33.2], target: [26.7, 4.0, -29.9], fov: 49 },
      { f: 884, pos: [27.77, 5.6, -29.25], target: [27.4, 1.0, -22.6], fov: 50, travel: true }, { f: 924, pos: [27.77, 5.6, -29.05], target: [27.3, 1.0, -22.4], fov: 46 }]),
    state: () => ({ escritorio: true }) },
  // 12 · a repórter na porta: "O senhor enlouqueceu?"
  { id: "s12", f0: 925, f1: 942, place: "cidade", cars: [], props: [{ model: "microfone", at: () => ({ x: 0, y: -50, z: 0, yaw: 0 }) }],
    cam: path([{ f: 925, pos: [29.8, 5.05, -30.5], target: [26.0, 4.85, -31.7], fov: 42 }, { f: 959, pos: [29.4, 5.0, -30.7], target: [26.0, 4.85, -31.7], fov: 40 }]),
    state: () => ({ escritorio: true }) },
  // 13 · a resposta: o chefe toma um gole de café, calmo
  { id: "s13", f0: 943, f1: 986, place: "cidade", cars: [],
    cam: path([{ f: 960, pos: [29.2, 5.15, -29.2], target: [28.4, 4.95, -32.1], fov: 40 }, { f: 1003, pos: [29.0, 5.1, -29.7], target: [28.4, 4.95, -32.1], fov: 36 }]),
    state: () => ({ escritorio: true }) },
  // 14 · falso fim: o placar gigante parado no zero, com teia e ninho; o chefe sério embaixo
  { id: "s14", f0: 987, f1: 1143, place: "cidade", cars: [{ model: "carro_seda_verde", at: parked(0.2, -7.6) }],
    cam: path([{ f: 1004, pos: [16.8, 0.8, -16.4], target: [20.4, 2.6, -26.5], fov: 46 }, { f: 1040, pos: [17.2, 0.85, -17.0], target: [20.6, 2.9, -26.5], fov: 45 },
      { f: 1062, pos: [18.6, 1.3, -18.6], target: [21.6, 5.5, -27.6], fov: 40, travel: true }, { f: 1138, pos: [19.0, 1.4, -19.4], target: [21.7, 5.6, -27.7], fov: 38 }]),
    state: () => ({ placar: "0", teia: true }) },
  // 15 · escalada: vira 1, salta para 15, chega em 30 (viagem lateral pela fachada)
  { id: "s15", f0: 1144, f1: 1220, place: "cidade", cars: [{ model: "carro_seda_verde", at: parked(0.2, -7.6) }],
    cam: path([{ f: 1139, pos: [16.6, 1.2, -18.4], target: [21.6, 5.0, -27.7], fov: 42 }, { f: 1223, pos: [25.8, 1.3, -18.2], target: [21.9, 5.2, -27.7], fov: 42 }]),
    state: (F) => ({ placar: F < 1157 ? "0" : F < 1181 ? "1" : F < 1209 ? "15" : "30", teia: F < 1157 }) },
  // 16 · "Mas por quê?": o motorista no carro, em dúvida (airbag no volante, sem espinho)
  { id: "s16", f0: 1221, f1: 1246, place: "cidade", cars: [{ model: "carro_seda_azul_int", at: HERO_DIA }], cam: inCar(HERO_DIA, [INT(1224), INT(1248, false, 0.5)]),
    state: () => ({ airbag: 1 }) },
  // 17 · o airbag estoura na cara; depois dirige confiante e rápido
  { id: "s17", f0: 1247, f1: 1344, place: "cidade", cars: [{ model: "carro_seda_azul_int", at: HERO_DIA }],
    cam: inCar(HERO_DIA, [INT(1249, false, 0.5), INT(1290, false, 1.2), { f: 1302, pos: [0.25, 1.25, -0.75], target: [-0.38, 1.2, -0.1], fov: 62, travel: true }, { f: 1373, pos: [0.22, 1.25, -0.68], target: [-0.38, 1.2, -0.1], fov: 60 }]),
    state: (F) => ({ airbag: F < 1266 ? 1 : F < 1300 ? 1 + 10 * ease((F - 1266) / 3) : Math.max(1, 11 - 10 * ease((F - 1300) / 8)) }) },
  // 18 · "criança de capacete": dirige rápido, os óculos escuros descendo sozinhos
  { id: "s18", f0: 1345, f1: 1418, place: "cidade", cars: [{ model: "carro_seda_azul_int", at: HERO_DIA }],
    cam: inCar(HERO_DIA, [{ f: 1374, pos: [0.22, 1.25, -0.68], target: [-0.38, 1.2, -0.1], fov: 60 }, { f: 1392, pos: [0.3, 1.24, -0.62], target: [-0.38, 1.25, -0.08], fov: 52 }, { f: 1450, pos: [0.22, 1.24, -0.55], target: [-0.38, 1.25, -0.08], fov: 46 }]),
    state: () => ({ airbag: 1 }) },
  // 19 · clímax: a cidade devagar, placa de 30, carros em fila lenta
  { id: "s19", f0: 1419, f1: 1500, place: "cidade", lojas: true,
    cars: [{ model: "carro_seda_branco", at: slowLane(2.3, -2, 1) }, { model: "carro_seda_amarelo_taxi", at: slowLane(2.3, 4.5, 1) }, { model: "carro_seda_prata", at: slowLane(2.3, 11, 1) },
      { model: "carro_esporte_laranja", at: slowLane(-2.3, -24, -1) }, { model: "carro_seda_verde", at: slowLane(-2.3, -31, -1) }],
    cam: path([{ f: 1451, pos: [6.0, 0.85, -5.0], target: [3.2, 1.5, -13.5], fov: 44 }, { f: 1514, pos: [5.7, 0.95, -7.6], target: [3.0, 1.5, -14.5], fov: 44 }]) },
  // 20 · prova: o táxi freia para a velhinha na faixa; o sinal vermelho volta a ser respeitado
  { id: "s20", f0: 1501, f1: 1655, place: "cidade", lojas: true,
    cars: [{ model: "carro_seda_amarelo_taxi", at: TAXI_S20 }, { model: "carro_seda_branco", at: (F) => { const t = TAXI_S20(F); return { ...t, z: t.z + 6.0 }; } },
      { model: "carro_seda_prata", at: (F) => { const t = TAXI_S20(F); return { ...t, z: t.z + 12.0 }; } }],
    cam: path([{ f: 1515, pos: [6.0, 0.8, -7.0], target: [1.5, 1.0, -15.6], fov: 44 }, { f: 1566, pos: [5.9, 0.82, -7.6], target: [1.5, 1.0, -15.6], fov: 43 },
      { f: 1590, pos: [5.2, 1.2, -10.5], target: [SEMAFORO[0], 5.0, SEMAFORO[2]], fov: 42, travel: true }, { f: 1634, pos: [5.1, 1.25, -11.0], target: [SEMAFORO[0], 5.1, SEMAFORO[2]], fov: 40 }]),
    state: () => ({ semaforo: "vermelho" }) },
  // 21 · o celular no painel apitando sem parar
  { id: "s21", f0: 1656, f1: 1697, place: "cidade", lojas: true, cars: [{ model: "carro_seda_azul_int", at: HERO_FIM }],
    cam: inCar(HERO_FIM, [{ f: 1635, pos: [0.1, 1.14, -0.43], target: [0.28, 0.96, -0.706], fov: 42 }, { f: 1700, pos: [0.16, 1.09, -0.52], target: [0.28, 0.96, -0.706], fov: 38 }]),
    state: (F) => ({ espinho: true, celular: F < 1654 ? 0 : F < 1664 ? 1 : F < 1674 ? 2 : 3 }) },
  // 22 · última imagem: suando, bravo, não solta o volante; a câmera sai do carro e ele vai embora a 30 por hora
  { id: "s22", f0: 1698, f1: 1822, place: "cidade", lojas: true, cars: [{ model: "carro_seda_azul_int", at: HERO_FIM }],
    cam: (F) => { if (F <= 1776) return inCar(HERO_FIM, [INT(1701), INT(1748, false, 1.0), { f: 1762, pos: [0.36, 1.36, -0.5], target: [-0.38, 1.15, -0.2], fov: 55, travel: true },
        { f: 1776, pos: [1.1, 1.3, -0.3], target: [-0.38, 1.04, -0.4], fov: 52, travel: true }])(F);
      const c0 = HERO_FIM(1776), p0 = carToWorld(c0, [1.1, 1.3, -0.3]), end = carToWorld(c0, [2.4, 2.0, 7.5]), t = ease((F - 1776) / 24), c = HERO_FIM(F);
      return { pos: lerp3(p0, end, t), target: lerp3(carToWorld(c0, [-0.38, 1.1, -0.4]), carToWorld(c, [0, 0.9, -1.0]), t), fov: lerp(52, 46, t) }; },
    state: () => ({ espinho: true, celular: 3 }) },
];
/** o chefe empurrando o carrinho (s09): 6 passos para −z; o carrinho anda junto com o quadril */
export const CART_WALK: StepPlan = { f0: 618, origin: [m2D(6.3), m2D(15.0)], heading: Math.PI, L: 1.35, width: 0.17, steps: 6, height: 1.21, drop: 0.1 };
export const chiefCartZ = (F: number) => stepWalk(CART_WALK, F).hips[2] * D_SCALE;
export const cartAt = (F: number): CarPose => ({ x: 6.3, y: CURB_H, z: chiefCartZ(F) - 0.85, yaw: Math.PI });
export const shotAt = (F: number) => SHOTS.find((s) => F >= s.f0 && F <= s.f1) ?? SHOTS[SHOTS.length - 1];
/** onde está o carro de um modelo no plano (ou undefined) */
export const carOf = (s: Shot, model: string, F: number) => s.cars.find((c) => c.model === model)?.at(F);
// ---------- câmera = a da referência, trecho por trecho (ritmo_referencia.json) ----------
/** cada trecho medido na referência (plano lento ou viagem rápida, com seus cortes) tem a MESMA duração e o MESMO movimento aqui:
 * plano lento = enquadramento + aproximação (zoom ‰/quadro) + deslocamento (tx, ty px/quadro em 1080) medidos;
 * viagem = vai do fim do trecho anterior ao começo do seguinte (acelera e freia) no tempo medido; corte seco só onde a referência corta. */
export type Seg = { i: number; a: number; b: number; tipo: "lento" | "viagem"; corte: boolean; flow: number; zoom: number; tx: number; ty: number; ref: [number, number] };
export const SEGS = (RITMO as unknown as { trechos: Seg[] }).trechos;
type Anchor = (F: number) => CarPose;
/** enquadramento: amostra da câmera escrita de um plano (e o carro a que ela está presa), ou explícito */
type Frm = { shot: string; f: number } | { pos: V3; target: V3; fov: number; anchor?: Anchor };
const anchorOf: Record<string, Anchor> = { s01a: HERO_AV, s01b: HERO_AV, s09: (F) => cartAt(F), s16: HERO_DIA, s17: HERO_DIA, s18: HERO_DIA, s21: HERO_FIM, s22: HERO_FIM };
const toCar = (c: CarPose, p: V3): V3 => { const s = Math.sin(c.yaw), co = Math.cos(c.yaw), x = p[0] - c.x, z = p[2] - c.z; return [x * co - z * s, p[1] - c.y, x * s + z * co]; };
const FINAL_C = HERO_FIM(1800);
const CAR10 = parked(3.3, 4.0), WIDE = (dx: number, z: number, y: number, fov: number, tx = 0): Frm => ({ pos: [PLACAR[0] + dx, y, z], target: [PLACAR[0] + 0.25 + tx, 5.35, PLACAR[2]], fov });
export const FRAMING: Record<number, Frm> = {
  /* 0: avenida cheia, câmera alta atrás do carro azul (rodada 2) */ 0: { pos: [3.6, 8.2, 10.5], target: [0, 0.4, -7], fov: 50, anchor: HERO_AV }, 2: { shot: "s01b", f: 56 }, 4: { shot: "s01c", f: 95 }, 6: { shot: "s02", f: 205 }, 8: { pos: [-11.2, 1.6, 7.8], target: [-4.0, 1.25, 4.4], fov: 42 },
  10: { pos: [-8.3, 1.85, 11.0], target: [-5.0, 1.5, 4.4], fov: 44 }, 12: { pos: [-10.6, 1.2, 15.0], target: [-3.4, 0.6, 0.6], fov: 46 },
  14: { shot: "s07", f: 505 }, 16: { shot: "s08", f: 540 }, 18: { shot: "s08", f: 590 },
  20: { shot: "s09", f: 652 },
  /* 24-28: o espinho de perto (rodada 2): a furadeira parafusando, o aço brilhando no centro do volante, apontado para o peito */
  24: { pos: [0.3, 1.4, 0.15], target: [-0.38, 0.87, -0.42], fov: 74, anchor: CAR10 }, 26: { pos: [0.5, 1.32, -0.25], target: [-0.38, 0.9, -0.3], fov: 74, anchor: CAR10 },
  28: { pos: [0.42, 1.38, 0.25], target: [-0.36, 0.86, -0.36], fov: 70, anchor: CAR10 },
  /* 29: o chefe na cadeira com a caneca; pela persiana, lá embaixo, a multidão */ 29: { pos: [29.15, 6.6, -34.05], target: [29.0, 4.85, -29.4], fov: 52 },
  30: { pos: [27.5, 4.6, -26.6], target: [27.0, 0.9, -22.6], fov: 50 }, 32: { pos: [29.8, 5.05, -30.5], target: [26.0, 4.68, -31.7], fov: 42 }, 33: { pos: [29.3, 5.9, -33.4], target: [29.0, 5.0, -30.3], fov: 40 },
  /* 37-45: o placar inteiro, o chefe na marquise ao lado (rodada 2) */
  37: WIDE(0.0, -12.0, 5.4, 54), 39: WIDE(-1.0, -6.0, 5.8, 54, -0.3), 41: WIDE(1.0, -12.8, 5.2, 54, 0.3), 43: WIDE(0.8, -14.0, 5.2, 54, 0.25), 45: WIDE(-1.0, -5.5, 5.8, 54, -0.3),
  47: { shot: "s16", f: 1224 }, 49: { shot: "s17", f: 1260 },
  54: { pos: [2.5, 1.3, -7.2], target: [0.2, 0.85, 0], fov: 44, anchor: HERO_DIA }, 55: { pos: [0.4, 1.38, 0.22], target: [-0.36, 0.83, -0.4], fov: 68, anchor: HERO_DIA }, 56: { shot: "s19", f: 1451 },
  62: { pos: [4.2, 1.5, -24.5], target: [1.6, 0.85, -15.4], fov: 46 }, 64: { shot: "s20", f: 1600 },
  /* 66: o celular no painel, dentro do carro (o relógio 08:30 é a tela dele) */ 66: { pos: [0.29, 1.1, -0.36], target: [0.28, 0.955, -0.71], fov: 46, anchor: HERO_FIM }, 68: { shot: "s22", f: 1715 },
  70: { pos: carToWorld(FINAL_C, [2.4, 2.0, 7.5]), target: carToWorld(FINAL_C, [0, 0.9, -1.0]), fov: 46 },
};
/** trocas de lugar = DISSOLVE, como na referência (ela não voa de um lugar ao outro: funde as imagens, cada uma com seu movimento lento).
 * A imagem que sai continua o movimento medido do trecho; a que entra começa no enquadramento do trecho seguinte. */
export const DISSOLVE_SEGS = new Set([3, 13, 15, 17, 19, 23, 36, 46, 53, 63, 65, 69]);
export type Dis = { a: number; b: number; from: Shot; to: Shot; camA: (F: number) => Cam; camB: (F: number) => Cam };
const DIS_BY_SEG = new Map<number, Dis>();
/** a passagem da noite para a manhã (fim do trecho 28 → trecho 29) */
let DIS_MANHA: Dis;
/** viagens que atravessam um vidro: passam por este ponto (no espaço do carro, ou do mundo), na fração "at" do caminho */
const WSHIELD: V3 = [-0.1, 1.3, -2.6], WINDOW_P: V3 = [1.1, 1.3, -0.3];
export const VIA: Record<number, { p: V3; anchor?: Anchor; at: number; t?: V3 }> = {
  1: { p: [0.25, 1.5, 1.7], anchor: HERO_AV, at: 0.7 },
  36: { p: [27.7, 5.3, -28.8], at: 0.25 },
  /* placar: chicote entre os planos parados (o placar inteiro nos planos; na viagem rápida ele passa) */
  40: { p: [PLACAR[0] - 3.0, 6.4, -10.0], at: 0.5, t: [PLACAR[0] - 7.5, 4.2, PLACAR[2] + 2] }, 44: { p: [PLACAR[0] + 3.0, 6.4, -9.0], at: 0.5, t: [PLACAR[0] + 7.5, 4.2, PLACAR[2] + 2] }, 46: { p: WSHIELD, anchor: HERO_DIA, at: 0.75 }, 53: { p: WINDOW_P, anchor: HERO_DIA, at: 0.3 },
  65: { p: [0.3, 1.25, -2.4], anchor: HERO_FIM, at: 0.7 }, 69: { p: WINDOW_P, anchor: HERO_FIM, at: 0.25 },
};
type CamA = { pos: V3; target: V3; fov: number; anchor?: Anchor };
const shotById = (id: string) => SHOTS.find((s) => s.id === id)!;
const frmAt = (fr: Frm, F: number): Cam => { if ("shot" in fr) { const s = shotById(fr.shot), c = s.cam(fr.f), an = anchorOf[fr.shot];
    if (!an) return c; const k0 = an(fr.f), k = an(F); return { pos: carToWorld(k, toCar(k0, c.pos)), target: carToWorld(k, toCar(k0, c.target)), fov: c.fov }; }
  if (!fr.anchor) return { pos: fr.pos, target: fr.target, fov: fr.fov };
  const k = fr.anchor(F); return { pos: carToWorld(k, fr.pos), target: carToWorld(k, fr.target), fov: fr.fov }; };
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const norm = (a: V3): V3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
/** o movimento medido de um trecho aplicado a uma câmera por n quadros: aproxima (zoom), desliza (tx, ty) */
const moved = (c: Cam, s: Seg, n: number): Cam => { if (n === 0) return c;   // n < 0: o mesmo movimento, antes de começar
  const fwd = norm(sub(c.target, c.pos)), right = norm(cross(fwd, [0, 1, 0])), up = cross(right, fwd), d0 = len(sub(c.target, c.pos));
  const z = s.zoom / 1000, r = 1 / (1 + z), dn = d0 * Math.pow(r, n), sumD = Math.abs(1 - r) < 1e-9 ? d0 * n : d0 * (1 - Math.pow(r, n)) / (1 - r);
  // direção do deslize = a medida (tx, ty sem a parte do zoom); tamanho = o fluxo medido menos o do zoom (mínimo 0,7 px: nunca parado)
  const fpx = 960 / Math.tan((c.fov * Math.PI) / 360), dx0 = s.tx + z * 540, dy0 = s.ty + z * 960, l0 = Math.hypot(dx0, dy0);
  const T = Math.max(0.7, Math.sqrt(Math.max(0, s.flow * s.flow - (z * 549) ** 2))), dx = l0 > 1e-6 ? (dx0 / l0) * T : T, dy = l0 > 1e-6 ? (dy0 / l0) * T : 0;
  const shift = add(add([0, 0, 0], right, (-dx * sumD) / fpx), up, (dy * sumD) / fpx);
  const target = add(c.target, shift), pos = add(target, fwd, -dn); return { pos, target, fov: c.fov }; };
const lerpCam = (a: Cam, b: Cam, t: number): Cam => ({ pos: lerp3(a.pos, b.pos, t), target: lerp3(a.target, b.target, t), fov: lerp(a.fov, b.fov, t) });
const placeAt = (F: number) => shotAt(F).place;
/** câmera no começo (n = 0) de um trecho, avaliada no quadro F (o carro a que está presa continua andando) */
const segStart = (k: number, F: number): Cam => { const fr = FRAMING[k]; if (fr) return frmAt(fr, F); return segEnd(k - 1, F); };
const segEnd = (k: number, F: number): Cam => segCam(k, F, SEGS[k].b - SEGS[k].a);
const blends = (k: number) => { const s = SEGS[k], nx = SEGS[k + 1]; return !DISSOLVE_SEGS.has(k) && s.tipo === "viagem" && !s.corte && !FRAMING[k] && !!nx && !!FRAMING[k + 1] && !nx.corte; };
const segCam = (k: number, F: number, n: number): Cam => { const s = SEGS[k];
  const d = DIS_BY_SEG.get(k); if (d) return F - d.a < (d.b - d.a + 1) / 2 ? d.camA(F) : d.camB(F);
  if (k === 28 && F >= DIS_MANHA.a) return F - DIS_MANHA.a < 6 ? DIS_MANHA.camA(F) : DIS_MANHA.camB(F);
  if (!blends(k)) return moved(segStart(k, F), s, n);
  const A = segEnd(k - 1, F), B = frmAt(FRAMING[k + 1], F), t = ease((n + 1) / (s.b - s.a + 1)), v = VIA[k];
  if (placeAt(s.a) !== placeAt(s.b + 1)) {   // troca de lugar (rodovia → cidade): sobe e sai, entra de cima (clarão no meio)
    const lift = (c: Cam, k2: number): Cam => ({ pos: add(add(c.pos, norm(sub(c.target, c.pos)), -k2 * 90), [0, 1, 0], k2 * 100), target: c.target, fov: c.fov });
    return t < 0.5 ? lift(A, ease(t * 2)) : lift(B, 1 - ease(t * 2 - 1)); }
  if (v) { const k0 = v.anchor ? v.anchor(F) : undefined, p = k0 ? carToWorld(k0, v.p) : v.p, mid: Cam = { pos: p, target: v.t ?? lerp3(A.target, B.target, v.at), fov: lerp(A.fov, B.fov, v.at) };
    return t < v.at ? lerpCam(A, mid, t / v.at) : lerpCam(mid, B, (t - v.at) / (1 - v.at)); }
  return lerpCam(A, B, t); };
for (const k of DISSOLVE_SEGS) { const s = SEGS[k];
  DIS_BY_SEG.set(k, { a: s.a, b: s.b, from: shotAt(s.a - 1), to: shotAt(s.b + 1), camA: (F) => moved(segEnd(k - 1, F), s, F - s.a + 1), camB: (F) => moved(frmAt(FRAMING[k + 1], F), SEGS[k + 1], F - s.b - 1) }); }
DIS_MANHA = { a: 814, b: 825, from: shotAt(813), to: shotAt(826), camA: (F) => moved(segStart(28, F), SEGS[28], F - SEGS[28].a), camB: (F) => moved(frmAt(FRAMING[29], F), SEGS[29], F - 826) };
export const DISSOLVES: Dis[] = [...DIS_BY_SEG.values(), DIS_MANHA].sort((a, b) => a.a - b.a);
export const dissolveAt = (F: number) => DISSOLVES.find((d) => F >= d.a && F <= d.b);
/** o que cada camada desenha no quadro F: a camada 0 sempre; a 1 só no dissolve (a imagem que entra, com sua opacidade) */
export const viewAt = (F: number, layer: 0 | 1): { shot: Shot; cam: Cam; alpha: number } | null => { const d = dissolveAt(F);
  if (!d) return layer ? null : { shot: shotAt(F), cam: camAt(F), alpha: 1 };
  return layer === 0 ? { shot: d.from, cam: d.camA(F), alpha: 1 } : { shot: d.to, cam: d.camB(F), alpha: ease((F - d.a + 1) / (d.b - d.a + 2)) }; };
export const dissolveOfSeg = (k: number) => DIS_BY_SEG.get(k);
export const segAt = (F: number) => SEGS.find((s) => F >= s.a && F <= s.b) ?? SEGS[SEGS.length - 1];
export const camAt = (F: number): Cam => { const s = segAt(F); return segCam(s.i, F, F - s.a); };
/** cortes secos: os da referência, mais as trocas cobertas por clarão ou dissolve (rodovia → cidade, noite, manhã) */
const inTravel = (F: number) => { const g = segAt(F); return g.tipo === "viagem" && !g.corte; };
export const CUTS = [...SEGS.filter((s) => s.corte).map((s) => s.a), ...SHOTS.filter((s) => s.fade && !inTravel(s.f0)).map((s) => s.f0)].sort((a, b) => a - b);
/** viagens rápidas (o verificador não conta salto dentro delas) */
export const SWEEPS = [...SEGS.filter((s) => s.tipo === "viagem" && !s.corte).map((s) => ({ f0: s.a - 1, f1: s.b })), { f0: DIS_MANHA.a - 1, f1: DIS_MANHA.b }];
/** o carro a que a câmera do trecho está presa (para medir o fluxo como a referência mede: o interior parado, não a rua passando) */
const frmAnchor = (fr: Frm): Anchor | undefined => ("shot" in fr ? anchorOf[fr.shot] : fr.anchor);
export const segAnchor = (k: number): Anchor | undefined => { const fr = FRAMING[k]; if (fr) return frmAnchor(fr);
  if (blends(k)) { const a = segAnchor(k - 1), b = frmAnchor(FRAMING[k + 1]); return a === b ? a : undefined; } return k > 0 ? segAnchor(k - 1) : undefined; };
export { toCar };
export const stateAt = (F: number, shot: Shot = shotAt(F)): State => ({ placar: "0", teia: true, espinho: false, airbag: 1, celular: 0, semaforo: "verde", ...(shot.state?.(F) ?? {}) });
