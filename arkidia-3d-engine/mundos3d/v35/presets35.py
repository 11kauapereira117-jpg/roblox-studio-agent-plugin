"""Presets aprovados em previa: cameras, luzes, portal e interacoes prontas. Tudo devolve pedacos do ep.json; tempos em segundos. Uso no ep.py: from presets35 import *"""
import math
from acoes35 import *
from acoes35 import k
from direcao35 import *
def cam(nome, alvo, vista, lente, az, el, **q): return dict(nome=nome, alvo=alvo, vista=vista, lente=lente, az=az, el=el, **q)
def g(q, em, giro=0, **x): return dict(q=q, em=em, giro=giro, foco=True, ouve=True, **x)
# ---------- cameras com motivo (alvo = ponto que importa; pode ser caminho [[t,x,y,z],...])
def cam_puxado(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=3.15, lente=24, az=-66, el=8, ate=2.8, az2=-26), **q})          # 3/4 baixa e larga, gira enquanto o caos cresce: abertura com fato impossivel
def cam_de_cima(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=3.1, lente=24, az=14, el=60, ate=2.8, az2=4), **q})           # aerea: algo sobe ate a lente e cai em alguem
def cam_close(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=1.12, lente=50, az=-6, el=1, ate=1.85, az2=0), **q})            # close que abre e acha a segunda pessoa
def cam_gigante(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=2.95, lente=24, az=-18, el=-15, ate=2.6, az2=-12), **q})      # rente ao chao: quem importa fica enorme
def cam_dupla(alvo, **q): return cam(**{**dict(nome="EMPURRA", alvo=alvo, vista=1.95, lente=50, az=-20, el=-3, ate=1.5, az2=8), **q})           # dois rostos, contato fisico
def cam_mundo(alvo, alvo2, **q): return cam(**{**dict(nome="REVELA", alvo=alvo, vista=1.95, lente=35, az=-3, el=3, ate=9.0, az2=6, el2=25, alvo2=alvo2), **q})     # grua: do rosto ao mundo inteiro
def cam_par(alvo, **q): return cam(**{**dict(nome="PUXA", alvo=alvo, vista=2.35, lente=35, az=-12, el=-6, ate=2.6, az2=-8), **q})               # os dois de pe, piada e reacao
# ---------- luzes
def luz_quente(forca=1.0, em=(-1.5, 1.9, .9)): return dict(em=list(em), cor="FFC98A", forca=forca, alcance=4.4)     # abajur de casa
def luz_rosto(x, y, z, forca=.8, alcance=2.4): return dict(em=[x, y, z], cor="FFE0BC", forca=forca, alcance=alcance)   # so para o olho brilhar
# ---------- pecas
def peca(nome, K, sombra=False): return dict(peca=nome, sombra=sombra, chaves=K)
def fixo(nome, p, gi=0, e=1): return peca(nome, [[-9, *p, gi, 0, 0, e], [99, *p, gi, 0, 0, e]])
def portal(em, esc, n="P"):                                                  # esc = [[t, tamanho],...]; .001 = fechado. Boca = em, raio perto de 1
    f = lambda d, z, vel: peca(d, [[t, em[0], em[1], em[2] + z, 0, 0, round(vel * max(-1, min(t, 9)), 1), max(.001, s)] for t, s in esc]); return {n + "A": f("portal35", 0, -170), n + "B": f("espiral35", .02, -260)}
def engolido_cuspido(nome, p, boca, ts, dur, v=None, cosp=None, alto=.03, deita=None, raio=.35, e=1, sombra=False):   # objeto parado -> engolido -> cuspido com velocidade v no instante cosp
    K = suga(p, boca, ts, dur, raio=raio, ini=-.5, e=e)
    if v: K = junta(K, solta([boca[0] + .3 * v[0] / 5, boca[1] + .1, boca[2] + .2], v, cosp, alto=alto, deita=deita, e=e))
    return peca(nome, K, sombra)
def bolo_na_cabeca(t0=-1): return [["massa35", "cabeca", [0, .432, -.01], [20, 0, 0], .74, t0, 99], ["vela35", "cabeca", [0, .492, -.01], [0, 0, 6], .95, t0, 99], ["creme35", "cabeca", [.078, .258, .200], [4, 0, 8], .85, t0, 99], ["creme35", "cabeca", [-.122, .085, .182], [4, 0, 120], .75, t0, 99]]      # vai em segura
def agarrado_na_mesa(ate, k=k):                                              # corpo na horizontal, sendo puxado para tras; solta em "ate" e cai em pe. As maos vao por "toca" na beira da mesa ate o mesmo instante
    ar = lambda j: dict(uarmE=[-150, 0, 6], farmE=[-10, 0, 0], uarmD=[-150, 0, -6], farmD=[-10, 0, 0], peE=[.12, .95 + .10 * j, -1.02, 70, 6], peD=[-.10, .98 - .10 * j, -.98, 74, -6]); n = max(2, int(ate / .10 + .001))
    return [k(.10 * i, quadril=[.02 * (-1) ** i, .98 + .015 * (-1) ** i, -.38], gira=[70, 0, 5 * (-1) ** i], torso=[4, 0, 5 * (-1) ** i], cabeca=[-48, 0, -4 * (-1) ** i], **ar((-1) ** i)) for i in range(n)] + [
        k(ate + .02, quadril=[0, .92, -.30], gira=[52, 0, 0], torso=[4, 0, 0], cabeca=[-36, 0, 0], uarmE=[-120, 0, 20], farmE=[-30, 0, 0], uarmD=[-120, 0, -20], farmD=[-30, 0, 0], peE=[.13, .55, -.75, 50, 6], peD=[-.13, .45, -.70, 50, -6]),
        k(ate + .22, quadril=[0, .47, -.02], gira=[14, 0, 0], torso=[20, 0, 0], cabeca=[-16, 0, 0], uarmE=[-40, 0, 40], farmE=[-40, 0, 0], uarmD=[-40, 0, -40], farmD=[-40, 0, 0], peE=[.16, 0, .06, 0, 12], peD=[-.17, 0, -.10, 0, -14])]
def fecha_plano(planos):                                                     # ordena e completa as chaves de move com 8 numeros: chamar antes de gravar
    planos.sort(key=lambda p: p["t"])
    for p in planos:
        for m in p.get("move", {}).values(): m["chaves"] = [q + [1] * (8 - len(q)) for q in map(list, m["chaves"])]
    return planos
KITS35 = ["sala35", "soltas35", "festa35"]
