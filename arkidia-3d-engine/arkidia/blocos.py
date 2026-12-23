"""Elenco em blocos do visual leve (roteiro com "visual": "blocos"): corpo compacto, cabeca grande e reta, rosto desenhado e cabelo em poucas pecas.

Mesmo esqueleto, mesmas receitas (pessoas.py), mesmos gestos e mesma exportacao do elenco adulto; so a forma muda. Cada pessoa tem cerca de 3 mil triangulos
(o adulto realista tem 65 mil) e cores chapadas, sem relevo. A cabeca fica na altura de sempre, entao cameras, assentos e contato continuam valendo."""
import math

from mathutils import Vector

from . import figurino, tinta
from . import personalizar as P0
from .adulto import CARAS, Adulto, RostoAdulto, _mapa, fosco
from .figurino import BRA, CAB, PER, TOR, _bvh, _peso_braco, _peso_perna, bloco, catmull_livre
from .malha import Malha, smooth
from .pecas import mat

H, Q, U = {"Head": 1.0}, {"LowerTorso": 1.0}, {"UpperTorso": 1.0}
ALT = .94


def mapa(osso, v, gordo=1.0):
    x, y, z = v
    s = 1 if x >= 0 else -1
    if osso == "Head":
        return Vector((x * 1.12, y * 1.10 - .004, 1.435 + (z - 1.205) * 1.15))
    zz = _mapa(osso, v, gordo).z * ALT
    if "Torso" in osso:
        return Vector((x * .95 * gordo, y * (1 + (gordo - 1) * 1.6), zz))
    if "Arm" in osso or "Hand" in osso:
        return Vector((s * (.40 + .28 * (gordo - 1) + (abs(x) - .418) * .86), y * .84, zz))
    return Vector((s * (.137 * gordo + (abs(x) - .1435) * .93), y * .92, zz))


