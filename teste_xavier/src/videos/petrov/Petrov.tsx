// Vídeo 25 "O alarme dos 5 mísseis" (canal E se?). Mesma cadeia de pós do vídeo 24.
// "The Bridge That Fell for a Song": our original 67 s short in the flat-characters-in-a-3D-toon-world style.
// One three.js world (world.ts) posed per frame from the story timeline (story.ts). Post chain (look-match pass):
//   InkPass (world ink lines, own pass) -> lens blur pre + main (thin-lens DOF per shot from dofAt) ->
//   [bloom (emissive only) + NEUTRAL tone mapping + colour grade] (one merged EffectPass), MSAA 4.
// Ink runs before the DOF so lines blur with what they belong to; bloom after the DOF so glows defocus with their
// source; the grade is display-referred, so it comes after tone mapping. Every pixel-sized parameter is specified at
// 1080x1920 and scaled with the output size, so stills at --scale 0.5 and the 1440x2560 final match.
// Place changes crossfade by stacking a second canvas for the fade frames; the hook ends on a 4-frame white flash.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useFrame, useThree } from "@react-three/fiber";
import { BlendFunction, BloomEffect, EffectComposer, EffectPass, RenderPass, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { World, loadKit } from "./world25";
import { InkPass, noInkFallback } from "./ink";
import { LensBlur, GrainEffect } from "./lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor, gradeTod } from "./grade";
import { Kit } from "./build";
import { TOTAL, FLASHES, SHOTS, layersAt, dofAt, shotAt, FPS, todAt, camAt } from "./story";
import { PORTAL_IN, PORTAL_OUT, PIN_WIPE, SCREEN, SCREEN_ZP, LENS, TEL_A, LENS_R } from "./f25";

export const PETROV_FRAMES = TOTAL;

/** A/B switches for test stills only (Remotion inputProps `{ post: { ink: false, ... } }`); everything is on by default. */
type PostToggles = { ink: boolean; lens: boolean; pre: boolean; bloom: boolean; grade: boolean; grain: boolean };
const toggles = (): PostToggles => ({ ink: true, lens: true, pre: true, bloom: true, grade: true, grain: false, ...((getInputProps() as { post?: Partial<PostToggles> }).post ?? {}) });

/** Bloom for emissive sources only (depth.md 6.4). Its MIP chain always starts at 540x960 (half of 1080x1920),
 *  whatever the output size, so the glow keeps the same size relative to the frame (e-fold ~30 px at 1080p,
 *  ~1.5 % of the frame height) at 540, 1080 and 1440 widths. ADD blend: HDR-safe (SCREEN darkens values > 1). */
const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass;
  const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

const fwd = new THREE.Vector3(), fpt = new THREE.Vector3();

const useKit = () => {
  const [kit, setKit] = useState<Kit | null>(null);
  const [handle] = useState(() => delayRender("petrov kit"));
  useEffect(() => { loadKit().then((k) => { setKit(k); continueRender(handle); }); }, [handle]);
  return kit;
};

const Inner: React.FC<{ id: number; kit: Kit }> = ({ id, kit }) => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new World(kit), [kit]);
  const target = useMemo(() => new THREE.Vector3(), []);
  const on = useMemo(toggles, []);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
    grain: new GrainEffect({ amount: 0.025, cellPx: 1.5 }), // film grain, OFF by default (inputProps post.grain): the reference measures no grain and it quadruples the file size
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  // post chain built directly on postprocessing's EffectComposer (the @react-three/postprocessing wrapper renders
  // nothing with r3f 9 / postprocessing 6.39): ink -> lens pre -> lens main -> [bloom, tone, grade, grain]
  const gl = useThree((st) => st.gl);
  const size = useThree((st) => st.size);
  const nopost = (getInputProps() as { nopost?: boolean }).nopost;
  const composer = useMemo(() => {
    const c = new EffectComposer(gl, { multisampling: 4, frameBufferType: THREE.HalfFloatType });
    c.addPass(new RenderPass(scene, camera));
    if (on.ink) c.addPass(fx.ink);
    if (on.lens && on.pre) c.addPass(new EffectPass(camera, fx.lens.pre));
    if (on.lens) c.addPass(new EffectPass(camera, fx.lens.main));
    const last = [...(on.bloom ? [fx.bloom] : []), fx.tone, ...(on.grade ? [fx.grade] : []), ...(on.grain ? [fx.grain] : [])];
    c.addPass(new EffectPass(camera, ...last));
    return c;
  }, [gl, scene, camera, fx, on]);
  useEffect(() => { composer.setSize(size.width, size.height); }, [composer, size]);
  useEffect(() => () => { composer.removeAllPasses(); }, [composer]);
  // v3: as duas camadas dos portais dividem os uniforms globais (TONE/CHAR/CLOUD): cada uma reaplica os seus logo antes de desenhar
  useFrame((_, dt) => { world.reapply(); gl.clippingPlanes = clipFor(id, camera as THREE.PerspectiveCamera); if (nopost) gl.render(scene, camera); else composer.render(dt); }, 1);
  const cam = camera as THREE.PerspectiveCamera;
  target.copy(world.update(id, f, cam, scene));
  noInkFallback(world.root);
  // thin-lens focus: distance along the view axis to the shot's focus point (default: the camera's look target)
  const d = dofAt(f, id);
  cam.getWorldDirection(fwd);
  if (d.focus) fpt.set(...d.focus(f)); else fpt.copy(target);
  fx.lens.focus = Math.max(0.3, fpt.sub(cam.position).dot(fwd));
  fx.lens.cInf = d.cInf;
  gradeTod(fx.grade, 0);   // vídeo 25: o grade do dia (o bunker já é escuro na luz)
  fx.grain.seed = f; // deterministic per frame
  return (
    <>
      <primitive object={world.root} dispose={null} />
    </>
  );
};

