// Peças novas da casa por 12 anos, no estilo do kit (toon chapado, textura pintada em canvas, contorno pelo InkPass).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon} from '../../engine/look/look';
import {drawWood} from '../../engine/look/draw';
import {B, faixa as X, mat, tex, cv, ext, once, SEMTINTA, box, cyl, sph, plane, circ, FONT, INK} from '../02_placa/props';
import {PX, PW2, R0, R1, SEC, AGUA, CAIS, VOLT, type V3} from './world';
const H = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const fit = (g: CanvasRenderingContext2D, t: string, w: number, fs: number) => { g.font = `900 ${fs}px ${FONT}`; while (g.measureText(t).width > w) { fs -= 2; g.font = `900 ${fs}px ${FONT}`; } };

// ---------- rio ----------
// Ondas pintadas que se repetem sem emenda; duas camadas andam em velocidades diferentes.
const agua = (base: string | null, n: number, seed: number, cor: string, esc: string) => { const S = 1024, c = cv(S, S), g = c.getContext('2d')!; if (base) { const r = g.createLinearGradient(0, 0, 0, S); r.addColorStop(0, base); r.addColorStop(0.5, '#5f8684'); r.addColorStop(1, base); g.fillStyle = r; g.fillRect(0, 0, S, S); }
  g.lineCap = 'round'; for (let i = 0; i < n; i++) { const x = H(seed + i) * S, y = H(seed + i + 500) * S, w = 40 + H(seed + i + 900) * 120, a = 5 + H(seed + i + 40) * 7; for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) { if (x + dx + w < 0 || x + dx - w > S || y + dy < -30 || y + dy > S + 30) continue;
    for (const [o, col, lw] of [[7, esc, 9], [0, cor, 6]] as [number, string, number][]) { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.moveTo(x + dx - w, y + dy + o); g.quadraticCurveTo(x + dx - w / 2, y + dy + o - a * 2, x + dx, y + dy + o); g.quadraticCurveTo(x + dx + w / 2, y + dy + o + a, x + dx + w, y + dy + o - 2); g.stroke(); } } }
  const t = tex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const RIO = once(() => { const a = agua('#4f7478', 46, 3, 'rgba(176,206,196,.5)', 'rgba(20,70,84,.4)'), b = agua(null, 20, 77, 'rgba(255,250,232,.85)', 'rgba(20,70,84,.25)'); a.repeat.set(40, 2.6); b.repeat.set(28, 1.9);
  const e = cv(512, 64), g = e.getContext('2d')!; for (let i = 0; i < 26; i++) { const x = H(i) * 512, r = 9 + H(i + 60) * 15; for (const d of [-512, 0, 512]) { g.fillStyle = 'rgba(248,246,232,.92)'; g.beginPath(); g.ellipse(x + d, 10 + H(i + 20) * 16, r * 1.5, r * 0.8, 0, 0, 7); g.fill(); } } const f = tex(e); f.wrapS = THREE.RepeatWrapping; f.repeat.set(26, 1);
  return {a, b, f, ma: lookToon({map: a}), mb: new THREE.MeshBasicMaterial({map: b, transparent: true, opacity: 0.8, depthWrite: false}), mf: new THREE.MeshBasicMaterial({map: f, transparent: true, depthWrite: false})}; });
export const Rio: React.FC<{t: number}> = ({t}) => { const r = RIO(), L = 180, zc = (R0 + R1) / 2, W = R1 - R0 + 0.6; r.a.offset.set(-t * 0.055, 0.015 * Math.sin(t * 0.9)); r.b.offset.set(-t * 0.085, 0.02 * Math.sin(t * 0.7 + 1)); r.f.offset.x = -t * 0.05;
  return <group><mesh geometry={plane} material={r.ma} rotation={[-Math.PI / 2, 0, 0]} position={[PX, AGUA, zc]} scale={[L, W, 1]} receiveShadow layers={SEMTINTA} /><mesh geometry={plane} material={r.mb} rotation={[-Math.PI / 2, 0, 0]} position={[PX, AGUA + 0.012, zc]} scale={[L, W, 1]} layers={SEMTINTA} />
    {[[R0 + 0.2, 0], [R1 - 0.2, Math.PI]].map(([z, a], i) => <mesh key={i} geometry={plane} material={r.mf} rotation={[-Math.PI / 2, 0, a]} position={[PX, AGUA + 0.02 + 0.012 * Math.sin(t * 1.6 + i * 2), z]} scale={[L, 0.55, 1]} layers={SEMTINTA} />)}</group>; };
