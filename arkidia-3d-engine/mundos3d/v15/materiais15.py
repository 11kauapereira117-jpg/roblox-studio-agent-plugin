"""materiais15.py ENTRADA SAIDA : soma aos materiais da V1.4 o acabamento fosco da V1.5 (casaco, calca, pele, sapato, fundo) e o rosto discreto."""
import sys
s = open(sys.argv[1]).read()
CAB = ("shader_type spatial; render_mode diffuse_lambert_wrap; varying vec3 r; uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; "
       "vec3 contorno(vec3 n, vec3 v, mat4 iv){ float f = pow(1.-clamp(dot(n,v),0.,1.), 3.5); vec3 w = (iv*vec4(n,0.)).xyz; return (vec3(1.,.86,.68)*smoothstep(.0,.9,w.x) + vec3(.66,.76,1.)*smoothstep(.0,.9,-w.x) + vec3(.8,.84,.95)*.6*smoothstep(.2,1.,w.y))*f; } "
       "void vertex(){ r = vec3(UV.x, UV.y, UV2.x); } ")
def cob(d): return f"clamp(.5-({d})/w,0.,1.)"
def linha(d, e=.0026, k=.50): return f"c = mix(c, c*{k}, {cob(f'abs({d})-{e}')}*LIM); "
def mat(corpo, rug=.84, esp=.22, cont=.40): return f"{CAB}void fragment(){{ vec3 c = COLOR.rgb; float w = max(fwidth(r.x)+fwidth(r.y), .0004); vec2 p = r.xy; bool fr = r.z < 0.; float gr = texture(ruido, r.xy*vec2(7.,7.)+r.z*3.).r; float mc = texture(ruido, r.xy*vec2(1.1,.7)+.3).r; {corpo} ALBEDO = c; ROUGHNESS = {rug}; SPECULAR = {esp}; EMISSION = contorno(NORMAL,VIEW,INV_VIEW_MATRIX)*{cont}*(c*.7+.06); }}"
L = lambda d, lim="1.", e=.0026, k=.50: linha(d, e, k).replace("LIM", f"({lim})")
PANO = "c *= .985+.03*gr; c *= .965+.07*mc; "                                # pano liso: so uma variacao que mal se ve
def quina(hx, hy, k=.70, l=.085): return f"c *= mix({k},1.,smoothstep(-.012,{l},max({hx}-abs(p.x), {hy}-abs(r.z)))); "      # sombra pintada nas quinas do bloco, como roupa de avatar
T = (PANO + quina(.31, .146) + "c *= mix(.80,1.,smoothstep(.612,.74,p.y)); float ax = abs(p.x); if (fr) { float v = ax-(p.y-1.105)*.72; float go = ax-(p.y-1.105)*.72-.050; float ponta = 1.128-p.y+ (ax-.05)*.25; "
     "c = mix(c, c*1.10+.012, " + cob("max(go, max(-v, ponta))") + "); c = mix(c, c*.45, " + cob("abs(max(go, max(-v, ponta)))-.0026") + "); "
     "c = mix(c, vec3(.90,.89,.86)*(.90+.10*smoothstep(1.11,1.18,p.y)), " + cob("v+.002") + "); "
     + L("p.x", "step(p.y,1.112)", .0030, .38) + L("ax-.026", "step(p.y,1.075)", .0013, .72)
     + "vec2 b = p-vec2(-.158,1.000); float q = max(abs(b.x)-.062, abs(b.y)-.017); c = mix(c, c*1.06, " + cob("q") + "); c = mix(c, c*.50, " + cob("abs(q)-.0024") + "); float q2 = max(abs(b.x)-.058, max(b.y+.0, -b.y-.115)); c = mix(c, c*.74, " + cob("abs(q2)-.0014") + "*step(b.y,-.018)); "
     "vec2 z = vec2(ax-.175, p.y-.775); float in_ = max(abs(z.x*.42+z.y*.91)-1., 0.); float fd = abs(z.x*.91-z.y*.42); float cp = abs(z.x*.42+z.y*.91)-.052; c = mix(c, c*.42, " + cob("max(fd-.0036, cp)") + "); } "
     "else { " + L("p.y-1.120", "1.", .0024, .58) + "} "
     + L("p.y-.676", "1.", .0030, .45) + "if (p.y < .676) c *= .90 + .10*step(.5, fract(p.x*62.+r.z*62.)); ")
Bc = (PANO + quina(.15, .14) + "c *= mix(.84,1.,smoothstep(.712,.84,p.y)); " + L("p.y-.772", "1.", .0030, .45) + "if (p.y < .772) c *= .90 + .10*step(.5, fract(p.x*62.+r.z*62.)); "
      "float do_ = p.y-.905-.010*sin(p.x*17.); c = mix(c, c*.80, " + cob("abs(do_)-.0016") + "*smoothstep(.115,.02,abs(p.x+.05))); " + L("p.y-1.150+abs(r.z)*.10", "step(.0,p.x)", .0016, .74))
