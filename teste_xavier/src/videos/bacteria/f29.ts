// Vídeo 29 "Seu motorista chegou" (canal E se?, pt; ficção; roteiros/29_corrida.md). Sem escolha A/B: suspense contínuo.
// Um mundo só (ESTILO §10/§11/§14): um bairro à noite (casas com muro e portão, calçada, postes), a casa da festa, a sua casa,
// a curva em S da avenida e o posto 24 h com a conveniência (o neon "INSCREVA-SE", §12) e a viatura parada.
// O carro anda de verdade por um caminho com curvas (reta, esquina à direita, reta, S, reta; e entra no posto). A câmera é UMA só,
// com as chaves no referencial do carro (posição E rotação): ela anda junto, como um drone preso ao carro. Quando o carro para no
// posto o referencial congela, então os planos de fora continuam sem salto. Pontos do mundo entram pela mira (W2L).
// Tempos: palavras de narracao/29_narracao.mp3 (analysis/narracao/29_words.json).
export type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

export const FPS29 = 30;
export const TOTAL29 = 1864;   // v2: 62,13 s (narração N2 de 62,1 s; a volta para a tela do celular = quadro 0)

/** marcos (s), das palavras do áudio */
export const E = {
  chegou: 3.32, duas: 3.96, janela: 4.98, pisca: 6.58, festa: 7.86, entao: 9.14, perguntou: 11.08, rua: 14.52, passa: 15.58, casa: 16.64,
  travas: 17.44, vibra: 18.46, to: 20.58, vira: 22.4, colado: 23.72, apagado: 25.26, retrovisor: 26.06, naoOlha: 28.66, naoE: 30.12,
  acelera: 31.52, prata: 32.38, curva: 33.44, duas2: 34.2, posto: 41.56, viatura: 43.12, passaReto: 44.36, some: 45.38, destrava: 46.04,
  desce: 47.2, placa: 49.12, voceDesce: 50.0, respira: 51.08, vibra2: 52.1, chegou2: 53.88, outro: 54.66, pisca2: 56.48, fim: 57.15,
};

// ---------------- o caminho (s = metros ao longo da faixa da direita) ----------------
// pose: x, z (mundo), yaw (rotação em y do carro; frente do carro = (−sin yaw, −cos yaw); yaw cresce = vira à esquerda)
export type Pose = { x: number; z: number; yaw: number };
export const LANE = 1.75;          // da faixa até o eixo da rua (a rua tem 7 m; mão dupla)
export const CURB_R = 1.75, WALK = 2.6;   // meio-fio a 1,75 m à direita da faixa; calçada de 2,6 m

/** velocidade do seu carro (m/s) pelas chaves (t, v), suave entre elas */
const VK: [number, number][] = [[0, 0], [6.9, 0], [9.6, 6.5], [12.6, 8.5],   /* storyboard: parado na festa até o farol piscar */ [13.5, 5.2], [15.4, 5.2], [16.9, 9.0], [31.3, 9.0], [33.0, 17.0], [34.9, 17.0], [40.9, 17.0], [42.4, 7.0], [45.6, 0]]   /* v2: +6 s de avenida antes do posto */;
const vAt = (t: number) => {
  if (t <= VK[0][0]) return VK[0][1]; if (t >= VK[VK.length - 1][0]) return 0;
  let i = 0; while (t > VK[i + 1][0]) i++;
  const [ta, va] = VK[i], [tb, vb] = VK[i + 1]; return va + (vb - va) * sm((t - ta) / (tb - ta));
};
const DT = 1 / 300, NT = Math.ceil(70 / DT) + 2;
const SC: Float64Array = (() => { const a = new Float64Array(NT); for (let i = 1; i < NT; i++) { const t = (i - 0.5) * DT; a[i] = a[i - 1] + vAt(t) * DT; } return a; })();
/** s do seu carro no tempo t */
export const sCar = (t: number) => { if (t <= 0) return vAt(0) * t; const k = t / DT, i = Math.min(NT - 2, Math.floor(k)), u = k - i; return SC[i] + (SC[i + 1] - SC[i]) * u; };
export const carSpeed = vAt;

