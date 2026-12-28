import React, {useEffect, useState} from 'react';
import * as THREE from 'three';
import {staticFile, delayRender, continueRender} from 'remotion';
import type {Tod} from '../../engine/look/look';
import {useMats, Set, type Mats} from '../../engine/kits/grocery/store';
import {Town, StreetClock} from '../../engine/kits/downtown/town';
import {charPts} from '../../engine/camera/camera';
import type {Stage, Held} from './stage';
import {Roadster, Houses, MailBoxes, Envelopes, Radar, Televisor, Plate, Sack, Screwdriver, Cash, PHH, PLATE_L, type RoadP} from './props';
import {BOX_ELE, BOX_VIZ, RADARS, RADAR_Z, CAR_ELE, GAR, DOOR, type V3} from './world';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: 'mix.wav', bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
/** filmagem da câmera: atlas 6x6 de quadros 480x360 a 6 q/s, gerado pelo vídeo 03_cctv */
export const CCTV_ON = {v: process.env.VIDEO !== '03_cctv'};
const useCctv = (need: boolean) => { const [t, setT] = useState<THREE.Texture | null>(null); const [h] = useState(() => (need ? delayRender('cctv') : 0));
  useEffect(() => { if (!need) return; new THREE.TextureLoader().load(staticFile('cctv.png'), (x) => { x.colorSpace = THREE.SRGBColorSpace; x.repeat.set(1 / 6, 1 / 6); x.generateMipmaps = false; x.minFilter = THREE.LinearFilter; setT(x); continueRender(h); }, undefined, () => continueRender(h)); }, []); return t; };
export const SetBefore: React.FC<P> = ({d, f, st, tod, cam}) => { const w = st.w, tv = useCctv(CCTV_ON.v), dentro = cam.x < 6 && cam.z < 4.1;
  if (tv && w.tv >= 0) { const i = Math.min(35, Math.floor(w.tv * 6)); tv.offset.set((i % 6) / 6, 1 - (Math.floor(i / 6) + 1) / 6); }
  return <>
    <Set m={d} f={f} /><Town tod={tod} /><StreetClock hours={st.clock} />
    <Houses open={w.open} doorV={w.doorV} doorE={w.doorE} night={w.night} />
    {st.cars.map((c, i) => <Roadster key={i} c={c as RoadP} />)}
    {(w.night < 0.5 || process.env.VIDEO === '03_cctv') && <MailBoxes items={[{p: BOX_ELE, k: 'ele', open: w.boxE}, {p: BOX_VIZ, k: 'viz', open: w.boxV}]} />}
    {RADARS.map((x, i) => <Radar key={i} x={x} z={RADAR_Z} flash={w.flash[i]} visto={w.visto[i]} cam={cam} />)}
    {(w.toc ?? 0) > 0.02 && [-0.75, 0, 0.75].map((a, i) => <mesh key={'toc' + i} position={[28.13 + Math.cos(a) * 0.12, 0.74 + Math.sin(a) * 0.17, 0.09]} rotation={[0, 0, a]} scale={[0.1 * (0.5 + 0.5 * w.toc!), 0.026, 0.01]} layers={3}><boxGeometry /><meshBasicMaterial color="#fff3d6" /></mesh>)}
    <Televisor map={w.tv >= 0 ? tv : null} /><Envelopes e={w.env} />{w.cash > 0 && <Cash p={[-1.67, 1.05, 1.7]} n={w.cash} />}
    {!dentro && w.night > 0 && <><pointLight position={[GAR.viz, 2.2, -0.9]} intensity={16} distance={8} decay={1.4} color="#ffc27a" /><spotLight position={[22.4, 3.6, 8.6]} intensity={46} distance={13} decay={1.3} angle={0.75} penumbra={0.9} color="#ffd9a0" target-position={[22, 0.6, 4.6]} /><pointLight position={[DOOR.viz - 0.9, 2.0, 0.8]} intensity={6} distance={6} color="#ffb35e" /></>}
    {dentro && st.clock > 5 && st.clock < 6 && <pointLight position={[-0.9, 2.3, 3.1]} intensity={9} distance={6} decay={1.4} color="#ffe0b4" />}
    {!dentro && !w.night && w.open > 0.05 && <pointLight position={[GAR.viz, 2.1, 0.4]} intensity={5 * w.open} distance={6} decay={1.4} color="#ffe2b8" />}
  </>; };
export const SetAfter: React.FC<P> = ({f, st, cam, vel}) => { const w = st.w;
  const at = (h: Held) => { const i = st.people.findIndex((p) => p.who === h.who); if (i < 0) return null; const q = charPts(st.people[i], f, cam, vel[i]), p = st.people[i], yaw = Math.atan2(cam.x - p.p[0], cam.z - p.p[2]), a = h.hand === 'LR' ? q.handL.clone().lerp(q.handR, 0.5) : h.hand === 'L' ? q.handL : q.handR; return {a, yaw, n: new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw))}; };
  const sd = (h: Held) => (h.kind !== 'placa' ? 0 : h.hand === 'L' ? -0.06 : 0.06);   // placa segura perto da borda de dentro
  const mk = (h: Held, i: number) => { const q = at(h); if (!q) return null; const k = sd(h), o = (dy: number, dn: number): V3 => [q.a.x + q.n.x * dn + q.n.z * k, q.a.y + dy, q.a.z + q.n.z * dn - q.n.x * k];
    switch (h.kind) { case 'placa': return <Plate key={i} t={h.txt!} p={o(PHH / 2 - 0.035, 0.018)} ry={q.yaw} assina={h.assina ?? 0} />; case 'chave': return <Screwdriver key={i} p={o(0.03, 0.05)} ry={q.yaw} rz={h.rz ?? 0} />; case 'nota': return <Cash key={i} p={o(-0.04, 0.05)} n={1} />;
      case 'saco': return <Sack key={i} p={o(0, 0.05)} rz={h.rz ?? 0} ry={q.yaw} />;
      case 'pilha': return <group key={i} position={o(0.035, 0.06)} rotation={[0, q.yaw, 0]}><Envelopes e={Array.from({length: h.n ?? 47}, (_, j) => ({p: [Math.sin(j * 2.1) * 0.012, 0.006 + j * 0.0066, Math.cos(j * 1.7) * 0.008] as V3, r: [0, Math.sin(j * 3.3) * 0.12, 0] as V3, s: 1.05}))} /></group>; } };
  return <>{w.held.map(mk)}{w.mount && (() => { const q = at({who: 'youngman', hand: 'L', kind: 'placa'})!; const fin: V3 = [CAR_ELE[0], PLATE_L[1], CAR_ELE[2] + PLATE_L[0]], u = w.mount!.u, h: V3 = [q.a.x + q.n.x * 0.018 - q.n.z * 0.06, q.a.y + PHH / 2 - 0.035, q.a.z + q.n.z * 0.018 + q.n.x * 0.06], e = Math.pow(u, 1.0);
    return <Plate t={w.mount!.txt} p={[h[0] + (fin[0] - h[0]) * e, h[1] + (fin[1] - h[1]) * e, h[2] + (fin[2] - h[2]) * e]} ry={q.yaw * (1 - e)} />; })()}</>; };
