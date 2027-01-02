import React from 'react';
import * as THREE from 'three';
import {type Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Town} from '../../engine/kits/downtown/town';
import {camAt} from '../../engine/camera/camera';
import {Roadster, type RoadP} from '../02_placa/props';
import {Cadeira, Molhado} from '../07_quinze/props';
import type {Stage} from './stage';
import {Guarda, Fechado, LojaG, Agua, Chuva, Ceu, Sol, Vale, Jornal, Moedas, Brilho, Barco, Remo, Carroca, Fabrica, Porao} from './props';
import {FZ, FL, CAD_RY} from './world';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
export const SetBefore: React.FC<P> = ({f, st, cam}) => { const w = st.w, t = f / 30, a = camAt(t).l, ceu = <><Ceu k={w.nub} /></>;
  if (w.lugar === 'porao') return <Porao t={t} />;
  if (w.lugar === 'fabrica') return <><Fabrica t={t} fumo={w.fumo} />{ceu}<Sol p={[-16, 20, -45]} r={4.2} t={t} cam={cam} k={1 - w.nub} />{w.agua > 0 && <Agua y={w.agua} t={t} z0={-40} z1={30} />}{w.chuva > 0 && <Chuva t={t} k={w.chuva} c={[a.x, 0, a.z]} cam={cam} y0={w.agua} livre />}{w.carroca && <Carroca {...w.carroca} />}{w.barco && <Barco {...w.barco} />}{w.remo && <Remo {...w.remo} />}</>;
  return <><Town tod="day" />{ceu}<Sol p={[-60, 24, 9]} r={6} t={t} cam={cam} k={1 - w.nub} />
    <group position={[0, 0, FZ]}><LojaG tema="sol" porta={w.portaS} estoque={w.estS} t={t} /></group><group position={[0, 0, FL]} rotation={[0, Math.PI, 0]}><LojaG tema="chuva" porta={w.portaC} estoque={w.estC} acesa={w.portaC > 0.1} t={t} /></group>
    {w.cadeira && <Cadeira p={w.cadeira} ry={CAD_RY} />}{st.cars.map((c, i) => <Roadster key={i} c={c as RoadP} />)}{w.agua > 0 && <Agua y={w.agua} t={t} />}{w.chuva > 0 && <Chuva t={t} k={w.chuva} c={[a.x, 0, a.z]} cam={cam} y0={w.agua} />}{w.barco && <Barco {...w.barco} />}{w.remo && <Remo {...w.remo} />}</>; };
export const SetAfter: React.FC<P> = ({f, st, cam}) => { const w = st.w, t = f / 30;
  return <>{w.guardas.map((g, i) => <Guarda key={i} {...g} />)}{w.fechados.map((g, i) => <Fechado key={i} {...g} />)}{w.vales.map((g, i) => <Vale key={i} {...g} />)}{w.jornal && <Jornal {...w.jornal} />}{w.moedas.map((g, i) => <Moedas key={i} {...g} />)}{w.brilho && <Brilho p={w.brilho.p} k={w.brilho.k} t={t} yaw={Math.atan2(cam.x - w.brilho.p[0], cam.z - w.brilho.p[2])} />}{w.molhados.map((p, i) => <Molhado key={'m' + i} p={p} t={t} cam={cam} />)}</>; };