type Seg = { len: number; k: number };   // k = curvatura (1/R; + esquerda, − direita)
const L = (len: number): Seg => ({ len, k: 0 }), A = (R: number, deg: number): Seg => ({ len: (Math.abs(deg) * Math.PI / 180) * R, k: Math.sign(deg) / R });
class Path {
  private ds = 0.1; private xs: Float64Array; private zs: Float64Array; private ys: Float64Array; s0: number; s1: number;
  constructor(start: Pose, s0: number, segs: Seg[]) {
    this.s0 = s0; const total = segs.reduce((a, b) => a + b.len, 0); this.s1 = s0 + total;
    const n = Math.ceil(total / this.ds) + 2; this.xs = new Float64Array(n); this.zs = new Float64Array(n); this.ys = new Float64Array(n);
    let x = start.x, z = start.z, y = start.yaw, si = 0, acc = 0;
    for (let i = 0; i < n; i++) {
      this.xs[i] = x; this.zs[i] = z; this.ys[i] = y;
      while (si < segs.length - 1 && acc + segs[si].len <= i * this.ds) { acc += segs[si].len; si++; }
      const k = segs[si].k, ym = y + k * this.ds / 2;
      x += -Math.sin(ym) * this.ds; z += -Math.cos(ym) * this.ds; y += k * this.ds;
    }
  }
  at(s: number): Pose {
    const k = (s - this.s0) / this.ds;
    if (k < 0) { const p = this.at(this.s0); return { x: p.x - Math.sin(p.yaw) * (s - this.s0), z: p.z - Math.cos(p.yaw) * (s - this.s0), yaw: p.yaw }; }
    const n = this.xs.length - 1;
    if (k >= n) { const se = this.s0 + n * this.ds, p = { x: this.xs[n], z: this.zs[n], yaw: this.ys[n] }; return { x: p.x - Math.sin(p.yaw) * (s - se), z: p.z - Math.cos(p.yaw) * (s - se), yaw: p.yaw }; }
    const i = Math.floor(k), u = k - i;
    return { x: this.xs[i] + (this.xs[i + 1] - this.xs[i]) * u, z: this.zs[i] + (this.zs[i + 1] - this.zs[i]) * u, yaw: this.ys[i] + (this.ys[i + 1] - this.ys[i]) * u };
  }
}
/** os tempos que amarram o caminho às palavras */
const T_TURN = 13.55, T_S1 = 32.85, T_STOP = 45.6;
const R_TURN = 9.5, R_S = 30, DEG_S = 38;
const S_TURN = sCar(T_TURN), S_TURN_END = S_TURN + A(R_TURN, 90).len;
const S_S1 = sCar(T_S1), S_S_END = S_S1 + 2 * A(R_S, DEG_S).len;
/** a entrada do posto: o ramo (direita 40°, reta 2,5 m, esquerda 40°) termina com o carro parado em T_STOP */
const BR = [A(8, -40), L(2.5), A(8, 40)];
const BR_LEN = BR.reduce((a, b) => a + b.len, 0);
export const S_EXIT = sCar(T_STOP) - BR_LEN;
const ROAD_START = -80;
/** a rua inteira (a faixa da direita): reta da festa, esquina à direita, a sua rua, o S, a avenida do posto (segue longe) */
export const ROAD = new Path({ x: 0, z: 0, yaw: 0 }, ROAD_START, [L(S_TURN - ROAD_START), A(R_TURN, -90), L(S_S1 - S_TURN_END), A(R_S, DEG_S), A(R_S, -DEG_S), L(420)]);
export const BRANCH = new Path(ROAD.at(S_EXIT), S_EXIT, [...BR, L(30)]);
export const S_ROAD_END = ROAD.s1;
export const SEG = { turn: S_TURN, turnEnd: S_TURN_END, s1: S_S1, sEnd: S_S_END, exit: S_EXIT };

/** pose do seu carro no tempo t */
export const carPose = (t: number): Pose => { const s = sCar(t); return s < S_EXIT ? ROAD.at(s) : BRANCH.at(s); };
/** ponto do carro (local) -> mundo, para uma pose */
export const L2W = (p: V3, q: Pose): V3 => { const c = Math.cos(q.yaw), s = Math.sin(q.yaw); return [q.x + c * p[0] + s * p[2], p[1], q.z - s * p[0] + c * p[2]]; };
export const W2Lp = (p: V3, q: Pose): V3 => { const c = Math.cos(q.yaw), s = Math.sin(q.yaw), dx = p[0] - q.x, dz = p[2] - q.z; return [c * dx - s * dz, p[1], s * dx + c * dz]; };
/** pose de um ponto ao lado da rua: s ao longo da faixa, d metros à direita da faixa (negativo = esquerda) */
export const roadSide = (s: number, d: number, y = 0): V3 => L2W([d, y, 0], ROAD.at(s));

