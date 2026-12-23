import React from "react";
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from "remotion";
import {along, C, Confetti, FPS, Ink, kf, Pencil, pop, Pt} from "./lib";
import {Fox, YellowBook} from "./fox";
import {chestAnswer, ChestPage, countAnswers, CountPage, MazePage, mazeSolution, MAZE_IN, trailAnswers, TrailPage} from "./pages";
import {Big, Captions, Crayon, Desk, Forest, Outro, Sheet, Track} from "./world";
import tm from "./timing-screen-free-adventure.json";
const Page: React.FC<{children: React.ReactNode}> = ({children}) => <svg viewBox="0 0 468 662" style={{position: "absolute", inset: 0, width: "100%", height: "100%", background: "#fff"}}>{children}</svg>;

const Room: React.FC<{t: number}> = ({t}) => {
  const drop = kf(t, [3.2, 3.8], [0, 1], (n) => n * n), up = pop(t, 1.45, 0.6);
  const notif = [0.6, 1.3, 2.0];
  return <AbsoluteFill style={{background: "#bfe9e0", scale: String(kf(t, [0, 4.3], [1.08, 1]))}}><svg width={1080} height={1920}>
    <rect width={1080} height={1400} fill="#c9eee5" />{Array.from({length: 7}, (_, i) => <rect key={i} x={i * 180} width={90} height={1400} fill="#bfe9e0" />)}
    <Fox t={t} x={540} y={1180 + (1 - up) * 950 - drop * 90} s={0.86} book={false} arm={t > 3.3 ? "cheer" : "down"} tilt={t < 3.2 && t > 1.9 ? 6 * Math.sin((t - 1.9) * 9) : 0} />
    {t > 3.35 ? <YellowBook x={540} y={1330 - 60 * pop(t, 3.4)} r={4 * Math.sin(t * 6)} s={1.25 * pop(t, 3.35, 0.4)} /> : null}
    <path d="M-10 1560H1090V1920H-10Z" fill="#e9bd86" stroke={C.navy} strokeWidth={10} /><path d="M0 1640H1080M0 1780H1080" stroke="#d2a06a" strokeWidth={6} />
    <g transform={`translate(${540 + drop * 1000} ${1130 + drop * 260}) rotate(${-3 + 2 * Math.sin(t * 2) + drop * 70}) scale(1.02)`}><rect x={-410} y={-300} width={820} height={620} rx={54} fill={C.navy} /><rect x={-370} y={-262} width={740} height={540} rx={22} fill="#7a5cff" />
      <rect x={-370} y={-262 + ((t * 260) % 540)} width={740} height={70} fill="#fff" opacity={0.12} />
      {Array.from({length: 8}, (_, i) => <rect key={i} x={-330 + (i % 4) * 172} y={-190 + Math.floor(i / 4) * 210} width={142} height={142} rx={34} fill={["#ff5f7a", "#ffc311", "#39d98a", "#3fa9ff"][(i + Math.floor(t * 5)) % 4]} />)}
      <path d="M-34 -48L52 6 -34 60Z" fill="#fff" stroke="#fff" strokeWidth={14} strokeLinejoin="round" opacity={0.95} />
      {notif.map((n, i) => <g key={i} transform={`translate(${-250 + i * 250} -300) scale(${pop(t, n, 0.35)}) rotate(${10 * Math.sin(t * 22)})`}><circle r={52} fill="#ff3b30" stroke="#fff" strokeWidth={8} /><text textAnchor="middle" y={22} fontFamily="Nunito" fontWeight={900} fontSize={64} fill="#fff">{[9, 24, 57][i]}</text></g>)}</g>
  </svg>{t < 3.25 ? <Big y={215} z={128} p={0.9 + 0.1 * pop(t, 0.05, 0.4)}>Too much<br /><span style={{color: "#e4570b"}}>screen time?</span></Big> : <Big y={250} z={128} p={pop(t, 3.4, 0.4)}>Try <span style={{color: "#e4570b"}}>this!</span></Big>}</AbsoluteFill>;
};
const Printer: React.FC<{t: number}> = ({t}) => {
  const feed = kf(t, [4.4, 6.5], [0, 1], (n) => n), step = feed + 0.012 * Math.sin(t * 40) * (feed < 1 ? 1 : 0);
  return <AbsoluteFill style={{background: "#fff2db", scale: String(kf(t, [4.0, 6.7], [1, 1.12])), transformOrigin: "50% 55%"}}><svg width={1080} height={1920}>
    <rect width={1080} height={1920} fill="#ffe3b0" /><circle cx={540} cy={820} r={620} fill="#fff2db" /><rect y={1180} width={1080} height={740} fill="#e9bd86" /><path d="M0 1180H1080" stroke={C.navy} strokeWidth={10} />
    <g transform={`translate(540 ${640 + (feed < 1 ? 3 * Math.sin(t * 60) : 0)})`} stroke={C.navy} strokeWidth={11} strokeLinejoin="round"><path d="M-230 -160L-200 -400H200L230 -160Z" fill="#fff" /><rect x={-400} y={-180} width={800} height={330} rx={56} fill={C.turq} /><rect x={-400} y={20} width={800} height={130} rx={40} fill="#19b9ae" /><circle cx={310} cy={-100} r={26} fill={Math.sin(t * 16) > 0 ? "#7dff9b" : "#2f8f5b"} /><rect x={-320} y={76} width={640} height={34} rx={17} fill={C.navy} /></g>
  </svg>
    <div style={{position: "absolute", left: 260, top: 735, width: 560, height: 800, overflow: "hidden"}}><div style={{position: "absolute", left: 10, top: -760 + step * 770, width: 540, height: 720, boxShadow: "0 0 0 5px #0a1b36"}}><Img src={staticFile("brand/cover.png")} style={{width: "100%", height: "100%"}} /></div></div>
    <svg width={1080} height={1920} style={{position: "absolute"}}><Pencil x={kf(t, [5.2, 5.8], [1300, 900])} y={1330 + 10 * Math.sin(t * 6)} s={2.6} rot={14 * Math.sin(t * 5)} /></svg></AbsoluteFill>;
};
const Opening: React.FC<{t: number}> = ({t}) => {
  const flip = (a: number) => kf(t, [a, a + 0.85], [0, -172]);
  const leaves = [{a: 7.0, f: <Img src={staticFile("brand/cover.png")} style={{width: "100%", height: "100%"}} />, z: 5}, {a: 7.65, f: <Page><MazePage /></Page>, z: 4}, {a: 8.25, f: <Page><CountPage /></Page>, z: 3}, {a: 8.85, f: <Page><TrailPage /></Page>, z: 2}];
  const z = kf(t, [6.6, 7.4, 9.7, 10.1], [1.0, 0.9, 0.98, 2.2]);
  return <AbsoluteFill style={{overflow: "hidden", perspective: 2400}}><div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translate(${kf(t, [7, 7.9], [0, 215])}px, ${kf(t, [9.7, 10.1], [0, 300])}px) rotateX(${kf(t, [6.6, 9], [34, 20])}deg) rotateZ(${kf(t, [6.6, 9.8], [-7, 3])}deg) scale(${z})`}}>
    <div style={{position: "absolute", left: -900, top: -700}}><Desk><Crayon x={600} y={2050} r={-24} c={C.orange} /><Crayon x={2020} y={1900} r={58} c={C.turq} /><Crayon x={2150} y={850} r={105} c={C.yellow} /></Desk></div>
    <div style={{position: "absolute", left: 215, top: 420, width: 650, height: 920, transformStyle: "preserve-3d"}}>
      <div style={{position: "absolute", inset: 0, boxShadow: "20px 26px 50px #5b351266, 0 0 0 4px #0a1b3622", transform: "translateZ(1px)"}}><Page><ChestPage /></Page></div>
      {leaves.map(({a, f, z: k}, i) => { const r = flip(a); return <div key={i} style={{position: "absolute", inset: 0, transformOrigin: "0 50%", transformStyle: "preserve-3d", transform: `translateZ(${(r < -90 ? 7 - k : k) * 3}px) rotateY(${r}deg) skewY(${2.5 * Math.sin((r / 172) * Math.PI)}deg)`}}>
        <div style={{position: "absolute", inset: 0, backfaceVisibility: "hidden", background: "#fff", boxShadow: "0 0 0 2px #0a1b3622"}}>{f}<div style={{position: "absolute", inset: 0, background: "#000", opacity: 0.25 * Math.sin((Math.min(90, -r) / 180) * Math.PI)}} /></div>
        <div style={{position: "absolute", inset: 0, backfaceVisibility: "hidden", transform: "rotateY(180deg)", background: "linear-gradient(90deg,#fffaf0 80%,#eadfc8)", boxShadow: "0 0 0 2px #0a1b3622"}} /></div>; })}
    </div></div></AbsoluteFill>;
};
const POS: {x: number; y: number; r: number}[] = [{x: 150, y: 150, r: -4}, {x: 1300, y: 260, r: 5}, {x: 1350, y: 1750, r: -4}, {x: 160, y: 1700, r: 4}];
const PS = 2, foc: Pt[] = [[234, 385], [234, 440], [234, 390], [234, 400]];
const Table: React.FC<{t: number}> = ({t}) => {
  const c = POS.map(({x, y, r}, i) => { const a = (r * Math.PI) / 180, [u, v] = foc[i].map((n) => n * PS); return [x + u * Math.cos(a) - v * Math.sin(a), y + u * Math.sin(a) + v * Math.cos(a)]; });
  const K = [9.7, 12.0, 12.5, 14.2, 14.7, 16.4, 16.9, 19.4], id = [0, 0, 1, 1, 2, 2, 3, 3];
  const x = kf(t, K, id.map((i, j) => c[i][0] + (j % 2 ? 22 : -22))), y = kf(t, K, id.map((i, j) => c[i][1] + (j % 2 ? 14 : -14))), rot = kf(t, K, id.map((i) => -POS[i].r * 0.75));
  const hopz = [12.25, 14.45, 16.65].reduce((a, m) => a + Math.exp(-(((t - m) / 0.2) ** 2)), 0), z = (1.08 + 0.05 * Math.sin(t)) * (1 - 0.3 * hopz) * kf(t, [9.7, 10.4], [0.6, 1]);
  const mz = kf(t, [10.35, 11.95], [0, 1], (n) => n), cn = kf(t, [12.9, 13.6], [0, 1]), tr = [15.0, 15.4, 15.8].map((a) => kf(t, [a, a + 0.38], [0, 1])), ch = kf(t, [17.4, 18.3], [0, 1]);
  const fox = mz > 0.12 ? along(mazeSolution, (mz - 0.12) / 0.88).tip : MAZE_IN;
  return <AbsoluteFill style={{overflow: "hidden", background: "#edc592"}}><div style={{position: "absolute", left: 540, top: 800, transform: `rotate(${rot}deg) scale(${z})`}}><div style={{position: "absolute", left: -x, top: -y}}><Desk>
    <Crayon x={1150} y={120} r={80} c={C.orange} s={1.1} /><Crayon x={1160} y={1450} r={20} c={C.yellow} s={1.1} /><Crayon x={300} y={1600} r={-8} c={C.turq} s={1.1} /><Crayon x={2380} y={1500} r={60} c="#ff8f86" s={1.1} />
    <Sheet {...POS[0]} s={PS}><MazePage fox={mz >= 1 ? [376, 474] : fox} foxScale={mz > 0 ? 0.72 : 1}><Ink p={mazeSolution} f={mz} w={8} ps={0.7} /></MazePage></Sheet>
    <Sheet {...POS[1]} s={PS}><CountPage bump={[0, 1].map((i) => 1 + 0.4 * Math.exp(-(((t - 12.75 - i * 0.28) / 0.12) ** 2)))}><Ink p={countAnswers[0]} f={1} w={4} /><Ink p={countAnswers[1]} f={1} w={4} /><Ink p={countAnswers[2]} f={cn} w={4.5} ps={0.7} /></CountPage></Sheet>
    <Sheet {...POS[2]} s={PS}><TrailPage>{tr.map((f, i) => <Ink key={i} p={trailAnswers[i]} f={f} w={4.5} ps={0.7} />)}</TrailPage></Sheet>
    <Sheet {...POS[3]} s={PS}><ChestPage win={1 + 0.13 * pop(t, 18.35, 0.4) * kf(t, [18.4, 19.3], [1, 0])}><Ink p={chestAnswer} f={ch} w={5} ps={0.7} /></ChestPage></Sheet>
  </Desk></div></div><svg width={1080} height={1920} style={{position: "absolute"}}><Confetti t={t} at={18.4} w={1080} y={1100} n={46} /></svg></AbsoluteFill>;
};
export const ScreenFreeVideo: React.FC = () => {
  const t = useCurrentFrame() / FPS, a = kf(t, [4.0, 4.35], [0, 1]), b = kf(t, [6.45, 6.8], [0, 1]), o = kf(t, [19.25, 19.75], [0, 1]);
  return <AbsoluteFill style={{background: C.cream, overflow: "hidden"}}><Track id="screen-free-adventure" />
    {t < 4.4 ? <AbsoluteFill style={{translate: `${-a * 1080}px 0`}}><Room t={t} /></AbsoluteFill> : null}
    {t > 3.95 && t < 6.85 ? <AbsoluteFill style={{translate: `${(1 - a) * 1080}px ${-b * 1920}px`}}><Printer t={t} /></AbsoluteFill> : null}
    {t > 6.4 && t < 10.1 ? <AbsoluteFill style={{translate: `0 ${(1 - b) * 1920}px`}}><Opening t={t} /></AbsoluteFill> : null}
    {t > 9.7 && t < 19.8 ? <AbsoluteFill style={{opacity: kf(t, [9.88, 10.06], [0, 1])}}><Table t={t} /></AbsoluteFill> : null}
    {t > 19.2 ? <AbsoluteFill style={{translate: `0 ${(1 - o) * 1920}px`}}><Forest t={t} up={110} cam={kf(t, [19, 28], [300, 640], (n) => n)}><Fox t={t} x={kf(t, [19.7, 21], [1300, 845], (n) => n)} y={1035} s={0.5} flip={t < 21} walk={kf(t, [20.8, 21.1], [1, 0])} arm={t > 21 ? "wave" : "down"} hop={t > 25.1 ? Math.abs(Math.sin((t - 25.1) * 6)) * 50 : 0} /></Forest><Outro t={t} at={19.7} forty={21.7} cta={25.1} /></AbsoluteFill> : null}
    <Captions t={t} tm={tm} y={1465} />
  </AbsoluteFill>;
};
