/** Mascot puppet: official head art + vector body in the same style. Origin = neck, about 1150 units tall. */
import React from "react";
import {staticFile} from "remotion";
import {C, Star} from "./lib";
const Limb: React.FC<{a: [number, number]; b: [number, number]; bend: number; w?: number; paw?: number; foot?: boolean}> = ({a, b, bend, w = 66, paw = 46, foot}) => {
  const mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * bend, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * bend, d = `M${a}Q${mx} ${my} ${b[0]} ${b[1]}`;
  const p = foot ? {cx: b[0] + 14, cy: b[1], rx: paw * 1.35, ry: paw * 0.8} : {cx: b[0], cy: b[1], rx: paw, ry: paw * 0.94};
  return <g fill="none" strokeLinecap="round"><path d={d} stroke={C.navy} strokeWidth={w + 22} /><ellipse {...p} fill={C.foxOrange} stroke={C.navy} strokeWidth={11} /><path d={d} stroke={C.foxOrange} strokeWidth={w} />
    <ellipse {...p} rx={p.rx - 5} ry={p.ry - 5} fill={C.foxOrange} /><path d={`M${p.cx - 12} ${p.cy + paw * 0.75}v${-paw * 0.42}M${p.cx + 14} ${p.cy + paw * 0.75}v${-paw * 0.42}`} stroke={C.navy} strokeWidth={8} /></g>;
};
export const YellowBook: React.FC<{x: number; y: number; r?: number; s?: number}> = ({x, y, r = 0, s = 1}) => <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`} stroke={C.navy} strokeWidth={10} strokeLinejoin="round">
  <rect x={-92} y={-112} width={196} height={232} rx={16} fill="#fff8e6" /><rect x={-104} y={-120} width={196} height={232} rx={16} fill={C.book} /><path d="M-72 -118V110" /><g transform="translate(10 -4) scale(4)"><path d="M0 -15L4.2 -5 15 -4.4 6.7 2.6 9.3 13 0 7.2 -9.3 13 -6.7 2.6 -15 -4.4 -4.2 -5Z" fill="#fff3c4" strokeWidth={2} /></g></g>;
export type FoxProps = {t: number; x: number; y: number; s: number; walk?: number; arm?: "wave" | "cheer" | "down" | "point"; book?: boolean; tilt?: number; flip?: boolean; blinkAt?: number[]; hop?: number; look?: number; bookLift?: number};
export const Fox: React.FC<FoxProps> = ({t, x, y, s, walk = 0, arm = "down", book = true, tilt = 0, flip, hop = 0, bookLift = 0}) => {
  const w = t * 9.5, sw = Math.sin(w) * walk, bob = -Math.abs(Math.cos(w)) * 22 * walk + Math.sin(t * 2.6) * 4;
  const phase = t % 2.7, blink = phase > 2.45 ? Math.sin(((phase - 2.45) / 0.25) * Math.PI) : 0;
  const tail = Math.sin(t * (walk ? 9.5 : 3.4)) * (walk ? 9 : 7);
  const hand: [number, number] = arm === "wave" ? [300 + 46 * Math.sin(t * 11), -40 - 18 * Math.cos(t * 11)] : arm === "cheer" ? [295 + 12 * Math.sin(t * 14), -80 + 18 * Math.sin(t * 14)] : arm === "point" ? [330 + 8 * Math.sin(t * 5), 70] : [215 + sw * 60, 250 - Math.abs(sw) * 25];
  const legL: [number, number] = [-78 + sw * 78, 470 - Math.max(0, Math.cos(w)) * 48 * walk], legR: [number, number] = [78 - sw * 78, 470 - Math.max(0, -Math.cos(w)) * 48 * walk];
  const bx = -150, by = 215 - bookLift;
  return <g transform={`translate(${x} ${y - hop}) scale(${flip ? -s : s} ${s})`}>
    <ellipse cx={0} cy={505 + hop / s} rx={260 - hop * 0.3} ry={30} fill={C.navy} opacity={0.16} />
    <g transform={`translate(0 ${bob})`}>
      <g transform={`rotate(${tail} -90 300)`} stroke={C.navy} strokeWidth={12} strokeLinejoin="round"><path d="M-80 330C-200 390 -390 330 -400 170C-405 90 -370 20 -330 -30C-300 60 -250 70 -215 130C-185 185 -150 220 -80 240Z" fill={C.foxOrange} />
        <path d="M-398 150C-402 85 -370 20 -330 -30C-300 60 -250 70 -222 118L-262 128 -285 170 -318 132 -352 178Z" fill={C.foxCream} /></g>
      <g transform={`translate(0 ${-bob})`}><Limb a={[-78, 330 + bob]} b={legL} bend={0.05} w={78} paw={50} foot /><Limb a={[78, 330 + bob]} b={legR} bend={-0.05} w={78} paw={50} foot /></g>
      <path d="M-125 -30C-190 110 -205 300 -140 372Q0 420 140 372C205 300 190 110 125 -30Z" fill={C.foxOrange} stroke={C.navy} strokeWidth={12} />
      <path d="M-70 40C-120 160 -120 300 -78 362Q0 386 78 362C120 300 120 160 70 40Z" fill={C.foxCream} />
      {arm !== "down" ? null : <Limb a={[138, 70]} b={hand} bend={-0.15} />}
      {book ? <YellowBook x={bx - sw * 14} y={by} r={-9 + sw * 5} s={0.95} /> : null}
      <Limb a={[-138, 75]} b={book ? [-215 - sw * 14, by + 62] : arm === "cheer" ? [-295 - 12 * Math.sin(t * 14), -80 + 18 * Math.sin(t * 14 + 1)] : [-215 + sw * 60, 250 - Math.abs(sw) * 25]} bend={arm === "cheer" && !book ? -0.2 : 0.25} />
      <g transform={`rotate(${tilt + sw * 2.5 + Math.sin(t * 2.1) * 1.8} 0 0)`}>
        <image href={staticFile("brand/fox-head.png")} x={-430} y={-655} width={860} height={720} />
        {blink > 0.15 ? <g>{[-136, 124].map((cx) => <g key={cx}><ellipse cx={cx} cy={-202} rx={46} ry={67} fill="#ff7a10" /><path d={`M${cx - 36} -196Q${cx} ${-196 + 34 * blink} ${cx + 36} -196`} fill="none" stroke={C.navy} strokeWidth={12} strokeLinecap="round" /></g>)}</g> : null}
      </g>
      <g stroke={C.navy} strokeWidth={11} strokeLinejoin="round" fill={C.turq}><g transform={`rotate(${sw * 7 + 4 * Math.sin(t * 3)} 110 45)`}><path d="M118 45C170 -8 235 -2 288 12C262 62 215 92 128 70Z" /><path d="M112 60C165 85 180 130 172 172C130 168 95 130 92 78Z" /></g>
        <path d="M-175 -28Q0 72 178 -4C140 70 60 150 2 190C-60 140 -140 60 -175 -28Z" /><ellipse cx={112} cy={48} rx={36} ry={33} /></g>
      {arm !== "down" ? <Limb a={[138, 85]} b={hand} bend={arm === "point" ? -0.12 : 0.3} /> : null}
    </g>
  </g>;
};
export const Sparkle: React.FC<{x: number; y: number; s: number; r?: number}> = ({x, y, s, r = 0}) => <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}><Star /></g>;