// ---------------- o carro prata ----------------
const S_SIL0 = -9.0;                  // parado na frente da festa (logo atrás de você)
const T_GO = 8.6, T_CATCH = 21.5;     // sai em "festa" e encosta até "tô logo atrás"
const gapAt = (t: number) => 6.0 + 2.0 * sm((t - 31.4) / 1.6) - 1.5 * sm((t - 34.9) / 1.4);   // 6 m (colado), abre um pouco na arrancada
const T_SPLIT = 42.55;                // você entra no posto; ele segue reto
const S_SPLIT = sCar(T_SPLIT) - gapAt(T_SPLIT), V_SPLIT = carSpeed(T_SPLIT);
/** s do carro prata na rua */
export const sSilver = (t: number) => {
  if (t < T_GO) return S_SIL0;
  if (t < T_CATCH) { const w = sm((t - T_GO) / (T_CATCH - T_GO)); return (1 - w) * S_SIL0 + w * (sCar(t) - gapAt(t)); }
  if (t < T_SPLIT) return sCar(t) - gapAt(t);
  const d = t - T_SPLIT, va = V_SPLIT, vb = 19, ta = 1.8;   // acelera de leve e some na avenida
  return S_SPLIT + (d < ta ? va * d + (vb - va) * d * d / (2 * ta) : va * ta + (vb - va) * ta / 2 + vb * (d - ta));
};
/** onde o prata espera no fim: do outro lado da avenida, na frente do posto, de frente para você (na contramão do seu lado) */
export const SILVER_END: Pose = (() => { const p = ROAD.at(S_EXIT + 26); return { x: p.x + Math.cos(p.yaw) * (-2 * LANE - 1.0), z: p.z - Math.sin(p.yaw) * (-2 * LANE - 1.0), yaw: p.yaw + Math.PI }; })();
export const T_SILVER_BACK = 50.5;   // a partir daqui ele já está estacionado lá (fora da tela entre 40 e 48)
export const silverPose = (t: number): Pose => (t >= T_SILVER_BACK ? SILVER_END : ROAD.at(sSilver(t)));
/** faróis do prata (0..1): acesos; piscam em "pisca"; apagam antes de encostar; no fim piscam de novo */
export const silverLights = (t: number) => {
  // duas piscadas de farol alto: 1 nas piscadas, 0,15 entre elas; −1 fora da janela
  const flash = (t0: number) => { const d = t - t0; return d < 0 || d >= 0.9 ? -1 : d < 0.12 || (d > 0.3 && d < 0.42) ? 1 : 0.15; };
  if (t >= T_SILVER_BACK) { const f = flash(E.pisca2 - 0.05); return f >= 0 ? f : 0; }
  if (t < 18.0) { const f = flash(E.pisca - 0.08); return f >= 0 ? (f === 1 ? 1.6 : 0.15) : 0.55; }
  if (t >= T_SPLIT - 1.0) return 0.55;   // storyboard: acesos quando passa reto pelo posto (apagados só nas cenas 6 e 7)
  return 0;
};

// ---------------- o carro (referencial do carro: chão em y 0, frente para −z) ----------------
export const CAR = { x0: -0.88, x1: 0.88, z0: -2.25, z1: 2.2, belt: 0.95, roof: 1.42 };
export const WHEEL_R = 0.33;
export const SEAT_D: V3 = [-0.4, 0.3, 0.42];           // o motorista (o chão do carro em y 0,3)
export const WHEEL: V3 = [-0.4, 0.93, -0.38];
export const SEAT_P: V3 = [0.4, 0.3, 1.38];            // você, no banco de trás, à direita
export const HEAD_D: V3 = [-0.4, 1.17, 0.4], HEAD_P: V3 = [0.4, 1.08, 1.4];
export const MIRROR: V3 = [0.0, 1.33, -0.24];          // o retrovisor interno (a face espelhada vira para trás)
export const PIN: V3 = [0.8, 0.975, 1.22];             // o pino da trava da porta de trás direita
/** o celular na sua mão (dentro do carro): na altura do peito, a tela inclinada para o rosto */
export const PHONE_IN: V3 = [0.33, 0.86, 1.08];
export const PHONE_TILT = -0.95;                       // rotação em x (a tela olha para cima e para trás)
/** travas: 1 em cima (abertas), 0 embaixo */
/** a trava sobe quando a câmera já está no pino (a palavra "destrava" vai de 40,04 a 40,9 s; o clique do som vai neste tempo) */
export const T_UNLOCK = 46.2;   // v2: logo depois de "destrava"
export const lockAt = (t: number) => (t < E.travas ? 1 : t < E.travas + 0.08 ? 1 - (t - E.travas) / 0.08 : t < T_UNLOCK ? 0 : t < T_UNLOCK + 0.08 ? (t - T_UNLOCK) / 0.08 : 1);

