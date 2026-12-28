// Peças novas da história, no estilo do kit (toon chapado, textura em canvas, contorno pelo InkPass).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon} from '../../engine/look/look';
import {drawWood, drawBurlap} from '../../engine/look/draw';
import {GAR, DOOR, GW, GH, HZ, DW, DH, P_ELE, P_VIZ, TV, TVY, CCTV, type V3} from './world';
const INK = '#2b2118', FONT = '"Archivo Black", Impact, sans-serif';
const cv = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const tex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 22), sph = new THREE.SphereGeometry(1, 18, 14), plane = new THREE.PlaneGeometry(1, 1), circ = new THREE.CircleGeometry(1, 28);
const mc = new Map<string, THREE.Material>();
const mat = (c: string, ds = false) => { const k = c + ds; if (!mc.has(k)) mc.set(k, lookToon({color: c, ...(ds ? {side: THREE.DoubleSide} : {})})); return mc.get(k)!; };
const B: React.FC<{c?: string; m?: THREE.Material; p: V3; s: V3; r?: V3; g?: THREE.BufferGeometry; sh?: boolean}> = ({c, m, p, s, r, g = box, sh = true}) =>
  <mesh geometry={g} material={m ?? mat(c!)} position={p} scale={s} rotation={r ?? [0, 0, 0]} castShadow={sh} receiveShadow />;
const X = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number): {p: V3; s: V3} => ({p: [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], s: [x1 - x0, y1 - y0, z1 - z0]});
const once = <T,>(f: () => T) => { let v: T | undefined; return () => (v ??= f()); };

