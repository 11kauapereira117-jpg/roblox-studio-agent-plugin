import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {along, C, chaikin, Confetti, FPS, Ink, kf, pop} from "./lib";
import {Fox, Sparkle} from "./fox";
import {MazePage, mazeDead, mazeSolution, MAZE_IN} from "./pages";
import {Big, Captions, Crayon, Desk, Forest, Outro, Sheet, Track} from "./world";
import tm from "./timing-can-you-help-fox.json";
void chaikin;
export const MazeVideo: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const inP = kf(t, [2.9, 3.6], [0, 1]), out = kf(t, [18.3, 18.95], [0, 1]);
  const dead = kf(t, [5.2, 6.9], [0, 1]), erase = kf(t, [8.3, 8.9], [1, 0]), sol = kf(t, [13.5, 16.4], [0, 1], (n) => n);
  const ride = kf(t, [14.0, 16.65], [0, 1], (n) => n), fp = ride > 0 ? along(mazeSolution, ride).tip : MAZE_IN;
  const hop = t > 16.6 ? Math.abs(Math.sin((t - 16.6) * 8)) * 9 * Math.exp(-(t - 16.6) * 0.8) : 0;
  const tip = along(mazeSolution, sol).tip;
  // camera over the table, in page units: centre + zoom + roll
  const S = [3, 3.8, 5.0, 6.8, 8.6, 9.6, 13.2, 14, 15.2, 16.3, 17.2, 18.6];
  const zoom = kf(t, S, [1.5, 1.95, 2.3, 2.5, 2.5, 2.25, 2.25, 2.55, 2.62, 2.55, 2.1, 2.0]);
  const cx = kf(t, S, [234, 236, 226, 230, 232, 236, 236, 226, 234, 244, 236, 234]) + Math.sin(t * 0.9) * 3;
  const cy = kf(t, S, [420, 340, 330, 320, 320, 350, 350, 330, 380, 400, 370, 360]) + Math.cos(t * 0.7) * 3;
  const roll = kf(t, S, [-9, -3, -2, 1.5, 1.5, 0, 0, -2, 1, 2.5, 0, -2]);
  const tiltX = kf(t, [2.9, 4.4, 9, 9.8], [38, 14, 12, 4]);
  const shake = t > 7.2 && t < 7.7 ? Math.sin(t * 70) * 9 * (7.7 - t) * 2 : 0;
  const cd = t > 10.8 && t < 13.45 ? 3 - Math.floor((t - 10.8) / 0.9) : 0;
  const fx = kf(t, [0, 1.6], [90, 470], (n) => n);
  return <AbsoluteFill style={{background: "#edc592", overflow: "hidden"}}><Track id="can-you-help-fox" />
    {t < 3.7 ? <AbsoluteFill style={{scale: String(kf(t, [2.6, 3.6], [1, 1.35]))}}><Forest t={t} cam={kf(t, [0, 2.2], [0, 330])}>
      <Fox t={t} x={fx} y={1195} s={0.62} walk={kf(t, [1.35, 1.75], [1, 0])} arm={t > 1.7 ? "point" : "down"} tilt={kf(t, [1.6, 2], [0, 9])} />
      {[0, 1, 2].map((i) => <text key={i} x={690 + i * 95} y={830 - i * 60 + 10 * Math.sin(t * 5 + i)} fontFamily="Nunito" fontWeight={900} fontSize={150 * pop(t, 1.7 + i * 0.14)} fill={["#e4570b", C.teal, C.yellow][i]} stroke={C.navy} strokeWidth={6} transform={`rotate(${8 + i * 7} ${690 + i * 95} 800)`}>?</text>)}
    </Forest><Big y={215} z={150} p={0.9 + 0.1 * pop(t, 0.05, 0.4)}>Can <span style={{color: "#e4570b"}}>YOU</span><br />help Fox?</Big></AbsoluteFill> : null}
    {inP > 0 && out < 1 ? <AbsoluteFill style={{perspective: 2200, translate: `${-out * 1200 + shake}px ${(1 - inP) * 2000}px`, rotate: `${(1 - inP) * 12 - out * 8}deg`}}>
      <div style={{position: "absolute", left: 540, top: 820, width: 0, height: 0, transform: `rotateX(${tiltX}deg) rotateZ(${roll}deg) scale(${zoom})`}}><div style={{position: "absolute", left: -cx, top: -cy}}>
        <Desk w={468} h={662}><Crayon x={-170} y={250} r={62} c={C.orange} s={0.5} /><Crayon x={520} y={90} r={105} c={C.turq} s={0.5} /><Crayon x={545} y={420} r={80} c={C.yellow} s={0.5} />
          <Sheet x={0} y={0} s={1}><MazePage fox={[fp[0], fp[1] - hop]} foxScale={ride > 0 && ride < 1 ? 0.72 : t > 16.6 ? 0.95 : 1 + 0.12 * Math.max(0, Math.sin((t - 3.8) * 6)) * kf(t, [3.8, 4, 5, 5.2], [0, 1, 1, 0])} pine={1 + 0.2 * Math.max(0, Math.sin((t - 16.6) * 7)) * kf(t, [16.6, 16.8, 18], [0, 1, 0])}>
            <Ink p={mazeDead} f={t < 5.2 ? 0 : dead} color="#ff8f86" o={erase} pencil={t < 8.3} />{dead >= 1 && t < 8.6 ? <g transform={`translate(249 276) scale(${pop(t, 7.15, 0.4)})`} stroke="#e23b2e" strokeWidth={8} strokeLinecap="round"><path d="M-13 -13L13 13M13 -13L-13 13" /></g> : null}
            <Ink p={mazeSolution} f={sol} w={8} pencil={false} />
          </MazePage></Sheet>
          {/* pencil on top of everything so it never clips under the riding fox */}
          {sol > 0 && sol < 1 ? <Ink p={[tip, [tip[0] + 0.01, tip[1]]]} f={0.5} w={8} /> : null}
          {t > 16.5 ? [0, 1, 2, 3, 4, 5].map((i) => { const a = i * 1.05 + t, r = 40 + 26 * pop(t, 16.6); return <Sparkle key={i} x={390 + Math.cos(a) * r} y={474 + Math.sin(a) * r} s={0.55 * pop(t, 16.55 + i * 0.05)} r={t * 90} />; }) : null}
        </Desk></div></div></AbsoluteFill> : null}
    {t > 9.2 && t < 13.5 ? <Big y={125} z={70} bg={C.turq} p={pop(t, 9.4, 0.4) * kf(t, [13.2, 13.45], [1, 0])}>Trace it with your finger!</Big> : null}
    {cd ? <div style={{position: "absolute", left: 440, top: 1220, width: 200, height: 200, borderRadius: 100, background: C.yellow, border: `9px solid ${C.navy}`, display: "grid", placeItems: "center", fontFamily: "Nunito", fontWeight: 900, fontSize: 130, color: C.navy, scale: String(0.7 + 0.3 * pop(t, 10.8 + (3 - cd) * 0.9, 0.35))}}>{cd}</div> : null}
    {t > 16.4 && t < 18.9 ? <svg width={1080} height={1920} style={{position: "absolute", translate: `${-out * 1200}px 0`}}><Fox t={t} x={560} y={kf(t, [16.4, 16.9], [2500, 1450])} s={0.56} arm="cheer" book={false} hop={Math.abs(Math.sin((t - 16.9) * 6)) * 60} /></svg> : null}
    <svg width={1080} height={1920} style={{position: "absolute"}}><Confetti t={t} at={16.55} w={1080} y={1100} /></svg>
    {t > 18.3 ? <AbsoluteFill style={{translate: `${(1 - out) * 1080}px 0`}}><Forest t={t} up={110} cam={kf(t, [18.3, 25.5], [500, 760], (n) => n)}><Fox t={t} x={kf(t, [18.8, 20], [1300, 845], (n) => n)} y={1035} s={0.5} flip={t < 20} walk={kf(t, [19.8, 20.1], [1, 0])} arm={t > 20 ? "wave" : "down"} hop={t > 22.1 ? Math.abs(Math.sin((t - 22.1) * 6)) * 50 : 0} /></Forest><Outro t={t} at={18.7} forty={19.7} cta={22.15} /></AbsoluteFill> : null}
    <Captions t={t} tm={tm} y={t < 3.65 ? 1400 : 1465} />
  </AbsoluteFill>;
};