/** anel de espuma em volta de estaca ou casco */
const anel = once(() => new THREE.RingGeometry(0.8, 1.12, 26));
const Espuma: React.FC<{p: [number, number]; s: [number, number]; t: number}> = ({p, s, t}) => { const k = 1 + 0.07 * Math.sin(t * 2.2 + p[0] + p[1]); return <mesh geometry={anel()} material={mat('#e8f0e4')} rotation={[-Math.PI / 2, 0, 0]} position={[p[0], AGUA + 0.026, p[1]]} scale={[s[0] * k, s[1] * k, 1]} layers={SEMTINTA} />; };

// ---------- terreno ----------
const grama = once(() => { const c = cv(512, 512), g = c.getContext('2d')!; g.fillStyle = '#7f9a50'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 40; i++) { g.fillStyle = i % 2 ? 'rgba(98,128,58,.35)' : 'rgba(168,176,96,.3)'; g.beginPath(); g.ellipse(H(i) * 512, H(i + 70) * 512, 30 + H(i + 9) * 50, 14 + H(i + 5) * 22, 0, 0, 7); g.fill(); }
  g.lineCap = 'round'; for (let i = 0; i < 420; i++) { const x = H(i + 200) * 512, y = H(i + 700) * 512; g.strokeStyle = i % 3 ? 'rgba(74,104,40,.55)' : 'rgba(206,204,130,.6)'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (H(i) - 0.5) * 8, y - 9 - H(i + 3) * 8); g.stroke(); } const t = tex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; });
const TM = once(() => { const g1 = grama().clone(); g1.repeat.set(60, 22); const g2 = grama().clone(); g2.repeat.set(60, 4); const pd = drawWood('#a87848', {planks: 1, seed: 3}); return {g: lookToon({map: g1}), g2: lookToon({map: g2}), pd: lookToon({map: pd})}; });
const Arvore: React.FC<{p: V3; s: number; i: number}> = ({p, s, i}) => <group position={p} scale={s}><B c="#7a4a28" g={cyl} p={[0, 0.7, 0]} s={[0.13, 1.4, 0.13]} />{[[0, 1.9, 0, 0.85], [-0.5, 1.55, 0.1, 0.58], [0.52, 1.6, 0.05, 0.6], [0.1, 2.45, -0.05, 0.55]].map(([x, y, z, r], k) => <B key={k} c={['#5a8a3c', '#4f7c34', '#6f9a44'][(k + i) % 3]} g={sph} p={[x, y, z]} s={[r, r * 0.9, r]} />)}</group>;
const Casinha: React.FC<{p: V3; c: string; t: string; ry?: number}> = ({p, c, t, ry = 0}) => { const g = useMemo(() => { const s = new THREE.Shape(); s.moveTo(-1.9, 0); s.lineTo(0, 1.3); s.lineTo(1.9, 0); s.closePath(); return new THREE.ExtrudeGeometry(s, {depth: 3.4, bevelEnabled: false}); }, []);
  return <group position={p} rotation={[0, ry, 0]}><B c={c} p={[0, 1.2, 0]} s={[3.4, 2.4, 3]} /><mesh geometry={g} material={mat(t)} position={[0, 2.36, -1.7]} castShadow receiveShadow /><B c="#7a4a28" p={[-0.7, 0.8, 1.51]} s={[0.8, 1.6, 0.05]} /><B c="#8fb8d0" p={[0.75, 1.3, 1.51]} s={[0.9, 0.8, 0.05]} /><B c="#f6ecd6" p={[0.75, 1.3, 1.53]} s={[0.05, 0.8, 0.05]} /></group>; };
