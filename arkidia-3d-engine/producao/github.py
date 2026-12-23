"""Producao no GitHub Actions, sem ninguem conectado: os planos sao repartidos entre as maquinas. Usado por .github/workflows/arkidia-producao.yml

github.py preparar EPISODIO TAMANHO   narracao e a divisao dos planos entre as maquinas (saida "lotes" do job)
github.py lote EPISODIO TAMANHO IDS N exporta e renderiza varios planos do mesmo cenario, com a mesma qualidade do episodio aprovado
github.py previa EPISODIO TAMANHO IDS N   tres quadros pequenos por plano e o exame de contato e de camera, antes de gastar com o render final
github.py folha EPISODIO TAMANHO      junta a previa numa folha de contato por cenario e no relatorio de problemas
github.py montar EPISODIO TAMANHO     confere todos os quadros e entrega o MP4"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import colab
import direcao
import episodio

W = os.environ["ARKIDIA_PASTA"]                # trabalho: vai inteiro de um job para o outro
os.makedirs(W, exist_ok=True)
PEDIDO = os.environ.get("ARKIDIA_PEDIDO", colab.MOTOR + "/pedidos/producao.json")
COFRE = os.environ.get("ARKIDIA_COFRE", "")    # quem renderiza em outra placa guarda os planos a parte: a imagem nao e identica
SOLTO = None                                   # com placa de video: fila que comprime, envia e examina enquanto a placa segue desenhando
PENDENTE = []
MAQUINAS = 20                                  # o que o GitHub gratuito libera ao mesmo tempo


def args(ep, tamanho):
    """O roteiro e compilado uma vez so (preparar) e segue com a obra: todas as maquinas usam o mesmo."""
    g, roteiro = colab.carregar(), W + "/obra/roteiro.json"
    if not os.path.isfile(roteiro):
        roteiro = direcao.roteiro(ep)
    a = episodio.argumentos([roteiro, "--pasta", W + "/obra", "--blender", g.blender.BLENDER, "--godot", g.GODOT, "--voz", W + "/voz", "--python", W + "/python/bin/python", "--tamanho", tamanho, "--limite", "4200", "--perfil", json.load(open(PEDIDO)).get("perfil", "alto")])
    return g, a


def refazer(plano):
    """"refazer": ["12"] no pedido renderiza esses planos de novo mesmo sem mudanca; ["*"] refaz todos."""
    r = json.load(open(PEDIDO)).get("refazer", [])
    return plano in r or "*" in r


def saida(nome, valor):
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
        f.write(f"{nome}={valor}\n")


def resumo(txt):
    print(txt, flush=True)
    with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as f:
        f.write(txt + "\n\n")


def baixar(cmd, limite=70):
    """So baixa pacotes, entao pode ser cortado sem estragar nada: espelho preso e trocado pelo principal e tenta de novo."""
    for k in range(5):
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, timeout=limite * (k + 1))
            return
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
            print("Pacotes: tentando de novo,", type(e).__name__, flush=True)
            subprocess.run("sed -i 's#http://azure.archive.ubuntu.com#http://archive.ubuntu.com#g' /etc/apt/sources.list /etc/apt/sources.list.d/* /etc/apt/apt-mirrors.txt 2>/dev/null", shell=True)
    raise episodio.Parada("A instalacao dos pacotes nao terminou.")


def pacotes(g):
    """Pacotes guardados no cache pelo preparar: as maquinas instalam do disco, sem depender do espelho do Ubuntu."""
    return [*dict.fromkeys([*g.LIBS, *g.blender.LIBS, "mesa-vulkan-drivers", "ffmpeg"])]


def guardar_pacotes(g):
    d = W + "/pacotes"
    if glob.glob(d + "/*.deb"):
        return
    os.makedirs(d + "/partial", exist_ok=True)
    baixar(["apt-get", "update", "-qq"])
    baixar(["apt-get", "install", "-y", "-qq", "--download-only", "-o", f"Dir::Cache::archives={d}", *pacotes(g)])
    for f in glob.glob(d + "/lock"):
        os.remove(f)


def pacotes_do_dia(a, g):
    """O cache guarda versoes antigas e a imagem das maquinas muda: o conjunto certo e baixado aqui, uma vez, e segue com a obra para todas."""
    d, t = a.pasta + "/pacotes", time.time()
    os.makedirs(d + "/partial", exist_ok=True)
    try:
        baixar(["apt-get", "update", "-qq"])
        baixar(["apt-get", "install", "-y", "-qq", "--no-install-recommends", "--download-only", "-o", f"Dir::Cache::archives={d}", *pacotes(g)])
    except episodio.Parada as e:
        print("Pacotes do dia:", e, flush=True)
    base = ["apt-get", "install", "-y", "-qq", "--no-install-recommends"]
    for _ in range(3):                                              # instalar arquivos soltos pode pedir mais algum: completa ate fechar
        novos = glob.glob(d + "/*.deb")
        r = subprocess.run([*base, "--no-download", "-s", *novos], capture_output=True, text=True)
        if not r.returncode or not novos:
            break
        q = subprocess.run([*base, "--print-uris", *novos], capture_output=True, text=True).stdout
        pede = [x.split("'")[1] for x in q.splitlines() if x.startswith("'http")]
        print("Pacotes que faltavam:", [os.path.basename(x) for x in pede][:12], flush=True)
        for x in pede:
            subprocess.run(["curl", "-sfL", "--retry", "3", "--max-time", "60", "-o", d + "/" + os.path.basename(x), x])
    shutil.rmtree(d + "/partial", ignore_errors=True)
    for f in glob.glob(d + "/lock"):
        os.remove(f)
    if r.returncode or not novos:                                   # incompleto: as maquinas seguem pelo cache ou pela rede
        shutil.rmtree(d, ignore_errors=True)
    print(f"Pacotes do dia: {len(novos)} em {time.time() - t:.0f} s, {r.stderr[-300:] if r.returncode else 'conjunto completo'}", flush=True)


def do_cache(g):
    """True se tudo foi instalado do cache. Falhou (imagem do GitHub mudou): segue pelo caminho normal."""
    debs = glob.glob(W + "/obra/pacotes/*.deb") or glob.glob(W + "/pacotes/*.deb")
    if not debs:
        return False
    # 23/12/2026: numa maquina este passo levou 14 min e em outra 3,5 (normal: 15 s). Nada aqui pode esperar rede, trava do apt ou paginas de manual.
    t = time.time()
    subprocess.run("systemctl stop --no-block unattended-upgrades apt-daily.timer apt-daily-upgrade.timer apt-daily.service apt-daily-upgrade.service; rm -f /var/lib/man-db/auto-update", shell=True, stderr=subprocess.DEVNULL)
    cmd = ["apt-get", "install", "-y", "-qq", "--no-install-recommends", "--no-download", "-o", "DPkg::Lock::Timeout=60", *debs]
    try:
        r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, timeout=150, env=dict(os.environ, NEEDRESTART_SUSPEND="1", DEBIAN_FRONTEND="noninteractive"))
    except subprocess.TimeoutExpired:
        print("Pacotes do cache travaram por 150 s:", subprocess.run("ps -eo etimes,args --sort=-etimes | grep -E 'apt|dpkg' | head -5", shell=True, capture_output=True, text=True).stdout, flush=True)
        subprocess.run(["dpkg", "--configure", "-a"], timeout=300)
        return False
    print(f"Pacotes do cache: {time.time() - t:.0f} s", flush=True)
    if r.returncode:
        print("Pacotes do cache nao serviram:", r.stderr[-200:], flush=True)
    return not r.returncode


def instalar(g):
    """Pacotes do Godot e do Blender. O Blender em si vem do cache."""
    with open("/etc/apt/apt.conf.d/99arkidia", "w") as f:           # espelho lento: desiste e tenta de novo
        f.write('Acquire::Retries "4";\nAcquire::http::Timeout "20";\nAcquire::https::Timeout "20";\n')
    if do_cache(g):
        g.blender.sem_apt = g.sem_apt = True
        g.preparar()
        return
    g.LIBS += ["mesa-vulkan-drivers", "ffmpeg"]
    baixar(["apt-get", "update", "-qq"])
    baixar(["apt-get", "install", "-y", "-qq", "--download-only", *g.LIBS, *g.blender.LIBS])
    g.preparar()


def gh(*cmd, falha=True, limite=300):
    for k in range(4):                                              # rede ruim: tenta de novo
        r = subprocess.run(["gh", *cmd, "--repo", os.environ["GITHUB_REPOSITORY"]], capture_output=True, text=True, timeout=limite)
        if not r.returncode or not falha:
            return r.stdout if not r.returncode else None
        time.sleep(3 * (k + 1))
    raise episodio.Parada("GitHub: " + r.stderr[-300:])


def cofre(ep, tamanho):
    """Rascunho de release onde cada plano pronto fica guardado: repetir o pedido so renderiza o que mudou ou falhou."""
    return f"quadros-{ep}-{tamanho.split('x')[0]}{COFRE}"


def guardados(tag):
    r = gh("release", "view", tag, "--json", "assets", falha=False)
    return None if r is None else {x["name"]: x["apiUrl"] for x in json.loads(r)["assets"] if x["state"] == "uploaded"}


def juntar(d, fps, n):
    """Igual a montar.juntar, sem precisar das bibliotecas de som nas maquinas de imagem."""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", d + "/%05d.jpg", "-frames:v", str(n), "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-g", "24", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", d + "/plano.mkv"], check=True)


def preparar(ep, tamanho):
    """So a narracao e a divisao do trabalho: cada maquina exporta e renderiza os seus planos."""
    g, a = args(ep, tamanho)
    t = time.time()
    colab.instalar_voz(W)
    guardar_pacotes(g)
    if not (os.path.isfile(g.blender.BLENDER) and os.path.isfile(g.GODOT)):      # so quando o cache se perdeu: as outras maquinas usam este
        g.preparar()
    t1 = time.time()
    os.makedirs(a.pasta, exist_ok=True)
    pacotes_do_dia(a, g)
    tag = cofre(ep, tamanho)
    if guardados(tag) is None:
        gh("release", "create", tag, "--draft", "--title", f"Quadros prontos: {ep}", "--notes", "Planos ja renderizados. Uso interno do ARKIDIA - Producao.")
    f = a.pasta + "/falas"                                          # a mesma narracao sempre: medir de novo muda cortes em 1 quadro e refaz planos a toa
    if "falas.tar" in guardados(tag):
        gh("release", "download", tag, "--pattern", "falas.tar", "--dir", W, "--clobber")
        os.makedirs(f, exist_ok=True)
        subprocess.run(["tar", "-xf", W + "/falas.tar", "-C", f], check=True)
    antes = set(os.listdir(f)) if os.path.isdir(f) else set()
    episodio.voz(a, ep)
    if set(os.listdir(f)) != antes:
        subprocess.run(["tar", "-cf", W + "/falas.tar", "-C", f, "."], check=True)
        gh("release", "upload", tag, W + "/falas.tar", "--clobber")
    shutil.copyfile(a.roteiro, a.pasta + "/roteiro.json")
    tempo = json.load(open(a.pasta + "/tempo.json"))
    planos, prontos, nomes = episodio.planejar(a, tempo, tamanho), [], guardados(tag) or {}
    for p in planos:                                                # ja renderizado com este mesmo roteiro e motor: nem chama maquina
        p["pedido"] = p.pop("chave")
        n = not refazer(p["id"]) and next((x for x in nomes if x.startswith(p["id"] + "_") and x.endswith(f"_{p['pedido']}.tar")), None)
        if n:
            prontos.append(dict(p, arquivo=n))
    json.dump(planos, open(a.pasta + "/pedidos.json", "w"))
    json.dump(prontos, open(a.pasta + "/prontos.json", "w"))
    ja = {p["id"] for p in prontos}
    if json.load(open(PEDIDO)).get("etapa") == "previa":            # so o que mudou desde a ultima previa ou render vai para o exame
        so = json.load(open(PEDIDO)).get("so")                      # "so": ["p12ab34"] examina apenas esses planos
        a_ver = [p for p in planos if p["id"] not in ja and (not so or p["id"] in so)]
        grupos = {}
        for p in a_ver:
            grupos.setdefault(p["cena"], []).append(p["id"])
        lotes = [(c, x[k::n]) for c, x in grupos.items() for n in [max(1, round(len(x) / 6))] for k in range(n)]
        saida("lotes", json.dumps([dict(n=i + 1, cena=c, quadros=len(x), ids=",".join(x)) for i, (c, x) in enumerate(lotes)]))
        resumo(f"Previa: {len(a_ver)} planos em {len(lotes)} maquinas.")
        return
    if tamanho == "1920x1080":                                      # deitado, comodo custa o mesmo que a rua (medido)
        episodio.PESO.clear()
    lotes = episodio.dividir([p for p in planos if p["id"] not in ja], MAQUINAS) if len(ja) < len(planos) else []
    saida("lotes", json.dumps([dict(n=i + 1, cena=x[0]["cena"], quadros=sum(p["quadros"] for p in x), ids=",".join(p["id"] for p in x)) for i, x in enumerate(lotes)]))
    resumo(f"Preparo: instalacao {t1 - t:.0f} s, narracao {time.time() - t1:.0f} s. {len(tempo['planos'])} planos, {tempo['total']} quadros: {len(ja)} planos prontos de antes, o resto em {len(lotes)} maquinas.")


def lote(ep, tamanho, ids, n):
    """Varios planos do mesmo cenario com o Godot aberto uma vez so. Cada plano pronto vai na hora para o cofre."""
    g, a = args(ep, tamanho)
    tag, tempo, ids = cofre(ep, tamanho), json.load(open(a.pasta + "/tempo.json")), ids.split(",")
    ps = [dict(id=p["id"], cena=p["cena"], quadros=p["quadros"]) for p in tempo["planos"] if p["id"] in ids]
    cena, pedidos = ps[0]["cena"], {p["id"]: p["pedido"] for p in json.load(open(a.pasta + "/pedidos.json"))}
    t = time.time()
    instalar(g)
    t1 = time.time()
    episodio.exportar(a, tempo, [cena], ids)
    digitais = json.load(open(f"{a.pasta}/cenas/{cena}/digitais.json"))
    for p in ps:                                                    # a chave e a propria imagem, nao o codigo que a gerou
        p["chave"] = episodio.sha(digitais[p["id"]], p["quadros"], tempo["fps"], tamanho, a.perfil)
        p["arquivo"] = f"{p['id']}_{p['chave']}_{pedidos[p['id']]}.tar"
    os.makedirs(W + "/chaves", exist_ok=True)
    json.dump(ps, open(f"{W}/chaves/{n}.json", "w"))
    velhos, falta = guardados(tag) or {}, []
    for p in ps:                                                    # mesma imagem com outro pedido: so troca o nome do arquivo guardado
        x = next((x for x in velhos if not refazer(p["id"]) and x.startswith(f"{p['id']}_{p['chave']}")), None)
        if x is None:
            falta.append(p)
        elif x != p["arquivo"]:
            subprocess.run(["gh", "api", "-X", "PATCH", velhos[x], "-f", "name=" + p["arquivo"]], check=True, stdout=subprocess.DEVNULL, timeout=120)
    t2, envio = time.time(), []

    def entregar(p, q):
        x = time.time()
        tar = f"{W}/{p['arquivo']}"
        juntar(q, tempo["fps"], p["quadros"])
        subprocess.run(["tar", "-cf", tar, "-C", q, "plano.mkv", "passos.json"], check=True)
        shutil.rmtree(q)
        gh("release", "upload", tag, tar, "--clobber")
        os.remove(tar)
        envio.append(time.time() - x)
    a.tela, a.entregar = "xvfb", (lambda p, q: PENDENTE.append(SOLTO.submit(entregar, p, q))) if SOLTO else entregar
    dia = argparse.Namespace(s=dict(placa="", uso=[], quadros=0), gravar=lambda: None)

    def examinar(ids):
        r = subprocess.run(["nice", "-n", "10", a.blender, "-b", "--python-exit-code", "1", "-P", colab.MOTOR + "/godot/validar_episodio.py", "--", "--roteiro", a.roteiro, "--tempo", a.pasta + "/tempo.json", "--grupo", cena,
                            "--planos", ",".join(ids)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)      # contato fisico, enquanto renderiza
        ruins = [x for x in r.stdout.splitlines() if "REPROVADO" in x]
        resumo("Contato fisico: " + ("\n".join(ruins) or f"{len(ids)} planos aprovados") + ("" if ruins or not r.returncode else " (o exame nao terminou)"))
    exame = not json.load(open(PEDIDO)).get("examinado")              # a previa ja examinou: a maquina inteira fica para o desenho
    if falta:
        ids = [p["id"] for p in falta]
        with ThreadPoolExecutor(1) as ex:
            if not exame:
                pass
            elif SOLTO:
                PENDENTE.extend(SOLTO.submit(examinar, ids[k:k + 3]) for k in range(0, len(ids), 3))
            else:
                ex.submit(examinar, ids)
            episodio.renderizar(a, "", tamanho, falta, dia, {"tela": "xvfb", "placa": ""})
    s, q = time.time() - t2 - (0 if SOLTO else sum(envio)), sum(p["quadros"] for p in falta)
    resumo(f"Lote {n} {cena}: {len(ps) - len(falta)} planos prontos de antes, {len(falta)} renderizados, {q} quadros em {s:.0f} s ({s / max(1, q):.2f} s por quadro), "
           f"instalacao {t1 - t:.0f} s, exportacao {t2 - t1:.0f} s, envio {sum(envio):.0f} s, {dia.s['placa']}")


def previa(ep, tamanho, ids, n):
    g, a = args(ep, tamanho)
    tempo, ids = json.load(open(a.pasta + "/tempo.json")), ids.split(",")
    cena, onde = next(p["cena"] for p in tempo["planos"] if p["id"] == ids[0]), W + "/chaves"
    os.makedirs(onde, exist_ok=True)
    t = time.time()
    instalar(g)
    base = [a.blender, "-b", "--python-exit-code", "1", "-P"]
    com = ["--", "--roteiro", a.roteiro, "--tempo", a.pasta + "/tempo.json", "--grupo", cena, "--planos", ",".join(ids)]
    exame = subprocess.Popen(base + [colab.MOTOR + "/godot/validar_episodio.py", *com], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    episodio.exportar(a, tempo, [cena], ids)
    d = f"{a.pasta}/cenas/{cena}"
    qs = [x + round((y - x) * u) for _, x, y in json.load(open(d + "/planos.json")) for u in (.12, .5, .9)]
    w, h = (int(v) // 3 for v in tamanho.split("x"))
    r = episodio.motor.godot(a, d, "xvfb", W + "/p.avi", W + "/p.json", f"{w}x{h}", "--lista", ",".join(map(str, qs)), "--aquecer", "3", "--perfil", "alto")
    val = [i for i, x in enumerate(r["valido"]) if x]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", W + "/p.avi", "-vf", "select='" + "+".join(f"eq(n,{i})" for i in val) + "'", "-fps_mode", "passthrough", "-start_number", "0", f"{onde}/{int(n):02d}_%03d.jpg"], check=True)
    saiu = exame.communicate(timeout=900)[0]
    ruins = [x for x in saiu.splitlines() if "REPROVADO" in x]
    if exame.returncode and not ruins:
        ruins = [f"{cena}: o exame nao terminou. " + " ".join(saiu.splitlines()[-2:])]
    json.dump(dict(n=int(n), cena=cena, ids=[q[0] for q in json.load(open(d + "/planos.json"))], ruins=ruins + r["erros"]), open(f"{onde}/{int(n):02d}.json", "w"), ensure_ascii=False)
    resumo(f"Previa {n} {cena}: {len(ids)} planos em {time.time() - t:.0f} s. " + ("\n".join(ruins) or "Nenhum problema."))


def tem_ffmpeg():
    if not shutil.which("ffmpeg") and not do_cache(colab.carregar()):
        baixar(["apt-get", "update", "-qq"])
        baixar(["apt-get", "install", "-y", "-qq", "ffmpeg"])


def folha(ep, tamanho):
    """Folhas na ordem do episodio, 8 planos por linha, tres instantes de cada um."""
    _, a = args(ep, tamanho)
    ordem = {p["id"]: i for i, p in enumerate(json.load(open(a.pasta + "/tempo.json"))["planos"])}
    T, ruins, fora = [], [], W + "/final"
    os.makedirs(fora, exist_ok=True)
    for f in sorted(glob.glob(W + "/chaves/*.json")):
        x = json.load(open(f))
        ruins += x["ruins"]
        T += [(ordem[i], i, [f"{W}/chaves/{x['n']:02d}_{3 * k + j:03d}.jpg" for j in range(3)]) for k, i in enumerate(x["ids"])]
    T.sort()
    tem_ffmpeg()
    for q in range(0, len(T), 12):
        ps = T[q:q + 12]
        ent = [v for _, _, fs in ps for f in fs for v in ("-i", f)]
        fil = "".join(f"[{3 * k + j}]scale=216:-2" + (f",drawtext=text='{o + 1} {i}':x=5:y=5:fontsize=18:fontcolor=yellow:box=1:boxcolor=black" if j == 0 else "") + f"[a{k}_{j}];" for k, (o, i, _) in enumerate(ps) for j in range(3))
        fil += "".join("".join(f"[a{k}_{j}]" for j in range(3)) + f"vstack=3[c{k}];" for k in range(len(ps)))
        fil += "".join(f"[c{k}]" for k in range(len(ps))) + (f"hstack={len(ps)}" if len(ps) > 1 else "null")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ent, "-filter_complex", fil, "-frames:v", "1", "-q:v", "4", f"{fora}/folha_{q // 12 + 1:02d}.jpg"], check=True)
    open(fora + "/problemas.txt", "w").write("\n".join(ruins or ["Nenhum problema encontrado."]) + "\n")
    resumo(f"{len(T)} planos na previa. " + ("Problemas:\n" + "\n".join(ruins) if ruins else "Nenhum problema encontrado."))


def montar(ep, tamanho):
    _, a = args(ep, tamanho)
    t = time.time()
    tem_ffmpeg()
    colab.instalar_voz(W)
    ti = time.time()
    tag, onde, planos = cofre(ep, tamanho), {}, [p for f in [a.pasta + "/prontos.json", *glob.glob(W + "/chaves/*.json")] for p in json.load(open(f))]
    esperados = {p["id"] for p in json.load(open(a.pasta + "/tempo.json"))["planos"]}
    if {p["id"] for p in planos} != esperados:
        raise episodio.Parada("Maquinas que nao terminaram: planos " + ", ".join(sorted(esperados - {p["id"] for p in planos})) + ". Repetir o pedido renderiza so esses.")
    os.makedirs(W + "/tar", exist_ok=True)
    nomes = {p["arquivo"]: p for p in planos}
    falta = set(nomes) - set(guardados(tag) or ())
    if falta:
        raise episodio.Parada("Planos que nao ficaram prontos: " + ", ".join(sorted(nomes[x]["id"] for x in falta)) + ". Repetir o pedido renderiza so esses.")
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda n: gh("release", "download", tag, "--pattern", n, "--dir", W + "/tar", "--clobber"), nomes))
    for n, p in nomes.items():
        d = onde[p["id"]] = f"{W}/prontos/{p['id']}"
        os.makedirs(d, exist_ok=True)
        subprocess.run(["tar", "-xf", f"{W}/tar/{n}", "-C", d], check=True)
        os.remove(f"{W}/tar/{n}")
    t1 = time.time()
    json.dump(onde, open(a.pasta + "/quadros.json", "w"))
    mp4 = f"{W}/final/{ep}_{tamanho.split('x')[0]}p.mp4"
    os.makedirs(os.path.dirname(mp4), exist_ok=True)
    resumo(episodio.motor.rodar([a.python, colab.AQUI + "/montar.py", a.roteiro, a.pasta, mp4], 3600).strip() + f" (instalacao {ti - t:.0f} s, busca dos quadros {t1 - ti:.0f} s, montagem {time.time() - t1:.0f} s)")


if __name__ == "__main__":
    try:
        globals()[{"preparar": "preparar", "lote": "lote", "previa": "previa", "folha": "folha", "montar": "montar"}[sys.argv[1]]](*sys.argv[2:])
    except episodio.Parada as e:
        raise SystemExit(str(e))
