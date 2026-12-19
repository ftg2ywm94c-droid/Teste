// Espinho (C1, calibração, NÃO POSTAR) · a composição: mundo do Blender + personagens do kit + legenda + selo.
//   npx remotion still shorts/espinho/index.ts Espinho out/esp.png --frame=262 --scale=0.5 --gl=swangle
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { buildCharacter, disposeCharacter, type Env } from "../../kit/character/build";
import { solvePose, DIM } from "../../kit/character/skeleton";
import { mountWorld } from "./world";
import { castAt } from "./acting";
import { AGENTE } from "./cast";
import { makeQuepe } from "./cap";
import { DAY, NIGHT } from "./lights";
import { mug } from "../../kit/character/props3";
import { viewAt, dissolveAt, SHOTS, WIDTH, HEIGHT, CHUNKS, CAPTION, carToWorld } from "./layout";

/** acessórios no espaço da cabeça (origem no centro, +z o rosto, unidade D): óculos escuros que descem e gota de suor */
const glassesMesh = (k: number) => { const g = new THREE.Group(), ink = new THREE.MeshBasicMaterial({ color: "#14151c", side: THREE.DoubleSide }), lens = new THREE.MeshBasicMaterial({ color: "#2a3046", side: THREE.DoubleSide });
  for (const sx of [-1, 1]) { const r = new THREE.Mesh(new THREE.CircleGeometry(0.15, 28), ink); r.position.set(sx * 0.19, 0, 0.001); const l = new THREE.Mesh(new THREE.CircleGeometry(0.12, 28), lens); l.position.set(sx * 0.19, 0, 0.004);
    const shine = new THREE.Mesh(new THREE.CircleGeometry(0.03, 12), new THREE.MeshBasicMaterial({ color: "#c8d4ff" })); shine.position.set(sx * 0.19 - 0.05, 0.05, 0.006); g.add(r, l, shine); }
  const bar = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 0.035), ink); bar.position.set(0, 0.04, 0.002); g.add(bar);
  g.position.set(0, 0.42 - 0.4 * k, 0.53); return g; };
const sweatMesh = (F: number) => { const s = new THREE.Shape(); s.moveTo(0, 0.09); s.quadraticCurveTo(0.055, -0.01, 0, -0.05); s.quadraticCurveTo(-0.055, -0.01, 0, 0.09);
  const g = new THREE.Group(), a = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: "#7cc8ff", side: THREE.DoubleSide })), t = (F % 40) / 40;
  const b = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: "#1a1a2a", side: THREE.DoubleSide })); b.scale.setScalar(1.25); b.position.z = -0.002;
  g.add(b, a); g.position.set(0.4, 0.28 - 0.18 * t, 0.42); return g; };

/** cinto de segurança (rodada 2): faixa cinza-escura com contorno, do ombro do lado da porta até o quadril do lado do console, e a faixa do colo;
 * fica sobre o tronco, do lado da câmera (unidade D, no grupo do ator) */
const beltMesh = (j: ReturnType<typeof solvePose>, toCam: THREE.Vector3) => { const g = new THREE.Group(), off = toCam.clone().setY(0).normalize().multiplyScalar(DIM.rmax + 0.06);
  const strap = (a: THREE.Vector3, b: THREE.Vector3, w: number) => { const pa = a.clone().add(off), pb = b.clone().add(off), mid = pa.clone().lerp(pb, 0.5), len = pa.distanceTo(pb);
    const dir = pb.clone().sub(pa).normalize(), side = new THREE.Vector3().crossVectors(dir, toCam).normalize(), nrm = new THREE.Vector3().crossVectors(side, dir).normalize();
    const m = new THREE.Matrix4().makeBasis(side, dir, nrm);
    for (const [ww, col, dz] of [[w * 1.5, "#141418", -0.004], [w, "#4a4d58", 0]] as [number, string, number][]) { const q = new THREE.Mesh(new THREE.PlaneGeometry(ww, len + (ww - w)), new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide }));
      q.quaternion.setFromRotationMatrix(m); q.position.copy(mid).addScaledVector(nrm, dz); g.add(q); } };
  const sh = j.shoulderR.x < j.shoulderL.x ? j.shoulderR : j.shoulderL, hipA = j.hipR.x < j.hipL.x ? j.hipR : j.hipL, hipB = j.hipR.x < j.hipL.x ? j.hipL : j.hipR;
  strap(sh.clone().add(new THREE.Vector3(0, 0.08, 0)), hipB.clone().add(new THREE.Vector3(0, 0.12, 0)), 0.15); strap(hipA.clone().add(new THREE.Vector3(0, 0.12, 0)), hipB.clone().add(new THREE.Vector3(0, 0.12, 0)), 0.15);
  const buckle = new THREE.Mesh(new THREE.CircleGeometry(0.07, 16), new THREE.MeshBasicMaterial({ color: "#d9dde4", side: THREE.DoubleSide })); buckle.position.copy(hipB).add(off).add(new THREE.Vector3(0, 0.12, 0)).addScaledVector(toCam, 0.01);
  buckle.lookAt(buckle.position.clone().add(toCam)); g.add(buckle); return g; };

