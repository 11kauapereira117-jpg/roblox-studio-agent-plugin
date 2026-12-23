"""Diretor de pos-producao: decide e aplica efeitos de som e de imagem depois do render. Nada aqui refaz quadro 3D.

planejar(rot, tempo, perfil) le o roteiro compilado e o tempo de cada palavra e devolve sons, silencios e efeitos visuais com hora marcada.
aplicar(...) desenha os efeitos em cada plano ja renderizado, em paralelo. Pacotes: impacto, susto, piada, magia, correria, brilho, suspense, triste, raiva."""
import json
import os
import subprocess
import sys
import zlib

import numpy as np
from lexico import EMOCOES, SOM, emocao, limpa, onde

# pacote: [(efeito, atraso, duracao, forca)]; o som do pacote toca junto
PACOTES = {
    "impacto": ([("flash", 0, .12, .8), ("zoom", 0, .55, 1), ("tremor", 0, .55, 1), ("poeira", .03, 1.1, 1)], "estrondo"),
    "susto": ([("zoom", 0, .8, 1.1), ("surpresa", 0, .55, 1), ("tremor", .05, .3, .4)], "susto_leve"),
    "piada": ([("zoom", 0, .9, .7)], "estalo"),
    "magia": ([("magia", 0, 1.6, 1), ("brilhos", 0, 1.6, 1)], "brilho"),
    "correria": ([("linhas", 0, .9, 1), ("tremor", 0, .9, .25)], "ar_rapido"),
    "brilho": ([("brilhos", 0, 1.3, 1), ("zoom", 0, .7, .5)], "plim"),
    "suspense": ([("suspense", 0, 9, 1)], None),
    "triste": ([("triste", 0, 9, 1)], None),
    "raiva": ([("raiva", 0, 1.2, 1), ("tremor", 0, .5, .4), ("zoom", 0, .6, .6)], "batida"),
}
FORTES = {"chocado": "susto", "indignado": "raiva", "bravo": "raiva", "genial": "brilho", "surpreso": "susto", "risada": "piada", "sarcasmo": "piada"}
CRIATURAS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "biblioteca", "criaturas.json")))
CONTINUO = {"suspense", "triste"}
NOITE = {"floresta": "grilos", "praca": "grilos", "praia": "grilos"}
AMBIENTE = {"nave": "zumbido", "caverna": "amb_sombrio", "dormitorio": None, "praia": "amb_agua", "ilha": "vento_longo"}
# acontecimento 3D (arkidia/magias.py): som do nascimento e som que fica enquanto dura
MAGICO = {"portal": ("feitico", "zumbido"), "vortice": ("vento_longo", "vento_longo"), "aura": ("brilho", None), "espiral": ("feitico", None), "raio": ("trovao", None), "explosao": ("explosao", None),
          "destrocos": ("pedras_rolam", None), "papeis": ("papel", None), "faiscas": ("sininho", None)}
VIRADA = {"portal", "explosao", "raio", "vortice"}                         # merecem subida antes, silencio e pancada
# efeito de tela so quando a palavra confirma o rosto: nada de efeito aleatorio
CABE = {"susto": {"susto", "medo", "pressa", "luta"}, "raiva": {"raiva", "luta"}, "brilho": {"vitoria", "magia", "alegria"}, "piada": {"piada", "vergonha"}}
TROCAS = {"susto": "flash_troca", "medo": "escurece", "misterio": "escurece", "tristeza": "escurece", "pressa": "chicote", "luta": "chicote", "magia": "clarao"}


def palavras(tempo):
    return sorted((q["inicio"] + f["t"] + w[1], w[0], f["quem"]) for q in tempo["planos"] for f in q["falas"] for w in f["palavras"])


