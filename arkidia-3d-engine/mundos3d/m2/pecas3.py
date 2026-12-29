"""PECAS 3: monstro gigante, noiva, padre, vovo balao, boleto, nota, maquininha, presente, ceu e nuvens."""
from fis_ import *; from efeitos2 import Estrelas, tremor
Q_ = lambda *f: [x / 24 - 1e-6 for x in f]; ease = sua; sn = np.sin
_tx = texto
def texto(n, t, c, tam, cor, fundo=None, ext=True): return _tx(n, t, c, tam, cor, fundo or min(.012, tam * .055), ext)
def L_(a, b, t): return min(1, max(0, (t - a) / (b - a)))
GENTE.update(JULIA=("JANA", dict(pele="F2C7A6", cabelo="6E3A1C", blusa="FFFFFF", calca="FFFFFF", tenis="FFFFFF")), PADRE=("SEUPAULO", dict(pele="EFC4A4", cabelo="F1EEE8", blusa="26232E", calca="26232E", tenis="15131A")), VOVO=("JANA", dict(pele="F0C8AC", cabelo="E9E6EC", blusa="B77BE0", calca="6D4FC2", tenis="F08AA0")))
def base(d, y=(0, -1, 0)):                                                   # base com z no sentido de d e y perto de y
    z = un(np.asarray(d, float)); x = np.cross(np.asarray(y, float), z); x = x / max(1e-6, np.linalg.norm(x)); return np.c_[x, np.cross(z, x), z]
def ar(q, d):                                                                # leva o boneco inteiro para outro lugar (ex.: no ar)
    d = np.asarray(d, float); q["raiz"] = q["raiz"] + d
    for l in "ED": q["pe" + l][0] = np.asarray(q["pe" + l][0], float) + d
    return q
