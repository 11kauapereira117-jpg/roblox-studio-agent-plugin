import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {C, Ink, Pencil, Star} from "./lib";
import {Fox, Sparkle} from "./fox";
import {chestAnswer, ChestPage, countAnswers, CountPage, MazePage, mazeSolution, trailAnswers, TrailPage} from "./pages";
import {Cover3D, Crayon, Desk, Forest, Sheet} from "./world";
/** Payhip store images. No baked-in sales text: headings stay native so they are readable on phones. */
const N: React.CSSProperties = {fontFamily: "Nunito", fontWeight: 900, color: C.navy};
const ST = {stroke: C.navy, strokeWidth: 10, strokeLinejoin: "round" as const, strokeLinecap: "round" as const};
export const StoreLogo: React.FC = () => <AbsoluteFill><Img src={staticFile("brand/fox-head.png")} style={{position: "absolute", left: 10, top: 25, height: 250}} />
  <div style={{...N, position: "absolute", left: 335, top: 34, fontSize: 112, lineHeight: 1, letterSpacing: -3, whiteSpace: "nowrap"}}>Little Adventures<br /><span style={{color: "#e4570b"}}>Club</span></div></AbsoluteFill>;
const Scene: React.FC<{k: number; top: number; children?: React.ReactNode}> = ({k, top, children}) => <div style={{position: "absolute", left: 0, top: -top * k, width: 1080, height: 1920, transform: `scale(${k})`, transformOrigin: "0 0"}}><Forest t={0.9} cam={120} front={false}>{children}</Forest></div>;
export const HeroSquare: React.FC = () => <AbsoluteFill style={{overflow: "hidden", background: C.cream}}><Scene k={1.4815} top={360} />
  <Cover3D x={130} y={150} w={860} ry={0} rz={-3} />
  <svg width={1600} height={1600} style={{position: "absolute"}}><Fox t={0.95} x={1275} y={1085} s={0.8} arm="wave" /><Sparkle x={1120} y={190} s={3} /><Sparkle x={1420} y={300} s={4} r={20} /><Sparkle x={1290} y={420} s={2} /></svg></AbsoluteFill>;
export const HeroWide: React.FC = () => <AbsoluteFill style={{overflow: "hidden", background: C.cream}}><Scene k={2.2223} top={950} />
  <Cover3D x={1330} y={95} w={590} ry={0} rz={-3} />
  <svg width={2400} height={1000} style={{position: "absolute"}}><Fox t={0.95} x={2125} y={600} s={0.66} arm="wave" /><Sparkle x={2010} y={110} s={2.6} /><Sparkle x={2230} y={180} s={3.2} r={20} /></svg>
  <div style={{...N, position: "absolute", left: 110, top: 150, width: 1110, height: 700, boxSizing: "border-box", padding: "70px 80px", borderRadius: 70, background: C.cream, border: `12px solid ${C.navy}`, fontSize: 150, lineHeight: 1.02, letterSpacing: -4}}><span style={{color: "#e4570b"}}>40</span> printable fox adventures<div style={{marginTop: 38, fontSize: 68, lineHeight: 1.15, letterSpacing: -1, fontWeight: 800, color: C.teal}}>Screen-free fun for ages 4–6</div></div></AbsoluteFill>;
