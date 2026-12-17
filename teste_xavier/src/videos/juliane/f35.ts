// Vídeo 35 "Ela caiu três mil metros presa na cadeira" (canal E se?, pt; história real, selo FICÇÃO • FATOS REAIS; roteiros/35_juliane.md;
// storyboard v2/ep35/storyboard.md). Tempos da narração aprovada (narracao/35_vozes/N1_palavras.json, 63,7 s; o vídeo fecha em 64,77 s).
// Quatro lugares no mundo, referencial local em metros (y para cima, a frente do avião em −z):
//   S (origem)  : o céu da tempestade e o tapete de copas da Amazônia (topo das copas em y ≈ 0..9). O avião voa a y = 300 rumo a −z.
//   C (x=1000)  : a cabine (casco do Blender, piso em y = 0, de z = +6 a −6); a fileira dela é a primeira, logo atrás da divisória.
//   F (x=2000)  : o chão da mata onde ela cai (troncos, raízes, folhas, cipós; copas a 12–26 m). A fileira cai em [0.6, 0, 0.2].
//   R (x=3000)  : o riacho (corre para −z, eixo x = rx(z)), a lembrança do pai rio acima, a noite na margem e a cabana dos lenhadores.
// Regras: rosto da Juliane nunca de perfil; nada de corpos nem sangue; a mãe só aparece dentro do avião, antes do rasgo.
export const FPS = 30;
export const TOTAL35 = Math.round(64.77 * FPS);
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const crs = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a: V3): V3 => { const L = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / L, a[1] / L, a[2] / L]; };
const hash = (k: number) => { const x = Math.sin(k * 127.1) * 43758.5453; return x - Math.floor(x); };

/** marcos da narração (s), já com as pausas */
export const N = {
  raio: 0.16, meio: 1.82, caiu: 2.44, cadeira: 4.38, sobreviveu: 5.02, juliane: 5.82, mae: 10.04, quando: 10.67, tempestade: 11.03, amazonia: 12.75,
  fuselagem: 13.5, abriu: 14.37, fileiras: 15.34, sugadas: 16.78, fora: 17.57, desceu: 18.28, girando: 18.6, floresta: 20.92, voceVe: 23.17,
  giro: 26.32, copas: 28.06, parar: 30.46, mata: 31.3, acordou: 32.03, sozinha: 32.4, clavicula: 33.23, olho: 34.69, chamou: 35.6, ninguem: 37.7,
  avioes: 38.94, naoViam: 41.16, arvores: 42.48, pai: 43.4, agua: 45.44, segue: 46.37, riacho: 47.49, gente: 48.79, achou: 49.46, andou: 50.44,
  onze: 50.86, dormindo: 52.29, avistar: 53.65, cabana: 54.22, lenhadores: 54.84, noventa: 56.71, so: 58.76, viva: 59.56, floresta2: 60.6,
  segurou: 62.9, fim: 63.74,
};

export type SetId = "S" | "C" | "F" | "R";
export const SETS: Record<SetId, V3> = { S: [0, 0, 0], C: [1000, 0, 0], F: [2000, 0, 0], R: [3000, 0, 0] };
export const W = (id: SetId, p: V3): V3 => add(SETS[id], p);

// ================= S: o avião, a queda =================
/** o avião voando (origem do modelo = chão do trem de pouso; eixo da fuselagem a 2,4 m acima) */
export const planeAt = (t: number) => ({ p: [0, 300, -55 * t] as V3, brk: smooth((t - N.meio) / 0.5) });
/** o avião de busca (dias depois): cruza o céu da esquerda para a direita */
export const searchPlaneAt = (t: number): V3 => [-170 + 120 * (t - 38.8), 92, -112];
/** a fileira de cadeiras caindo (no lugar S) */
export const BREAK: V3 = [-3, 299, -55 * N.meio];
export const seatS = (t: number): V3 => {
  let y: number;
  if (t < 17.2) { const u = Math.max(0, t - 2.27); y = 299 - 18 * u - 6 * u * u; }
  else if (t < 23.17) { const u = (t - 17.2) / 5.97; y = 190 - 150 * (0.15 * u + 0.85 * smooth(u)); }
  else { const u = clamp01((t - 23.17) / 4.83); y = 40 - 27 * (1 - (1 - u) * (1 - u)); }
  const dx = -2.2 * Math.max(0, t - 2.27) * (t < 17.2 ? 1 : 0.35) - (t >= 17.2 ? 33 : 0);
  return [BREAK[0] + dx, y, BREAK[2] + 0.4 * Math.sin(t * 0.7)];
};
export const LAND_S: V3 = seatS(28.0);

