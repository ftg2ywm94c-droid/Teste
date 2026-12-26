import React from 'react';
import {Composition} from 'remotion';
import {Piloto} from './Piloto';
export const Root: React.FC = () => (
  <Composition id="Piloto" component={Piloto} durationInFrames={300} fps={30} width={1080} height={1920} />
);