// ---------- placa ----------
/** assina: 0..1 = a assinatura vermelha vai sendo escrita por cima da placa */
const PLT = new Map<string, THREE.Texture>();
export function plateTex(t: string, assina = 0) {
  const q = Math.round(assina * 24), k = t + q; if (PLT.has(k)) return PLT.get(k)!;
  const w = 1024, h = 368, c = cv(w, h), g = c.getContext('2d')!;
  g.fillStyle = '#fbf7ec'; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 34); g.fill();
  g.save(); g.clip(); g.fillStyle = '#2a5f9a'; g.fillRect(0, 0, w, 74); g.restore();
  g.fillStyle = '#fbf7ec'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 46px ${FONT}`; g.fillText('CIDADE', w / 2, 44);
  g.lineWidth = 18; g.strokeStyle = INK; g.beginPath(); g.roundRect(10, 10, w - 20, h - 20, 32); g.stroke();
  let fs = 270; g.font = `900 ${fs}px ${FONT}`; while (g.measureText(t).width > w * 0.89) { fs -= 4; g.font = `900 ${fs}px ${FONT}`; }
  g.fillStyle = '#1c1612'; g.fillText(t, w / 2, 222);
  if (q > 0) { const P: [number, number][] = []; for (let i = 0; i <= 160; i++) { const u = i / 160; P.push([110 + u * 800 + Math.sin(u * 46) * 26 * (1 - u * 0.5), 270 - u * 60 + Math.cos(u * 46) * 62 * (1 - u * 0.75) + (u > 0.9 ? (u - 0.9) * -300 : 0)]); }
    const n = Math.max(2, Math.round(P.length * q / 24)); g.lineCap = g.lineJoin = 'round';
    for (const [lw, col] of [[40, '#fbf7ec'], [27, '#c2160c']] as [number, string][]) { g.beginPath(); P.slice(0, n).forEach((a, i) => (i ? g.lineTo(...a) : g.moveTo(...a))); g.lineWidth = lw; g.strokeStyle = col; g.stroke(); } }
  const x = tex(c); PLT.set(k, x); return x;
}
const PM = new Map<string, THREE.MeshToonMaterial>();
const plateMat = (t: string, a = 0) => { const k = t + Math.round(a * 24); if (!PM.has(k)) PM.set(k, lookToon({map: plateTex(t, a), emissive: '#ffffff', emissiveMap: plateTex(t, a), emissiveIntensity: 0.16} as any) as any); return PM.get(k)!; };
import {Layers} from 'three';
import {NOINK} from '../../engine/look/ink';
const SEMTINTA = (() => { const l = new Layers(); l.set(NOINK); return l; })();
export const PW = 0.92, PHH = 0.33;
/** placa; frente = +z local */
export const Plate: React.FC<{t: string; p: V3; ry?: number; rz?: number; k?: number; assina?: number}> = ({t, p, ry = 0, rz = 0, k = 1, assina = 0}) => (
  <group position={p} rotation={[0, ry, rz]} scale={k}>
    <mesh geometry={box} material={mat('#d8dde4')} scale={[PW, PHH, 0.02]} castShadow layers={SEMTINTA} /><mesh geometry={plane} material={plateMat(t, assina)} position={[0, 0, 0.0115]} scale={[PW, PHH, 1]} layers={SEMTINTA} />
  </group>);

// ---------- carro conversível (frente = +x local) ----------
export type RoadP = {p: V3; ry: number; col: string; spin: number; plate?: string; parked?: boolean; grip?: number[]; incl?: number};
const ext = (P: [number, number][], w: number, z0: number) => { const s = new THREE.Shape(); s.moveTo(...P[0]); P.slice(1).forEach((q) => s.lineTo(...q)); s.closePath(); const g = new THREE.ExtrudeGeometry(s, {depth: w, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 3}); g.translate(0, 0, z0); return g; };
const G = once(() => ({
  hood: ext([[0.62, 0.42], [0.62, 1.04], [1.2, 1.05], [1.72, 0.99], [2.02, 0.84], [2.08, 0.6], [2.0, 0.42]], 1.36, -0.68),
  trunk: ext([[-2.0, 0.42], [-2.08, 0.64], [-1.98, 0.88], [-1.62, 1.03], [-1.05, 1.08], [-1.05, 0.42]], 1.36, -0.68),
  side: ext([[-1.05, 0.42], [-1.05, 1.06], [-0.6, 1.0], [0.2, 1.0], [0.62, 1.04], [0.62, 0.42]], 0.04, -0.02),
  fender: new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), wheel: new THREE.TorusGeometry(0.17, 0.02, 10, 28),
  frame: new THREE.TorusGeometry(1, 0.03, 8, 4), glass: new THREE.MeshBasicMaterial({color: '#dfe9e2', transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide}),
  lamp: new THREE.MeshBasicMaterial({color: new THREE.Color(1.5, 1.38, 1.05)}), blob: new THREE.MeshBasicMaterial({color: '#000', transparent: true, opacity: 0.3, depthWrite: false}),
  gauge: new THREE.MeshBasicMaterial({map: (() => { const c = cv(128, 128), g = c.getContext('2d')!; g.fillStyle = '#fbf3e0'; g.beginPath(); g.arc(64, 64, 58, 0, 7); g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke(); g.lineWidth = 5; for (let i = 0; i < 9; i++) { const a = Math.PI * (0.8 + i * 0.175); g.beginPath(); g.moveTo(64 + Math.cos(a) * 40, 64 + Math.sin(a) * 40); g.lineTo(64 + Math.cos(a) * 50, 64 + Math.sin(a) * 50); g.stroke(); } g.strokeStyle = '#d3281c'; g.beginPath(); g.moveTo(64, 64); g.lineTo(98, 44); g.stroke(); return tex(c); })()})}));
/** quadril do motorista / aro do volante em coordenadas locais do carro */
export const SEAT_L: V3 = [-0.52, 0.74, 0], WHEEL_L: V3 = [-0.13, 1.03, 0], WHEEL_R = 0.17;
export const Roadster: React.FC<{c: RoadP}> = ({c}) => { const q = G(), col = mat(c.col), dark = '#2e2620', cream = '#efe3cc', chrome = '#d8dde4', lea = '#8a4a2a';
  return <group position={c.p} rotation={[0, c.ry, 0]}>
    <mesh geometry={circ} material={q.blob} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 0]} scale={[2.0, 0.8, 1]} />
    {[q.hood, q.trunk].map((g, i) => <mesh key={i} geometry={g} material={col} castShadow receiveShadow />)}
    {[-0.7, 0.7].map((z) => <mesh key={z} geometry={q.side} material={col} position={[0, 0, z]} castShadow receiveShadow />)}
    <B c={dark} p={[-0.2, 0.43, 0]} s={[1.75, 0.06, 1.36]} />
    {/* banco, painel, volante, pedais, câmbio */}
    <B c={lea} p={[-0.62, 0.61, 0]} s={[0.62, 0.22, 1.24]} /><B c={lea} p={[-0.93, 0.92, 0]} s={[0.17, 0.56, 1.24]} r={[0, 0, 0.12]} />
    {[-0.36, 0, 0.36].map((z) => <B key={z} c="#6e3820" p={[-0.835, 0.92, z]} s={[0.02, 0.44, 0.02]} r={[0, 0, 0.12]} sh={false} />)}
    <B c="#7a3b22" p={[0.5, 0.92, 0]} s={[0.2, 0.24, 1.3]} />{[-0.36, 0, 0.36].map((z) => <mesh key={z} geometry={circ} material={q.gauge} position={[0.396, 0.95, z]} rotation={[0, -Math.PI / 2, 0]} scale={0.075} />)}
    <group position={WHEEL_L} rotation={[0, 0, c.incl ?? 0.5]}><mesh geometry={q.wheel} material={mat(dark)} rotation={[0, Math.PI / 2, 0]} castShadow /><B c={chrome} g={cyl} p={[0.01, 0, 0]} s={[0.035, 0.04, 0.035]} r={[0, 0, Math.PI / 2]} /><B c={chrome} p={[0, 0, 0]} s={[0.015, 0.02, 0.32]} /><B c={chrome} p={[0, 0, 0]} s={[0.015, 0.32, 0.02]} />
      <B c={dark} g={cyl} p={[0.24, 0, 0]} s={[0.022, 0.46, 0.022]} r={[0, 0, Math.PI / 2]} />
      {/* punhos fechados no aro: o braço do boneco termina exatamente neles */}
      {(c.grip ?? []).map((a) => <B key={a} c="#4a2018" g={sph} p={[-0.012, 0.17 * Math.cos(a), 0.17 * Math.sin(a)]} s={[0.044, 0.04, 0.044]} />)}</group>
    {[-0.12, 0.02, 0.16].map((z) => <B key={z} c={chrome} p={[0.36, 0.56, z]} s={[0.03, 0.1, 0.08]} r={[0, 0, 0.5]} />)}
    <B c={dark} g={cyl} p={[-0.02, 0.66, 0.36]} s={[0.014, 0.42, 0.014]} r={[0, 0, 0.2]} /><B c={cream} g={sph} p={[-0.06, 0.88, 0.36]} s={[0.035, 0.035, 0.035]} />
    {/* para-brisa translúcido com moldura + retrovisores */}
    <group position={[0.6, 1.06, 0]} rotation={[0, 0, 0.3]}><mesh geometry={plane} material={q.glass} position={[0, 0.19, 0]} rotation={[0, Math.PI / 2, 0]} scale={[1.28, 0.36, 1]} />
      <B c={chrome} p={[0, 0.38, 0]} s={[0.035, 0.035, 1.36]} />{[-0.66, 0.66].map((z) => <B key={z} c={chrome} p={[0, 0.19, z]} s={[0.035, 0.4, 0.035]} />)}<B c={dark} p={[-0.05, 0.32, 0]} s={[0.03, 0.08, 0.22]} /></group>
    {[-0.86, 0.86].map((z) => <B key={z} c={chrome} g={sph} p={[0.55, 1.12, z]} s={[0.05, 0.07, 0.09]} />)}
    {[-0.33, 0.33].map((z) => <B key={z} c={chrome} p={[-0.25, 0.86, Math.sign(z) * 0.755]} s={[0.16, 0.03, 0.03]} />)}
    {[-1.32, 1.34].map((x) => [-0.76, 0.76].map((z) => <group key={x + '_' + z}><mesh geometry={q.fender} material={col} position={[x, 0.47, z * 1.03]} scale={[0.6, 0.4, 0.25]} castShadow />
      <group position={[x, 0.36, z * 1.06]} rotation={[Math.PI / 2, c.spin, 0]}><B c="#26211e" g={cyl} p={[0, 0, 0]} s={[0.36, 0.22, 0.36]} /><B c={cream} g={cyl} p={[0, 0, 0]} s={[0.26, 0.23, 0.26]} /><B c={chrome} g={cyl} p={[0, 0, 0]} s={[0.13, 0.25, 0.13]} /><B c="#26211e" p={[0, 0, 0]} s={[0.04, 0.252, 0.22]} /></group></group>))}
    {[-0.8, 0.8].map((z) => <B key={z} c={dark} p={[0, 0.34, z * 1.02]} s={[1.9, 0.05, 0.22]} />)}
    {[-2.18, 2.18].map((x) => <B key={x} c={chrome} p={[x, 0.42, 0]} s={[0.08, 0.1, 1.64]} />)}
    <B c={chrome} p={[2.12, 0.84, 0]} s={[0.05, 0.16, 0.8]} />{[-3, -2, -1, 0, 1, 2, 3].map((i) => <B key={i} c={dark} p={[2.148, 0.84, i * 0.1]} s={[0.012, 0.13, 0.03]} sh={false} />)}
    {[-0.55, 0.55].map((z) => <group key={z}><B c={chrome} g={sph} p={[2.0, 1.0, z]} s={[0.14, 0.14, 0.14]} /><mesh geometry={circ} material={q.lamp} position={[2.143, 1.0, z]} rotation={[0, Math.PI / 2, 0]} scale={0.1} /></group>)}
    <mesh geometry={box} material={mat(dark)} position={[2.2, 0.6, 0]} scale={[0.04, 0.24, 0.5]} layers={SEMTINTA} />
    {c.plate && <Plate t={c.plate} p={PLATE_L} ry={Math.PI / 2} />}
  </group>; };
export const PLATE_L: V3 = [2.245, 0.6, 0];

// ---------- casas com garagem ----------
/** CASA: tinta fria só no vídeo 04_casa (medição contra o Rick: laranja demais); o vídeo da placa fica igual */
const AZ = process.env.VIDEO === '04_casa', PEDRA = AZ ? '#a9b8c6' : '#c8b8a0';
const siding = (c: string) => { const k = cv(256, 256), g = k.getContext('2d')!; g.fillStyle = c; g.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 32) { g.fillStyle = 'rgba(60,34,18,.32)'; g.fillRect(0, y, 256, 4); g.fillStyle = 'rgba(255,246,224,.16)'; g.fillRect(0, y + 5, 256, 5); } for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(90,56,30,${0.05 + (i % 4) * 0.02})`; g.fillRect((i * 67) % 256, (i * 41) % 256, 36 + (i % 5) * 14, 3); } const t = tex(k); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const roofT = () => { const k = cv(256, 256), g = k.getContext('2d')!; g.fillStyle = '#9a4a30'; g.fillRect(0, 0, 256, 256); for (let r = 0; r < 8; r++) for (let i = -1; i < 8; i++) { g.fillStyle = ['#a85436', '#8e4029', '#b05e3c'][(i * 3 + r * 5 + 9) % 3]; g.beginPath(); g.roundRect(i * 36 + (r % 2) * 18, r * 32, 34, 30, [0, 0, 12, 12]); g.fill(); g.lineWidth = 2.5; g.strokeStyle = 'rgba(40,22,14,.5)'; g.stroke(); } const t = tex(k); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 2); return t; };
const HM = once(() => { const sd = (c: string) => { const t = siding(c); t.repeat.set(1.6, 1.4); return lookToon({map: t}); }; const dw = drawWood('#a8683a', {planks: 4, vertical: true, seed: 5}), gd = drawWood('#8a5a34', {planks: 4, vertical: true, seed: 8});
  return {ele: sd(AZ ? '#7592a4' : '#d6ab62'), viz: sd('#8fbcae'), roof: lookToon({map: roofT(), side: THREE.DoubleSide}), door: lookToon({map: dw}), inn: lookToon({map: gd}), win: new THREE.MeshBasicMaterial({color: '#8fb8d0'}), winN: new THREE.MeshBasicMaterial({color: new THREE.Color(1.5, 1.15, 0.62)}),
    lamp: new THREE.MeshBasicMaterial({color: new THREE.Color(1.9, 1.5, 0.9)}), led: new THREE.MeshBasicMaterial({color: new THREE.Color(2.2, 0.25, 0.15)}), burlap: lookToon({map: drawBurlap(), side: THREE.DoubleSide})}; });