// ================= C: a cabine =================
export const PITCH = 0.86;
export const rowZ = (k: number) => 6 - (k + 0.5) * PITCH;          // centro da fileira k (k = 0 no fundo)
export const HER_ROW = 9;
export const BULK_Z = -3.6;                                         // a divisória na frente da fileira dela
export const ROW_L = -0.78, ROW_R = 0.95;                           // centro das fileiras de 3 (esquerda) e de 2 (direita)
export const JUL_C: V3 = [ROW_L - 0.37, 0, rowZ(HER_ROW) - 0.02];    // ela na janela
export const MAE_C: V3 = [ROW_L + 0.12, 0, rowZ(HER_ROW) - 0.02];
/** o meio entre as duas: os dois cartões giram para a câmera a partir daqui (ficam paralelos, não se cruzam) */
export const ROW_MID: V3 = [(JUL_C[0] + MAE_C[0]) / 2, 0, JUL_C[2]];          // a mãe do lado
/** o rasgo na parede (painel esquerdo da fileira dela) e a fileira sendo puxada para fora */
export const tearAt = (t: number) => (t < N.abriu ? 0 : smooth((t - N.abriu) / 0.25));
export const yankAt = (t: number) => { const u = clamp01((t - 15.55) / 1.65); return u * u; };
export const herRowC = (t: number): { p: V3; rotZ: number; rotY: number } => {
  const u = yankAt(t);
  return { p: [ROW_L - 6.5 * u, 0.9 * Math.sin(u * 2.2), rowZ(HER_ROW) + 0.3 * u], rotZ: 0.4 * u, rotY: -0.6 * u };
};
/** ponto da fileira dela (coordenada local x no chão da fileira) no mundo da cabine, com a mesma rotação do world35 (Euler XYZ = Ry·Rz) */
export const rowPtC = (t: number, lx: number, ly = 0, lz = 0): V3 => {
  const r = herRowC(t), cz = Math.cos(r.rotZ), sz = Math.sin(r.rotZ), cy = Math.cos(r.rotY), sy = Math.sin(r.rotY);
  const x1 = lx * cz - ly * sz, y1 = lx * sz + ly * cz, z1 = lz;
  return [r.p[0] + x1 * cy + z1 * sy, r.p[1] + y1, r.p[2] - x1 * sy + z1 * cy];
};
/** para onde a fileira dela olha (frente do assento = −z local) */
export const rowFwdC = (t: number): [number, number] => { const r = herRowC(t); return [-Math.sin(r.rotY), -Math.cos(r.rotY)]; };
/** sentado: o corpo fica na beira da frente do assento (almofada vai até 0,26 m), pernas penduradas na frente dela */
export const SEAT_EDGE = 0.4;
/** tremor da cabine na tempestade (m) */
export const shakeAt = (t: number) => (t >= 10.67 && t < 17.2 ? (t < 13.4 ? 0.018 : 0.03) * (1 + 1.2 * Math.max(0, Math.sin(t * 3.1))) : 0);

// ================= F: o chão da mata =================
export const LAND: V3 = [0.6, 0, 0.2];          // onde a fileira para (de lado, virada)
export const JUL_F: V3 = [-0.45, 0, 0.75];       // onde ela acorda
export const seatF = (t: number): V3 => { const u = clamp01((t - 28.0) / (N.parar - 28.0)); return [LAND[0] + 0.6 * (1 - u), 26 * (1 - u) * (1 - 0.25 * u), LAND[2] - 0.3 * (1 - u)]; };
/** as camadas de copa que a fileira atravessa (y) e o estouro de folhas em cada uma */
export const LAYERS = [22, 17, 12];
/** o vão que a fileira abre nas copas (x, z locais de F, raio): nenhuma folha nem copa fica no caminho da queda (CLAUDE.md §15) */
export const FALL_HOLE: [number, number, number] = [0.6, 0.05, 2.6];
/** a altura da camada de folhas (ondulada) em x, z locais de F */
/** raio de uma copa (centro x, y, z locais de F) que não invade a coluna do vão da queda (o buraco que ela abriu, aberto até o céu):
 *  a copa encolhe até encostar na borda (1,15 r na horizontal, conservador); some se ficaria menor que 2 m */
export const crownFit = (x: number, z: number, rr: number, y: number): number | null => {
  const d = Math.hypot(x - FALL_HOLE[0], z - FALL_HOLE[1]);
  if (d >= FALL_HOLE[2] + 1.15 * rr) return rr;
  const fit = (d - FALL_HOLE[2]) / 1.15;
  return fit >= 2 ? fit : null;
};
export const leafY = (y0: number, seed: number, x: number, z: number) => y0 + 1.2 * Math.sin(x * 0.3 + seed) * Math.cos(z * 0.25);
export const burstAt = (t: number): number[] => {
  const out: number[] = [];
  for (const y of LAYERS) { const tc = 28.0 + (N.parar - 28.0) * (1 - Math.sqrt(y / 26)); out.push(t - tc); }
  out.push(t - N.parar);
  return out;
};