export const Terreno: React.FC = () => { const m = TM(); const G = (x0: number, x1: number, y: number, z0: number, z1: number, c: string) => <B c={c} {...X(x0, x1, y - 0.2, y, z0, z1)} sh={false} />;
  return <group>
    <B m={m.g} {...X(-75, 108, -1.4, -0.03, -60, 4.2)} sh={false} />{G(-75, 108, 0, 4.2, 5.0, '#c8b8a0')}{G(-75, 108, 0.03, 4.95, 5.08, '#e6d8bc')}{G(-75, 108, -0.02, 5.0, 8.3, '#6a625c')}{G(-75, 108, 0.03, 8.26, 8.4, '#e6d8bc')}
    {Array.from({length: 30}, (_, i) => <B key={i} c="#e9d79a" p={[-30 + i * 3.6, -0.015, 6.65]} s={[1.8, 0.012, 0.1]} sh={false} />)}
    <B m={m.g2} {...X(-75, 108, -1.4, 0, 8.4, R0)} sh={false} /><B m={m.g} {...X(-75, 108, -1.4, 0, R1, 150)} sh={false} />
    {/* barranco de pedra nas duas margens */}
    {Array.from({length: 130}, (_, i) => { const l = i % 2, x = PX - 27 + Math.floor(i / 2) * 0.84 + H(i) * 0.3, r = 0.26 + H(i + 40) * 0.2, z = l ? R1 - 0.02 : R0 + 0.02; if (l === 0 && x > CAIS[0] - 0.4 && x < CAIS[1] + 0.4) return null; return <B key={i} c={['#a89c8c', '#8f8478', '#bdb09c'][i % 3]} g={sph} p={[x, AGUA + 0.22 + H(i + 7) * 0.25, z]} s={[r * 1.25, r, r * 0.8]} r={[0, H(i + 2) * 3, 0]} />; })}
    {/* estrada de terra do outro lado */}
    <B c="#c9a878" {...X(PX - 1.7, PX + 1.7, -0.1, 0.006, R1, 150)} sh={false} />
    {[[4, 30, 1.2], [9.5, 27, 1], [23, 26, 1.1], [29, 31, 1.35], [36, 27, 1.2], [-3, 26, 1.3], [12, 38, 1.4], [21.5, 38, 1.5], [33, -4, 1.4], [36, 1.5, 1.1], [11.5, -3, 1.3], [6.6, 3.0, 0.9], [43, -8, 1.6], [2, -9, 1.7], [-6, 0, 1.4], [40, 9.0, 0.5]].map(([x, z, s], i) => <Arvore key={i} p={[x, 0, z]} s={s} i={i} />)}
    <Casinha p={[4.4, 0, 0.5]} c="#c8766a" t="#6e3b2a" /><Casinha p={[35, 0, -0.5]} c="#8fb0c0" t="#7a4a5a" /><Casinha p={[25.5, 0, 34]} c="#e0c070" t="#8a3a2a" ry={Math.PI} /><Casinha p={[7, 0, 35]} c="#a8c0a0" t="#6e4a3a" ry={Math.PI} />
    {/* morros ao fundo dos dois lados */}
    {[[-20, -62, 34, 9], [18, -70, 44, 13], [58, -62, 36, 10], [-24, 150, 60, 15], [34, 158, 74, 19], [92, 150, 50, 13]].map(([x, z, w, h], i) => <B key={i} c={i % 2 ? '#8fa878' : '#9ab488'} g={sph} p={[x, -1, z]} s={[w, h, 16]} sh={false} />)}
  </group>; };

