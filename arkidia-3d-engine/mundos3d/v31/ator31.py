"""V3.1 na COPIA do projeto: tecido e cabelo lisos e foscos; andar com peso (cotovelo solto, quadril cede no apoio, menos giro duro de tronco), corrida inclinada. python3 ator31.py ator.gd materiais.gd materiais16.gd"""
import sys
p, m, m6 = sys.argv[1:4]; s = open(p).read()
def troca(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)
troca("(.34 + .16 * c) * st * m + .04 * r2 * par, -(.075", "(.23 + .20 * c) * st * m + .04 * r2 * par, -(.095")                             # tronco gira menos e tomba mais para a perna de apoio
troca('r("torso", .045 * m + .25 * c', 'r("torso", .060 * m + .27 * c'); troca("-(.17 + .10 * c) * st * m, .035 * peso", "-(.13 + .15 * c) * st * m, .055 * peso")
troca("quadril.position.x = (.034 - .016 * c)", "quadril.position.x = (.046 - .024 * c)"); troca("b * (.62 + .48 * c)", "b * (.50 + .60 * c)"); troca("lerpf(-.38 - .46 * maxf(0, -bf)", "lerpf(-.30 - .62 * maxf(0, -bf)")
open(p, "w").write(s); s = open(m).read(); i = s.index('"pano17": "'); e = s.index('\n', i); L = s[i:e]
liso = L.replace('"pano17"', '"pano31"')
for a, b in (("c *= 1.+.07*sin(tr.x)*sin(tr.y)*smoothstep(1.9,.6,fw); ", ""), ("c *= .95+.07*gr; ", ""), ("c *= .93+.13*mc; ", "c *= .985+.03*mc; "), ("SPECULAR = 0.16", "SPECULAR = 0.10"), ("*0.34*", "*0.24*")): assert a in liso, a; liso = liso.replace(a, b)
cab = liso.replace('"pano31"', '"cabelo31"').replace("c *= .985+.03*mc; ", "c *= mix(.80,1.14,smoothstep(1.35,1.75,r.y))*(.97+.06*mc); ").replace("ROUGHNESS = 0.9", "ROUGHNESS = 0.7").replace("SPECULAR = 0.10", "SPECULAR = 0.22")
sap = liso.replace('"pano31"', '"sapato31"').replace("ROUGHNESS = 0.9", "ROUGHNESS = 0.6").replace("SPECULAR = 0.10", "SPECULAR = 0.28")
open(m, "w").write(s[:e] + "\n\t" + liso + "\n\t" + cab + "\n\t" + sap + s[e:])
