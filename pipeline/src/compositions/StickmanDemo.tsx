import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {C, Chrome, Pill, Score, ease, out, useFontsReady} from '../components/Common';

const Paper: React.FC = () => <AbsoluteFill style={{background: '#f6f0e3', backgroundImage: 'radial-gradient(#3b312614 .8px, transparent .8px)', backgroundSize: '9px 9px'}} />;

const Figure: React.FC<{pose: 'confused' | 'idea' | 'point'; x?: number; y?: number; scale?: number}> = ({pose, x = 100, y = 210, scale = 1}) => {
  const f = useCurrentFrame();
  const bob = Math.sin(f / 8) * 2;
  const armLeft = pose === 'confused' ? 'M135 165 C105 174 86 144 74 125 M74 125 L57 119 M74 125 L76 106' : pose === 'idea' ? 'M135 168 C111 185 99 204 91 226' : 'M135 166 C112 175 105 202 102 228';
  const armRight = pose === 'confused' ? 'M180 165 C211 174 229 145 239 125 M239 125 L254 115 M239 125 L240 106' : pose === 'idea' ? 'M180 165 C209 148 220 121 229 93 M229 93 L221 78 M229 93 L244 81' : 'M180 166 C221 158 251 142 282 120 M282 120 L297 119';
  const mouth = pose === 'confused' ? 'M141 101 Q151 92 161 101 Q171 110 181 99' : 'M142 98 Q161 119 181 96';
  const paths = ['M158 140 C154 176 153 213 159 249', 'M159 249 L123 326 L105 350', 'M159 249 L198 322 L220 344', armLeft, armRight];
  return <div style={{position: 'absolute', left: x, top: y + bob, width: 330 * scale, height: 380 * scale}}>
    <svg viewBox="0 0 330 380" width={330 * scale} height={330 * scale * 1.15} style={{overflow: 'visible'}}>
      <g fill="none" stroke="#26231f" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="160" cy="88" r="49" fill="#fffdf7" />
        {paths.map((d, i) => <path key={i} d={d} />)}
        <path d="M142 82 L145 82 M176 82 L179 82" strokeWidth="9" />
        <path d={mouth} strokeWidth="5" />
        {pose === 'confused' && <><path d="M130 62 Q141 55 149 62 M171 61 Q184 54 192 63" strokeWidth="4" /><path d="M223 35 Q237 45 225 57 Q217 64 225 72" stroke={C.coral} strokeWidth="5" /><circle cx="226" cy="86" r="3" fill={C.coral} stroke="none" /></>}
      </g>
      <g fill="none" stroke="#26231f" strokeWidth="2" opacity="0.18" transform="translate(1.8 -1.2)"><circle cx="160" cy="88" r="49" />{paths.map((d, i) => <path key={i} d={d} />)}</g>
      <path d="M130 145 Q160 158 190 143 L185 165 Q160 174 135 163 Z" fill={C.yellow} stroke="#26231f" strokeWidth="5" strokeLinejoin="round" />
    </svg>
  </div>;
};

const Caption: React.FC<{children: React.ReactNode}> = ({children}) => <div style={{position: 'absolute', left: '50%', bottom: 68, transform: 'translateX(-50%) rotate(-.4deg)', background: '#fffdf7', border: '3px solid #26231f', boxShadow: '5px 5px 0 #26231f', borderRadius: 9, padding: '11px 28px', fontSize: 23, fontWeight: 800, color: '#26231f', whiteSpace: 'nowrap', zIndex: 15}}>{children}</div>;

const Prop: React.FC<{name: string; style: React.CSSProperties}> = ({name, style}) => <Img src={staticFile(`vendor/stickman/${name}.png`)} style={{objectFit: 'contain', position: 'absolute', ...style}} />;

