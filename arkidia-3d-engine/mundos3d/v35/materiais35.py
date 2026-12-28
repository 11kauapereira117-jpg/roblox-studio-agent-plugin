"""Materiais e olhar da V3.5 (texto dos shaders). Cada material responde a luz da cena; o contorno aceso da V3.4 saiu."""
import os
RUI = "uniform sampler2D ruido: repeat_enable, filter_linear_mipmap; varying vec3 r; "
VT = "void vertex(){ r = vec3(UV.x, UV.y, UV2.x); } "
REL = "vec3 relevo(vec3 n, vec3 v, float h, float k){ vec3 px=dFdx(v), py=dFdy(v); vec3 a=cross(py,n), b=cross(n,px); float d=dot(px,a); vec3 g=sign(d)*(dFdx(h)*a+dFdy(h)*b); return normalize(abs(d)*n-g*k); } "
TRI = "float n3(vec3 q, float e){ return (texture(ruido,q.xy*e).r+texture(ruido,q.zy*e+.37).r+texture(ruido,q.xz*e+.71).r)/3.; } float lado(vec3 q){ return fwidth(q.x) > fwidth(q.z) ? q.x : q.z; } "
CAB = "shader_type spatial; render_mode diffuse_lambert_wrap, cull_disabled; " + RUI + REL + TRI + VT + "void fragment(){ vec3 c = COLOR.rgb; float some; "
FIM = " if (!FRONT_FACING) ALBEDO *= .55; }"
MACIA = "void light(){ float n = dot(NORMAL, LIGHT); float w = clamp((n+.30)/1.30,0.,1.); w *= w; float a = ATTENUATION; vec3 borda = vec3(.95,.34,.20)*exp(-pow((n-.04)*4.2,2.))*.20; DIFFUSE_LIGHT += (vec3(w)+borda)*a*LIGHT_COLOR/PI; vec3 h = normalize(LIGHT+VIEW); SPECULAR_LIGHT += pow(max(dot(NORMAL,h),0.),26.)*.10*max(n,0.)*a*LIGHT_COLOR/PI; } "
RU = "float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float vn(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+vec2(1.,1.)),f.x),f.y); } float fb(vec2 p){ return .5*vn(p)+.27*vn(p*2.1+3.7)+.15*vn(p*4.3+9.1)+.08*vn(p*8.7+1.3); } "
TRANS = "shader_type spatial; render_mode unshaded, cull_back, shadows_disabled, depth_draw_never; void fragment(){ float f = clamp(dot(NORMAL, VIEW), 0., 1.); "
PORT = {   # vapor e bolha de sabao: transparentes, borda macia; portal: fundo solido com profundidade, fios de luz e halo macio (luz propria, sem reflexo de plastico)
    "m22_vapor": TRANS + "ALBEDO = vec3(1.,.97,.92); ALPHA = .42*f*f*f; }",
    "m22_bolha": TRANS + "ALBEDO = mix(vec3(.72,.90,1.), vec3(1.,.80,.95), .5+.5*NORMAL.y); ALPHA = .10 + .75*pow(1.-f, 2.2) + .9*smoothstep(.985,.995,dot(NORMAL, normalize(vec3(-.45,.55,.70)))); }",
    "m22_portal": "shader_type spatial; render_mode unshaded, cull_disabled, shadows_disabled; varying vec3 o; void vertex(){ o = VERTEX; } " + RU + "void fragment(){ float r = length(o.xy); float a = atan(o.y,o.x); float bo = .965+.020*sin(3.*a+1.)+.040*(fb(vec2(cos(a),sin(a))*5.)-.5); if (r > bo) discard; float sw = a+2.3*log(r+.10); vec2 q = r*vec2(cos(sw),sin(sw)); float n = fb(q*4.2+2.); float n2 = fb(q*11.); float br = .5+.5*sin(3.*sw+2.4*n); br = pow(br,2.2)*(.45+.9*n); float pro = smoothstep(.05,.75,r); vec3 c = mix(vec3(.012,.020,.10),vec3(.03,.13,.52),pro*(.35+.65*n)); c = mix(c,vec3(.07,.46,.98),clamp(br*pro*1.15,0.,1.)); c += vec3(.40,.80,1.)*pow(br*pro,2.)*(.35+.9*n2)*.85; c += vec3(.45,.85,1.)*exp(-r*r*20.)*.95; float bd = smoothstep(.13,.0,bo-r); c = mix(c,vec3(.55,.90,1.),bd*bd*.92); vec2 g = q*24.; vec2 gi = floor(g); float e = h2(gi); c += vec3(.8,.95,1.)*step(.93,e)*smoothstep(.22,.0,length(fract(g)-.5))*pro; ALBEDO = c*1.06; }",
    "m22_halo": "shader_type spatial; render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never; varying vec3 o; void vertex(){ o = VERTEX; } " + RU + "void fragment(){ float r = length(o.xy); float a = atan(o.y,o.x); float n = fb(vec2(cos(a),sin(a))*4.+r*2.); float fo = smoothstep(1.42,.97,r); float de = smoothstep(.80,.97,r); float an = fo*fo*de*(.30+.65*n); float sw = a+2.3*log(r+.10); float fi = abs(sin(2.*sw+3.*fb(r*vec2(cos(sw),sin(sw))*3.))); fi = smoothstep(.10,.0,fi)*smoothstep(.22,.5,r)*smoothstep(.98,.8,r); ALBEDO = vec3(.22,.66,1.)*an + vec3(.55,.9,1.)*fi*.38; }"}