// ---------- ponte: 12 trechos, um por venda ----------
const numT = new Map<string, THREE.Material>();
const placaT = (l1: string, l2: string, bg: string, fg: string) => { const k = l1 + l2 + bg; if (!numT.has(k)) { const c = cv(512, 256), g = c.getContext('2d')!; g.fillStyle = bg; g.fillRect(0, 0, 512, 256); g.lineWidth = 14; g.strokeStyle = INK; g.strokeRect(7, 7, 498, 242); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (l2) { fit(g, l1, 440, 84); g.fillText(l1, 256, 78); fit(g, l2, 440, 130); g.fillText(l2, 256, 178); } else { fit(g, l1, 440, 170); g.fillText(l1, 256, 134); } numT.set(k, lookToon({map: tex(c), emissive: '#ffffff', emissiveMap: tex(c), emissiveIntensity: 0.12} as any)); } return numT.get(k)!; };
/** feitos: quantos trechos existem (0..12); acende: trechos com brilho dourado (0..12) */
export const Ponte: React.FC<{feitos: number; acende?: number; numeros?: boolean; t: number}> = ({feitos, acende = 0, numeros = false, t}) => { const m = TM();
  return <group position={[PX, 0, 0]}>
    {/* estacas: todas desde o começo da obra */}
    {Array.from({length: 7}, (_, i) => R0 + 0.12 + i * (R1 - R0 - 0.24) / 6).map((z, i) => [-1, 1].map((s) => <group key={i + '_' + s}><B c="#7a5230" g={cyl} p={[s * (PW2 - 0.2), -0.75, z]} s={[0.15, 1.24, 0.15]} />{i > 0 && i < 6 && <Espuma p={[s * (PW2 - 0.2), z]} s={[0.24, 0.24]} t={t} />}</group>))}
    {Array.from({length: 7}, (_, i) => <B key={i} c="#6a4426" p={[0, -0.19, R0 + 0.12 + i * (R1 - R0 - 0.24) / 6]} s={[2 * PW2 + 0.1, 0.14, 0.2]} />)}
    {/* o trecho 1 nasce na outra margem e a obra vem em direção à casa: o 12 encosta na rua dele */}
    {Array.from({length: 12}, (_, i) => { const u = Math.min(1, Math.max(0, feitos - i)); if (u <= 0) return null; const z = R1 - (i + 0.5) * SEC, on = acende > i, y = (1 - u) * 1.4;
      return <group key={i} position={[0, y, z]}>{[-1, 0, 1].map((k) => <B key={k} m={on ? undefined : m.pd} c={on ? '#f2c040' : undefined} p={[0, -0.06, k * SEC / 3]} s={[2 * PW2, 0.12, SEC / 3 - 0.035]} />)}
        {[-1, 1].map((s) => <group key={s}><B c="#8a5a32" p={[s * (PW2 - 0.06), 0.36, 0]} s={[0.1, 0.72, 0.1]} /><B c={on ? '#f2c040' : '#a8713e'} p={[s * (PW2 - 0.06), 0.7, 0]} s={[0.12, 0.09, SEC]} /></group>)}
        {numeros && <mesh geometry={plane} material={placaT('VENDA', String(i + 1), '#fbf3e0', '#a8341f')} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 0]} scale={[1.5, SEC * 0.8, 1]} receiveShadow layers={SEMTINTA} />}</group>; })}
    {feitos >= 12 && <B c="#c8b8a0" {...X(-PW2, PW2, -0.1, 0.008, 8.38, R0)} sh={false} />}
    {feitos < 12 && <group position={[0, 0, 9.05]}>{[-0.95, 0.95].map((x) => <B key={x} c="#7a4a28" p={[x, 0.42, 0]} s={[0.09, 0.84, 0.09]} />)}<B c="#f2b234" p={[0, 0.62, 0.05]} s={[2.3, 0.3, 0.05]} /><mesh geometry={plane} material={placaT('PONTE EM OBRAS', '', '#f2b234', INK)} position={[0, 0.62, 0.08]} rotation={[0, 0, 0]} scale={[1.5, 0.29, 1]} /><mesh geometry={plane} material={placaT('PONTE EM OBRAS', '', '#f2b234', INK)} position={[0, 0.62, 0.02]} rotation={[0, Math.PI, 0]} scale={[1.5, 0.29, 1]} /></group>}
  </group>; };

// ---------- caminhão de mudança (frente = +x local) ----------
const mud = once(() => { const c = cv(1024, 512), g = c.getContext('2d')!; g.fillStyle = '#f6ecd6'; g.fillRect(0, 0, 1024, 512); g.strokeStyle = 'rgba(120,80,40,.25)'; g.lineWidth = 5; for (let x = 128; x < 1024; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); } g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, 'MUDANÇA', 900, 220); g.fillText('MUDANÇA', 512, 268); return lookToon({map: tex(c)}); });
const CG = once(() => ({hood: ext([[1.92, 0.5], [1.92, 1.12], [2.3, 1.08], [2.42, 0.92], [2.42, 0.5]], 1.3, -0.65), porta: ext([[0.62, 0.5], [0.62, 1.12], [1.92, 1.12], [1.92, 0.5]], 0.03, -0.015), aro: new THREE.TorusGeometry(0.18, 0.021, 10, 28), fender: new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2),
  glass: new THREE.MeshBasicMaterial({color: '#dfe9e2', transparent: true, opacity: 0.09, depthWrite: false, side: THREE.DoubleSide}), lamp: new THREE.MeshBasicMaterial({color: new THREE.Color(1.5, 1.38, 1.05)}), blob: new THREE.MeshBasicMaterial({color: '#000', transparent: true, opacity: 0.3, depthWrite: false})}));
