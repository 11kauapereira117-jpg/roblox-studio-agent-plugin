"""Biblioteca de camera do motor longo V2: planos em coordenadas do ambiente, movimento com proposito e conferencia de variedade e de continuidade."""
import math
import numpy as np
CURVA = {"macio": lambda u: u * u * (3 - 2 * u), "reto": lambda u: u, "chega": lambda u: 1 - (1 - u) ** 2}


class Camera:
    def __init__(s): s.p = []; s.foco = []

    def plano(s, a, b, pos, alvo, fov, para=None, giro=0, treme=None, curva="chega", foco=""): s.foco.append(foco); s.p.append((a, b, np.array([*pos, *alvo, fov, giro], float), None if para is None else np.array([*para[0], *para[1], para[2], para[3] if len(para) > 3 else giro], float), treme, curva))

    def em(s, t):
        a, b, i, f, tr, cv = next((p for p in s.p if p[0] - 1e-6 <= t < p[1] - 1e-6), s.p[-1]); v = i if f is None else i + (f - i) * CURVA[cv]((t - a) / (b - a)); v = v.copy()
        if tr and tr[0] <= t < tr[0] + tr[1]: k = tr[2] * (1 - (t - tr[0]) / tr[1]); d = np.array([math.sin(t * 71), math.cos(t * 57), math.sin(t * 43)]) * k; v[:3] += d * .4; v[3:6] += d
        return [round(float(x), 4) for x in v]

    def tipo(s, p):                                           # frontal, perfil, alto, baixo, ombro... sai da geometria, nao da etiqueta
        d = p[2][3:6] - p[2][:3]; n = np.linalg.norm(d); el = math.degrees(math.asin(d[1] / n)); az = math.degrees(math.atan2(d[0], d[2])); return ("de cima" if el < -45 else "alto" if el < -14 else "baixo" if el > 6 else "nivel", round(az / 45) % 8, "perto" if n * p[2][6] < 55 else "medio" if n * p[2][6] < 90 else "geral")

    def conferir(s, dur):
        t = [s.tipo(p) for p in s.p]; r = [f"{a[0]:.2f}s repete o enquadramento do plano anterior {x}" for a, x, y in zip(s.p[1:], t[1:], t) if x == y]
        r += [f"{a[1]:.2f}s buraco entre planos" for a, b in zip(s.p, s.p[1:]) if abs(a[1] - b[0]) > 1e-6]; print(f"camera: {len(s.p)} planos em {dur:.1f} s ({len(s.p) / dur * 60:.0f} por minuto), {len(set(t))} enquadramentos diferentes"); [print("  aviso", x) for x in r]; return r

    def conferir_foco(s, tudo, cenario, fps=24):
        """Reprova sem renderizar: camera dentro de movel ou de gente, rosto do assunto fora do quadro, de costas, cortado ou tampado por outra cabeca ou movel."""
        r = []
        for (a, b, *_), foco in zip(s.p, s.foco):
            ruim = {}; n = 0
            for i in range(math.ceil(a * fps - 1e-6), min(math.ceil(b * fps - 1e-6), len(next(iter(tudo.values())))), 3):
                c = s.em(i / fps); o = np.array(c[:3]); f = np.array(c[3:6]) - o; f /= np.linalg.norm(f); d = np.cross(f, [0, 1, 0]); d /= np.linalg.norm(d); u = np.cross(d, f); tg = math.tan(math.radians(c[6] / 2)); n += 1
                bate = lambda k: ruim.__setitem__(k, ruim.get(k, 0) + 1)
                if any(all(x0[k] - .05 < o[k] < x1[k] + .05 for k in range(3)) for _, x0, x1 in cenario): bate("camera dentro de um movel")
                cb = {k: (q[i]["_j"]["cab"], q[i]["rosto"]) for k, q in tudo.items() if i < len(q) and q[i].get("_vis", True)}
                for k, ((p, _), _) in cb.items():
                    if np.linalg.norm(p - o) < .42: bate("camera encostada numa cabeca")
                for k in foco:
                    if k not in cb: bate(f"{k} fora de cena"); continue
                    (p, H), _ = cb[k]; q = p - o; z = q @ f; x, y = q @ d / (z * tg * 1.7778), q @ u / (z * tg); rr = .285 / (z * tg)
                    if z < .1 or abs(x) > 1.0 or abs(y) > 1.0: bate(f"rosto de {k} fora do quadro"); continue
                    if y + rr * 1.0 > 1.12 or y - rr > 1 or abs(x) + rr * .5 / 1.78 > 1: bate(f"cabeca de {k} cortada")
                    rosto = p + H[:, 2] * .27; v = rosto - o
                    if H[:, 2] @ (q / np.linalg.norm(q)) > .15: bate(f"{k} de costas")
                    elif H[:, 2] @ (q / np.linalg.norm(q)) > -.40 and rr > .12: bate(f"rosto de {k} mal aparece")
                    L = np.linalg.norm(v)
                    for k2, ((p2, _), _) in cb.items():
                        if k2 != k: t = np.clip((p2 - o) @ v / L / L, 0, 1); 
                        if k2 != k and t < .97 and np.linalg.norm(o + v * t - p2) < .29: bate(f"rosto de {k} tampado por {k2}")
                    for nome, x0, x1 in cenario:
                        if any(all(x0[j] < (o + v * t)[j] < x1[j] for j in range(3)) for t in np.linspace(.03, .95, 40)): bate(f"rosto de {k} tampado por {nome}"); break
            r += [f"{a:.2f}s {k} ({v * 100 // n}% do plano)" for k, v in ruim.items() if v / n > .2 or v >= 2]
        [print("  camera", x) for x in r]; return r
