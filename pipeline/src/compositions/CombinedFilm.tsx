import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {AnalysisSummary, C, Chrome, Grid, Kicker, Pill, Score, ease, mix, out, useAnalysis, useFontsReady} from '../components/Common';

const Brief: React.FC = () => {
  const f = useCurrentFrame();
  const prompt = '把 6 个仓库分别做成视频，再合起来。';
  const typed = prompt.slice(0, Math.floor(mix(f, [2, 42], [0, prompt.length])));
  const repos = [
    ['craft', C.blue], ['rea-video', C.purple], ['remotion', C.mint],
    ['hyperframes', C.coral], ['pixelle', C.yellow], ['stickman', '#ed936f'],
  ];
  return <AbsoluteFill style={{background: C.navy, overflow: 'hidden'}}><Grid size={54} />
    <div style={{position: 'absolute', left: 60, top: 98, width: 1160}}><Kicker>FROM ONE PROMPT TO A REPRODUCIBLE FILM</Kicker>
      <div style={{fontSize: 67, lineHeight: 1.13, fontWeight: 900, letterSpacing: -3, marginTop: 22, opacity: out(f, 0, 14)}}>一句提示词，如何成为<br /><span style={{color: C.mint}}>一支可复刻的视频？</span></div>
      <div style={{marginTop: 28, width: 940, minHeight: 78, borderRadius: 16, border: '1px solid #ffffff28', background: '#111c30', padding: '20px 24px', fontSize: 25, color: '#dce5f5', boxShadow: '0 18px 50px #0005'}}><span className="mono" style={{fontSize: 13, color: C.mint, marginRight: 18}}>YOUR BRIEF /</span>{typed}<span style={{color: C.mint}}>▋</span></div>
    </div>
    <div style={{position: 'absolute', left: 60, right: 60, bottom: 92, display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: 12}}>
      {repos.map(([name, color], i) => {const p = out(f, 34 + i * 4, 13); return <div key={name} className="mono" style={{height: 88, borderRadius: 14, border: `1px solid ${color}88`, background: `${color}12`, display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: 16, opacity: p, transform: `translateY(${(1 - p) * 24}px)`}}><span style={{fontSize: 11, color}}>0{i + 1}</span><span style={{fontSize: 16, fontWeight: 700, marginTop: 6}}>{name}</span></div>;})}
    </div>
  </AbsoluteFill>;
};

