import React from "react";
import {AbsoluteFill} from "remotion";
import {C, Pencil} from "./lib";
import {Fox} from "./fox";
import {CountPage, ChestPage, MazePage, Row, TRAIL, TrailPage, Leaf, Mushroom, Acorn} from "./pages";
import {Cover3D, Crayon, Desk, Forest, Sheet} from "./world";
const F: React.CSSProperties = {fontFamily: "Nunito", fontWeight: 900, color: C.navy, textAlign: "center"};
const Brand: React.FC<{y: number; c?: string}> = ({y, c = C.teal}) => <div style={{...F, position: "absolute", top: y, left: 0, right: 0, fontSize: 38, fontWeight: 800, color: c}}>Little Adventures Club</div>;
/** Facebook / Instagram 1080x1350 - real "Follow the trail" puzzle as a comment challenge */
export const TrailChallenge: React.FC = () => { const I = {l: Leaf, m: Mushroom, a: Acorn}; return <AbsoluteFill style={{background: C.cream}}>
  <Brand y={48} /><div style={{...F, position: "absolute", top: 98, left: 40, right: 40, fontSize: 112, lineHeight: 1, letterSpacing: -3, whiteSpace: "nowrap"}}>What comes <span style={{color: "#e4570b"}}>next?</span></div>
  <svg width={1080} height={1350} style={{position: "absolute"}}>{TRAIL.map(([k, o], j) => { const y = 370 + j * 232; return <g key={j}><rect x={50} y={y - 98} width={680} height={196} rx={34} fill="#fff" stroke={C.navy} strokeWidth={6} /><g transform={`translate(0 ${y}) scale(2.45)`}><Row k={k} x0={46} dx={44} y={0} q /></g>
    {[...o].map((c, i) => { const G = I[c as "l"]; return <g key={i}><circle cx={820 + i * 152} cy={y} r={68} fill={C.yellow} stroke={C.navy} strokeWidth={6} /><G x={820 + i * 152} y={y - 8} s={2.1} /><text x={820 + i * 152} y={y + 122} textAnchor="middle" fontFamily="Nunito" fontWeight={900} fontSize={36} fill={C.navy}>{"AB"[i]}</text></g>; })}</g>; })}
    <Fox t={0.95} x={185} y={1240} s={0.4} arm="point" tilt={-4} /></svg>
  <div style={{...F, position: "absolute", left: 370, right: 45, top: 1030, background: C.turq, border: `7px solid ${C.navy}`, borderRadius: 44, padding: "24px 26px", fontSize: 58, lineHeight: 1.1}}>A or B? Comment<br />your 3 answers!</div>
  <div style={{...F, position: "absolute", left: 370, right: 45, top: 1232, fontSize: 33, fontWeight: 800, color: C.teal, lineHeight: 1.2}}>My First Fox Adventure<br />Printable activities · Ages 4–6</div></AbsoluteFill>; };
/** Pinterest 1000x1500 - product mockup */
export const PinMockup: React.FC = () => <AbsoluteFill style={{background: "#edc592", overflow: "hidden"}}>
  <div style={{position: "absolute", left: 0, top: 0}}><Desk w={1000} h={1500}><Sheet x={520} y={455} s={0.92} r={9}><TrailPage /></Sheet><Sheet x={60} y={490} s={0.92} r={-10}><MazePage /></Sheet><Sheet x={600} y={730} s={0.86} r={-5}><CountPage /></Sheet><Sheet x={-15} y={800} s={0.86} r={6}><ChestPage /></Sheet>
    <Crayon x={30} y={1270} r={-16} c={C.orange} s={0.75} /><Crayon x={735} y={1290} r={12} c={C.turq} s={0.75} /></Desk></div>
  <div style={{position: "absolute", left: 0, right: 0, top: 0, height: 430, background: C.cream, borderBottom: `8px solid ${C.navy}`}} />
  <Brand y={36} /><div style={{...F, position: "absolute", top: 88, left: 30, right: 30, fontSize: 104, lineHeight: 0.98, letterSpacing: -2}}><span style={{color: "#e4570b"}}>40</span> Printable<br />Fox Activities</div>
  <div style={{...F, position: "absolute", top: 314, left: 30, right: 30, fontSize: 45, fontWeight: 800}}>Screen-free fun for ages 4–6</div>
  <Cover3D x={262} y={530} w={476} ry={0} rz={-2} /><svg width={1000} height={1500} style={{position: "absolute"}}><Pencil x={795} y={1190} s={1.5} rot={8} /></svg>
  <div style={{position: "absolute", left: 0, right: 0, bottom: 0, height: 178, background: C.teal, borderTop: `8px solid ${C.navy}`}} />
  <div style={{...F, position: "absolute", left: 20, right: 20, bottom: 88, fontSize: 45, color: "#fff"}}>Mazes · Counting · Coloring · Logic</div><div style={{...F, position: "absolute", left: 20, right: 20, bottom: 26, fontSize: 38, fontWeight: 800, color: C.yellow}}>Download, print &amp; play · A4 + US Letter</div></AbsoluteFill>;
/** Story 1080x1920 - screenshot & solve; space kept free for the link sticker */
export const StoryMaze: React.FC = () => <AbsoluteFill><Forest t={0.9} h={1920} cam={120}><Fox t={0.95} x={200} y={1475} s={0.4} arm="point" /></Forest>
  <div style={{...F, position: "absolute", top: 245, left: 60, right: 60, fontSize: 116, lineHeight: 0.98, letterSpacing: -2, WebkitTextStroke: "18px #fff8e6", paintOrder: "stroke fill"}}>Help Fox find<br />the <span style={{color: "#e4570b"}}>tall pine!</span></div>
  <div style={{position: "absolute", left: 130, top: 515, width: 820, height: 640, borderRadius: 36, border: `8px solid ${C.navy}`, overflow: "hidden", background: "#fff"}}><svg width={820} height={640} viewBox="22 224 424 331" style={{position: "absolute"}}><g><MazePage /></g><rect x={20} y={535} width={440} height={130} fill="#fff" /></svg></div>
  <div style={{...F, position: "absolute", left: 385, right: 70, top: 1255, background: C.yellow, border: `7px solid ${C.navy}`, borderRadius: 40, padding: "18px 22px 22px", fontSize: 54, lineHeight: 1.08}}>Screenshot, draw the path &amp; tag us!</div>
  <div style={{...F, position: "absolute", left: 385, right: 70, top: 1440, fontSize: 40, lineHeight: 1.15, WebkitTextStroke: "10px #fff8e6", paintOrder: "stroke fill"}}>My First Fox Adventure<br />Printable fun · Ages 4–6</div></AbsoluteFill>;