def ceu_g(*K):
    w_ = bpy.context.scene.world.node_tree; L = w_.links.new; tc = no_(w_, "ShaderNodeTexCoord"); sp = no_(w_, "ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); mr = no_(w_, "ShaderNodeMapRange", _From_Min=-1., _From_Max=1.); L(sp.outputs[2], mr.inputs[0]); rp = no_(w_, "ShaderNodeValToRGB"); L(mr.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = K[0][0]; e[0].color = (*hx(K[0][1]), 1); e[1].position = K[-1][0]; e[1].color = (*hx(K[-1][1]), 1)
    for p, c in K[1:-1]: e.new(p).color = (*hx(c), 1)
    L(rp.outputs[0], w_.nodes["Background"].inputs[0]); w_.nodes["Background"].inputs[1].default_value = 1.
AZUL = ((.0, "BFE6F2"), (.46, "D8EEF2"), (.56, "93D3F0"), (.70, "62B4EC"), (.86, "2F86D8"))
def nuvem(x, y, z, s, sem=1, n=14, cor="FFFFFF"):
    r = np.random.default_rng(sem); emite("nuv", "FFF6EC", .45)
    for _ in range(n): a = r.uniform(-1, 1); k = 1 - abs(a) * .6; bola("nu", (x + a * 2 * s, y + r.uniform(-.5, .5) * s, z + r.uniform(0, .6) * k * s), np.array([1.05, .8, .72]) * s * k * r.uniform(.5, .95), cor, "nuv", 16)
class Cob:                                                                   # O COBRADOR: 3,2 m, corpo unico, terno, gravata e chifres; rosto e bracos se mexem
    P0 = dict(cor="7C4DD6", clara="A77BF0", terno="2B2F4A", grav="E4483E", chif="FFB03A", olho="FFFFFF", pap="FFFFFF")
    def __init__(s, queimado=False):
        c = dict(s.P0); s.qm = queimado
        if queimado: c.update(cor="1E1B22", clara="2A262F", terno="141318", grav="3A2624", chif="3A3230", pap="55505A")
        s.c = c
        def corpo():
            caixa("mb", (0, 0, 2.05), (1.66, 1.12, 1.90), c["cor"], "blusa", .40, seg=5); caixa("mt", (0, 0, 1.12), (1.74, 1.20, .86), c["terno"], "blusa", .26, seg=4); caixa("mcam", (0, -.585, 1.24), (.46, .06, .60), c["pap"], "blusa", .03)
            for k in (-1, 1): caixa("mlap", (k * .33, -.60, 1.30), (.26, .06, .52), "3B4068" if not queimado else c["terno"], "blusa", .03, 0); caixa("mgol", (k * .15, -.635, 1.52), (.22, .06, .12), c["pap"], "blusa", .03); tubo("mch", [(k * .50, 0, 2.90), (k * .64, -.02, 3.12), (k * .60, -.06, 3.34)], [.15, .11, .03], c["chif"], "plast2", 14, 14); caixa("mor", (k * .86, .05, 2.30), (.16, .30, .34), c["clara"], "blusa", .07)
            caixa("mno", (0, -.665, 1.46), (.15, .08, .13), c["grav"], "blusa", .03); caixa("mgr", (0, -.655, 1.16), (.20, .05, .50), c["grav"], "blusa", .04); caixa("mcr", (.46, -.61, 1.02), (.32, .03, .20), "FFD23F" if not queimado else "4A4030", "plastico", .02); texto("mct", "COBRANÇA", (.46, -.632, 1.02), .055, "23232B")
            [tubo("mca", [(x, 0, 2.95), (x * 1.3, .02, 3.14), (x * 2.2, -.04, 3.22)], [.06, .045, .01], c["terno"], "cabelo", 10, 10) for x in (-.12, 0.02, .13)]
            if not queimado: [bola("msa", (x, -.545, z), (r, .03, r), c["clara"], "blusa", 14) for x, z, r in ((-.62, 2.62, .07), (.66, 2.66, .05), (.70, 1.95, .06), (-.70, 1.90, .05))]
        s.corpo = Move(corpo); s.eh = {k: np.array([k * .34, -.55, 2.36]) for k in (1, -1)}
        s.ol = {k: Move(lambda: bola("meo", s.eh[k], (.29, .20, .31), "FFFFFF", "plastico", 30), s.eh[k]) for k in (1, -1)}
        def pup(): bola("mpu", (0, 0, 0), (.135, .05, .15), "14101A", "plastico", 22); bola("mpb", (.045, -.045, .055), (.040, .016, .045), "FFFFFF", "plastico", 12)
        s.pu = {k: Move(pup) for k in (1, -1)}; s.so = {k: Move(lambda: caixa("mso", (0, 0, 0), (.50, .16, .13), c["terno"], "cabelo", .05, seg=3)) for k in (1, -1)}
        def serio(): caixa("mbo", (0, -.575, 1.86), (.78, .06, .10), "3A1024", "plastico", .03); [tubo("mpr", [(k * .24, -.60, 1.84), (k * .24, -.62, 2.02)], [.06, .008], "FFF6E0", "plastico", 10, 6) for k in (-1, 1)]
        def aberta(): bola("mba", (0, -.545, 1.84), (.46, .10, .26), "3A1024", "plastico", 30); caixa("mde", (0, -.63, 2.01), (.56, .05, .09), "FFF6E0", "plastico", .02); bola("mli", (0, -.60, 1.70), (.28, .06, .10), "F2657F", "plastico", 20); [tubo("mpr", [(k * .27, -.63, 1.66), (k * .27, -.655, 1.86)], [.06, .008], "FFF6E0", "plastico", 10, 6) for k in (-1, 1)]
        def riso(): u = np.linspace(-1, 1, 11); tubo("mrs", [(.50 * a, -.565, 1.76 + .20 * a * a) for a in u], [.07 + .05 * (1 - a * a) for a in u], "3A1024", "plastico", 14, 40); [caixa("mdt", (.085 * i, -.655, 1.795 + .20 * (.17 * i) ** 2), (.075, .05, .10), "FFF6E0", "plastico", .015) for i in range(-4, 5)]
        s.bo = dict(serio=Move(serio, (0, -.55, 1.86)), aberta=Move(aberta, (0, -.55, 1.90)), riso=Move(riso, (0, -.55, 1.86)))
        s.pe = {k: Move(lambda: (caixa("mpe", (k * .42, 0, .50), (.58, .66, .62), c["terno"], "blusa", .12), caixa("msp", (k * .42, -.10, .13), (.64, .92, .26), "15131A" if queimado else "8A4B2A", "plast2", .10), caixa("mso", (k * .42, -.10, .02), (.66, .95, .05), "FFF1D6" if not queimado else "201C20", "borracha", .02)), (k * .42, 0, .78)) for k in (1, -1)}
        s.br = {(k, i): Move(lambda: tubo("mbr", [(0, 0, 0), (0, 0, .5), (0, 0, 1)], [.20 - .02 * i] * 3, c["terno"], "blusa", 16, 6)) for k in (1, -1) for i in (0, 1)}
        s.ju = {(k, i): Move(lambda: bola("mju", (0, 0, 0), .205 - .015 * i, c["terno"], "blusa", 18)) for k in (1, -1) for i in (0, 1)}
        def mao(k):
            caixa("mpu", (0, 0, -.02), (.42, .38, .12), c["pap"], "blusa", .04); caixa("mpm", (0, 0, .20), (.40, .24, .36), c["cor"], "blusa", .09, seg=3); [caixa("mdd", (x, 0, .47), (.115, .15, .28), c["cor"], "blusa", .05, seg=3) for x in (-.135, 0, .135)]; caixa("mdp", (-k * .24, -.03, .26), (.13, .15, .26), c["cor"], "blusa", .05, seg=3)
        s.ma = {k: Move(lambda: mao(k)) for k in (1, -1)}
    def tudo(s): return [s.corpo, *s.ol.values(), *s.pu.values(), *s.so.values(), *s.bo.values(), *s.pe.values(), *s.br.values(), *s.ju.values(), *s.ma.values()]
    def some(s): [m.poe((0, 0, -90), None, False) for m in s.tudo()]
    def poe(s, o, g=0., esc=1., incl=0., tomba=0., maoE=(1.15, -.35, .75), maoD=(-1.15, -.35, .75), olhar=(0, 0), boca="serio", ab=1., cenho=0., sobe=0., pisca=0., perna=(0, 0), est=0., pup=1., sq=(1, 1, 1), vira=None):
        A = RZ_(g) @ RX_(incl) @ RY_(tomba) @ np.diag(np.asarray(sq, float)) * esc; o = np.asarray(o, float); W = lambda p: o + A @ np.asarray(p, float)
        def bota(m, p, M=np.eye(3), ver=True): m.poe(W(p) - m.p, A @ M, ver)
        bota(s.corpo, (0, 0, 0)); R = {}
        for k in (1, -1):
            ez = max(.06, 1 - pisca); q = s.eh[k] + [0, -.10 * est, -.30 * est]; bota(s.ol[k], q, np.diag([1 - .10 * min(1, est), 1, ez * (1 + est)])); bota(s.pu[k], s.eh[k] + [olhar[0] * .13, -.185 - .10 * est, olhar[1] * .13 - .62 * est], np.diag([pup, 1, pup * ez]), pisca < .85)
            bota(s.so[k], s.eh[k] + [0, -.10, .34 + sobe * .16 - .10 * pisca], RY_(-k * cenho) @ np.eye(3))
        for n, m in s.bo.items(): bota(m, m.p, np.diag([1, 1, ab]), n == boca)
        for k, a in zip((1, -1), perna): bota(s.pe[k], s.pe[k].p, RX_(a))
        for k, h in ((1, maoE), (-1, maoD)):
            h = np.asarray(h, float); b = np.array([k * .80, -.02, 1.62]); d = h - b; n = np.linalg.norm(d); l = max(.80, n / 2 + 1e-3); dob = np.array([k * .8, .55, -.35]); dob = dob - un(d) * (dob @ un(d)); c = (b + h) / 2 + un(dob) * np.sqrt(max(0, l * l - n * n / 4))
            for i, (x, y) in enumerate(((b, c), (c, h))): B = base(y - x, (.1, .3, 1.)); bota(s.br[k, i], x, B @ np.diag([1, 1, np.linalg.norm(y - x)])); bota(s.ju[k, i], x)
            B = base(h - c, (0, -1, .15)) if vira is None else np.asarray(vira, float); bota(s.ma[k], h, B); R["E" if k == 1 else "D"] = W(h + B @ np.array([0, 0, .42]))
        R["olho"] = W((0, -.6, 2.36)); R["W"] = W; R["A"] = A; return R
def grava():                                                                 # gravatinha do noivo
    return Move(lambda: ([caixa("gv", (k * .052, 0, 0), (.085, .035, .075), "E4483E", "blusa", .014) for k in (-1, 1)], caixa("gvn", (0, -.008, 0), (.032, .042, .042), "B8302A", "blusa", .010)))
def poe_g(G, T, ver=True): G.poe(T.c.T["cabeca"] + T.c.R["peito"] @ np.array([0, -.150, -.055]), T.c.R["peito"], ver)
def boleto(tx="BOLETO", l=.5, h=.72):                                        # centro na origem, de frente para -y
    caixa("bol", (0, 0, 0), (l, .012, h), "FFFDF2", "papel", .003); caixa("bolf", (0, -.008, h * .38), (l * .92, .006, h * .16), "E4483E", "papel", .001); texto("bolt", tx, (0, -.014, h * .38), l * .20, "FFFFFF"); [caixa("boll", (0, -.008, h * z), (l * .8, .004, h * .035), "9AA3B5", "papel", .001) for z in (.20, .11, .02)]
    r = np.random.default_rng(5); [caixa("bolb", (x * l, -.008, -h * .30), (l * r.uniform(.010, .035), .004, h * .22), "1B1B22", "papel", .0005) for x in np.linspace(-.40, .40, 17)]
def boletinho(): caixa("bz", (0, 0, 0), (.30, .008, .42), "FFFDF2", "papel", .002); caixa("bzf", (0, -.006, .15), (.27, .004, .07), "E4483E", "papel", .001); caixa("bzf", (0, .006, .15), (.27, .004, .07), "E4483E", "papel", .001); [caixa("bzb", (x, s * .006, -.12), (.012, .004, .09), "1B1B22", "papel", .0005) for x in np.linspace(-.11, .11, 9) for s in (-1, 1)]
def nota(): caixa("nt", (0, 0, 0), (1., .014, .46), "F0B24A", "papel", .004); caixa("nt2", (0, -.009, 0), (.92, .004, .38), "FFE2A0", "papel", .001); bola("nt3", (0, -.010, 0), (.15, .006, .15), "E58A2E", "papel", 24); texto("nt4", "50", (0, -.020, 0), .20, "FFFFFF"); [texto("nt5", "50", (x, -.014, z), .10, "A8571A") for x, z in ((-.36, .10), (.36, -.10))]; texto("nt6", "REAIS", (.32, -.014, .11), .065, "A8571A")
def maquina(l1="DÉBITO OU", l2="CRÉDITO?"):                                  # maquininha 1 x 1.7, origem no centro
    caixa("mq", (0, 0, 0), (1., .34, 1.7), "FFC928", "plast2", .10, seg=4); caixa("mqt", (0, -.175, .40), (.80, .03, .52), "123B2E", "plastico", .03); texto("mq1", l1, (0, -.20, .50), .125, "7DF2A0"); texto("mq2", l2, (0, -.20, .30), .135, "7DF2A0")
    [caixa("mqb", (x, -.185, z), (.19, .05, .12), "2B2F4A", "plastico", .025) for x in (-.26, 0, .26) for z in (-.02, -.19, -.36)]; [caixa("mqc", (x, -.185, -.57), (.25, .05, .13), c, "plastico", .03) for x, c in ((-.29, "E4483E"), (0, "FFF3C4"), (.29, "3FA65A"))]
def presente(): 
    caixa("pr", (0, 0, .35), (.8, .8, .7), "E0559A", "plast2", .03); caixa("prv", (0, 0, .35), (.16, .82, .705), "FFD23F", "pano", .01); caixa("prh", (0, 0, .35), (.82, .16, .705), "FFD23F", "pano", .01)
def tampa(): caixa("tp", (0, 0, .75), (.88, .88, .14), "E0559A", "plast2", .03); caixa("tpv", (0, 0, .755), (.17, .90, .145), "FFD23F", "pano", .01); caixa("tph", (0, 0, .755), (.90, .17, .145), "FFD23F", "pano", .01); [bola("tl", (k * .17, 0, .93), (.18, .10, .12), "FFD23F", "pano", 20) for k in (-1, 1)]; bola("tln", (0, 0, .90), .075, "F2A92E", "pano", 14)
def etiq(): caixa("et", (0, 0, 0), (.62, .02, .30), "FFFDF2", "papel", .01); texto("et1", "P/ COBRADOR", (0, -.016, .05), .080, "E4483E"); texto("et2", "COM CARINHO", (0, -.016, -.07), .058, "23232B")
def bomba():
    emite("fogo", "FFB02A", 9); bola("bo", (0, 0, .22), .22, "23232B", "plastico", 30); caixa("bob", (0, 0, .45), (.12, .12, .07), "4A4A58", "ferro", .02); tubo("bop", [(0, 0, .47), (.04, 0, .56), (.12, -.02, .60)], .016, "E9D7A8", "pano")
def faisca(): emite("fogo", "FFB02A", 9); bola("fs", (0, 0, 0), .05, "FFFFFF", "fogo", 10); [tubo("fsr", [(0, 0, 0), (np.cos(a) * .13, .02, sn(a) * .13)], [.014, .002], "FFFFFF", "fogo", 6, 5) for a in np.arange(0, 6.2, .785)]
def cor_(c="FF4F7B", e=.05): a = np.linspace(0, 2 * np.pi, 40, endpoint=False); x = 16 * sn(a) ** 3 / 17; z = (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 17; n = 40; P = np.r_[np.c_[x, np.full(n, -e), z], np.c_[x, np.full(n, e), z], [[0, -e * 2.2, 0], [0, e * 2.2, 0]]]; objeto("cor", P, [(i, (i + 1) % n, 2 * n, 2 * n) for i in range(n)] + [(n + i, 2 * n + 1, 2 * n + 1, n + (i + 1) % n) for i in range(n)] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], MAT["plast2"], hx(c), liso=False)
class Noiva:
    def __init__(s, D):
        s.a = pessoa("JULIA", D); s.p = Papel("JANA", 2., 1.); r = np.random.default_rng(2)
        s.saia = Move(lambda: (girado("sa", [(.13, .60), (.17, .55), (.26, .36), (.36, .16), (.43, .02), (.42, .0), (.30, .02)], (0, 0, 0), "FFFFFF", "blusa", 44), [bola("saf", (np.cos(a) * .425, sn(a) * .425, .035), .045, "FFE3EE", "blusa", 10) for a in np.arange(0, 6.28, .30)], girado("sac", [(.185, .60), (.20, .57), (.185, .54)], (0, 0, 0), "FFC2D8", "blusa", 30)))
        def veu(): u, w = np.meshgrid(np.linspace(-1, 1, 16), np.linspace(0, 1, 14)); V = np.stack([u * (.15 + .20 * w), .10 + .07 * (1 - u * u) + .16 * w + .012 * sn(u * 14) * w, .27 - .85 * w], -1).reshape(-1, 3); objeto("ve", V, [(i * 16 + j, i * 16 + j + 1, (i + 1) * 16 + j + 1, (i + 1) * 16 + j) for i in range(13) for j in range(15)], MAT["blusa"], hx("FFFFFF")); [bola("vf", (np.cos(a) * .165, -sn(a) * .150, .275 + .015 * sn(a)), .036, ["FF8FB0", "FFFFFF", "FFD23F"][i % 3], "plast2", 10) for i, a in enumerate(np.arange(-.3, 3.6, .32))]
        s.veu = Move(veu); s.buq = Move(lambda: ([bola("bq", r.uniform(-.075, .075, 3) * [1, 1, .7], .042, ["FF5C8A", "FFFFFF", "FFD23F", "FF8FB0"][i % 4], "plast2", 10) for i in range(17)], tubo("bqc", [(0, 0, 0), (0, 0, -.17)], [.03, .02], "4F9A52", "plast2")))
    def poe(s, t, d=(0, 0, 0), buq=True, ver=True):
        q, c = s.p.pose(t); ar(q, d); s.a.poe(q, c); C = s.a.c; s.saia.poe(C.T["bacia"] - [0, 0, .555], C.R["raiz"] @ np.diag([1 + .03 * sn(t * 5), 1 + .03 * sn(t * 5 + 1), 1]), ver); s.saia.p = np.zeros(3); s.veu.poe(C.T["cabeca"], C.R["cabeca"], ver); h = (C.T["maoE"] + C.T["maoD"]) / 2; s.buq.poe(h + C.R["peito"] @ np.array([0, -.05, .10]), C.R["peito"], ver and buq); 
        if not ver: some(s.a)
def batina(): caixa("bt1", (0, -.005, .0), (.12, .06, .035), "FFFFFF", "blusa", .01)
class Bal:                                                                   # vovo que virou balao
    def __init__(s, D, x, y, z, e=1.): s.a = pessoa("VOVO", D); s.p = Papel("JANA", 5., .6).fica(0, 0, 0, .12); s.p.em(0, cara="riso", maoE=("p", (.14, -.05, .20), None), maoD=("p", (.16, -.02, .02), None)); s.o = np.array([x, y, z], float); s.e = e; s.fio = Move(lambda: (tubo("bf", [(0, 0, .30), (.03, 0, -.3), (-.03, 0, -.8), (.02, 0, -1.3)], .008, "FFFFFF", "pano"), caixa("bn", (0, 0, .27), (.08, .08, .06), "E4483E", "plast2", .02)))
    def poe(s, t, ver=True):
        if not ver: some(s.a); s.fio.poe((0, 0, -90), None, False); return
        o = s.o + [.06 * sn(t * 1.3), 0, .10 * sn(t * 1.9)]; R = RY_(7 * sn(t * 1.6)) * s.e
        def f(v): k = np.sqrt(np.clip(1 - ((v[:, 2] - .60) / .36) ** 2, 0, 1))[:, None] * (v[:, 2:3] < .93); w = v.copy(); w[:, :2] = v[:, :2] * (1 + np.array([[1.0, 1.9]]) * k); return w @ R.T + o
        s.a.corta = f; q, c = s.p.pose(t); s.a.poe(q, c); s.fio.poe(o, R)