COD = {
    "pano35": CAB + "float m = n3(r,1.1); float p = n3(r,9.); float l = lado(r)*430.; float t = r.y*430.; some = smoothstep(1.5,.4,fwidth(l)+fwidth(t)); float x = (sin(l)*sin(t))*some; c *= .90+.20*m; c *= 1.+.025*x; ALBEDO = c*(.96+.08*p); NORMAL = relevo(NORMAL, VERTEX, n3(r,3.2)*.010 + x*.00007, 1.); ROUGHNESS = .93; SPECULAR = .14; RIM = .10; RIM_TINT = .8;" + FIM,
    "jaqueta35": CAB + "float m = n3(r,.9); float p = n3(r,14.); float l = lado(r)*300.; float t = r.y*300.; some = smoothstep(1.5,.4,fwidth(l)+fwidth(t)); float x = sin(l+t)*some; c *= .84+.30*m; ALBEDO = c*(.95+.10*p)*(1.+.05*x); NORMAL = relevo(NORMAL, VERTEX, n3(r,2.4)*.016 + x*.00016, 1.); ROUGHNESS = .80; SPECULAR = .24; RIM = .14; RIM_TINT = .7;" + FIM,
    "canelado35": CAB + "float l = lado(r)*520.; some = smoothstep(2.2,.7,fwidth(l)); float x = sin(l)*some; ALBEDO = c*(.92+.13*x)*(.92+.16*n3(r,3.)); NORMAL = relevo(NORMAL, VERTEX, x*.0009, 1.); ROUGHNESS = .92; SPECULAR = .14;" + FIM,
    "jeans35": CAB + "float m = n3(r,1.3); float p = n3(r,16.); float l = (lado(r)+r.y)*620.; some = smoothstep(2.,.5,fwidth(l)); float x = sin(l)*some; float gasto = smoothstep(.50,.72,m)*.5 + .5*exp(-pow((r.y-.36)*9.,2.))*smoothstep(-.02,-.10,r.z); c = mix(c, c*1.45+.035, gasto*.55); ALBEDO = c*(.90+.18*p)*(1.+.12*x); NORMAL = relevo(NORMAL, VERTEX, n3(r,2.8)*.012 + x*.00020, 1.); ROUGHNESS = .90; SPECULAR = .18;" + FIM,
    "couro35": CAB + "float m = n3(r,2.); float p = n3(r,24.); ALBEDO = c*(.88+.22*m); NORMAL = relevo(NORMAL, VERTEX, p*.0016 + m*.004, 1.); ROUGHNESS = .52; SPECULAR = .42;" + FIM,
    "borracha35": CAB + "float m = n3(r,3.); float p = n3(r,18.); ALBEDO = c*(.86+.18*m)*mix(.80,1.,smoothstep(-.09,-.04,r.y)); ROUGHNESS = .66+.2*p; SPECULAR = .30;" + FIM,
    "cabelo35": "shader_type spatial; render_mode diffuse_lambert_wrap, cull_disabled; " + RUI + REL + VT + "void fragment(){ vec3 c = COLOR.rgb; vec2 q = vec2(r.x, r.y); float some = smoothstep(.12,.02,fwidth(q.x)); float f = mix(.5, texture(ruido, vec2(q.x*.9, q.y*.05)).r, some); float g = mix(.5, texture(ruido, vec2(q.x*2.6, q.y*.07+.3)).r, some); ALBEDO = c*(.74+.34*f+.20*g); NORMAL = relevo(NORMAL, VERTEX, (f*.0040+g*.0016)*some, 1.); float faixa = exp(-pow((q.y-.40-.12*(f-.5))*4.6,2.)); ROUGHNESS = mix(.86,.62,faixa); SPECULAR = .14+.16*faixa; RIM = .12; RIM_TINT = .9; if (!FRONT_FACING) ALBEDO *= .5; }",
    "pele35": "shader_type spatial; " + RUI + REL + TRI + VT + "void fragment(){ vec3 c = COLOR.rgb; float m = n3(r,1.6); ALBEDO = c*mix(vec3(.95,.90,.88), vec3(1.04,1.02,1.0), m); ROUGHNESS = .62; } " + MACIA,
    "nariz35": "shader_type spatial; " + RUI + REL + TRI + VT + "void fragment(){ vec3 c = COLOR.rgb; ALBEDO = mix(c, c*vec3(1.05,.88,.82), .55); ROUGHNESS = .58; } " + MACIA,
}