// ================= R: o riacho =================
export const rx = (z: number) => 2.2 * Math.sin(z / 8);
export const BANK_Y = 0.35, WADE_Y = -0.42;
/** a altura do chão no riacho (x, z locais de R) */
export const riverH = (x: number, z: number) => {
  const d = Math.abs(x - rx(z)), n = 0.12 * Math.sin(x * 0.9 + z * 0.37) + 0.08 * Math.sin(z * 1.3 - x * 0.4);
  if (d < 1.3) return -0.55 + 0.04 * Math.sin(z * 2.1);
  if (d < 2.4) return -0.55 + 0.04 * Math.sin(z * 2.1) + (BANK_Y + 0.55 - 0.04 * Math.sin(z * 2.1)) * smooth((d - 1.3) / 1.1);
  return BANK_Y + n * clamp01((d - 2.4) / 2) + 0.35 * clamp01((d - 8) / 12);
};
export const PAI: V3 = [rx(26) + 3.3, BANK_Y, 26];
export const leafAt = (t: number): V3 | null => {
  if (t < N.segue - 0.3 || t > 50.5) return null;
  const tf = N.segue + 0.25;
  if (t < tf) { const u = (t - (N.segue - 0.3)) / 0.55; return [rx(25.5) + 1.2 - 0.6 * u, 2.6 - 2.58 * smooth(u), 25.5]; }
  const z = 25.5 - 4.6 * (t - tf); return [rx(z) + 0.6 + 0.2 * Math.sin(t * 2), 0.02, z];
};
/** andando no riacho: os pés no fundo (a água bate na coxa) */
export const walkR1 = (t: number): V3 => { const z = 9.2 - 0.85 * (t - 49.25), x = rx(z) - 0.3; return [x, riverH(x, z), z]; };
export const walkR2 = (t: number): V3 => { const z = 3.6 - 1.05 * (t - 53.42), x = rx(z) + 0.2; return [x, riverH(x, z), z]; };
export const SLEEP: V3 = [rx(5) + 3.3, BANK_Y, 5];
export const HUT: V3 = [rx(-9) - 6.6, 0, -10.6];   // a cabana na margem esquerda, na curva (recuada: a palafita não cruza o rosto dela)
export const STEP: V3 = [rx(-9) - 2.9, BANK_Y, -8.6];   // o tronco-degrau na beira d'água onde ela espera
export const boatAt = (t: number): V3 => { const u = smooth((t - 55.9) / 2.2), z = -24 + 12.2 * u; return [rx(z) - 0.6, -0.05, z]; };

// ================= luz =================
export type LightName = "tempestade" | "cabine" | "mata" | "busca" | "lembranca" | "riacho" | "noite" | "final";
/** relâmpagos: clarões curtos (s) */
export const FLASHES = [N.raio, 0.48, N.meio, 11.03, 11.9, 12.32, N.abriu, N.fileiras, 17.2, 19.3];
export const flashAt = (t: number) => { let k = 0; for (const f of FLASHES) { const d = t - f; if (d >= 0 && d < 0.35) k = Math.max(k, d < 0.06 ? 1 : 1 - (d - 0.06) / 0.29); } return k; };
/** a passagem dia → noite → dia no riacho (0 = dia, 1 = noite) */
export const nightAt = (t: number) => (t < 51.2 ? 0 : t < 52.2 ? smooth((t - 51.2) / 1.0) : t < 53.42 ? 1 : t < 53.9 ? 1 - smooth((t - 53.42) / 0.48) : 0);

// ================= quem está em cena =================
export type Expr = "neutral" | "stern" | "grin" | "laugh" | "nervous" | "shock" | "relief" | "relief_open" | "dazed" | "pained" | "smile" | "smile_closed"
  | "inchado" | "inchado_grito" | "inchado_alivio" | "inchado_firme";