// ---------------- a tela do celular ----------------
export type PhoneState = { mode: "arrived" | "typing" | "sent" | "msg" | "dark" | "cards"; clock: string; buzz: boolean; n?: number };
/** storyboard: o tempo novo (narração N2) do quadro atual; o mundo grava aqui a cada quadro (o celular, a porta e a descida seguem a voz) */
export let TN = 0;
export const setTN = (v: number) => { TN = v; };
export const MSG_SENT = "sou eu, tô no carro errado?";
/** a tela do celular pelo tempo novo (cenas 1, 5, 6, 8 e 11 do storyboard) */
export const phoneAtN = (tn: number): PhoneState => {
  const buzz = (tn > 23.95 && tn < 24.9) || (tn > 52.1 && tn < 53.1);
  if (tn < 19.3) return { mode: "arrived", clock: "02:00", buzz: false };
  if (tn < 20.17) return { mode: "typing", clock: "02:04", buzz: false, n: Math.max(1, Math.round(MSG_SENT.length * Math.min(1, (tn - 19.3) / 0.8))) };
  if (tn < 24.0) return { mode: "sent", clock: "02:04", buzz: false };
  if (tn < 30.4) return { mode: "msg", clock: "02:05", buzz };
  if (tn < 36.2) return { mode: "dark", clock: "02:06", buzz: false };
  if (tn < 43.0) return { mode: "cards", clock: "02:07", buzz: false, n: tn < 38.75 ? 0 : tn < 39.33 ? 1 : tn < 40.47 ? 2 : 3 };
  if (tn < 52.15) return { mode: "dark", clock: "02:09", buzz: false };
  return { mode: "arrived", clock: "02:16", buzz };
};
/** a porta de trás direita (0 fechada, 1 aberta): abre em "Desce" e fica aberta */
export const doorAtN = (tn: number) => Math.min(1, Math.max(0, (tn - 50.15) / 0.45)) ** 0.7;
export const phoneAt = (t: number): PhoneState => {
  const buzz = (t > E.vibra - 0.1 && t < E.vibra + 0.9) || (t > E.vibra2 - 0.1 && t < E.vibra2 + 0.9);
  if (t < E.vibra - 0.05) return { mode: "arrived", clock: "02:00", buzz: false };
  if (t < 30.0) return { mode: "msg", clock: "02:04", buzz };
  if (t < E.vibra2 - 0.05) return { mode: "dark", clock: "02:09", buzz: false };
  return { mode: "arrived", clock: "02:16", buzz };
};
/** o tremor do celular vibrando (m) */
export const buzzAt = (t: number) => (phoneAtN(TN).buzz ? 0.0025 * Math.sin(t * 190) : 0);

// ---------------- os personagens ----------------
/** o motorista olha para trás pelo retrovisor (0 = estrada, 1 = você) e fala */
export const driverEyesAt = (t: number) => (t < E.retrovisor + 0.25 ? 0 : t < 31.4 ? 1 : t < E.desce - 0.3 ? 0 : 1);
export const driverTalkAt = (t: number) => (t > E.naoOlha - 0.05 && t < E.naoOlha + 0.9) || (t > E.desce - 0.05 && t < E.desce + 0.7)   /* v2: só "Não olha pra trás" e "Desce" */;
/** você: sentado até sair (43,9 s); depois em pé ao lado da porta de trás, no posto */
export const T_OUT = 47.55;   // storyboard: você desce logo depois de "Desce" (≈ 50,3 s no tempo novo)
export const YOU_OUT: V3 = [1.42, 0, 1.75];            // em pé (local do carro parado)
export const PHONE_OUT: V3 = [1.42, 1.12, 1.47];        // o celular na sua mão, lá fora
export const PHONE_OUT_TILT = -0.75;
export const lookBackAt = (t: number) => (t > E.janela - 0.1 && t < 8.8) || (t > E.vira && t < 25.9);

