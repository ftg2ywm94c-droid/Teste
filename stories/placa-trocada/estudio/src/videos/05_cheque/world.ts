// Mundo de "Ele pagou todas as contas e não gastou um centavo": dados puros, usados pela cena, encenação e checks.
// x: padaria -9,6..-4,1 | restaurante -4,1..4,1 | alfaiate 4,1..9,6 | parede dos gatos 9,6..14,4 | carros 14,4..22,4 | banco 22,4..30,4 | rua lateral 30,4..36
// z: fachadas 4,12 | calçada 4,2..8,3 | rua 8,3..18,1
export type V3 = [number, number, number];
export type Box = [number, number, number, number, number, number, string];
export const FZ = 4.12, REST: [number, number] = [-4.1, 4.1], MUR: [number, number] = [9.6, 14.4], LOJA: [number, number] = [14.4, 22.4], BANCO: [number, number] = [22.4, 30.4], RUA: [number, number] = [30.4, 36], PORTA_B = 26.4;
export const VAO: [number, number] = [-3.6, 1.7];            // boca aberta do restaurante
export const PAR = 3.3;                                       // altura das paredes do restaurante
export const MESA: V3 = [-0.9, 0.56, 1.75], MESA_R = 0.72;
export const M_REST: V3 = [2.75, 1.62, FZ + 0.09], M_ALF: V3 = [8.35, 1.62, FZ + 0.2], M_CAR: V3 = [16.2, 1.7, FZ - 0.12];   // centro das molduras das três lojas
export const CARRO: V3 = [19.7, 0, 9.6];
/** cheque: assinatura e gato como linhas, em coordenadas 0..1 do papel (x para a direita, y para baixo). A ponta da caneta anda por aqui. */
type P = [number, number];
const el = (cx: number, cy: number, rx: number, ry: number, a0 = 0, a1 = 2 * Math.PI, n = 28): P[] => Array.from({length: n + 1}, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)] as P; });
const AS = Array.from({length: 90}, (_, i): P => { const u = i / 89; return [0.07 + 0.4 * u + 0.018 * Math.sin(u * 40), 0.77 - 0.03 * u + 0.085 * Math.cos(u * 40) * (1 - 0.7 * u)]; });
const CX = 0.775, CY = 0.44, K = 0.5;                        // papel 2:1, então x encolhe pela metade
const x = (v: number) => CX + v * K;
export const TRACOS: P[][] = [AS,
  [...el(CX, CY, 0.27 * K, 0.23, -2.55, -7.02, 44)] as P[],   // cabeça (aberta em cima, entre as orelhas)
  [[x(-0.225), CY - 0.128], [x(-0.235), CY - 0.33], [x(-0.075), CY - 0.222]], [[x(0.075), CY - 0.222], [x(0.235), CY - 0.33], [x(0.2), CY - 0.155]], [[x(-0.09), CY - 0.22], [x(0.09), CY - 0.22]],
  el(x(-0.1), CY - 0.03, 0.02 * K, 0.035), el(x(0.1), CY - 0.03, 0.02 * K, 0.035),
  [[x(-0.03), CY + 0.05], [x(0.03), CY + 0.05], [x(0), CY + 0.085], [x(-0.03), CY + 0.05]], [...el(x(-0.045), CY + 0.085, 0.045 * K, 0.045, Math.PI, 0, 10), ...el(x(0.045), CY + 0.085, 0.045 * K, 0.045, Math.PI, 0, 10)] as P[],
  [[x(-0.15), CY + 0.05], [x(-0.39), CY + 0.01]], [[x(-0.15), CY + 0.085], [x(-0.39), CY + 0.1]], [[x(0.15), CY + 0.05], [x(0.39), CY + 0.01]], [[x(0.15), CY + 0.085], [x(0.39), CY + 0.1]],
  [...el(CX, CY + 0.47, 0.2 * K, 0.27, -2.4, -Math.PI, 6), [x(-0.2), 0.93], [x(0.2), 0.93], ...el(CX, CY + 0.47, 0.2 * K, 0.27, 0, -0.75, 6)] as P[],
  [[x(0.2), 0.9], [x(0.33), 0.9], [x(0.39), 0.8], [x(0.35), 0.7], [x(0.4), 0.64]]];
const CMP = TRACOS.map((t) => t.reduce((s, p, i) => (i ? s + Math.hypot((p[0] - t[i - 1][0]) * 2, p[1] - t[i - 1][1]) : 0), 0));
export const FIM_ASS = 0.3;                                   // fração do desenho em que termina a assinatura
const UA = (i: number): [number, number] => { if (i === 0) return [0, FIM_ASS]; const T = CMP.slice(1).reduce((a, b) => a + b, 0); let s = 0; for (let k = 1; k < i; k++) s += CMP[k]; return [FIM_ASS + (1 - FIM_ASS) * s / T, FIM_ASS + (1 - FIM_ASS) * (s + CMP[i]) / T]; };
/** traços visíveis com o desenho em u (0..1) e a posição da ponta da caneta */
export function desenho(u: number): {t: P[][]; ponta: P} { const o: P[][] = []; let q: P = TRACOS[0][0];
  TRACOS.forEach((t, i) => { const [a, b] = UA(i); if (u <= a) return; const k = Math.min(1, (u - a) / (b - a)), alvo = CMP[i] * k, r: P[] = [t[0]]; let s = 0; for (let j = 1; j < t.length; j++) { const d = Math.hypot((t[j][0] - t[j - 1][0]) * 2, t[j][1] - t[j - 1][1]); if (s + d >= alvo - 1e-9) { const v = d ? (alvo - s) / d : 1; r.push([t[j - 1][0] + (t[j][0] - t[j - 1][0]) * v, t[j - 1][1] + (t[j][1] - t[j - 1][1]) * v]); break; } r.push(t[j]); s += d; } o.push(r); q = r[r.length - 1]; });
  return {t: o, ponta: q}; }
/** fila: sai da porta do banco, vai até a esquina e entra na rua lateral. Lugar i (0..46) + direção para a frente da fila */
export const PASSO = 0.56, QZ = 6.0, QX = 31.35;
export function lugar(i: number): {p: V3; dir: [number, number]} { const d = i * PASSO, a = QX - PORTA_B - 0.5; if (d <= a) return {p: [PORTA_B + 0.5 + d, 0, QZ], dir: [-1, 0]}; return {p: [QX, 0, QZ - (d - a)], dir: [0, 1]}; }
export const N = 47;
/** molduras na parede dos gatos: 5 x 10 menos três = 47 */
export const QUADROS: V3[] = Array.from({length: 47}, (_, i): V3 => [MUR[0] + 0.52 + (i % 5) * 0.94 + (i > 44 ? 0.94 : 0), 1.0 + Math.floor(i / 5) * 0.62, FZ + 0.06]);
