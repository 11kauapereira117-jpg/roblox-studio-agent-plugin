"""MACIO 6: visual "brinquedo macio" (luz quente com contorno, sombra de contato, desfoque na frente e no fundo) e pecas de atuacao elastica.
Uso: from macio6 import *; macio() ANTES de criar bonecos (troca limpa()). Desenho: MODO=macio (padrao do faz4.sh). Pecas:
Boneco(nome, base, ficha, cabelo_, extra, k) personagem proprio com silhueta (cabelo e acessorios) e tamanho; listra(boneco, m) roupa vira pijama listrado, m = 0..1 por ponto; Goma() chiclete entre duas maos;
deita(q, A, pv, de) boneco no ar ou no chao; foca(...) camera com fundo desfocado; Frente(fn) objeto borrado perto da lente; outdoor, cartaz, caramelo; TEMA6 paleta de rua."""
from simples4 import *; from papel5 import folha
import bpy, numpy as np, os
FONTE = os.path.dirname(os.path.abspath(__file__)) + "/../../fontes/LilitaOne.ttf"
PIJ = ["F2669F", "FFF1EC", .085]                                             # listra A, listra B, largura do par (m)
TEMA6 = dict(par=["F7B58A", "FFD9A0", "F28C6A", "FFE8C7", "7FBFB2", "F4A07C"], det="FFF6E6", tol=["E5533D", "1E9C93", "F5A524"], copa=["7DB34A", "9CC653", "5F9A48"], asf="A3909A", cal=["F0D9BC", "E8CDAE", "F6E4CC"], ceu=("FFE9C4", "7EC4E6"), sol=("FFD092", 4.6, (-4.6, 3.4, 5.2)), amb=1.0, expo=-.02)
def macio_mat(n, r=.6, esp=.3, pelo=0., sss=0., borda=.30, listra_=False):   # cor da malha + contorno quente na beira + veludo
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; L = t.links.new; b = t.nodes["Principled BSDF"]; i = b.inputs; a = no_(t, "ShaderNodeAttribute", attribute_name="cor"); cor = a.outputs["Color"]
    if listra_:                                                              # alfa da cor = 0 -> pijama
        p = no_(t, "ShaderNodeAttribute", attribute_name="rep"); s = no_(t, "ShaderNodeSeparateXYZ"); L(p.outputs["Vector"], s.inputs[0]); q = no_(t, "ShaderNodeMath", operation="MULTIPLY"); L(s.outputs[2], q.inputs[0]); q.inputs[1].default_value = 6.2832 / PIJ[2]; e = no_(t, "ShaderNodeMath", operation="SINE"); L(q.outputs[0], e.inputs[0]); g = no_(t, "ShaderNodeMapRange", _From_Min=-.12, _From_Max=.12); L(e.outputs[0], g.inputs[0])
        x = no_(t, "ShaderNodeMix", data_type="RGBA"); L(g.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*hx(PIJ[0]), 1); x.inputs[7].default_value = (*hx(PIJ[1]), 1); y = no_(t, "ShaderNodeMix", data_type="RGBA"); L(a.outputs["Alpha"], y.inputs[0]); L(x.outputs[2], y.inputs[6]); L(cor, y.inputs[7]); cor = y.outputs[2]
    L(cor, i["Base Color"]); i["Roughness"].default_value = r; i["Specular IOR Level"].default_value = esp; i["Sheen Weight"].default_value = pelo; i["Sheen Roughness"].default_value = .45
    if sss: i["Subsurface Weight"].default_value = sss; i["Subsurface Radius"].default_value = (1, .4, .22); i["Subsurface Scale"].default_value = .02
    w = no_(t, "ShaderNodeLayerWeight", _Blend=.5); p = no_(t, "ShaderNodeMath", operation="POWER"); L(w.outputs["Facing"], p.inputs[0]); p.inputs[1].default_value = 3.2; k = no_(t, "ShaderNodeMath", operation="MULTIPLY"); L(p.outputs[0], k.inputs[0]); k.inputs[1].default_value = borda; z = no_(t, "ShaderNodeMix", data_type="RGBA"); z.inputs[0].default_value = .55; L(cor, z.inputs[6]); z.inputs[7].default_value = (*hx("FFC98A"), 1); L(z.outputs[2], i["Emission Color"]); L(k.outputs[0], i["Emission Strength"]); MAT[n] = m; return m