const gable = (w: number, h: number, d: number) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(0, h); s.lineTo(w / 2, 0); s.closePath(); const g = new THREE.ExtrudeGeometry(s, {depth: d, bevelEnabled: false}); return g; };
const GBL = once(() => ({g: gable(7.95, 1.75, 6.2), r: (() => { const L = Math.hypot(4.15, 1.83); return {L, a: Math.atan2(1.83, 4.15)}; })()}));
const House: React.FC<{k: 'ele' | 'viz'; open: number; door: number; night: number}> = ({k, open, door, night}) => {
  const m = HM(), g = GAR[k], d = DOOR[k], a = k === 'ele' ? 14.6 : 22.45, b = k === 'ele' ? 22.35 : 30.2, left = g < d, hx0 = left ? g + GW + 0.35 : a, hx1 = left ? b : g - GW - 0.35, w = m[k], trim = '#f6ecd6', gb = GBL(), cx = (a + b) / 2;
  const W = X(hx0, d - DW, 0, 3, HZ, 0), W2 = X(d + DW, hx1, 0, 3, HZ, 0), n = 5, sh = GH / n;
  return <group>
    <B m={w} {...W} /><B m={w} {...W2} /><B m={w} {...X(d - DW, d + DW, DH, 3, -2.4, 0)} /><B c="#7a5a34" {...X(d - DW, d + DW, 0, 3, HZ, -2.4)} />
    <B m={w} {...X(g - GW - 0.35, g - GW, 0, 3, HZ, 0)} /><B m={w} {...X(g + GW, g + GW + 0.35, 0, 3, HZ, 0)} /><B m={w} {...X(g - GW, g + GW, GH, 3, HZ, 0)} /><B m={m.inn} {...X(g - GW, g + GW, 0, GH, HZ, HZ + 0.15)} />
    <B c="#a89c8c" {...X(g - GW, g + GW, -0.05, 0.004, HZ, 0)} sh={false} />
    <B m={m.inn} {...X(d - DW, d + DW, -0.05, 0.006, -2.4, 0)} sh={false} /><B c="#e9d8b0" p={[d, 1.35, -2.385]} s={[0.5, 0.62, 0.02]} sh={false} /><B c="#6f8a5c" p={[d, 1.35, -2.37]} s={[0.38, 0.5, 0.02]} sh={false} />
    {/* molduras */}
    {[[g - GW - 0.06, g - GW + 0.02, 0, GH], [g + GW - 0.02, g + GW + 0.06, 0, GH], [g - GW - 0.06, g + GW + 0.06, GH - 0.02, GH + 0.12], [d - DW - 0.09, d - DW, 0, DH + 0.09], [d + DW, d + DW + 0.09, 0, DH + 0.09], [d - DW, d + DW, DH, DH + 0.09]].map((q, i) => <B key={i} c={trim} {...X(q[0], q[1], q[2], q[3], -0.03, 0.05)} />)}
    {/* portão de enrolar: 5 folhas, sobem para dentro da verga */}
    {Array.from({length: n}, (_, i) => { const y = i * sh + open * (GH - 0.16); if (y >= GH - 0.04) return null; const y1 = Math.min(GH, y + sh - 0.02); return <group key={i}><B c={k === 'ele' ? (AZ ? '#dfe6ea' : '#cfa878') : '#e6dabc'} {...X(g - GW, g + GW, y, y1, -0.16, -0.08)} />{y1 - y > 0.3 && [-1.05, -0.35, 0.35, 1.05].map((x) => <B key={x} c={k === 'ele' ? (AZ ? '#b9c9d4' : '#b98f5e') : '#cfc09c'} p={[g + x, (y + y1) / 2, -0.078]} s={[0.56, 0.28, 0.02]} sh={false} />)}</group>; })}
    {/* porta: gira no batente esquerdo, para dentro */}
    <group position={[d + DW - 0.02, 0, -0.06]} rotation={[0, door * -1.5, 0]}><B m={m.door} p={[-DW + 0.02, DH / 2, 0]} s={[2 * DW - 0.04, DH - 0.02, 0.06]} /><B c="#6e3b22" p={[-DW + 0.02, 1.42, 0.034]} s={[0.56, 0.62, 0.012]} sh={false} /><B c="#6e3b22" p={[-DW + 0.02, 0.52, 0.034]} s={[0.56, 0.7, 0.012]} sh={false} /><B c="#e9b64a" g={sph} p={[-2 * DW + 0.14, 0.95, 0.07]} s={[0.035, 0.035, 0.035]} /></group>
    <B c={PEDRA} {...X(d - 0.85, d + 0.85, -0.05, 0.004, 0, 1.0)} sh={false} /><B c={k === 'ele' ? '#b2391f' : '#2f6f73'} {...X(d - 0.45, d + 0.45, 0, 0.012, 0.12, 0.62)} sh={false} />
    {/* janela + floreira */}
    {(() => { const x = left ? d + DW + 0.72 : d - DW - 0.72; if (x + 0.5 > hx1 || x - 0.5 < hx0) return null; return <group position={[x, 1.55, 0.02]}><B c={trim} p={[0, 0, 0]} s={[0.98, 1.1, 0.07]} /><mesh geometry={plane} material={night > 0.5 ? m.winN : m.win} position={[0, 0, 0.04]} scale={[0.82, 0.94, 1]} /><B c={trim} p={[0, 0, 0.045]} s={[0.04, 0.94, 0.02]} /><B c={trim} p={[0, 0, 0.045]} s={[0.82, 0.04, 0.02]} /><B c="#8a5a32" p={[0, -0.66, 0.12]} s={[0.98, 0.18, 0.2]} />{[-0.36, -0.12, 0.12, 0.36].map((q, i) => <group key={i}><B c="#5a8a3c" g={sph} p={[q, -0.53, 0.13]} s={[0.13, 0.1, 0.09]} /><B c={i % 2 ? '#e8483a' : '#f2b234'} g={sph} p={[q + 0.02, -0.46, 0.19]} s={[0.05, 0.05, 0.05]} /></group>)}</group>; })()}
    {/* arandela */}
    <B c="#3a2e26" p={[d + (left ? -0.78 : 0.78), 1.95, 0.07]} s={[0.05, 0.05, 0.14]} /><mesh geometry={sph} material={night > 0.3 ? m.lamp : mat('#fbf0d0')} position={[d + (left ? -0.78 : 0.78), 1.95, 0.18]} scale={0.085} />
    {/* telhado de duas águas com beiral */}
    <mesh geometry={gb.g} material={w} position={[cx, 2.98, HZ - 0.05]} castShadow receiveShadow />
    {[-1, 1].map((s) => <group key={s} position={[cx, 4.82, -2.75]} rotation={[0, 0, s * -gb.r.a]}><B m={m.roof} p={[s * gb.r.L / 2, 0, 0]} s={[gb.r.L, 0.12, 6.75]} /><B c={trim} p={[s * gb.r.L / 2, -0.03, 3.4]} s={[gb.r.L, 0.2, 0.08]} /></group>)}
    <B c="#a84a2a" p={[cx + (left ? 2.2 : -2.2), 4.7, -3.4]} s={[0.6, 1.5, 0.6]} /><B c="#c8b8a0" p={[cx + (left ? 2.2 : -2.2), 5.48, -3.4]} s={[0.72, 0.12, 0.72]} />
    <B c="#f6ecd6" g={circ} p={[cx, 3.75, 0.42]} s={[0.32, 0.32, 1]} sh={false} /><mesh geometry={circ} material={night > 0.5 ? m.winN : m.win} position={[cx, 3.75, 0.425]} scale={0.25} />
  </group>; };
