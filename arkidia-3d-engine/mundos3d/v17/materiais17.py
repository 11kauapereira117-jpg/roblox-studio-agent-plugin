"""materiais17.py PASTA_DO_PROJETO : soma ao projeto os panos novos, o rosto com olho grande, curativo e carimbo na testa, e a expressao "pensando"."""
import re, sys
P = sys.argv[1]; s = open(P + "/materiais.gd").read()
base = re.search(r'\t"pele15": "(.*?)",\n', s).group(1); miolo = "c *= .985+.03*gr;"; assert miolo in base
def pano(corpo, rug, esp): return re.sub(r"ROUGHNESS = [\d.]+", f"ROUGHNESS = {rug}", re.sub(r"SPECULAR = [\d.]+", f"SPECULAR = {esp}", base.replace(miolo, corpo)))
TRAMA = "vec2 tr = r.xy*vec2(330.,330.)+r.z*330.; float fw = fwidth(tr.x)+fwidth(tr.y); c *= 1.+.07*sin(tr.x)*sin(tr.y)*smoothstep(1.9,.6,fw); "      # trama fina: some sozinha de longe, sem cintilar
novos = {"pano17": pano(TRAMA + "c *= .95+.07*gr; c *= .93+.13*mc; ", .90, .16),
         "fofa17": pano("float ru = texture(ruido, vec2(r.x*.55+r.z*.4, r.y*1.5)).r; c *= .96+.08*ru; c = pow(c, vec3(1.08,1.10,1.25))*vec3(1.16,1.10,.90); ", .50, .34)}
i = s.index('\t"rosto5": '); f = s.index('\n\t"', i) + 1; r = s[i:f]
def t(a, b):
    global r
    assert a in r, a[:80]; r = r.replace(a, b)
t("uniform float alt = 1.13;", "uniform float alt = 1.13; uniform float olhao = 0.; uniform float curativo = 0.; uniform sampler2D carimbo: filter_linear_mipmap, repeat_disable; uniform vec2 datas = vec2(-1.); uniform float troca = 1.; uniform float aceso = 0.;")
t("vec2 p = vec2(UV.x/esc, (UV.y-alt)/esc - .27); if (UV2.x < -.07 && abs(p.x) < .215 && abs(p.y) < .21) {", "vec2 p0 = vec2(UV.x/esc, (UV.y-alt)/esc - .27); vec2 p = p0+vec2(0.,.054); float tinta_ = 0.; if (UV2.x < -.05 && abs(p0.x) < .245 && abs(p0.y) < .262) {")
t("float gr = 0.; vec2 q = p - vec2(s*.080, .018);", "float gr = olhao; vec2 q = p - vec2(s*mix(.080,.092,gr), mix(.018,.010,gr));")
t("+ f0.w*q.x*s*8.*R.y", "- f0.w*q.x*s*8.*R.y")                    # palpebra do olho grande: triste cai por fora, bravo por dentro
t("li += (1.-li_)*f4.z*step", "li += (1.-li_)*max(f4.z,0.)*step")           # a boca vazava em preto na troca susto -> medo
t("vec2(.0640,.0760)", "vec2(.0520,.0660)")
t("float pr = .0400*clamp(f1.x,.62,1.1);", "float pr = .0385*clamp(f1.x,.62,1.1);")
t("cob(length(pg-vec2(.010-s*.006,.017))-.0115,w)", "cob(length(pg-vec2(.011-s*.006,.017))-.0135,w)")
t("cob(abs(d)-.0030,w)*(1.-smoothstep(.86,.96,fecha))", "cob(abs(d)-mix(.0026,.0062,smoothstep(-.01,.05,q.y)),w)*(1.-smoothstep(.86,.96,fecha))")
t("vec2 b = p - vec2(s*.082, .097 + (i==0?f2.x:f2.z)*1.10);", "vec2 b = p - vec2(s*mix(.082,.094,gr), mix(.097,.110,gr) + (i==0?f2.x:f2.z)*mix(1.10,.62,gr));")
t("float g = .0056*", "float g = mix(.0056,.0128,gr)*"); t("abs(bx+.002)-.036)", "abs(bx+.002)-mix(.036,.046,gr))")
t("vec2 m = (p - vec2(f3.w*.010, -.100 - f4.w))/.74;", "vec2 m = (p - vec2(f3.w*.010, mix(-.100,-.112,olhao) - f4.w))/mix(.74,1.04,olhao);")
t("} ALBEDO = mix(fundo_, c.rgb, c.a);",
  "if (curativo > .5) { vec2 k = p0 - vec2(.168,-.118); k = vec2(k.x*.90+k.y*.44, k.y*.90-k.x*.44); float cd = length(max(abs(k)-vec2(.036,.0085),0.))-.0085; c = por(c, vec3(.48,.27,.17), cob(cd-.0042,w)); c = por(c, vec3(.97,.86,.70), cob(cd,w)); c = por(c, vec3(.90,.70,.52), cob(max(abs(k.x),abs(k.y))-.0145,w)); vec2 z = abs(fract(k/.0085)-.5)*.0085; c = por(c, vec3(.66,.44,.30), cob(length(z)-.0013,w)*step(max(abs(k.x),abs(k.y)),.0125)); } "
  "{ float es = 1.+1.1*exp(-troca*9.)*cos(troca*20.); vec2 k = p0 - vec2(0.,.163); k = vec2(k.x*.9962+k.y*.0872, k.y*.9962-k.x*.0872)/vec2(.312,.122)/max(es,.3); float qual = troca >= 0. ? datas.y : datas.x; if (qual > -.5 && abs(k.x) < .5 && abs(k.y) < .5) { float m_ = texture(carimbo, vec2(k.x+.5, (floor(qual+.5)+.5-k.y)/4.)).r; tinta_ = smoothstep(.30,.62,m_)*.96; c.rgb = mix(c.rgb, vec3(.96,.90,.80), .62*smoothstep(.5,.44,abs(k.x))*smoothstep(.5,.38,abs(k.y))*(1.-smoothstep(.55,.80,min(c.g,c.b)))); c = por(c, qual < .5 ? vec3(.80,.045,.040) : vec3(.10,.27,.50), tinta_); tinta_ *= step(qual,.5); } } "
  "} ALBEDO = mix(fundo_, c.rgb, c.a);")
