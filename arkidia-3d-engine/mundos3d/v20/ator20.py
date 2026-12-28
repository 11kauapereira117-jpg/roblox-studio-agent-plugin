"""Acrescenta gestos e a boca guiada pela narracao na COPIA do ator que vai para o projeto (o original nao muda)."""
import sys
p = sys.argv[1]; s = open(p).read()
def troca(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
troca("const PASSO := .02\n", "const PASSO := .02\nstatic var voz := PackedFloat32Array()                                      # volume da narracao, 30 por segundo\nstatic var voz0 := 0.0\n")
troca("var k := absf(sin(t * 14.3) * sin(t * 6.1 + 1));", "var k := absf(sin(t * 14.3) * sin(t * 6.1 + 1)) if voz.is_empty() else voz[clampi(int(roundf((t + voz0) * 30.0)), 0, voz.size() - 1)];")
i = s.index("\tmatch q:\n", s.index("func gesto(")) + len("\tmatch q:\n")
novo = '''"pendurado":                                                         # agarrado em algo acima da cabeca, pernas soltas
	andando(t); ombros = .05; r("torso", -.10 + .06 * r1, .05, .03 * r1); r("cabeca", -.22, 0, .05); r("uarmE", -2.75, 0, .10); r("farmE", -.18); r("uarmD", -2.85, 0, -.10); r("farmD", -.12); r("maoE", -.1); r("maoD", -.1)
"empurra":                                                           # corpo inteiro atras das maos
	andando(t); r("torso", .42, 0, 0); r("cabeca", -.22); quadril.position.z = -.06; ombros = .03; r("uarmE", -1.55, 0, .06); r("farmE", -.22); r("uarmD", -1.55, 0, -.06); r("farmD", -.22); r("maoE", -1.0); r("maoD", -1.0)
"segura_frente":                                                     # carrega algo junto ao peito
	andando(t); r("torso", -.05 + .02 * r1); r("uarmE", -.70, 0, .02); r("farmE", -1.15, 0, -.35); r("uarmD", -.70, 0, -.02); r("farmD", -1.15, 0, .35)
"mostra":                                                            # vendedor: um braco abre para a mercadoria, outro na cintura
	andando(t); r("torso", -.06, -.22 + .05 * r1, .06); r("cabeca", .02, .14, -.08); r("uarmD", -.95 + .12 * s, 0, -.85); r("farmD", -.55, 0, -.25); r("maoD", -.5); r("uarmE", .18, 0, .78); r("farmE", -1.35, 0, -.85)
"cochicha":                                                          # inclina e poe a mao do lado da boca
	andando(t); r("torso", .26, .18, .12); r("cabeca", .05, -.12, .10); r("uarmD", -1.75, .2, -.42); r("farmD", -1.75, 0, .35); r("maoD", -.2); r("uarmE", .05, 0, .18); r("farmE", -.6)
"pensa":
	andando(t); r("torso", .05, .10, 0); r("cabeca", .10, -.12, .12); r("uarmD", -.95, 0, .12); r("farmD", -2.05, 0, .30); r("uarmE", -.45, 0, .05); r("farmE", -1.45, 0, -.75)
"nada_nos":                                                          # ombros sobem, palmas para cima
	andando(t); ombros = .06; r("torso", -.05, 0, .04 * s); r("cabeca", .05, 0, .16); r("uarmE", -.32, 0, .42); r("farmE", -1.25, 0, .55); r("maoE", .6, 0, .3); r("uarmD", -.32, 0, -.42); r("farmD", -1.25, 0, -.55); r("maoD", .6, 0, -.3)
"dedo_nao":                                                          # nega com o dedo
	andando(t); r("torso", -.04, .08, 0); r("cabeca", .02, .16 * sin(t * 7), 0); r("uarmD", -1.15, 0, -.30); r("farmD", -1.55, 0, .10 + .32 * sin(t * 11)); r("uarmE", .10, 0, .55); r("farmE", -1.2, 0, -.7)
"mao_boca":
	andando(t); r("torso", .12); r("cabeca", .14, 0, .05 + .02 * r1); r("uarmE", -1.05, 0, -.10); r("farmE", -2.05, 0, -.55); r("uarmD", -1.05, 0, .10); r("farmD", -2.05, 0, .55)
"mao_peito":
	andando(t); r("torso", .05 + .02 * r1, .06, .02); r("cabeca", .12, .05, .08); r("uarmD", -.55, 0, .28); r("farmD", -1.75, 0, .75); r("uarmE", .02, 0, .10); r("farmE", -.35, 0, -.1)
"sentado_chao":                                                      # encolhido, abracando o joelho
	andando(t); r("torso", .55 + .015 * r1); r("cabeca", -.18); r("uarmE", -1.05, 0, -.05); r("farmE", -.95, 0, -.65); r("uarmD", -1.05, 0, .05); r("farmD", -.95, 0, .65)
'''
s = s[:i] + "".join("\t\t" + l + "\n" for l in novo.rstrip("\n").split("\n")) + s[i:]; open(p, "w").write(s)
