import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {Audio} from "@remotion/media";
import {C, kf, pop} from "./lib";
import {Mushroom, Pine} from "./pages";
const W = 1080;
const rnd = (i: number, k = 1) => { const v = Math.sin(i * 91.7 + k * 47.3) * 9301.7; return v - Math.floor(v); };
const Fern: React.FC<{x: number; y: number; s: number; r: number; c: string}> = ({x, y, s, r, c}) => <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}><path d="M0 0Q10 -150 60 -330" stroke={c} strokeWidth={9} fill="none" />
  {Array.from({length: 11}, (_, i) => { const k = i / 11, px = 60 * k * k, py = -330 * k - 20, l = 105 * (1 - k * 0.8); return <g key={i} fill={c}><ellipse cx={px - l / 2} cy={py - 12} rx={l / 2} ry={13} transform={`rotate(20 ${px} ${py})`} /><ellipse cx={px + l / 2} cy={py - 12} rx={l / 2} ry={13} transform={`rotate(-30 ${px} ${py})`} /></g>; })}</g>;
/** Parallax forest in the palette of the cover. cam = horizontal camera travel in px */
export const Forest: React.FC<{t: number; cam?: number; h?: number; children?: React.ReactNode; front?: boolean; up?: number}> = ({t, cam = 0, h = 1920, children, front = true, up = 0}) => {
  const g = h * 0.72 - up;
  return <AbsoluteFill style={{background: "#fbeac2"}}><svg width={W} height={h} viewBox={`0 0 ${W} ${h}`}>
    <circle cx={800 - cam * 0.03} cy={g - 560} r={120} fill="#f3a57f" />
    <path transform={`translate(${-cam * 0.08} 0)`} d={`M-100 ${g - 330}Q250 ${g - 560} 600 ${g - 380}T1500 ${g - 420}V${h}H-100Z`} fill="#9fcfc4" />
    <path transform={`translate(${-cam * 0.16} 0)`} d={`M-100 ${g - 210}Q200 ${g - 400} 520 ${g - 270}T1100 ${g - 330}T1900 ${g - 260}V${h}H-100Z`} fill="#58ab9f" />
    <g transform={`translate(${-cam * 0.28} 0)`}>{Array.from({length: 22}, (_, i) => <Pine key={i} x={-60 + i * 128 + rnd(i) * 50} y={g - 245 - rnd(i, 2) * 60} s={3.6 + rnd(i, 3) * 2.6} />)}</g>
    <g transform={`translate(${-cam * 0.5} 0)`}>{Array.from({length: 38}, (_, i) => <circle key={i} cx={-120 + i * 95} cy={g - 60 + rnd(i) * 40} r={95 + rnd(i, 2) * 50} fill={["#0d6b64", "#157a6e", "#c9a93a"][i % 7 === 3 ? 2 : i % 2]} />)}</g>
    <path d={`M-10 ${g}Q270 ${g - 50} 540 ${g}T1090 ${g - 10}V${h}H-10Z`} fill="#6fae3f" /><path d={`M-10 ${g + 60}Q300 ${g + 10} 600 ${g + 70}T1090 ${g + 50}V${g + 190}Q700 ${g + 240} 400 ${g + 190}T-10 ${g + 210}Z`} fill="#eecb8c" />
    <g transform={`translate(${-cam} 0)`}>{Array.from({length: 19}, (_, i) => <Mushroom key={i} x={60 + i * 330 + rnd(i) * 80} y={g + 20 - rnd(i, 4) * 20} s={1.8 + rnd(i, 5) * 1.6} />)}</g>
    {children}
    {front ? <g transform={`translate(${-cam * 1.3} 0)`}>{Array.from({length: 26}, (_, i) => <Fern key={i} x={-40 + i * 290} y={h + 60} s={1 + rnd(i) * 0.5} r={-22 + rnd(i, 2) * 40 + 3 * Math.sin(t * 1.4 + i)} c={i % 2 ? "#0f6f66" : "#2a9d8c"} />)}</g> : null}
    {Array.from({length: 9}, (_, i) => { const x = rnd(i) * W + 50 * Math.sin(t * 0.8 + i), y = g - 100 - rnd(i, 3) * 700 + 40 * Math.sin(t * 1.1 + i * 2); return <g key={i} opacity={0.45 + 0.45 * Math.sin(t * 3 + i)}><circle cx={x} cy={y} r={20} fill="#ffe06a" opacity={0.35} /><circle cx={x} cy={y} r={8} fill="#ffe98f" /></g>; })}
  </svg></AbsoluteFill>;
};
/** Wooden craft table, 3000 x 3400, origin top-left */
export const Desk: React.FC<{children?: React.ReactNode; w?: number; h?: number}> = ({children, w = 3000, h = 3400}) => <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{position: "absolute", overflow: "visible"}}>
  <rect x={-1500} y={-1500} width={w + 3000} height={h + 3000} fill="#edc592" />{Array.from({length: 24}, (_, i) => <g key={i}><rect x={-1500} y={-1500 + i * 270} width={w + 3000} height={270} fill={i % 2 ? "#e9bd86" : "#f0ca9a"} /><path d={`M-1500 ${-1500 + i * 270}H${w + 1500}`} stroke="#d2a06a" strokeWidth={6} /><path d={`M-1500 ${-1400 + i * 270}Q400 ${-1440 + i * 270 + rnd(i) * 70} 1500 ${-1390 + i * 270}T${w + 1500} ${-1400 + i * 270}`} stroke="#dcae78" strokeWidth={5} fill="none" opacity={0.7} /></g>)}{children}</svg>;
