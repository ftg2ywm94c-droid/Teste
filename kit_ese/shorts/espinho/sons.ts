// Espinho · DEIXAS DE SOM tiradas do código da animação (nunca digitadas à mão): batidas, viagens de câmera, placar, airbag, celular.
//   npx esbuild shorts/espinho/sons.ts --bundle --platform=node --outfile=out/sons_espinho.cjs --log-level=error && node out/sons_espinho.cjs > shorts/espinho/audio/cues.json
import { SHOTS, SEGS, OLD_LADY } from "./layout";

const IA = "/home/user/Teste/projeto_videos3d/assets/sfx_ia/", CC0 = "/home/user/Teste/projeto_videos3d/assets/sfx_cc0/";
type Cue = { f: number; file: string; db?: number; pan?: number; max?: number; rate?: number };
const cues: Cue[] = [];
const add = (f: number, file: string, db = -9, o: Partial<Cue> = {}) => cues.push({ f: Math.round(f), file, db, ...o });

// gancho: um golpe no quadro 0 (carros passando a toda) e o motor
add(0, IA + "carro_passa.mp3", -7); add(0, IA + "acelera_motor.mp3", -13, { max: 3 });
add(60, IA + "carro_interior.mp3", -15, { max: 1.2 }); add(84, IA + "freio_choque.mp3", -6);
// viagens rápidas de câmera: um sopro curto
// viagens rápidas da câmera (as da referência, com fluxo alto): um sopro no começo
SEGS.filter((g) => g.tipo === "viagem" && !g.corte && g.flow >= 12).forEach((g, i) => add(g.a, CC0 + `swish_${[1, 4, 7, 10, 13][i % 5]}.flac`, -15));
add(121, CC0 + "whoosh_ar.flac", -12); add(150, IA + "cidade_ambiente.mp3", -17, { max: 5 }); add(228, IA + "carro_passa.mp3", -15);
// batidas: freada antes, pancada e a estrela
for (const s of SHOTS) for (const fx of s.fx ?? []) if (fx.kind === "estrela") {
  if (s.id === "s01c") { add(fx.f0, CC0 + "impacto_metal_hit_01.flac", -5); continue; }
  if (s.id === "s10") { add(fx.f0, IA + "espinho_brilho.mp3", -8); continue; }
  add(fx.f0 - 14, IA + "freada.mp3", -10, { max: 0.6 }); add(fx.f0, CC0 + "impacto_metal_hit_02.flac", -5); add(fx.f0 + 2, CC0 + "impacto_hit_03.flac", -10); }
// as tentativas do chefe: cada placa que ele aponta
[318, 352, 374].forEach((f) => add(f, IA + "pop_cartao.mp3", -14));
// pneu e freio do táxi; a calçada ri; o táxi arranca
add(497, IA + "catraca_parafuso.mp3", -11); add(520, IA + "catraca_parafuso.mp3", -12, { rate: 1.1 });
add(556, IA + "multidao_risada.mp3", -11); add(570, IA + "acelera_motor.mp3", -11, { max: 1.0 });
// noite: rodinhas do carrinho, parafuso, o brilho do espinho
add(618, IA + "carroca_rampa.mp3", -17, { max: 2.5 }); add(756, IA + "coracao.mp3", -15, { max: 1.8 }); add(826, IA + "escritorio_ambiente.mp3", -18, { max: 3 }); add(714, IA + "catraca_parafuso.mp3", -11);
// manhã: risada da multidão lá fora, a porta, o café
add(894, IA + "multidao_risada.mp3", -12); add(925, IA + "porta_abre.mp3", -13); add(989, IA + "tique.mp3", -18);
// placar: suspense no zero, cada número vira
add(1092, IA + "nota_suspense.mp3", -14); [1157, 1181, 1209].forEach((f) => add(f, IA + "placar_vira.mp3", -9));
// airbag na cara, depois a confiança
add(1264, IA + "ar_enchendo.mp3", -9, { max: 0.8 }); add(1266, CC0 + "impacto_hit_01.flac", -8);
add(1385, IA + "oculos_desliza.mp3", -10);
// a cidade devagar; a freada para a velhinha; a bengala
add(1451, IA + "cidade_ambiente.mp3", -18, { max: 6 }); add(1515, IA + "freada.mp3", -13, { max: 1.4, rate: 0.9 }); add(OLD_LADY.f0 + 18, IA + "bengala_passos.mp3", -15, { max: 3.5 });
// o celular apitando sem parar
[1650, 1675, 1692].forEach((f, i) => add(f, i ? IA + "notificacao.mp3" : IA + "celular_vibra.mp3", -11));
add(1776, IA + "motor_marcha_lenta.mp3", -17, { max: 1.5 });
console.log(JSON.stringify(cues.sort((a, b) => a.f - b.f), null, 1));
