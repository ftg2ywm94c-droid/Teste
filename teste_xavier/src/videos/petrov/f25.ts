// Vídeo 25 "O alarme dos 5 mísseis" (canal E se?, pt; Você decide + fatos reais; roteiros/25_petrov.md).
// Um mundo só (ESTILO §10/§11): o bunker de alerta (a tela grande do mapa, a fileira de consoles, a plataforma do oficial de
// serviço com a mesa, o telefone e o diário de bordo, o osciloscópio do radar em terra, o relógio de parede) e, longe dali,
// a órbita (a Terra com nuvens, o satélite e o sol refletido nas nuvens). A câmera mergulha na tela e sai na órbita
// (a única passagem por dissolvência, com a tela enchendo o quadro) e volta pelo mesmo caminho.
// Tempos: palavras de narracao/25_narracao.mp3 (analysis/narracao/25_words.json).
export type V3 = [number, number, number];
const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const sm = (x: number) => { const u = c01(x); return u * u * (3 - 2 * u); };

export const TOTAL25 = 1845;   // 61,5 s (narração 56,5 s + 5 s do cartão final "Comenta A ou B": passa de 60 s no TikTok)

/** marcos (s), das palavras do áudio */
export const E = {
  computador: 0.18, lancado: 1.84, voce0: 2.78, d26: 3.44, y1983: 4.66, pouco: 6.42, meia: 7.06, plantao: 8.28, bunker: 8.78,
  ceu: 9.78, uniao: 10.14, tela: 11.44, pisca: 11.58, mais1: 12.3, mais2: 13.34, cinco: 14.06, botao: 15.42, trabalho: 16.54,
  telefonema: 17.2, ataque: 18.94, chefes: 19.82, revidar: 20.8, nucleares: 21.86, mas: 22.9, bate: 23.7, estados: 24.52,
  so: 27.02, cinco2: 27.28, radar: 28.16, nada: 29.62, segundos: 30.74, A: 31.74, B: 34.02, petrov: 36.76, escolheu: 37.7,
  certeza: 39.1, anos: 39.8, cinquenta: 41.32, sol: 42.84, nuvens: 43.94, satelite: 45.28, premio: 46.22, bronca: 47.1,
  diario: 49.1, historia: 50.16, segredo: 50.98, quinze: 51.56, voce: 52.76, mundo: 54.1, falha: 54.64, comenta: 55.4, fim: 56.5,
};

// ---------------- geografia do bunker (metros; a tela fica ao norte = +z) ----------------
export const ROOM = { x0: -9, x1: 9, z0: -4, z1: 13, h: 6.2 };
export const SCREEN = { x0: -6.2, x1: 6.2, y0: 1.4, y1: 5.6, z: 12.85 };            // a tela grande do mapa (virada para -z)
export const SCREEN_C: V3 = [0, (SCREEN.y0 + SCREEN.y1) / 2, SCREEN.z];
export const PLAT = { x0: -4.5, x1: 4.5, z0: -4, z1: 3.4, y: 0.8 };                  // a plataforma do oficial (degrau de 0,8 m)
export const DESK = { x0: -1.5, x1: 1.5, z0: 1.55, z1: 2.35, top: PLAT.y + 0.76 };   // a mesa dele, de frente para a tela
export const PETROV: V3 = [0.15, PLAT.y, 1.05];                                      // em pé atrás da mesa
export const PHONE: V3 = [0.85, DESK.top, 1.95];                                     // o telefone (base) na mesa, à direita dele
export const LOGBOOK: V3 = [-0.55, DESK.top, 1.9];                                   // o diário de bordo, à esquerda
export const SCOPE: V3 = [-1.95, PLAT.y + 1.2, 1.9];                                 // o osciloscópio do radar em terra (console ao lado da mesa: pente fino, perto do rosto dele para a câmera não varrer parede vazia)
export const CLOCK: V3 = [0.35, 3.6, -3.94];                                          // relógio de parede atrás dele (parede sul, virado para +z): ele e o relógio no mesmo quadro
export const ROW_Z = 7.2;                                                            // a fileira de consoles dos operadores (nível de baixo)
export const OPS: V3[] = [[-3.2, 0, 6.35], [2.9, 0, 6.35]];                          // dois operadores, de pé entre a plataforma e os consoles
export const BOSS: V3 = [-0.8, PLAT.y, 0.8];                                        // o superior (a bronca), do lado do diário

