import React, {useEffect, useState} from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  continueRender,
  delayRender,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import analysisSummary from '../../public/analysis/summary.json';

export const C = {
  navy: '#080d18',
  navy2: '#101a2c',
  paper: '#f5f1e7',
  ink: '#171b24',
  mint: '#78f6c2',
  blue: '#6c8cff',
  coral: '#ff715b',
  yellow: '#ffd166',
  purple: '#aa8cff',
  muted: '#98a4b8',
};

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const mix = (frame: number, input: number[], output: number[]) =>
  interpolate(frame, input, output, clamp);
export const ease = (frame: number, start: number, end: number) =>
  interpolate(frame, [start, end], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
export const out = (frame: number, start: number, duration = 16) =>
  spring({frame: Math.max(0, frame - start), fps: 24, config: {damping: 18, stiffness: 145, mass: 0.75}, durationInFrames: duration});

export const useFontsReady = () => {
  const [handle] = useState(() => delayRender('Loading local CJK fonts'));
  useEffect(() => {
    document.fonts.ready.then(() => continueRender(handle)).catch(() => continueRender(handle));
  }, [handle]);
};

export const Score: React.FC<{name: string; volume?: number}> = ({name, volume = 0.82}) => (
  <Audio src={staticFile(`audio/${name}.wav`)} volume={volume} />
);

export const Grid: React.FC<{color?: string; size?: number; opacity?: number}> = ({
  color = '#6c8cff', size = 56, opacity = 0.11,
}) => (
  <AbsoluteFill style={{
    opacity,
    backgroundImage: `linear-gradient(${color} 1px, transparent 1px),linear-gradient(90deg, ${color} 1px, transparent 1px)`,
    backgroundSize: `${size}px ${size}px`,
  }} />
);

export const Kicker: React.FC<{children: React.ReactNode; color?: string; dark?: boolean}> = ({children, color = C.mint, dark}) => (
  <div className="mono" style={{display: 'flex', alignItems: 'center', gap: 12, fontSize: 16, letterSpacing: 1.8, color: dark ? C.ink : color}}>
    <span style={{width: 9, height: 9, borderRadius: 2, background: color, boxShadow: `0 0 20px ${color}`}} />
    {children}
  </div>
);

export const Chrome: React.FC<{
  repo: string; index: string; accent?: string; dark?: boolean; note?: string;
}> = ({repo, index, accent = C.mint, dark, note}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const fg = dark ? C.ink : '#dfe7f5';
  return <>
    <div style={{position: 'absolute', left: 48, right: 48, top: 30, display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: fg, zIndex: 20}}>
      <div className="mono" style={{fontSize: 14, letterSpacing: 0.8, opacity: 0.8}}>SIX REPOS / ONE PIPELINE</div>
      <div className="mono" style={{fontSize: 14, padding: '7px 12px', border: `1px solid ${accent}`, borderRadius: 99, color: dark ? C.ink : accent}}>{index} · {repo}</div>
    </div>
    <div style={{position: 'absolute', left: 48, right: 48, bottom: 25, zIndex: 20}}>
      <div style={{display: 'flex', justifyContent: 'space-between', color: fg, opacity: 0.64, fontSize: 12, marginBottom: 9}} className="mono">
        <span>{note || 'LOCAL RENDER · NO PAID GENERATION API'}</span>
        <span>{String(Math.floor(frame / 24)).padStart(2, '0')}s / {Math.round(durationInFrames / 24)}s</span>
      </div>
      <div style={{height: 3, background: dark ? '#171b2422' : '#ffffff18', overflow: 'hidden', borderRadius: 3}}>
        <div style={{width: `${(frame / Math.max(1, durationInFrames - 1)) * 100}%`, height: '100%', background: accent}} />
      </div>
    </div>
  </>;
};

export const Pill: React.FC<{children: React.ReactNode; color: string; filled?: boolean}> = ({children, color, filled}) => (
  <span className="mono" style={{display: 'inline-flex', alignItems: 'center', border: `1px solid ${color}`, background: filled ? color : `${color}18`, color: filled ? C.ink : color, padding: '8px 14px', borderRadius: 99, fontSize: 14}}>{children}</span>
);

export type AnalysisShot = {
  id: string;
  start: number;
  end: number;
  label: string;
  confidence: number;
  thumbnail: string;
  description: string;
};
export type AnalysisSummary = {
  duration: number;
  shotCount: number;
  fps: number;
  width: number;
  height: number;
  vlm: string;
  review: string;
  storyboard: string;
  shots: AnalysisShot[];
};

// Imported at bundle time: rendering fails if the reviewed export is absent or stale,
// rather than silently substituting plausible-looking demo values.
export const useAnalysis = (): AnalysisSummary => analysisSummary as AnalysisSummary;

export const Wipe: React.FC<{at: number; color: string}> = ({at, color}) => {
  const frame = useCurrentFrame();
  const local = frame - at;
  if (local < 0 || local > 14) return null;
  const x = interpolate(local, [0, 6, 14], [-1280, 0, 1280], clamp);
  return <AbsoluteFill style={{transform: `translateX(${x}px) skewX(-8deg)`, background: color, zIndex: 100}} />;
};
