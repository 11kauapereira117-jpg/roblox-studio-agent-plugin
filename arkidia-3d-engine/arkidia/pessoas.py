"""Biblioteca de personagens por receita: idade + pele + cabelo + roupa + acessorios, tudo intercambiavel, sobre os modelos aprovados.

As receitas prontas ficam em biblioteca/personagens.json; um episodio pode trazer outras em "personagens" no roteiro, sem mexer em codigo:
{"BRUNA": {"idade": "adolescente", "pele": "media", "cabelo": "longo", "cor_cabelo": "castanho", "roupa": "moletom", "cores": ["C23A6A", "2A2C33"], "acessorios": ["oculos"]}}
Articulacoes, expressoes e contato sao os do elenco adulto (adulto.py). Criancas usam o elenco infantil aprovado (figurino.py): {"modelo": "NINO"}.
Trocar a roupa de alguem: {"base": "LUCAS", "roupa": "terno"}."""
import json
import os

from . import figurino
from .adulto import _CABELO, ELENCO

ARQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "personagens.json")
PELES = dict(clara="EFC4A2", media="D9A078", morena="B97A52", escura="8E5A3C", retinta="5F3A28")
CORES = dict(preto="1A1311", castanho="3A2418", claro="8A5A30", loiro="D9A84E", ruivo="A8482A", grisalho="A9A6A2", branco="E9E6E0", azul="2F5FA8", rosa="C8507A")
# altura (escala do corpo), largura, postura para a frente em graus
IDADES = dict(adolescente=(.92, .93, 2), adulto=(1, 1, 0), idoso=(.95, 1.06, 9), crianca=(.80, 1, 0))
_LADO = [(.955, .22, .40, .085, .70, .34, 3.6), (-.955, .22, .40, .085, .70, .34, 3.6)]
_TOPO = (0, .06, .88, 1.08, 1.10, .36)
CABELOS = dict(
    franja=_CABELO,
    curto=dict(volumes=ELENCO["GARCOM"]["volumes"], mechas=ELENCO["GARCOM"]["mechas"]),
    coque=dict(volumes=[_TOPO, (0, .52, .30, 1.08, .66, .84), (0, .62, 1.42, .44, .46, .40, 2.1), (1.0, .30, .42, .10, .34, .44), (-1.0, .30, .42, .10, .34, .44)], mechas=[([(-.6, .1, 1.1), (-.5, -.85, 1.32), (.0, -1.14, 1.16), (.6, -1.08, .84)], .075, .7)]),
    longo=dict(volumes=[_TOPO, (0, .60, -.15, 1.12, .60, 1.25), (1.02, .24, -.18, .17, .62, 1.12), (-1.02, .24, -.18, .17, .62, 1.12)],
               mechas=[([(-.1, -.2, 1.22), (-.45, -.85, 1.16), (-.86, -1.0, .72), (-1.02, -.82, .10)], .085, .7), ([(.0, -.2, 1.22), (.40, -.90, 1.18), (.82, -1.02, .78), (1.02, -.82, .10)], .085, .7)]),
    rabo=dict(volumes=[_TOPO, (0, .52, .30, 1.08, .66, .74), (0, 1.22, .62, .30, .30, .30, 2.1), (0, 1.40, -.05, .24, .26, .66, 2.2)], mechas=[([(-.6, .1, 1.1), (-.5, -.85, 1.32), (.0, -1.14, 1.16), (.6, -1.08, .84)], .075, .7)]),
    crespo=dict(volumes=[(0, .16, .92, 1.24, 1.20, .74, 2.1), (0, .60, .30, 1.20, .72, .86, 2.1), (1.0, .26, .56, .16, .58, .46, 2.1), (-1.0, .26, .56, .16, .58, .46, 2.1)], mechas=[]),
    calvo=dict(volumes=ELENCO["CHEFE"]["volumes"], mechas=[]),
    raspado=dict(volumes=[(0, .10, .80, 1.035, 1.05, .34), (0, .52, .34, 1.035, .62, .62)], mechas=[]),
    coberto=dict(volumes=[(0, .58, .30, 1.03, .54, .62), *_LADO], mechas=[]),
)


def _esc(h, k=.72):
    return "".join(f"{min(255, int(int(h[i:i + 2], 16) * k)):02X}" for i in (0, 2, 4))


