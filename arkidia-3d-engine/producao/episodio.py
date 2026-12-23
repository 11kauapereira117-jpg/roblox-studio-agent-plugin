"""UM COMANDO POR EPISODIO: roteiro.json -> MP4 pronto, com narracao, legendas, efeitos e musica.

python3 episodio.py episodios/poste/roteiro.json --pasta /abs/trabalho --blender /abs/blender --godot /abs/Godot --voz /abs/modelos
        [--drive /abs/Drive/ARKIDIA] [--tamanho 720x1280[,1080x1920]] [--tela auto] [--exigir-gpu]

Cada plano tem uma chave: so e renderizado se a imagem dele mudou ou se faltou terminar. Mudar fala com a mesma duracao, musica,
efeitos ou legenda so refaz a montagem. Com --drive, planos prontos e narracao ficam em ARKIDIA/producao e o MP4 em ARKIDIA."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(AQUI)
sys.path.insert(0, MOTOR + "/godot")
import rodar as motor  # noqa: E402

BLOCO = 360                                   # quadros por abertura do Godot: abrir custa caro, perder um bloco tambem
FORA = {"rodar.py", "colab.py", "calibrar_cor.py", "validar_episodio.py", "README.md"}
SEM_GPU = 3                                   # codigo de saida


class Parada(RuntimeError):
    def __init__(self, texto, codigo=1):
        super().__init__(texto)
        self.codigo = codigo


def sha(*xs):
    return hashlib.sha256("\0".join(map(str, xs)).encode()).hexdigest()[:10]


def codigo(cena):
    """Tudo que pode mudar a imagem deste cenario: motor, projeto Godot, texturas e modelos."""
    h = hashlib.sha256()
    for d in ("arkidia", "godot", "assets", "biblioteca"):
        for raiz, pastas, nomes in os.walk(os.path.join(MOTOR, d)):
            pastas[:] = sorted(p for p in pastas if p not in ("__pycache__", "referencia", ".godot", "mapas"))
            for n in sorted(nomes):
                if n in FORA or n.startswith("cor_") and n != f"cor_{cena}.json":
                    continue
                a = os.path.join(raiz, n)
                h.update(os.path.relpath(a, MOTOR).encode() + hashlib.sha256(open(a, "rb").read()).digest())
    return h.hexdigest()[:10]


def copiar(a, b):
    """Copia inteira ou nada: um arquivo pela metade nunca vale como pronto."""
    os.makedirs(os.path.dirname(b), exist_ok=True)
    shutil.copyfile(a, b + ".parcial")
    os.replace(b + ".parcial", b)


class Diario:
    """Tempo real de cada etapa, somando as sessoes que cairam no meio."""

    def __init__(self, a, nome, inicio):
        self.arq = f"{a.guarda}/{nome}/diario.json" if a.guarda else f"{a.pasta}/diario.json"
        self.antes = json.load(open(self.arq)) if os.path.isfile(self.arq) else []
        self.inicio, self.s = inicio, dict(etapas={}, quadros=0, placa="", uso=[], total=0, fim=False)
        self.gravar()

    def gravar(self):
        self.s["total"] = round(time.time() - self.inicio, 1)
        os.makedirs(os.path.dirname(self.arq), exist_ok=True)
        json.dump([*self.antes, self.s][-40:], open(self.arq + ".parcial", "w"), indent=1)
        os.replace(self.arq + ".parcial", self.arq)

    def etapa(self, nome, t0):
        self.s["etapas"][nome] = round(self.s["etapas"].get(nome, 0) + time.time() - t0, 1)
        self.gravar()

    def resumo(self):
        juntas = [self.s]
        for x in reversed(self.antes):                                    # sessoes interrompidas deste mesmo video
            if x["fim"]:
                break
            juntas.append(x)
        def h(s):
            return f"{int(s) // 60} min {int(s) % 60:02d} s"
        L = [f"TEMPO TOTAL REAL: {h(sum(x['total'] for x in juntas))}" + (f" (em {len(juntas)} sessoes)" if len(juntas) > 1 else "")]
        for e in dict.fromkeys(k for x in juntas for k in x["etapas"]):
            L.append(f"  {e}: {h(sum(x['etapas'].get(e, 0) for x in juntas))}")
        n, r = sum(x["quadros"] for x in juntas), sum(x["etapas"].get("renderizacao", 0) for x in juntas)
        L.append(f"  quadros renderizados: {n}" + (f" ({n / r:.1f} por segundo, com abertura e gravacao)" if n and r else ""))
        uso = [u for x in juntas for u in x["uso"]]
        placa = next((x["placa"] for x in juntas if x["placa"]), "")
        if placa:
            L.append(f"  placa: {placa}" + (f" | uso da GPU: media {sum(x[1] for x in uso) / sum(x[0] for x in uso):.0f}%, pico {max(x[2] for x in uso)}%" if uso else ""))
        return "\n".join(L)


class Uso:
    """Le a ocupacao da placa enquanto o Godot trabalha."""

    def __enter__(self):
        self.v, self.p = [], None
        if shutil.which("nvidia-smi"):
            self.p = subprocess.Popen(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits", "-l", "1"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            self.t = threading.Thread(target=lambda: self.v.extend(int(x) for x in self.p.stdout if x.strip().isdigit()), daemon=True)
            self.t.start()
        return self

    def __exit__(self, *_):
        if self.p:
            self.p.terminate()
            self.p.wait()
            self.t.join(5)


def voz(a, nome):
    if a.guarda and os.path.isdir(f"{a.guarda}/{nome}/falas"):
        shutil.copytree(f"{a.guarda}/{nome}/falas", a.pasta + "/falas", dirs_exist_ok=True)
    antes = set(os.listdir(a.pasta + "/falas")) if os.path.isdir(a.pasta + "/falas") else set()
    print(motor.rodar([a.python, AQUI + "/voz.py", a.roteiro, a.pasta, a.voz + "/kokoro-v1.0.onnx", a.voz + "/voices-v1.0.bin"], 1800).strip().splitlines()[-1], flush=True)
    if a.guarda:
        for n in sorted(set(os.listdir(a.pasta + "/falas")) - antes):
            copiar(f"{a.pasta}/falas/{n}", f"{a.guarda}/{nome}/falas/{n}")


def planejar(a, tempo, tamanho):
    """[id, cena, quadros, chave] de cada plano. Fala, sons e musica nao entram: nao mudam a imagem."""
    rot = json.load(open(a.roteiro))
    P, cod, r = {p["id"]: p for p in rot["planos"]}, {}, []
    for q in tempo["planos"]:
        cen = q["cena"].split("_")[0]
        cod[cen] = cod.get(cen) or codigo(cen)
        img = {k: v for k, v in P[q["id"]].items() if k not in ("falas", "sons", "minimo", "sobra", "zoom", "efeitos")}
        if q.get("labios"):
            img["labios"] = q["labios"]
        r.append(dict(id=q["id"], cena=q["cena"], quadros=q["quadros"], chave=sha(json.dumps(img, sort_keys=True), q["quadros"], tempo["fps"], cod[cen], tamanho, a.perfil)))
    return r


def pasta_plano(a, tamanho, p):
    return f"{a.pasta}/planos/{tamanho}/{p['id']}_{p['chave']}"


def completo(d, n):
    return os.path.isfile(d + "/passos.json") and all(os.path.isfile(f"{d}/{i:05d}.jpg") for i in range(1, n + 1))


def recuperar(a, nome, tamanho, planos):
    """Traz do Drive o que ja esta pronto e devolve o que falta."""
    falta = []
    for p in planos:
        d = pasta_plano(a, tamanho, p)
        tar = a.guarda and f"{a.guarda}/{nome}/planos/{tamanho}/{os.path.basename(d)}.tar"
        if not completo(d, p["quadros"]) and tar and os.path.isfile(tar):
            os.makedirs(d, exist_ok=True)
            try:
                motor.rodar(["tar", "-xf", tar, "-C", d], 300)
            except RuntimeError:
                print("AVISO: arquivo do plano", p["id"], "estava danificado; vou refazer.")
        if not completo(d, p["quadros"]):
            falta.append(p)
    return falta


def exportar(a, tempo, cenas, ids=None):
    """ids: so estes planos (cada maquina exporta apenas os seus)."""
    ps = []
    for g in cenas:
        d = f"{a.pasta}/cenas/{g}"
        rot = json.load(open(a.roteiro))
        t = {p["id"]: p["quadros"] for p in tempo["planos"]}
        k = sha(json.dumps([[{x: y for x, y in p.items() if x not in ("falas", "sons", "efeitos")}, t[p["id"]], *[q["labios"] for q in tempo["planos"] if q["id"] == p["id"] and q.get("labios")]] for p in rot["planos"] if p["cena"] == g and (not ids or p["id"] in ids)], sort_keys=True), codigo(g.split("_")[0]))
        if os.path.isfile(d + "/chave") and open(d + "/chave").read() == k:
            continue
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        with open(d + "/log", "w") as log:
            ps.append((g, d, k, subprocess.Popen([a.blender, "-b", "--python-exit-code", "1", "-P", MOTOR + "/godot/exportar_episodio.py", "--", "--roteiro", a.roteiro, "--tempo", a.pasta + "/tempo.json",
                                                  "--grupo", g, "--saida", d, *(["--planos", ",".join(ids)] if ids else [])], stdout=log, stderr=subprocess.STDOUT)))
    ruins = []
    for g, d, k, p in ps:
        if p.wait():
            ruins.append(f"Falha ao preparar {g}:\n" + "".join(open(d + "/log", errors="replace").readlines()[-15:]))
        else:
            open(d + "/chave", "w").write(k)
    if ruins:
        raise Parada("\n".join(ruins))


def lotes(planos):
    r = []
    for g in dict.fromkeys(p["cena"] for p in planos):
        for p in (p for p in planos if p["cena"] == g):
            if r and r[-1][0]["cena"] == g and sum(x["quadros"] for x in r[-1]) + p["quadros"] <= BLOCO:
                r[-1].append(p)
            else:
                r.append([p])
    return r


PESO = {"sala_noite": .75, "quarto_noite": .7, "cozinha_noite": .65, "escritorio_dia": .8, "escritorio_noite": .65, "restaurante_dia": .85, "restaurante_noite": .85, "concessionaria_dia": .85, "quadra_dia": .95, "mansao_dia": .95}      # custo de um quadro perto do da rua, medido no GitHub
PREPARO = {"avenida": 30, "quadra": 6}           # custo extra de exportar multidao e carros em cada maquina, em quadros
ABRIR, CORTE = 14, 3                          # custo, em quadros, de abrir o Godot e de cada corte


def dividir(planos, maquinas):
    """Reparte os planos entre maquinas, um cenario por maquina, para todas terminarem quase juntas."""
    def custo(ps):
        return sum((p["quadros"] + CORTE) * PESO.get(p["cena"], 1) for p in ps) + ABRIR + PREPARO.get(ps[0]["cena"].split("_")[0], 0) if ps else 0

    def partir(ps, n):
        r = [[] for _ in range(min(n, len(ps)))]
        for p in sorted(ps, key=lambda p: -p["quadros"]):
            min(r, key=custo).append(p)
        return r
    cenas = {}
    for p in planos:
        cenas.setdefault(p["cena"], []).append(p)
    n = {c: 1 for c in cenas}
    while sum(n.values()) < maquinas:
        pior = {c: max(map(custo, partir(ps, n[c]))) for c, ps in cenas.items()}
        c = max((c for c in cenas if n[c] < len(cenas[c])), key=pior.get, default=None)
        if c is None:
            break
        n[c] += 1
    ordem = {p["id"]: i for i, p in enumerate(planos)}
    return sorted((sorted(x, key=lambda p: ordem[p["id"]]) for c, ps in cenas.items() for x in partir(ps, n[c])), key=custo, reverse=True)


def de_verdade(placa):
    return bool(re.search("nvidia|tesla", placa, re.I)) and not re.search("llvmpipe|lavapipe|swiftshader", placa, re.I)


def renderizar(a, nome, tamanho, falta, dia, estado):
    feitos, total, t0 = 0, sum(p["quadros"] for p in falta), time.time()
    for lote in lotes(falta):
        g = lote[0]["cena"]
        d = f"{a.pasta}/cenas/{g}"
        faixa = {i: (x, y) for i, x, y in json.load(open(d + "/planos.json"))}
        passos = json.load(open(d + "/passos.json"))
        qs = [f for p in lote for f in range(faixa[p["id"]][0], faixa[p["id"]][1] + 1)]
        if len(qs) != sum(p["quadros"] for p in lote):
            raise Parada(f"{g}: duracao dos planos nao confere")
        if not estado.get("tela"):
            estado["tela"] = motor.escolher_tela(argparse.Namespace(**{**vars(a), "inicio": 1}), d)
            estado["placa"] = json.load(open(a.pasta + "/teste.json"))["placa"]
            if a.exigir_gpu and not de_verdade(estado["placa"]):
                raise Parada(f"A placa de video existe, mas o Godot abriu em: {estado['placa']}. Parei para nao renderizar na CPU.", SEM_GPU)
        avi, med, erro = f"{a.pasta}/bloco.avi", f"{a.pasta}/bloco.json", None
        for _ in range(3):
            try:
                with Uso() as u:
                    r = motor.godot(a, d, estado["tela"], avi, med, tamanho, "--lista", ",".join(map(str, qs)), "--aquecer", str(getattr(a, "aquecer", 12)), "--perfil", a.perfil)
                val = [n for n, x in enumerate(r["valido"]) if x]
                tmp = f"{a.pasta}/bloco"
                shutil.rmtree(tmp, ignore_errors=True)
                os.makedirs(tmp)
                motor.rodar(["ffmpeg", "-loglevel", "error", "-y", "-i", avi, "-map", "0:v", "-c", "copy", "-start_number", "0", "-f", "image2", tmp + "/%05d.jpg"], 600)      # o AVI ja guarda JPEG: so separa
                sobra = [n for n in val if not os.path.isfile(f"{tmp}/{n:05d}.jpg")]
                if len(val) != len(qs) or sobra or r["erros"]:
                    raise RuntimeError(f"{len(val) - len(sobra)} de {len(qs)} quadros. " + " ".join(r["erros"][:1]))
                break
            except (RuntimeError, subprocess.TimeoutExpired) as e:
                erro = str(e)[-600:]
                print("Bloco falhou, tentando de novo:", erro.splitlines()[-1][:200], flush=True)
        else:
            raise Parada(f"{g}: o bloco falhou 3 vezes. {erro}")
        if a.exigir_gpu and not de_verdade(r["placa"]):
            raise Parada(f"O Godot passou a usar {r['placa']}. Parei para nao renderizar na CPU.", SEM_GPU)
        dia.s["placa"] = r["placa"]
        dia.s["uso"] += [[len(u.v), sum(u.v), max(u.v)]] if u.v else []
        k = 0
        for p in lote:
            q = pasta_plano(a, tamanho, p)
            shutil.rmtree(q, ignore_errors=True)
            os.makedirs(q)
            for n in range(1, p["quadros"] + 1):
                os.replace(f"{tmp}/{val[k]:05d}.jpg", f"{q}/{n:05d}.jpg")
                k += 1
            json.dump(passos.get(p["id"], []), open(q + "/passos.json", "w"))
            if getattr(a, "entregar", None):
                a.entregar(p, q)
            if a.guarda:
                motor.rodar(["tar", "-cf", a.pasta + "/plano.tar", "-C", q, "."], 300)
                pt = f"{a.guarda}/{nome}/planos/{tamanho}"
                copiar(a.pasta + "/plano.tar", f"{pt}/{os.path.basename(q)}.tar")
                for v in os.listdir(pt):                                  # versao antiga deste mesmo plano
                    if re.fullmatch(re.escape(p["id"]) + r"_[0-9a-f]{10}\.tar", v) and v != os.path.basename(q) + ".tar":
                        os.remove(f"{pt}/{v}")
        feitos += len(qs)
        dia.s["quadros"] += len(qs)
        dia.gravar()
        s = time.time() - t0
        print(f"{tamanho}: {feitos} de {total} quadros | {feitos / s:.1f} por segundo" + (f" | GPU {sum(u.v) / len(u.v):.0f}%" if u.v else "") + (f" | faltam {(total - feitos) * s / feitos / 60:.0f} min" if feitos < total else ""), flush=True)


def argumentos(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    for n in ("pasta", "blender", "godot", "voz"):
        ap.add_argument("--" + n, required=True)
    ap.add_argument("--drive")
    ap.add_argument("--tamanho", default="720x1280")
    ap.add_argument("--perfil", default="alto")
    ap.add_argument("--tela", default="auto", choices=("auto", *motor.TELAS))
    ap.add_argument("--limite", type=int, default=3600)
    ap.add_argument("--python", default=sys.executable, help="Python com kokoro-onnx, soundfile e scipy")
    ap.add_argument("--exigir-gpu", action="store_true")
    a = ap.parse_args(argv)
    a.roteiro, a.pasta = os.path.abspath(a.roteiro), os.path.abspath(a.pasta)
    a.guarda = a.drive and a.drive + "/producao"
    return a


def produzir(a, inicio=None, instalar=None, instalar_voz=None):
    """instalar so e chamado quando ha quadros para renderizar."""
    os.makedirs(a.pasta, exist_ok=True)
    inicio = inicio or time.time()
    dia = Diario(a, os.path.basename(os.path.dirname(a.roteiro)), inicio)
    try:
        _produzir(a, dia, inicio, instalar, instalar_voz)
    finally:
        dia.gravar()                                                      # a sessao que falhou tambem conta no tempo total


def _produzir(a, dia, inicio, instalar, instalar_voz):
    nome = os.path.basename(os.path.dirname(a.roteiro))
    estado, prontos, t = {}, [], inicio
    if instalar_voz:
        instalar_voz()
        dia.etapa("instalacao", t)
        t = time.time()
    voz(a, nome)
    dia.etapa("narracao", t)
    tempo = json.load(open(a.pasta + "/tempo.json"))
    for tamanho in a.tamanho.split(","):
        t = time.time()
        planos = planejar(a, tempo, tamanho)
        falta = recuperar(a, nome, tamanho, planos)
        print(f"{tamanho}: {len(planos) - len(falta)} de {len(planos)} planos prontos, {len(falta)} para renderizar", flush=True)
        dia.etapa("conferencia", t)
        if falta:
            t = time.time()
            if instalar:
                instalar()
                instalar = None
                dia.etapa("instalacao", t)
                t = time.time()
            exportar(a, tempo, list(dict.fromkeys(p["cena"] for p in falta)))
            dia.etapa("exportacao", t)
            t = time.time()
            try:
                renderizar(a, nome, tamanho, falta, dia, estado)
            finally:
                dia.etapa("renderizacao", t)
        t = time.time()
        json.dump({p["id"]: pasta_plano(a, tamanho, p) for p in planos}, open(a.pasta + "/quadros.json", "w"))
        final = f"{nome}_{tamanho.split('x')[0]}p.mp4"
        print(motor.rodar([a.python, AQUI + "/montar.py", a.roteiro, a.pasta, f"{a.pasta}/{final}"], 3600).strip(), flush=True)
        dia.etapa("montagem e H.264", t)
        if a.drive:
            t = time.time()
            copiar(f"{a.pasta}/{final}", f"{a.drive}/{final}")
            dia.etapa("copia para o Drive", t)
        prontos.append(f"{a.drive or a.pasta}/{final}")
    dia.s["fim"] = True
    dia.gravar()
    txt = dia.resumo()
    print("\n" + txt + "\n\nPRONTO: " + "\n        ".join(prontos), flush=True)
    if a.drive:
        open(f"{a.drive}/{nome}_relatorio.txt", "w").write(txt + "\n")


if __name__ == "__main__":
    try:
        produzir(argumentos())
    except Parada as e:
        print("\nPAROU:", e)
        sys.exit(e.codigo)
