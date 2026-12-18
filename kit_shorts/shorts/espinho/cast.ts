// Espinho · ELENCO: só dados. Agente de trânsito: colete verde-limão com duas faixas prata, zíper, cinto preto com fivela branca,
// gola azul-marinho por baixo e quepe branco (cap.ts). Rosto limpo, sem marca.
import type { Style3 } from "../../kit/character/build";
import type { Face } from "../../kit/character/skeleton";

const LIMAO = "#C9E81E", PRATA = "#D4D9E2", MARINHO = "#27304E", CINTO = "#1B1D26";
export const AGENTE: Style3 = {
  stripeA: LIMAO, stripeB: LIMAO, bandana: LIMAO, dots: LIMAO, skin: "#FFFCF9", skinShade: [0.975, 0.965, 0.955], width: 1.0,
  clothes: [{ t: "plain", color: LIMAO }, { t: "band", s0: 0.98, s1: 1.28, color: MARINHO },
    { t: "band", s0: 0.46, s1: 0.56, color: PRATA }, { t: "band", s0: 0.66, s1: 0.76, color: PRATA },
    { t: "buttons", ang: 0, s0: 0.24, s1: 0.94, n: 9, r: 0.013, color: "#5A6070" },
    { t: "band", s0: 0.04, s1: 0.18, color: CINTO }, { t: "buttons", ang: 0, s0: 0.11, s1: 0.11, n: 1, r: 0.05, color: "#F4F4F0" }],
  hat: null,
};
/** 11 s: debochado, olho meio fechado e sorriso de dentes */
export const FELIZ: Face = { eyes: "moon", lid: 0.4, mouth: "teeth", mouthScale: 1.05, mouthTilt: 0.04, brows: { ang: 0.1, height: 0.02 }, eyesY: 0.03 };
/** 8 s: bravo, sobrancelha baixa e boca reta torta */
export const BRAVO: Face = { eyes: "moon", lid: 0.5, mouth: "line", mouthScale: 0.55, mouthTilt: -0.12, brows: { ang: -0.22, height: -0.02 }, eyesY: 0.03 };
