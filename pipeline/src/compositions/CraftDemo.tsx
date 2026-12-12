import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {C, Chrome, Grid, Kicker, Pill, Score, ease, mix, out, useFontsReady} from '../components/Common';

const Screen: React.FC<{crop?: boolean; dim?: boolean}> = ({crop, dim}) => {
  const f = useCurrentFrame();
  return <div style={{width: '100%', height: '100%', overflow: 'hidden', borderRadius: 18, border: '1px solid #ffffff24', background: '#111', position: 'relative', boxShadow: '0 30px 90px #0009'}}>
    <div style={{height: 32, background: '#151922', borderBottom: '1px solid #ffffff16', display: 'flex', alignItems: 'center', gap: 7, paddingLeft: 14, position: 'relative', zIndex: 2}}>
      {[C.coral, C.yellow, C.mint].map(c => <span key={c} style={{width: 8, height: 8, borderRadius: 8, background: c}} />)}
      <span className="mono" style={{fontSize: 11, color: '#8892a5', marginLeft: 12}}>craft-anything · project / example.com</span>
    </div>
    <Img src={staticFile('vendor/craft/project-website.png')} style={{width: '100%', height: 'calc(100% - 32px)', objectFit: 'cover', objectPosition: crop ? '68% 48%' : '50% 50%', transform: `scale(${mix(f, [0, 120], [1.02, 1.09])}) translateX(${crop ? -3 : 0}%)`, filter: dim ? 'brightness(.48) saturate(.7)' : 'none'}} />
  </div>;
};

const steps = [
  {en: 'STUDY', zh: '看懂目标', text: '记录可见布局、文本、颜色与交互证据', meta: 'EVIDENCE FIRST', color: C.blue},
  {en: 'BUILD', zh: '净室构建', text: '让编码 Agent 按目标栈建立新项目', meta: 'AGENT + APPROVALS', color: C.mint},
  {en: 'CHECK', zh: '对比校验', text: '在桌面、平板、手机三种宽度逐项比较', meta: '3 VIEWPORTS', color: C.yellow},
  {en: 'READY', zh: '预览迭代', text: '保留差异、开放问题与每一次修正记录', meta: 'TRACEABLE RESULT', color: C.coral},
];

const Hero: React.FC = () => {
  const f = useCurrentFrame();
  const p = out(f, 2, 18);
  return <AbsoluteFill style={{background: C.navy, overflow: 'hidden'}}>
    <Grid size={52} />
    <div style={{position: 'absolute', left: 58, top: 118, width: 500, opacity: p, transform: `translateY(${(1 - p) * 30}px)`}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16}}><Img src={staticFile('vendor/craft/icon.png')} style={{width: 58, height: 58, borderRadius: 13}} /><Kicker color={C.blue}>CRAFT ANYTHING · EARLY ALPHA</Kicker></div>
      <div style={{fontSize: 72, lineHeight: 1.1, fontWeight: 900, letterSpacing: -3, marginTop: 28}}>看清原理，<br /><span style={{color: C.blue}}>再动手复刻。</span></div>
      <div style={{fontSize: 23, color: '#b6c2d7', lineHeight: 1.65, marginTop: 24}}>面向网站、应用与游戏的<br />纯 Rust 净室研究与构建工作台。</div>
      <div style={{display: 'flex', gap: 10, marginTop: 24}}><Pill color={C.blue}>CLI + MCP</Pill><Pill color={C.mint}>CLEAN ROOM</Pill></div>
    </div>
    <div style={{position: 'absolute', width: 650, height: 460, right: -45, top: 142, transform: `perspective(1200px) rotateY(-9deg) translateX(${(1 - out(f, 8, 22)) * 90}px)`, opacity: out(f, 8, 22)}}><Screen /></div>
  </AbsoluteFill>;
};

