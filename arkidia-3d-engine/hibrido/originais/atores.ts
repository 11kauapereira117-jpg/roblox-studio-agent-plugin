// Calcula os bonecos ORIGINAIS (Universo TEL, motor animeStudio, MIT (c) Dener Fernandes) e escreve o desenho de cada um em vetor; montar.py pinta (Skia: mesma imagem do resvg, 100x mais rapido).
// O desenho nao e alterado aqui: so a direcao e as travas de seguranca. ARKIDIA_ANIME = copia do animeStudio.
// npx tsx atores.ts direcao.json saida de ate passo
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const A = process.env.ARKIDIA_ANIME!;
const de = (p: string) => import(pathToFileURL(`${A}/${p}`).href);
const N = await de("packages/core/src/index.ts");
const { actorPlacementState, placementMatrix } = await de("packages/core/src/scene/placement.ts");
const { anchorPosition } = await de("packages/core/src/scene/actorPose.ts");
const { propPlacement } = await de("packages/core/src/scene/props.ts");
const { plantSteps } = await de("series/universo-tel/src/acting/walk.ts");

/** Versoes de personagem: mesma ficha do original com o minimo mudado. */
const VERSOES: Record<string, (b: any, c: any) => any> = {
  // Lucas aos 18: o mesmo rosto, topete, mecha azul e roupa; corpo do kit adulto, magro.
  lucas18: ({ buildFromLook }, CAST) => buildFromLook({ ...CAST.lucas.look, name: "Lucas18", build: "man", tall: 0.95 }, "D", CAST.lucas.streak, "lucas18"),
  lucasKid: ({ buildFromLook }, CAST) => buildFromLook({ ...CAST.lucas.look, name: "LucasKid", build: "kid" }, "D", CAST.lucas.streak, "lucasKid"),
  // a coisa que imita o pai: o mesmo desenho, com o braco cada vez mais comprido
  ...Object.fromEntries([1.18, 1.36, 1.52].map((k, i) => [`pai_braco${i + 1}`, (B: any, CAST: any) => {
    const p = B.PROPOSALS_D, look = { ...CAST.pai.look, ...CAST.pai.detail, name: `PaiBraco${i + 1}` };
    const an = structuredClone(B.K.styledAnatomy(B.K.cartoonAnatomy(look), p.style, look));
    p.anatomy(an, look);
    an.body.arm = (an.body.arm ?? an.body.torso * .9 + an.body.hip * .34) * k; an.limbs.hand *= 1 + .16 * i;
    return { doc: B.K.cartoonCharacter(look, { style: p.style, anatomy: an }), height: 0 };
  }])),
};
/** Personagem montado: da biblioteca (biblioteca/universo_tel/ID.json, desenho congelado) ou montado agora e guardado la. */
async function montar(id: string) {
  const arq = `${process.env.ARKIDIA_ORIGINAIS}/${id}.json`;
  if (!existsSync(arq)) {
    const B = { ...await de("series/universo-tel/src/build.ts"), K: await de("packages/kit/src/index.ts"), PROPOSALS_D: (await de("series/universo-tel/src/proposals.ts")).PROPOSALS.D }, { CAST } = await de("series/universo-tel/src/looks.ts");
    const { doc, height: h0 } = VERSOES[id] ? VERSOES[id](B, CAST) : B.buildCharacter(id, "D");
    writeFileSync(`${arq}.${process.pid}`, JSON.stringify({ doc, height: h0 || (await montar("pai")).height }));
    renameSync(`${arq}.${process.pid}`, arq);
  }
  return JSON.parse(readFileSync(arq, "utf8"));
}