export type Pose = {
  set: SetId; p: V3; mode: "stand" | "walk" | "sit"; expr: Expr; look?: number; tilt?: number; headTilt?: number; roll?: number; seatH?: number;
  hands?: "none" | "gift" | "shoulder" | "mouth" | "wave" | "ground" | "armrest" | "paddle" | "point" | "hair"; blink?: number; path?: (t: number) => V3; walkT0?: number; back?: boolean;
  /** deitada de costas no chão (cartão no chão): direção da cabeça (rad, 0 = −z); p = centro do corpo */ flat?: number;
  /** sentado: para onde o assento olha (x, z no plano). Sem isso, o assento olha para a câmera (fileira que vira para ela, tronco) */ seatFwd?: [number, number];
  /** gira o cartão para a câmera a partir deste ponto (cartões lado a lado ficam paralelos e não se cruzam) */ yawFrom?: V3;
  /** sentado num banco comprido (a tora): o assento olha para o lado ±z de onde está a câmera */ seatAxisZ?: boolean;
  /** sentado: quanto à frente do centro do assento fica o cartão (padrão SEAT_EDGE) */ seatEdge?: number;
  /** inclinação do tronco (graus) para o lado +x do mundo (vira tilt na tela conforme o lado da câmera) */ leanX?: number;
  /** não plantar no chão do lugar (lenhadores em pé no fundo do barco) */ noGround?: boolean;
};
/** ela: em cada momento, onde está e como */
export const julAt = (t: number): Pose | null => {
  // a queda (S): sentada na cadeira da janela da fileira (assento a 0,5 m)
  if ((t >= 2.27 && t < 5.02) || (t >= 17.2 && t < 28.0)) { const s = seatS(t);
    return { set: "S", p: [s[0] - 0.5, s[1], s[2]], mode: "sit", seatH: 232, expr: t < 21.5 ? "shock" : t < 26.0 ? "nervous" : "shock", hands: "armrest", tilt: 4 * Math.sin(t * 5.1) }; }
  if (t >= 5.02 && t < 5.82) return { set: "F", p: [JUL_F[0], 0.03, JUL_F[2]], mode: "stand", flat: 0, expr: "inchado_firme", blink: t < 5.35 ? 1 : t < 5.5 ? 0.5 : 0 };   // flash: o olho abre no chão
  if (t >= 5.82 && t < 15.55) return { set: "C", p: JUL_C, seatFwd: [0, -1], yawFrom: ROW_MID, leanX: -6, mode: "sit", seatH: 232, expr: t < 10.67 ? "smile" : t < 13.4 ? "nervous" : "shock", hands: t < 10.67 ? "gift" : "armrest", look: t < 10.67 ? 0.4 : -0.3 };
  if (t >= 15.55 && t < 17.2) return { set: "C", p: rowPtC(t, JUL_C[0] - ROW_L), seatFwd: rowFwdC(t), yawFrom: rowPtC(t, (JUL_C[0] + MAE_C[0]) / 2 - ROW_L), leanX: -6, mode: "sit", seatH: 232, expr: "shock", hands: "armrest", tilt: -20 * yankAt(t) };
  if (t >= 28.0 && t < N.parar + 0.4) { const s = seatF(t); return { set: "F", p: [s[0] - 0.5, s[1], s[2]], mode: "sit", seatH: 232, expr: "shock", hands: "armrest", tilt: 6 * Math.sin(t * 7) }; }
  if (t >= N.parar + 0.4 && t < 38.77) {
    const rise = smooth((t - 33.05) / 1.2);
    const expr = t < 33.9 ? "inchado" : t < 35.5 ? "inchado" : t < 37.6 ? "inchado_grito" : "inchado";
    return { set: "F", p: [JUL_F[0], 0.22 * (1 - rise) ** 3, JUL_F[2]], mode: "stand", roll: -90 * (1 - rise), expr, blink: t < 32.03 ? 1 : t < 32.25 ? 0.5 : undefined,
      hands: t < 33.05 ? "none" : t < 34.4 ? "ground" : t < 35.5 ? "shoulder" : t < 37.6 ? "mouth" : "shoulder", look: t > 37.7 ? -0.5 : 0, headTilt: t >= 35.6 && t < 37.6 ? -0.06 : 0 };
  }
  if (t >= 38.77 && t < 41.2) return { set: "F", p: JUL_F, mode: "stand", expr: t < 40.0 ? "inchado_grito" : "inchado", hands: "wave", look: 0.2 };
  if (t >= 49.25 && t < 52.2) return { set: "R", p: walkR1(t), mode: "walk", path: walkR1, walkT0: 49.25, expr: "inchado_firme", look: 0.2 };
  if (t >= 52.2 && t < 53.42) return { set: "R", p: [SLEEP[0], riverH(SLEEP[0], SLEEP[2]) + 0.04, SLEEP[2]], mode: "stand", flat: 0.35, expr: "inchado_firme", blink: 1, hands: "none" };
  if (t >= 53.42 && t < 55.69) return { set: "R", p: walkR2(t), mode: "walk", path: walkR2, walkT0: 53.42, expr: t < 54.3 ? "inchado_firme" : "inchado", look: t > 54.2 ? -0.6 : 0 };
  if (t >= 55.69 && t < 61.75) return { set: "R", p: STEP, seatAxisZ: true, mode: "sit", seatH: 160, expr: t < 57.6 ? "inchado" : t < 58.6 ? "inchado_grito" : "inchado_alivio", look: t > 56.6 ? -0.7 : 0, hands: "none" };
  return null;
};
export const maeAt = (t: number): Pose | null => {
  // a mãe vai junto na fileira (sentada no meio) até sair do quadro: nada de sumir do lugar
  if (t >= 15.55 && t < 17.2) { return { set: "C", p: rowPtC(t, MAE_C[0] - ROW_L), seatFwd: rowFwdC(t), seatEdge: SEAT_EDGE + 0.06, yawFrom: rowPtC(t, (JUL_C[0] + MAE_C[0]) / 2 - ROW_L), leanX: 14, mode: "sit", seatH: 232, expr: "shock", hands: "armrest", look: -0.5, tilt: -20 * yankAt(t) }; }
  return (t >= 5.82 && t < 15.55 ? { set: "C", p: MAE_C, seatFwd: [0, -1], seatEdge: SEAT_EDGE + 0.06, yawFrom: ROW_MID, leanX: 14, mode: "sit", seatH: 232, expr: t < 10.67 ? "smile_closed" : "nervous", hands: t >= 9.9 && t < 10.67 ? "hair" : t >= 10.67 ? "armrest" : "none", look: -0.5 } : null);
};
export const paiAt = (t: number): Pose | null => (t >= 43.16 && t < 49.25 ? { set: "R", p: PAI, mode: "stand", expr: t < 45.2 ? "smile" : "smile_closed", hands: t > 44.3 ? "point" : "none", look: -0.6 } : null);
/** os 3 lenhadores no barco (de pé; um rema) */
export const lenAt = (t: number): Pose[] => {
  if (t < 55.69 || t >= 61.75) return [];
  const b = boatAt(t), ex: Expr = t < 57.9 ? "neutral" : t < 58.8 ? "shock" : "relief";
  return [{ set: "R", p: [b[0] - 0.05, b[1] + 0.01, b[2] - 1.0], noGround: true, mode: "stand", expr: ex, hands: "paddle", look: 0.5 },
    { set: "R", p: [b[0], b[1] + 0.02, b[2]], noGround: true, mode: "stand", expr: ex, look: 0.6 },
    { set: "R", p: [b[0], b[1] + 0.01, b[2] + 1.0], noGround: true, mode: "stand", expr: t < 58.8 ? "shock" : "smile", look: 0.6 }];
};
/** passageiros nas outras fileiras (sentados; vistos de costas quando a câmera está atrás deles) */
export const PAX: { p: V3; v: number }[] = (() => {
  const out: { p: V3; v: number }[] = [];
  for (let k = 1; k < HER_ROW; k++) for (let s = 0; s < 5; s++) {
    const h = hash(k * 7 + s); if (h < 0.35 || s === 1 || s === 2 || s === 3) continue;   // só janelas: cabeça grande não cabe em cadeiras vizinhas   // poltronas do corredor vazias: a câmera passa por elas
    const x0 = s < 3 ? ROW_L + (s - 1) * 0.5 : ROW_R + (s - 3.5) * 0.5, x = Math.sign(x0) * Math.min(Math.abs(x0), 1.14);   // janela: os pés não encostam no casco
    out.push({ p: [x, 0, rowZ(k) - 0.02], v: k * 5 + s });
  }
  return out;
})();
export const paxOn = (t: number) => t >= 5.82 && t < N.abriu;

