// "Ele fechou a porta e o ar acabou" — roteiro numérico (câmera + atuação + eventos), arquivo puro usado pela composição e
// pelos testes (tools/camara/check_*.mjs). Tempo em s na narração com ritmo (stories/camara-de-ar-v2/words.json, 56,87 s, roteiro v2).
// Mundo em metros (src/camara/mundo.ts). Câmera: posição p, alvo a, fov (40–50); movimentos sobrepostos com curva nomeada.
function bezier(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t) => ((ax * t + bx) * t + cx) * t, sy = (t) => ((ay * t + by) * t + cy) * t, dsx = (t) => (3 * ax * t + 2 * bx) * t + cx;
  return (x) => { if (x <= 0) return 0; if (x >= 1) return 1; let t = x; for (let i = 0; i < 8; i++) { const d = dsx(t); if (Math.abs(d) < 1e-6) break; t -= (sx(t) - x) / d; } return sy(Math.min(1, Math.max(0, t))); };
}
export const CURVA = {pico: bezier(0.825, 0, 0.15, 1), picoSuave: bezier(0.695, 0, 0.29, 1), freioLongo: bezier(0.35, 0, 0, 1)};
const cl = (x) => Math.min(1, Math.max(0, x));
export const ease = (t, a, b, f = CURVA.picoSuave) => f(cl((t - a) / (b - a)));
const lerp = (a, b, w) => a + (b - a) * w;
export const DURACAO = 57.4;
export const ROSTO_M = 0.298;

