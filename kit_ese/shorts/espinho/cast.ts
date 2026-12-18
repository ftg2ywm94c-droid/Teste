// Espinho · ELENCO: só dados. Agente de trânsito: colete verde-limão com duas faixas prata, zíper, cinto preto com fivela branca,
// gola azul-marinho por baixo e quepe branco (cap.ts). Rosto limpo, sem marca.
import type { Style3 } from "../../kit/character/build";
import type { Face } from "../../kit/character/skeleton";

const LIMAO = "#C9E81E", PRATA = "#D4D9E2", MARINHO = "#27304E", CINTO = "#1B1D26";
export const AGENTE: Style3 = {
  stripeA: LIMAO, stripeB: LIMAO, bandana: LIMAO, dots: LIMAO, skin: "#F8F7F4", skinShade: [1, 1, 1], width: 1.0,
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

// ---------- o resto do elenco (designs próprios; 2-4 blocos de cor; cabeça branca chapada) ----------
const PELE = "#F8F7F4", SOMBRA: [number, number, number] = [1, 1, 1];
const base = (shirt: string, o: Partial<Style3> = {}): Style3 => ({ stripeA: shirt, stripeB: shirt, bandana: shirt, dots: shirt, skin: PELE, skinShade: SOMBRA, hat: null,
  clothes: [{ t: "plain", color: shirt }], ...o });
/** motorista: camisa azul-royal com gola branca, cinto preto atravessado (no carro), cabelo castanho espetado */
export const MOTORISTA: Style3 = base("#2F6FD6", { clothes: [{ t: "plain", color: "#2F6FD6" }, { t: "band", s0: 1.0, s1: 1.28, color: "#F4F4F0" }, { t: "buttons", ang: 0, s0: 0.3, s1: 0.95, n: 5, r: 0.018, color: "#F4F4F0" }],
  hair: { color: "#5A3A26", theta: 0.85, spikes: 7, amp: 0.08 } });
/** taxista: camisa xadrez amarela e preta, boné não, cabelo preto curto */
export const TAXISTA: Style3 = base("#F2C014", { clothes: [{ t: "stripes", a: "#F2C014", b: "#2A2A30" }], hair: { color: "#1E1E24", theta: 0.7, spikes: 5, amp: 0.05 } });
/** repórter: blazer roxo aberto sobre blusa branca, cabelo ruivo com franja */
export const REPORTER: Style3 = base("#7A3FB8", { clothes: [{ t: "plain", color: "#7A3FB8" }, { t: "open", s0: 0.3, s1: 1.25, a0: 0.25, a1: 0.45, inner: "#F6F4EE" }],
  hair: { color: "#D8642A", theta: 1.05, spikes: 4, amp: 0.06, fall: { phi: 0.5, width: 0.5, length: 0.5 } } });
/** velhinha: vestido lilás de bolinha, cabelo branco-azulado, um pouco menor */
export const VELHINHA: Style3 = base("#B79BE0", { clothes: [{ t: "plain", color: "#B79BE0" }, { t: "buttons", ang: 0.6, s0: 0.15, s1: 1.1, n: 8, r: 0.03, color: "#F4F0FA" }],
  hair: { color: "#DCE4F0", theta: 0.95, spikes: 0, amp: 0.02, vol: 1.3 }, size: 0.9 });
/** multidão: 12 figurantes, nenhum repetido (cor de roupa, padrão e cabelo diferentes) */
const CAB = ["#1E1E24", "#5A3A26", "#D8642A", "#E8C060", "#7A7A82", "#3A2A20"];
export const MULTIDAO: Style3[] = [
  ["#E5484D", "plain"], ["#2BB673", "stripes"], ["#F28C28", "plain"], ["#3B82F6", "band"], ["#A855F7", "plain"], ["#14B8A6", "stripes"],
  ["#F43F5E", "band"], ["#84CC16", "plain"], ["#0EA5E9", "stripes"], ["#EAB308", "band"], ["#EC4899", "plain"], ["#64748B", "stripes"],
].map(([c, t], i) => base(c, {
  clothes: t === "stripes" ? [{ t: "stripes", a: c, b: "#F6F4EE" }] : t === "band" ? [{ t: "plain", color: c }, { t: "band", s0: 0.5, s1: 0.7, color: "#F6F4EE" }] : [{ t: "plain", color: c }],
  hair: i % 4 === 3 ? undefined : { color: CAB[i % CAB.length], theta: 0.6 + 0.08 * (i % 5), spikes: 3 + (i % 5), amp: 0.04 + 0.01 * (i % 3) },
  width: 0.92 + 0.04 * (i % 4), size: 0.92 + 0.03 * (i % 5), seed: 11 + i }));

// ---------- caras ----------
export const SERIO: Face = { eyes: "moon", lid: 0.45, mouth: "line", mouthScale: 0.6, brows: { ang: -0.08, height: 0 }, eyesY: 0.03 };
export const SUSTO: Face = { eyes: "O", mouth: "o", mouthScale: 0.8, brows: { ang: 0.25, height: 0.06 } };
export const SUANDO: Face = { eyes: "line", mouth: "wavy", mouthScale: 0.8, brows: { ang: 0.2, height: 0.04 } };
export const RINDO: Face = { eyes: "arc", mouth: "laugh", mouthScale: 1.05, brows: { ang: 0.1, height: 0.03 } };
export const DUVIDA: Face = { eyes: "moon", lid: 0.3, mouth: "smirk", mouthScale: 0.7, mouthTilt: 0.15, brows: { ang: 0.2, height: 0.05 } };
export const CONFIANTE: Face = { eyes: "moon", lid: 0.55, mouth: "smile", mouthScale: 0.9, brows: { ang: -0.05, height: 0 } };
