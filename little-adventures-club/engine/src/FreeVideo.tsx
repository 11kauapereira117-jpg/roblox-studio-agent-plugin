import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {along, C, Confetti, FPS, Ink, kf, pop, Star} from "./lib";
import {Fox, Sparkle} from "./fox";
import {Acorn, chestAnswer, ChestPage, countAnswers, CountPage, MazePage, mazeSolution, MAZE_IN, trailAnswers, TrailPage} from "./pages";
import {Big, Captions, Forest, Outro, Track} from "./world";
import tm from "./timing-try-it-for-free.json";
const lin = (n: number) => n;
const ST = {stroke: C.navy, strokeWidth: 10, strokeLinejoin: "round" as const};
const Chest: React.FC<{open: number; t: number}> = ({open, t}) => <g {...ST}>
  <g transform={`translate(0 ${-90 - 105 * open}) rotate(${-9 * open}) scale(1 ${1 - 0.3 * open})`}><path d="M-190 0V-50Q-190 -130 -110 -130H110Q190 -130 190 -50V0Z" fill={C.brown} /><path d="M-130 -128V0M130 -128V0" stroke={C.book} strokeWidth={26} /></g>
  {open > 0.4 ? <g opacity={open}><ellipse cy={-92} rx={176} ry={34} fill="#fff3a8" strokeWidth={0} />{[-95, -32, 32, 95].map((x, i) => <Acorn key={x} x={x} y={-122 - 5 * Math.sin(t * 5 + i)} s={2.7} gold />)}</g> : null}
  <path d="M-190 -90H190V60Q190 90 160 90H-160Q-190 90 -190 60Z" fill={C.brown} /><path d="M-130 -86V86M130 -86V86" stroke={C.book} strokeWidth={26} /><rect x={-34} y={-100} width={68} height={74} rx={12} fill={C.book} /><circle cy={-62} r={9} fill={C.navy} /></g>;
const Card: React.FC<{children: React.ReactNode}> = ({children}) => <g><rect x={7} y={10} width={468} height={662} rx={6} fill={C.navy} opacity={0.22} /><rect x={-3} y={-3} width={474} height={668} rx={6} fill="#fff" stroke={C.navy} strokeWidth={5} />{children}</g>;
/** Stop 3 is teased, never shown: its real page was not available when this was made */
const Tease: React.FC<{t: number}> = ({t}) => <g><rect width={468} height={662} fill={C.mint} /><rect x={24} y={24} width={420} height={614} rx={24} fill="none" stroke={C.teal} strokeWidth={5} strokeDasharray="16 14" />
  <text x={234} y={430} textAnchor="middle" fontFamily="Nunito" fontWeight={900} fontSize={330} fill="#e4570b" transform={`rotate(${6 * Math.sin(t * 5)} 234 330)`}>?</text>
  <text x={234} y={545} textAnchor="middle" fontFamily="Nunito" fontWeight={900} fontSize={58} fill={C.navy}>Surprise!</text>{[[80, 110], [385, 130], [90, 575], [390, 585]].map(([x, y], i) => <Star key={i} x={x} y={y} s={1.7 + 0.5 * Math.sin(t * 6 + i)} />)}</g>;