def planejar(rot, tempo, perfil):
    cfg, fps = {"forca": 1, "respiro": 1.7, "sons_por_s": .9, **perfil.get("pos", {})}, tempo["fps"]
    P, W = {p["id"]: p for p in rot["planos"]}, palavras(tempo)
    sons, fx, silencios, ditos, crescendos, cortes, calma = [], [], [], {}, [], [], cfg.get("calma", 9)
    ult_pac = {}
    ult, usado, ant, ant_emo = -9.0, {}, None, None

    def som(t, nome, g=1.0, d=None, folga=.45):
        """Um som por acontecimento: respeita o respiro e nao repete o mesmo som em 5 segundos."""
        if nome is None or t - usado.get(nome, -9) < 5 or any(abs(t - s[0]) < folga for s in sons if s[4]):
            return
        usado[nome] = t
        sons.append((round(max(0, t), 3), nome, g, d, True))
    for i, q in enumerate(tempo["planos"]):
        p, t0, d = P[q["id"]], q["inicio"], q["quadros"] / fps
        cen, _, hora = p["cena"].partition("_")
        ws = [w for w in W if t0 - .02 <= w[0] < t0 + d]
        emo = emocao(" ".join(w[1] for w in ws))
        for x in p.get("sons", []):                                          # o que o roteiro pediu sempre toca
            usado[x[0]] = t0 + x[1]
            sons.append((t0 + x[1], x[0], 1.0, d - x[1], x[0] not in ("cidade", "murmurio", "escritorio", "piscina", "magico", "monitor", "passaros", "grilos")))
        if cen in AMBIENTE and AMBIENTE[cen]:
            sons.append((t0, AMBIENTE[cen], 1.0, d, False))
        # troca de cenario
        if ant and ant != p["cena"]:
            tr = TROCAS.get(emo or ant_emo)                                  # sem emocao que peca transicao: corte seco
            if tr:
                fx.append(dict(efeito=tr, t=t0, d=.30, f=1, saida=tempo["planos"][i - 1]["id"], entrada=q["id"]))
            sons.append((max(0, t0 - .16), {"escurece": "ar_longo", "flash_troca": "ar_rapido", "clarao": "feitico"}.get(tr, "vento_curto"), .8 if tr else .5, None, False))
        # acontecimento magico: subida, musica crescendo, silencio curto e pancada; depois um fundo baixo enquanto dura
        virou = False
        for m in p.get("magia", []):
            nasce, fica = MAGICO[m["tipo"]]
            if m.get("idade"):
                if fica:
                    sons.append((t0, fica, .55, d, False))
                continue
            t = t0 + m.get("t", 0)
            if m["tipo"] in VIRADA and not virou:
                virou = True
                if t > 1.7:
                    sons.append((t - 1.6, "subida", .8, None, False))
                    silencios.append((t - .22, .28))
                    crescendos.append((max(0, t - 3.2), t - .22))
                fx += _pacote("impacto" if m["tipo"] != "portal" else "magia", t + .05, q["id"], cfg)
                ult = t
            sons.append((t + .02, nasce, 1.0 if m["tipo"] in VIRADA else .8, None, True))
            usado[nasce] = t
        # criatura em cena: anuncio, silencio e pancada
        for n, e in p.get("atores", {}).items():
            a = e.get("bicho")
            if a and n not in ditos.setdefault(cen, set()):
                ditos[cen].add(n)
                if t0 > 1.7 and not CRIATURAS.get(n.split("#")[0], {}).get("coisa"):
                    sons.append((t0 - 1.6, "subida", .8, None, False))
                    silencios.append((t0 - .22, .30))
                    crescendos.append((max(0, t0 - 3.2), t0 - .22))
                r = CRIATURAS.get(n.split("#")[0], {})
                sons.append((t0 + .02, r.get("voz", "rugido") if e.get("escala", 1) > .5 else "gemido", 1.0, None, False))
                fx += _pacote(r.get("pacote", "impacto"), t0 + .05, q["id"], cfg, d if r.get("pacote") == "suspense" else None)
                ult = t0
            elif a in ("ataca", "ruge"):
                som(t0 + .1, "rugido")
                fx += _pacote("impacto", t0 + .25, q["id"], cfg)
                ult = t0
        # reacao: o rosto que muda manda no efeito
        reage = None
        for n, e in p.get("atores", {}).items():
            r = e.get("rosto")
            if n == p["cam"].get("foco", n) and isinstance(r, list) and r[-1][1] in FORTES:
                reage = (t0 + r[-1][0] * d, FORTES[r[-1][1]])
            elif n == p["cam"].get("foco", n) and isinstance(r, str) and r in ("chocado", "indignado", "genial") and (i == 0 or P[tempo["planos"][i - 1]["id"]].get("atores", {}).get(n, {}).get("rosto") != r):
                reage = reage or (t0 + .06, FORTES[r])
        pac = next((x[0] for x in p.get("efeitos", [])), None)
        if reage and (emo not in CABE[reage[1]] or t0 - ult_pac.get(reage[1], -99) < calma):       # sem motivo no texto, ou o mesmo efeito ha pouco: so a atuacao
            reage = None
        if virou:
            pass
        elif pac:
            fx += _pacote(pac, t0 + .04, q["id"], cfg)
            som(t0 + .04, PACOTES[pac][1])
            ult = t0
        elif any(e.get("acao") == "correr" for e in p.get("atores", {}).values()):
            fx += _pacote("correria", t0, q["id"], cfg, d)
            som(t0, "corre_desenho", .8)
        elif reage and reage[0] - ult > cfg["respiro"]:
            fx += _pacote(reage[1], reage[0], q["id"], cfg)
            som(reage[0], PACOTES[reage[1]][1])
            ult = ult_pac[reage[1]] = reage[0]
        elif emo and EMOCOES[emo][2] in ("suspense", "triste"):
            fx += _pacote(EMOCOES[emo][2], t0, q["id"], cfg, d)
        elif emo and emo in ("magia", "vitoria", "luta") and t0 - ult > cfg["respiro"] * 1.5:
            fx += _pacote(EMOCOES[emo][2], t0 + .05, q["id"], cfg)
            som(t0 + .05, PACOTES[EMOCOES[emo][2]][1])
            ult = t0
        # palavra que tem som proprio
        for k, nome in onde(SOM, [w[1] for w in ws]):
            if sum(1 for s in sons if s[4] and ws[k][0] - 3 < s[0] <= ws[k][0]) < cfg["sons_por_s"] * 3:
                som(ws[k][0], nome, .9, max(.4, t0 + d - ws[k][0]))
        # pausa comica ou dramatica no fim da fala
        if p.get("sobra", 0) >= .35 and d > .9:
            t = t0 + d - p["sobra"] + .05
            vem = tempo["planos"][i + 1]["id"] if i + 1 < len(tempo["planos"]) else None
            if emo in ("piada", "vergonha"):
                cortes.append((t - .05, p["sobra"]))                          # a musica para para a graca aparecer
            elif vem and any(not m.get("idade") and m["tipo"] in VIRADA for m in P[vem].get("magia", [])):
                cortes.append((t - .05, p["sobra"]))
            if emo in ("piada", "vergonha"):
                som(t, ("ba_dum_tss", "trombone")[len(sons) % 2], .9)
            elif emo in ("medo", "susto", "misterio"):
                silencios.append((t, p["sobra"]))
                som(t + .05, "coracao", .8, p["sobra"])
        ant, ant_emo = p["cena"], emo or ant_emo
    return dict(sons=[s[:4] for s in sorted(sons, key=lambda s: s[0])], silencios=silencios, crescendos=crescendos, cortes=cortes, efeitos=fx)