// ---------------------------------------------------------------- CÂMERA
// cada movimento leva a câmera de onde ela estiver até k (p = posição, a = alvo, fov) entre t0 e t1 com a curva nomeada; vizinhos
// se sobrepõem 0,3–1,3 s (a velocidade nunca zera); a chegada (t1) cai na palavra-chave. push = empurrão (fração da distância).
export const CAM = {
  k0: {p: [-4.5, 2.45, -4.5], a: [0.45, 0.95, -3.3], fov: 50},
  movs: [
    {nome: 'B1 GALPÃO gancho: aproxima de Rafael na porta + Rival rindo ao lado (chega em "minutos")', t0: 0.0, t1: 2.9, curva: 'freioLongo', k: {p: [-3.45, 2.25, -4.2], a: [0.45, 1.0, -3.3], fov: 50}},
    {nome: 'B1 push-in de impacto em "minutos"', t0: 2.5, t1: 2.9, curva: 'picoSuave', push: 0.12, solta: [3.0, 4.2]},
    {nome: 'B2 viagem: vai para trás do Rafael entrando pela porta (chega em "câmara")', t0: 1.7, t1: 5.9, curva: 'picoSuave', k: {p: [-0.35, 2.7, -5.3], a: [0.3, 0.1, -0.6], fov: 46}},
    {nome: 'B2 viagem: atravessa o vão da porta para dentro (chega em "laboratório")', t0: 4.7, t1: 7.0, curva: 'picoSuave', k: {p: [-0.3, 1.75, -1.75], a: [0.4, 0.05, 0.9], fov: 48}},
    {nome: 'B2 DENTRO: sobe e revela sensor, cadeira e mesa (chega em "sentado")', t0: 5.8, t1: 8.3, curva: 'picoSuave', k: {p: [-1.25, 2.55, -1.3], a: [0.0, 0.35, 0.7], fov: 48}},
    {nome: 'B2 desliza até o dinheiro na mesa (chega em "mil")', t0: 7.1, t1: 9.5, curva: 'freioLongo', k: {p: [-0.35, 1.95, 2.3], a: [-1.3, 0.8, 0.9], fov: 40}},
    {nome: 'B3 abre para o Rafael aceitando, porta aberta ao fundo (chega em "aceitou")', t0: 8.3, t1: 11.0, curva: 'picoSuave', k: {p: [0.2, 2.0, 2.6], a: [1.35, 0.6, -0.6], fov: 45}},
    {nome: 'B3 vira para a porta: Rival rindo no galpão (chega em "riu")', t0: 10.4, t1: 12.7, curva: 'picoSuave', k: {p: [0.6, 1.9, 1.35], a: [0.05, 1.2, -3.3], fov: 42}},
    {nome: 'B3 empurra no Rival debochando (chega em "fácil")', t0: 11.5, t1: 14.3, curva: 'picoSuave', k: {p: [0.45, 1.8, 0.6], a: [0.35, 1.0, -3.6], fov: 42}},
    {nome: 'B4 viagem para o alto do fundo: válvula vermelha na frente, Rafael atrás olhando (chega em "válvula")', t0: 13.4, t1: 16.0, curva: 'picoSuave', k: {p: [1.3, 3.1, 3.05], a: [1.72, 0.6, 0.3], fov: 46}},
    {nome: 'B4 desce e aproxima da válvula, Rafael ao fundo (chega em "painel")', t0: 14.7, t1: 17.3, curva: 'picoSuave', k: {p: [1.5, 2.75, 2.85], a: [1.85, 0.85, 0.55], fov: 44}},
    {nome: 'B4 recua para o Rafael sem dar importância (chega em "importância")', t0: 16.1, t1: 18.6, curva: 'picoSuave', k: {p: [0.9, 1.95, 2.45], a: [1.1, 0.7, -0.45], fov: 45}},
    {nome: 'B5 porta fechando e travando (chega em "travou")', t0: 17.4, t1: 20.3, curva: 'pico', k: {p: [-0.35, 1.8, 0.7], a: [0.0, 1.25, -2.0], fov: 44}},
    {nome: 'B5 sobe para o ventilador empurrando ar (chega em "ventilador")', t0: 20.0, t1: 21.6, curva: 'picoSuave', k: {p: [0.45, 1.75, 2.0], a: [0.0, 3.6, 0.8], fov: 46}},
    {nome: 'B5 desce até a saída de ar fechada (chega em "fechada")', t0: 20.8, t1: 24.6, curva: 'picoSuave', k: {p: [0.0, 1.75, 0.75], a: [-0.9, 2.2, 3.4], fov: 45}},
    {nome: 'B5 push-in curto em "fechada"', t0: 22.9, t1: 24.6, curva: 'picoSuave', push: 0.28, solta: [24.8, 26.0]},
    {nome: 'B6 vidro da porta embaçando (chega em "embaçou")', t0: 24.1, t1: 26.3, curva: 'picoSuave', k: {p: [-0.3, 1.6, -0.55], a: [-0.05, 1.2, -2.0], fov: 42}},
    {nome: 'B6 gira até o Rafael sentado, mão no ouvido (chega em "estalou")', t0: 25.1, t1: 28.35, curva: 'picoSuave', k: {p: [-0.3, 2.1, 2.9], a: [0.95, 0.6, 0.2], fov: 46}},
    {nome: 'B6 push-in de reação no ouvido', t0: 27.95, t1: 28.35, curva: 'picoSuave', push: 0.1, solta: [29.6, 30.9]},
    {nome: 'B7 volta ao vidro: Rival bate (chega em "bateu")', t0: 27.15, t1: 31.9, curva: 'picoSuave', k: {p: [-0.35, 1.9, -0.5], a: [-0.05, 1.1, -2.0], fov: 43}},
    {nome: 'B7 recua um passo: Rival manda relaxar (chega em "relaxar")', t0: 30.7, t1: 33.3, curva: 'freioLongo', k: {p: [-0.3, 2.0, -0.2], a: [-0.05, 1.0, -2.0], fov: 45}},
    {nome: 'B8 CLOSE manômetro: ponteiro entra no vermelho (chega em "vermelho")', t0: 32.9, t1: 35.5, curva: 'picoSuave', k: {p: [1.75, 1.75, -0.75], a: [2.6, 1.43, 0.12], fov: 40}},
    {nome: 'B8 recua: sala vermelha, porta presa, Rafael sentado (chega em "pressão")', t0: 34.3, t1: 38.1, curva: 'picoSuave', k: {p: [0.1, 2.75, 3.05], a: [0.5, 0.95, -0.9], fov: 48}},
    {nome: 'B9 aproxima do Rafael lembrando da válvula (chega em "válvula")', t0: 36.8, t1: 40.1, curva: 'picoSuave', k: {p: [0.6, 2.2, 3.0], a: [1.25, 0.6, 0.75], fov: 46}},
    {nome: 'B9 CLOSE da válvula na analogia (chega em "panela")', t0: 38.9, t1: 42.35, curva: 'freioLongo', k: {p: [0.5, 1.6, 2.9], a: [1.5, 1.05, 1.35], fov: 46}},
    {nome: 'B10 push-in de impacto em "girou"', t0: 43.6, t1: 44.0, curva: 'picoSuave', push: 0.12, solta: [45.3, 46.4]},
    {nome: 'B10 desliza com o jato de ar escapando (chega em "escapou")', t0: 41.15, t1: 45.3, curva: 'picoSuave', k: {p: [0.35, 2.0, 2.95], a: [1.6, 1.1, 1.3], fov: 46}},
    {nome: 'B10 vira para a porta abrindo sozinha (chega em "abriu")', t0: 44.1, t1: 47.1, curva: 'picoSuave', k: {p: [1.2, 1.75, 3.05], a: [0.4, 1.3, -2.0], fov: 50}},
    {nome: 'B11 viagem: vai até o vão, Rafael sai e o Rival entra correndo (chega em "correndo")', t0: 45.6, t1: 48.9, curva: 'picoSuave', k: {p: [0.2, 2.6, -0.2], a: [-1.0, 0.35, -3.3], fov: 50}},
    {nome: 'B11 acompanha o Rival até o sensor do chão (chega em "sensor")', t0: 47.7, t1: 51.1, curva: 'picoSuave', k: {p: [0.2, 2.4, 0.9], a: [-0.55, 0.3, -0.75], fov: 50}},
    {nome: 'B11 viagem: sai pelo vão antes de a porta bater (galpão)', t0: 50.4, t1: 52.5, curva: 'picoSuave', k: {p: [-0.5, 1.75, -3.4], a: [-0.2, 0.85, -0.5], fov: 46}},
    {nome: 'B11 GALPÃO: recua vendo a porta bater (chega em "fechou")', t0: 51.65, t1: 52.95, curva: 'picoSuave', k: {p: [-2.5, 2.15, -4.6], a: [0.1, 0.75, -2.7], fov: 44}},
    {nome: 'B12 recua e mostra o relógio bandeira zerando sobre os dois (chega em "relógio")', t0: 51.75, t1: 54.65, curva: 'freioLongo', k: {p: [-2.6, 2.5, -5.9], a: [1.0, 1.15, -3.0], fov: 48}},
    {nome: 'B12 recua para a porta: Rafael ao lado, Rival preso na janela (loop na porta)', t0: 53.45, t1: 57.4, curva: 'picoSuave', k: {p: [0.2, 2.6, -6.9], a: [0.4, 1.0, -2.6], fov: 44}},
  ],
  derivaR: 0.35, derivaT: 7.0, derivaAlvo: 0.0,
  zoom: [1.0, 1.1],   // escala 1,00 -> 1,10 ao longo de cada beat (pela lente)
};
// beats: [t0, t1, nome, cenário, o que se move no mundo]
export const BEATS = [
  [0, 3.58, 'gancho', 'galpão do laboratório', 'empilhadeira cruzando ao fundo, carro na rua, relógio 04:00, Rival rindo'],
  [3.58, 10.4, 'você vê', 'galpão -> vão da porta -> dentro da câmara', 'Rafael entra andando, ventilador e poeira, LED do sensor'],
  [10.4, 15.0, 'aceitou / Rival riu', 'dentro, porta aberta para o galpão', 'Rival debocha no galpão, empilhadeira ao fundo, ventilador'],
  [15.0, 19.4, 'válvula plantada', 'parede direita: painel + válvula', 'LEDs do painel, tela, fitas do ventilador'],
  [19.4, 25.0, 'porta trava, ar entra, saída fecha', 'dentro da câmara', 'porta bate e trava, venezianas da saída fecham, fitas e poeira empurradas'],
  [25.0, 31.0, 'vidro embaça, ouvido estala', 'dentro: porta e cadeira', 'embaçamento, ponteiro subindo, canos começam a vibrar'],
  [31.0, 34.3, 'Rival bate no vidro', 'dentro: janela da porta', 'batidas, embaçado limpo pela mão, poeira'],
  [34.3, 38.9, 'ponteiro no vermelho, porta presa', 'close do manômetro -> sala', 'ponteiro no vermelho, luz vermelha e giroflex, porta forçando, papelada tremendo'],
  [38.9, 43.6, 'lembrou da válvula', 'close da válvula', 'Rafael anda, canos vibrando, luz vermelha'],
  [43.6, 48.0, 'girou, ar escapou, porta abriu', 'close da válvula -> porta', 'volante gira, jato de ar, ponteiro cai, vidro desembaça, porta abre'],
  [48.0, 54.2, 'Rival entra correndo, sensor, porta fecha', 'vão -> dentro -> galpão', 'Rival corre, sensor acende, porta bate, empilhadeira'],
  [54.2, DURACAO, 'relógio recomeça (loop)', 'galpão', 'relógio volta a 04:00 e conta, empilhadeira, carro na rua'],
];
const sub = (a, b) => a.map((v, i) => v - b[i]);
const add = (a, b) => a.map((v, i) => v + b[i]);
const mul = (a, s) => a.map((v) => v * s);
const nrm = (a) => { const l = Math.hypot(...a) || 1; return a.map((v) => v / l); };
export function cam(t) {
  // mira em ângulos (guinada, inclinação, distância) somados com o mesmo peso da posição: a rotação nunca passa de
  // (diferença de ângulo ÷ duração do movimento), sem o giro brusco de quando o alvo cruza perto da câmera
  const ang = (k) => { const d = sub(k.a, k.p); return [Math.atan2(d[0], -d[2]), Math.atan2(d[1], Math.hypot(d[0], d[2])), Math.hypot(...d)]; };
  const wrap = (x) => Math.atan2(Math.sin(x), Math.cos(x));
  let p = [...CAM.k0.p], fov = CAM.k0.fov, prev = CAM.k0, push = 0, [yaw, pit, dis] = ang(CAM.k0), pa = ang(CAM.k0);
  for (const m of CAM.movs) {
    const w = ease(t, m.t0, m.t1, CURVA[m.curva]);
    if (m.push) { push += m.push * w * (1 - ease(t, m.solta[0], m.solta[1])); continue; }
    const ka = ang(m.k);
    p = add(p, mul(sub(m.k.p, prev.p), w)); yaw += wrap(ka[0] - pa[0]) * w; pit += (ka[1] - pa[1]) * w; dis += (ka[2] - pa[2]) * w; fov += (m.k.fov - prev.fov) * w; prev = m.k; pa = ka;
  }
  let a = add(p, mul([Math.sin(yaw) * Math.cos(pit), Math.sin(pit), -Math.cos(yaw) * Math.cos(pit)], dis));
  // deriva circular contínua: a câmera descreve um círculo lento (raio CAM.derivaR, período CAM.derivaT) no plano direita/cima
  // dela mesma — velocidade constante (nunca zera, nunca acumula); o alvo acompanha uma fração (derivaAlvo)
  const dir = nrm(sub(a, p)), right = nrm([-dir[2], 0, dir[0]]), up = [right[1] * dir[2] - right[2] * dir[1], right[2] * dir[0] - right[0] * dir[2], right[0] * dir[1] - right[1] * dir[0]];
  const w = 2 * Math.PI / CAM.derivaT, ox = CAM.derivaR * Math.sin(w * t), oy = CAM.derivaR * 0.6 * (Math.cos(w * t) - 1);
  const off = add(mul(right, ox), mul(up, oy));
  p = add(p, off); a = add(a, mul(off, CAM.derivaAlvo));
  p = add(a, mul(sub(p, a), 1 - push));
  // escala 1,00 -> 1,10 ao longo de cada beat; no começo do beat seguinte a escala volta a 1,00 em 0,8 s (contínua, sem salto)
  const bi = Math.max(0, BEATS.findIndex(([t0, t1]) => t >= t0 && t < t1)), b = BEATS[bi] || BEATS[BEATS.length - 1], dz = CAM.zoom[1] - CAM.zoom[0];
  const resto = bi > 0 ? dz * (1 - ease(t, b[0], b[0] + 0.8, CURVA.picoSuave)) : 0;
  const z = CAM.zoom[0] + dz * ease(t, b[0], b[1], CURVA.picoSuave) + resto;
  fov = 2 * Math.atan(Math.tan(fov * Math.PI / 360) / z) * 180 / Math.PI;
  return {p, a, fov, push, zoom: z};
}

