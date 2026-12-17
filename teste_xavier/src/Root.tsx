import React from "react";
import { Composition } from "remotion";
import { PisaShort, PISA_FRAMES } from "./videos/pisa/Pisa";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { ApagaoShort, APAGAO_FRAMES } from "./videos/apagao/Apagao";
import { LuzShort, LUZ_FRAMES } from "./videos/luz/Luz";
import { VendavalShort, VENDAVAL_FRAMES } from "./videos/vendaval/Vendaval";
import { OnibusShort, ONIBUS_FRAMES } from "./videos/onibus/Onibus";
import { Vendaval2Short, VENDAVAL2_FRAMES } from "./videos/vendaval2/Vendaval2";
import { Vendaval3Short, VENDAVAL3_FRAMES } from "./videos/vendaval3/Vendaval3";
import { Jogador2Short, JOGADOR2_FRAMES } from "./videos/jogador2/Jogador2";
import { NoiteLivreShort, NOITELIVRE_FRAMES } from "./videos/noitelivre/NoiteLivre";
import { VisitaShort, VISITA_FRAMES } from "./videos/visita/Visita";
import { PilotoShort, PILOTO_FRAMES } from "./videos/piloto/Piloto";
import { ChaveShort, CHAVE_FRAMES } from "./videos/chave/Chave";
import { Chave2Short, CHAVE2_FRAMES } from "./videos/chave2/Chave2";
import { FantasmaShort, FANTASMA_FRAMES } from "./videos/fantasma/Fantasma";
import { Sheet22 } from "./videos/fantasma/Sheet22";
import { BastoesShort, BASTOES_FRAMES } from "./videos/bastoes/Bastoes";
import { RelogioShort, RELOGIO_FRAMES } from "./videos/relogio/Relogio";
import { PetrovShort, PETROV_FRAMES } from "./videos/petrov/Petrov";
import { ElevadorShort, ELEVADOR_FRAMES } from "./videos/elevador/Elevador";
import { GpsShort, GPS_FRAMES } from "./videos/gps/Gps";
import { CorridaShort, CORRIDA_FRAMES } from "./videos/corrida/Corrida";
import { CarteiroShort, CARTEIRO_FRAMES } from "./videos/carteiro/Carteiro";
import { RaioShort, RAIO_FRAMES } from "./videos/raio/Raio";
import { PixShort, PIX_FRAMES } from "./videos/pix/Pix";
import { BacteriaShort, BACTERIA_FRAMES } from "./videos/bacteria/Bacteria";
import { PedreiroShort, PEDREIRO_FRAMES } from "./videos/pedreiro/Pedreiro";
import { JulianeShort, JULIANE_FRAMES } from "./videos/juliane/Juliane";
import { CalibShort, CALIB_FRAMES } from "./videos/calib/Calib";
import { ChernoShort, CHERNO_FRAMES } from "./videos/cherno/Cherno";
import { AvatarToon } from "./videos/avatar/Avatar";
import { Onibus2Short, ONIBUS2_FRAMES } from "./videos/onibus2/Onibus2";
// Cada desenho novo: copie templates/pisa/ para src/videos/<nome>/, renomeie e registre aqui.
export const Root: React.FC = () => (
  <>
    <Composition id="PisaShort" component={PisaShort} durationInFrames={PISA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="ApagaoShort" component={ApagaoShort} durationInFrames={APAGAO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="LuzShort" component={LuzShort} durationInFrames={LUZ_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="VendavalShort" component={VendavalShort} durationInFrames={VENDAVAL_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="OnibusShort" component={OnibusShort} durationInFrames={ONIBUS_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Vendaval2Short" component={Vendaval2Short} durationInFrames={VENDAVAL2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Vendaval3Short" component={Vendaval3Short} durationInFrames={VENDAVAL3_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Jogador2Short" component={Jogador2Short} durationInFrames={JOGADOR2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="NoiteLivreShort" component={NoiteLivreShort} durationInFrames={NOITELIVRE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="VisitaShort" component={VisitaShort} durationInFrames={VISITA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="PilotoShort" component={PilotoShort} durationInFrames={PILOTO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="ChaveShort" component={ChaveShort} durationInFrames={CHAVE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Chave2Short" component={Chave2Short} durationInFrames={CHAVE2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Sheet22" component={Sheet22} durationInFrames={1} fps={30} width={1080} height={1920} />
    <Composition id="FantasmaShort" component={FantasmaShort} durationInFrames={FANTASMA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="BastoesShort" component={BastoesShort} durationInFrames={BASTOES_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="RelogioShort" component={RelogioShort} durationInFrames={RELOGIO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="PetrovShort" component={PetrovShort} durationInFrames={PETROV_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="ElevadorShort" component={ElevadorShort} durationInFrames={ELEVADOR_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="GpsShort" component={GpsShort} durationInFrames={GPS_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="CorridaShort" component={CorridaShort} durationInFrames={CORRIDA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="CarteiroShort" component={CarteiroShort} durationInFrames={CARTEIRO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="RaioShort" component={RaioShort} durationInFrames={RAIO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="PixShort" component={PixShort} durationInFrames={PIX_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="BacteriaShort" component={BacteriaShort} durationInFrames={BACTERIA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="PedreiroShort" component={PedreiroShort} durationInFrames={PEDREIRO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="CalibShort" component={CalibShort} durationInFrames={CALIB_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="JulianeShort" component={JulianeShort} durationInFrames={JULIANE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="ChernoShort" component={ChernoShort} durationInFrames={CHERNO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="AvatarToon" component={AvatarToon} durationInFrames={1} fps={30} width={1080} height={1080} />
    <Composition id="Onibus2Short" component={Onibus2Short} durationInFrames={ONIBUS2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