// ---------------- a câmera (chaves no referencial do carro) ----------------
const n2 = (p: V3, d: number, tilt = PHONE_TILT): V3 => { const ny = -Math.sin(tilt), nz = Math.cos(tilt); return [p[0], p[1] + ny * d, p[2] + nz * d]; };
export const PHONE_SCR = (p: V3, tilt: number): V3 => n2(p, 0.007, tilt);
/** quadro 0: de frente para a tela */
const PH = PHONE_SCR(PHONE_IN, PHONE_TILT), PHo = PHONE_SCR(PHONE_OUT, PHONE_OUT_TILT);
export const FRAME0_POS: V3 = n2(PHONE_IN, 0.24);
/** storyboard v2 (05/12/2026): as chaves estão no TEMPO NOVO (narração N2, 62,1 s), no referencial do carro; a cena anda pelo f29.TW.
 *  Teste de luz v2: um corte limpo a cada mudança de ideia (CUTS29). Cada trecho entre cortes é uma spline própria; o limite de giro
 *  recomeça no corte. Antes, as viradas de 180° em menos de 1 s deixavam a câmera atrasada olhando para o banco (quadro preto). */
export const CUTS29: number[] = [3.5, 8.7, 12.0, 19.3, 20.6, 22.6, 24.0, 27.14, 30.4, 34.6, 36.2, 41.4, 43.0, 48.7, 50.0, 52.9];
export const TRAVEL29: [number, V3, V3, number][] = [
  // cena 1 (0–3,5 s) "Seu motorista chegou...": de dentro, entre os bancos da frente; você no banco de trás, o motorista em silhueta no canto
  [0.0, [-0.04, 1.32, 0.72], [0.4, 1.06, 1.38], 56],
  [3.5, [0.02, 1.3, 0.86], [0.4, 1.07, 1.38], 48],
  // cena 2 (3,5–8,7 s) a festa: a calçada, os convidados e a luz da festa; depois vira para o prata, que pisca
  [3.5, [2.6, 1.3, 7.2], [4.5, 1.4, 13.0], 50],
  [4.6, [2.6, 1.3, 6.5], [4.5, 1.4, 12.5], 50],
  [6.0, [2.6, 1.3, 5.4], [1.0, 1.0, 9.5], 48],
  [6.8, [2.4, 1.25, 4.4], [0.4, 0.8, 9.0], 46],
  [8.7, [2.2, 1.3, 3.4], [0.4, 0.8, 9.0], 44],
  // cena 3 (8,7–12 s) "Aquele era o seu. O homem no volante...": por cima do seu ombro, desliza até o retrovisor (os olhos)
  [8.7, [0.04, 1.3, 1.6], [0.0, 1.2, -0.24], 50],   /* pente fino: antes [0.25,1.3,1.75] = sua cabeça tapava meia tela 8,7–9,7 s */
  [10.5, [0.15, 1.3, 1.2], MIRROR, 44],
  [12.0, [0.08, 1.3, 0.45], MIRROR, 36],
  // cena 4 (12–19,3 s) o dilema: você de frente (atrás do cartão A/B desfocado), push-in lento
  [12.0, [-0.04, 1.32, 0.72], [0.4, 1.06, 1.38], 56],
  [16.0, [-0.01, 1.31, 0.8], [0.4, 1.06, 1.38], 50],
  [19.3, [0.02, 1.3, 0.88], [0.4, 1.06, 1.38], 46],
  // cena 5 (19,3–22,6 s) "Você manda a mensagem. Ele passa direto pela sua casa.": o celular digitando; corta para fora: o carro passando pelas casas da calçada
  [19.3, n2(PHONE_IN, 0.27), PH, 40],
  [20.6, n2(PHONE_IN, 0.24), PH, 40],
  [20.6, [1.7, 1.45, -3.4], [0.6, 0.35, 2.6], 50],
  [22.6, [1.6, 1.4, -2.9], [0.6, 0.55, 2.8], 46],
  // cena 6 (22,6–30,4 s) as travas -> o celular vibra ("Tô logo atrás de vocês") -> o vidro de trás: o prata colado, de farol apagado
  [22.6, [0.58, 1.09, 0.98], [0.8, 1.02, 1.22], 38],
  [24.0, [0.62, 1.07, 1.06], [0.8, 1.01, 1.22], 31],
  [24.0, n2(PHONE_IN, 0.27), PH, 40],
  [27.14, n2(PHONE_IN, 0.22), PH, 37],
  [27.14, [-0.15, 1.22, 1.25], [0.1, 1.0, 9.0], 48],   /* pente fino: antes [0.2,1.22,1.15], na frente da sua cabeça (olhava através dela) */
  [28.4, [0.12, 1.17, 1.8], [0.1, 0.9, 8.0], 40],
  [30.4, [0.1, 1.18, 1.95], [0.1, 0.85, 8.0], 33],
  // cena 7 (30,4–36,2 s) o retrovisor (os olhos encaram, "Não olha pra trás"); "Ele acelera": corta para fora, baixo na frente do carro (o prata atrás, apagado)
  [30.4, [0.05, 1.27, 0.75], MIRROR, 38],
  [31.7, [0.06, 1.29, 0.3], MIRROR, 30],
  [33.9, [0.05, 1.3, 0.12], MIRROR, 28],
  [34.6, [0.05, 1.3, 0.1], MIRROR, 27],
  [34.6, [-2.0, 0.5, -3.8], [0.2, 0.6, 3.0], 46],
  [36.2, [-1.7, 0.45, -3.2], [0.2, 0.6, 3.0], 40],
  // cena 8 (36,2–43 s) "Você vê": o celular com os três cartões (nome, festa, rua); depois o seu rosto
  [36.2, n2(PHONE_IN, 0.31), PH, 42],
  [41.4, n2(PHONE_IN, 0.22), PH, 37],
  [41.4, [-0.04, 1.32, 0.74], [0.4, 1.08, 1.38], 54],
  [43.0, [0.02, 1.3, 0.88], [0.4, 1.08, 1.38], 46],
  // cena 9 (43–48,7 s) por cima do carro: o posto (a cena mais clara), a viatura, o prata passando reto ao fundo
  [43.0, [0.6, 2.4, 2.4], [3.0, 1.5, -20], 50],
  [45.0, [1.2, 4.2, 3.2], [5.0, 1.5, -18], 50],
  [46.4, [-0.8, 5.6, 3.5], [6.0, 1.0, -16], 50],
  [47.6, [-1.6, 6.0, 3.0], [-6.0, 1.0, 2.0], 48],
  [48.7, [-2.0, 5.4, 2.6], [-6.0, 1.0, -10.0], 46],
  // cena 10a (48,7–50 s) a trava sobe ("A porta destrava")
  [48.7, [0.56, 1.1, 0.98], PIN, 42],
  [50.0, [0.62, 1.07, 1.06], PIN, 34],
  // cena 10b (50–52,9 s) "Desce": baixo, na calçada: a porta abre e os pés descem; sobe até você respirando
  [50.0, [2.1, 0.38, 0.45], [1.2, 0.14, 1.45], 46],
  [50.95, [2.2, 0.42, 0.6], [1.4, 0.22, 1.7], 46],
  [51.8, [2.9, 1.4, 0.2], [1.42, 1.15, 1.75], 46],
  [52.9, [2.6, 1.42, 0.5], [1.42, 1.25, 1.75], 42],
  // cena 11/12 (52,9–62,1 s) o celular ("Seu motorista chegou"); por cima do ombro: do outro lado da rua o prata pisca; fecha devagar (CTA)
  [52.9, n2(PHONE_OUT, 0.33, PHONE_OUT_TILT), PHo, 42],
  [53.9, n2(PHONE_OUT, 0.26, PHONE_OUT_TILT), PHo, 40],
  [54.6, [2.1, 1.7, 1.45], PHo, 46],
  [55.4, [3.12, 1.92, 3.23], [-9.9, 1.0, -13.8], 42],
  [57.6, [3.06, 1.9, 3.15], [-9.9, 1.0, -13.8], 40],
  [62.13, [2.98, 1.88, 3.05], [-9.9, 1.0, -13.8], 34],
];
// ---------------- v2: o tempo novo (narração N2, 62,1 s) -> o tempo da cena ----------------
/** pares [tempo novo, tempo da cena]; no dilema (11,9 a 19,2 s) a cena anda devagar; o resto segue as palavras */
const TW_K: [number, number][] = [[0, 0], [1.0, 2.0], [2.3, 3.4], [3.52, 3.96], [5.96, 4.98], [7.76, 6.58], [8.9, 8.3], [9.72, 9.14], [10.86, 11.08],
  [11.9, 11.5], [19.2, 12.2], [22.0, 16.64], [22.63, 17.44], [24.02, 18.46], [25.58, 20.58], [27.14, 22.4], [28.54, 23.72], [29.99, 25.26],
  [30.71, 26.06], [33.1, 28.66], [34.63, 31.52], [35.43, 32.38], [38.2, 35.0], [44.77, 41.56], [46.41, 43.12], [47.61, 44.36], [48.52, 45.38],
  [49.39, 46.04], [50.18, 47.2], [50.9, 49.4], [51.1, 49.7], [51.6, 51.0], [52.2, 52.1], [53.5, 54.0], [55.0, 54.66], [56.96, 56.48],
  [59.6, 57.0], [60.6, 57.5], [61.4, 58.05], [62.13, 58.5]];