export const Sheet: React.FC<{x: number; y: number; s: number; r?: number; children: React.ReactNode; lift?: number}> = ({x, y, s, r = 0, children, lift = 1}) => <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}>
  <rect x={5 * lift} y={7 * lift} width={468} height={662} fill="#5b3512" opacity={0.13} /><rect x={2} y={3} width={468} height={662} fill="#5b3512" opacity={0.18} />{children}</g>;
export const Crayon: React.FC<{x: number; y: number; r: number; c: string; s?: number}> = ({x, y, r, c, s = 1}) => <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}><rect x={6} y={10} width={300} height={52} rx={10} fill="#5b3512" opacity={0.18} />
  <path d="M0 26L48 4V48Z" fill={c} stroke={C.navy} strokeWidth={6} strokeLinejoin="round" /><rect x={48} y={0} width={250} height={52} rx={8} fill={c} stroke={C.navy} strokeWidth={6} /><rect x={90} y={0} width={165} height={52} fill="#fff" opacity={0.35} /></g>;

type Tm = {lines: {id: string; start: number; end: number; words: {t: string; s: number}[]}[]};
/** Word-by-word English captions inside the Reels/Stories safe zone */
export const Captions: React.FC<{t: number; tm: Tm; y?: number}> = ({t, tm, y = 1455}) => {
  const i = tm.lines.findIndex((l, j) => t >= l.start - 0.05 && t < Math.min(l.end + 0.45, tm.lines[j + 1]?.start ?? 1e9)); if (i < 0) return null;
  const l = tm.lines[i]; const n = Math.ceil(l.words.length / Math.ceil(l.words.length / 5)), k = Math.max(0, l.words.filter((w) => w.s <= t + 0.03).length - 1), c0 = Math.floor(k / n) * n;
  const chunk = l.words.slice(c0, c0 + n), p = pop(t, chunk[0].s - 0.08, 0.35);
  return <div style={{position: "absolute", left: 90, right: 90, top: y, display: "flex", justifyContent: "center"}}><div style={{background: "#fff", border: `6px solid ${C.navy}`, borderRadius: 34, padding: "14px 34px 18px", fontFamily: "Nunito", fontWeight: 900, fontSize: 58, lineHeight: 1.15, textAlign: "center", color: C.navy, scale: String(0.85 + 0.15 * p), boxShadow: `0 10px 0 ${C.navy}22`}}>
    {chunk.map((w, j) => <span key={j} style={{color: c0 + j === k ? "#e4570b" : C.navy}}>{w.t}{j < chunk.length - 1 ? " " : ""}</span>)}</div></div>;
};
export const Track: React.FC<{id: string}> = ({id}) => <Audio src={staticFile(`audio/${id}.mp3`)} />;
export const Big: React.FC<{children: React.ReactNode; y: number; z?: number; c?: string; p?: number; bg?: string}> = ({children, y, z = 104, c = C.navy, p = 1, bg}) => <div style={{position: "absolute", left: 60, right: 60, top: y, textAlign: "center", fontFamily: "Nunito", fontWeight: 900, fontSize: z, lineHeight: 1.02, letterSpacing: -1.5, color: c, scale: String(p), opacity: p > 0.02 ? 1 : 0, WebkitTextStroke: `${z * 0.16}px #fff8e6`, paintOrder: "stroke fill"}}>{bg ? <span style={{background: bg, borderRadius: 30, padding: "4px 30px", WebkitTextStroke: 0}}>{children}</span> : children}</div>;
/** 3D cover standing in space */
export const Cover3D: React.FC<{x: number; y: number; w: number; ry?: number; rz?: number; o?: number}> = ({x, y, w, ry = 0, rz = 0, o = 1}) => <div style={{position: "absolute", left: x, top: y, width: w, height: (w * 4) / 3, perspective: 1800, opacity: o}}>
  <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `rotateZ(${rz}deg) rotateY(${ry}deg)`}}>
    {Array.from({length: 7}, (_, i) => <div key={i} style={{position: "absolute", inset: 0, background: i ? "#fffaf0" : C.book, borderRadius: 12, border: i ? "1px solid #e3d5b8" : `4px solid ${C.navy}`, transform: `translateZ(${-28 + i * 4}px)`}} />)}
    <Img src={staticFile("brand/cover.png")} style={{position: "absolute", inset: 0, width: "100%", height: "100%", borderRadius: 12, border: `5px solid ${C.navy}`, boxSizing: "border-box", boxShadow: "18px 30px 40px #0a1b3655"}} /></div></div>;