export type Cam = {p: V3; ry: number; col: string; spin: number; grip?: number[]};
export const TETO = 2.36, RODA = 0.4;
export const Caminhao: React.FC<{c: Cam}> = ({c}) => { const q = CG(), col = mat(c.col), dark = '#2e2620', cream = '#efe3cc', chrome = '#d8dde4', lea = '#8a4a2a';
  return <group position={c.p} rotation={[0, c.ry, 0]}>
    <mesh geometry={circ} material={q.blob} rotation={[-Math.PI / 2, 0, 0]} position={[0.1, 0.014, 0]} scale={[2.4, 0.9, 1]} />
    {/* baú */}
    <B c="#f6ecd6" p={[-1.0, 1.55, 0]} s={[2.9, 1.9, 1.64]} />{[1, -1].map((s) => <mesh key={s} geometry={plane} material={mud()} position={[-1.0, 1.6, s * 0.826]} rotation={[0, s > 0 ? 0 : Math.PI, 0]} scale={[2.7, 1.35, 1]} />)}
    {[0.62, 2.48].map((y) => <B key={y} m={col} p={[-1.0, y, 0]} s={[2.98, 0.12, 1.72]} />)}<B c={dark} p={[-0.2, 0.52, 0]} s={[4.4, 0.12, 0.9]} />
    {/* cabine: assoalho, fundo, teto, portas, colunas e vidros translúcidos */}
    <B c={dark} p={[1.27, 0.57, 0]} s={[1.3, 0.06, 1.4]} /><B m={col} p={[0.6, 1.4, 0]} s={[0.08, 1.8, 1.5]} /><B m={col} p={[1.2, TETO, 0]} s={[1.36, 0.1, 1.56]} />
    {[-0.73, 0.73].map((z) => <group key={z}><mesh geometry={q.porta} material={col} position={[0, 0, z]} castShadow receiveShadow /><B m={col} p={[1.86, 1.74, z]} s={[0.07, 1.2, 0.07]} r={[0, 0, 0.08]} /><B m={col} p={[0.68, 1.74, z]} s={[0.12, 1.2, 0.07]} /><mesh geometry={plane} material={q.glass} position={[1.27, 1.74, z]} scale={[1.08, 1.14, 1]} /><B c={chrome} p={[0.95, 1.0, Math.sign(z) * 0.8]} s={[0.17, 0.035, 0.035]} /></group>)}
    <mesh geometry={plane} material={q.glass} position={[1.87, 1.74, 0]} rotation={[0, Math.PI / 2, 0]} scale={[1.36, 1.14, 1]} />
    <B c={lea} p={[0.95, 0.81, 0]} s={[0.56, 0.3, 1.3]} /><B c={lea} p={[0.71, 1.22, 0]} s={[0.12, 0.62, 1.3]} />
    <B c="#7a3b22" p={[1.78, 1.04, 0]} s={[0.22, 0.24, 1.36]} />{[-0.4, 0.4].map((z) => <B key={z} c={cream} g={cyl} p={[1.665, 1.06, z]} s={[0.08, 0.02, 0.08]} r={[0, 0, Math.PI / 2]} sh={false} />)}
    <group position={VOLT} rotation={[0, 0, -0.55]}><mesh geometry={q.aro} material={mat(dark)} rotation={[0, Math.PI / 2, 0]} castShadow /><B c={chrome} g={cyl} p={[0, 0, 0]} s={[0.04, 0.04, 0.04]} r={[0, 0, Math.PI / 2]} /><B c={chrome} p={[0, 0, 0]} s={[0.016, 0.02, 0.34]} /><B c={chrome} p={[0, 0, 0]} s={[0.016, 0.34, 0.02]} /><B c={dark} g={cyl} p={[0.27, 0, 0]} s={[0.024, 0.52, 0.024]} r={[0, 0, Math.PI / 2]} />
      {(c.grip ?? []).map((a) => <B key={a} c="#4a2018" g={sph} p={[-0.012, 0.18 * Math.cos(a), 0.18 * Math.sin(a)]} s={[0.046, 0.042, 0.046]} />)}</group>
    {[-0.14, 0.02, 0.18].map((z) => <B key={z} c={chrome} p={[1.62, 0.68, z]} s={[0.03, 0.12, 0.09]} r={[0, 0, 0.5]} />)}
    <B c={dark} p={[1.76, 2.18, 0]} s={[0.03, 0.09, 0.26]} />{[-0.9, 0.9].map((z) => <group key={z}><B c={chrome} p={[1.86, 1.42, z * 0.92]} s={[0.03, 0.03, 0.2]} /><B c={dark} p={[1.86, 1.5, z]} s={[0.05, 0.28, 0.15]} /></group>)}
    {/* frente */}
    <mesh geometry={q.hood} material={col} castShadow receiveShadow /><B c={chrome} p={[2.485, 0.86, 0]} s={[0.04, 0.34, 0.66]} />{[-2, -1, 0, 1, 2].map((i) => <B key={i} c={dark} p={[2.51, 0.86, i * 0.12]} s={[0.012, 0.29, 0.04]} sh={false} />)}<B c={chrome} p={[2.54, 0.5, 0]} s={[0.09, 0.13, 1.64]} />
    {[-0.52, 0.52].map((z) => <group key={z}><B c={chrome} g={sph} p={[2.42, 0.96, z]} s={[0.15, 0.15, 0.15]} /><mesh geometry={circ} material={q.lamp} position={[2.575, 0.96, z]} rotation={[0, Math.PI / 2, 0]} scale={0.11} /></group>)}
    {[-1.55, 1.98].map((x) => [-0.72, 0.72].map((z) => <group key={x + '_' + z}>{x > 0 && <mesh geometry={q.fender} material={col} position={[x, 0.5, z]} scale={[0.56, 0.42, 0.24]} castShadow />}
      <group position={[x, RODA, z * 1.05]} rotation={[Math.PI / 2, c.spin, 0]}><B c="#26211e" g={cyl} p={[0, 0, 0]} s={[RODA, 0.24, RODA]} /><B c={cream} g={cyl} p={[0, 0, 0]} s={[0.27, 0.25, 0.27]} /><B c={c.col} g={cyl} p={[0, 0, 0]} s={[0.15, 0.27, 0.15]} /><B c="#26211e" p={[0, 0, 0]} s={[0.05, 0.275, 0.24]} /></group></group>))}
  </group>; };