export const Houses: React.FC<{open: number; doorV: number; doorE: number; night: number}> = ({open, doorV, doorE, night}) => { const m = HM();
  return <group>
    <House k="ele" open={0} door={doorE} night={night} /><House k="viz" open={open} door={doorV} night={night} />
    {/* gramado, rampas, cerca viva, fundos */}
    <B c="#59624a" {...X(14.4, 30.4, -0.2, -0.012, -14, 4.2)} sh={false} />
    {[GAR.ele, GAR.viz].map((x) => <B key={x} c={AZ ? '#9fb0be' : '#b9ab98'} {...X(x - 1.45, x + 1.45, -0.05, 0.002, 0, 4.24)} sh={false} />)}{[DOOR.ele, DOOR.viz].map((x) => <B key={x} c={PEDRA} {...X(x - 0.5, x + 0.5, -0.05, 0.002, 1.0, 4.24)} sh={false} />)}
    {[0.9, 1.7, 2.5, 3.3].map((z, i) => <B key={z} c={i % 2 ? '#5a8a3c' : '#4f7c34'} g={sph} p={[22.4, 0.24, z]} s={[0.24, 0.32, 0.46]} />)}
    {(process.env.VIDEO === '04_casa' ? [30.0] : [14.95, 30.0]).map((x) => [1.2, 2.3, 3.4].map((z) => <B key={x + '_' + z} c="#4f7c34" g={sph} p={[x, 0.3, z]} s={[0.36, 0.42, 0.5]} />))}
    {/* câmera da garagem do vizinho, prateleira e ferramentas */}
    {process.env.VIDEO !== '03_cctv' && <group position={CCTV} rotation={[0.42, -0.25, 0]}><B c="#e8e2d4" p={[0, 0, 0]} s={[0.16, 0.14, 0.3]} /><B c="#2a2420" g={cyl} p={[0, 0, 0.17]} s={[0.055, 0.08, 0.055]} r={[Math.PI / 2, 0, 0]} /><mesh geometry={sph} material={m.led} position={[0.05, 0.045, 0.155]} scale={0.018} /></group>}<B c="#8a8478" p={[25.92, 2.12, -3.66]} s={[0.24, 0.05, 0.05]} />
    <B c="#7a4a28" p={[24.5, 1.5, HZ + 0.3]} s={[2.4, 0.06, 0.3]} />{['#c8432a', '#2f6f73', '#f2b234', '#5a8a3c', '#c8432a'].map((c, i) => <B key={i} c={c} g={i % 2 ? box : cyl} p={[23.6 + i * 0.44, 1.65, HZ + 0.3]} s={i % 2 ? [0.26, 0.24, 0.2] : [0.1, 0.24, 0.1]} />)}
  </group>; };

