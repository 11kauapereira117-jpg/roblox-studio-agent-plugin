"""Pipeline do prototipo Godot: exporta do Blender, grava com o Movie Maker Mode, mede e monta o MP4.

python3 rodar.py --blender /abs/blender --godot /abs/Godot --pasta /abs/trabalho [--trecho corredor] [--tamanho 720x1280]
        [--perfil alto|leve] [--inicio 1 --fim 120] [--referencia /abs/video_do_blender.mp4] [--tela auto|xvfb|weston]
Com --referencia monta tambem comparativo_15s.mp4: 5 s Blender, 5 s Godot, 5 s lado a lado."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(AQUI)


def rodar(cmd, limite, **k):
    p = subprocess.run([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=limite, **k)
    if p.returncode:
        raise RuntimeError(f"Falhou ({p.returncode}): " + "\n".join(p.stdout.splitlines()[-25:]))
    return p.stdout


def versao():
    h = hashlib.sha256()
    for d in (os.path.join(MOTOR, "arkidia"), AQUI):
        for n in sorted(os.listdir(d)):
            if n.endswith(".py") and n != "rodar.py":
                h.update(open(os.path.join(d, n), "rb").read())
    return h.hexdigest()[:8]


def exportar(a):
    """So exporta de novo se personagens, cenario, animacao ou conversor mudarem."""
    cena = os.path.join(a.pasta, f"cena_{a.trecho}_{versao()}")
    if not os.path.isfile(cena + "/cena.glb"):
        print(rodar([a.blender, "-b", "--python-exit-code", "1", "-P", AQUI + "/exportar.py", "--", "--trecho", a.trecho, "--saida", cena], 900).split("[ARKIDIA] exportado")[-1].splitlines()[0])
    return cena


TELAS = ("xvfb", "weston")


def comando(tela, cmd):
    """Abre o Godot numa tela virtual. Em alguns servidores so o Weston deixa a placa de video ser usada."""
    if tela == "xvfb":
        return ["xvfb-run", "-a", "-s", "-screen 0 2160x3840x24", *cmd, "--display-driver", "x11"]
    gl = "--renderer=gl" if "--renderer" in subprocess.run(["weston", "--help"], capture_output=True, text=True).stdout else "--use-gl"
    return ["bash", "-c", f"""export XDG_RUNTIME_DIR=$(mktemp -d); chmod 700 $XDG_RUNTIME_DIR
for g in {gl} ''; do
  weston --backend=$(weston --version | grep -qE ' (9|1[0-2])\\.' && echo headless-backend.so || echo headless) $g --width=2160 --height=3840 --socket=arkidia --idle-time=0 >$XDG_RUNTIME_DIR/log 2>&1 & w=$!
  for i in $(seq 50); do [ -S $XDG_RUNTIME_DIR/arkidia ] && break; kill -0 $w 2>/dev/null || break; sleep .1; done
  [ -S $XDG_RUNTIME_DIR/arkidia ] && break
