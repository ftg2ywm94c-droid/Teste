// Espinho (C1, calibração, NÃO POSTAR) · os dois quadros da referência (11 s e 8 s), feitos só com o kit.
//   npx remotion still shorts/espinho/index.ts Q11 out/q11.png --scale=0.5 --gl=swangle
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import { mountWorld } from "./world";
import { agentPose } from "./acting";
import { AGENTE } from "./cast";
import { makeQuepe } from "./cap";
import { DAY } from "./lights";
import { SHOTS, camAt, WIDTH, HEIGHT, WORDS, type ShotId } from "./layout";

const Inner: React.FC<{ id: ShotId }> = ({ id }) => {
  const F = useCurrentFrame();
  const { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => mountWorld(scene, gl, id), [scene, gl, id]);
  const [handle] = useState(() => delayRender("céu e texturas"));
  useEffect(() => { (async () => { try { await W.load(); } catch (e) { console.error(e); }
    advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(handle); }); })(); }, [W, handle, advance]);
  const c = camAt(SHOTS[id], F);
  cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(new THREE.Vector3(...c.target)); cam.fov = c.fov; cam.near = 0.05; cam.far = 2500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  W.update(cam, F);
  const camD = W.chars.worldToLocal(cam.position.clone()), sun = W.L.light.sunDir;
  const env: Env = { cam: [camD.x, camD.y, camD.z], light: [sun.x, sun.y, sun.z], shadow: DAY.character.shadow, shadowStrength: DAY.character.strength, shadowLength: DAY.character.length };
  useLayoutEffect(() => {
    const g = buildCharacter(agentPose(id, F), AGENTE, env);
    const head = g.children.find((o) => (o as THREE.Group).isGroup) as THREE.Group | undefined;
    if (head) head.add(makeQuepe(env.light));
    W.chars.add(g); W.siteLight(W.chars); invalidate();
    return () => { W.chars.remove(g); disposeCharacter(g); };
  });
  return null;
};

/** legenda palavra a palavra do kit (1-2 palavras, faixa segura abaixo do personagem: CLAUDE.md §0 item 8) */
const Captions: React.FC<{ id: ShotId }> = ({ id }) => {
  const F = useCurrentFrame(), line = WORDS[id];
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 200, pointerEvents: "none" }}>
      <div style={{ maxWidth: 900, textAlign: "center", fontFamily: "Arial Black, Arial, sans-serif", fontSize: 84, lineHeight: 1.15, fontWeight: 900 }}>
        {line.filter((w) => F >= w.f0).map((w, i) => { const on = F >= w.f0 && F < w.f1 + 2;
          return <span key={i} style={{ color: on ? "#ffd23a" : "#ffffff", WebkitTextStroke: "10px #1a1010", paintOrder: "stroke", margin: "0 18px",
            display: "inline-block", transform: `scale(${on ? 1.08 : 1})` }}>{w.t}</span>; })}
      </div>
    </AbsoluteFill>
  );
};

export const Espinho: React.FC<{ id: ShotId; captions?: boolean }> = ({ id, captions = true }) => (
  <AbsoluteFill style={{ backgroundColor: "#cfdcf2" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 60, near: 0.05, far: 2500 }}>
      <Inner id={id} />
    </ThreeCanvas>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 75% at 50% 50%, rgba(0,0,0,0) 65%, rgba(30,30,60,0.12) 100%)", pointerEvents: "none" }} />
    {captions && <Captions id={id} />}
  </AbsoluteFill>
);