def _pacote(nome, t, plano, cfg, dur=None):
    return [dict(efeito=e, t=round(t + a, 3), d=round(min(d, dur) if dur else d, 3), f=round(f * cfg["forca"], 2), plano=plano) for e, a, d, f in PACOTES[nome][0]]


# ---- desenho -----------------------------------------------------------------------------------------

def _tela(W, H):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (x - W / 2) / min(W, H) * 2, (y - H * .46) / min(W, H) * 2
    return x, y


class Pincel:
    """Camadas prontas do tamanho do video, feitas uma vez por processo."""

    def __init__(self, W, H):
        import cv2
        self.cv, self.W, self.H = cv2, W, H
        w, h = W // 4, H // 4
        x, y = _tela(w, h)
        r = np.hypot(x, y) / np.hypot(W, H) * min(W, H)
        self.vin = cv2.resize(np.clip((r - .42) / .62, 0, 1) ** 1.6, (W, H))[..., None]

    def raios(self, sem, n, dentro, larg, cor, alfa):
        """Riscos que entram pela borda apontando para o centro."""
        rnd, m = np.random.default_rng(sem), np.zeros((self.H, self.W), np.uint8)
        R = np.hypot(self.W, self.H) * .62
        c = np.array([self.W / 2, self.H * .46])
        for a in np.arange(n) * 2 * np.pi / n + rnd.uniform(-.5, .5, n) * 2 * np.pi / n:
            u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
            i, l = min(self.W, self.H) * dentro * rnd.uniform(.9, 1.6), min(self.W, self.H) * larg * rnd.uniform(.4, 1.3)
            self.cv.fillPoly(m, [np.int32([c + u * i, c + u * R + v * l, c + u * R - v * l])], 255, self.cv.LINE_AA)
        return m, cor, alfa

    def por(self, q, m, cor, alfa):
        a = (m.astype(np.float32) * (alfa / 255))[..., None] if m.ndim == 2 else m * alfa
        return (q * (1 - a) + np.float32(cor) * a)

    def brilho(self, q, sem, u, n=26, cor=(170, 240, 255)):
        rnd, m = np.random.default_rng(sem), np.zeros((self.H, self.W), np.uint8)
        s = min(self.W, self.H)
        for _ in range(n):
            x, y, r, f, v = rnd.uniform(0, 1), rnd.uniform(.08, .92), rnd.uniform(.006, .024), rnd.uniform(0, 1), rnd.uniform(.05, .16)
            k = max(0, np.sin(np.pi * ((u * 1.3 + f) % 1))) ** 2 * min(1, 4 * (1 - u), 6 * u + .3)
            if k < .06:
                continue
            c = np.array([x * self.W, (y - v * u) * self.H])
            R = r * s * k
            p = [c + (np.array([np.cos(a), np.sin(a)]) * (R if i % 2 == 0 else R * .22)) for i, a in enumerate(np.arange(8) * np.pi / 4)]
            self.cv.fillPoly(m, [np.int32(p)], 255, self.cv.LINE_AA)
        return self.por(q, m, cor, .95)

    def poeira(self, q, sem, u, n=20):
        rnd, m = np.random.default_rng(sem), np.zeros((self.H, self.W), np.uint8)
        s = min(self.W, self.H)
        for _ in range(n):
            lado = rnd.choice((-1, 1))
            x = self.W * (.5 + lado * (.18 + .55 * rnd.uniform() * (1 - (1 - u) ** 3)))
            y = self.H * (1.0 - .10 * rnd.uniform() - .10 * u)
            self.cv.circle(m, (int(x), int(y)), max(1, int(s * rnd.uniform(.03, .10) * (.4 + u))), 255, -1, self.cv.LINE_AA)
        return self.por(q, m, (196, 212, 226), .38 * (1 - u) ** 1.4)