/** v3: o recorte do portal, em % do quadro. A tela é vista pela câmera do bunker (plano 1); a lente, pela câmera da órbita (plano 2).
 *  Mesma projeção do three (lookAt com o "para cima" do mundo, 9:16). Na entrada a janela acende de cima para baixo (PIN_WIPE). */
const pcam = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.01, 10);
const toPct = (v: THREE.Vector3) => `${(((v.x + 1) / 2) * 100).toFixed(3)}% ${(((1 - v.y) / 2) * 100).toFixed(3)}%`;
const portalClip = (kind: "screen" | "lens", f: number) => {
  const c = camAt(kind === "screen" ? 1 : 2, f);
  pcam.position.set(...c.pos); pcam.up.set(0, 1, 0); pcam.lookAt(...c.look); pcam.rotateZ(c.roll); pcam.fov = c.fov; pcam.updateProjectionMatrix(); pcam.updateMatrixWorld();
  const pts: THREE.Vector3[] = [];
  if (kind === "screen") {
    const u = Math.min(1, (f / FPS - PORTAL_IN[0]) / PIN_WIPE), yb = SCREEN.y1 - (SCREEN.y1 - SCREEN.y0) * u;
    for (const [x, y] of [[SCREEN.x0, SCREEN.y1], [SCREEN.x1, SCREEN.y1], [SCREEN.x1, yb], [SCREEN.x0, yb]]) pts.push(new THREE.Vector3(x, y, SCREEN_ZP).project(pcam));
  } else {
    const a = new THREE.Vector3(...TEL_A), r = new THREE.Vector3().crossVectors(a, new THREE.Vector3(0, 1, 0)).normalize(), q = new THREE.Vector3().crossVectors(r, a);
    const R = LENS_R * Math.max(0.002, Math.min(1, (f / FPS - PORTAL_OUT[0]) / 0.3));   // a lente "abre" como um diafragma (0,3 s)
    for (let i = 0; i < 96; i++) { const w = (i / 96) * Math.PI * 2; pts.push(new THREE.Vector3(...LENS).addScaledVector(r, Math.cos(w) * R).addScaledVector(q, Math.sin(w) * R).project(pcam)); }
  }
  return `polygon(${pts.map(toPct).join(", ")})`;
};
/** v3: a câmera que sai da lente começa atrás da tela (dentro da parede norte): corta tudo o que fica além do plano da tela */
const CUT_N = [new THREE.Plane(new THREE.Vector3(0, 0, -1), SCREEN_ZP - 0.04)];
const clipFor = (id: number, cam: THREE.PerspectiveCamera) => (id === 3 && cam.position.z > SCREEN_ZP - 0.3 ? CUT_N : []);

/** test stills only: inputProps `{ post: { dpr: 0.5 } }` forces the WebGL buffer size (R3F clamps dpr to >= 1 by default) */
const dprOverride = () => (getInputProps() as { post?: { dpr?: number } }).post?.dpr;
const ShotView: React.FC<{ id: number; kit: Kit; alpha: number; clip?: string }> = ({ id, kit, alpha, clip }) => (
  <AbsoluteFill style={{ opacity: alpha, ...(clip ? { clipPath: clip, WebkitClipPath: clip } : {}) }}>
    <ThreeCanvas width={1080} height={1920} {...(dprOverride() ? { dpr: dprOverride() } : {})} shadows gl={{ alpha: false, antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
      camera={{ fov: 40, near: 0.2, far: 1500 }}>
      <Inner id={id} kit={kit} />
    </ThreeCanvas>
  </AbsoluteFill>
);

export const PetrovShort: React.FC = () => {
  const f = useCurrentFrame();
  const kit = useKit();
  if (!kit) return null;
  // relâmpagos: clarão duplo azulado (forte, some, volta, apaga)
  const k0 = FLASHES.find((a) => f >= a && f < a + 6), flash = k0 === undefined ? 0 : [0.55, 0.15, 0.45, 0.25, 0.1, 0.04][f - k0];
  return (
    <AbsoluteFill style={{ background: "#000000" }}>
      {layersAt(f).map((l) => <ShotView key={"shot" + l.id} id={l.id} kit={kit} alpha={l.alpha} clip={l.clip ? portalClip(l.clip, f) : undefined} />)}
    </AbsoluteFill>
  );
};