// ---------- caixas de correio + envelopes ----------
const label = (t: string, bg: string) => { const c = cv(512, 160), g = c.getContext('2d')!; g.fillStyle = bg; g.fillRect(0, 0, 512, 160); g.fillStyle = '#fbf3e0'; g.textAlign = 'center'; g.textBaseline = 'middle'; let fs = 112; g.font = `900 ${fs}px ${FONT}`; while (g.measureText(t).width > 460) { fs -= 4; g.font = `900 ${fs}px ${FONT}`; } g.fillText(t, 256, 86); return lookToon({map: tex(c)}); };
const LB = once(() => ({ele: label('BETO', '#a8341f'), viz: label('VIZINHO', '#235a5e')}));
const mbG = once(() => { const s = new THREE.Shape(); s.moveTo(-0.2, 0); s.lineTo(-0.2, 0.2); s.absarc(0, 0.2, 0.2, Math.PI, 0, true); s.lineTo(0.2, 0); s.closePath(); return {body: new THREE.ExtrudeGeometry(s, {depth: 0.52, bevelEnabled: false}), face: new THREE.ShapeGeometry(s)}; });
export const MailBoxes: React.FC<{items: {p: V3; k: 'ele' | 'viz'; open: number}[]}> = ({items}) => { const q = mbG(), l = LB();
  return <>{items.map((m) => <group key={m.k} position={m.p}><B c="#7a4a28" p={[0, 0.42, 0]} s={[0.1, 0.84, 0.1]} /><group position={[0, 0.84, -0.26]}><mesh geometry={q.body} material={mat(m.k === 'ele' ? '#c8432a' : '#2f6f73', true)} castShadow receiveShadow /><mesh geometry={q.face} material={mat('#2a201a')} position={[0, 0.006, 0.5225]} scale={[0.92, 0.94, 1]} />
      <group position={[0, 0, 0.525]} rotation={[m.open * 2.5, 0, 0]}><mesh geometry={q.face} material={mat(m.k === 'ele' ? '#e0573a' : '#3f8f94', true)} castShadow /></group></group>
    <mesh geometry={plane} material={l[m.k]} position={[0, 1.37, 0.03]} scale={[0.58, 0.19, 1]} /><B c="#7a4a28" p={[0, 1.37, 0]} s={[0.62, 0.23, 0.04]} /><B c="#7a4a28" p={[0, 1.24, 0]} s={[0.05, 0.08, 0.04]} /></group>)}</>; };
