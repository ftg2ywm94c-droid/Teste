// Espinho · composições: Q11 (quadro dos 11 s) e Q08 (quadro dos 8 s).
import React from "react";
import { Composition } from "remotion";
import { Espinho } from "./Espinho";
import { FRAMES, FPS, WIDTH, HEIGHT } from "./layout";

export const Root: React.FC = () => (
  <>
    <Composition id="Q11" component={Espinho} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{ id: "q11" as const }} />
    <Composition id="Q08" component={Espinho} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{ id: "q08" as const }} />
    {/* sem legenda, para o checkers/flaw_scan.py (cada troca de palavra contaria como salto) */}
    <Composition id="Q11SemLegenda" component={Espinho} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{ id: "q11" as const, captions: false }} />
    <Composition id="Q08SemLegenda" component={Espinho} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{ id: "q08" as const, captions: false }} />
  </>
);
