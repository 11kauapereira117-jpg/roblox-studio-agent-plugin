"""UM COMANDO POR EPISODIO: roteiro.json -> MP4 pronto, com narracao, legendas, efeitos e musica.

python3 episodio.py episodios/poste/roteiro.json --pasta /abs/trabalho --blender /abs/blender --godot /abs/Godot --voz /abs/modelos
        [--drive /content/drive/MyDrive/ARKIDIA] [--tamanho 720x1280] [--tela auto] [--etapas voz,exportar,quadros,montar]

Cada etapa so refaz o que mudou. Os quadros saem em blocos: se a maquina cair, o proximo comando continua do ultimo bloco salvo.
Com --drive, narracao, blocos prontos e o MP4 vao para o Drive e voltam de la numa maquina nova. Nao ha teste de velocidade."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(AQUI)
sys.path.insert(0, MOTOR + "/godot")
import rodar as motor  # noqa: E402

BLOCO = 120


def sha(*xs):
    h = hashlib.sha256()
    for x in xs:
        h.update(open(x, "rb").read() if os.path.isfile(x) else x.encode())
    return h.hexdigest()[:10]


def codigo(*pastas):
    return sorted(os.path.join(d, n) for d in pastas for n in os.listdir(d) if n.endswith((".py", ".gd", ".gdshaderinc", ".json", ".tscn", ".godot")) and n not in ("rodar.py", "colab.py", "calibrar_cor.py", "validar_episodio.py"))


def copiar(a, b):
    """Copia inteira ou nada: um arquivo pela metade nunca vale como pronto."""
    os.makedirs(os.path.dirname(b), exist_ok=True)
    shutil.copyfile(a, b + ".parcial")
    os.replace(b + ".parcial", b)


def voz(a, nome):
    if a.drive and os.path.isdir(f"{a.drive}/{nome}/falas"):
        shutil.copytree(f"{a.drive}/{nome}/falas", a.pasta + "/falas", dirs_exist_ok=True)
    print(motor.rodar([sys.executable, AQUI + "/voz.py", a.roteiro, a.pasta, a.voz + "/kokoro-v1.0.onnx", a.voz + "/voices-v1.0.bin"], 1800).strip().splitlines()[-1], flush=True)
    if a.drive:
        shutil.copytree(a.pasta + "/falas", f"{a.drive}/{nome}/falas", dirs_exist_ok=True)


def chave_cena(a, tempo, g):
    """Muda so quando muda algo que aparece na imagem deste grupo (texto da fala nao conta, tempo do plano conta)."""
    rot = json.load(open(a.roteiro))
    t = {p["id"]: p["quadros"] for p in tempo["planos"]}
    pl = [[{k: v for k, v in p.items() if k not in ("falas", "sons")}, t[p["id"]]] for p in rot["planos"] if p["cena"] == g]
    return sha(json.dumps(pl, sort_keys=True), *codigo(MOTOR + "/arkidia", MOTOR + "/godot"))


def exportar(a, tempo, grupos):
    ps = []
    for g in grupos:
        d, k = f"{a.pasta}/{g}", chave_cena(a, tempo, g)
        if os.path.isfile(d + "/chave") and open(d + "/chave").read() == k:
            continue
        os.makedirs(d, exist_ok=True)
        log = open(d + ".log", "w")
        ps.append((g, k, subprocess.Popen([a.blender, "-b", "--python-exit-code", "1", "-P", MOTOR + "/godot/exportar_episodio.py", "--", "--roteiro", a.roteiro, "--tempo", a.pasta + "/tempo.json",
                                           "--grupo", g, "--saida", d], stdout=log, stderr=subprocess.STDOUT)))
    for g, k, p in ps:
        if p.wait():
            raise SystemExit(f"Falha ao preparar {g}:\n" + "".join(open(f"{a.pasta}/{g}.log").readlines()[-20:]))
        shutil.rmtree(f"{a.pasta}/{g}/quadros", ignore_errors=True)
        open(f"{a.pasta}/{g}/chave", "w").write(k)
        print("Cenario pronto:", g, flush=True)


def quadros(a, nome, grupos):
    tela, t0, feitos = None, time.time(), 0
    blocos = []
    for g in grupos:
        fim = max(b for _, _, b in json.load(open(f"{a.pasta}/{g}/planos.json")))
        blocos += [(g, i, min(fim, i + BLOCO - 1)) for i in range(1, fim + 1, BLOCO)]
    total = sum(j - i + 1 for _, i, j in blocos)
    for g, i, j in blocos:
        d = f"{a.pasta}/{g}/quadros"
        arqs = [f"{d}/{f:05d}.jpg" for f in range(i, j + 1)]
        k = sha(open(f"{a.pasta}/{g}/chave").read(), a.tamanho, a.perfil)
        selo = f"{d}/{i:05d}.{k}.ok"
        if os.path.isfile(selo) and all(map(os.path.isfile, arqs)):
            continue
        os.makedirs(d, exist_ok=True)
        remoto = a.drive and f"{a.drive}/{nome}/blocos/{g}_{i:05d}_{k}.tar"
        if remoto and os.path.isfile(remoto):
            motor.rodar(["tar", "-xf", remoto, "-C", d], 300)
        else:
            tela = tela or motor.escolher_tela(argparse.Namespace(**{**vars(a), "inicio": i}), f"{a.pasta}/{g}")
            avi, med = f"{a.pasta}/bloco.avi", f"{a.pasta}/bloco.json"
            for v in range(2):
                try:
                    r = motor.godot(a, f"{a.pasta}/{g}", tela, avi, med, a.tamanho, "--inicio", i, "--fim", j, "--aquecer", 12, "--perfil", a.perfil)
                    break
                except (RuntimeError, subprocess.TimeoutExpired) as e:
                    if v:
                        raise SystemExit(f"Bloco {g} {i}-{j} falhou: {e}")
            if r["erros"]:
                print("AVISO:", r["erros"][0])
            tmp = f"{a.pasta}/bloco"
            shutil.rmtree(tmp, ignore_errors=True)
            os.makedirs(tmp)
            motor.rodar(["ffmpeg", "-loglevel", "error", "-y", "-i", avi, "-map", "0:v", "-c", "copy", "-start_number", "0", "-f", "image2", tmp + "/%05d.jpg"], 600)      # o AVI ja guarda JPEG: so separa
            val = [n for n, x in enumerate(r["valido"]) if x]
            if len(val) != len(arqs):
                raise SystemExit(f"Bloco {g} {i}-{j}: {len(val)} quadros em vez de {len(arqs)}")
            for n, q in zip(val, arqs):
                os.replace(f"{tmp}/{n:05d}.jpg", q)
            if remoto:
                motor.rodar(["tar", "-cf", a.pasta + "/bloco.tar", "-C", d, *map(os.path.basename, arqs)], 300)
                copiar(a.pasta + "/bloco.tar", remoto)
            feitos += len(arqs)
            print(f"{g} {i}-{j} pronto ({feitos / (time.time() - t0):.2f} quadros/s)", flush=True)
        open(selo, "w").close()
    print(f"Quadros prontos: {total}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro")
    for n in ("pasta", "blender", "godot", "voz"):
        ap.add_argument("--" + n, required=n == "pasta")
    ap.add_argument("--drive")
    ap.add_argument("--tamanho", default="720x1280")
    ap.add_argument("--perfil", default="alto")
    ap.add_argument("--tela", default="auto", choices=("auto", *motor.TELAS))
    ap.add_argument("--limite", type=int, default=3600)
    ap.add_argument("--etapas", default="voz,exportar,quadros,montar")
    a = ap.parse_args()
    a.roteiro, a.pasta = os.path.abspath(a.roteiro), os.path.abspath(a.pasta)
    nome, et = os.path.basename(os.path.dirname(a.roteiro)), a.etapas.split(",")
    os.makedirs(a.pasta, exist_ok=True)
    if "voz" in et:
        voz(a, nome)
    tempo = json.load(open(a.pasta + "/tempo.json"))
    grupos = list(dict.fromkeys(p["cena"] for p in tempo["planos"]))
    if "exportar" in et:
        exportar(a, tempo, grupos)
    if "quadros" in et:
        quadros(a, nome, grupos)
    if "montar" in et:
        mp4 = f"{a.pasta}/{nome}.mp4"
        print(motor.rodar([sys.executable, AQUI + "/montar.py", a.roteiro, a.pasta, mp4], 3600).strip(), flush=True)
        if a.drive:
            copiar(mp4, f"{a.drive}/{nome}/{nome}.mp4")
            print("Video salvo no Drive:", f"{a.drive}/{nome}/{nome}.mp4")


if __name__ == "__main__":
    main()