// ================= planos e câmera =================
type Key = [number, V3, V3, number];
type Rel = "plane" | "seatS" | "seatF" | "rowC" | "leaf";
export type Shot = { a: number; b: number; name: string; set: SetId; light: LightName; keys: Key[]; rel?: Rel; guard?: ("jul" | "mae" | "pai" | "len")[]; /** a guarda solta (em 0,8 s) até este instante: a câmera passa o bastão */ guardTo?: number; roll?: number };
const L0: V3 = [-0.25, 0, 0];
export const SHOTS35: Shot[] = [
  // 1 ao lado do avião na tempestade: o raio na asa (0,16 s) e o avião partindo no meio (1,82 s)
  { a: 0, b: 2.27, name: "L01_raio", set: "S", light: "tempestade", rel: "plane", roll: 0.05, keys: [
    [0.0, [-50, 11, -22], [-4, 2.2, 0], 38], [1.0, [-46, 9, -10], [-4, 2.2, 1], 38], [2.27, [-40, 6, 6], [-3, 0.5, 0], 42]] },
  // 2 a cadeira caindo e girando: a câmera gira em volta dela (o céu e as nuvens rodam)
  { a: 2.27, b: 5.02, name: "L02_queda", set: "S", light: "tempestade", rel: "seatS", roll: 0.14, guard: ["jul"], keys: [
    [2.27, [1.4, 1.5, 3.0], L0, 46], [3.6, [-2.2, 0.4, 2.2], L0, 48], [5.02, [-2.8, -0.4, -0.4], L0, 50]] },
  // 3 flash: o olho dela abrindo no chão da mata
  { a: 5.02, b: 5.82, name: "L03_olho", set: "F", light: "mata", keys: [
    [5.02, [-0.45, 1.0, 0.52], [-0.45, 0.04, 0.2], 40], [5.82, [-0.45, 0.92, 0.48], [-0.45, 0.04, 0.2], 37]] },
  // 4 dentro do avião, antes: desliza pelo corredor e chega na frente da fileira delas
  { a: 5.82, b: 10.67, name: "L04_cabine", set: "C", light: "cabine", guard: ["jul", "mae"], keys: [
    [5.82, [0.33, 1.9, 4.4], [-0.2, 1.1, -1.5], 52], [8.2, [0.33, 1.85, 0.2], [-0.6, 1.0, -2.4], 50], [9.6, [0.3, 1.5, -2.7], [-0.9, 0.95, -2.2], 50],
    [10.67, [-0.55, 1.4, -5.0], [-1.0, 0.98, -2.15], 46]] },
  // 5 a tempestade pega o avião: a cabine treme, raio na janela, bagageiro abre, a mãe segura a mão dela
  { a: 10.67, b: 12.6, name: "L05_tremor", set: "C", light: "cabine", guard: ["jul", "mae"], keys: [
    [10.67, [-0.55, 1.4, -5.0], [-1.0, 0.98, -2.15], 46], [12.6, [-0.3, 1.42, -4.7], [-1.15, 1.0, -2.1], 44]] },
  // 6 de fora: o avião pequeno sobre o tapete infinito da floresta, na tempestade
  { a: 12.6, b: 13.4, name: "L06_amazonia", set: "S", light: "tempestade", rel: "plane", roll: 0.03, keys: [
    [12.6, [-70, 42, 64], [0, 0, -10], 34], [13.4, [-64, 38, 58], [0, -4, -10], 34]] },
  // 7 a fuselagem se abre: o painel da janela dela rasga (14,37 s), vento e papéis voando
  { a: 13.4, b: 15.3, name: "L07_rasgo", set: "C", light: "cabine", guard: ["jul", "mae"], keys: [
    [13.4, [-0.4, 1.4, -4.8], [-1.15, 1.05, -2.1], 46], [15.3, [-0.2, 1.35, -4.4], [-1.4, 1.05, -2.1], 48]] },
  // 8 as fileiras são sugadas: fecha nela e vai junto até o buraco
  { a: 15.3, b: 17.2, name: "L08_sugada", set: "C", light: "cabine", guard: ["jul", "mae"], keys: [
    [15.3, [-1.4, 1.45, -4.1], [-1.0, 1.0, -2.2], 44], [16.2, [-0.3, 1.55, -3.7], [-2.4, 1.0, -2.2], 48], [17.2, [0.3, 1.5, -2.3], [-4.0, 1.3, -2.0], 50]] },
  // 9 a queda: órbita em volta da cadeira; no fim, por cima do ombro dela, a floresta subindo
  { a: 17.2, b: 23.17, name: "L09_queda2", set: "S", light: "tempestade", rel: "seatS", roll: 0.12, guard: ["jul"], keys: [
    [17.2, [0.4, 1.1, 2.6], L0, 48], [19.5, [2.4, 0.5, 1.2], L0, 50], [21.2, [0.6, 2.3, 2.2], [-0.5, 0.2, -0.4], 52], [23.17, [0.3, 2.6, 2.0], [-0.5, -0.2, -0.6], 54]] },
  // 10 "Você vê": a cadeira como semente de helicóptero, setas de ar em volta, a queda ficando lenta
  { a: 23.17, b: 28.0, name: "L10_semente", set: "S", light: "tempestade", rel: "seatS", roll: 0.06, guard: ["jul"], keys: [
    [23.17, [0.5, 1.4, 4.4], [-0.2, 0.55, 0], 48], [25.6, [-3.6, 1.1, 2.9], [-0.2, 0.5, 0], 48], [28.0, [-3.2, 2.2, -2.0], [-0.2, 0.4, 0], 50]] },
  // 11 atravessa as copas, galho por galho, e para no chão da mata
  { a: 28.0, b: 31.84, name: "L11_copas", set: "F", light: "mata", rel: "seatF", guard: ["jul"], keys: [
    [28.0, [1.6, 1.3, 2.7], L0, 50], [29.6, [2.2, 1.0, 2.0], L0, 52], [30.46, [1.9, 0.8, 2.2], L0, 50], [31.84, [-1.05, 0.45, 1.5], [-1.05, 0.25, 0.55], 40]] },
  // 12 sozinha: acorda, levanta segurando o ombro, chama pela mãe; a câmera sobe e abre a mata enorme
  { a: 31.84, b: 38.77, name: "L12_sozinha", set: "F", light: "mata", guard: ["jul"], keys: [
    [31.84, [-0.3, 1.3, 4.4], [-0.3, 0.3, 0.75], 54], [33.9, [0.1, 1.2, 3.1], [-0.45, 0.85, 0.6], 46], [35.6, [0.5, 1.3, 3.1], [-0.4, 1.05, 0.5], 46],
    [37.7, [1.2, 1.8, 4.3], [-0.4, 1.15, 0.5], 50], [38.77, [1.7, 3.0, 6.2], [-0.4, 1.5, 0.3], 54]] },
  // 13 os aviões de busca: ela olha para cima e acena; a câmera sobe até dentro das copas
  { a: 38.77, b: 41.2, name: "L13_busca", set: "F", light: "mata", keys: [
    [38.77, [0.25, 0.6, 2.5], [-0.45, 2.4, -0.4], 58], [40.2, [0.1, 4.5, 2.0], [-0.4, 18, -1.0], 60], [41.2, [0.0, 17.2, 0.8], [0.0, 40, -0.8], 62]] },
  // 14 lá de cima: o avião de busca passa e só se vê o tapete verde fechado
  { a: 41.2, b: 43.16, name: "L14_tapete", set: "S", light: "busca", roll: 0.03, keys: [
    [41.2, [-30, 22, -84], [-6, 70, -112], 52], [42.3, [-30, 26, -86], [-12, 30, -112], 52], [43.16, [-31, 32, -88], [-30, 0, -112], 52]] },
  // 15 a lembrança do pai (sépia): ele aponta o riacho; uma folha cai e desce a correnteza (a câmera vai junto)
  { a: 43.16, b: 49.25, name: "L15_pai", set: "R", light: "lembranca", guard: ["pai"], keys: [
    [43.16, [rx(29) - 0.6, 1.5, 30.5], [PAI[0] - 0.4, 1.2, PAI[2]], 46], [45.4, [rx(27) - 1.0, 1.4, 29.0], [PAI[0] - 0.8, 1.0, PAI[2] - 0.4], 46],
    [46.6, [rx(26) - 1.2, 1.6, 28.0], [rx(25.5) + 0.8, 0.6, 25.0], 48], [48.0, [rx(20) - 1.4, 1.5, 22.6], [rx(18) + 0.6, 0.1, 18.0], 48],
    [49.25, [rx(13) - 1.6, 1.5, 15.2], [rx(9) - 0.3, 0.5, 9.5], 48]] },
  // 16 ela caminha dentro do riacho (DIA 11); o sol e a lua trocando
  { a: 49.25, b: 52.2, name: "L16_riacho", set: "R", light: "riacho", guard: ["jul"], keys: [
    [49.25, [rx(13) - 1.6, 1.5, 15.2], [rx(9) - 0.3, 0.6, 9.2], 48], [50.6, [rx(10) + 1.8, 1.25, 11.6], [rx(8) - 0.3, 0.5, 8.0], 46], [52.2, [rx(9) + 2.6, 1.2, 10.0], [rx(7) - 0.2, 0.5, 6.8], 46]] },
  // 17 a noite: ela dormindo encolhida na margem, vaga-lumes
  { a: 52.2, b: 53.42, name: "L17_noite", set: "R", light: "riacho", guard: ["jul"], keys: [
    [52.2, [SLEEP[0] + 0.55, 3.0, 6.7], [SLEEP[0], 0.35, 4.95], 44], [53.42, [SLEEP[0] + 0.35, 2.7, 6.4], [SLEEP[0], 0.35, 4.95], 42]] },
  // 18 de novo no riacho; na curva aparece a cabana dos lenhadores
  { a: 53.42, b: 55.69, name: "L18_cabana", set: "R", light: "riacho", guard: ["jul"], guardTo: 55.4, keys: [
    [53.42, [rx(5.6) + 1.8, 1.3, 6.2], [rx(3.6) + 0.2, 0.5, 3.2], 46], [54.3, [rx(4.2) + 2.0, 1.35, 4.8], [rx(2.6) + 0.1, 0.6, 2.2], 48],
    [55.69, [rx(2.4) + 3.4, 1.9, 3.6], [HUT[0] + 2.4, 1.5, HUT[2]], 50]] },
  // 19 a virada: silêncio; os lenhadores chegam de barco e a encontram; ela levanta o olhar (alívio)
  { a: 55.69, b: 60.6, name: "L19_lenhadores", set: "R", light: "riacho", guard: ["jul", "len"], keys: [
    [55.69, [STEP[0] + 0.6, 1.5, STEP[2] + 5.0], [STEP[0] + 0.3, 0.9, STEP[2] - 2.0], 50], [57.6, [STEP[0] + 0.9, 1.45, STEP[2] + 4.0], [STEP[0] + 0.55, 0.9, STEP[2] - 3.0], 50], [58.5, [STEP[0] + 1.0, 1.3, STEP[2] + 3.3], [STEP[0] + 0.2, 0.85, STEP[2] - 1.0], 48],
    [59.4, [STEP[0] + 1.6, 1.05, STEP[2] + 2.1], [STEP[0] - 0.1, 0.75, STEP[2]], 44], [60.6, [STEP[0] + 1.4, 1.2, STEP[2] + 1.9], [STEP[0] - 0.1, 0.9, STEP[2]], 44]] },
  // 20 "A floresta…": sobe dela pelas árvores até as copas
  { a: 60.6, b: 61.75, name: "L20_sobe", set: "R", light: "riacho", keys: [
    [60.6, [STEP[0] + 1.4, 1.2, STEP[2] + 1.9], [STEP[0] - 0.1, 0.9, STEP[2]], 44], [61.75, [STEP[0] + 1.0, 15.5, STEP[2] + 1.2], [STEP[0] + 0.2, 40, STEP[2] - 1.0], 56]] },
  // 21 última imagem: a floresta enorme ao sol, a tempestade indo embora
  { a: 61.75, b: 64.78, name: "L21_floresta", set: "S", light: "final", roll: 0.02, keys: [
    [61.75, [-36, 14, -96], [-34, 40, -104], 56], [62.8, [-38, 30, -88], [-34, 4, -116], 52], [64.78, [-52, 96, -20], [-34, -6, -170], 54]] },
];
export const shotAt = (t: number) => SHOTS35.find((s) => t >= s.a && t < s.b) ?? SHOTS35[SHOTS35.length - 1];