const Workflow: React.FC = () => {
  const f = useCurrentFrame();
  const active = Math.min(3, Math.floor(f / 30));
  const step = steps[active];
  return <AbsoluteFill style={{background: '#0b101a', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 50, top: 102, width: 440}}>
      <Kicker color={step.color}>STUDY → BUILD → CHECK → READY</Kicker>
      <div style={{fontSize: 36, fontWeight: 900, marginTop: 18, marginBottom: 24, whiteSpace: 'nowrap'}}>不是猜测，是带证据的复刻</div>
      <div style={{display: 'flex', flexDirection: 'column', gap: 10}}>
        {steps.map((s, i) => {
          const on = i === active;
          const done = i < active;
          return <div key={s.en} style={{border: `1px solid ${on ? s.color : '#ffffff18'}`, background: on ? `${s.color}14` : '#ffffff05', borderRadius: 14, padding: '15px 18px', transform: `translateX(${on ? 10 : 0}px)`, opacity: i <= active ? 1 : 0.45}}>
            <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}><div style={{display: 'flex', gap: 13, alignItems: 'center'}}><span className="mono" style={{width: 24, height: 24, borderRadius: 99, display: 'grid', placeItems: 'center', fontSize: 12, background: done || on ? s.color : '#ffffff18', color: C.ink}}>{done ? '✓' : i + 1}</span><span style={{fontSize: 21, fontWeight: 800}}>{s.zh}</span><span className="mono" style={{fontSize: 13, color: s.color}}>{s.en}</span></div><span className="mono" style={{fontSize: 10, color: s.color}}>{s.meta}</span></div>
            {on && <div style={{fontSize: 16, color: '#bcc7d8', marginTop: 10, paddingLeft: 37}}>{s.text}</div>}
          </div>;
        })}
      </div>
    </div>
    <div style={{position: 'absolute', left: 525, right: 42, top: 106, height: 500}}>
      <Screen crop dim />
      <div key={active} style={{position: 'absolute', left: 32, right: 32, bottom: 34, background: '#0b101aeF', border: `1px solid ${step.color}`, borderRadius: 18, padding: 24, opacity: out(f % 30, 0, 10)}}>
        <div className="mono" style={{fontSize: 13, color: step.color}}>{String(active + 1).padStart(2, '0')} / 04 · {step.meta}</div>
        <div style={{fontSize: 29, fontWeight: 900, marginTop: 8}}>{step.zh}</div>
        <div style={{fontSize: 18, color: '#c2ccdc', marginTop: 8}}>{step.text}</div>
      </div>
      <div style={{position: 'absolute', right: 22, top: 50, background: '#0e1d1a', border: `1px solid ${C.mint}`, color: C.mint, borderRadius: 99, padding: '8px 14px', fontSize: 14}} className="mono">◉ CLEAN ROOM · ON</div>
    </div>
  </AbsoluteFill>;
};

const Facts: React.FC = () => {
  const f = useCurrentFrame();
  const facts = [['320', 'CLI / MCP 工具'], ['3', '屏幕宽度校验'], ['100%', '纯 Rust 引擎']];
  return <AbsoluteFill style={{background: C.navy, overflow: 'hidden'}}>
    <Grid opacity={0.08} />
    <div style={{position: 'absolute', left: 58, right: 58, top: 100, display: 'flex', justifyContent: 'space-between', alignItems: 'end'}}>
      <div><Kicker color={C.blue}>SOFTWARE REVERSE ENGINEERING</Kicker><div style={{fontSize: 54, fontWeight: 900, letterSpacing: -2, marginTop: 16}}>复刻软件，也复刻<span style={{color: C.blue}}>可信度。</span></div></div>
      <Pill color={C.mint}>MIT OR APACHE-2.0</Pill>
    </div>
    <div style={{position: 'absolute', left: 58, right: 58, top: 245, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 20}}>
      {facts.map(([big, label], i) => {const p = out(f, i * 6, 16); return <div key={label} style={{height: 235, background: '#111b2c', border: '1px solid #ffffff1c', borderRadius: 22, padding: 28, opacity: p, transform: `translateY(${(1 - p) * 24}px)`}}><div className="mono" style={{fontSize: 72, color: [C.blue, C.mint, C.yellow][i], letterSpacing: -4}}>{big}</div><div style={{fontSize: 24, fontWeight: 800, marginTop: 18}}>{label}</div><div className="mono" style={{fontSize: 12, color: C.muted, marginTop: 12}}>{['DESKTOP + CLI + MCP', 'DESKTOP / TABLET / PHONE', 'OPEN ENGINE · EARLY ALPHA'][i]}</div></div>;})}
    </div>
    <div style={{position: 'absolute', left: 58, bottom: 78, fontSize: 21, color: '#b8c4d7'}}>在协作管线里，它负责配套制作台与工具界面的研究、净室复刻和验证。</div>
  </AbsoluteFill>;
};

export const CraftDemo: React.FC = () => {
  useFontsReady();
  return <AbsoluteFill>
    <Score name="craft" />
    <Sequence durationInFrames={60}><Hero /></Sequence>
    <Sequence from={60} durationInFrames={120}><Workflow /></Sequence>
    <Sequence from={180} durationInFrames={60}><Facts /></Sequence>
    <Chrome repo="craft-anything" index="01" accent={C.blue} note="CAPABILITY RECREATION · OFFICIAL SCREENSHOT · NOT A GUI CAPTURE · NOT A VIDEO ENGINE" />
  </AbsoluteFill>;
};
