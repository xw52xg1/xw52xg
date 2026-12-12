import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {C, Chrome, Grid, Kicker, Pill, Score, ease, mix, out, useFontsReady} from '../components/Common';

const ShotOne: React.FC = () => {
  const f = useCurrentFrame();
  const title = out(f, 3, 18);
  const orbit = f * 1.1;
  return <AbsoluteFill style={{background: C.navy, overflow: 'hidden'}}>
    <Grid />
    <div style={{position: 'absolute', width: 620, height: 620, right: -80, top: 35, borderRadius: '50%', background: `radial-gradient(circle, ${C.blue}28, transparent 66%)`}} />
    <div style={{position: 'absolute', left: 64, top: 128, width: 650, transform: `translateY(${(1 - title) * 36}px)`, opacity: title}}>
      <Kicker>REMOTION · REACT TO VIDEO</Kicker>
      <div style={{fontSize: 90, lineHeight: 1.08, fontWeight: 900, letterSpacing: -4, marginTop: 28}}>
        把创意，写成<br /><span style={{color: C.mint}}>每一帧。</span>
      </div>
      <div style={{marginTop: 26, fontSize: 24, color: '#b4c1d8', lineHeight: 1.55}}>不是时间线上的猜测，<br />而是可以运行、审查和复刻的代码。</div>
      <div style={{display: 'flex', gap: 10, marginTop: 28}}><Pill color={C.mint}>useCurrentFrame()</Pill><Pill color={C.blue}>spring()</Pill></div>
    </div>
    <div style={{position: 'absolute', right: 75, top: 142, width: 430, height: 430}}>
      {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', inset: 36 + i * 48, border: `2px solid ${[C.blue, C.mint, C.coral][i]}88`, borderRadius: '50%', transform: `rotate(${orbit * (i % 2 ? -1 : 1) + i * 40}deg) scaleY(${0.58 + i * 0.13})`}}>
        <div style={{position: 'absolute', width: 18, height: 18, borderRadius: '50%', background: [C.blue, C.mint, C.coral][i], top: -9, left: '50%', boxShadow: `0 0 24px ${[C.blue, C.mint, C.coral][i]}`}} />
      </div>)}
      <div style={{position: 'absolute', inset: 137, borderRadius: 32, background: '#101c31', border: `1px solid ${C.mint}66`, display: 'grid', placeItems: 'center', boxShadow: '0 25px 90px #0008'}}>
        <div style={{textAlign: 'center'}}><div className="mono" style={{fontSize: 13, color: C.muted}}>CURRENT FRAME</div><div className="mono" style={{fontSize: 56, color: C.mint, marginTop: 6}}>{String(f).padStart(3, '0')}</div></div>
      </div>
    </div>
  </AbsoluteFill>;
};

const ShotTwo: React.FC = () => {
  const f = useCurrentFrame();
  const bars = [0.82, 0.62, 0.92, 0.46];
  const colors = [C.yellow, C.mint, C.coral, '#3455db'];
  return <AbsoluteFill style={{background: '#3455db', color: 'white', overflow: 'hidden'}}>
    <Grid color="#ffffff" opacity={0.12} size={48} />
    <div style={{position: 'absolute', left: 58, right: 58, top: 94, display: 'flex', justifyContent: 'space-between', alignItems: 'end'}}>
      <div><Kicker color={C.yellow}>COMPONENT → TIMELINE</Kicker><div style={{fontSize: 54, fontWeight: 900, letterSpacing: -2, marginTop: 14}}>所有素材，共享一条时间线</div></div>
      <div className="mono" style={{fontSize: 18, color: C.yellow}}>t = {(f / 24).toFixed(2)}s</div>
    </div>
    <div style={{position: 'absolute', left: 58, top: 235, width: 510, height: 350, borderRadius: 24, background: '#0b1428', border: '1px solid #ffffff2c', padding: 28, boxShadow: '0 30px 70px #07133c55'}}>
      <div style={{display: 'flex', gap: 8, marginBottom: 24}}>{[C.coral, C.yellow, C.mint].map(c => <span key={c} style={{width: 11, height: 11, borderRadius: 9, background: c}} />)}</div>
      {[
        ['01', 'export const Film = () => {', '#b9c8ff'],
        ['02', '  const f = useCurrentFrame();', C.mint],
        ['03', '  const s = spring({frame: f, fps});', C.yellow],
        ['04', '  return <Scene scale={s} />;', '#ffffff'],
        ['05', '};', '#b9c8ff'],
      ].map(([n, text, color], i) => <div key={n} className="mono" style={{display: 'flex', gap: 20, fontSize: 17, lineHeight: 2.25, opacity: out(f, i * 3, 12), color}}><span style={{color: '#607097'}}>{n}</span><span>{text}</span></div>)}
    </div>
    <div style={{position: 'absolute', left: 600, right: 58, top: 235, height: 350, borderRadius: 24, background: '#f5f1e7', color: C.ink, padding: 28}}>
      <div className="mono" style={{fontSize: 14, color: '#526079', marginBottom: 24}}>COMPOSITION / 1280×720 / 24 FPS</div>
      {['TITLE', 'GRAPHICS', 'VIDEO', 'AUDIO'].map((name, i) => {
        const width = ease(f, 4 + i * 4, 23 + i * 4) * bars[i];
        return <div key={name} style={{marginBottom: 22}}>
          <div className="mono" style={{display: 'flex', justifyContent: 'space-between', fontSize: 13, marginBottom: 8}}><span>{name}</span><span>{Math.round(width * 100)}%</span></div>
          <div style={{height: 28, background: '#dce1e8', borderRadius: 7, overflow: 'hidden'}}><div style={{width: `${width * 100}%`, height: '100%', background: colors[i], borderRadius: 7}} /></div>
        </div>;
      })}
      <div style={{position: 'absolute', top: 65, bottom: 26, left: 32 + mix(f, [0, 62], [0, 510]), width: 2, background: '#3455db'}} />
    </div>
    <div style={{position: 'absolute', bottom: 74, left: 58, fontSize: 22, fontWeight: 500}}>组件、数据、画面与音频，都能精确到帧。</div>
  </AbsoluteFill>;
};

