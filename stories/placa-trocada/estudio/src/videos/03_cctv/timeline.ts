// Filmagem da câmera da garagem (6 s, 2 da manhã) que passa no televisor da cena 9.
export const FPS = 30, OLD_TOTAL = 186, END_REAL = 6.2, VOICE_END = 6.2;
export const WORDS: [string, number, number][] = [], CAPS: [number, number][] = [], WORDS_REAL: [string, number, number][] = [];
export const SHOT_START: Record<string, number> = {cctv: 0}, SHOT_REAL: Record<string, number> = {cctv: 0};
export const WARP: [number, number][] = [[0, 0], [6.2, 6.2]]; export const warp = (t: number) => t;