// ---------- barco + cais ----------
const casco = once(() => { const N = 26, M = 9, P: number[] = [], I: number[] = []; for (let i = 0; i <= N; i++) { const u = i / N, x = -1.75 + 3.5 * u, w = 0.72 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u - 0.38) / 0.62, 2.6)), 0.6), k = 0.42 + 0.3 * Math.pow(u, 3), b = -0.26 + 0.3 * Math.pow(u, 5);
    for (let j = 0; j <= M; j++) { const a = Math.PI * j / M; P.push(x, b + (k - b) * Math.pow(Math.abs(Math.cos(a)), 1.6), w * Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.55)); } }
  for (let j = 1; j < M; j++) I.push(0, j, j + 1);   // popa fechada
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; I.push(a, b, a + 1, b, b + 1, a + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; });
const bw = (u: number) => 0.72 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u - 0.38) / 0.62, 2.6)), 0.6), bk = (u: number) => 0.42 + 0.3 * u ** 3, bb = (u: number) => -0.26 + 0.3 * u ** 5;
/** piso acompanhando o casco (nenhuma água aparece dentro) e friso vermelho na borda */
const piso = once(() => { const P: number[] = [], I: number[] = [], y = 0.05; for (let i = 0; i <= 24; i++) { const u = 0.004 + 0.93 * i / 24 * 0.95, w = bw(u) * Math.pow(Math.max(0, (y - bb(u)) / (bk(u) - bb(u))), 0.55 / 1.6) * 0.95; P.push(-1.75 + 3.5 * u, y, w, -1.75 + 3.5 * u, y, -w); if (i) { const a = 2 * i; I.push(a - 2, a - 1, a, a - 1, a + 1, a); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; });
const friso = once(() => { const Q: THREE.Vector3[] = []; for (let i = 0; i <= 26; i++) { const u = i / 26; Q.push(new THREE.Vector3(-1.75 + 3.5 * u, bk(u), bw(u))); } for (let i = 25; i >= 0; i--) { const u = i / 26; Q.push(new THREE.Vector3(-1.75 + 3.5 * u, bk(u), -bw(u))); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Q, true, 'centripetal'), 160, 0.045, 8, true); });
export const Barco: React.FC<{p: V3; ry: number; t: number}> = ({p, ry, t}) => <group><group position={[p[0], 0, p[2]]} rotation={[0, ry, 0]}><Espuma p={[-0.05, 0]} s={[1.74, 0.62]} t={t} /></group><group position={p} rotation={[0, ry, 0]}>
  <mesh geometry={casco()} material={mat('#f6ecd6', true)} castShadow receiveShadow /><mesh geometry={friso()} material={mat('#c8321f')} castShadow /><mesh geometry={piso()} material={mat('#a8713e', true)} receiveShadow />
  {[-1.15, -0.5].map((x) => <B key={x} c="#8a5a32" p={[x, 0.2, 0]} s={[0.3, 0.06, 1.0]} />)}
  <B c="#a8341f" p={[0.85, 0.33, 0]} s={[0.36, 0.54, 0.5]} /><B c="#2e2620" p={[0.66, 0.6, 0]} s={[0.05, 0.05, 0.36]} /><B c="#dfe9e2" p={[0.97, 0.74, 0]} s={[0.03, 0.3, 0.52]} r={[0, 0, -0.35]} />
  <B c="#c8432a" p={[-1.95, 0.42, 0]} s={[0.26, 0.4, 0.32]} /><B c="#2e2620" p={[-1.96, 0.0, 0]} s={[0.08, 0.5, 0.08]} />
  <B c="#d8dde4" g={cyl} p={[1.42, 0.85, 0]} s={[0.018, 0.75, 0.018]} /><B c="#c8432a" p={[1.27, 1.12, 0]} s={[0.3, 0.17, 0.012]} /></group></group>;
export const Cais: React.FC<{t: number}> = ({t}) => { const [x0, x1, z0, z1] = CAIS, n = 12; return <group>{Array.from({length: n}, (_, i) => <B key={i} m={TM().pd} {...X(x0, x1, -0.02, 0.05, z0 + i * (z1 - z0) / n, z0 + (i + 1) * (z1 - z0) / n - 0.03)} />)}
  {[[x0 + 0.1, 10.4], [x1 - 0.1, 10.4], [x0 + 0.1, z1 - 0.15], [x1 - 0.1, z1 - 0.15]].map(([x, z], i) => <group key={i}><B c="#7a5230" g={cyl} p={[x, -0.42, z]} s={[0.1, i > 1 ? 1.9 : 1.2, 0.1]} /><Espuma p={[x, z]} s={[0.17, 0.17]} t={t} /></group>)}</group>; };

// ---------- chave, placa VENDE-SE, livro, mala ----------
const etq = (n: number) => placaT(String(n), '', '#fbf3e0', '#a8341f');
/** origem = argola (onde a mão segura); haste para cima */
export const Chave: React.FC<{p: V3; ry?: number; rz?: number; k?: number; n?: number}> = ({p, ry = 0, rz = 0, k = 1, n}) => { const g = useMemo(() => new THREE.TorusGeometry(0.075, 0.024, 10, 24), []), o = '#f2b830';
  return <group position={p} rotation={[0, ry, rz]} scale={k}><mesh geometry={g} material={mat(o)} castShadow /><B c={o} g={cyl} p={[0, 0.22, 0]} s={[0.024, 0.3, 0.024]} /><B c={o} p={[0.05, 0.33, 0]} s={[0.09, 0.045, 0.026]} /><B c={o} p={[0.042, 0.25, 0]} s={[0.074, 0.045, 0.026]} /><B c={o} g={cyl} p={[0, 0.1, 0]} s={[0.036, 0.03, 0.036]} />
    {n && <group position={[-0.1, -0.1, 0.01]} rotation={[0, 0, 0.25]}><B c="#fbf3e0" p={[0, 0, 0]} s={[0.17, 0.11, 0.012]} /><mesh geometry={plane} material={etq(n)} position={[0, 0, 0.0075]} scale={[0.165, 0.105, 1]} layers={SEMTINTA} /></group>}</group>; };
export const VendeSe: React.FC<{p: V3; ry?: number; vendida?: boolean}> = ({p, ry = 0}) => <group position={p} rotation={[0, ry, 0]}><B c="#7a4a28" p={[0, 0.95, 0]} s={[0.08, 1.9, 0.08]} /><B c="#fbf3e0" p={[0, 1.74, 0.05]} s={[1.1, 0.5, 0.04]} /><mesh geometry={plane} material={placaT('VENDE-SE', '', '#fbf3e0', '#c2160c')} position={[0, 1.74, 0.0715]} scale={[1.1, 0.5, 1]} layers={SEMTINTA} /></group>;
const pag = new Map<string, THREE.Material>();
/** livro da prefeitura: n linhas já escritas (0..12) */
const pagT = (l: 0 | 1, n: number) => { const k = l + '_' + n; if (!pag.has(k)) { const c = cv(512, 640), g = c.getContext('2d')!; g.fillStyle = '#fbf3e0'; g.fillRect(0, 0, 512, 640); g.fillStyle = '#a8341f'; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, l ? 'IMPOSTO' : 'VENDA', 420, 74); g.fillText(l ? 'IMPOSTO' : 'VENDA', 256, 58); g.fillRect(30, 104, 452, 7);
  for (let i = 0; i < 12; i++) { const y = 140 + i * 41; g.fillStyle = 'rgba(60,40,24,.28)'; g.fillRect(30, y + 18, 452, 3); if (i >= n) continue; g.fillStyle = l ? '#2f6a34' : INK; g.font = `900 34px ${FONT}`; g.fillText(l ? 'PAGO' : `CASA AMARELA ${i + 1}`, 256, y); }
  pag.set(k, lookToon({map: tex(c), emissive: '#ffffff', emissiveMap: tex(c), emissiveIntensity: 0.1} as any)); } return pag.get(k)!; };
