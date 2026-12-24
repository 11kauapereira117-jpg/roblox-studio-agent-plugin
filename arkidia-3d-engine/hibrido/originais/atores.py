"""Desenha os bonecos originais: python atores.py direcao.json saida [--de 1 --ate N --passo 1 --pixels 2.2 --partes 4]. ARKIDIA_ANIME = copia do animeStudio com as dependencias instaladas."""
import argparse, json, os, shutil, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("direcao"), ap.add_argument("saida")
for n, v in (("de", 1), ("ate", 0), ("passo", 1), ("partes", 4)):
    ap.add_argument("--" + n, type=int, default=v)
ap.add_argument("--pixels", type=float)
a = ap.parse_args()
ANIME = os.environ["ARKIDIA_ANIME"]
BIB = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "biblioteca", "universo_tel")
os.makedirs(BIB, exist_ok=True)
pasta = ANIME + "/series/universo-tel"
d = json.load(open(a.direcao))
d["pixels"] = a.pixels or d.get("pixels", 2.2)
saida = os.path.abspath(a.saida)
shutil.rmtree(saida, ignore_errors=True)
os.makedirs(saida)
json.dump(d, open(saida + "/direcao.json", "w"))
alvo = pasta + "/src/zz_atores.ts"
if not os.path.exists(alvo) or open(alvo).read() != open(AQUI + "/atores.ts").read():       # varios planos em paralelo: troca de uma vez so
    shutil.copy(AQUI + "/atores.ts", f"{alvo}.{os.getpid()}")
    os.replace(f"{alvo}.{os.getpid()}", alvo)          # precisa morar dentro do motor para achar as dependencias dele
fs = list(range(a.de, (a.ate or d["quadros"]) + 1, a.passo))
t0, n = time.time(), min(a.partes, len(fs))
ps = []
for k in range(n):                                                       # pedacos seguidos: cada processo calcula a fisica uma vez
    q = fs[len(fs) * k // n:len(fs) * (k + 1) // n]
    ps.append(subprocess.Popen(["npx", "--no", "tsx", "src/zz_atores.ts", saida + "/direcao.json", saida, str(q[0]), str(q[-1]), str(a.passo)], cwd=pasta, env=os.environ | {"ARKIDIA_ORIGINAIS": BIB}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
for p in ps:
    o = p.communicate()[0]
    if p.returncode:
        sys.exit(o[-2500:])
falta = [f for f in fs if not os.path.isfile(f"{saida}/q_{f:05d}.json")]
if falta:
    sys.exit(f"Faltaram quadros: {falta[:9]}")
print(f"ATORES {len(fs)} quadros em {time.time() - t0:.1f} s")
