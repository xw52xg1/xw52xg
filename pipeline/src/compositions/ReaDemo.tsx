import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {AnalysisSummary, C, Chrome, Grid, Kicker, Pill, Score, ease, mix, out, useAnalysis, useFontsReady} from '../components/Common';

const labelText = (label: string) => label.includes('code') ? 'CODE / TEMPLATE' : label.replaceAll('_', ' ').toUpperCase();

const Timeline: React.FC<{data: AnalysisSummary; active?: number}> = ({data, active = -1}) => <div style={{display: 'flex', gap: 5, height: 36, width: '100%'}}>
  {data.shots.map((s, i) => <div key={s.id} style={{flex: Math.max(0.4, s.end - s.start), borderRadius: 7, background: i === active ? C.purple : '#ffffff16', border: `1px solid ${i === active ? C.purple : '#ffffff24'}`, position: 'relative', overflow: 'hidden'}}>
    <span className="mono" style={{position: 'absolute', left: 9, top: 9, fontSize: 11, color: i === active ? C.ink : '#a7b3c8'}}>{s.id} · {s.start.toFixed(2)}s</span>
  </div>)}
</div>;

const Scan: React.FC<{data: AnalysisSummary}> = ({data}) => {
  const f = useCurrentFrame();
  const scan = mix(f, [0, 46], [0, 100]);
  return <AbsoluteFill style={{background: '#0b0d19', overflow: 'hidden'}}>
    <Grid color={C.purple} opacity={0.1} />
    <div style={{position: 'absolute', left: 56, top: 100, width: 610}}>
      <Kicker color={C.purple}>REA-VIDEO · REVERSE ENGINEER ANY VIDEO</Kicker>
      <div style={{fontSize: 54, lineHeight: 1.16, fontWeight: 900, letterSpacing: -2, marginTop: 18}}>看见一条视频，<br /><span style={{color: C.purple}}>如何被做出来。</span></div>
      <div style={{marginTop: 26, width: 560, height: 315, borderRadius: 18, overflow: 'hidden', border: `1px solid ${C.purple}66`, position: 'relative', boxShadow: `0 25px 80px ${C.purple}18`}}>
        <OffthreadVideo muted src={staticFile('clips/remotion.mp4')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: `${scan}%`, height: 2, background: C.purple, boxShadow: `0 0 22px 5px ${C.purple}`}} />
        <div className="mono" style={{position: 'absolute', right: 12, top: 12, background: '#090d18cc', padding: '6px 10px', borderRadius: 6, fontSize: 11, color: C.purple}}>ANALYZING ORIGINAL MP4</div>
      </div>
    </div>
    <div style={{position: 'absolute', right: 54, top: 120, width: 490, height: 480, background: '#12182a', border: '1px solid #ffffff20', borderRadius: 24, padding: 28}}>
      <div className="mono" style={{fontSize: 14, color: C.muted}}>FORENSIC PASS / 01</div>
      <div style={{fontSize: 31, fontWeight: 900, marginTop: 12}}>逐镜头采集证据</div>
      <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginTop: 26}}>
        {[[String(data.duration.toFixed(1)) + 's', 'DURATION'], [String(data.shotCount), 'DETECTED SHOTS'], [`${data.fps}`, 'FRAME CADENCE'], [`${data.width}×${data.height}`, 'RASTER']].map(([v, k], i) => <div key={k} style={{background: '#0b1020', borderRadius: 14, padding: 18, border: `1px solid ${i === 1 ? C.purple : '#ffffff14'}`, opacity: out(f, 5 + i * 5, 14)}}><div className="mono" style={{fontSize: 30, color: i === 1 ? C.purple : '#fff'}}>{v}</div><div className="mono" style={{fontSize: 11, color: C.muted, marginTop: 8}}>{k}</div></div>)}
      </div>
      <div style={{marginTop: 20, display: 'flex', flexDirection: 'column', gap: 10}}>
        {['镜头切点与转场', '帧率 / 平面运动 / 噪声证据', '字幕、音频与复刻路线'].map((t, i) => <div key={t} style={{display: 'flex', gap: 12, alignItems: 'center', fontSize: 17, color: '#c8d1e2', opacity: out(f, 18 + i * 6, 12)}}><span style={{color: C.mint}}>✓</span>{t}</div>)}
      </div>
    </div>
  </AbsoluteFill>;
};