Cc = (PANO + quina(.146, .131, .66) + "c *= mix(.80,1.,smoothstep(.10,.24,p.y)); " + L("p.y-.150", "1.", .0022, .60) + "if (fr) { c = mix(c, c*1.10, " + cob("abs(p.x)-.0016") + "); float j = p.y-.352-.012*cos(p.x*15.); c = mix(c, c*.74, " + cob("abs(j)-.0018") + "*smoothstep(.12,.05,abs(p.x))); } "
      "c = mix(c, c*.70, " + cob("abs(r.z-.01)-.0016") + "*step(.10,abs(p.x))); ")
novos = {"casaco_t": mat(T), "casaco_b": mat(Bc), "calca15": mat(Cc, .88, .18), "pele15": mat("c *= .985+.03*gr;", .62, .32, .34),
         "sapato15": mat("c = mix(vec3(.66,.64,.60), c, " + cob(".030-p.y") + "); c = mix(c, c*.4, " + cob("abs(p.y-.031)-.0022") + ");", .55, .35),
         "bone15": mat(PANO + L("p.x", "step(.0,-r.z)", .0016, .62) + L("p.x", "step(.0,r.z)", .0016, .62) + L("abs(p.x)*.92+r.z*.38-.10", "1.", .0014, .72) + "c *= mix(.72,1.,smoothstep(1.505,1.54,p.y)); ", .80, .22),
         "aba15": mat(PANO + "float q = r.z+.010*p.x*p.x*30.; c *= .94; " + L("fract(q*48.)/48.-.010", "1.", .0007, .82), .80, .22),
         "fundo15": "shader_type spatial; uniform vec4 marca[40]; uniform int n_marca = 0; varying vec3 w; void vertex(){ w = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz; } void fragment(){ float so = 1.; for (int i=0;i<n_marca;i++){ float d = length(w.xz-marca[i].xy)/marca[i].z; so *= 1. - marca[i].w*pow(clamp(1.-d,0.,1.),1.5); } ALBEDO = COLOR.rgb*mix(1.,so,step(w.y,.02)); ROUGHNESS = .95; SPECULAR = .1; }"}
# rosto discreto (modo 3): dois ovais pretos pequenos, sobrancelha fina, boca de traco; medidas da referencia (olho .10 x .17 da largura da cabeca, .28 entre centros)
i = s.index('	"rosto4": '); f = s.index('\n	"', i) + 1; r = s[i:f].replace('"rosto4"', '"rosto5"', 1)
def troca(a, b):
    global r
    assert r.count(a) >= 1, a[:70]; r = r.replace(a, b)
troca("vec2 q = p - vec2(s*mix(.088,.092,gr), mix(.004,-.002,gr));", "vec2 q = p - vec2(s*.080, .018);")
troca("vec2(.0230,.0370)", "vec2(.0252,.0412)")
troca("float ex = modo > .5 && modo < 1.5 ? 3.6 : 2.;", "float ex = 2.15;")
troca("float gr = modo > 1.5 ? 1. : 0.;", "float gr = 0.;")
troca("vec2(s*mix(.090,.096,gr), mix(.082,.112,gr) + (i==0?f2.x:f2.z)*1.15)", "vec2(s*.082, .097 + (i==0?f2.x:f2.z)*1.10)")
troca("float g = .0072; float db = max(abs(b.y-yb)-g, abs(bx+.002)-.038);", "float g = .0056*(1.-.35*smoothstep(-.01,.04,bx)); float db = max(abs(b.y-yb)-g, abs(bx+.002)-.036);")
troca("vec2 m = p - vec2(f3.w*.018, -.136 - f4.w);", "vec2 m = (p - vec2(f3.w*.010, -.100 - f4.w))/.74;")
troca("float tr = .0052*(1.-.6*smoothstep(.55,1.05,abs(u)));", "float tr = .0062*(1.-.35*smoothstep(.55,1.05,abs(u)));")
troca("e = mix(e, vec3(1.), cob(length((pg-vec2(.0065,.0150)*(R.y/.037)))-.0078,w));", "")
troca("*.8; float bo =", "*.8; dm = mix(dm, (length((m-vec2(0.,-.004))/vec2(.0235,.050*max(ab,.3)))-1.)*.0235, step(.5,f4.z)); li_ = step(.5,f4.z); float bo =")
troca("float dm = max(max(", "float li_ = 0.; float dm = max(max(")
troca("li += f4.z*step(.90, abs(u));", "li += (1.-li_)*f4.z*step(.90, abs(u));")
troca("vec3(.17,.045,.05), vec3(.30,.08,.08)", "vec3(.085,.032,.038), vec3(.20,.060,.060)")
troca("ROUGHNESS = mix(rug,.30,c.a); SPECULAR = .45;", "ROUGHNESS = mix(rug,.95,c.a); SPECULAR = mix(.30,.02,c.a);")
troca("vec3(.17,.075,.06), cob(li, w)*.95", "vec3(.075,.050,.052), cob(li, w)*.96")
s = s[:i] + "".join(f'	"{k}": "{v}",\n' for k, v in novos.items()) + r + s[i:]
open(sys.argv[2], "w").write(s)
