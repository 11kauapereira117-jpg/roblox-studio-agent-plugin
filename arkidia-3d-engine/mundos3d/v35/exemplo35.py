"""Cena de exemplo e de teste do padrao 3.5 (neutra, sem historia de episodio). python3 exemplo35.py SAIDA.json. Copiar a forma daqui para um ep.py novo."""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from presets35 import *
from testes35 import K0, recebe_tropeca
E = []; B = [.34, 1.16, -1.95]                                              # E = planos; B = boca do portal
def sala(t, c, gente, luzes=(), **x): E.append(dict(t=t, mundo="sala35", camera=c, gente=gente, luzes35=[luz_quente(1.1), *luzes], calma35=1.0, desfoque=.4, nivel="A", **x))
gi, ve = agarra_por_tras(.30, .10)
# 1: portal puxa os objetos; dois reagem
M = portal(B, [[0, .9], [.4, 1.05], [.9, .95], [1.3, 1.0]]); M["C"] = engolido_cuspido("copo35_0", [1.2, .10, -.6], B, .10, .5, [1.5, 2.4, 3.0], .72, alto=.035, deita=(0, 90, 0)); M["K"] = engolido_cuspido("cadeira35", [-1.35, .062, -.9], B, .15, .5, [-2.6, 2.6, 3.4], .80, alto=.2, deita=(35, -90, 0), raio=.15); M.update(bandeiras([0, 2.5, -2.66], lambda t: -.8 if t < .7 else .5, 0, 1.4))
sala(0, cam_par([0, .98, -.4], vista=2.7, ate=2.9), dict(R=g("RAFA35", [-.42, -.35], 20, faz=[[0, "recuo35"]], sente=[[0, "susto"]], olha=[[0, B]]), L=g("LIA35", [.42, -.2], -15, faz=[[0, "gelou35"]], sente=[[0, "surpreso"]], olha=[[0, B]])), luz_portal(B, [[0, 3], [.7, 6], [1.4, 3]]), move=M, escurece35=[[0, .5], [9, .5]])
# 2: abraco por tras, dois rostos
sala(1.4, cam_dupla([.05, 1.25, -.4]), dict(T=g("TONHO35", [.16, -.68], -4, corpo=gi, sente=[[0, "gargalhada"]], olha=[[0, "lente"]], toca=[[.20, 9, "E", [.10, 1.25, -.06]], [.20, 9, "D", [-.27, 1.35, -.35]]]), P=g("TEO35", [0, -.42], -2, corpo=ve, sente=[[0, "surpreso"], [.7, "indignado28", .12]], olha=[[0, "lente"]])))
# 3: familia na sala, idades diferentes
sala(2.8, cam_gigante([.0, 1.0, -.3], vista=3.0, ate=2.8), dict(N=g("NILDA35", [-.60, -.25], 34, faz=[[0, "cobra35"]], sente=[[0, "bravo"]], olha=[[0, "S.cabeca"]]), S=g("SEUPAULO35", [.66, -.35], -30, faz=[[0, "disfarca35"]], sente=[[0, "amarelo"]], olha=[[0, "lente"]]), J=g("PEDRO35", [.0, -.85], 0, faz=[[0, "conversa35"]], sente=[[0, "riso"]], olha=[[0, "S.cabeca"]])))
# 4: rua, do rosto ao mundo
E.append(dict(t=4.2, mundo="tardinha", camera=cam_mundo([.0, 1.18, 1.45], [.1, 1.0, -1.3], ate=6.5), gente=dict(J=g("JANA35", [-.42, 1.5], 14, faz=[[0, "conversa35"]], sente=[[0, "feliz"]], olha=[[0, "lente"]]), D=g("DUDU35", [.42, 1.4], -14, faz=[[0, "cintura35"]], sente=[[0, "orgulho"]], olha=[[0, "J.cabeca"]]), C=g("CAMILA35", [1.3, -.2], -30, faz=[[0, "conversa35"]], sente=[[0, "feliz"]], olha=[[0, "Z.cabeca"]]), Z=g("SEUZE35", [2.1, -.1], -60, faz=[[0, "cansado35"]], sente=[[0, "calmo"]], olha=[[0, "C.cabeca"]])), calma35=1.0, luzes35=[luz_rosto(0, 2.0, 3.2)], desfoque=.4, nivel="A"))
json.dump(dict(dur=5.6, kits=K0 + KITS35, porta=[[0, 0]], planos=fecha_plano(E), voz=[0] * 200, legendas=[], som=dict(auto=False, ambiente=[], musica=[], sons=[[.7, "portal_abre", .3, .1, 1]], choro35=[1.4, 5.0, 5.6]), estilo_legenda={"fonte": "FredokaForte", "tam": 92, "realce": "76E6BC", "contorno": "111111", "margem": 330}), open(sys.argv[1], "w"), ensure_ascii=False)