const Inner: React.FC<{ layer: 0 | 1 }> = ({ layer }) => {
  const F = useCurrentFrame();
  const { camera, scene, gl, advance, invalidate } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const W = useMemo(() => mountWorld(scene, gl), [scene, gl]);
  const [handle] = useState(() => delayRender("cenários e texturas"));
  const [ready, setReady] = useState(false);
  const v = viewAt(F, layer) ?? viewAt(F, 0)!, shot = v.shot, c = v.cam;
  useEffect(() => { (async () => { try { await W.load(); } catch (e) { console.error(e); }
    // monta o lugar já neste quadro, antes de liberar o render (senão o primeiro quadro sai sem o cenário)
    W.update(shot, F, cam); setReady(true);
    advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(handle); }); }); })(); }, [W, handle, advance]);
  cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(new THREE.Vector3(...c.target)); if (c.roll) cam.rotateZ(c.roll);
  cam.fov = c.fov; cam.near = shot.cars.some((k) => k.model.endsWith("_int")) ? 0.03 : 0.2; cam.far = 2500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  if (ready) W.update(shot, F, cam);
  useLayoutEffect(() => {
    const groups: THREE.Group[] = [], sun = W.L.light.sunDir, P = shot.night ? NIGHT : DAY;
    const skinC = new THREE.Color(AGENTE.skin), lin = skinC.clone().convertLinearToSRGB();
    for (const a of castAt(F, shot)) {
      const root = new THREE.Group(); root.position.set(...a.origin); root.rotation.y = a.yaw; root.scale.setScalar(a.scale); scene.add(root); root.updateMatrixWorld(true);
      const camL = root.worldToLocal(cam.position.clone()), sl = sun.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), -a.yaw);
      const env: Env = { cam: [camL.x, camL.y, camL.z], light: [sl.x, sl.y, sl.z], shadow: P.character.shadow, shadowStrength: P.character.strength, shadowLength: P.character.length };
      const g = buildCharacter(a.pose, a.style, env); root.add(g); W.siteLight(root, !!shot.night);
      // regra do canal: cabeça branca chapada, sem sombra nem brilho (a pele é o material de cor PELE; kit/character/build.ts skinMat)
      g.traverse((o) => { const u = ((o as THREE.Mesh).material as THREE.ShaderMaterial | undefined)?.uniforms, v = u?.uColor?.value as { x?: number; y?: number; z?: number; r?: number; g?: number; b?: number } | undefined;
        if (!u?.uLightColor || !v || u.uUseMap?.value > 0.5) return;
        const cr = v.x ?? v.r ?? 0, cg = v.y ?? v.g ?? 0, cb = v.z ?? v.b ?? 0, near = (k: THREE.Color) => Math.abs(cr - k.r) + Math.abs(cg - k.g) + Math.abs(cb - k.b) < 0.01;
        if (near(skinC) || near(lin)) { u.uLightColor.value.set(1, 1, 1); u.uAmbient.value.set(1, 1, 1); if (u.uBright) u.uBright.value = 0; } });
      const head = g.children.find((o) => (o as THREE.Group).isGroup) as THREE.Group | undefined;
      if (head && a.quepe) head.add(makeQuepe(env.light));
      if (head && a.glasses !== undefined) head.add(glassesMesh(a.glasses));
      if (head && a.sweat) head.add(sweatMesh(F));
      if (a.belt) { const h = a.pose.hips, tc = new THREE.Vector3(camL.x - h[0], camL.y - h[1] - 1.5, camL.z - h[2]).normalize(); g.add(beltMesh(solvePose(a.pose, tc), tc)); }
      if (a.mug) { const m = mug(env.light); m.position.set(...a.pose.handR); m.rotation.y = a.pose.turn + Math.PI / 2; g.add(m); }
      if (a.mic && W.M.microfone) { const h = root.localToWorld(new THREE.Vector3(...a.pose.handR)); W.M.microfone.visible = true; W.M.microfone.position.copy(h).add(new THREE.Vector3(0, -0.12, 0)); W.M.microfone.rotation.set(0.5, -0.6, 0); }
      groups.push(root);
    }
    invalidate();
    return () => { groups.forEach((r) => { scene.remove(r); disposeCharacter(r); }); };
  });
  return null;
};