const SceneOne: React.FC = () => {
  const f = useCurrentFrame();
  const tools = [['REA', C.purple], ['CRAFT', C.blue], ['REMOTION', C.mint], ['HTML', C.coral], ['PIXELLE', C.yellow], ['B1', '#ed936f']];
  return <AbsoluteFill style={{color: '#26231f'}}><Paper />
    <div style={{position: 'absolute', left: 58, top: 90}}><div className="mono" style={{fontSize: 14, letterSpacing: 1.5}}>CHAPTER 01 · TOOL OVERLOAD</div><div style={{fontSize: 50, fontWeight: 900, letterSpacing: -2, marginTop: 10}}>工具很多，为什么还没成片？</div></div>
    <div className="hand" style={{position: 'absolute', right: 68, top: 98, fontSize: 40, color: '#d5533f', transform: 'rotate(5deg)'}}>too many tabs!</div>
    <Figure pose="confused" x={120} y={205} scale={0.92} />
    <Prop name="script" style={{width: 130, height: 130, left: 385, top: 405, transform: 'rotate(-8deg)'}} />
    <div style={{position: 'absolute', left: 640, top: 215, width: 540, height: 320}}>
      {tools.map(([name, color], i) => {const p = out(f, 4 + i * 5, 14); const col = i % 3, row = Math.floor(i / 3); return <div key={name} className="mono" style={{position: 'absolute', left: col * 178 + (row ? 22 : 0), top: row * 140 + (col === 1 ? 16 : 0), width: 154, height: 104, borderRadius: 16, border: '3px solid #26231f', background: '#fffdf7', boxShadow: '5px 6px 0 #26231f', display: 'grid', placeItems: 'center', fontSize: 17, fontWeight: 700, opacity: p, transform: `rotate(${[-5, 4, -2, 5, -4, 3][i]}deg) scale(${p})`}}><span style={{width: 20, height: 20, borderRadius: 6, background: color, position: 'absolute', top: 10, left: 10}} />{name}</div>;})}
    </div>
    <Caption>六个工具堆在一起，也不会自动变成一条流水线。</Caption>
  </AbsoluteFill>;
};

const SceneTwo: React.FC = () => {
  const f = useCurrentFrame();
  const nodes = [['拆解', 'UNDERSTAND', C.purple], ['创作', 'DIRECT', C.yellow], ['合成', 'RENDER', C.mint]];
  return <AbsoluteFill style={{color: '#26231f'}}><Paper />
    <div style={{position: 'absolute', left: 58, top: 90}}><div className="mono" style={{fontSize: 14, letterSpacing: 1.5}}>CHAPTER 02 · FIND THE HANDOFF</div><div style={{fontSize: 56, fontWeight: 900, letterSpacing: -2, marginTop: 10}}>关键不是叠加，是<span style={{color: '#d5533f'}}>接力。</span></div></div>
    <Figure pose="idea" x={85} y={215} scale={0.88} />
    <Prop name="idea-bulb" style={{width: 128, height: 152, left: 285, top: 152 + (1 - out(f, 20, 16)) * 30, opacity: out(f, 20, 16), transform: 'rotate(5deg)'}} />
    <div style={{position: 'absolute', left: 480, top: 245, display: 'flex', gap: 38, alignItems: 'center'}}>
      {nodes.map(([zh, en, color], i) => {const p = out(f, 8 + i * 16, 15); return <React.Fragment key={zh}><div style={{width: 180, height: 180, borderRadius: i === 1 ? '50%' : 24, border: '4px solid #26231f', background: color, boxShadow: '7px 8px 0 #26231f', display: 'grid', placeItems: 'center', textAlign: 'center', opacity: p, transform: `scale(${0.6 + p * 0.4}) rotate(${[-3, 2, -2][i]}deg)`}}><div><div style={{fontSize: 40, fontWeight: 900}}>{zh}</div><div className="mono" style={{fontSize: 12, marginTop: 8}}>{en}</div></div></div>{i < 2 && <div style={{fontSize: 44, fontWeight: 900, opacity: out(f, 18 + i * 16, 10)}}>→</div>}</React.Fragment>;})}
    </div>
    <div style={{position: 'absolute', left: 540, top: 485, fontSize: 20, color: '#5c554a'}}>每个工具，只做自己最擅长的一段。</div>
    <Caption>先逆向看懂，再让剧本、素材和渲染依次接力。</Caption>
  </AbsoluteFill>;
};

