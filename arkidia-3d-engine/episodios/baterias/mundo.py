"""blender -b -P mundo.py -- SAIDA parte: gente | objetos | avenida | salas"""
import os, sys, time
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, "..", "..", "mundos3d"))
import energia as N
from forma import Q, contato, limpar, objeto, salvar
SAI, QUE = sys.argv[sys.argv.index("--") + 1:][:2]; T = time.time(); limpar(); P = dict
if QUE == "gente":
    import gente; Q[0] = .85
    for n, f in {"MAE": P(pele="D9A07A", camisa="4E7A74", calca="3A3E4E", tenis="7A4A3E", cab="coque", cabc="1E1512", cab2="A8322E", avental="C8A878", detalhe="7A3A30", gordo=1.05, iris="3A2418", sobr=1.2),
                 "GUARDA": P(pele="8A5A3C", camisa="2A3A56", calca="1E2636", tenis="121216", cab="liso", cabc="14100E", chap="bone", chapc=("1E2A44", "0E1220"), detalhe="C8A84A", gordo=1.10, bigode="1A1412", sobr=1.4),
                 "VENDEDOR": P(pele="B98A66", camisa="2A2A2E", calca="26242A", tenis="16161A", cab="liso", cabc="2A2018", chap="palha", chapc=("3A3228", "16120E"), jaqueta="4E4436", barba="2E2620", oculos="101012", nariz=1.4),
                 "MOTORISTA": P(pele="A8704C", camisa="8AA0B4", calca="2A3040", tenis="16161A", cab="curto", cabc="4A4642", chap="bone", chapc=("3A5A7E", "1E2A3A"), bigode="4A4642", detalhe="7A2E28", gordo=1.18, nariz=1.3),
                 "PROF": P(pele="E0B08E", camisa="D8D0C0", calca="4A4038", tenis="2A2420", cab="longo", cabc="8A8078", cab2="8A8078", jaqueta="5E4A5E", detalhe="7A3A4A", oculos="3A2A28", sobr=1.4),
                 "RICO": P(pele="D8AC8C", camisa="E0DACC", calca="CFC6B4", tenis="B8923E", cab="curto", cabc="A8803E", cab2="A8803E", jaqueta="6A2E4A", detalhe="B8923E", gordo=1.15, bigode="8A6A34"),
                 "PREFEITO": P(pele="C89A78", camisa="D8D2C6", calca="26282E", tenis="16161A", cab="careca", cabc="6A625A", bigode="4A4038", jaqueta="2A2E3A", detalhe="7A2E28", gordo=1.25, nariz=1.7, sobr=1.3)}.items(): gente.ficha(n, **f)
elif QUE == "objetos":
    L = {k: getattr(N, k)() for k in "pilha carga raio tomada_rua plugue fio ultra carteira onibus caminhao moeda monte saco folha mesa pirata".split()}
    L |= {"placa": N.placa(), "quadro": N.placa(1.6, 1.0, "26383E", 0), "abaE": N.aba(1), "abaD": N.aba(-1)}
    O = {k: objeto(k, m) for k, m in L.items()}; contato([O[k] for k in ("tomada_rua", "ultra", "carteira", "onibus", "caminhao", "mesa", "saco", "monte", "abaE", "abaD")], .5, 9, .6)
elif QUE == "avenida": contato([objeto("A_" + k, m) for k, m in N.avenida().items()], 2.6, 8, .9)
else: [contato([objeto("S_" + k, getattr(N, k)())], .9, 9, .8) for k in ("rico", "escola", "fundo", "quarto", "beco", "usina", "cozinha")]
salvar(f"{SAI}/{QUE}.glb"); print("FEITO", QUE, round(time.time() - T, 1), "s", flush=True)