_CAL = dict(tec_calca="tecido", tenis="1E1F24", sola="101014")
# cada roupa recebe duas cores: a principal (a) e a segunda (b)
ROUPAS = dict(
    camiseta=lambda a, b: dict(camisa=a, manga=a, curta=1, calca=b, tenis="F0EDE6", detalhe=_esc(a), pecas=[]),
    moletom=lambda a, b: dict(camisa=a, manga=a, tec_manga="malha", calca=b, tec_calca="malha", tenis="F0EDE6", detalhe="F1E9D8", pecas=[("capuz", a), ("bolso", a)]),
    jaqueta=lambda a, b: dict(camisa="EFE6D6", manga=a, calca=b, cargo=1, tec_calca="tecido", tenis="F0EDE6", detalhe="E2572B", pecas=[("sobrecamisa", a, "EFE6D6")]),
    polo=lambda a, b: dict(_CAL, camisa=a, manga=a, curta=1, calca=b, tenis="8A5A3A", detalhe=_esc(a), pecas=[("gola", a)]),
    social=lambda a, b: dict(_CAL, camisa=a, manga=a, calca=b, detalhe="3A3A40", pecas=[("gola", a)]),
    terno=lambda a, b: dict(_CAL, camisa="F5F3EE", manga=a, calca=a, detalhe="2A2A30", pecas=[("terno", a), ("gola", "F5F3EE", 0), ("gravata", b)]),
    jaleco=lambda a, b: dict(_CAL, camisa=a, manga="F4F6F7", calca=b, tenis="F4F6F7", detalhe=a, pecas=["jaleco"]),
    enfermagem=lambda a, b: dict(_CAL, camisa=a, manga=a, curta=1, calca=a, tenis="F4F6F7", detalhe=b, pecas=[("gola", b)]),
    escolar=lambda a, b: dict(_CAL, camisa="F4F3EE", manga="F4F3EE", curta=1, calca=b, tenis="F0EDE6", detalhe=a, pecas=[("gola", a), ("letra", "E.M.", .10, 1.02, .075, a)]),
    magia=lambda a, b: dict(_CAL, camisa="F1ECE3", manga=a, calca=_esc(a, .8), detalhe=b, pecas=[("terno", a), ("gola", "F1ECE3", 0), ("gravata", b)]),
    atendente=lambda a, b: dict(_CAL, camisa=a, manga=a, curta=1, calca="23262E", detalhe=b, pecas=[("gola", b), ("avental", "23262E")]),
    cozinha=lambda a, b: dict(_CAL, camisa="F7F6F1", manga="F7F6F1", calca="3B3E46", detalhe=a, pecas=[("gola", "F7F6F1", 0), ("avental", a)]),
    obra=lambda a, b: dict(camisa="8C98A4", manga="8C98A4", curta=1, calca="4A5A74", tenis="A06A34", detalhe="3A2A20", sola="3A2A20", pecas=[("colete", a)]),
    esporte=lambda a, b: dict(camisa=a, manga=a, curta=1, shorts=1, meia=b, calca=b, tec_calca="malha", tenis="E9502C", detalhe=b, pecas=[("letra", "10", 0, .96, .34, b, 1)]),
    seguranca=lambda a, b: dict(_CAL, camisa=a, manga=a, calca=a, detalhe=b, pecas=[("gola", a), ("gravata", "101014"), ("letra", "SEGURANÇA", 0, 1.02, .085, "FFFFFF", 1)]),
)
ACESSORIOS = dict(oculos=lambda c: ("oculos", None, "1B1B1F"), oculos_escuros=lambda c: ("oculos",), bone=lambda c: ("bone", c, _esc(c)), touca=lambda c: "touca", capacete=lambda c: ("capacete_obra", "F5C32C"), chapeu_mago=lambda c: ("chapeu_mago", c),
                  fone=lambda c: ("fone", c), corrente=lambda c: "corrente", bigode=lambda c: ("bigode", c), barba=lambda c: ("barba", c))
COBRE = {"bone", "touca", "capacete", "chapeu_mago"}


def ficha(nome, r):
    """Receita -> ficha do motor."""
    if "modelo" in r:
        return dict(figurino.FICHAS[r["modelo"]], nome=nome, escala=r.get("escala", 1))
    base = dict(figurino.FICHAS[r["base"]]) if "base" in r else {}
    esc, gordo, curva = IDADES[r.get("idade", "adulto")]
    f = dict(base, nome=nome, adulto=True, roupa="adulta")
    if not base or "idade" in r:
        f.update(escala=esc, curva=curva)
        f["gordo"] = r.get("largura", gordo)
    elif "largura" in r:
        f["gordo"] = r["largura"]
    if r.get("barriga"):
        f["barriga"] = 1
    if not base or "pele" in r:
        f["pele"] = PELES.get(r.get("pele", "media"), r.get("pele"))
    if not base or "cor_cabelo" in r:
        c = r.get("cor_cabelo", "grisalho" if r.get("idade") == "idoso" else "castanho")
        c = CORES.get(c, c)
        f.update(cor_cabelo=c, sobrancelha=_esc(c, .75))
    f.setdefault("iris", r.get("iris", "4A2C18"))
    for k in ("estilo", "cor_fio", "cor_ponta"):
        if k in r:
            f[k] = r[k]
    ac = r.get("acessorios", [])
    nomes = [a if isinstance(a, str) else a[0] for a in ac]
    if not base or "cabelo" in r:
        f.update(CABELOS.get(r.get("cabelo", "curto"), CABELOS["curto"]), corte=r.get("cabelo", "curto"))
    if COBRE & set(nomes):
        f.update(CABELOS["coberto"], corte="coberto")
    if not base or "roupa" in r:
        for k in ("curta", "shorts", "meia", "cargo", "tec_manga", "tec_calca", "sola", "cinto", "sem_camisa"):
            f.pop(k, None)
        f.update(traje=r.get("roupa", "camiseta"), cores_traje=r.get("cores", ("3A6FC0", "2F3A4A")))
        f.update(ROUPAS[r.get("roupa", "camiseta")](*r.get("cores", ("3A6FC0", "2F3A4A"))))
    f["pecas"] = [*f.get("pecas", ()), *(ACESSORIOS[a if isinstance(a, str) else a[0]](a[1] if not isinstance(a, str) else f["cor_cabelo"] if a in ("bigode", "barba") else r.get("cores", ("2A2C33",))[0]) for a in ac)]
    return f


def registrar(receitas):
    for n, r in receitas.items():
        figurino.FICHAS[n] = ficha(n, r)


with open(ARQ) as _f:
    BIBLIOTECA = json.load(_f)
registrar(BIBLIOTECA)
