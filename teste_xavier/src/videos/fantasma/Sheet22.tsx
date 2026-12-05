// Folha de teste dos personagens do vídeo 22 (visual novo): cada personagem do peito para cima, 3 expressões.
import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { Pen, bodyFront, Expr } from "./toon";
import { CAST22 } from "./cast22";

export const Sheet22: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = useState(() => delayRender("sheet22"));
  useEffect(() => {
    const c = ref.current!, g = c.getContext("2d")!;
    const gr = g.createLinearGradient(0, 0, 0, 1920); gr.addColorStop(0, "#f6d79a"); gr.addColorStop(1, "#e9a86a"); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920);
    const cast = CAST22(), cw = 360, ch = 640;
    const cells: [number, Expr, string][] = [[0, "grin", "Pintor (artista)"], [1, "neutral", "Desenhista (artista)"], [2, "stern", "Soldado"], [3, "neutral", "Operador de rádio"],
      [4, "shock", "Francês"], [5, "grin", "Francesa"], [6, "grin", "Veterano (2024)"], [2, "shock", "Soldado: susto"], [2, "whistle", "Soldado: tranquilo"]];
    cells.forEach(([ci, e, name], n) => { const w = cast[ci], cx0 = (n % 3) * cw, cy0 = Math.floor(n / 3) * ch;
      g.save(); g.beginPath(); g.rect(cx0, cy0, cw, ch); g.clip();
      const sc = 0.66; g.translate(cx0 + cw / 2 - 300 * sc, cy0 + 40); g.scale(sc, sc);
      bodyFront(new Pen(g), w.o, { mode: "stand", expr: e, look: n % 2 ? -1 : 1, seed: (w.i % 7) + 1, facing: 0 });
      g.restore();
      g.font = "bold 28px Poppins, sans-serif"; g.fillStyle = "#241726"; g.fillText(name, cx0 + 12, cy0 + 34); });
    g.strokeStyle = "rgba(36,23,38,.25)"; g.lineWidth = 2;
    for (let r = 1; r < 3; r++) { g.beginPath(); g.moveTo(0, r * ch); g.lineTo(1080, r * ch); g.stroke(); }
    for (let k = 1; k < 3; k++) { g.beginPath(); g.moveTo(k * cw, 0); g.lineTo(k * cw, 1920); g.stroke(); }
    continueRender(h);
  }, [h]);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} /></AbsoluteFill>;
};