const cr = (p0: number, p1: number, p2: number, p3: number, u: number) => 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
const along = (ks: Key[], t: number) => {
  if (t <= ks[0][0]) return { pos: ks[0][1], look: ks[0][2], fov: ks[0][3] };
  const L = ks.length; if (t >= ks[L - 1][0]) return { pos: ks[L - 1][1], look: ks[L - 1][2], fov: ks[L - 1][3] };
  let i = 0; while (t > ks[i + 1][0]) i++;
  const k0 = ks[Math.max(0, i - 1)], k1 = ks[i], k2 = ks[i + 1], k3 = ks[Math.min(L - 1, i + 2)], u = (t - k1[0]) / (k2[0] - k1[0]);
  const v = (j: 1 | 2) => [0, 1, 2].map((c) => cr(k0[j][c], k1[j][c], k2[j][c], k3[j][c], u)) as V3;
  return { pos: v(1), look: v(2), fov: cr(k0[3], k1[3], k2[3], k3[3], u) };
};
const relAt = (r: Rel | undefined, t: number): V3 => {
  if (r === "plane") return planeAt(t).p;
  if (r === "seatS") return seatS(t);
  if (r === "seatF") return seatF(t);
  if (r === "rowC") return herRowC(t).p;
  if (r === "leaf") return leafAt(t) ?? [0, 0, 0];
  return [0, 0, 0];
};