/** interpolação monotônica (PCHIP): sem trancos de velocidade nas emendas */
const TW_M: number[] = (() => { const n = TW_K.length, d: number[] = [], m: number[] = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((TW_K[i + 1][1] - TW_K[i][1]) / (TW_K[i + 1][0] - TW_K[i][0]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) { if (d[i - 1] * d[i] <= 0) m[i] = 0; else { const h0 = TW_K[i][0] - TW_K[i - 1][0], h1 = TW_K[i + 1][0] - TW_K[i][0]; m[i] = 3 * (h0 + h1) / ((2 * h1 + h0) / d[i - 1] + (h1 + 2 * h0) / d[i]); } }
  return m; })();
export const TW = (t: number): number => {
  const K = TW_K; if (t <= 0) return t; if (t >= K[K.length - 1][0]) return K[K.length - 1][1] + (t - K[K.length - 1][0]);
  let i = 0; while (t > K[i + 1][0]) i++;
  const h = K[i + 1][0] - K[i][0], u = (t - K[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * K[i][1] + (u3 - 2 * u2 + u) * h * TW_M[i] + (-2 * u3 + 3 * u2) * K[i + 1][1] + (u3 - u2) * h * TW_M[i + 1];
};
/** pose do referencial no tempo t (o carro; congela quando para) */
export const frameAt = (t: number): Pose => carPose(Math.min(t, T_STOP + 0.5));
export const W2L = (p: V3, t: number): V3 => W2Lp(p, frameAt(t));
export const toWorld = (p: V3, t: number): V3 => L2W(p, frameAt(t));
/** pontos do mundo para a mira */
const SIL_C = (t: number): V3 => { const q = silverPose(t); return L2W([0, 0.8, 0], q); };
export const HOUSE_S = SEG.turnEnd + 9.0;                     // a sua casa: à direita, logo depois da esquina
export const HOUSE: V3 = roadSide(HOUSE_S, CURB_R + WALK + 5.0, 1.6);
export const STATION_CANOPY: V3 = L2W([10, 4.6, -14], ROAD.at(S_EXIT));
export const POLICE_POS: Pose = (() => { const q = ROAD.at(S_EXIT); const p = L2W([17.5, 0, -5.0], q); return { x: p[0], z: p[2], yaw: q.yaw - 0.9 }; })();
/** a mira (tempo novo; o ponto é calculado no tempo da cena) */
const atS = (f: (ts: number) => V3) => (tn: number) => { const ts = TW(tn); return W2L(f(ts), ts); };
export const AIM29: [number, number, ((t: number) => V3) | null][] = [
  [0, 6.3, null], [6.6, 7.95, atS(SIL_C)], [8.6, 28.1, null], [28.4, 30.05, atS(SIL_C)], [30.4, 43.4, null], [43.7, 44.9, atS(() => STATION_CANOPY)],
  [46.2, 46.6, atS(() => L2W([0, 1.0, 0], POLICE_POS))], [47.4, 48.6, atS(SIL_C)], [48.7, 55.0, null], [55.4, 63, atS(SIL_C)],
];
export const KICKS29: number[] = [22.65];   // tempo novo: "travas"
