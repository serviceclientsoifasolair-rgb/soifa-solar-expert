import React from 'react';
import {Composition} from 'remotion';
import {IntroMarque} from './IntroMarque.jsx';
// Modèles configurables : chaque Composition accepte des props (texte, couleurs, format).
export const Root = () => (
  <>
    <Composition id="IntroMarque-9x16" component={IntroMarque} durationInFrames={150} fps={30} width={1080} height={1920}
      defaultProps={{annonce: 'Deux maisons, un seul kit ?', accent: '#FF6B57', fond1: '#2C3E66', fond2: '#16213C'}} />
    <Composition id="IntroMarque-16x9" component={IntroMarque} durationInFrames={150} fps={30} width={1920} height={1080}
      defaultProps={{annonce: 'Deux maisons, un seul kit ?', accent: '#FF6B57', fond1: '#2C3E66', fond2: '#16213C'}} />
    <Composition id="IntroMarque-1x1" component={IntroMarque} durationInFrames={150} fps={30} width={1080} height={1080}
      defaultProps={{annonce: 'Deux maisons, un seul kit ?', accent: '#FF6B57', fond1: '#2C3E66', fond2: '#16213C'}} />
  </>
);