// ---------------- a órbita (longe do bunker, no mesmo mundo) ----------------
export const ORB = { x: 5000, y: 0, z: 0 };
export const EARTH_R = 1200;
export const EARTH_C: V3 = [ORB.x, ORB.y - EARTH_R - 700, ORB.z + 380];   // pente fino: a câmera ~700 m acima (de perto, os continentes viravam borrão)               // a Terra embaixo e à frente (o limbo curvo no alto do quadro)
export const SAT: V3 = [ORB.x + 2.0, ORB.y + 1.0, ORB.z + 6.0];                      // o satélite de alerta
export const GLINT: V3 = [ORB.x - 46.8, ORB.y - 695.6, ORB.z + 516.0];   // 10 m acima das nuvens (o sprite não entra na casca)                      // o brilho do sol no topo das nuvens (aproximado: na casca das nuvens)
export const SUN_ORB: V3 = [-0.3, 0.85, -0.2];   // pente fino: mais alto, para a Terra visível ficar clara                                      // de onde vem o sol na órbita (baixo, rasante)
// ---- v3: os dois portais ----
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], nrm = (a: V3): V3 => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const crs = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
/** o telescópio do satélite aponta para o brilho nas nuvens (foi ele que o satélite viu); a lente fica na boca do tubo */
export const TEL_C: V3 = [SAT[0] + 0.1, SAT[1] - 0.35, SAT[2] + 0.6];
export const TEL_A: V3 = nrm(sub(GLINT, TEL_C));
export const TEL_LEN = 0.6, LENS_R = 0.38;
export const LENS: V3 = [TEL_C[0] + TEL_A[0] * (TEL_LEN / 2 - 0.02), TEL_C[1] + TEL_A[1] * (TEL_LEN / 2 - 0.02), TEL_C[2] + TEL_A[2] * (TEL_LEN / 2 - 0.02)];
/** o plano da imagem da tela (world25: quad em SCREEN.z − 0,06) */
export const SCREEN_ZP = 12.85 - 0.06;
const S1: V3 = [0, 3.5, SCREEN_ZP];
/** rotação que leva o referencial (frente fa, sem rolagem) ao referencial (frente fb, sem rolagem) */
const frameMap = (fa: V3, fb: V3) => {
  const up: V3 = [0, 1, 0], ra = nrm(crs(fa, up)), ua = crs(ra, fa), rb = nrm(crs(fb, up)), ub = crs(rb, fb);
  return (v: V3): V3 => { const x = v[0] * ra[0] + v[1] * ra[1] + v[2] * ra[2], y = v[0] * ua[0] + v[1] * ua[1] + v[2] * ua[2], z = v[0] * fa[0] + v[1] * fa[1] + v[2] * fa[2];
    return [x * rb[0] + y * ub[0] + z * fb[0], x * rb[1] + y * ub[1] + z * fb[1], x * rb[2] + y * ub[2] + z * fb[2]]; };
};
/** entrada: olhar para a tela (+z) = olhar 45° para baixo na órbita; o centro da tela = W1 */
const W1: V3 = [ORB.x - 3.74, ORB.y + 9.89, ORB.z - 0.58],   // em cima do satélite: pela janela, a Terra com o brilho e o satélite embaixo
  R1 = frameMap([0, 0, 1], [0, -Math.SQRT1_2, Math.SQRT1_2]);