// TRAVA 1 (olhos): nestes angulos o original nao tem olho visivel (medido: 0 pixel). O corpo pode virar; a cabeca para no ultimo angulo seguro.
// De 50 a 77 graus so aparece um olho e a 36 o segundo sai cortado: a cabeca para em 24 graus, com os DOIS olhos inteiros (pedido do dono do canal).
const VIRADO = new Set(["profile", "q50", "q64", "q77", "side", "q112", "away", "q158", "back"]);
const CABECA = (v: string) => (VIRADO.has(v) ? "q24" : v);
export function travas(ator: any, objetos: any[], alto: number, outros: { ator: any; alto: number }[] = []): any[] {
  const r: any[] = ator.estatua ? [] : [{ at: 0, action: "play", clip: "idle", loop: true, layer: -5, fadeIn: 0 }];                  // TRAVA 4 (congelado): sempre respira por baixo de tudo
  const vista = (t: number) => ator.acoes.filter((x: any) => x.action === "pose" && x.control === "view" && x.at <= t).at(-1)?.value ?? "q24";
  let x0 = ator.x;
  for (const y0 of [...ator.acoes].sort((a: any, b: any) => a.at - b.at)) {
    const { costas, livre, ...y } = y0;
    if (y.action === "pose" && y.control === "view" && !costas) r.push({ ...y, control: "head", value: CABECA(y.value) });
    if (y.action === "walkTo") { if (!y.ease && y.plant === undefined) y.plant = true; x0 = y.x; r.push({ at: y.at, action: "play", clip: "arranque", layer: 6, blend: "additive" }); }      // TRAVA 2 (pe): o passo segue a distancia e o primeiro pe sai do chao em vez de arrastar
    // TRAVA 5 (salto da mao): mirar um objeto que a propria mao vai segurar vira circulo; mira o lugar onde ele esta pousado
    if (y.action === "reach" && y.target?.prop) { const o = objetos.find((q) => q.id === y.target.prop); y.metros = [o.x, o.y]; delete y.target; }
    // TRAVA 6 (mao na cara): alvo em cima da propria cabeca faz o braco trocar de lado; fica no peito (medido: acima de .57 da altura, colado no corpo, o braco vira)
    if (y.action === "reach" && y.metros && Math.abs(y.metros[0] - x0) < .5 && y.metros[1] > alto * .56) y.metros = [y.metros[0], alto * .56];
    // TRAVA 8 (mao tapando o rosto do outro): perto de outra pessoa a mao vai no ombro do lado de ca, nunca no rosto
    if (y.action === "reach" && y.metros) for (const o of outros) {
      const ox = o.ator.acoes.filter((q: any) => q.action === "walkTo" && q.at <= y.at).at(-1)?.x ?? o.ator.x, lado = Math.sign(ox - x0) || 1;
      if (Math.abs(y.metros[0] - ox) < .34 && y.metros[1] > o.alto * .6) y.metros = [ox - lado * .2, o.alto * .6];
    }
    // TRAVA 7 (virada seca): gira passando pela frente em vez de espelhar de um quadro para o outro
    if (y.action === "face" || (y.action === "walkTo" && y.vira)) {
      const v = vista(y.at), g = .14;
      for (const [c, w] of [["view", v], ["head", CABECA(v)]]) r.push({ at: Math.max(0, y.at - g), action: "pose", control: c, value: "front", duration: g }, { at: y.at + .02, action: "pose", control: c, value: w, duration: g });
    }
    delete y.vira;
    r.push(y);
  }
  return r;
}

