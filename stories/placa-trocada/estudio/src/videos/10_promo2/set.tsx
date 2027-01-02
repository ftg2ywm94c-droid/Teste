import React from 'react';
import * as THREE from 'three';
import {type Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Town} from '../../engine/kits/downtown/town';
import {LAMPS_N, LAMPS_F, LZ} from '../../engine/kits/downtown/townData';
import {camAt} from '../../engine/camera/camera';
import {LojaG, Sol, Guarda, Jornal} from '../08_guardachuva/props';
import {PC, Prancheta, Cine, Chat, Caixa, Fumaca} from '../09_promo/props';
import {FZ, FL} from '../08_guardachuva/world';
import {PC_P, PR_P, CI_P, CHAT_O, noChat} from './world';
import {BOCA} from '../09_promo/world';
import type {Stage} from './stage';
import {MOOD} from './look';
import * as P from './props';
export {Textos} from './textos';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type Q = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const V90 = Math.PI / 2;
export const SetBefore: React.FC<Q> = ({f, st, cam}) => { const w = st.w, t = f / 30, a = camAt(t).l, noite = MOOD(f), loc = new THREE.Vector3(CHAT_O[2] - cam.z, cam.y, cam.x - CHAT_O[0]); P.ondas(w);
  return <><P.Mundo><Town tod="day" /><P.Temporal k={w.nub} /><Sol p={[-120, 21, 9.4]} r={6.5} t={t} cam={cam} k={w.sol} /><P.Arco k={w.sol} />
      <group position={[0, 0, FZ]}><LojaG tema="sol" porta={1} estoque={1} acesa={noite > 0.5} t={t} /></group><group position={[0, 0, FL]} rotation={[0, Math.PI, 0]}><LojaG tema="chuva" porta={0} estoque={0} acesa={noite > 0.5} t={t} /></group>{w.carro && <P.Carro {...w.carro} luz={w.nub * (1 - w.carro.x)} />}</P.Mundo>
    <P.Raio k={w.bolt} cam={cam} /><directionalLight position={[-30, 22, 9]} intensity={w.gel > 0.5 ? 1.4 * w.raio + 5 * Math.max(0, w.raio - 0.75) : 7 * w.raio} color="#cfd8ea" />
    <pointLight position={[0, 2.5, FZ + 1.0]} intensity={26 * noite} distance={9} decay={1.5} color="#ffc070" />
    {noite > 0.01 && [...LAMPS_N.map((x) => [x, LZ[0]]), ...LAMPS_F.map((x) => [x, LZ[1]])].filter(([x]) => Math.abs(x) < 20).map(([x, z]) => <P.Brilha key={x + '_' + z} p={[x, 3.38, z]} s={2.6} c="#ffb860" o={0.85 * noite} cam={cam} />)}
    <P.Molhado k={w.molha} t={w.wt} pingo={w.chuva * (1 - w.gel)} cinza={w.blocos} />
    {w.chuva > 0.005 && <P.Chuva t={w.wt} k={w.chuva} gel={w.gel} c={[a.x, 0, a.z]} cam={cam} />}{w.carro && w.nub > 0.5 && w.carro.x < 0.02 && t < 13 && <P.Esguicho p={w.carro.p} ry={w.carro.ry} t={w.wt} k={w.gel ? 0.8 * (1 - w.carro.x) : 1} cam={cam} />}
    <P.Blocos k={w.blocos} t={t} />
    {w.pc > 0 && <group position={PC_P} rotation={[0, V90 - 0.12, 0]}><PC p={[0, 0, 0]} k={0.8 * w.pc} /></group>}{w.pr > 0 && <group position={PR_P} rotation={[0, V90 + 0.1, 0]}><Prancheta p={[0, 0, 0]} k={0.92 * w.pr} /></group>}{w.ci > 0 && <Cine p={CI_P} r={[0, V90 - 0.5, 0]} k={0.95 * w.ci} t={t} />}
    {w.chat && w.chat.k > 0.01 && w.chat.some > 0.02 && <group position={noChat(BOCA).map((v, i) => v - w.chat!.some * (v - CHAT_O[i])) as any} scale={w.chat.some} rotation={[0, V90, 0]}><Chat t={t} cam={loc} {...w.chat} /></group>}</>; };
export const SetAfter: React.FC<Q> = ({f, st, cam}) => { const w = st.w, t = f / 30; return <>{w.cubos.map((c) => <P.Cubos key={c.id} {...c} />)}{w.janelas.map((j) => <P.Janela key={j.id} {...j} cam={cam} />)}{w.guarda && <Guarda {...w.guarda} a={1} c={1} k={0.95} />}{w.jornais.map((j, i) => <Jornal key={i} {...j} />)}{w.fone && <P.Fone {...w.fone} cam={cam} />}{w.caixa && <Caixa {...w.caixa} t={t} cam={cam} />}{w.fum.map((q, i) => <Fumaca key={i} {...q} cam={cam} />)}</>; };
