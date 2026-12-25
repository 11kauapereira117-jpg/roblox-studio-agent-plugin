"""Assenta a pose logo depois de cada corte e mede pulos de 1 ou 2 quadros no video pronto.

  assenta(quadros, corte, quem, n)   copia a pose do quadro corte+n para os n anteriores (chamar antes de gravar o JSON)
  python3 cortes.py VIDEO.mp4 42 76  mostra, por corte, quanto a imagem muda nos 5 quadros seguintes

Sintoma: o primeiro quadro do plano ainda traz a mao ou o rosto do plano anterior e "salta" no seguinte.
"""
import copy, subprocess, sys


def assenta(quadros, corte, quem="h", n=1, coisas=()):
    bom = quadros[corte + n]
    for i in range(corte, corte + n):
        q = quadros[i]
        q["gente"][quem] = copy.deepcopy(bom["gente"][quem])
        for nome in coisas:
            novo = [c for c in bom["coisas"] if c[0] == nome]
            velho = [k for k, c in enumerate(q["coisas"]) if c[0] == nome]
            if len(novo) == len(velho):
                for k, c in zip(velho, novo): q["coisas"][k] = copy.deepcopy(c)


def _num(x, o):
    if isinstance(x, dict): [_num(x[k], o) for k in sorted(x)]
    elif isinstance(x, (list, tuple)): [_num(k, o) for k in x]
    elif isinstance(x, (int, float)): o.append(float(x))
    return o


def assenta_tudo(quadros, cortes, limite=3.0):
    """em cada corte, para cada personagem: se do 1o para o 2o quadro ele anda muito mais que do 2o para o 3o, e resto do plano anterior; copia a pose. Devolve [(corte, quem)]"""
    r = []
    for c in cortes:
        if c + 3 >= len(quadros): continue
        for quem in list(quadros[c]["gente"]):
            if not all(quem in quadros[c + k]["gente"] for k in (1, 2, 3)): continue
            for n in (2, 1):
                a, b, d = (_num(quadros[c + k]["gente"][quem], []) for k in (n - 1, n, n + 1))
                if not len(a) == len(b) == len(d): continue
                p = max((abs(x - y) for x, y in zip(a, b)), default=0); q = max((abs(x - y) for x, y in zip(b, d)), default=0)
                if p > .06 and p > limite * q + .02: assenta(quadros, c, quem, n); r.append((c, quem, n)); break
    return r


def mede(video, cortes):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "crop=iw:ih*.82:0:0,scale=320:148,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 148, 320).astype(float); d = np.abs(np.diff(a, axis=0)).mean((1, 2))
    return {c: [round(float(x), 1) for x in d[c:c + 5]] for c in cortes}


if __name__ == "__main__":
    for c, v in mede(sys.argv[1], [int(x) for x in sys.argv[2:]]).items():
        print(c, v, "OLHAR" if len(v) > 3 and max(v[:2]) > 2 * max(v[2:]) and max(v[:2]) > 4 else "ok")