/** aberto de frente para +z; origem = meio da borda de baixo */
export const Livro: React.FC<{p: V3; ry?: number; n: number; k?: number; rx?: number; ab?: number}> = ({p, ry = 0, n, k = 1, rx = -0.06, ab = 1}) => <group position={p} rotation={[0, ry, 0]} scale={k}><group rotation={[rx, 0, 0]}>{([[-1, 0], [1, 1]] as [number, 0 | 1][]).map(([s, l]) => <group key={s} rotation={[0, -s * (0.1 + (1 - ab) * 1.44), 0]}><B c="#7a2a1c" p={[s * 0.26, 0.31, -0.02]} s={[0.53, 0.66, 0.02]} /><B c="#e8dcc0" p={[s * 0.25, 0.31, 0.005]} s={[0.49, 0.61, 0.035]} /><mesh geometry={plane} material={pagT(l, n)} position={[s * 0.25, 0.31, 0.024]} scale={[0.48, 0.6, 1]} layers={SEMTINTA} /></group>)}</group></group>;
/** origem = alça */
export const Mala: React.FC<{p: V3; ry?: number}> = ({p, ry = 0}) => <group position={p} rotation={[0, ry, 0]}><B c="#5a3420" p={[0, -0.02, 0]} s={[0.2, 0.035, 0.035]} />{[-0.09, 0.09].map((x) => <B key={x} c="#5a3420" p={[x, -0.05, 0]} s={[0.03, 0.08, 0.035]} />)}<B c="#a8713e" p={[0, -0.27, 0]} s={[0.62, 0.38, 0.19]} />{[-0.2, 0.2].map((x) => <B key={x} c="#5a3420" p={[x, -0.27, 0]} s={[0.05, 0.4, 0.21]} />)}{[-0.28, 0.28].map((x) => [-0.44, -0.1].map((y) => <B key={x + '_' + y} c="#f2b830" p={[x, y, 0]} s={[0.08, 0.06, 0.21]} />))}</group>;

