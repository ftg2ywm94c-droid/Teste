// Espinho (C1, calibração, NÃO POSTAR) · a composição: mundo do Blender + personagens do kit + legenda + selo.
//   npx remotion still shorts/espinho/index.ts Espinho out/esp.png --frame=262 --scale=0.5 --gl=swangle
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import { mountWorld } from "./world";
import { chiefPose } from "./acting";
import { AGENTE } from "./cast";
import { makeQuepe } from "./cap";
import { DAY } from "./lights";
import { shotAt, WIDTH, HEIGHT, WORDS, D_SCALE, CURB_H } from "./layout";

const Inner: React.FC = () => {
  const F = useCurrentFrame();
  const { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => mountWorld(scene, gl), [scene, gl]);
  const chars = useMemo(() => { const g = new THREE.Group(); g.scale.setScalar(D_SCALE); g.position.y = CURB_H; scene.add(g); return g; }, [scene]);
  const [handle] = useState(() => delayRender("cenários e texturas"));
  const [ready, setReady] = useState(false);
  const shot = shotAt(F), c = shot.cam(F);
  useEffect(() => { (async () => { try { await W.load(); } catch (e) { console.error(e); }
    // monta o lugar já neste quadro, antes de liberar o render (senão o primeiro quadro sai sem o cenário)
    W.update(shot, F, cam); setReady(true);
    advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(handle); }); }); })(); }, [W, handle, advance]);
  cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(new THREE.Vector3(...c.target)); if (c.roll) cam.rotateZ(c.roll);
  cam.fov = c.fov; cam.near = 0.2; cam.far = 2500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  if (ready) W.update(shot, F, cam);
  useLayoutEffect(() => {
    if (shot.place !== "cidade") return;
    const camD = chars.worldToLocal(cam.position.clone()), sun = W.L.light.sunDir;
    const env: Env = { cam: [camD.x, camD.y, camD.z], light: [sun.x, sun.y, sun.z], shadow: DAY.character.shadow, shadowStrength: DAY.character.strength, shadowLength: DAY.character.length };
    const g = buildCharacter(chiefPose(F), AGENTE, env);
    const head = g.children.find((o) => (o as THREE.Group).isGroup) as THREE.Group | undefined;
    chars.add(g); W.siteLight(chars);
    // regra do canal: cabeça branca chapada, sem sombra nem brilho (vence a luz do lugar só na cabeça; o corpo segue a luz do kit)
    // a pele é o material de cor AGENTE.skin (kit/character/build.ts skinMat)
    const skinC = new THREE.Color(AGENTE.skin), lin = skinC.clone().convertLinearToSRGB();
    g.traverse((o) => { const u = ((o as THREE.Mesh).material as THREE.ShaderMaterial | undefined)?.uniforms, c = u?.uColor?.value as THREE.Vector3 | THREE.Color | undefined;
      if (!u?.uLightColor || !c || u.uUseMap?.value > 0.5) return;
      const v = c as unknown as { x?: number; y?: number; z?: number; r?: number; g?: number; b?: number }, cr = v.x ?? v.r ?? 0, cg = v.y ?? v.g ?? 0, cb = v.z ?? v.b ?? 0;
      const near = (k: THREE.Color) => Math.abs(cr - k.r) + Math.abs(cg - k.g) + Math.abs(cb - k.b) < 0.01;
      if (near(skinC) || near(lin)) { u.uLightColor.value.set(1, 1, 1); u.uAmbient.value.set(1, 1, 1); if (u.uBright) u.uBright.value = 0; } });
    if (head) head.add(makeQuepe(env.light));
    invalidate();
    return () => { chars.remove(g); disposeCharacter(g); };
  });
  return null;
};

/** legenda de 1-2 palavras por vez, na faixa segura de baixo (regra do canal) */
const CHUNKS = (() => { const out: { t: string; f0: number; f1: number }[] = []; let i = 0;
  while (i < WORDS.length) { const a = WORDS[i], b = WORDS[i + 1];
    const pair = b && a.t.length + b.t.length <= 11 && !/[.,?!:]$/.test(a.t) && b.f0 - a.f1 < 6;
    out.push(pair ? { t: `${a.t} ${b.t}`, f0: a.f0, f1: b.f1 } : { ...a }); i += pair ? 2 : 1; }
  return out.map((c, k) => ({ ...c, f1: Math.max(c.f1, (out[k + 1]?.f0 ?? c.f1 + 8) - 1) })); })();
const Captions: React.FC = () => {
  const F = useCurrentFrame(), c = CHUNKS.find((w) => F >= w.f0 && F <= w.f1);
  if (!c) return null;
  const pop = Math.min(1, (F - c.f0) / 3);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250, pointerEvents: "none" }}>
      <div style={{ fontFamily: "Arial Black, Arial, sans-serif", fontSize: 92, fontWeight: 900, color: "#ffffff", WebkitTextStroke: "12px #1a1010", paintOrder: "stroke",
        textTransform: "uppercase", transform: `scale(${0.9 + 0.1 * pop})`, textAlign: "center", maxWidth: 960 }}>{c.t.replace(/[.,:]$/, "")}</div>
    </AbsoluteFill>
  );
};
const Selo: React.FC = () => (
  <AbsoluteFill style={{ alignItems: "center", paddingTop: 110, pointerEvents: "none" }}>
    <div style={{ fontFamily: "Arial, sans-serif", fontSize: 30, fontWeight: 700, letterSpacing: 3, color: "#ffffff", background: "rgba(20,20,30,0.55)", padding: "8px 22px", borderRadius: 8 }}>HISTÓRIA DE FICÇÃO</div>
  </AbsoluteFill>
);

export const Espinho: React.FC<{ captions?: boolean }> = ({ captions = true }) => (
  <AbsoluteFill style={{ backgroundColor: "#cfdcf2" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 60, near: 0.2, far: 2500 }}>
      <Inner />
    </ThreeCanvas>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 75% at 50% 50%, rgba(0,0,0,0) 65%, rgba(30,30,60,0.12) 100%)", pointerEvents: "none" }} />
    {captions && <><Captions /><Selo /></>}
  </AbsoluteFill>
);