const ShotThree: React.FC = () => {
  const f = useCurrentFrame();
  const items = [C.blue, C.coral, C.mint, C.yellow, C.purple, '#3455db'];
  return <AbsoluteFill style={{background: C.paper, color: C.ink, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 58, top: 94}}><Kicker color={C.coral} dark>DESIGN ONCE · RENDER MANY</Kicker></div>
    <div style={{position: 'absolute', left: 58, top: 150, display: 'flex', alignItems: 'baseline', gap: 24}}>
      <span className="mono" style={{fontSize: 84, fontWeight: 700, letterSpacing: -5}}>1 × COMPONENT</span><span style={{fontSize: 70, color: C.coral}}>→</span><span className="mono" style={{fontSize: 84, color: '#3455db', fontWeight: 700, letterSpacing: -5}}>∞ VIDEOS</span>
    </div>
    <div style={{position: 'absolute', left: 58, right: 58, top: 290, display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: 16}}>
      {items.map((color, i) => {
        const p = out(f, 2 + i * 3, 15);
        return <div key={color} style={{height: 195, borderRadius: 18, background: '#fff', border: '1px solid #171b2418', overflow: 'hidden', opacity: p, transform: `translateY(${(1 - p) * 30}px)`, boxShadow: '0 14px 35px #171b2410'}}>
          <div style={{height: 135, background: C.navy, position: 'relative', overflow: 'hidden'}}>
            <div style={{position: 'absolute', width: 78, height: 78, borderRadius: i % 2 ? 18 : 99, background: color, left: 44 + Math.sin((f + i * 7) / 12) * 12, top: 30, transform: `rotate(${f * 2 + i * 20}deg)`}} />
            <span className="mono" style={{position: 'absolute', left: 12, bottom: 9, color: '#fff', fontSize: 12}}>VAR_{String(i + 1).padStart(2, '0')}</span>
          </div>
          <div className="mono" style={{padding: '14px 12px', fontSize: 13}}>episode_{i + 1}.mp4</div>
        </div>;
      })}
    </div>
    <div style={{position: 'absolute', left: 58, bottom: 82, display: 'flex', alignItems: 'center', gap: 24}}><div style={{fontSize: 28, fontWeight: 800}}>一次设计，批量生成。</div><Pill color={C.coral}>remotion@4.0.549</Pill></div>
  </AbsoluteFill>;
};

export const RemotionDemo: React.FC = () => {
  useFontsReady();
  return <AbsoluteFill>
    <Score name="remotion" />
    <Sequence durationInFrames={64}><ShotOne /><Chrome repo="remotion" index="03" accent={C.mint} /></Sequence>
    <Sequence from={64} durationInFrames={68}><ShotTwo /><Chrome repo="remotion" index="03" accent={C.yellow} /></Sequence>
    <Sequence from={132} durationInFrames={60}><ShotThree /><Chrome repo="remotion" index="03" accent={C.coral} dark /></Sequence>
  </AbsoluteFill>;
};