def quadro(P, q, t, evs, sem):
    """Um quadro BGR (uint8) com todos os efeitos ativos no instante t (segundos do episodio)."""
    cv, W, H = P.cv, P.W, P.H
    z, dx, dy, g, borra, ant = 1.0, 0.0, 0.0, 0.0, 0, None
    for i, e in enumerate(evs):
        u = (t - e["t"]) / max(.001, e["d"])
        k, f = e["efeito"], e["f"]
        if "saida" in e:                                                     # transicao: metade em cada plano
            u = (t - e["t"]) / (e["d"] / 2)
            if abs(u) >= 1:
                continue
            a = 1 - abs(u)
            if k == "chicote":
                dx += W * .55 * a ** 2 * (-1 if u < 0 else 1)
                borra = max(borra, int(W * .16 * a))
            elif k == "zoom_troca":
                z *= 1 + .55 * a ** 2
                borra = max(borra, -int(6 * a + 1))
            elif k == "deslize":
                dy += H * .40 * a ** 2 * (-1 if u < 0 else 1)
                borra = max(borra, int(W * .02 * a))
            continue
        if not 0 <= u < 1:
            continue
        if k == "zoom":
            z *= 1 + .15 * f * (min(1, (t - e["t"]) / .10) if u < .72 else (1 - u) / .28)
        elif k == "tremor":
            a, s = (1 - u) ** 1.5 * .017 * f * min(W, H), t * 2 * np.pi
            dx += a * (np.sin(s * 11.3 + i) + .6 * np.sin(s * 17.9))
            dy += a * (np.sin(s * 13.7 + 2 * i) + .6 * np.sin(s * 19.1 + 1))
            g += .55 * f * (1 - u) * np.sin(s * 8.3)
            z *= 1 + .022 * f * (1 - u)
    if z != 1 or dx or dy or g:
        M = cv.getRotationMatrix2D((W / 2, H * .46), g, z)
        M[:, 2] += dx, dy
        q = cv.warpAffine(q, M, (W, H), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101)
    if borra > 1:
        q = cv.blur(q, (borra | 1, 1)) if any(e["efeito"] == "chicote" for e in evs) else cv.blur(q, (1, borra * 3 | 1))
    elif borra < 0:
        q = cv.GaussianBlur(q, (0, 0), -borra * W / 1080)
    x = None
    for i, e in enumerate(evs):
        u, k, f = (t - e["t"]) / max(.001, e["d"]), e["efeito"], e["f"]
        if "saida" in e:
            u = (t - e["t"]) / (e["d"] / 2)
            a = 1 - abs(u)
            if a > 0 and k in ("escurece", "flash_troca", "clarao"):
                x = q.astype(np.float32) if x is None else x
                cor = {"escurece": (10, 4, 4), "flash_troca": (255, 255, 255), "clarao": (255, 214, 190)}[k]
                x = x + (np.float32(cor) - x) * a
            continue
        if not 0 <= u < 1 or k in ("zoom", "tremor"):
            continue
        x = q.astype(np.float32) if x is None else x
        s = sem + i * 101
        if k == "flash":
            x = x + (255 - x) * (.75 * f * (1 - u))
        elif k == "surpresa":
            m, c, a = P.raios(s + int(t * 12), 34, .62, .030, (255, 255, 255), .92 * min(1, 3 * (1 - u)))
            x = P.por(x, m, c, a)
        elif k == "linhas":
            m, c, a = P.raios(s + int(t * 15), 46, .74, .015, (255, 255, 255), .62 * f * min(1, 5 * u + .2, 5 * (1 - u)))
            x = P.por(x, m, c, a)
        elif k == "brilhos":
            x = P.brilho(x, s, u)
        elif k == "poeira":
            x = P.poeira(x, s, u)
        elif k == "magia":
            a = .30 * f * min(1, 5 * u, 2 * (1 - u))
            x = P.por(x, P.vin, (255, 120, 190), a * 2.2)
        elif k == "raiva":
            x = P.por(x, P.vin, (30, 20, 215), .70 * f * min(1, 8 * u, 3 * (1 - u)))
        elif k == "suspense":
            x = P.por(x, P.vin, (26, 10, 8), .72 * f * (.86 + .14 * np.sin(t * 5)))
        elif k == "triste":
            c = (x @ np.float32((.114, .587, .299)))[..., None]
            x = (x * .62 + c * .38) * np.float32((1.05, .97, .90))
    return q if x is None else np.clip(x, 0, 255).astype(np.uint8)