/** noite: um véu azul por cima (noite azul e clara, nunca preta) */
const Noite: React.FC<{ layer: 0 | 1 }> = ({ layer }) => { const F = useCurrentFrame(); return viewAt(F, layer)?.shot.night ? <AbsoluteFill style={{ backgroundColor: "#6f86d8", mixBlendMode: "multiply", opacity: 0.55, pointerEvents: "none" }} /> : null; };
/** passagem do tempo: mergulho na cor (branco no voo, azul-escuro na noite e na manhã) nos primeiros quadros do plano e nos últimos do anterior */
const FADES = SHOTS.filter((s) => s.fade).map((s) => ({ f: s.f0, color: s.fade === "branco" ? "#ffffff" : "#0b1430" }));
const Fade: React.FC = () => { const F = useCurrentFrame(); for (const d of FADES) { const k = F < d.f ? 1 - (d.f - F) / 5 : 1 - (F - d.f) / 9;
  if (k > 0 && F > d.f - 5 && F < d.f + 9) return <AbsoluteFill style={{ backgroundColor: d.color, opacity: Math.min(1, k), pointerEvents: "none" }} />; } return null; };

/** legenda de 1-2 palavras por vez, menor, fixa na faixa segura de baixo (regra do canal; REGRA 15: nunca sobre rosto ou corpo) */
export const Captions: React.FC = () => {
  const F = useCurrentFrame(), c = CHUNKS.find((w) => F >= w.f0 && F <= w.f1);
  if (!c) return null;
  const pop = Math.min(1, (F - c.f0) / 3);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: CAPTION.bottom, pointerEvents: "none" }}>
      <div style={{ fontFamily: "Arial Black, Arial, sans-serif", fontSize: CAPTION.font, lineHeight: `${CAPTION.line}px`, fontWeight: 900, color: "#ffffff", WebkitTextStroke: `${CAPTION.stroke}px #1a1010`, paintOrder: "stroke",
        textTransform: "uppercase", transform: `scale(${0.94 + 0.06 * pop})`, textAlign: "center", whiteSpace: "nowrap" }}>{c.t}</div>
    </AbsoluteFill>
  );
};
export const Selo: React.FC = () => (
  <AbsoluteFill style={{ alignItems: "center", paddingTop: 110, pointerEvents: "none" }}>
    <div style={{ fontFamily: "Arial, sans-serif", fontSize: 30, fontWeight: 700, letterSpacing: 3, color: "#ffffff", background: "rgba(20,20,30,0.55)", padding: "8px 22px", borderRadius: 8 }}>HISTÓRIA DE FICÇÃO</div>
  </AbsoluteFill>
);

/** uma camada = um palco 3D inteiro (no dissolve há duas: a imagem que sai e a que entra por cima, como na referência) */
const Layer: React.FC<{ layer: 0 | 1 }> = ({ layer }) => (
  <AbsoluteFill>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, stencil: false, powerPreference: "high-performance" }} camera={{ fov: 60, near: 0.2, far: 2500 }}>
      <Inner layer={layer} />
    </ThreeCanvas>
    <Noite layer={layer} />
  </AbsoluteFill>
);
/** a camada que entra: montada só durante o dissolve (uma por dissolve: a chave muda e o palco é montado de novo) */
const Entrando: React.FC = () => { const F = useCurrentFrame(), d = dissolveAt(F), v = viewAt(F, 1);
  return d && v ? <AbsoluteFill key={d.a} style={{ opacity: v.alpha }}><Layer layer={1} /></AbsoluteFill> : null; };

export const Espinho: React.FC<{ captions?: boolean }> = ({ captions = true }) => (
  <AbsoluteFill style={{ backgroundColor: "#cfdcf2" }}>
    <Layer layer={0} />
    <Entrando />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 75% at 50% 50%, rgba(0,0,0,0) 65%, rgba(30,30,60,0.12) 100%)", pointerEvents: "none" }} />
    <Fade />
    {captions && <><Captions /><Selo /></>}
  </AbsoluteFill>
);

/** só a legenda e o selo, com fundo transparente: vão por cima do render sem legenda (o 3D é renderizado uma vez só) */
export const SoLegenda: React.FC = () => (<AbsoluteFill><Captions /><Selo /></AbsoluteFill>);