// ---------------------------------------------------------------- ATUAÇÃO (só desenhos aprovados: v4/v5 e pacote-camara-v2)
// Rafael: [t, corpo, cabeça v4, posição, nota, yaw] — corpo ['v4', n] / ['v5', n] (+ cabeça v4 com raio travado) ou
// ['v2', nome] (desenho inteiro do pacote v2: sentado, válvula 1–3); {anda: [pontos], ate} = caminhada (ciclo v5 7–10)
export const ASSENTO = 0.45;
// sentado (rafael-sentado.webp): bunda a 0,548 m do pé no desenho com o rosto travado; escala 0,8218 põe a bunda no assento de 0,45 m
// com o pé no chão (canela vertical). Traseira da bunda 0,303 m atrás do rosto (×0,8218 = 0,249). Cadeira olha para +x.
export const SENTADO = {k: 0.45 / 0.5476, tras: 0.3033, plano: 0.33};
export const POS_SENTADO = [0.75 - 0.22 + 0.3033 * SENTADO.k, 0, 0.0 + SENTADO.plano];
// válvula (rafael-valvula.webp): ponta do cano desenhado a 1,447 / 1,257 / 1,270 m à frente do rosto; o cano encosta na parede x = 2,6
export const PONTA_CANO = {1: 1.4466, 2: 1.2574, 3: 1.2698};
export const VZ = 1.35;
const pv = (k) => [2.6 - PONTA_CANO[k], 0, VZ];
export const POS = {
  gancho: [0.35, 0, -2.86], portaVao: [0.05, 0.04, -2.2], frenteCadeira: [1.45, 0, -0.6], levanta: [1.55, 0, 0.35],
  galpaoRafael: [0.8, 0, -3.1],
  rivalGancho: [0.61, 0, -3.98], rivalVidro: [-0.08, 0, -2.85], rivalLado: [-1.7, 0, -3.85], rivalMesa: [-0.95, 0, 0.3], rivalJanela: [-0.06, 0, -1.7],
};
export const RAFAEL = [
  [0.0, ['v4', 7], 7, POS.gancho, 'gancho: choque olhando a câmera, mãos para cima'],
  [3.9, {anda: [POS.gancho, POS.portaVao, [0.9, 0, -1.2], POS.frenteCadeira], ate: 7.6}, 2, null, 'entra andando na câmara (longe do sensor)'],
  [7.6, ['v4', 1], 1, POS.frenteCadeira, 'parado ao lado da cadeira'],
  [10.6, ['v5', 5], 3, POS.frenteCadeira, 'aceitou na hora: sorriso, acenando'],
  [12.3, ['v4', 1], 6, POS.frenteCadeira, 'atento ao Rival'],
  [15.1, ['v4', 1], 1, POS.frenteCadeira, 'repara na válvula'],
  [18.2, ['v4', 1], 3, POS.frenteCadeira, 'não deu importância: sorriso'],
  [18.85, ['v2', 'rafael_sentado_1'], 0, POS_SENTADO, 'senta (bunda no assento, coxa horizontal, canela vertical, pé no chão)', 0],
  [38.95, ['v4', 3], 1, POS.levanta, 'lembrou da válvula: levanta e aponta'],
  [39.75, {anda: [POS.levanta, [1.35, 0, 0.95], pv(1)], ate: 41.0}, 2, null, 'anda até a válvula'],
  [41.0, ['v2', 'rafael_valv_1'], 0, pv(1), 'estende a mão até o volante', 0],
  [42.9, ['v2', 'rafael_valv_2'], 0, pv(2), 'as duas mãos no volante', 0],
  [43.7, {gira: [['v2', 'rafael_valv_3'], ['v2', 'rafael_valv_2']], ate: 45.05, dt: 0.24}, 0, null, 'gira o volante com força (alterna 3/2)', 0],
  [45.05, ['v2', 'rafael_valv_2'], 0, pv(2), 'segura o volante: o ar escapa', 0],
  [45.35, ['v4', 8], 8, [pv(2)[0] - 0.25, 0, VZ], 'clímax: gargalhada (segura 0,9 s)'],
  [46.3, {anda: [[pv(2)[0] - 0.25, 0, VZ], [0.75, 0, 0.85], [-0.25, 0, 0.7], [0.05, 0, -0.4], [0.05, 0, -1.3], POS.portaVao, POS.galpaoRafael], ate: 48.3}, 2, null, 'sai andando pela porta'],
  [48.3, ['v4', 1], 6, POS.galpaoRafael, 'no galpão: vê o Rival entrar'],
  [52.95, ['v4', 8], 8, POS.galpaoRafael, 'final: gargalhada (Rival preso)'],
];
export const RIVAL = [
  [0.0, 1, POS.rivalGancho, 'deboche apontando o Rafael'],
  [3.6, 2, POS.rivalGancho, 'superioridade, braços cruzados'],
  [12.4, 1, POS.rivalGancho, 'riu: deboche'],
  [14.4, 2, POS.rivalGancho, 'dinheiro fácil'],
  [20.15, 2, POS.rivalVidro, 'na janela da porta (troca com a folha quase fechada)'],
  [31.8, 3, POS.rivalVidro, 'bate no vidro'],
  [32.8, 2, POS.rivalVidro, 'manda relaxar'],
  [45.4, 4, POS.rivalVidro, 'choque: o ar escapou'],
  [46.5, {corre: [POS.rivalVidro, POS.rivalLado], ate: 47.4}, 0, null, 'sai correndo da frente da porta'],
  [47.4, 1, POS.rivalLado, 'aponta o dinheiro lá dentro'],
  [48.5, {corre: [POS.rivalLado, [-0.1, 0.04, -2.2], [-0.45, 0, -1.2], [-0.62, 0, -0.55], POS.rivalMesa], ate: 51.55}, 0, null, 'entra correndo pelo dinheiro, pisa no sensor'],
  [51.55, 3, POS.rivalMesa, 'na mesa: aponta o dinheiro', Math.PI],
  [52.95, 4, POS.rivalMesa, 'porta bateu: choque', Math.PI],
  [53.35, {corre: [POS.rivalMesa, [-0.3, 0, -0.6], POS.rivalJanela], ate: 54.15}, 0, null, 'corre até a janela da porta'],
  [54.15, 4, POS.rivalJanela, 'preso: choque na janela'],
];
export const SALTOS = [[18.85, 19.15, 'senta'], [38.95, 39.25, 'levanta']];
export const BATIDAS_VIDRO = [31.86, 32.12, 32.38];
const PASSO = 0.55, PASSADA = 0.36;          // caminhada: 0,55 m por passo (2 desenhos); corrida: 0,36 m por desenho
function trilha(L, u) {
  const seg = []; let tot = 0;
  for (let k = 0; k < L.length - 1; k++) { const d = Math.hypot(L[k + 1][0] - L[k][0], L[k + 1][2] - L[k][2]); seg.push(d); tot += d; }
  let s = tot * u, k = 0; while (k < seg.length - 1 && s > seg[k]) { s -= seg[k]; k++; }
  const w = seg[k] ? Math.min(1, s / seg[k]) : 1, A = L[k], B = L[k + 1];
  return {pos: [lerp(A[0], B[0], w), lerp(A[1], B[1], w), lerp(A[2], B[2], w)], dir: [B[0] - A[0], B[2] - A[2]], dist: tot * u, tot};
}
const quadroAnda = (u) => u;   // velocidade constante na trilha (passo casado com a distância)
export function rafael(t) {
  let i = 0; while (i + 1 < RAFAEL.length && RAFAEL[i + 1][0] <= t) i++;
  const [t0, corpo, cab, pos, nota, yaw] = RAFAEL[i];
  if (corpo.anda) {
    const T = trilha(corpo.anda, quadroAnda(cl((t - t0) / (corpo.ate - t0)))), fase = T.dist / PASSO;
    const bob = 0.012 * Math.abs(Math.sin(fase * Math.PI));
    return {corpo: ['v5', 7 + (Math.floor(fase * 2) % 4)], cabeca: cab, pos: [T.pos[0], T.pos[1] + bob, T.pos[2]], dir: T.dir, andando: true, nota};
  }
  if (corpo.gira) {
    const n = Math.floor((t - t0) / corpo.dt) % 2, c = corpo.gira[n], k = +c[1].slice(-1);
    return {corpo: c, cabeca: 0, pos: pv(k), yaw: 0, nota};
  }
  let p = pos;
  const ant = RAFAEL[i - 1];
  if (corpo[1] === 'rafael_sentado_1' && t - t0 < 0.3 && ant) { const q = ant[3], u = CURVA.picoSuave((t - t0) / 0.3); p = [lerp(q[0], pos[0], u), 0.08 * Math.sin(u * Math.PI), lerp(q[2], pos[2], u)]; }
  if (ant && ant[1][1] === 'rafael_sentado_1' && t - t0 < 0.3) { const q = ant[3], u = CURVA.picoSuave((t - t0) / 0.3); p = [lerp(q[0], pos[0], u), 0.1 * Math.sin(u * Math.PI), lerp(q[2], pos[2], u)]; }
  return {corpo, cabeca: cab, pos: p, nota, yaw};
}
export function rival(t) {
  let i = 0; while (i + 1 < RIVAL.length && RIVAL[i + 1][0] <= t) i++;
  let [t0, pose, pos, nota, yaw] = RIVAL[i];
  if (pose.corre) {
    const T = trilha(pose.corre, cl((t - t0) / (pose.ate - t0))), fase = T.dist / PASSADA;
    const bob = 0.03 * Math.abs(Math.sin(fase * Math.PI / 2));
    return {pose: 'corre_' + (1 + (Math.floor(fase) % 4)), pos: [T.pos[0], T.pos[1] + bob, T.pos[2]], dir: T.dir, correndo: true, nota};
  }
  pos = [...pos];
  for (const b of BATIDAS_VIDRO) { const d = t - b; if (d > -0.08 && d < 0.12) pos[2] += 0.04 * Math.sin(cl((d + 0.08) / 0.2) * Math.PI); }
  return {pose, pos, nota, yaw};
}
// quando o Rival pisa no sensor (centro da placa a menos de 0,4 m do pé)
export const SENSOR = [-0.55, -0.75];
export const T_SENSOR = (() => { for (let t = 48.2; t < 51.3; t += 0.01) { const V = rival(t); if (Math.hypot(V.pos[0] - SENSOR[0], V.pos[2] - SENSOR[1]) < 0.4) return +t.toFixed(2); } return null; })();
// piscar a cada 2,4–4,0 s (fecha 70 ms + abre 110 ms), nunca no pico da expressão
export const PISCA = {rafael: [1.6, 5.3, 8.0, 11.9, 14.1, 16.9, 21.0, 24.2, 27.0, 31.2, 34.0, 37.3, 41.8, 49.6, 52.2, 55.6], rival: [2.2, 6.1, 9.3, 11.6, 15.6, 19.4, 22.6, 26.0, 29.4, 33.9, 37.6, 40.9, 43.9, 50.2, 55.3]};
export const pisca = (q, t) => PISCA[q].some((b) => t >= b && t < b + 0.18);