const ARR = [6.0, 8.5, 10.6, 12.7, 14.9], GO = [7.9, 10.1, 12.1, 14.3], GAP = 1000;
export const FreeVideo: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const a = kf(t, [3.15, 3.6], [0, 1]), o = kf(t, [17.35, 17.85], [0, 1]), open = pop(t, 1.15, 0.6);
  const K = [3.3, ARR[0], GO[0], ARR[1], GO[1], ARR[2], GO[2], ARR[3], GO[3], ARR[4]], pos = kf(t, K, [-1.15, 0, 0, 1, 1, 2, 2, 3, 3, 4], (n) => n * n * (3 - 2 * n));
  const walking = t < ARR[0] || GO.some((g, i) => t > g && t < ARR[i + 1]);
  const mz = kf(t, [6.3, 7.75], [0, 1], lin), cn = kf(t, [8.85, 9.65], [0, 1]), tr = [12.95, 13.35, 13.75].map((s) => kf(t, [s, s + 0.36], [0, 1])), ch = kf(t, [15.3, 16.25], [0, 1]);
  const fp = mz > 0.12 ? along(mazeSolution, (mz - 0.12) / 0.88).tip : MAZE_IN;
  const pages = [
    <MazePage key={0} fox={mz >= 1 ? [376, 474] : fp} foxScale={mz > 0 ? 0.72 : 1}><Ink p={mazeSolution} f={mz} w={8} ps={0.8} /></MazePage>,
    <CountPage key={1} bump={[0, 1].map((i) => 1 + 0.45 * Math.exp(-(((t - 8.75 - i * 0.28) / 0.12) ** 2)))}><Ink p={countAnswers[0]} f={1} w={4} /><Ink p={countAnswers[1]} f={1} w={4} /><Ink p={countAnswers[2]} f={cn} w={5} ps={0.8} /></CountPage>,
    <Tease key={2} t={t} />,
    <TrailPage key={3}>{tr.map((f, i) => <Ink key={i} p={trailAnswers[i]} f={f} w={5} ps={0.8} />)}</TrailPage>,
    <ChestPage key={4} win={1 + 0.13 * pop(t, 16.3, 0.4) * kf(t, [16.4, 17.2], [1, 0])}><Ink p={chestAnswer} f={ch} w={5} ps={0.8} /></ChestPage>];
  return <AbsoluteFill style={{background: C.cream, overflow: "hidden"}}><Track id="try-it-for-free" />
    {t < 3.65 ? <AbsoluteFill style={{translate: `${-a * 1080}px 0`, scale: String(kf(t, [0, 3.4], [1, 1.05]))}}><Forest t={t} up={110} cam={kf(t, [0, 3.4], [0, 70])}>
      <Fox t={t} x={215} y={1085} s={0.44} book={false} arm={t > 1.25 ? "cheer" : "point"} hop={t > 1.25 ? Math.abs(Math.sin((t - 1.25) * 6)) * 45 : 0} />
      {t > 1.2 ? pages.map((p, i) => { const d = pop(t, 1.2 + i * 0.1, 1), f = Math.max(0, t - 1.2 - i * 0.1); return <g key={i} transform={`translate(${715 + (i - 2) * 112 * d} ${1130 - 440 * d + Math.abs(i - 2) * 34 * d + 8 * Math.sin(t * 3 + i)}) rotate(${(i - 2) * 10 * d + 25 * Math.exp(-3 * f)}) scale(${0.44 * Math.min(1, d)}) translate(-234 -331)`}><Card>{p}</Card></g>; }) : null}
      <g transform={`translate(745 1215) rotate(${t < 1.2 ? 4 * Math.sin(t * 34) * kf(t, [0.4, 0.8], [0, 1]) : 0})`}><Chest open={Math.min(1, open)} t={t} /></g></Forest>
      <Big y={150} z={210} c="#e4570b" p={(0.9 + 0.1 * pop(t, 0.05, 0.4)) * (1 + 0.03 * Math.sin(t * 8))}>FREE</Big><Big y={385} z={76}>printable treasure hunt</Big></AbsoluteFill> : null}
    {t > 3.1 && t < 17.9 ? <AbsoluteFill style={{translate: `${(1 - a) * 1080 - o * 1080}px 0`}}><Forest t={t} up={110} cam={1300 + pos * 700}>
      {[0, 1, 2, 3, 4].map((i) => { const x = (i - pos) * GAP; return Math.abs(x) < 1500 ? <g key={i} transform={`translate(${790 + x} 0)`}><rect x={-13} y={1110} width={26} height={180} rx={8} fill={C.brown} {...ST} strokeWidth={8} /><g transform={`translate(0 1105) scale(${1 + 0.18 * pop(t, ARR[i] - 0.1) * kf(t, [ARR[i], ARR[i] + 0.7], [1, 0])})`}><rect x={-150} y={-62} width={300} height={124} rx={26} fill={[C.yellow, C.turq, "#ffb3aa", C.yellow, C.turq][i]} {...ST} /><text textAnchor="middle" y={26} fontFamily="Nunito" fontWeight={900} fontSize={72} fill={C.navy}>Stop {i + 1}</text></g></g> : null; })}
      {pages.map((p, i) => { const x = (i - pos) * GAP * 1.25, s = pop(t, ARR[i] - 0.12, 0.45); return s > 0 && Math.abs(x) < 1300 ? <g key={i} transform={`translate(${585 + x} ${560 + 6 * Math.sin(t * 2.2)}) rotate(${(i % 2 ? 2 : -2) + 1.2 * Math.sin(t * 1.7)}) scale(${s * (1.36 + 0.1 * kf(t, [ARR[i], ARR[i] + 1.8], [0, 1]))}) translate(-234 -345)`}><Card>{p}</Card></g> : null; })}
      <Fox t={t} x={kf(t, [3.3, 4.3], [-200, 215])} y={1060} s={0.42} walk={walking ? 1 : 0} arm={walking ? "down" : t > 16.3 ? "cheer" : "point"} hop={t > 16.3 ? Math.abs(Math.sin((t - 16.3) * 6)) * 60 : 0} />
      {t > 16.3 ? [0, 1, 2, 3, 4, 5].map((i) => <Sparkle key={i} x={585 + Math.cos(i * 1.05 + t) * 330} y={650 + Math.sin(i * 1.05 + t) * 260} s={2.2 * pop(t, 16.3 + i * 0.05)} r={t * 90} />) : null}
    </Forest>{t < 6 ? <Big y={300} z={150} p={pop(t, 3.9, 0.45) * kf(t, [5.6, 5.85], [1, 0])}><span style={{color: "#e4570b"}}>5</span> stops,<br />1 treasure!</Big> : null}</AbsoluteFill> : null}
    <svg width={1080} height={1920} style={{position: "absolute"}}><Confetti t={t} at={16.35} w={1080} y={1150} /></svg>
    {t > 17.3 ? <AbsoluteFill style={{translate: `${(1 - o) * 1080}px 0`}}><Forest t={t} up={110} cam={kf(t, [17.3, 24], [500, 740], lin)}><Fox t={t} x={kf(t, [17.7, 19], [1300, 845], lin)} y={1035} s={0.5} flip={t < 19} walk={kf(t, [18.8, 19.1], [1, 0])} arm={t > 19 ? "wave" : "down"} hop={t > 20.1 ? Math.abs(Math.sin((t - 20.1) * 6)) * 50 : 0} /></Forest>
      <Outro t={t} at={17.7} forty={18.4} cta={20.2} title={<><span style={{color: "#e4570b"}}>5 free</span> fox activities</>} label="Get it FREE → tap the link" />
      <div style={{position: "absolute", left: 555, top: 420, width: 215, height: 215, borderRadius: 120, background: "#e4570b", border: `8px solid ${C.navy}`, color: "#fff", display: "grid", placeItems: "center", fontFamily: "Nunito", fontWeight: 900, fontSize: 70, rotate: `${12 + 4 * Math.sin(t * 5)}deg`, scale: String(pop(t, 18.7, 0.45))}}>FREE</div></AbsoluteFill> : null}
    <Captions t={t} tm={tm} y={1465} />
  </AbsoluteFill>;
};
