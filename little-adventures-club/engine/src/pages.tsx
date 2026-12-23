/** Vector redraw of the real sample pages (468 x 662 units). Text, layout and answers match the printed pages. */
import React from "react";
import {C, chaikin, loop, Pt, Star} from "./lib";
type P = {x?: number; y?: number; s?: number};
const at = ({x = 0, y = 0, s = 1}: P) => `translate(${x} ${y}) scale(${s})`;
const st = {stroke: C.ink, strokeWidth: 1.3, strokeLinejoin: "round" as const, strokeLinecap: "round" as const};
export const Leaf: React.FC<P> = (p) => <g transform={at(p)} {...st}><g transform="rotate(33)">
  <ellipse rx={10.6} ry={17} fill={C.teal} /><path d="M0 -9V23M0 3L-6 -4M0 3L6 -4M0 10L-5 4" fill="none" /></g></g>;
export const Mushroom: React.FC<P> = (p) => <g transform={at(p)} {...st}>
  <path d="M-6.5 3V13Q-6.5 17 -2.5 17H2.5Q6.5 17 6.5 13V3Z" fill={C.cream} /><ellipse cy={-6} rx={17} ry={10.8} fill={C.orange} />
  <g fill="#fff" strokeWidth={0.9}><circle cx={0} cy={-11} r={2.7} /><circle cx={-8} cy={-5.5} r={2.7} /><circle cx={8} cy={-5} r={2.7} /></g></g>;
export const Acorn: React.FC<P & {gold?: boolean}> = (p) => <g transform={at(p)} {...st}>
  <path d="M0 -9L3 -17" strokeWidth={3.2} /><path d="M-12 -3C-12.5 10 -5 17 0 17S12.5 10 12 -3Z" fill={p.gold ? C.yellow : C.orange} />
  <rect x={-15} y={-11} width={30} height={9.5} rx={4} fill={C.brown} /><path d="M-6.5 3L-5 8" stroke="#fff" strokeWidth={2} /></g>;
export const Book: React.FC<P> = (p) => <g transform={at(p)} {...st}><rect x={-15} y={-18} width={30} height={36} rx={3} fill={C.yellow} /><path d="M-10 -18V18" />
  <g transform="translate(2.5 0) scale(.62)"><Star /></g></g>;
export const Pine: React.FC<P> = (p) => <g transform={at(p)} {...st} strokeWidth={1.6}><rect x={-4.5} y={9} width={9} height={16} rx={1.5} fill={C.brown} />
  <path d="M0 -27L15 -7H10L21 11H-21L-10 -7H-15Z" fill={C.teal} /></g>;
/** small fox icon exactly as printed in the pages */
export const FoxFace: React.FC<P> = (p) => <g transform={at(p)} stroke={C.ink} strokeWidth={5} strokeLinejoin="miter">
  <path d="M-90 -40V-112L-32 -66Z M90 -40V-112L32 -66Z" fill={C.orange} /><path d="M-75 -50V-80L-52 -62Z M75 -50V-80L52 -62Z" fill={C.cream} strokeWidth={4} />
  <ellipse rx={98} ry={73} fill={C.orange} /><path d="M0 4C-28 -18 -88 -8 -89 22C-86 48 -40 66 0 47C40 66 86 48 89 22C88 -8 28 -18 0 4Z" fill={C.cream} stroke="none" />
  <g fill={C.ink} stroke="none"><ellipse cx={-39} cy={-8} rx={8.5} ry={11.5} /><ellipse cx={39} cy={-8} rx={8.5} ry={11.5} /><ellipse cy={22} rx={14} ry={10} /><circle cx={-36} cy={-11} r={3} fill="#fff" /><circle cx={36} cy={-11} r={3} fill="#fff" /></g>
  <path d="M0 30V39L10 36" fill="none" strokeWidth={3} /><rect x={-65} y={63} width={130} height={30} rx={15} fill={C.teal} /><path d="M22 85H78L69 134Z" fill={C.teal} /></g>;
