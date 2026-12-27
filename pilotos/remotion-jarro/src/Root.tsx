import React from 'react';
import {Composition} from 'remotion';
import {Teste25D} from './Teste25D';
import {ProvaTroca25D} from './ProvaTroca25D';
import {JarroV4} from './v4/JarroV4';
import {JarroV5} from './v5/JarroV5';
import {JarroV6} from './v6/JarroV6';
import {JarroV7} from './v7/JarroV7';
import {Piloto} from './Piloto';
import {BibliotecaFolha} from './biblioteca/Folha';
import {Camara} from './camara/Camara';
import {Folha} from './Folha';
import {Elenco} from './Elenco';
import {Tunel} from './Tunel';
export const Root: React.FC = () => (
  <>
    <Composition id="Camara" component={Camara} durationInFrames={1722} fps={30} width={1080} height={1920} />
    <Composition id="BibliotecaFolha" component={BibliotecaFolha} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="Piloto" component={Piloto} durationInFrames={300} fps={30} width={1080} height={1920} />
    <Composition id="JarroV7" component={JarroV7} durationInFrames={450} fps={30} width={1080} height={1920} />
    <Composition id="JarroV6" component={JarroV6} durationInFrames={450} fps={30} width={1080} height={1920} />
    <Composition id="JarroV5" component={JarroV5} durationInFrames={450} fps={30} width={1080} height={1920} />
    <Composition id="JarroV4" component={JarroV4} durationInFrames={450} fps={30} width={1080} height={1920} />
    <Composition id="ProvaTroca25D" component={ProvaTroca25D} durationInFrames={160} fps={30} width={1080} height={1920} />
    <Composition id="Teste25D" component={Teste25D} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="Tunel" component={Tunel} durationInFrames={450} fps={30} width={1080} height={1920} />
    <Composition id="Elenco" component={Elenco} durationInFrames={17} fps={30} width={600} height={800} />
    <Composition id="Folha" component={Folha} durationInFrames={67} fps={30} width={540} height={600} />
  </>
);