const Shots: React.FC<{data: AnalysisSummary}> = ({data}) => {
  const f = useCurrentFrame();
  const active = Math.min(data.shots.length - 1, Math.floor(f / 48));
  const shot = data.shots[active];
  const local = f % 48;
  return <AbsoluteFill style={{background: '#0b0d19', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 54, top: 92, right: 54, display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}><Kicker color={C.purple}>SHOT-BY-SHOT EVIDENCE</Kicker><span className="mono" style={{fontSize: 14, color: '#a8b3c9'}}>VLM: {data.vlm} · AGENT VISUAL REVIEW ✓</span></div>
    <div style={{position: 'absolute', left: 54, top: 154, width: 690, height: 388, borderRadius: 20, overflow: 'hidden', border: `1px solid ${C.purple}66`, background: '#111'}}>
      <OffthreadVideo muted startFrom={Math.round(shot.start * data.fps) - active * 48} src={staticFile('clips/remotion.mp4')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      <div style={{position: 'absolute', left: 18, top: 18, background: C.purple, color: C.ink, padding: '8px 13px', borderRadius: 8, fontWeight: 800}} className="mono">{shot.id} / {shot.start.toFixed(2)}–{shot.end.toFixed(2)}s</div>
    </div>
    <div key={shot.id} style={{position: 'absolute', right: 54, top: 154, width: 430, height: 388, borderRadius: 20, background: '#151b2e', border: '1px solid #ffffff20', padding: 26, opacity: out(local, 0, 10)}}>
      <div className="mono" style={{fontSize: 13, color: C.muted}}>PRODUCTION METHOD</div>
      <div style={{fontSize: 32, lineHeight: 1.2, fontWeight: 900, color: C.purple, marginTop: 12}}>{labelText(shot.label)}</div>
      <div style={{display: 'flex', alignItems: 'end', gap: 10, marginTop: 24}}><span className="mono" style={{fontSize: 54}}>{Math.round(shot.confidence * 100)}%</span><span style={{fontSize: 16, color: C.muted, paddingBottom: 10}}>复核置信度</span></div>
      <div style={{height: 6, background: '#ffffff14', borderRadius: 6, marginTop: 10, overflow: 'hidden'}}><div style={{width: `${shot.confidence * ease(local, 2, 18) * 100}%`, height: '100%', background: C.purple}} /></div>
      <div style={{fontSize: 20, fontWeight: 700, marginTop: 24}}>{shot.description}</div>
      <div style={{display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 18}}><Pill color={C.mint}>HARD CUT</Pill><Pill color={C.blue}>24 FPS</Pill><Pill color={C.purple}>REVIEWED</Pill></div>
    </div>
    <div style={{position: 'absolute', left: 54, right: 54, bottom: 84}}><Timeline data={data} active={active} /><div style={{display: 'flex', justifyContent: 'space-between', marginTop: 12, color: '#aab5c9', fontSize: 15}}><span>硬证据优先于“看起来像”；不确定镜头交给 Agent 看图复核</span><span className="mono">shot {active + 1} / {data.shotCount}</span></div></div>
  </AbsoluteFill>;
};

const Outputs: React.FC<{data: AnalysisSummary}> = ({data}) => {
  const f = useCurrentFrame();
  const files = [
    ['VIDEO.md', '分层拆片卡 · 给 Agent 读', C.purple],
    ['video/timeline.md', `${data.shotCount} 个镜头 · 精确起止时间`, C.blue],
    ['summary.json', '结构化摘要 · 本次下游实测', C.mint],
    ['report.html', '中文可视化报告 · 给人读', C.yellow],
  ];
  return <AbsoluteFill style={{background: C.paper, color: C.ink, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 58, top: 104, width: 600}}><Kicker color={C.purple} dark>OPEN VIDEO.md FORMAT</Kicker><div style={{fontSize: 54, lineHeight: 1.15, fontWeight: 900, letterSpacing: -2, marginTop: 18}}>从 MP4，到可执行的<br /><span style={{color: '#7451d8'}}>复刻规格。</span></div><div style={{fontSize: 21, color: '#566075', marginTop: 20}}>本次实测：Pixelle / Remotion 读取 summary.json。<br />VIDEO.md 也可交给其他工具继续制作。</div></div>
    <div style={{position: 'absolute', left: 58, right: 58, top: 360, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14}}>
      {files.map(([name, desc, color], i) => {const p = out(f, 2 + i * 5, 15); return <div key={name} style={{height: 105, background: '#fff', border: '1px solid #171b2418', borderLeft: `6px solid ${color}`, borderRadius: 14, padding: '18px 20px', opacity: p, transform: `translateX(${(1 - p) * 35}px)`, boxShadow: '0 12px 28px #171b240b'}}><div className="mono" style={{fontSize: 20, fontWeight: 700}}>{name}</div><div style={{fontSize: 16, color: '#606a7e', marginTop: 8}}>{desc}</div></div>;})}
    </div>
    <div style={{position: 'absolute', right: 58, top: 102, width: 480, height: 205, background: C.ink, color: C.mint, borderRadius: 18, padding: 22}} className="mono"><div style={{fontSize: 12, color: '#8f9bb0'}}>ACTUAL HANDOFF · THIS RUN</div><div style={{fontSize: 18, lineHeight: 1.8, marginTop: 12, color: '#fff'}}>├─ summary.json → Pixelle / Remotion<br />├─ storyboard → Agent 复核<br />└─ VIDEO.md → 人工 / 下游交接</div></div>
  </AbsoluteFill>;
};

export const ReaDemo: React.FC = () => {
  useFontsReady();
  const data = useAnalysis();
  return <AbsoluteFill>
    <Score name="rea" />
    <Sequence durationInFrames={48}><Scan data={data} /><Chrome repo="rea-video" index="02" accent={C.purple} note="REAL OFFLINE DECOMPOSE + AGENT VISUAL REVIEW · VLM NOT CONFIGURED" /></Sequence>
    <Sequence from={48} durationInFrames={144}><Shots data={data} /><Chrome repo="rea-video" index="02" accent={C.purple} note="REAL OFFLINE DECOMPOSE + AGENT VISUAL REVIEW · VLM NOT CONFIGURED" /></Sequence>
    <Sequence from={192} durationInFrames={48}><Outputs data={data} /><Chrome repo="rea-video" index="02" accent={C.purple} dark note="REAL OFFLINE DECOMPOSE + AGENT VISUAL REVIEW · VLM NOT CONFIGURED" /></Sequence>
  </AbsoluteFill>;
};