type StageProps = {
  index: string; repo: string; verb: string; title: string; desc: string; handoff: string;
  accent: string; file: string; startFrom?: number; note: string; excerpt: string;
};
const Stage: React.FC<StageProps> = (p) => {
  const f = useCurrentFrame();
  const enter = out(f, 0, 15);
  return <AbsoluteFill style={{background: '#080d18', overflow: 'hidden'}}>
    <Grid color={p.accent} opacity={0.065} size={48} />
    <div style={{position: 'absolute', left: 40, top: 92, width: 860, height: 515, opacity: enter, transform: `translateX(${(1 - enter) * -36}px)`}}>
      <div style={{height: 30, borderRadius: '14px 14px 0 0', background: '#182237', border: '1px solid #ffffff1e', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 14px'}} className="mono"><span style={{fontSize: 11, color: '#a5b2c8'}}>ACTUAL OUTPUT / {p.file}</span><span style={{fontSize: 11, color: p.accent}}>EXCERPT · {p.excerpt}</span></div>
      <div style={{height: 484, border: `1px solid ${p.accent}55`, borderTop: 'none', borderRadius: '0 0 14px 14px', overflow: 'hidden', background: '#000'}}>
        <OffthreadVideo muted startFrom={p.startFrom || 0} src={staticFile(`clips/${p.file}`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </div>
    </div>
    <div style={{position: 'absolute', left: 930, right: 38, top: 94, height: 512, opacity: out(f, 5, 16)}}>
      <div className="mono" style={{fontSize: 74, lineHeight: 1, color: p.accent, letterSpacing: -5}}>{p.index}</div>
      <div className="mono" style={{fontSize: 13, letterSpacing: 1.3, color: '#a9b6cb', marginTop: 18}}>{p.verb}</div>
      <div style={{fontSize: 34, lineHeight: 1.2, fontWeight: 900, letterSpacing: -1, marginTop: 12, whiteSpace: 'nowrap'}}>{p.title}</div>
      <div style={{fontSize: 19, lineHeight: 1.65, color: '#b5c2d7', marginTop: 18}}>{p.desc}</div>
      <div style={{marginTop: 24, borderTop: '1px solid #ffffff1c', paddingTop: 20}}><div className="mono" style={{fontSize: 11, color: p.accent, marginBottom: 10}}>HANDOFF ↓</div><div style={{fontSize: 17, lineHeight: 1.5, fontWeight: 700}}>{p.handoff}</div></div>
    </div>
    <div style={{position: 'absolute', left: 40, right: 38, bottom: 69, height: 34, display: 'flex', alignItems: 'center', gap: 14}}><Pill color={p.accent} filled>{p.repo}</Pill><span className="mono" style={{fontSize: 13, color: '#9daac0'}}>{p.note}</span></div>
    <Chrome repo="combined" index="07" accent={p.accent} note="REAL OUTPUT CLIPS · CONTINUOUS MASTER SCORE · ASSEMBLED IN REMOTION" />
  </AbsoluteFill>;
};

const Assembly: React.FC = () => {
  const f = useCurrentFrame();
  const cards = [
    ['craft', 'CRAFT', C.blue], ['rea', 'REA-VIDEO', C.purple], ['remotion', 'REMOTION', C.mint],
    ['hyperframes', 'HYPERFRAMES', C.coral], ['pixelle', 'PIXELLE', C.yellow], ['stickman', 'STICKMAN B10', '#ed936f'],
  ];
  return <AbsoluteFill style={{background: C.paper, color: C.ink, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 54, top: 90}}><Kicker color={C.coral} dark>MASTER ASSEMBLY · REMOTION</Kicker><div style={{fontSize: 50, fontWeight: 900, letterSpacing: -2, marginTop: 12}}>六段能力，进入<span style={{color: '#d94f3d'}}>同一条时间线。</span></div></div>
    <div style={{position: 'absolute', left: 54, top: 208, width: 850, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16}}>
      {cards.map(([img, name, color], i) => {const p = out(f, i * 4, 15); return <div key={name} style={{height: 172, background: '#fff', borderRadius: 15, overflow: 'hidden', border: '1px solid #171b2420', boxShadow: '0 12px 28px #171b2412', opacity: p, transform: `translateY(${(1 - p) * 25}px)`}}><div style={{height: 125, overflow: 'hidden', position: 'relative'}}><Img src={staticFile(`covers/${img}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /><span style={{position: 'absolute', left: 9, top: 9, width: 12, height: 12, borderRadius: 4, background: color}} /></div><div className="mono" style={{padding: '12px 14px', fontSize: 13, fontWeight: 700}}>{name}.MP4 ✓</div></div>;})}
    </div>
    <div style={{position: 'absolute', right: 48, top: 205, width: 290, height: 364, borderRadius: 22, background: C.navy, color: '#fff', padding: 24}}>
      <div className="mono" style={{fontSize: 12, color: C.mint}}>OUTPUT MANIFEST</div>
      <div className="mono" style={{fontSize: 58, color: C.mint, marginTop: 20, letterSpacing: -3}}>6 + 1</div>
      <div style={{fontSize: 24, fontWeight: 900}}>独立演示 + 融合成片</div>
      <div style={{marginTop: 24, display: 'flex', flexDirection: 'column', gap: 13}} className="mono">{['1280 × 720', '24 FPS · H.264', 'AAC · ORIGINAL SCORE', 'SHA256 VERIFIED'].map(x => <div key={x} style={{fontSize: 13, color: '#b9c6da'}}>✓ {x}</div>)}</div>
    </div>
    <div style={{position: 'absolute', left: 54, right: 48, bottom: 75, height: 20, background: '#dfe1df', borderRadius: 6, overflow: 'hidden', display: 'flex'}}>{cards.map(([, , color], i) => <div key={i} style={{width: `${ease(f, 15 + i * 5, 30 + i * 5) * 16.666}%`, background: color}} />)}</div>
    <Chrome repo="combined" index="07" accent={C.coral} dark note="DATA + VIDEO + AUDIO + REPORTS · ONE REPRODUCIBLE DELIVERY" />
  </AbsoluteFill>;
};

const Finale: React.FC<{data: AnalysisSummary}> = ({data}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: C.navy, overflow: 'hidden'}}><Grid color={C.mint} opacity={0.1} />
    <div style={{position: 'absolute', left: 60, top: 108}}><Kicker>UNDERSTAND · SPECIALIZE · ASSEMBLE · REPRODUCE</Kicker>
      <div style={{fontSize: 76, lineHeight: 1.15, fontWeight: 900, letterSpacing: -4, marginTop: 24}}>看懂。分工。<br /><span style={{color: C.mint}}>合成。复刻。</span></div>
      <div style={{fontSize: 23, color: '#b7c4d9', marginTop: 24, lineHeight: 1.6}}>不是六个孤立的仓库，<br />而是一条有输入、有证据、有交接的视频生产链。</div>
    </div>
    <div style={{position: 'absolute', right: 60, top: 125, width: 390, borderRadius: 22, background: '#111d31', border: '1px solid #ffffff22', padding: 28}}>
      {[['07', 'DELIVERED FILMS'], [`${data.shotCount}`, 'REVIEWED SHOTS'], ['VIDEO.md', 'OPEN HANDOFF'], ['0', 'PAID AI CALLS']].map(([v, k], i) => <div key={k} style={{padding: '15px 0', borderBottom: i < 3 ? '1px solid #ffffff15' : 'none', opacity: out(f, i * 5, 14)}}><div className="mono" style={{fontSize: i === 2 ? 24 : 34, color: [C.mint, C.purple, C.yellow, C.coral][i]}}>{v}</div><div className="mono" style={{fontSize: 11, color: '#9dabc0', marginTop: 5}}>{k}</div></div>)}
    </div>
    <div style={{position: 'absolute', left: 60, bottom: 83, display: 'flex', gap: 12, alignItems: 'center'}}><Pill color={C.mint}>2026-12-12</Pill><span className="mono" style={{fontSize: 13, color: '#8f9db4'}}>arena/bf2680d3-xw52xg</span></div>
    <Chrome repo="6 repositories" index="FIN" accent={C.mint} note="CAPTIONED LOCAL FILMS · ORIGINAL SYNTHESIZED SCORE · NO UPSTREAM SOURCE IN DRIVE" />
  </AbsoluteFill>;
};

export const CombinedFilm: React.FC = () => {
  useFontsReady();
  const data = useAnalysis();
  return <AbsoluteFill>
    <Score name="combined" volume={0.84} />
    <Sequence durationInFrames={96}><Brief /></Sequence>
    <Sequence from={96} durationInFrames={120}><Stage index="01" repo="remotion" verb="GENERATE THE REFERENCE" title="先把创意写成参考片" desc="React 组件生成三组强切镜头，给后续拆解提供已知、清晰的代码视频样本。" handoff="reference.mp4 → rea-video" accent={C.mint} file="remotion.mp4" excerpt="00.0–05.0s / 08s" note="REMOTION 4.0.549 · REACT + TYPESCRIPT" /></Sequence>
    <Sequence from={216} durationInFrames={144}><Stage index="02" repo="rea-video" verb="DECONSTRUCT & VERIFY" title="把参考片拆成证据" desc="离线工具检测切点与帧率，再由 Agent 看图复核；结果不是一段散文，而是结构化交接文件。" handoff="summary.json → 下游 · VIDEO.md → 人工交接" accent={C.purple} file="rea.mp4" startFrom={48} excerpt="02.0–08.0s / 10s" note="REAL ANALYSIS · VLM NOT CONFIGURED · VISUAL REVIEWED" /></Sequence>
    <Sequence from={360} durationInFrames={120}><Stage index="03" repo="craft-anything" verb="STUDY & CLEAN-ROOM" title="配套制作台也能复刻" desc="当视频项目还需要网页工具或控制台时，用 Study → Build → Check → Ready 保留证据并校验。" handoff="clean-room app + evidence → production desk" accent={C.blue} file="craft.mp4" startFrom={60} excerpt="02.5–07.5s / 10s" note="CAPABILITY RECREATION · OFFICIAL UI · NOT A GUI CAPTURE" /></Sequence>
    <Sequence from={480} durationInFrames={144}><Stage index="04" repo="stickman-video-director" verb="DIRECT THE STORY" title="动作也能讲清因果" desc="无旁白的 16 秒片用动作与饭菜温度推进；这里节选放下手机、端起饭碗与结尾落点。" handoff="9.5–15.5s payoff excerpt · full 16s film → delivery" accent="#ed936f" file="stickman.mp4" startFrom={228} excerpt="09.5–15.5s / 16s" note="B10 ZH PAYOFF EXCERPT · CLIP MUTED · MASTER SCORE" /></Sequence>
    <Sequence from={624} durationInFrames={144}><Stage index="05" repo="Pixelle-Video" verb="ORCHESTRATE THE SCENES" title="模板分镜自动成片" desc="固定中文文案、本地视觉与 HTML 模板，经 HTMLFrameGenerator 逐镜截图，再由 VideoService 合成。" handoff="4 scene segments + BGM → assembled short" accent={C.yellow} file="pixelle.mp4" excerpt="00.0–06.0s / 10s" note="REAL HTMLFRAMEGENERATOR + VIDEOSERVICE · OFFLINE" /></Sequence>
    <Sequence from={768} durationInFrames={144}><Stage index="06" repo="HyperFrames" verb="POLISH IN HTML" title="HTML 也能精确动效" desc="HTML、CSS 与本地 GSAP 组成可寻址时间线；每一条视觉层都能独立检查、修改并确定性渲染。" handoff="editable HTML scene → final MP4" accent={C.coral} file="hyperframes.mp4" startFrom={12} excerpt="00.5–06.5s / 10s" note="REAL HYPERFRAMES CLI 0.10.36 · LOCAL GSAP + CJK FONT" /></Sequence>
    <Sequence from={912} durationInFrames={144}><Assembly /></Sequence>
    <Sequence from={1056} durationInFrames={96}><Finale data={data} /></Sequence>
  </AbsoluteFill>;
};

export const CombinedCover: React.FC = () => {
  useFontsReady();
  const chips = [['CRAFT', C.blue], ['REA', C.purple], ['REMOTION', C.mint], ['HYPERFRAMES', C.coral], ['PIXELLE', C.yellow], ['STICKMAN', '#ed936f']];
  return <AbsoluteFill style={{background: C.navy, overflow: 'hidden'}}><Grid size={52} />
    <div style={{position: 'absolute', left: 64, top: 62}}><Kicker>6 OPEN REPOSITORIES · 1 REPRODUCIBLE PIPELINE</Kicker></div>
    <div style={{position: 'absolute', left: 64, top: 142, fontSize: 82, lineHeight: 1.08, fontWeight: 900, letterSpacing: -4}}>六仓库协作出片<br /><span style={{color: C.mint}}>从提示词到成片。</span></div>
    <div style={{position: 'absolute', left: 66, top: 365, fontSize: 26, color: '#b7c4d8'}}>逆向拆解 · 净室复刻 · 火柴人导演 · 自动流水线 · HTML / React 双引擎</div>
    <div style={{position: 'absolute', left: 64, right: 64, top: 455, display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: 12}}>{chips.map(([name, color], i) => <div key={name} style={{height: 112, borderRadius: 17, border: `1px solid ${color}`, background: `${color}16`, padding: 18}}><div className="mono" style={{color, fontSize: 13}}>0{i + 1}</div><div className="mono" style={{fontSize: 16, fontWeight: 700, marginTop: 24}}>{name}</div></div>)}</div>
    <div style={{position: 'absolute', left: 64, bottom: 48, display: 'flex', gap: 14, alignItems: 'center'}}><Pill color={C.mint} filled>7 FILMS</Pill><Pill color={C.blue}>48s MASTER</Pill><span className="mono" style={{fontSize: 13, color: '#8f9db4', marginLeft: 10}}>2026-12-12 · arena/bf2680d3-xw52xg</span></div>
  </AbsoluteFill>;
};