def do_plano(entra, sai, W, H, fps, n, t0, evs, sem):
    """Le o plano pronto, desenha e grava com a mesma quantidade de quadros."""
    le = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", entra, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    es = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "13", "-g", "24", "-threads", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sai + ".tmp.mkv"], stdin=subprocess.PIPE)
    P, k = Pincel(W, H), 0
    while True:
        b = le.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        es.stdin.write(quadro(P, np.frombuffer(b, np.uint8).reshape(H, W, 3), t0 + k / fps, evs, sem).tobytes())
        k += 1
    es.stdin.close()
    if es.wait() or le.wait() or k != n:
        raise SystemExit(f"efeitos: {entra} saiu com {k} de {n} quadros")
    os.replace(sai + ".tmp.mkv", sai)


def aplicar(tempo, efeitos, onde_, pasta, tam, maquinas=None):
    """onde_: {plano: video pronto}. Devolve {plano: video com efeitos}; plano sem efeito continua o original. Cada processo desenha um plano."""
    os.makedirs(pasta, exist_ok=True)
    por, fps, r, fila = {}, tempo["fps"], dict(onde_), []
    for e in efeitos:
        for p in {e.get("plano"), e.get("saida"), e.get("entrada")} - {None}:
            por.setdefault(p, []).append(e)
    for q in tempo["planos"]:
        if q["id"] in por:
            sai = f"{pasta}/{q['id']}.mkv"
            fila.append((q["quadros"], [onde_[q["id"]], sai, *tam, fps, q["quadros"], q["inicio"], por[q["id"]], zlib.crc32(q["id"].encode()) % 99991]))
            r[q["id"]] = sai
    fila.sort(key=lambda x: -x[0])
    ps, n = [], maquinas or max(2, os.cpu_count() or 2)
    while fila or ps:
        while fila and len(ps) < n:
            ps.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), json.dumps(fila.pop(0)[1])]))
        ps[0].wait()
        if ps[0].returncode:
            for p in ps[1:]:
                p.wait()
            raise SystemExit("falha nos efeitos de pos-producao")
        ps.pop(0)
    return r


if __name__ == "__main__":
    do_plano(*json.loads(sys.argv[1]))
