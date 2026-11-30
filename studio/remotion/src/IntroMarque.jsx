import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
// Ouverture officielle SoifaSolaïR : logo officiel (jamais modifié, seulement redimensionné), rayons, signature, annonce.
export const IntroMarque = ({annonce, accent, fond1, fond2}) => {
  const f = useCurrentFrame(); const {fps, width, height} = useVideoConfig();
  const u = Math.min(width, height) / 1080;            // échelle selon le format
  const pop = spring({frame: f - 8, fps, config: {damping: 14}});
  const rays = interpolate(f, [0, 30], [0, 1], {extrapolateRight: 'clamp'});
  const sweep = interpolate(f, [35, 65], [-0.6, 1.6], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const sig = (k) => interpolate(f, [40 + k * 8, 55 + k * 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const ann = interpolate(f, [80, 100], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const vertical = height > width;
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, ${fond1}, ${fond2})`, fontFamily: 'Inter, sans-serif', alignItems: 'center'}}>
      <AbsoluteFill style={{background: `repeating-conic-gradient(from ${f * 0.4}deg at 50% ${vertical ? 32 : 40}%, rgba(255,196,64,${0.13 * rays * 0.7}) 0deg 6deg, transparent 6deg 22.5deg)`}} />
      <div style={{position: 'absolute', top: vertical ? height * 0.18 : height * 0.12, transform: `scale(${0.8 + 0.2 * pop})`, opacity: pop,
        background: 'white', borderRadius: 40 * u, padding: `${28 * u}px ${40 * u}px`, boxShadow: '0 20px 60px rgba(0,0,0,.35)', overflow: 'hidden'}}>
        <Img src={staticFile('logo.png')} style={{width: 420 * u, display: 'block'}} />
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(105deg, transparent 40%, rgba(255,255,255,.75) 50%, transparent 60%)',
          transform: `translateX(${sweep * 100}%)`}} />
      </div>
      <div style={{position: 'absolute', top: vertical ? height * 0.47 : height * 0.6, textAlign: 'center', color: 'white', width: '90%'}}>
        <div style={{fontSize: 30 * u, letterSpacing: 12 * u, fontWeight: 700, opacity: sig(0)}}>GROUPE SOIFASOLAÏR</div>
        <div style={{fontSize: 34 * u, marginTop: 18 * u, opacity: sig(1), color: '#FFDCC8'}}>Nous construisons · Nous équipons · Nous alimentons</div>
        <div style={{fontSize: 96 * u, fontWeight: 900, marginTop: 70 * u, color: accent, opacity: ann, transform: `translateY(${(1 - ann) * 40 * u}px)`}}>{annonce}</div>
      </div>
    </AbsoluteFill>
  );
};
