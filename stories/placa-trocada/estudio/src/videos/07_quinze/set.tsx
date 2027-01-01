import React from 'react';
import * as THREE from 'three';
import {type Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Town} from '../../engine/kits/downtown/town';
import {camAt, charPts} from '../../engine/camera/camera';
import type {Stage} from './stage';
import {Escritorio, Casa, Predio, ChuvaRua, Pocas, Pasta, Cracha, Bolo, Carrinho, Carimbo, ChaveVelha, Molhado, Maquina, Pilha, type Luz} from './props';
import type {V3} from './world';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
export const SetBefore: React.FC<P> = ({f, st, tod, cam}) => { const w = st.w, t = f / 30;
  if (w.lugar === 'casa') return <Casa t={t} />;
  if (w.lugar === 'rua') { const a = camAt(t).l; return <><Town tod="day" /><Predio t={t} /><Pocas /><ChuvaRua t={t} c={[a.x, 0, a.z]} cam={cam} /></>; }
  const l: Luz = tod === 'storm' ? 'chuva' : tod === 'golden' ? 'tarde' : 'dia';
  return <><Escritorio t={t} l={l} hora={w.hora} porta={w.porta} ab={w.ab} mesaDele={w.mesaDele} semMaq={!!w.maquina} />{w.maquina && <Maquina {...w.maquina} t={t} />}{w.carrinho && <Carrinho {...w.carrinho} />}{w.bolo && <Bolo {...w.bolo} t={t} />}{w.pilhas.map((q, i) => <Pilha key={i} {...q} />)}</>; };
export const SetAfter: React.FC<P> = ({f, st, cam, vel}) => { const w = st.w, t = f / 30, I = new Map(st.people.map((p, i) => [p.who, i]));
  return <>{w.pasta && <Pasta {...w.pasta} />}{w.papel && <mesh position={w.papel.p} rotation={w.papel.r} scale={[0.22, 0.28, 1]}><planeGeometry /><meshBasicMaterial color="#e9e6da" side={THREE.DoubleSide} /></mesh>}{w.carimbo && <Carimbo p={w.carimbo} />}{w.chave && <ChaveVelha {...w.chave} />}{w.cracha && w.cracha.p && <Cracha p={w.cracha.p} r={w.cracha.r} k={w.cracha.k} />}{w.molhados.map((p, i) => <Molhado key={i} p={p} t={t} cam={cam} />)}
    {w.crachaEm && (() => { const i = I.get(w.crachaEm!); if (i === undefined) return null; const p = st.people[i], yaw = Math.atan2(cam.x - p.p[0], cam.z - p.p[2]), y = p.sit ? 0.74 : 0.66, n = 0.13, q: V3 = [p.p[0] + Math.sin(yaw) * n + Math.cos(yaw) * 0.09, p.p[1] + y, p.p[2] + Math.cos(yaw) * n - Math.sin(yaw) * 0.09]; void charPts; void vel; return <Cracha p={q} r={[0, yaw, -0.06]} k={0.72} />; })()}</>; };
