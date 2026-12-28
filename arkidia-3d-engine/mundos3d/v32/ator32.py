"""V3.2 na COPIA: olho oval escuro e simples, com brilho pequeno, sem o branco de boneco. python3 ator32.py materiais.gd"""
import sys
m = sys.argv[1]; s = open(m).read(); i = s.index('"rosto5"'); f = s.index('"rosto4"', i); r = s[i:f]
for a, b in (("float gr = olhao;", "float gr = 0.;"), ("vec2(.0252,.0412)", "vec2(.0275,.0420)"), ("} else {  }", "} else { e = mix(e, vec3(.92), cob(length(pg-vec2(.0085,.0140))-.0062,w)); }")):
    assert r.count(a) == 1, (a, r.count(a)); r = r.replace(a, b)
open(m, "w").write(s[:i] + r + s[f:])
