import React from "react";
import {Easing, interpolate, staticFile} from "remotion";
import {loadFont} from "@remotion/fonts";
export const FPS = 30;
for (const w of ["600", "700", "800", "900"]) loadFont({family: "Nunito", url: staticFile(`fonts/nunito-latin-${w}-normal.woff2`), weight: w});

/** Permanent brand palette. "page*" = printed pages, the rest = mascot & scenes. */
export const C = {
  cream: "#fff2db", mint: "#e4f4ed", teal: "#088780", ink: "#163b3f", orange: "#ff873b", yellow: "#ffcc48", brown: "#a55938",
  foxOrange: "#ff7d12", foxCream: "#fdeed0", navy: "#0a1b36", turq: "#2fe0d4", book: "#ffc311",
};
export type Pt = [number, number];
export const ease = Easing.bezier(0.45, 0, 0.2, 1);
/** clamp-interpolate in seconds */
export const kf = (t: number, ts: number[], vs: number[], e: (n: number) => number = ease) =>
  interpolate(t, ts, vs, {extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e});
/** springy 0->1 */
export const pop = (t: number, at: number, d = 0.5) => {
  const x = Math.max(0, (t - at) / d);
  return x <= 0 ? 0 : 1 - Math.exp(-6 * x) * Math.cos(7.5 * x);
};
export const chaikin = (p: Pt[], n = 3): Pt[] => {
  for (let k = 0; k < n; k++) {
    const q: Pt[] = [p[0]];
    for (let i = 0; i < p.length - 1; i++) {
      const [a, b] = [p[i], p[i + 1]];
      q.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]);
    }
    q.push(p[p.length - 1]);
    p = q;
  }
  return p;
};
export const along = (p: Pt[], f: number): {pts: Pt[]; tip: Pt} => {
  const seg = p.slice(1).map((b, i) => Math.hypot(b[0] - p[i][0], b[1] - p[i][1]));
  let left = seg.reduce((a, b) => a + b, 0) * Math.max(0, Math.min(1, f));
  const out: Pt[] = [p[0]];
  for (let i = 0; i < seg.length; i++) {
    if (left >= seg[i]) { out.push(p[i + 1]); left -= seg[i]; continue; }
    const k = seg[i] ? left / seg[i] : 0;
    out.push([p[i][0] + (p[i + 1][0] - p[i][0]) * k, p[i][1] + (p[i + 1][1] - p[i][1]) * k]);
    break;
  }
  return {pts: out, tip: out[out.length - 1]};
};
/** hand-drawn circle, slightly open and overshooting */
export const loop = (cx: number, cy: number, rx: number, ry = rx): Pt[] =>
  Array.from({length: 60}, (_, i) => {
    const a = -2 + (i / 59) * Math.PI * 2.16, k = 1 + 0.05 * Math.sin(i / 9) + i / 900;
    return [cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k] as Pt;
  });
export const str = (p: Pt[]) => p.map((q) => q.map((n) => n.toFixed(2)).join(",")).join(" ");

export const Pencil: React.FC<{x: number; y: number; s?: number; rot?: number; lift?: number}> = ({x, y, s = 1, rot = 0, lift = 0}) => (
  <g transform={`translate(${x} ${y})`}>
    <g transform={`translate(${10 + lift * 0.5} ${8 + lift * 0.5}) rotate(${38 + rot}) scale(${s})`} opacity={0.16}><rect x={-9} y={-190} width={18} height={180} rx={6} fill="#000" /></g>
    <g transform={`translate(0 ${-lift}) rotate(${32 + rot}) scale(${s})`} stroke={C.ink} strokeWidth={2} strokeLinejoin="round">
      <path d="M0 0L-10 -28H10Z" fill="#f6d9ae" /><path d="M0 0L-3.6 -10H3.6Z" fill={C.ink} />
      <rect x={-10} y={-168} width={20} height={140} fill={C.turq} /><path d="M-3.5 -168V-28M3.5 -168V-28" strokeWidth={1.2} opacity={0.45} />
      <rect x={-10} y={-180} width={20} height={12} fill="#dfe5e6" /><path d="M-10 -180V-192Q-10 -199 0 -199T10 -192V-180Z" fill="#ff8f86" />
    </g>
  </g>
);
export const Ink: React.FC<{p: Pt[]; f: number; color?: string; w?: number; pencil?: boolean; ps?: number; o?: number}> = ({p, f, color = C.orange, w = 6, pencil = true, ps = 0.62, o = 1}) => {
  if (f <= 0) return null;
  const {pts, tip} = along(p, f);
  return <g>
    <polyline points={str(pts)} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" opacity={0.92 * o} />
    {pencil && f < 1 ? <Pencil x={tip[0]} y={tip[1]} s={ps} rot={4 * Math.sin(tip[0] / 6 + tip[1] / 9)} /> : null}
  </g>;
};
export const Confetti: React.FC<{t: number; at: number; w: number; y?: number; n?: number}> = ({t, at, w, y = 700, n = 60}) => {
  const d = t - at; if (d < 0 || d > 3) return null;
  return <g>{Array.from({length: n}, (_, i) => {
    const r = (k: number) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5; return v - Math.floor(v); };
    const x = w / 2 + (r(1) - 0.5) * w * 1.3 * (1 - Math.exp(-3 * d)), yy = y - (500 + 700 * r(2)) * (1 - Math.exp(-3 * d)) + 420 * d * d;
    const col = [C.orange, C.yellow, C.turq, "#ff8f86", C.teal][i % 5];
    return <g key={i} transform={`translate(${x} ${yy}) rotate(${r(3) * 360 + d * 300 * (r(4) - 0.5)}) scale(${1 + r(5)} ${(1 + r(5)) * Math.cos(d * 7 + i)})`}>
      {i % 3 ? <rect x={-9} y={-6} width={18} height={12} rx={2} fill={col} /> : <Star s={0.7} />}</g>;
  })}</g>;
};
export const Star: React.FC<{x?: number; y?: number; s?: number; fill?: string}> = ({x = 0, y = 0, s = 1, fill = C.yellow}) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M0 -15L4.2 -5 15 -4.4 6.7 2.6 9.3 13 0 7.2 -9.3 13 -6.7 2.6 -15 -4.4 -4.2 -5Z" fill={fill} stroke={C.ink} strokeWidth={1.3} strokeLinejoin="round" />
);