const Tx: React.FC<{x: number; y: number; z: number; w?: number; c?: string; a?: "start" | "middle"; ls?: number; children: React.ReactNode; tl?: number}> = ({x, y, z, w = 700, c = C.ink, a = "middle", ls, children, tl}) =>
  <text x={x} y={y} fontSize={z} fontWeight={w} fill={c} textAnchor={a} fontFamily="Nunito" letterSpacing={ls} textLength={tl} style={{whiteSpace: "pre"}}>{children}</text>;
const Frame: React.FC<{n: number; title: string; sub: string; ins: string; foot: string; children: React.ReactNode}> = ({n, title, sub, ins, foot, children}) => <g>
  <rect width={468} height={662} fill="#fff" /><FoxFace x={51} y={70} s={0.205} />
  <Tx x={85} y={73} z={11.8} c={C.teal} a="start">Little Adventures Club</Tx><Tx x={333} y={73} z={10} w={800} c={C.teal} a="start" ls={0.3}>{`STOP   ${n}   /   5`}</Tx>
  <path d="M27 103H441" stroke={C.teal} strokeWidth={1.2} opacity={0.7} /><Tx x={234} y={142} z={26}>{title}</Tx>
  <Tx x={234} y={171} z={13.2} w={600}>{sub}</Tx><Tx x={234} y={196} z={13.6} w={800} c={C.teal}>{ins}</Tx>
  {children}<rect x={28} y={556} width={412} height={49} rx={15} fill={C.mint} /><Star x={56} y={580} s={0.93} /><Tx x={256} y={584} z={11.8}>{foot}</Tx></g>;

const X = (c: number) => 108 + c * 50.4, Y = (r: number) => 252 + r * 50.4;
const cell = (r: number, c: number): Pt => [X(c + 0.5), Y(r + 0.5)];
const H: number[][] = [[0, 0, 5], [1, 0, 1], [1, 2, 3], [1, 4, 5], [2, 1, 2], [3, 0, 1], [3, 2, 3], [4, 1, 2], [4, 4, 5], [5, 0, 5]];
const V: number[][] = [[0, 1, 5], [1, 2, 3], [1, 4, 5], [3, 0, 3], [3, 4, 5], [4, 2, 4], [5, 0, 4]];
export const MAZE_IN: Pt = [68, 278];
export const mazeSolution = chaikin([[92, 278], cell(0, 0), cell(0, 1), cell(1, 1), cell(1, 2), cell(2, 2), cell(2, 1), cell(3, 1), cell(3, 2), cell(3, 3), cell(4, 3), cell(4, 4), [376, 480]], 2);
export const mazeDead = chaikin([[92, 278], cell(0, 0), cell(0, 1), [X(2.78), Y(0.45)]], 2);
export const MazePage: React.FC<{children?: React.ReactNode; fox?: Pt; foxScale?: number; pine?: number}> = ({children, fox = MAZE_IN, foxScale = 1, pine = 1}) =>
  <Frame n={1} title="Into the woods" sub="Fox opens the little book. “Find the tall pine!”" ins="Draw a path from Fox to the tree. Stay between the lines." foot="Under the pine, Fox finds a counting game.">
    <g stroke={C.ink} strokeWidth={3.6} strokeLinecap="round">{H.map(([r, a, b], i) => <path key={i} d={`M${X(a)} ${Y(r)}H${X(b)}`} />)}{V.map(([c, a, b], i) => <path key={"v" + i} d={`M${X(c)} ${Y(a)}V${Y(b)}`} />)}</g>
    <g transform={`translate(401 504) scale(${pine}) translate(-401 -504)`}><Pine x={401} y={478} /></g>
    {children}<FoxFace x={fox[0]} y={fox[1]} s={0.236 * foxScale} /></Frame>;