def _cunha(m, base, ponta, larg, fundo, idx=0, peso=H):
    """Mecha: piramide de quatro lados entre dois pontos nas medidas da cabeca (-1..1)."""
    a, b = P0.mundo(base), P0.mundo(ponta)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0)))
    u = u.normalized() if u.length > .05 else Vector((1, 0, 0))
    v = u.cross(d).normalized()
    r = [m.add(a + u * larg * i + v * fundo * j, peso) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q = [m.add(a.lerp(b, .55) + u * larg * i * .78 + v * fundo * j * .78, peso) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = m.add(b, peso)
    for i in range(4):
        j = (i + 1) % 4
        m.face((r[i], r[j], q[j], q[i]), idx)
        m.face((q[i], q[j], t), idx)
    m.face(tuple(reversed(r)), idx)


def _cubo(m, x, y, z, idx=0, r=.035, q=.03, topo=1.0, peso=H):
    """Caixa macia dada por faixas (inicio, fim) nas medidas da cabeca."""
    a, b = P0.mundo((x[0], y[0], z[0])), P0.mundo((x[1], y[1], z[1]))
    c, d = (a + b) / 2, (b - a) / 2
    bloco(m, c.x, c.y, d.x, d.y, a.z, b.z, peso, r=r, q=min(q, d.z * .6), idx=idx, passo=1, forma=(lambda t: (1 + (topo - 1) * t,) * 2) if topo != 1 else None)


def _base(m, nuca=-.35, cima=1.16):
    _cubo(m, (-1.07, 1.07), (-1.02, 1.12), (.60, cima), q=.05, topo=.97)
    _cubo(m, (-1.07, 1.07), (.30, 1.13), (nuca, .75))
    for s in (-1, 1):
        _cubo(m, sorted((s * .95, s * 1.085)), (-.30, .45), (-.10, .75), q=.015)


def _franja(m, xs=((-.86, -.95), (-.45, -.30), (0, .22), (.45, .70), (.85, 1.0)), z=.50):
    for i, (a, b) in enumerate(xs):
        _cunha(m, (a, -.82, .98), (b, -1.17, z + .10 * (i % 2)), .075, .05, i % 2)


def _espetos(m):
    for i, (x, y, dx, dy, h) in enumerate(((-.6, -.6, -.35, -.5, 1.62), (0, -.7, .1, -.6, 1.78), (.6, -.6, .5, -.45, 1.66), (-.75, 0, -.6, .1, 1.70), (0, 0, -.1, .1, 1.95), (.75, 0, .65, .1, 1.72),
                                           (-.55, .65, -.5, .8, 1.60), (.1, .7, .2, .9, 1.76), (.65, .65, .7, .7, 1.58))):
        _cunha(m, (x, y, .95), (x + dx, y + dy, h), .10, .10, i % 2)


CORTES = {
    "curto": lambda m: (_base(m), _franja(m, ((-.75, -.55), (-.25, .05), (.3, .6)), .64)),
    "franja": lambda m: (_base(m), _franja(m), _cunha(m, (-.1, .1, 1.08), (.35, -.35, 1.42), .11, .08), _cunha(m, (.35, .35, 1.08), (.8, .1, 1.36), .09, .08, 1)),
    "espetado": lambda m: (_base(m), _espetos(m)),
    "longo": lambda m: (_base(m, -1.55, 1.18), *[_cubo(m, sorted((s * .93, s * 1.15)), (-.35, .80), (-1.35, .80), 1) for s in (-1, 1)], _franja(m, ((-.2, -.95), (.15, .80), (-.55, -1.04), (.5, 1.02)), .52)),
    "rabo": lambda m: (_base(m), _franja(m, ((-.5, -.2), (0, .5), (.45, .95)), .62), _cubo(m, (-.25, .25), (1.05, 1.32), (.45, .80), 1), _cubo(m, (-.34, .34), (1.16, 1.62), (-.95, .62), topo=1.25)),
    "coque": lambda m: (_base(m), _franja(m, ((-.5, -.2), (0, .5), (.45, .95)), .62), _cubo(m, (-.42, .42), (-.05, .75), (1.10, 1.62), 1, q=.06, r=.06)),
    "crespo": lambda m: ([m.superelipsoide(P0.mundo(c), *[k * .25 for k in r], 2.3, H, i % 2, 10, 7) for i, (c, r) in enumerate((((0, .12, 1.05), (1.35, 1.25, .62)), ((-.95, .3, .55), (.45, .95, .75)), ((.95, .3, .55), (.45, .95, .75)),
                                                                                                                                      ((0, .85, .35), (1.15, .5, .9)), ((-.5, -.55, 1.12), (.6, .5, .42)), ((.5, -.55, 1.12), (.6, .5, .42))))],),
    "raspado": lambda m: (_cubo(m, (-1.035, 1.035), (-.98, 1.05), (.62, 1.05), q=.04, topo=.98), _cubo(m, (-1.035, 1.035), (.25, 1.06), (-.1, .7))),
    "calvo": lambda m: (_cubo(m, (-1.08, 1.08), (.45, 1.13), (-.30, .45)), *[_cubo(m, sorted((s * .95, s * 1.10)), (-.25, .6), (-.05, .42), q=.015) for s in (-1, 1)]),
    "coberto": lambda m: (_cubo(m, (-1.05, 1.05), (.30, 1.10), (-.35, .70)), *[_cubo(m, sorted((s * .95, s * 1.06)), (-.35, .45), (-.10, .70), q=.015) for s in (-1, 1)]),
    "nenhum": lambda m: None,
}


class Bloco(Adulto):
    _mapa = staticmethod(mapa)

    def _cabeca(self):
        a, b, z0, z1 = CAB
        m = Malha()
        bloco(m, 0, 0, a, b, z0, z1, H, r=.075, q=.045, passo=.12)
        P0._cab.update(c=Vector((0, 0, (z0 + z1) / 2)), r=Vector((a, b, (z1 - z0) / 2)), bvh=_bvh(m))
        bloco(m, 0, 0, .10, .10, z0 - .05, z0 + .04, {"UpperTorso": .5, "Head": .5}, r=.05, q=.01, passo=1)
        self._ob(m, "Cabeca", [self.pele], 60)

    def _corpo(self):
        c = self.cfg
        nu, curta, shorts = c.get("sem_camisa"), c.get("curta"), c.get("shorts")

        def pt(z):
            u = smooth(.70, .78, z)
            return {"UpperTorso": u, "LowerTorso": 1 - u}
        cam, man, det = self.pele if nu else mat("malha", c["camisa"], .85), mat("tecido", c["manga"], .8), mat("liso", c["detalhe"], .6)
        cal = mat("jeans", c["calca"], .85)
        m = Malha()
        bloco(m, 0, 0, TOR[0], TOR[1], TOR[2] + .06, TOR[3], pt, r=.04, q=.030, passo=.11)
        if c.get("barriga"):
            bloco(m, 0, -TOR[1] - .015, .235, .070, .72, 1.03, {"UpperTorso": .6, "LowerTorso": .4}, r=.06, q=.07, passo=1)
        self._ob(m, "Camisa", [cam])
        m = Malha()
        for l, s in P0.LADOS:                                          # punho fechado simples e polegar
            x, z0, W = s * BRA["x"], BRA["z0"], {l + "Hand": 1.0}
            bloco(m, x, 0, BRA["w"] - .010, BRA["d"] - .012, z0 - .015, z0 + .16, lambda z, l=l: {l + "Hand": 1 - smooth(.70, .75, z), l + "LowerArm": smooth(.70, .75, z)}, r=.04, q=.030, passo=.06)
            bloco(m, x - s * .035, -BRA["d"] - .004, .036, .024, z0 + .030, z0 + .115, W, r=.016, q=.014, passo=1)
        self._ob(m, "Maos", [self.pele])
        m = Malha()
        for l, s in P0.LADOS:
            bloco(m, s * BRA["x"], 0, BRA["w"], BRA["d"], BRA["z0"] + .11, BRA["z1"], _peso_braco(l), r=.035, q=.030, passo=.05)
            if curta and not nu:
                bloco(m, s * BRA["x"], 0, BRA["w"] + .013, BRA["d"] + .013, .985, BRA["z1"] + .010, _peso_braco(l), r=.035, q=.028, idx=1, passo=.09)
            elif not nu:
                bloco(m, s * BRA["x"], 0, BRA["w"] + .008, BRA["d"] + .008, BRA["z0"] + .10, BRA["z0"] + .15, _peso_braco(l), r=.035, q=.012, idx=2, passo=1)
        self._ob(m, "Mangas", [self.pele if curta or nu else man, man, det])
        m = Malha()
        for l, s in P0.LADOS:
            x, w, d = s * PER["x"], PER["w"], PER["d"]
            if shorts:
                bloco(m, x, 0, w - .012, d - .012, .085, .50, _peso_perna(l), r=.035, q=.02, idx=1, passo=.05)
                bloco(m, x, 0, w + .004, d + .010, .365, PER["z1"] + .03, _peso_perna(l), r=.035, q=.02, passo=.05)
                bloco(m, x, 0, w - .006, d - .006, .10, .18, _peso_perna(l), r=.035, q=.01, idx=2, passo=1)
            else:
                bloco(m, x, 0, w, d, .085, PER["z1"] + .03, _peso_perna(l), r=.035, q=.02, passo=.05)
                bloco(m, x, 0, w + .008, d + .008, .100, .150, _peso_perna(l), r=.035, q=.012, passo=1)
        bloco(m, 0, 0, TOR[0] + .006, TOR[1] + .006, TOR[2] - .005, .735, Q, r=.04, q=.02, passo=1)
        self._ob(m, "Calca", [cal, self.pele, mat("malha", c.get("meia", "F2EFE8"), .9)])
        m = Malha()
        if not shorts:
            bloco(m, 0, 0, TOR[0] + .012, TOR[1] + .012, .695, .735, Q, r=.04, q=.006, passo=1)
            bloco(m, 0, -TOR[1] - .016, .034, .008, .690, .740, Q, r=.005, q=.003, idx=1, passo=1)
            self._ob(m, "Cinto", [mat("liso", c.get("cinto", "1C1A1C"), .5), mat("liso", "D9B65A", .4)])
        m = Malha()
        for l, s in P0.LADOS:
            x, w, F = s * PER["x"], PER["w"], {l + "Foot": 1.0}
            bloco(m, x, -.030, w + .008, .200, 0, .045, F, r=.05, q=.012, idx=1, passo=1)
            bloco(m, x, -.026, w, .190, .040, .135, F, r=.05, q=.035, passo=1)
            bloco(m, x, -.110, .070, .060, .115, .150, F, r=.02, q=.010, idx=2, passo=1)
        self._ob(m, "Tenis", [mat("liso", c["tenis"], .6), mat("liso", c.get("sola", "F2EADB"), .6), det])

    def _cabelo(self):
        c, m = self.cfg, Malha()
        corte = c.get("corte") or "franja"
        CORTES[corte](m)
        if not m.v:
            return
        t = tuple(int(c["cor_cabelo"][i:i + 2], 16) for i in (0, 2, 4))
        o = self._ob(m, "Cabelo", [mat("liso", c["cor_cabelo"], .7), mat("liso", "".join(f"{min(255, int(v * 1.22 + 10)):02X}" for v in t), .7)], 30)
        for p in o.data.polygons:
            p.use_smooth = corte == "crespo"

    def _juntar(self):
        super()._juntar()
        for o in self.col.objects:
            if o.type == 'MESH':
                tinta.unificar(o)


class RostoBloco(RostoAdulto):
    """Rosto desenhado: olho oval escuro com brilho; no susto vira olho branco arregalado. Sobrancelha e boca grossas para ler no celular."""
    PASSOS = 12

    def __init__(self, p):
        super().__init__(p)
        self.preto, self.branco, self.sobr = fosco("17120F"), fosco("FFFDF6"), fosco(p.cfg["sobrancelha"])

    def forma(self, borda, mt, camada, centro=None):
        m = Malha()
        cx, cz = centro or (sum(p[0] for p in borda) / len(borda), sum(p[1] for p in borda) / len(borda))
        o, N = m.add(self._pt(cx, cz, camada), H), len(borda)
        ids = [m.add(self._pt(x, z, camada), H) for x, z in borda]
        for i in range(N):
            m.face((o, ids[i], ids[(i + 1) % N]))
        return self._novo(m, mt)

    def elipse(self, cx, cz, rx, rz, mt, camada, corte=None, inc=0):
        b = []
        for i in range(24):
            a = 2 * math.pi * i / 24
            x, z = math.cos(a), math.sin(a)
            if corte:
                z = min(z, corte[0] + corte[1] * x)
            b.append((cx + rx * x, cz + rz * z + inc * x))
        return self.forma(b, mt, camada, (cx, cz - (.3 * rz if corte else 0)))

    def desenhar(self, nome, piscar=0, boca=0, olhar=0):
        k = CARAS[nome]
        cz, x0 = -.04, .37
        susto, feliz = k["abre"] > 1.1, nome in ("risada", "dormindo")
        for s in (-1, 1):
            x = s * x0 + olhar * (.5 if susto else 1.1) + k["px"]
            alt = max(-1, k["palp"] * (1 - piscar) - piscar)
            if feliz or alt < -.8:                                     # olho fechado: arco para cima (riso) ou para baixo (piscada)
                h = .085 if nome == "risada" else -.055
                self.traco([(x - .135, cz - h * .5), (x, cz + h), (x + .135, cz - h * .5)], .070, self.preto, 3, .7)
            elif susto:
                r = .205 * k["abre"] / 1.16
                self.elipse(s * x0, cz + .03, r + .028, (r + .028) * 1.10, self.preto, 1)
                self.elipse(s * x0, cz + .03, r, r * 1.10, self.branco, 2)
                self.elipse(x, cz + .03, k["iris"] * 1.05, k["iris"] * 1.15, self.preto, 3)
            else:
                c = (min(1, alt + .35), k["incl"] * -s) if alt < .5 or k["incl"] else None
                self.elipse(x, cz, .105, .185, self.preto, 2, c)
                if alt > .2:
                    self.elipse(x + .032, cz + .070 - (.05 if alt < .5 else 0), .034, .046, self.branco, 3)
                if c and alt < .5:
                    zt = cz + .185 * c[0]
                    self.traco([(x - .155, zt - c[1] * .15), (x, zt + .012), (x + .155, zt + c[1] * .15)], .050, self.preto, 4, .8)
            a, b, c3 = k["sobr"] if s < 0 else k["sobr2"]
            self.traco([(s * .19, a - .10), (s * .36, b - .10), (s * .56, c3 - .10)], .105, self.sobr, 3, .75)
        self._boca(k["tipo"], boca)

    def traco(self, pts, larg, mt, camada, ponta=.25):
        m, N = Malha(), self.PASSOS
        c = [catmull_livre(pts, i / N) for i in range(N + 1)]
        ant = None
        for i, (x, z) in enumerate(c):
            a, b = c[max(0, i - 1)], c[min(N, i + 1)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            d = math.hypot(dx, dz) or 1
            w = larg / 2 * (ponta + (1 - ponta) * min(1, math.sin(math.pi * i / N) * 2.2))
            ids = [m.add(self._pt(x - dz / d * w * k, z + dx / d * w * k, camada), H) for k in (-1, 1)]
            if ant:
                m.face((ant[0], ant[1], ids[1], ids[0]))
            ant = ids
        return self._novo(m, mt)

    def boca_aberta(self, cima, baixo, camada, dentes=.0, dentes_b=0, lingua=.35):
        N = self.PASSOS
        s, b = ([catmull_livre(q, i / N) for i in range(N + 1)] for q in (cima, baixo))

        def faixa(t0, t1, mt, cam, i0=0, i1=N, curva=0):
            m, ant = Malha(), None
            for i in range(i0, i1 + 1):
                u0 = t0 - curva * math.sin(math.pi * (i - i0) / (i1 - i0))
                ids = [m.add(self._pt(*(s[i][k] + (b[i][k] - s[i][k]) * u for k in (0, 1)), cam), H) for u in (u0, t1)]
                if ant:
                    m.face((ant[0], ids[0], ids[1], ant[1]))
                ant = ids
            self._novo(m, mt)
        faixa(0, 1, self.boca, camada)
        if lingua:
            faixa(1 - lingua * .25, 1, self.lingua, camada + 1, 2, N - 2, lingua)
        if dentes:
            faixa(0, dentes, self.branco, camada + 2, 1, N - 1)
        if dentes_b:
            faixa(1 - dentes_b, 1, self.branco, camada + 2, 2, N - 2)
        self.traco(cima, .045, self.preto, camada + 3, 1)
        self.traco(baixo, .045, self.preto, camada + 3, 1)


def adaptar(f):
    """Ficha infantil ou antiga no corpo em blocos."""
    if f.get("adulto"):
        return f
    return dict(f, adulto=True, roupa="adulta", pecas=[], escala=f.get("escala", 1) * .76, corte=f.get("corte", "curto"), detalhe=f.get("detalhe", "F2C23A"), tenis=f.get("tenis", "F0EDE6"))