def macio():
    for n, r, e, p, ss, l in (("pele", .42, .40, .10, .20, 0), ("blusa", .50, .30, .30, 0, 1), ("calca", .50, .30, .30, 0, 1), ("malha", .50, .30, .30, 0, 1), ("tenis", .30, .5, 0, 0, 0), ("borracha", .4, .4, 0, 0, 0), ("cabelo", .36, .45, .1, 0, 0), ("bone", .45, .35, .3, 0, 0)): macio_mat(n, r, e, p, ss, .34, bool(l))
    for n, r, e, b in (("m_fosco", .62, .3, .10), ("m_brilho", .22, .5, .16), ("goma", .14, .6, .30)): macio_mat(n, r, e, 0, .25 * (n == "goma"), b)
    for n, r, e, em in (("c_fosco", .70, .3, 0), ("c_brilho", .28, .5, 0), ("c_luz", .6, .2, 1.6), ("c_luz2", .6, .2, .5)): n in MAT or liso(n, r, e, em)
def liga(s, am=2):                                                          # desenho do modo macio (anima3.py com MODO=macio)
    c = s.cycles; c.samples = int(os.environ.get("AMOSTRAS", am)); c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 1; c.adaptive_threshold = .06; c.denoising_prefilter = "ACCURATE"; c.denoising_input_passes = "RGB_ALBEDO"; s.render.use_persistent_data = True; [setattr(q.cycles, "emission_sampling", "NONE") for q in bpy.data.materials]; s.render.use_motion_blur = False; s.render.image_settings.compression = 15
    import leve4; leve4.sem_ao(False)
# ---------- personagem proprio
ROUPA6 = ("tronco", "manga", "calca", "quadril", "barra", "bainha", "punho", "gola", "lista", "anteb")
def peca(J, nome, vf, osso, mat, cor): w = np.zeros((len(vf[0]), len(OI))); w[:, OI[osso]] = 1; return dict(nome=nome, v=np.asarray(vf[0], float), f=np.array(vf[1]), w=w, mat=mat, cor=hx(cor))
def corpo6(base, ficha):                                                     # bloco de canto redondo, com dedos, punho, cotovelo, cintura e joelho dobrando macio
    vf, cf = B2.FICHA[base], B2.caixa
    def cx(a, b, z0, z1, x, y, r=.012, n=64, m=14, e=14, incl=None): h = z1 - z0; return cf(a, b, z0, z1, x, y, min(max(r, .20 * min(a, b)), h * .46) if h > .06 else r, n, m, min(e, 5.))
    B2.FICHA[base] = {**vf, **ficha}; B2.caixa = cx
    try: return B2.constroi(base)
    finally: B2.FICHA[base] = vf; B2.caixa = cf
class Rosto6(RostoS):
    def pecas(s, q):
        O = super().pecas(q); lb = getattr(s, "labio", None)
        for p in O:
            if lb and p["nome"] == "labio": p["cor"] = hx(lb)
        return O
class Boneco(Ator):
    def __init__(s, nome, base, ficha, cabelo_=None, extra=None, k=1., tira=(), manga=False, labio=None):      # cabelo_(Rosto) -> [(v, f, mat, cor)] ; extra(J) -> [peca(...)] ; tira = pecas que somem
        f, J, P = corpo6(base, ficha); P = [p for p in P if not p["nome"].startswith(("num", *tira))]; [p.pop("tubo", None) for p in P]; f["cab_tipo"] = "x"
        if manga: [p.update(mat="blusa", cor=hx(ficha["blusa"])) for p in P if p["nome"].startswith("anteb")]
        s.nome, s.f, s.o, s.pc, s.k = nome, f, {}, {}, k; s.c = Corpo(f, J, P + (list(extra(J)) if extra else [])); s.r = Rosto6(f); s.r.labio = labio; s.corta = (lambda v: v * k) if k != 1 else None
        if cabelo_: s.r._fx = [("lado", np.asarray(v), np.array(F), m, c if not isinstance(c, str) else hx(c), {}) for v, F, m, c in cabelo_(s.r)]
    def some(s): [setattr(o, "hide_render", True) for o in s.o.values()]
def mao_de(a, l): return (a.c.T["mao" + l] + a.c.M["mao" + l] @ np.array([0, 0, -.04])) * getattr(a, "k", 1.)
def listra(a, m):                                                            # m = 0 (roupa) .. 1 (pijama) ou fn(v em repouso) -> 0..1. Chamar DEPOIS de poe
    for n, ob in a.o.items():
        if ob.hide_render or not n.startswith(ROUPA6) or ob.data.materials[0].name.split(".")[0] not in ("blusa", "calca", "malha"): continue
        me = ob.data; N = len(me.vertices); c = np.empty(N * 4, np.float32); me.attributes["cor"].data.foreach_get("color", c); r = np.empty(N * 3, np.float32); me.attributes["rep"].data.foreach_get("vector", r); c[3::4] = 1 - (m(r.reshape(-1, 3)) if callable(m) else m); me.attributes["cor"].data.foreach_set("color", c); me.update()