const Num: React.FC<{x: number; y: number; n: number}> = ({x, y, n}) => <g><circle cx={x} cy={y} r={22.5} fill="#fff" stroke={C.ink} strokeWidth={1.3} /><Tx x={x} y={y + 8} z={22.5} w={800}>{n}</Tx></g>;
export const countAnswers = [loop(402, 271, 28), loop(289, 381, 28), loop(345, 490, 28)];
export const CountPage: React.FC<{children?: React.ReactNode; bump?: number[]}> = ({children, bump = [1, 1, 1, 1, 1]}) =>
  <Frame n={2} title="Under the pine" sub="“How many can you see?” asks Fox." ins="Count the pictures in each row. Circle the matching number." foot="Two acorns! One has a tiny letter on it.">
    {[227, 337, 446].map((y) => <rect key={y} x={32} y={y} width={403} height={87} rx={13} fill={C.cream} />)}
    {[0, 1, 2].map((i) => <Mushroom key={i} x={61 + i * 42.5} y={271} s={1.02} />)}{[0, 1, 2, 3, 4].map((i) => <Leaf key={i} x={62 + i * 42.5} y={380} s={0.96} />)}
    {[0, 1].map((i) => <Acorn key={i} x={61 + i * 42.5} y={490} s={1.02 * (bump[i] ?? 1)} />)}
    {[[2, 4, 3], [5, 3, 4], [1, 2, 3]].map((r, j) => r.map((n, i) => <Num key={j + "" + i} x={289 + i * 56.5} y={[271, 381, 490][j]} n={n} />))}{children}</Frame>;

const Items: Record<string, React.FC<P>> = {l: Leaf, m: Mushroom, a: Acorn, s: Star, b: Book};
export const Row: React.FC<{k: string; x0: number; dx: number; y: number; s?: number; q?: boolean; hide?: number}> = ({k, x0, dx, y, s = 1, q}) => <g>{[...k].map((c, i) => { const I = Items[c]; return <I key={i} x={x0 + i * dx} y={y} s={s} />; })}{q ? <Tx x={x0 + k.length * dx - 1} y={y + 8} z={24} w={800}>?</Tx> : null}</g>;
export const TRAIL: [string, string][] = [["lmlm", "ml"], ["alaal", "al"], ["llmll", "lm"]];
export const trailAnswers = [loop(411.5, 271, 34), loop(345.5, 380, 34), loop(411.5, 490, 34)];
export const TrailPage: React.FC<{children?: React.ReactNode}> = ({children}) =>
  <Frame n={4} title="Follow the trail" sub="Fox sees a pattern on each forest path." ins="Circle the picture on the right that comes next in each row." foot="At the end of the trail, Fox spots a treasure chest!">
    {TRAIL.map(([k, o], j) => { const y = [271, 380, 490][j]; return <g key={j}><rect x={27} y={y - 43} width={278} height={86} rx={11} fill={C.mint} /><Row k={k} x0={53} dx={43.5} y={y} q />
      {[...o].map((c, i) => { const I = Items[c]; return <g key={i}><circle cx={345.5 + i * 66} cy={y} r={28.5} fill="#fff" stroke={C.ink} strokeWidth={1.3} /><I x={345.5 + i * 66} y={y} /></g>; })}</g>; })}{children}</Frame>;

export const Chest: React.FC<P & {k: string}> = ({k, ...p}) => <g transform={at(p)} {...st}><rect x={-58} y={-51} width={116} height={102} rx={15} fill={C.brown} />
  <rect x={-58} y={-22} width={116} height={51} fill={C.cream} /><rect x={-9} y={-41} width={18} height={15} rx={2.5} fill={C.yellow} /><circle cy={-33.5} r={2.6} fill={C.ink} /><Row k={k} x0={-36} dx={36} y={3} s={0.9} /></g>;
export const chestAnswer = loop(234, 432, 71, 66);
export const ChestPage: React.FC<{children?: React.ReactNode; win?: number}> = ({children, win = 1}) =>
  <Frame n={5} title="The treasure chest" sub="The book says, “Only the matching chest will open.”" ins="Find the chest with the same three pictures in the same order." foot="Click! Golden acorns! Where would you plant one?">
    <Tx x={234} y={225} z={12} w={800}>Circle one chest.</Tx><rect x={103} y={241} width={262} height={80} rx={12} fill={C.mint} stroke={C.ink} strokeWidth={1.3} /><Row k="bsla" x0={140} dx={61} y={281} s={1.35} />
    <Chest x={94} y={432} k="als" /><Chest x={374} y={432} k="sal" /><Chest x={234} y={432} k="sla" s={win} />{children}</Frame>;
export const PAGE = {w: 468, h: 662};