done
WAYLAND_DISPLAY=arkidia "$@"; r=$?; kill $w; exit $r""", "arkidia", *cmd, "--display-driver", "wayland"]


def godot(a, cena, tela, avi, med, tamanho, *extra):
    proj = os.path.join(a.pasta, "projeto")
    shutil.rmtree(proj, ignore_errors=True)
    shutil.copytree(AQUI + "/projeto", proj)
    # o Movie Maker grava no tamanho do projeto (--resolution so estica a imagem)
    conf, (w, h) = proj + "/project.godot", tamanho.split("x")
    txt = open(conf).read().replace("viewport_width=720", "viewport_width=" + w).replace("viewport_height=1280", "viewport_height=" + h)
    if "fsr" in extra:                                                # desenha com 77% do tamanho e reconstroi: 29% menos tempo em 1920x1080, medido na CPU
        txt = txt.replace("anti_aliasing/quality/msaa_3d=0\n", "anti_aliasing/quality/msaa_3d=0\nscaling_3d/mode=1\nscaling_3d/scale=0.77\n")
    fps = json.load(open(cena + "/cena.json"))["fps"]
    txt = txt.replace("movie_writer/fps=24", f"movie_writer/fps={fps}")
    open(conf, "w").write(txt)
    for v in (avi, med):
        if os.path.exists(v):
            os.remove(v)
    cmd = comando(tela, [a.godot, "--path", proj, "--rendering-driver", "vulkan", "--audio-driver", "Dummy", "--write-movie", avi, "--fixed-fps", str(fps)])
    txt = rodar([*cmd, "--", "--cena", cena, "--saida", med, *extra], a.limite)
    if not os.path.isfile(med):
        raise RuntimeError("O Godot nao terminou:\n" + "\n".join(txt.splitlines()[-25:]))
    r = json.load(open(med))
    r["tela"], r["erros"] = tela, [l for l in txt.splitlines() if re.search(r"\b(SCRIPT )?ERROR\b", l)][:5]
    return r


def escolher_tela(a, cena):
    """A primeira tela em que o Godot usa a placa de video de verdade; sem nenhuma, a que funcionar na CPU."""
    serve = None
    for t in TELAS if a.tela == "auto" else (a.tela,):
        try:
            r = godot(a, cena, t, os.path.join(a.pasta, "teste.avi"), os.path.join(a.pasta, "teste.json"), "180x320", "--fim", a.inicio, "--inicio", a.inicio, "--aquecer", "1", "--perfil", "leve")
        except (RuntimeError, subprocess.TimeoutExpired, OSError) as e:
            print(f"Tela {t}: nao funcionou -", str(e).splitlines()[-1][:200])
            continue
        print(f"Tela {t}: {r['placa']}", flush=True)
        if not re.search("llvmpipe|lavapipe|swiftshader", r["placa"], re.I):
            return t
        serve = serve or t
    if serve is None:
        raise SystemExit("O Godot nao abriu em nenhuma tela virtual.")
    print("AVISO: sem placa de video, o Godot vai usar a CPU.")
    return serve


def faixas(val):
    """Filtro que deixa so os quadros validos (fora os de aquecimento)."""
    r, i = [], 0
    while i < len(val):
        j = i
        while j < len(val) and val[j] == val[i]:
            j += 1
        if val[i]:
            r.append(f"between(n,{i},{j - 1})")
        i = j
    return "+".join(r)


def conferir(arq, tam, n):
    i = rodar(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames", "-of", "csv=p=0", arq], 600).strip()
    if i != f"{tam.replace('x', ',')},24/1,{n}":
        raise RuntimeError(f"Video fora do padrao: {i}")


X264 = ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def mp4(avi, r, saida, tam):
    n = sum(r["valido"])
    rodar(["ffmpeg", "-loglevel", "error", "-y", "-i", avi, "-an", "-vf", f"select='{faixas(r['valido'])}',setpts=N/24/TB", "-r", "24", *X264, saida], 1800)
    conferir(saida, tam, n)
    return n


def comparar(ref, god, saida, n):
    """Os mesmos quadros nos dois motores: Blender, Godot e lado a lado."""
    def rot(t):
        return f"drawtext=text='{t}':fontcolor=white:fontsize=34:borderw=3:x=(w-tw)/2:y=40"
    g = (f"[0]scale=720:1280:flags=lanczos,setsar=1,split[a][a2];[1]scale=720:1280:flags=lanczos,setsar=1,split[b][b2];[a]{rot('Blender')}[A];[b]{rot('Godot')}[B];"
         f"[a2]crop=356:1280:182:0,pad=360:1280:0:0:white,{rot('Blender')}[c];[b2]crop=360:1280:180:0,{rot('Godot')}[d];[c][d]hstack[C];[A][B][C]concat=n=3")
    rodar(["ffmpeg", "-loglevel", "error", "-y", "-i", ref, "-i", god, "-filter_complex", g, "-r", "24", *X264, saida], 1800)
    conferir(saida, "720x1280", 3 * n)


def ssim(a, b):
    t = rodar(["ffmpeg", "-hide_banner", "-i", a, "-i", b, "-lavfi", "[0]scale=360:640[x];[1]scale=360:640[y];[x][y]ssim", "-f", "null", "-"], 600)
    return float(re.search(r"All:([\d.]+)", t).group(1))


def main():
    ap = argparse.ArgumentParser()
    for n in ("blender", "godot", "pasta"):
        ap.add_argument("--" + n, required=True)
    ap.add_argument("--trecho", default="corredor")
    ap.add_argument("--tamanho", default="720x1280")
    ap.add_argument("--perfil", choices=("alto", "leve"), default="alto")
    ap.add_argument("--inicio", type=int, default=1)
    ap.add_argument("--fim", type=int, default=120)
    ap.add_argument("--aquecer", type=int, default=30)
    ap.add_argument("--limite", type=int, default=3600)
    ap.add_argument("--referencia", default="", help="MP4 do Blender com os mesmos quadros")
    ap.add_argument("--tela", choices=("auto",) + TELAS, default="auto")
    a = ap.parse_args()
    a.pasta = os.path.abspath(a.pasta)
    os.makedirs(a.pasta, exist_ok=True)
    cena = exportar(a)
    tela = escolher_tela(a, cena)
    t0 = time.time()
    avi = os.path.join(a.pasta, a.trecho + ".avi")
    r = godot(a, cena, tela, avi, os.path.join(a.pasta, a.trecho + ".json"), a.tamanho, "--inicio", a.inicio, "--fim", a.fim, "--perfil", a.perfil, "--aquecer", a.aquecer)
    video = os.path.join(a.pasta, f"godot_{a.trecho}_{a.tamanho}_{a.perfil}.mp4")
    n = mp4(avi, r, video, a.tamanho)
    r["processo_inteiro_s"] = round(time.time() - t0, 1)
    r.pop("valido")
    if a.referencia:
        r["ssim_blender"] = ssim(a.referencia, video)
        comparar(a.referencia, video, os.path.join(a.pasta, "comparativo_15s.mp4"), n)
    json.dump(r, open(video[:-4] + ".json", "w"), indent=1)
    print("\n=== COPIE DAQUI ===")
    print(f"Placa: {r['placa']} | tela {r['tela']} | {a.tamanho} | perfil {a.perfil} | semelhanca com o Blender {r.get('ssim_blender', 'nao medida')}")
    print(f"{r['quadros_por_segundo']:.1f} quadros por segundo (media {r['segundos_por_quadro'] * 1000:.0f} ms, mediana {r['mediana'] * 1000:.0f} ms, pior {r['pior'] * 1000:.0f} ms)")
    print(f"{r['quadros']} quadros, processo inteiro {r['processo_inteiro_s']} s, memoria {r['memoria_mb']:.0f} MB, video {r['video_mb']:.0f} MB, erros {r['erros'] or 'nenhum'}")
    print("=== ATE AQUI ===")


if __name__ == "__main__":
    main()