const peek = (bg: string, r: number, page: React.ReactNode): React.FC => () => <AbsoluteFill style={{background: bg}}><svg width={1000} height={1250}><Star x={90} y={110} s={2.4} /><Star x={915} y={1150} s={2.4} /><Sheet x={128 + (r > 0 ? 18 : -12)} y={r > 0 ? 82 : 112} s={1.6} r={r}>{page}</Sheet></svg></AbsoluteFill>;
export const PeekMaze = peek(C.turq, -2, <MazePage fox={[376, 474]} foxScale={0.72}><Ink p={mazeSolution} f={1} w={8} pencil={false} /></MazePage>);
export const PeekCount = peek(C.yellow, 2, <CountPage>{countAnswers.map((p, i) => <Ink key={i} p={p} f={1} w={5} pencil={false} />)}</CountPage>);
export const PeekTrail = peek("#ffb3aa", -2, <TrailPage>{trailAnswers.map((p, i) => <Ink key={i} p={p} f={1} w={5} pencil={false} />)}</TrailPage>);
export const PeekChest = peek(C.mint, 2, <ChestPage><Ink p={chestAnswer} f={1} w={5} pencil={false} /></ChestPage>);
export const FreeArt: React.FC = () => <AbsoluteFill style={{background: "#edc592", overflow: "hidden"}}><Desk w={1600} h={1200}>
  <Sheet x={70} y={150} s={1.12} r={-9}><MazePage /></Sheet><Sheet x={1010} y={70} s={1.12} r={9}><TrailPage /></Sheet><Sheet x={520} y={85} s={1.2} r={-1}><ChestPage /></Sheet>
  <Crayon x={70} y={1010} r={-10} c={C.orange} s={1} /></Desk><svg width={1600} height={1200} style={{position: "absolute"}}><Fox t={0.95} x={1265} y={760} s={0.72} arm="cheer" /><Pencil x={470} y={1090} s={2.4} rot={14} /></svg>
  <div style={{...N, position: "absolute", left: 60, top: 50, width: 300, height: 300, boxSizing: "border-box", borderRadius: 150, background: "#e4570b", border: `10px solid ${C.navy}`, color: "#fff", fontSize: 98, display: "grid", placeItems: "center", rotate: "-10deg"}}>FREE</div></AbsoluteFill>;
const step = (bg: string, art: React.ReactNode): React.FC => () => <AbsoluteFill style={{background: bg}}><svg width={900} height={900}>{art}</svg></AbsoluteFill>;
export const StepDownload = step(C.yellow, <g><rect x={235} y={90} width={430} height={720} rx={60} fill={C.navy} /><rect x={265} y={125} width={370} height={650} rx={34} fill={C.cream} /><g transform="translate(305 165) scale(0.62)"><rect x={-4} y={-4} width={476} height={670} fill="#fff" {...ST} /><ChestPage /></g><g {...ST}><circle cx={650} cy={655} r={125} fill={C.turq} /><path d="M650 590V705M600 660L650 712L700 660" fill="none" strokeWidth={26} /></g></g>);
export const StepPrint = step(C.turq, <g><g transform="translate(270 65) scale(0.77)"><rect x={-4} y={-4} width={476} height={400} fill="#fff" {...ST} /></g><rect x={130} y={330} width={640} height={300} rx={50} fill={C.cream} {...ST} /><circle cx={690} cy={400} r={20} fill="#e4570b" {...ST} strokeWidth={6} /><rect x={215} y={500} width={470} height={34} rx={17} fill={C.navy} /><svg x={240} y={517} width={420} height={330} viewBox="-6 0 480 377"><rect x={0} y={-20} width={468} height={392} fill="#fff" {...ST} /><MazePage /><path d="M-1 0V372H469V0" fill="none" {...ST} /></svg></g>);
export const StepPlay = step("#ffb3aa", <g><Sheet x={75} y={70} s={1.12} r={-4}><MazePage fox={[376, 474]} foxScale={0.72}><Ink p={mazeSolution} f={1} w={8} pencil={false} /></MazePage></Sheet><Fox t={0.95} x={690} y={560} s={0.52} arm="cheer" /></g>);
export const FullBookArt: React.FC = () => <AbsoluteFill style={{overflow: "hidden", background: C.cream}}><Scene k={1.4815} top={640} />
  <Cover3D x={330} y={75} w={730} ry={0} rz={-3} /><svg width={1600} height={1200} style={{position: "absolute"}}><Fox t={0.95} x={1265} y={760} s={0.72} arm="wave" /></svg>
  <div style={{...N, position: "absolute", left: 60, top: 50, width: 300, height: 300, boxSizing: "border-box", borderRadius: 150, background: C.yellow, border: `10px solid ${C.navy}`, textAlign: "center", paddingTop: 42, fontSize: 130, lineHeight: 0.95, rotate: "-10deg"}}>40<div style={{fontSize: 48}}>activities</div></div></AbsoluteFill>;