// ---------------------------------------------------------------- EVENTOS DO CENÁRIO
// relógio: 04:00 parado até a porta travar (20,3); conta acelerando (1 -> 8 s por s, sem salto) até o ar escapar (45,2: para);
// em "relógio" (54,65) volta a 04:00 e em "recomeçou" (55,56) conta de novo a 1 s por s
export function segRelogio(t) {
  if (t >= 54.65) return 240 - Math.max(0, t - 55.56);
  const tf = Math.min(t, 45.2); if (tf <= 20.3) return 240;
  let s = 240, dt = 1 / 60; for (let x = 20.3; x < tf; x += dt) s -= (1 + 7 * ease(x, 22.0, 34.0, CURVA.picoSuave)) * Math.min(dt, tf - x);
  return s;
}
export function pressao(t) {
  const sobe = 0.74 * ease(t, 20.6, 33.8, CURVA.picoSuave) + 0.24 * ease(t, 34.6, 35.5, CURVA.pico);
  return sobe * (1 - ease(t, 45.05, 45.8, CURVA.freioLongo));
}
export function cenario(t) {
  let ang = 80 * (1 - ease(t, 19.5, 20.25, CURVA.pico));
  ang += 80 * ease(t, 46.4, 47.4, CURVA.freioLongo) * (1 - ease(t, 52.45, 52.95, CURVA.pico));
  const P = pressao(t);
  ang += (t > 36.2 && t < 38.8 ? 0.35 * Math.sin(t * 41) * ease(t, 36.2, 36.5) : 0);     // porta forçando, presa pela pressão
  const trava = ease(t, 20.3, 20.9) * (1 - ease(t, 46.0, 46.4)) + ease(t, 52.95, 53.4);
  const seg = segRelogio(t), estado = t >= 54.65 ? 'ok' : t >= 45.2 ? 'parado' : P > 0.78 ? 'alerta' : 'ok';
  const vermelho = ease(t, 35.4, 35.7) * (1 - ease(t, 45.3, 45.7));
  const embaco = ease(t, 25.4, 26.4) * (1 - 0.55 * ease(t, 31.86, 32.4)) * (1 - ease(t, 45.3, 46.6));
  const saida = ease(t, 20.3, 20.8);
  const voltas = -1.25 * ease(t, 43.75, 45.05, CURVA.picoSuave);
  const jato = ease(t, 45.0, 45.15) * (1 - ease(t, 46.0, 47.0));
  const vibra = Math.max(0, P - 0.45) / 0.55;
  const papel = Math.min(1, 0.25 + 0.9 * Math.max(0, P - 0.55) / 0.45 + 1.2 * jato);
  const sensor = T_SENSOR && t >= T_SENSOR ? 1 : 0;
  const empX = 4.5 + 0.9 * Math.cos(2 * Math.PI * t / 9);
  const carro = ((-26 + 9.5 * t + 26) % 70) - 26, carro2 = 26 - (((7.5 * t) % 66));
  return {ang, trava, seg, estado, P, vermelho, embaco, saida, voltas, jato, vibra, papel, sensor, empX, carro, carro2,
    valvula3d: !(t >= 41.0 && t < 46.3), fluxo: 1};
}