export const toOrbit = (p: V3): V3 => { const q = R1(sub(p, S1)); return [W1[0] + q[0], W1[1] + q[1], W1[2] + q[2]]; };
/** saída: entrar na lente (−TEL_A) = sair da tela para dentro da sala (−z, 3° para cima); escala 4 (a lente é pequena) */
const S2 = 4, R2 = frameMap([-TEL_A[0], -TEL_A[1], -TEL_A[2]], nrm([0, Math.sin(0.052), -Math.cos(0.052)]));
export const toBunker = (p: V3): V3 => { const q = R2(sub(p, LENS)); return [S1[0] + S2 * q[0], S1[1] + S2 * q[1], S1[2] + S2 * q[2]]; };
const SIDE: V3 = nrm(crs(TEL_A, [0, 1, 0])), SIDE_ = SIDE;
/** arco em volta da lente, no plano do eixo do telescópio: φ = 0 na frente da lente, 90° de lado (por cima), 140° atrás e em cima */
// o plano do arco fica a 70° entre "por cima" e "de lado": a câmera nunca olha reto para baixo (sem giro de imagem no zênite)
const S2V: V3 = nrm(crs(TEL_A, SIDE_)), ARCV: V3 = nrm([0, 1, 2].map((i) => Math.sin(1.22) * SIDE_[i] - Math.cos(1.22) * S2V[i]) as V3);   // 70° para o lado
const arcPt = (deg: number, R: number): V3 => { const c = Math.cos((deg * Math.PI) / 180), s = Math.sin((deg * Math.PI) / 180);
  return [LENS[0] + R * (c * TEL_A[0] + s * ARCV[0]), LENS[1] + R * (c * TEL_A[1] + s * ARCV[1]), LENS[2] + R * (c * TEL_A[2] + s * ARCV[2])]; };
const lensPt = (k: number, sd: number): V3 => [LENS[0] + TEL_A[0] * k + SIDE[0] * sd, LENS[1] + TEL_A[1] * k + SIDE[1] * sd, LENS[2] + TEL_A[2] * k + SIDE[2] * sd];

// ---------------- estados pelo tempo ----------------
/** alarme ligado (tela vermelha, sirene, luzes vermelhas girando): do quadro 0 até ele relatar a falha; volta no fim (loop) */
export const alarmOn = (t: number) => t < 40.4 || t > 55.0;
/** quantos mísseis a tela mostra */
export const missiles = (t: number) => (t > 55.0 ? 1 : t < 12.3 ? 1 : t < 12.9 ? 2 : t < 13.5 ? 3 : t < 14.06 ? 4 : 5);
/** a tela pisca em vermelho (o letreiro "СТАРТ") */
export const blinkOn = (t: number) => alarmOn(t) && Math.floor(t * 2.4) % 2 === 0;
/** o fone: 0 no gancho; 1 no ouvido dele (pega em "escolheu") */
export const handsetAt = (t: number) => (t < 37.3 ? 0 : t < 41.6 ? sm((t - 37.3) / 0.6) : 1 - sm((t - 41.6) / 0.6));
/** a mão dele chegando perto do fone (hesita) antes de pegar */
export const hoverAt = (t: number) => (t < 18.6 ? 0 : t < 22.6 ? sm((t - 18.6) / 1.0) : t < 31.0 ? 1 - 0.4 * sm((t - 22.6) / 0.8) : 0.6 + 0.4 * sm((t - 31.0) / 0.8));
/** a pasta "СЕКРЕТНО" fechando por cima do diário (0 aberta ao lado, 1 fechada em cima) */
export const folderAt = (t: number) => sm((t - 50.6) / 0.9);
/** o superior em cena */
export const bossOn = (t: number) => t > 45.0 && t < 52.6;   // v3: já está na sala quando a câmera sai da tela
/** v3 (pedido do usuário: "mergulho de câmera único"): sem dissolvência. A tela do mapa vira uma janela para a órbita
 *  (PORTAL_IN: a janela acende de cima para baixo em 0,3 s e a câmera entra nela; quando a tela enche o quadro, a câmera
 *  já está na órbita) e a lente do telescópio do satélite é uma janela para o bunker (PORTAL_OUT: a câmera entra na lente
 *  e sai pela tela, dentro da sala). [início da janela, troca]; na troca o quadro inteiro já é o outro lado. */