const SceneThree: React.FC = () => {
  const f = useCurrentFrame();
  const p = ease(f, 5, 38);
  const colors = [C.blue, C.purple, C.mint, C.coral, C.yellow, '#ed936f'];
  return <AbsoluteFill style={{color: '#26231f'}}><Paper />
    <div style={{position: 'absolute', left: 58, top: 90}}><div className="mono" style={{fontSize: 14, letterSpacing: 1.5}}>CHAPTER 03 · ACTION!</div><div style={{fontSize: 68, fontWeight: 900, letterSpacing: -3, marginTop: 8}}>让创意，<span style={{color: '#d5533f'}}>可复刻。</span></div></div>
    <Figure pose="point" x={90} y={215} scale={0.9} />
    <Prop name="clapper" style={{width: 135, height: 135, left: 325, top: 390, transform: `rotate(${-8 + out(f, 12, 12) * 8}deg)`}} />
    <div style={{position: 'absolute', left: 555, top: 195, width: 610, height: 350, borderRadius: 24, border: '4px solid #26231f', background: '#fffdf7', boxShadow: '9px 10px 0 #26231f', overflow: 'hidden'}}>
      <div style={{height: 46, background: '#26231f', color: '#fffdf7', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 20px'}} className="mono"><span>MASTER_TIMELINE.MP4</span><span>00:48:00</span></div>
      <svg viewBox="0 0 610 300" width="610" height="300">
        <path d="M100 80 L245 55 L395 92 L500 190 L340 242 L165 222 Z" fill="none" stroke="#26231f" strokeWidth="4" strokeDasharray="650" strokeDashoffset={650 * (1 - p)} />
        {[[100, 80], [245, 55], [395, 92], [500, 190], [340, 242], [165, 222]].map(([x, y], i) => {const n = out(f, 6 + i * 5, 12); return <g key={i} opacity={n} transform={`translate(${x} ${y}) scale(${n})`}><circle r="29" fill={colors[i]} stroke="#26231f" strokeWidth="4" /><text textAnchor="middle" y="6" fontFamily="JetBrains Mono Local" fontWeight="700" fontSize="16" fill="#26231f">{i + 1}</text></g>;})}
        <rect x="239" y="123" width="135" height="74" rx="14" fill="#26231f" opacity={out(f, 28, 12)} /><path d="M289 141 L289 179 L324 160 Z" fill={C.yellow} opacity={out(f, 32, 12)} />
      </svg>
    </div>
    <div className="hand" style={{position: 'absolute', right: 92, top: 142, fontSize: 43, color: '#d5533f', transform: 'rotate(4deg)'}}>One pipeline!</div>
    <Caption>一条能看懂、能修改、能再次运行的视频生产线。</Caption>
  </AbsoluteFill>;
};

export const StickmanDemo: React.FC = () => {
  useFontsReady();
  return <AbsoluteFill style={{background: '#f6f0e3'}}>
    <Score name="stickman" volume={0.78} />
    <Sequence durationInFrames={96}><SceneOne /></Sequence>
    <Sequence from={96} durationInFrames={96}><SceneTwo /></Sequence>
    <Sequence from={192} durationInFrames={96}><SceneThree /></Sequence>
    <Chrome repo="stickman-video-director" index="06" accent={C.coral} dark note="B1 MINIMAL LINE ART · CODE ENGINE · MIT REPO PROPS · OFFLINE CUT" />
  </AbsoluteFill>;
};