LISO = lambda rug, spec, m=.06: CAB + "float m = n3(r,1.3); ALBEDO = c*(%.3f+%.3f*m); NORMAL = relevo(NORMAL, VERTEX, m*.0012, 1.); ROUGHNESS = %.2f; SPECULAR = %.2f; RIM = .10; RIM_TINT = .8;" % (1 - m * .5, m, rug, spec) + FIM
QUAD = not __import__("os").environ.get("REAL35")                          # estilo quadrado: cor limpa e quina macia, sem trama, dobra nem fio
if QUAD: COD.update({"pano35": LISO(.88, .18), "jaqueta35": LISO(.74, .28, .08), "canelado35": LISO(.90, .14), "jeans35": LISO(.86, .18, .14), "couro35": LISO(.50, .42), "borracha35": LISO(.64, .30), "cabelo35": LISO(.62, .26, .04)})


if QUAD: COD["heroi35"] = LISO(.95, .0).replace("RIM = .10", "RIM = .0").replace("ROUGHNESS =", "EMISSION = c*.10; ROUGHNESS =", 1)
def rosto35(l):
    """Mesmo rosto pintado de 24 numeros da V3.4; o ponto preto vira olho com branco, iris, palpebra e cilio. l = linhas do rosto5 (texto GDScript)."""
    def tr(a, b, n=1):
        nonlocal l; assert l.count(a) == n, (l.count(a), a[:70]); l = l.replace(a, b)
    tr('"rosto5": CORPO + "', '"rosto35": CORPO + "uniform float idade = 0.; uniform float mulher = 0.; uniform float barba = 0.; ')
    tr('vec2 m = (p - vec2(f3.w*.010', 'if (barba > .01) { float bx = abs(p.x); float q1 = smoothstep(.026,-.022, p.y+.150-.070*smoothstep(.055,.120,bx)-.120*smoothstep(.122,.172,bx)); float bg = smoothstep(.012,.001, abs(p.y+.083+bx*bx*5.)-.004)*smoothstep(.074,.056,bx); float gr_ = texture(ruido, p*vec2(9.,5.)).r; c = por(c, sobr*vec3(.95,.88,.85), clamp(max(q1,bg*.9)*(.62+.60*gr_),0.,1.)*barba*.66); } vec2 m = (p - vec2(f3.w*.010')
    tr("float gr = 0.;", "float gr = 1.;")
    tr("mix(.080,.092,gr), mix(.018,.010,gr)", ".084, .016")
    tr("vec2(.0495,.0625), gr)", "vec2(.0365,.0455), gr)"); tr("mix(1.5,.75,gr)", ".62"); tr("float ex = 2.15;", "float ex = 2.9;")
    tr("float corte = q.y - R.y*(1.-1.0*max(f0.y,0.)) - f0.w*q.x*s*8.*R.y;", "float corte = q.y - R.y*(.86-1.15*max(f0.y,0.)) - f0.w*q.x*s*8.*R.y + q.x*q.x*4.;")
    tr("vec2 pg = q - vec2(f1.z,f1.w)*mix(.013,.020,gr);", "vec2 pg = q - vec2(f1.z*.0165,f1.w*.0150-.002);")
    tr("float pr = .0385*clamp(f1.x,.62,1.1);", "float pr = .0262*clamp(f1.x,.70,1.08);"); tr("pg - vec2(-s*.006,0.)", "pg - vec2(-s*.002,0.)")
    tr("e = mix(e, iris*(1.08-.22*smoothstep(-.03,.03,pg.y)), cob(ir,w));", "e *= 1.-.34*smoothstep(R.y*.10, R.y*.80, q.y); e = mix(e, iris*.30, cob(ir-.0016,w)); e = mix(e, iris*(1.75-1.05*smoothstep(-.022,.016,pg.y)), cob(ir+.0022,w));")
    tr("cob(ir+.013,w)", "cob(ir+.0125,w)"); tr("cob(length(pg-vec2(.011-s*.006,.017))-.0135,w)", "cob(length(pg-vec2(.0085,.0105))-.0066,w)")
    tr("if (gr > .5) c = por(c, vec3(.045,.035,.05), cob(abs(d)-mix(.0020,.0050,smoothstep(-.01,.05,q.y)),w)*(1.-smoothstep(.86,.96,fecha)));",
       "{ float topo_ = min(R.y - 0., R.y*(.86-1.15*max(f0.y,0.)) + f0.w*q.x*s*8.*R.y - q.x*q.x*4.); float dentro_ = 1.-smoothstep(.86,.96,fecha);"
       " c = por(c, pele*vec3(.80,.62,.56), .62*dentro_*cob(max(abs(q.y-topo_-.0125)-.0021, abs(q.x)-R.x*.92),w));"
       " c = por(c, vec3(.075,.045,.045), dentro_*cob(max(abs(q.y-topo_-.0012)-.0040*(1.+.5*mulher), abs(q.x+s*-.002)-R.x*1.02),w));"
       " c = por(c, vec3(.075,.045,.045), mulher*dentro_*cob(seg(q, vec2(s*R.x*.90,topo_-.002), vec2(s*(R.x+.0125),topo_+.0105))-.0028,w));"
       " c = por(c, pele*vec3(.74,.55,.50), .50*dentro_*cob(max(abs(q.y+R.y*(1.-1.3*ri)+.0045-ri*R.y*.55*(1.-pow(q.x/R.x,2.)))-.0013, abs(q.x)-R.x*.78),w));"
       " if (idade > .05) { c = por(c, pele*.62, .60*idade*cob(max(abs(q.y+R.y+.0125+q.x*q.x*4.)-.0017, abs(q.x)-R.x*.70),w)); for (int j=0;j<2;j++){ float o = float(j)-.5; c = por(c, pele*.60, .55*idade*clamp(.35+ri,0.,1.)*cob(seg(q, vec2(s*(R.x+.010),o*.012), vec2(s*(R.x+.024),o*.026+.003))-.0013,w)); } } }")
    tr("mix(.082,.094,gr), mix(.097,.110,gr)", ".086, .094"); tr("mix(1.10,.62,gr)", ".80"); tr("float g = mix(.0056,.0128,gr)*(1.-.35*smoothstep(-.01,.04,bx));", "float g = .0098*(1.-.30*mulher)*(1.-.45*smoothstep(-.005,.045,bx));")
    tr("mix(.036,.046,gr)", ".041"); tr("mix(-.100,-.112,olhao) - f4.w))/mix(.74,1.04,olhao)", "-.116 - f4.w))/.86")
    tr("c = por(c, vec3(.075,.050,.052), cob(li, w)*.96);", "c = por(c, mix(pele*vec3(.50,.26,.24), vec3(.15,.060,.060), .55), cob(li, w)*.96); c = por(c, pele*vec3(.84,.56,.52), .55*(1.-step(.5,f4.z))*cob(max(abs(m.y-(base-hd)+.0125)-.0036, abs(m.x)-L*.46), w)); c = por(c, pele*.66, idade*.50*max(cob(seg(vec2(abs(p.x),p.y), vec2(.060,-.052), vec2(.083,-.100))-.0014,w),0.)*(1.-.0*idade));")
    if QUAD:                                                                # olho maior e mais simples, sem prega, olheira nem poro; sobrancelha em bloco; barba de borda limpa
        tr("vec2(.0365,.0455), gr)", "vec2(.0405,.0500), gr)"); tr("float pr = .0262*clamp(f1.x,.70,1.08);", "float pr = .0325*clamp(f1.x,.70,1.08);"); tr(".62*dentro_*cob(max(abs(q.y-topo_-.0125)", ".0*dentro_*cob(max(abs(q.y-topo_-.0125)"); tr(".50*dentro_*cob(max(abs(q.y+R.y*(1.-1.3*ri)", ".14*dentro_*cob(max(abs(q.y+R.y*(1.-1.3*ri)")
        tr("c = por(c, pele*.62, .60*idade*", "c = por(c, pele*.72, .45*idade*"); tr(".55*idade*clamp(.35+ri", ".30*idade*clamp(.35+ri"); tr("float g = .0098*", "float g = .0128*"); tr("(.62+.60*gr_)", "(.90+.06*gr_)"); tr("*barba*.66)", "*min(1.,barba*1.15)*.74)")
    i = l.index("ALBEDO = mix(fundo_, c.rgb, c.a);"); return l[:i] + 'float m_ = texture(ruido, r.xy*1.6).r; fundo_ *= mix(vec3(.95,.90,.88), vec3(1.04,1.02,1.0), m_); fundo_ = mix(fundo_, fundo_*vec3(1.10,.80,.74), .30*step(UV2.x,-.05)*(smoothstep(.055,.0,length((abs(p.x)-.0 > 0. ? vec2(abs(p.x),p.y) : p)-vec2(.135,-.058))))); ALBEDO = mix(fundo_, c.rgb, c.a); ROUGHNESS = .60; } ' + (MACIA.replace('*.10*max(n,0.)', '*.012*max(n,0.)') if os.environ.get('ARK_PELE') == 'fosca' else MACIA) + '",\n'