export const PORTAL_IN = [42.05, 43.22] as const, PORTAL_OUT = [45.35, 46.05] as const, PIN_WIPE = 0.3;
export const ORB_IN = [PORTAL_IN[1], PORTAL_IN[1]] as const, ORB_OUT = [PORTAL_OUT[1], PORTAL_OUT[1]] as const;
/** o elenco depende do plano (bunker), não do tempo: na janela da lente o bunker aparece com as pessoas */
export const inOrbit = (_t: number) => false;
/** luz do bunker: 0 normal (fluorescente), 1 alarme */
export const alarmK = (t: number) => (alarmOn(t) ? 1 : 0);
/** pulso das luzes vermelhas giratórias (0..1) */
export const beaconAt = (t: number) => (alarmOn(t) ? 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * 0.9) : 0);

// ---------------- câmera contínua (t, posição, mira, fov) ----------------
export const ZOOM_OUT25 = 1.12;
const SC = SCREEN_C, PH = PHONE, PT = PETROV, OP2: V3 = [OPS[1][0], 1.45, OPS[1][2]];
const FACE: V3 = [PT[0], PT[1] + 1.55, PT[2]];
const OP1: V3 = [OPS[0][0], 1.45, OPS[0][2]];
const LAMP: V3 = [-1.15, DESK.top + 0.42, 1.96];   // a luminária de mesa (world25.ts)
const bez3 = (a: V3, c: V3, b: V3, u: number): V3 => [0, 1, 2].map((i) => (1 - u) * (1 - u) * a[i] + 2 * u * (1 - u) * c[i] + u * u * b[i]) as V3;
const LAMP_C: V3 = [0, 1, 2].map((i) => 2 * LAMP[i] - (FACE[i] + SCOPE[i]) / 2) as V3;   // controle da curva: em u=0,5 a mira passa na luminária
export const TRAVEL_BUNKER: [number, V3, V3, number][] = [
  [0.0, [0.4, 3.4, 8.9], [0.0, 3.6, SC[2]], 52],                              // a tela vermelha: "um míssil foi lançado"
  [1.5, [1.2, 3.1, 7.6], [0.2, 3.3, SC[2]], 54],                              // v3: mais para o lado (a virada até ele fica menor)
  [3.0, [2.2, 2.9, 5.2], [PT[0], PT[1] + 1.2, PT[2]], 50],                    // recua por cima dos consoles e vira: ele na plataforma
  [4.6, [1.9, 2.6, 4.8], [PT[0], PT[1] + 1.25, PT[2]], 44],                   // 26 de setembro de 1983
  [6.4, [0.65, 2.8, 4.5], [CLOCK[0], CLOCK[1] - 0.5, CLOCK[2]], 36],           // sobe o olhar: o relógio atrás dele (pouco depois da meia-noite)
  [8.3, [2.6, 2.5, 4.6], [PT[0] + 0.4, PT[1] + 1.2, PT[2] + 0.4], 46],        // de plantão
  [10.2, [2.6, 3.4, 5.2], [0.0, 3.0, SC[2]], 56],                             // o bunker que vigia o céu: a sala e a tela
  [11.5, [1.4, 3.0, 4.9], [0.0, 3.3, SC[2]], 52],                             // a tela pisca
  [14.1, [1.0, 2.8, 5.6], [0.0, 3.4, SC[2]], 46],                             // cinco
  [14.95, [3.0, 2.7, 4.6], [0.5, 2.2, 2.0], 46],                              // v3: vai para o lado enquanto vira da tela para ele e o telefone
  [15.6, [2.5, 2.5, 3.6], [PH[0], PH[1] + 0.1, PH[2]], 44],                   // desce para a mesa: nenhum botão...
  [17.3, [1.6, 2.15, 2.9], [PH[0], PH[1] + 0.08, PH[2]], 40],                 // ...um telefone
  [19.0, [1.2, 2.25, 3.35], [0.55, PT[1] + 1.25, 1.45], 42],                  // ele e o telefone
  [21.9, [0.9, 2.3, 3.0], [0.4, PT[1] + 1.35, 1.25], 40],                     // armas nucleares
  [23.7, [0.4, 2.35, 2.75], FACE, 38],                                        // não bate (o rosto)
  [26.4, [0.2, 2.35, 2.65], FACE, 36],                                        // só cinco?
  [27.8, [-0.35, 2.4, 3.35], [-1.15, DESK.top + 0.42, 1.96], 42],             // v2: recua um pouco na virada (rosto, luminária, radar)
  [28.2, [-0.6, 2.3, 3.0], [SCOPE[0], SCOPE[1], SCOPE[2]], 40],               // o radar em terra
  [29.8, [-0.9, 2.25, 2.65], [SCOPE[0], SCOPE[1], SCOPE[2]], 36],             // não mostra nada
  [30.8, [0.15, 2.4, 2.55], FACE, 34],                                        // você tem segundos
  [31.8, [1.3, 3.0, 3.3], [0.45, DESK.top + 0.2, 1.5], 42],                         // de cima: ele, a mão e o telefone (A ou B)
  [36.6, [1.25, 3.05, 3.25], [0.45, DESK.top + 0.2, 1.5], 40],
  [37.9, [1.3, 2.4, 3.0], [0.4, PT[1] + 1.4, 1.2], 40],                       // ele pega o fone
  [41.3, [0.95, 2.4, 2.75], [0.3, PT[1] + 1.45, 1.1], 37],                    // cinquenta por cento
  [42.0, [2.6, 2.85, 2.7], [0.3, PT[1] + 1.4, 1.1], 42],                      // v3: vai para o lado dele (ele e a sala no mesmo giro)...
  [42.45, [1.7, 3.1, 4.4], [0.0, 3.4, SC[2]], 46],                            // ...e vira para a tela (antes virava em 0,25 s)
  [43.3, [0.0, 3.5, 11.9], [0.0, 3.5, SC[2] + 1], 40],                        // ...e mergulha nela (a tela enche o quadro)
  [43.7, [0.0, 3.5, 13.4], [0.0, 3.5, SC[2] + 2], 40],                        // v3: continua andando através da tela (a câmera já está na órbita)
];
/** v3: os dois primeiros pontos (a entrada pela janela) são feitos em story.ts a partir da câmera do bunker (toOrbit) */
export const TRAVEL_ORBIT: [number, V3, V3, number][] = [
  [44.35, arcPt(140, 10), [GLINT[0], GLINT[1], GLINT[2]], 42],   // em cima do satélite, de lado: o brilho nas nuvens (o raio de luz sobe até ele)
  [44.95, arcPt(95, 6), LENS, 40],                                // a mira sobe pelo raio até o telescópio; a câmera dá a volta em torno dele...
  [45.45, arcPt(35, 2.4), LENS, 40],                              // ...e pela frente: a lente
  [45.85, lensPt(1.15, 0.0), LENS, 40],                           // no eixo do telescópio (o giro acaba antes da troca)
  [46.05, lensPt(0.62, 0.0), LENS, 40],                           // entra na lente
  [46.4, lensPt(-0.4, 0.0), LENS, 40],                            // (só para a tangente: a troca é antes)
];
export const TRAVEL_BACK: [number, V3, V3, number][] = [
  // v3: os primeiros pontos (a saída pela tela, vinda da lente) são feitos em story.ts (toBunker)
  [46.8, [0.0, 2.9, 5.0], [-0.3, PT[1] + 1.3, 1.0], 48],                      // o prêmio dele?
  [47.6, [-0.2, 2.6, 4.6], [-0.33, PT[1] + 1.25, 0.95], 46],                   // uma bronca (o superior aponta o diário)
  [49.1, [-0.45, 2.25, 2.8], [LOGBOOK[0], LOGBOOK[1], LOGBOOK[2]], 36],       // o diário de bordo (pente fino: baixo o bastante para a mesa esconder as pernas e a sombra no piso)
  [50.4, [-0.5, 2.2, 2.75], [LOGBOOK[0], LOGBOOK[1], LOGBOOK[2]], 34],        // segredo: a pasta fecha
  [52.0, [-0.48, 2.2, 2.75], [LOGBOOK[0], LOGBOOK[1], LOGBOOK[2]], 34],
  [53.0, [0.3, 2.4, 2.9], FACE, 38],                                          // e você...
  [54.6, [2.4, 2.75, 3.2], [0.15, PT[1] + 1.3, 1.1], 44],                     // ...teria apostado o mundo numa falha? (v3: de lado, para a virada até a tela ser menor)
  [56.0, [0.6, 3.1, 5.6], [0.0, 3.5, SC[2]], 50],                             // a tela volta a piscar
  [61.5, [0.4, 3.4, 8.9], [0.0, 3.6, SC[2]], 52],                             // = quadro 0 (loop)
];
/** a mira trava no assunto de cada trecho (§11). [início, fim, ponto(t)]; null = mira da spline */
export const AIM25: [number, number, ((t: number) => V3) | null][] = [
  [0.0, 1.1, () => [0.1, 3.4, SC[2]]], [2.85, 5.3, () => [PT[0], PT[1] + 1.2, PT[2]]], [5.8, 6.9, () => [CLOCK[0], CLOCK[1] - 0.5, CLOCK[2]]],
  // v2 (pente fino da entrega): a virada de 9,6 s passava pelo chão (o operador 2 fica logo abaixo da câmera).
  // Agora vai dele para o operador 1, do outro lado da sala, e daí para a tela: a sala inteira passa no quadro.
  [7.3, 8.85, () => [PT[0] + 0.3, PT[1] + 1.2, PT[2] + 0.3]], [9.5, 9.75, () => OP1], [10.45, 14.1, null], [15.65, 18.2, () => [PH[0], PH[1] + 0.08, PH[2]]],
  [18.6, 22.6, null], [23.4, 27.35, () => FACE],
  // v2: a mira desliza do rosto até o radar passando pela luminária da mesa (curva pelo meio dela), em vez de virar em 0,3 s e mostrar parede
  [27.35, 28.45, (t: number) => bez3(FACE, LAMP_C, SCOPE, sm((t - 27.35) / 1.1))], [28.45, 29.7, () => SCOPE], [30.45, 31.2, () => FACE], [31.9, 36.6, () => [0.45, DESK.top + 0.25, 1.5]],
  [37.6, 41.5, () => [PT[0] + 0.05, PT[1] + 1.4, PT[2]]], [42.6, 43.4, () => [0.0, 3.5, SC[2]]],
  [46.05, 46.2, null], [46.75, 48.6, () => [-0.33, PT[1] + 1.3, 0.92]], [49.0, 52.3, () => [LOGBOOK[0], LOGBOOK[1] + 0.02, LOGBOOK[2]]], [52.8, 54.7, () => FACE], [55.7, 61.5, () => [0.0, 3.5, SC[2]]],
];
/** a órbita: a mira trava no brilho das nuvens e depois no satélite */
export const AIM_ORB: [number, number, ((t: number) => V3) | null][] = [
  [43.22, 43.5, null], [43.8, 44.15, () => GLINT], [45.05, 46.5, () => LENS],   // v3: da lente o reflexo (o raio de luz) leva a mira até a lente
];
