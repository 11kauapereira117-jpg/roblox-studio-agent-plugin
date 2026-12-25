"""fecha21.py CENAS.json PASTA_DOS_BLOCOS FONTE.ttf SAIDA.mp4 [NARRACAO] : mesmo resultado do fecha20.py em menos tempo.
Som e imagem ao mesmo tempo; cada bloco e legendado uma vez e guardado em PASTA/legendado; preto e congelado conferidos na propria passada da legenda (sem abrir o video de novo); som medido so no som."""
import glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, threading, time
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, AQUI + "/../v20", AQUI + "/../v17"]
import som21
from fecha17 import legenda, lufs, roda
conta = lambda f: list(map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=width,height,nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")))


def main(cenas, pasta, fonte, sai, narr=None):
    T0 = time.time(); C = json.load(open(cenas)); T = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(sai))); q = round(C["dur"] * 30); X = {}; tempo = {}
    def som():
        try:
            t0 = time.time(); t, cat, pi, ne = som21.montar(C, narr); sf.write(T + "/s.wav", t, som21.SR); alvo = -15.0; g = alvo - lufs(T + "/s.wav")[0]
            for _ in range(3): roda("-i", T + "/s.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.80:attack=3:release=60:level=false", "-ar", "48000", T + "/m.wav"); g += alvo - lufs(T + "/m.wav")[0]
            roda("-i", T + "/m.wav", "-c:a", "aac", "-b:a", "192k", T + "/m.m4a"); X["som"] = (len(t), cat, pi, ne, t); tempo["som_s"] = round(time.time() - t0, 1)
        except BaseException as e: X["erro"] = e
    try:
        B = sorted(glob.glob(pasta + "/[0-9]*.mp4")); w, h, _ = conta(B[0]); K = os.path.abspath(pasta) + "/legendado"; os.makedirs(K, exist_ok=True); N = {}; D = {}; fila = list(B); trava = threading.Lock()
        os.makedirs(T + "/f"); shutil.copy(fonte, T + "/f/"); legenda(C["legendas"], w, h, T + "/l.ass"); m = threading.Thread(target=som); m.start(); t0 = time.time(); crf = os.environ.get("CRF", "22"); letra = open(T + "/l.ass", "rb").read().split(b"[Events]")[0] + open(fonte, "rb").read(); feitos = []

        def bloco(b):
            """Um bloco legendado e conferido; so refaz se a imagem, a legenda do trecho ou o ajuste mudou."""
            ini = int(os.path.basename(b)[:-4]) / 30; n = conta(b)[2]; fim = ini + n / 30; leg = [x for x in C["legendas"] if x[0] < fim + .5 and x[1] > ini - .5]
            k = K + "/" + hashlib.sha256(open(b, "rb").read() + letra + json.dumps([leg, ini, crf, 1]).encode()).hexdigest()[:20]
            if not os.path.exists(k + ".mp4"):
                r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", b, "-filter_complex", f"[0:v]setpts=PTS+{ini:.6f}/TB,ass={T}/l.ass:fontsdir={T}/f,setpts=PTS-{ini:.6f}/TB,format=yuv420p,blackdetect=d=0.05,split[a][b];[b]scale=360:-2:flags=fast_bilinear,freezedetect=n=0.0005:d=0.25,nullsink", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-threads", "1",
                                    "-preset", "medium", "-crf", crf, "-maxrate", "8M", "-bufsize", "16M", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", k + ".x.mp4"], capture_output=True, text=True)
                assert r.returncode == 0 and conta(k + ".x.mp4")[2] == n, r.stderr[-600:]
                json.dump([r.stderr.count("black_start"), [round(ini + float(x), 2) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]], open(k + ".json", "w")); os.replace(k + ".x.mp4", k + ".mp4"); feitos.append(b)
            N[b] = k + ".mp4"; D[b] = json.load(open(k + ".json"))

        def maquina():
            while "erro_v" not in X:
                with trava:
                    if not fila: return
                    b = fila.pop(0)
                try: bloco(b)
                except BaseException as e: X["erro_v"] = e
        M = [threading.Thread(target=maquina) for _ in range(4)]; [x.start() for x in M]; [x.join() for x in M]
        if "erro_v" in X: raise X["erro_v"]
        for f in glob.glob(K + "/*"):
            if f.rsplit(".", 1)[0] not in {x[:-4] for x in N.values()}: os.remove(f)                    # sobras de versoes antigas (sao so copias legendadas)
        open(T + "/l.txt", "w").write("".join(f"file '{N[b]}'\n" for b in B)); roda("-f", "concat", "-safe", "0", "-i", T + "/l.txt", "-c", "copy", T + "/i.mp4"); tempo["imagem_s"] = round(time.time() - t0, 1); tempo["blocos_refeitos"] = len(feitos); m.join()
        if "erro" in X: raise X["erro"]
        roda("-i", T + "/i.mp4", "-i", T + "/m.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", "-t", str(C["dur"]), sai)
        nf = conta(sai)[2]; assert nf == q, f"arquivo final com {nf} quadros, esperado {q}"
        roda("-i", sai, "-vn", "-c:a", "copy", T + "/fim.m4a"); i, p = lufs(T + "/fim.m4a"); nt, cat, pi, ne, _ = X["som"]; fala = np.abs(pi["voz"]) > .06 if narr else np.ones(nt, bool); nv = lambda x: round(20 * np.log10(np.sqrt(np.mean(np.asarray(x)[fala] ** 2)) + 1e-9), 1)
        print(json.dumps({"tela": f"{w}x{h}", "quadros": nf, "LUFS": i, "pico_dBTP": p, "preto": sum(x[0] for x in D.values()), "congelado": sum((D[b][1] for b in B), []), "efeitos": ne, "nivel_na_fala_dB": {k: nv(x) for k, x in pi.items()}, **tempo, "total_s": round(time.time() - T0, 1)}))
        open(sai[:-4] + "_creditos.txt", "w").write("\n".join(sorted({f"\"{cat[x[2]]['titulo']}\" por {cat[x[2]]['autor']}, licenca {cat[x[2]]['licenca']}: {cat[x[2]]['origem']}" for x in C["som"].get("musica", []) if cat[x[2]]["licenca"] != "CC0"})) + "\n")
    finally: shutil.rmtree(T)


if __name__ == "__main__": main(*sys.argv[1:])