def listra_fig(g):                                                           # figurante de pijama
    k = 0; me = g.corpo.o.data; c = np.empty(len(me.vertices) * 4, np.float32); me.attributes["cor"].data.foreach_get("color", c)
    for p in g.c.P:
        n = len(p["v"])
        if p["nome"].startswith(ROUPA6): c[k * 4 + 3:(k + n) * 4:4] = 0
        k += n
    me.attributes["cor"].data.foreach_set("color", c)
def desce(q, z):
    q["raiz"] = np.asarray(q["raiz"], float) + [0, 0, z]
    for l in "ED": q["pe" + l][0] = np.asarray(q["pe" + l][0], float) + [0, 0, z]
    return q
def rumo(cima, frente):                                                      # giro que leva "para cima do boneco" -> cima e "frente do boneco" -> frente
    Z_ = un(np.asarray(cima, float)); f = np.asarray(frente, float); f = un(f - Z_ * (f @ Z_)); Y_ = -f; return np.stack([np.cross(Y_, Z_), Y_, Z_], 1)
def deita(q, A, pv, de): q["mundo"] = (np.asarray(A, float), np.asarray(pv, float), np.asarray(de, float)); return q       # ponto pv do boneco (de pe, na origem) vai para o ponto de do mundo
def solta(q, x=0., y=0., z=0.):                                              # zera o corpo para posar por cima
    q["raiz"] = np.array([x, y, z]); q["gira"] = 0.
    for n in ("bacia", "cintura", "peito", "cabeca"): q[n] = np.zeros(3)
    for l, s in (("E", 1), ("D", -1)): q["pe" + l] = [np.array([s * .1 + x, y, z]), 0, 0, 0]
    q["elastico"] = 1.; q["elastico_perna"] = 1.; return q
def pega(q, l, p, k=1.): q["mao" + l] = ("m", np.asarray(p, float) / k); q["dirmix" + l] = None; q["elastico"] = 1.; return q
def amassa(t, t0, f=.22, w=22, am=6): v = np.exp(-(t - t0) * am) * np.cos((t - t0) * w) if t > t0 else 0.; return (1 + f * v * .6, 1 + f * v * .6, 1 - f * v)       # mola depois de um baque
# ---------- chiclete
class Goma:
    def __init__(s, cor="FF7DB6", n=7): s.n = n; s.cor = cor; s.f = [None] * n; r = np.random.default_rng(5); s.r = r.uniform(-1, 1, (n, 4)); s.b = [Move(lambda: bola("gm", (0, 0, 0), 1., cor, "goma", 22)) for _ in range(9)]
    def poe(s, a, b, t=0., r=.060, ver=True):                                # a, b = centro das duas maos
        if not ver: [m.poe((0, 0, -9), None, False) for m in s.b]; [setattr(o, "hide_render", True) for o in s.f if o]; return
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d) + 1e-6; e = d / L; u = un(np.cross(e, [0, 0, 1.]) + [0, 1e-4, 0]); w = np.cross(u, e)
        for i, m in enumerate(s.b):                                          # massa colada em cada mao, com gotas
            p, sg = (a, 1) if i % 2 else (b, -1); q = s.r[i % s.n]; k = r * (1.15 if i < 2 else .55 + .25 * abs(q[0])); o = p + (u * q[1] + w * q[2]) * r * .9 * (i > 1) + e * sg * r * (.25 + .4 * abs(q[3])); m.poe(o, np.eye(3) * k + np.outer(e, e) * k * .35, True)
        for i in range(s.n):
            q = s.r[i]; x = np.linspace(0, 1, 7)[:, None]; o = (u * q[0] + w * q[1]) * r * .95; c = a + d * x + o * (1 - .55 * np.sin(np.pi * x)) + np.array([0, 0, -1.]) * np.sin(np.pi * x) * (.05 + .10 * abs(q[2])) * min(1., L * 2.2) * (1 + .25 * np.sin(t * 17 + i)); fino = np.clip(.16 / (L + .10), .14, 1.) * (.7 + .3 * abs(q[3])); R = r * .42 * np.array([1.25, .75 * fino + .1, .45 * fino, .38 * fino, .45 * fino, .75 * fino + .1, 1.25]); V, F = fio(c, R, 26, 12, 1.)
            if s.f[i] is None: s.f[i] = objeto("gmf", V, F, MAT["goma"], hx(s.cor))
            else: encha(s.f[i], V, F, hx(s.cor)); s.f[i].hide_render = False
