import React, {useMemo} from 'react';
import * as THREE from 'three';
import {LOOK_SKY, type Tod} from '../../engine/look/look';
import {useMats, Set, type Mats} from '../../engine/kits/grocery/store';
import {Town, StreetClock, paintSky} from '../../engine/kits/downtown/town';
import {charPts, camAt} from '../../engine/camera/camera';
import {Roadster, type RoadP} from '../02_placa/props';
import type {Stage, Held} from './stage';
import {Restaurante, ParedeGatos, Alfaiate, LojaCarros, Banco, RuaLateral, Chuva, Pocas, Paes, Cheque, Moldura, Quebra, Talao, Carteira, MaoCaneta} from './props';
import type {V3} from './world';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
/** céu de tempestade: cobre o céu da quadra por dentro */
const CeuChuva: React.FC = () => { const m = useMemo(() => { const t = paintSky(LOOK_SKY.storm); t.repeat.set(2, 1); return {a: new THREE.MeshBasicMaterial({map: t, side: THREE.BackSide, fog: false}), b: new THREE.MeshBasicMaterial({color: LOOK_SKY.storm.cap, side: THREE.DoubleSide, fog: false}), g: new THREE.CylinderGeometry(180, 180, 142, 48, 1, true), d: new THREE.CircleGeometry(180, 32)}; }, []);
  return <group position={[0, 52, 10]}><mesh geometry={m.g} material={m.a} /><mesh geometry={m.d} material={m.b} rotation={[Math.PI / 2, 0, 0]} position={[0, 70.5, 0]} /></group>; };
export const SetBefore: React.FC<P> = ({d, f, st, tod, cam}) => { const w = st.w, t = f / 30; if (w.dentro) return <><Set m={d} f={f} /><Paes /></>;
  const a = camAt(t).l; return <><Town tod={tod === 'golden' ? 'golden' : 'day'} />{tod === 'storm' && <CeuChuva />}<StreetClock hours={w.chuva ? 4.2 : 12.3} /><Restaurante tel={w.tel} semTeto={w.semTelhado && !w.tel} moldura={w.mR} /><ParedeGatos vazias={w.vazias} qt={w.qt} /><Alfaiate moldura={w.mA} /><LojaCarros moldura={w.mC} /><Banco /><RuaLateral />
    <Roadster c={{p: [20.2, 0.012, 1.0], ry: 0.35, col: '#2f7f86', spin: 0, incl: -0.5}} />{st.cars.map((c, i) => <Roadster key={i} c={c as RoadP} />)}{w.chuva && <><Pocas /><Chuva t={t} c={[a.x, 0, a.z]} cam={cam} semTelhado={w.semTelhado} /></>}{w.quebra && <Quebra {...w.quebra} />}{w.soltos.map((c, i) => <Cheque key={i} {...c} centro />)}{w.caneta && <MaoCaneta {...w.caneta} />}</>; };
export const SetAfter: React.FC<P> = ({f, st, cam, vel}) => { const w = st.w, I = new Map(st.people.map((p, i) => [p.who, i]));
  const at = (h: Held) => { const i = I.get(h.who); if (i === undefined) return null; const p = st.people[i], q = charPts(p, f, cam, vel[i]), yaw = Math.atan2(cam.x - p.p[0], cam.z - p.p[2]); return {a: h.hand === 'LR' ? q.handL.clone().lerp(q.handR, 0.5) : h.hand === 'L' ? q.handL : q.handR, yaw, n: {x: Math.sin(yaw), z: Math.cos(yaw)}}; };
  return <>{w.held.map((h, i) => { const q = at(h); if (!q) return null; const o = (dy: number, dn: number): V3 => [q.a.x + q.n.x * dn, q.a.y + dy, q.a.z + q.n.z * dn];
    const lado = h.hand === 'L' ? -1 : 1, fora = (d: number): V3 => { const b = o(0.02, 0.05); return [b[0] + Math.cos(q.yaw) * d * lado, b[1], b[2] - Math.sin(q.yaw) * d * lado]; };
    switch (h.kind) { case 'cheque': return <Cheque key={i} p={fora(0.15 * (h.k ?? 0.95))} r={[0, q.yaw, 0]} k={h.k ?? 0.95} />; case 'moldura': return <Moldura key={i} p={o(0.05, 0.03)} r={[0, q.yaw, 0]} k={h.k ?? 1} />; case 'talao': return <Talao key={i} p={o(0, 0.03)} ry={q.yaw} k={h.k ?? 1} />; case 'carteira': return <Carteira key={i} p={o(-0.02, 0.03)} ry={q.yaw} />; } })}</>; };