/** Shared closing scene */
export const Outro: React.FC<{t: number; at: number; forty: number; cta: number; title?: React.ReactNode; chips?: string[]; label?: string}> = ({t, at, forty, cta, title = <><span style={{color: "#e4570b"}}>40</span> printable activities</>, chips = ["Ages 4–6", "A4 + US Letter", "PDF download"], label = "Get the book → tap the link"}) => {
  const p = pop(t, at + 0.1, 0.6);
  return <><div style={{position: "absolute", inset: 0, translate: `0 ${(1 - p) * 900}px`}}><Cover3D x={80} y={415 + 8 * Math.sin(t * 2)} w={610} ry={kf(t, [at, at + 1.4], [-70, 16]) + 5 * Math.sin(t * 1.3)} rz={-3} /></div>
    <Big y={165} z={92} p={pop(t, forty, 0.5)}>{title}</Big>
    <div style={{position: "absolute", left: 90, right: 90, top: 285, display: "flex", gap: 22, justifyContent: "center"}}>{chips.map((s, i) => <div key={s} style={{scale: String(pop(t, forty + 0.35 + i * 0.22, 0.45)), background: [C.yellow, C.turq, "#fff"][i], border: `5px solid ${C.navy}`, borderRadius: 40, padding: "8px 22px", fontFamily: "Nunito", fontWeight: 900, fontSize: 37, color: C.navy, whiteSpace: "nowrap"}}>{s}</div>)}</div>
    <div style={{position: "absolute", left: 0, right: 0, top: 1318, display: "flex", justifyContent: "center", scale: String(pop(t, cta, 0.5) * (1 + 0.025 * Math.sin((t - cta) * 7)))}}><div style={{background: "#e4570b", color: "#fff", border: `6px solid ${C.navy}`, borderRadius: 60, padding: "12px 50px 16px", fontFamily: "Nunito", fontWeight: 900, fontSize: 60, boxShadow: `0 10px 0 ${C.navy}`}}>{label}</div></div></>;
};