const envT = once(() => { const c = cv(256, 168), g = c.getContext('2d')!; g.fillStyle = '#fbf4e2'; g.fillRect(0, 0, 256, 168); g.lineWidth = 7; g.strokeStyle = INK; g.strokeRect(3, 3, 250, 162); g.lineWidth = 4; g.beginPath(); g.moveTo(4, 4); g.lineTo(128, 62); g.lineTo(252, 4); g.stroke();
  g.fillStyle = '#d3281c'; g.beginPath(); g.roundRect(46, 78, 164, 62, 8); g.fill(); g.fillStyle = '#fbf4e2'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 42px ${FONT}`; g.fillText('MULTA', 128, 112);
  return [mat('#e8dcc0'), mat('#e8dcc0'), lookToon({map: tex(c)}), lookToon({map: tex(c)}), mat('#e8dcc0'), mat('#e8dcc0')]; });
export type Env = {p: V3; r: V3; s?: number};
export const EW = 0.27, ED = 0.18, EH = 0.012;
/** envelopes: caixas finas; face carimbada para cima/baixo (y) */
export const Envelopes: React.FC<{e: Env[]}> = ({e}) => { const m = envT(); return <>{e.map((q, i) => <mesh key={i} geometry={box} material={m} position={q.p} rotation={q.r} scale={[EW * (q.s ?? 1), EH, ED * (q.s ?? 1)]} castShadow receiveShadow />)}</>; };

// ---------- radar ----------
const rdT = once(() => { const c = cv(256, 256), g = c.getContext('2d')!; g.fillStyle = '#f2b234'; g.fillRect(0, 0, 256, 256); g.lineWidth = 16; g.strokeStyle = INK; g.strokeRect(8, 8, 240, 240); g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 58px ${FONT}`; g.fillText('RADAR', 128, 70); g.beginPath(); g.arc(128, 160, 52, 0, 7); g.fillStyle = '#1c1612'; g.fill(); g.beginPath(); g.arc(128, 160, 34, 0, 7); g.fillStyle = '#4a7f9a'; g.fill(); g.beginPath(); g.arc(114, 146, 10, 0, 7); g.fillStyle = '#e8f4fa'; g.fill(); return lookToon({map: tex(c)}); });
const glow = once(() => { const c = cv(256, 256), g = c.getContext('2d')!, r = g.createRadialGradient(128, 128, 4, 128, 128, 126); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,250,225,.75)'); r.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); return tex(c); });
export const Radar: React.FC<{x: number; z: number; flash: number; visto: boolean; cam: THREE.Vector3}> = ({x, z, flash, visto, cam}) => { const gm = useMemo(() => new THREE.MeshBasicMaterial({map: glow(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false}), []); gm.opacity = flash;
  return <group position={[x, 0, z]}><B c="#5a5048" g={cyl} p={[0, 1.35, 0]} s={[0.075, 2.7, 0.075]} /><B c="#5a5048" g={cyl} p={[0, 0.05, 0]} s={[0.2, 0.1, 0.2]} /><B c="#3a322c" p={[0, 2.95, 0]} s={[0.66, 0.66, 0.44]} /><mesh geometry={plane} material={rdT()} position={[0, 2.95, 0.225]} scale={[0.62, 0.62, 1]} /><B c="#b2391f" p={[0, 3.32, 0.06]} s={[0.74, 0.07, 0.62]} />
    <B c="#3a322c" p={[0, 2.3, 0.1]} s={[1.5, 0.6, 0.12]} /><B c="#1c1612" p={[0, 2.3, 0.165]} s={[1.4, 0.5, 0.02]} />{visto && <Plate t={P_VIZ} p={[0, 2.3, 0.2]} k={1.42} />}
    {flash > 0.02 && <mesh geometry={plane} material={gm} position={[0, 2.85, 0.75]} rotation={[0, Math.atan2(cam.x - x, cam.z - z), 0]} scale={6.4} renderOrder={5} />}</group>; };

// ---------- televisor da câmera de segurança ----------
const offT = once(() => { const c = cv(320, 240), g = c.getContext('2d')!, r = g.createRadialGradient(120, 90, 10, 160, 120, 210); r.addColorStop(0, '#4a5a52'); r.addColorStop(1, '#18201c'); g.fillStyle = r; g.fillRect(0, 0, 320, 240); return new THREE.MeshBasicMaterial({map: tex(c)}); });
export const SW = 0.86, SH_ = 0.645;
export const Televisor: React.FC<{map: THREE.Texture | null}> = ({map}) => { const on = useMemo(() => (map ? new THREE.MeshBasicMaterial({map, toneMapped: false}) : null), [map]);
  return <group position={TV}><B c="#8a5a32" p={[0, 0.7, 0]} s={[1.0, 0.06, 0.62]} />{[[-0.44, -0.25], [0.44, -0.25], [-0.44, 0.25], [0.44, 0.25]].map(([x, z], i) => <B key={i} c="#6e3b22" p={[x, 0.335, z]} s={[0.06, 0.67, 0.06]} />)}
    <B c="#7a3b22" p={[0, TVY, -0.02]} s={[1.0, 0.8, 0.5]} /><B c="#efe3cc" p={[0, TVY, 0.232]} s={[0.94, 0.73, 0.02]} /><mesh geometry={plane} material={on ?? offT()} position={[0, TVY, 0.2445]} scale={[SW, SH_, 1]} />
    {[-0.16, 0.16].map((x) => <B key={x} c="#4a4038" g={cyl} p={[x * 1.3, TVY + 0.6, -0.05]} s={[0.01, 0.46, 0.01]} r={[0, 0, -x * 2.6]} />)}</group>; };

// ---------- saco de multas, chave de fenda, dinheiro ----------
const sackG = once(() => new THREE.LatheGeometry([[0.0, 0], [0.17, 0.02], [0.25, 0.14], [0.26, 0.3], [0.19, 0.45], [0.13, 0.52], [0.17, 0.6]].map(([x, y]) => new THREE.Vector2(x, y)), 18));
/** boca do saco = topo (y 0.6 local); rz vira o saco */
export const Sack: React.FC<{p: V3; rz: number; ry: number}> = ({p, rz, ry}) => <group position={p} rotation={[0, ry, 0]}><group rotation={[0, 0, rz]}><mesh geometry={sackG()} material={HM().burlap} position={[0, -0.52, 0]} castShadow receiveShadow /><B c="#b2391f" g={cyl} p={[0, 0, 0]} s={[0.137, 0.035, 0.137]} /></group></group>;
export const Screwdriver: React.FC<{p: V3; ry: number; rz: number}> = ({p, ry, rz}) => <group position={p} rotation={[0, ry, rz]}><B c="#f2992a" g={cyl} p={[0, 0, 0]} s={[0.032, 0.17, 0.032]} /><B c="#d8dde4" g={cyl} p={[0, 0.17, 0]} s={[0.011, 0.2, 0.011]} /><B c="#d8dde4" p={[0, 0.275, 0]} s={[0.03, 0.03, 0.008]} /></group>;
const cedT = once(() => { const c = cv(256, 128), g = c.getContext('2d')!; g.fillStyle = '#8fbf7a'; g.fillRect(0, 0, 256, 128); g.lineWidth = 8; g.strokeStyle = '#2f5a30'; g.strokeRect(6, 6, 244, 116); g.beginPath(); g.arc(128, 64, 36, 0, 7); g.fillStyle = '#d8ecc8'; g.fill(); g.stroke(); g.fillStyle = '#2f5a30'; g.font = `900 40px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('R$', 128, 67); return [mat('#7aa866'), mat('#7aa866'), lookToon({map: tex(c)}), lookToon({map: tex(c)}), mat('#7aa866'), mat('#7aa866')]; });
export const Cash: React.FC<{p: V3; n: number}> = ({p, n}) => <>{Array.from({length: n}, (_, i) => <mesh key={i} geometry={box} material={cedT()} position={[p[0] + Math.sin(i * 2.7) * 0.012, p[1] + 0.008 + i * 0.016, p[2]]} rotation={[0, Math.sin(i * 5.1) * 0.22, 0]} scale={[0.24, 0.014, 0.12]} castShadow receiveShadow />)}</>;
export {P_ELE, P_VIZ, HM, B, X as faixa, mat, tex, cv, ext, once, SEMTINTA, box, cyl, sph, plane, circ, FONT, INK};