const [arq, saida, sDe, sAte, sPasso] = process.argv.slice(2);
if (arq) {
  const d = JSON.parse(readFileSync(arq, "utf8"));
  const fps = d.fps, px = d.pixels ?? 2.2, S = (m: number) => m / d.escala;
  const docs: any = {}, info: any = {};
  for (const a of d.atores) if (!docs[a.ficha]) { const b = await montar(a.ficha); docs[a.ficha] = plantSteps(plantSteps(b.doc, "walk"), "run"); docs[a.ficha].clips.arranque = { duration: .24, tracks: { "ik.footF.y": [[0, 0], [.05, -9], [.13, -15], [.24, 0]] } }; info[a.ficha] = b.height; }
  for (const a of d.atores) if (a.estatua) docs[a.ficha].behaviors = (docs[a.ficha].behaviors ?? []).filter((b: any) => b.type !== "blink");   // sem piscar
  const roteiro = d.atores.flatMap((a: any) => travas(a, d.objetos ?? [], info[a.ficha] * d.escala, d.atores.filter((o: any) => o !== a).map((o: any) => ({ ator: o, alto: info[o.ficha] * d.escala }))).map((x: any) => ({ actor: a.id, ...x, ...(x.action === "walkTo" ? { x: S(x.x), ...(x.speed ? { speed: S(x.speed) } : {}) } : {}), ...(x.metros ? { target: [S(x.metros[0]), -S(x.metros[1])], metros: undefined } : {}) }))).concat(d.acoes ?? []).sort((a: any, b: any) => a.at - b.at);
  const cena = N.compileScene({
    format: "toon-scene", version: 1, width: 1080, height: 1920, fps, duration: d.quadros / fps + .2, layers: [], characters: Object.fromEntries(Object.keys(docs).map((k) => [k, k])),
    actors: d.atores.map((a: any) => ({ id: a.id, character: a.ficha, x: S(a.x), y: 0, flip: !!a.flip, holds: a.estatua ? 0 : a.holds ?? .5 })),
    props: (d.objetos ?? []).map((o: any) => ({ id: o.id, art: "<rect width='1' height='1'/>", x: S(o.x), y: -S(o.y), rotation: o.giro ?? 0 })), script: roteiro,
  }, { characters: docs });
  mkdirSync(saida, { recursive: true });
  const cfg = Object.fromEntries(d.atores.map((a: any) => [a.id, a])), ROSTO = /^(eye[sA-Z]|pupils|lids|brows|mouth|tongue|teeth|nose|over|jaw(?!Shade)|fx)/;
  const OLHO = /-(eye(s|[A-Z]_)|pupils)/;
  for (let f = +sDe; f <= +sAte; f += +(sPasso ?? 1)) {
    const t = (f - 1) / fps, linha: any = { f, atores: {}, objetos: {} }, poses = new Map();
    for (const a of cena.actors) {
      const pose = N.actorPose(cena, a, t), p = actorPlacementState(a, t); poses.set(a.id, pose);
      const m = [...placementMatrix(p)]; const x = m[4], y = m[5]; m[4] = 0; m[5] = 0;
      const seg = (cena.props as any[]).filter((q) => q.grabs.some((g: any) => g.actor === a.id && t >= g.start && t < g.end));
      const maos = new Set(seg.flatMap((q) => q.grabs.filter((g: any) => g.actor === a.id && t >= g.start && t < g.end).map((g: any) => a.rig.anchors[g.anchor]?.bone)));
      const daMao = new Set(a.rig.parts.filter((q: any) => maos.has(q.bone)).map((q: any) => q.id));
      const nos = (so: (id: string) => boolean) => N.renderCharacter(a.rig, pose, "r-", (id: string) => id !== "shadow" && so(id) && !(t >= (cfg[a.id].semRosto ?? 1e9) && ROSTO.test(id)));
      const xs = pose.world.map((w: any) => m[0] * w[4] + m[2] * w[5]), ys = pose.world.map((w: any) => m[1] * w[4] + m[3] * w[5]);
      const x0 = Math.floor((Math.min(...xs) - 90) / 10) * 10, y0 = Math.floor((Math.min(...ys) - 130) / 10) * 10;
      const cx = [x0, y0, Math.ceil((Math.max(...xs) + 90 - x0) / 50) * 50, Math.ceil((Math.max(...ys) + 45 - y0) / 50) * 50];
      const h = pose.world[a.rig.bones.findIndex((q: any) => q.id === "head")], rosto = [m[0] * h[4] + m[2] * h[5] - 110, m[1] * h[4] + m[3] * h[5] - 170, 220, 220];
      const svg = (l: any[]) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${cx.join(" ")}"><defs>${cena.defs}</defs><g transform="matrix(${m.join(",")})">${l.map((q) => (OLHO.test(q.key) ? `<!--o-->${N.nodeToString(q)}<!--/o-->` : N.nodeToString(q))).join("")}</g></svg>`;
      const todos = nos(() => true);
      writeFileSync(`${saida}/${a.id}_${String(f).padStart(5, "0")}.svg`, svg(daMao.size ? nos((id) => !daMao.has(id)) : todos));
      if (daMao.size) writeFileSync(`${saida}/${a.id}_${String(f).padStart(5, "0")}_mao.svg`, svg(nos((id) => daMao.has(id))));
      const olhosDe = [...new Set(todos.map((q: any) => /^r-eye(s|[A-Z])(~?)(_|$)/.exec(q.key)?.[1]).filter(Boolean))];                  // F, H, T = frente, 12 e 24 graus: dois olhos inteiros
      const osso: any = {};
      for (let i = 0; i < a.rig.bones.length; i++) { const w = pose.world[i], n = a.rig.bones[i].id; if (/^(arm|leg|hand|foot|head|body|neck)/.test(n)) osso[n] = [m[0] * w[4] + m[2] * w[5] + x, m[1] * w[4] + m[3] * w[5] + y, Math.hypot(w[0], w[1]), Math.hypot(w[2], w[3])].map((q) => +q.toFixed(2)); }
      const anc: any = {}; for (const n of ["hand", "handB", "head"]) anc[n] = anchorPosition(cena, a.id, n, t).map((q: number) => +q.toFixed(2));
      linha.atores[a.id] = { x, y, caixa: cx, rosto, op: p.opacity, flip: m[0] < 0, olhosDe, mao: daMao.size > 0, segura: seg.map((q) => q.id), osso, anc };
    }
    for (const q of cena.props) { const p = propPlacement(cena, q, t, poses); const g = q.grabs.find((g: any) => t >= g.start && t < g.end); linha.objetos[q.id] = { x: p.x, y: p.y, giro: p.rotation, flip: p.flip, dono: g?.actor ?? null, ancora: g?.anchor ?? null }; }
    writeFileSync(`${saida}/q_${String(f).padStart(5, "0")}.json`, JSON.stringify(linha));
  }
  writeFileSync(`${saida}/caixa.json`, JSON.stringify({ px, altura: info }));
}
