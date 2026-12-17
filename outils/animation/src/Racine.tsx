import {PubCarte} from './PubCarte';
import React from 'react';
import {Composition, AbsoluteFill, useCurrentFrame, useVideoConfig, spring, interpolate} from 'remotion';

// Titre d'accroche animé (fond transparent) : arrive en « pop », petite secousse, soulignement jaune.
export const Titre: React.FC<{titre: string; sousTitre?: string}> = ({titre, sousTitre}) => {
  const f = useCurrentFrame(); const {fps, durationInFrames} = useVideoConfig();
  const pop = spring({frame: f, fps, config: {damping: 9, stiffness: 160}});
  const sortie = interpolate(f, [durationInFrames - 8, durationInFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const secousse = f < 12 ? Math.sin(f * 2.2) * (12 - f) * 0.6 : 0;
  const trait = interpolate(f, [6, 16], [0, 100], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: 380, opacity: sortie}}>
      <div style={{transform: `scale(${0.6 + 0.4 * pop}) rotate(${secousse * 0.15}deg) translateX(${secousse}px)`, textAlign: 'center'}}>
        <div style={{display: 'inline-block', background: '#fff', color: '#0b0b0c', fontFamily: 'Inter Display, Inter, sans-serif', fontWeight: 900,
          fontSize: 86, lineHeight: 1.05, padding: '18px 34px', borderRadius: 26, maxWidth: 920, boxShadow: '0 12px 40px rgba(0,0,0,.45)'}}>
          {titre.toUpperCase()}
          <div style={{height: 10, width: `${trait}%`, background: '#FFD400', borderRadius: 6, marginTop: 10}} />
        </div>
        {sousTitre ? <div style={{marginTop: 22, color: '#FFD400', fontFamily: 'Inter Display, Inter, sans-serif', fontWeight: 900, fontSize: 58,
          textShadow: '0 4px 14px rgba(0,0,0,.8)', opacity: interpolate(f, [10, 18], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>{sousTitre}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

// Compteur qui défile (ex. 300 → 90), comme dans les séries qui cartonnent.
export const Compteur: React.FC<{de: number; a: number; prefixe?: string; suffixe?: string}> = ({de, a, prefixe = '', suffixe = ''}) => {
  const f = useCurrentFrame(); const {durationInFrames, fps} = useVideoConfig();
  const v = Math.round(interpolate(f, [0, durationInFrames * 0.8], [de, a], {extrapolateRight: 'clamp'}));
  const pop = spring({frame: f, fps, config: {damping: 10}});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: 220}}>
      <div style={{transform: `scale(${0.7 + 0.3 * pop})`, fontFamily: 'Inter Display, Inter, sans-serif', fontWeight: 900, fontSize: 120, color: '#fff',
        WebkitTextStroke: '6px #000', textShadow: '0 6px 18px rgba(0,0,0,.7)'}}>{prefixe}{v.toLocaleString('fr-FR')}{suffixe}</div>
    </AbsoluteFill>
  );
};

export const Racine: React.FC = () => (
  <>
    <Composition id="Titre" component={Titre} durationInFrames={75} fps={30} width={1080} height={1920} defaultProps={{titre: 'Le traître a un nom', sousTitre: 'Ép. 5'}} />
    <Composition id="Compteur" component={Compteur} durationInFrames={45} fps={30} width={1080} height={1920} defaultProps={{de: 300, a: 90, suffixe: ' M'}} />
    <Composition id="PubCarte" component={PubCarte} durationInFrames={615} fps={30} width={1080} height={1920} />
  </>
);
