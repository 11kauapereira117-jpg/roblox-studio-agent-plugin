"""V2.9 na COPIA do ator e do material do projeto, depois do ator28.py: gente parada tem peso (quadril para um lado, ombro responde), braco solto e assimetrico, passo com ombro contrario; rosto com olho mais limpo."""
import sys
p, m = sys.argv[1:3]; s = open(p).read()
def troca(a, b):
    global s
    assert s.count(a) == 1, (a[:60], s.count(a)); s = s.replace(a, b)
troca("	var s := cos(f - .35); var st", "	var ld := 1.0 if sin(sem * 7.3 + 1.0) > 0 else -1.0; var tr := ld * tanh(2.6 * sin(t * .55 + sem * 3.1))      # troca o peso de perna devagar e fica: ninguem para em pe reto\n	var s := cos(f - .35); var st")
troca(" + .012 * r2 * par)\n", " + (.012 * r2 + .045 * tr) * par)\n"); troca("* peso * m + .010 * r2 * par\n", "* peso * m + (.010 * r2 + .030 * tr) * par\n")
troca("- .016 * r2 * par - .045 * gira)", "- (.016 * r2 + .070 * tr) * par - .045 * gira)"); troca("+ .03 * r2 * par + .035 * gira)", "+ (.03 * r2 + .040 * tr) * par + .035 * gira)")
troca("g * (.075 + .135 * c + .02 * r1 * par) + .05 * peso * m)", "g * (.045 + .135 * c + .015 * r1 * par) + .05 * peso * m + .035 * tr * par)")
troca('lerpf(-.09 - .03 * r1 * g,', 'lerpf(-.24 - .03 * r1 * g - .12 * g * ld,')
troca("o.material_override = pele; o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF", "o.material_override = pele")   # a cabeca nao fazia sombra: sobrava so a do nariz, uma mancha solta na camisa
open(p, "w").write(s)
s = open(m).read(); i = s.index('"rosto5"'); f = s.index('"rosto4"', i); r = s[i:f]                      # so o olho grande: um brilho so, iris chapada, contorno mais fino
for a, b in (("e = mix(e, vec3(.85), cob(length(pg-vec2(-.014-s*.006,-.014))-.0055,w)); ", ""), ("iris*(1.15-.5*smoothstep(-.03,.03,pg.y))", "iris*(1.08-.22*smoothstep(-.03,.03,pg.y))"), ("mix(.0026,.0062,", "mix(.0020,.0050,"), ("vec2(.0520,.0660)", "vec2(.0495,.0625)")):
    assert r.count(a) == 1, a; r = r.replace(a, b)
open(m, "w").write(s[:i] + r + s[f:])