# ---------- camera e objeto na frente
def foca(onde, para, mm=30, foco=None, f=.9, tomba=0): camera(tuple(onde), tuple(para), mm, foco=tuple(para if foco is None else foco), f=f, tomba=tomba)
class Frente:                                                                # objeto borrado perto da lente: lado e alto em fracao da tela (-1..1)
    def __init__(s, fn): s.m = Move(fn)
    def poe(s, lado=0., alto=0., dist=.5, giro=0., esc=1., ver=True):
        if not ver: s.m.poe((0, 0, -9), None, False); return
        c = bpy.context.scene.camera; Q = np.array(c.rotation_quaternion.to_matrix()); h = 18 / c.data.lens * dist; s.m.poe(np.array(c.location) + Q @ np.array([lado * h * 9 / 16, alto * h, -dist]), Q @ RX_(-90) @ RY_(giro) * esc, True)
# ---------- coisas de cena
def letra(t, c, tam, cor, larg=None, giro=0, dona="lt"):
    o = texto(dona, t, (0, 0, 0), tam, cor, .006); o.data.font = bpy.data.fonts.load(FONTE, check_existing=True); o.data.space_line = .92; bpy.context.view_layer.update(); k = min(1, larg / max(o.dimensions.x, .01)) if larg else 1; o.scale = (k, k, 1); o.location = c; o.rotation_euler = (np.pi / 2, 0, np.radians(giro)); return o
def outdoor(linhas, x, y, z=2.3, l=2.8, h=1.3, fundo="E5533D", cor="FFF6E6", giro=0):      # linhas = [(texto, tamanho)]
    g = np.radians(giro); W = lambda a, b, c: (x + a * np.cos(g) - b * np.sin(g), y + a * np.sin(g) + b * np.cos(g), z + c); [tubo("od", [(W(s * l * .32, .08, 0)[0], W(s * l * .32, .08, 0)[1], -.07), W(s * l * .32, .08, h * .3)], .05, "6B5560", "m_fosco", 12) for s in (-1, 1)]
    caixa("od", W(0, .03, 0), (l + .14, .10, h + .14), "FFF6E6", "m_fosco", .05, giro); caixa("od", W(0, -.03, 0), (l, .06, h), fundo, "m_fosco", .03, giro); T = sum(q[1] for q in linhas); c = T * .55
    for t, q in linhas: letra(t, W(0, -.07, c - q * .5), q, cor, l * .9, giro); c -= q * 1.1
    [bola("odl", W(a, -.08, h / 2 + .07), .045, "FFD98A", "c_luz", 12) for a in np.linspace(-l / 2, l / 2, 9)]
def cartaz(linhas, x, y, z=.85, l=.46, h=.62, giro=0, poste_=True):         # linhas = [(texto, tamanho, cor)] ; um rosto apagado no meio
    g = np.radians(giro); W = lambda a, b, c: (x + a * np.cos(g) - b * np.sin(g), y + a * np.sin(g) + b * np.cos(g), z + c); poste_ and tubo("ct", [W(0, .05, h * .5), (W(0, .05, 0)[0], W(0, .05, 0)[1], -.07)], .032, "8A5B3C", "m_fosco", 10); caixa("ct", W(0, 0, 0), (l, .02, h), "FFF8E4", "m_fosco", .006, giro); [bola("ct", W(s * l * .42, -.015, h * .45), .014, "E5533D", "m_brilho", 10) for s in (-1, 1)]
    bola("ct", W(0, -.012, .035), (l * .16, .006, h * .13), "C9B79C", "m_fosco", 20); bola("ct", W(0, -.012, -.105), (l * .26, .006, h * .10), "C9B79C", "m_fosco", 20); letra("?", W(0, -.024, .035), h * .20, "FFF8E4", None, giro)
    for (t, q, c), b in zip(linhas, (h * .36, -h * .36)): letra(t, W(0, -.018, b), q, c, l * .88, giro)
def caramelo(): return Move(lambda: (bicho("DE9A45", "cao"), tubo("cr_", [(0, .30, .20), (.05, .38, .30), (.02, .41, .40)], [.026, .014], "DE9A45", "blusa"), [caixa("oc", (s * .052, -.176, .300), (.088, .020, .060), "17161C", "m_brilho", .014) for s in (-1, 1)], caixa("oc", (0, -.178, .315), (.05, .014, .014), "17161C", "m_brilho", .004), [caixa("oc", (s * .108, -.10, .315), (.012, .16, .014), "17161C", "m_brilho", .003) for s in (-1, 1)], tubo("cl_", [(.085 * np.cos(a), -.02 + .06 * np.sin(a), .205) for a in np.linspace(0, 6.29, 20)], .016, "1E9C93", "blusa", 8, 40)))