export const Caneca: React.FC<{p: V3; ry?: number}> = ({p, ry = 0}) => <group position={p} rotation={[0, ry, 0]}><B c="#c8432a" g={cyl} p={[0.07, 0.03, 0]} s={[0.065, 0.14, 0.065]} /><B c="#4a2a1a" g={cyl} p={[0.07, 0.098, 0]} s={[0.054, 0.008, 0.054]} sh={false} /><mesh geometry={alca()} material={mat('#c8432a')} position={[0.0, 0.03, 0]} castShadow /></group>;
const alca = once(() => new THREE.TorusGeometry(0.036, 0.012, 8, 18));
/** cartaz da sentença, seguro pela borda de baixo */
export const Cartaz: React.FC<{p: V3; ry?: number; k?: number}> = ({p, ry = 0, k = 1}) => <group position={p} rotation={[0, ry, 0]} scale={k}><B c="#fbf3e0" p={[0, 0.2, 0]} s={[0.84, 0.46, 0.025]} /><mesh geometry={plane} material={placaT('5 ANOS', 'DE PRISÃO', '#fbf3e0', '#c2160c')} position={[0, 0.2, 0.0145]} scale={[0.84, 0.46, 1]} layers={SEMTINTA} /></group>;
/** fechadura de latão e faixa de lacre: ficam na folha da porta, só com ela fechada */
export const Fechadura: React.FC = () => <group position={[PX - 0.36, 0.98, -0.018]}><B c="#f2b830" p={[0, 0, 0]} s={[0.17, 0.27, 0.03]} /><B c="#c88a20" g={cyl} p={[0, 0.075, 0.03]} s={[0.036, 0.05, 0.036]} r={[Math.PI / 2, 0, 0]} /><mesh geometry={circ} material={mat('#1c1612')} position={[0, -0.025, 0.017]} scale={0.026} /><B c="#1c1612" p={[0, -0.07, 0.012]} s={[0.024, 0.075, 0.01]} sh={false} /></group>;
export const Lacre: React.FC<{k: number}> = ({k}) => <group position={[PX, 1.52, 0.03]} rotation={[0, 0, 0.16]} scale={k}><mesh geometry={box} material={mat('#c2160c')} scale={[1.06, 0.3, 0.012]} castShadow /><mesh geometry={plane} material={placaT('LACRADA', '', '#c2160c', '#fbf3e0')} position={[0, 0, 0.0075]} scale={[1.06, 0.3, 1]} layers={SEMTINTA} /></group>;