t("EMISSION = (janela", "EMISSION = vec3(1.,.10,.06)*tinta_*aceso + (janela")
s = s[:i] + r + s[f:]; k = s.index('\t"pele15": '); s = s[:k] + "".join(f'\t"{n}": "{c}",\n' for n, c in novos.items()) + s[k:]
open(P + "/materiais.gd", "w").write(s)
a = open(P + "/ator.gd").read(); x = '"desconfia": ['; assert x in a
a = a.replace(x, '"pensando": [.98, .18, .06, 0, .94, 0, .75, .85, .034, .16, -.004, -.06, .52, 0, -.10, .75, 0, 0, 0, 0, 0, 0, 0, 0],\n\t"orgulhoso": [.96, .34, .30, 0, 1, 0, 0, .25, .030, .06, .030, .06, 1.10, 0, 1.15, .30, 0, 0, 0, 0, 0, 0, 0, 0],\n\t' + x, 1)
x = '\t\t"poupa":'; assert x in a
a = a.replace(x, '\t\t"pensa":                                                             # mao no queixo\n\t\t\tandando(t); r("torso", .03, -.12, .05); r("cabeca", -.04, .12, .12); r("uarmD", -.72, 0, .10); r("farmD", -1.95, 0, .62); r("maoD", -.25); r("uarmE", -.42, 0, -.02); r("farmE", -1.30, 0, -.85)\n\t\t"peito":                                                             # se apresenta: polegar no peito\n\t\t\tandando(t); r("torso", -.10, .06, 0); r("cabeca", -.08, 0, .05); r("uarmD", -.50, 0, .02); r("farmD", -1.75 + .06 * s, 0, .75); r("uarmE", .18, 0, .42); r("farmE", -1.25, 0, -.55)\n' + x, 1)
open(P + "/ator.gd", "w").write(a)
