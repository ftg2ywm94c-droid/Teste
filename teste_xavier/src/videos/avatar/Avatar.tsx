// Foto de perfil (TikTok/YouTube) no traço dos vídeos: um personagem-cartão do canal (toon.ts), rosto de "E se...?!",
// sobre o amarelo do canal. Uma composição de 1 quadro, 1080x1080. inputProps: { v: "a" | "b" | "c" } escolhe a versão.
import React, { useEffect, useRef } from "react";
import { AbsoluteFill, continueRender, delayRender, getInputProps } from "remotion";
import { bodyFront, Pen, Outfit, Expr } from "../petrov/toon";

type Var = { o: Outfit; expr: Expr; bg: string; ring: string };
const SK = "#fbefdc";
const VARS: Record<string, Var> = {
  a: { o: { jacket: "#2fb3a6", pants: "#3d4a6a", boots: "#2a2228", hat: "cap", cap: "#e8473a", skin: SK, collar: true }, expr: "shock", bg: "#ffd21f", ring: "#1a1420" },
  b: { o: { jacket: "#e04a3c", pants: "#3d4a6a", boots: "#2a2228", hat: "hair", hair: "#5a3420", skin: SK, collar: true }, expr: "shock", bg: "#ffd21f", ring: "#1a1420" },
  c: { o: { jacket: "#2fb3a6", pants: "#3d4a6a", boots: "#2a2228", hat: "cap", cap: "#e8473a", skin: SK, collar: true }, expr: "nervous", bg: "#ffd21f", ring: "#1a1420" },
};
export const AvatarToon: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [h] = React.useState(() => delayRender("avatar"));
  const { v = "a", sc = 1.9, cx = 300, cy = 330 } = getInputProps() as { v?: string; sc?: number; cx?: number; cy?: number };
  const V = VARS[v] ?? VARS.a;
  useEffect(() => {
    const g = ref.current!.getContext("2d")!; const N = 1080;
    g.fillStyle = V.bg; g.fillRect(0, 0, N, N);
    // raios suaves atrás da cabeça (o "?!" do canal), bem claros para não brigar com o rosto
    g.save(); g.translate(N / 2, N / 2 - 40); for (let i = 0; i < 16; i++) { g.rotate(Math.PI / 8); g.fillStyle = i % 2 ? "rgba(255,255,255,0.18)" : "rgba(255,255,255,0)"; g.beginPath(); g.moveTo(0, 0); g.lineTo(900, -120); g.lineTo(900, 120); g.closePath(); g.fill(); } g.restore();
    g.save(); g.translate(N / 2 - cx * sc, N / 2 - cy * sc); g.scale(sc, sc);
    bodyFront(new Pen(g), V.o, { mode: "stand", expr: V.expr, look: 0, blink: false, light: 2.4, seed: 7 });
    g.restore();
    continueRender(h);
  }, [V, sc, cx, cy, h]);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1080} style={{ width: 1080, height: 1080 }} /></AbsoluteFill>;
};
