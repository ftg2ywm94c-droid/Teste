// Espinho · composições: o vídeo inteiro (com e sem legenda, a sem legenda é para o checkers/flaw_scan.py).
import React from "react";
import { Composition } from "remotion";
import { Espinho, SoLegenda } from "./Espinho";
import { FRAMES, FPS, WIDTH, HEIGHT } from "./layout";

export const Root: React.FC = () => (
  <>
    <Composition id="Espinho" component={Espinho} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{ captions: true }} />
    <Composition id="EspinhoSoLegenda" component={SoLegenda} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} />
    <Composition id="EspinhoSemLegenda" component={Espinho} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{ captions: false }} />
  </>
);