/** a guarda da legenda: quem está marcado no plano fica entre y 150 e 1290 (de 1920) */
const CAP_TOP = 1290, Y_TOP = 150;
const boxOnScreen = (pos: V3, look: V3, fov: number, pts: V3[]) => {
  const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360);
  let y0 = 1e9, y1 = -1e9, inX = false;
  for (const p of pts) { const d = sub(p, pos), z = dot(d, fw); if (z < 0.2) continue; const Y = 960 - (960 * dot(d, up)) / (z * th), X = 540 + (960 * dot(d, rt)) / (z * th);
    if (X > -60 && X < 1140) inX = true; y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); }
  return { y0, y1, seen: inX };
};
const poseBox = (q: Pose | null, ps: V3[], set: SetId) => {
  if (!q) return; const [x, y, z] = q.p, o = SETS[set];
  if (q.flat !== undefined) { const dx = -Math.sin(q.flat), dz = -Math.cos(q.flat); ps.push([o[0] + x + 0.85 * dx, o[1] + y, o[2] + z + 0.85 * dz], [o[0] + x - 0.85 * dx, o[1] + y, o[2] + z - 0.85 * dz]); return; }
  const lying = Math.abs(q.roll ?? 0) > 45, top = lying ? 0.5 : q.mode === "sit" ? 1.84 : 1.8;
  ps.push([o[0] + x, o[1] + y + (lying ? -0.05 : 0), o[2] + z], [o[0] + x, o[1] + y + top, o[2] + z]);
};
const guardFrame = (t: number, c: { pos: V3; look: V3; fov: number }, s: Shot) => {
  const pts: V3[] = [];
  for (const w of s.guard ?? []) {
    if (w === "jul") poseBox(julAt(t), pts, s.set);
    if (w === "mae") poseBox(maeAt(t), pts, s.set);
    if (w === "pai") poseBox(paiAt(t), pts, s.set);
    if (w === "len") for (const q of lenAt(t)) poseBox(q, pts, s.set);
  }
  if (!pts.length) return c;
  let { look, fov } = c; const pos = c.pos;
  for (let it = 0; it < 4; it++) {
    const b = boxOnScreen(pos, look, fov, pts), hgt = b.y1 - b.y0, room = CAP_TOP - Y_TOP;
    if (!b.seen) break;   // a câmera já saiu de quem ela guarda (passagem de bastão): não puxa a mira atrás dele
    if (b.y1 <= CAP_TOP + 0.5 && b.y0 >= Y_TOP - 0.5) break;
    if (hgt > room) fov = Math.min(70, (2 * Math.atan(Math.tan((fov * Math.PI) / 360) * (hgt / room) * 1.01) * 180) / Math.PI);
    const b2 = boxOnScreen(pos, look, fov, pts), dy = b2.y1 > CAP_TOP ? b2.y1 - CAP_TOP : b2.y0 < Y_TOP ? b2.y0 - Y_TOP : 0;
    if (Math.abs(dy) < 0.5) continue;
    const fw = nrm(sub(look, pos)), rt = nrm(crs(fw, [0, 1, 0])), up = crs(rt, fw), th = Math.tan((fov * Math.PI) / 360);
    const ang = -Math.atan((dy / 960) * th);
    const nf: V3 = [fw[0] * Math.cos(ang) + up[0] * Math.sin(ang), fw[1] * Math.cos(ang) + up[1] * Math.sin(ang), fw[2] * Math.cos(ang) + up[2] * Math.sin(ang)];
    const L = Math.hypot(...sub(look, pos)); look = [pos[0] + nf[0] * L, pos[1] + nf[1] * L, pos[2] + nf[2] * L];
  }
  return { pos, look, fov };
};
/** leve inclinação da câmera que respira (mais forte na queda: a imagem gira) */
export const rollAt = (t: number) => { const s = shotAt(t), k = s.roll ?? 0.025; return k * Math.sin(t * (k > 0.08 ? 1.9 : 0.55)) + 0.012 * Math.sin(t * 1.3 + 1); };
export type Cam = { pos: V3; look: V3; fov: number };
export const cam35 = (t: number): Cam => {
  const s = shotAt(t), c = along(s.keys, t), r = relAt(s.rel, t);
  let pos = W(s.set, add(c.pos, r)); const look = W(s.set, add(c.look, r));
  const sh = shakeAt(t); if (sh > 0) pos = add(pos, [sh * Math.sin(t * 61), sh * Math.sin(t * 47 + 1), sh * Math.sin(t * 53 + 2)]);
  const cw = { pos, look, fov: c.fov };
  if (!s.guard) return cw;
  const g = guardFrame(t, cw, s);
  if (s.guardTo === undefined) return g;
  const k = smooth((t - (s.guardTo - 0.8)) / 0.8), mix = (a: V3, b: V3): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
  return { pos: g.pos, look: mix(g.look, cw.look), fov: g.fov + (cw.fov - g.fov) * k };
};
export const dof35 = (t: number) => { const s = shotAt(t); return { cInf: s.set === "S" ? 3 : s.name === "L03_olho" || s.name === "L12_sozinha" && t < 33.5 ? 9 : 5 }; };
/** a lembrança em sépia (filtro do quadro inteiro, 0..1) */
export const sepiaAt = (t: number) => (t < 43.16 || t >= 49.6 ? 0 : t < 43.5 ? smooth((t - 43.16) / 0.34) : 1 - smooth((t - 48.6) / 1.0));
