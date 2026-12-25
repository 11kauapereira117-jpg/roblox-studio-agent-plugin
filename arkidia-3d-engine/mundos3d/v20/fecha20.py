"""fecha20.py CENAS.json PASTA_DOS_BLOCOS FONTE.ttf SAIDA.mp4 [NARRACAO] : junta os blocos, legenda, som V2.0, -15 LUFS e confere (quadros, preto, congelado, pico, voz acima do resto)."""
import glob, json, os, re, shutil, subprocess, sys, tempfile
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, AQUI + "/../v17"]
import som20
from fecha17 import legenda, lufs, roda


def main(cenas, pasta, fonte, sai, narr=None):
    C = json.load(open(cenas)); T = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(sai))); q = round(C["dur"] * 30)
    try:
        B = sorted(glob.glob(pasta + "/[0-9]*.mp4")); open(T + "/l.txt", "w").write("".join(f"file '{os.path.abspath(b)}'\n" for b in B)); roda("-f", "concat", "-safe", "0", "-i", T + "/l.txt", "-c", "copy", T + "/v.mp4")
        w, h, n = map(int, subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=width,height,nb_read_packets", "-of", "csv=p=0", T + "/v.mp4"], capture_output=True, text=True).stdout.strip().split(",")); assert n == q, f"quadros {n}, esperado {q}"
        os.makedirs(T + "/f"); shutil.copy(fonte, T + "/f/"); legenda(C["legendas"], w, h, T + "/l.ass")
        t, cat, pi, ne = som20.montar(C, narr); sf.write(T + "/s.wav", t, som20.SR); alvo = -15.0; g = alvo - lufs(T + "/s.wav")[0]
        for _ in range(3): roda("-i", T + "/s.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.80:attack=3:release=60:level=false", "-ar", "48000", T + "/m.wav"); g += alvo - lufs(T + "/m.wav")[0]
        roda("-i", T + "/v.mp4", "-i", T + "/m.wav", "-vf", f"ass={T}/l.ass:fontsdir={T}/f,format=yuv420p", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF", "18"), "-maxrate", "16M", "-bufsize", "32M", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(C["dur"]), sai)
        d = subprocess.run(["ffmpeg", "-hide_banner", "-i", sai, "-vf", "blackdetect=d=0.05,freezedetect=n=0.0005:d=0.25", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        i, p = lufs(sai); fala = np.abs(pi["voz"]) > .06 if narr else np.ones(len(t), bool); nv = lambda x: round(20 * np.log10(np.sqrt(np.mean(np.asarray(x)[fala] ** 2)) + 1e-9), 1)
        print(json.dumps({"tela": f"{w}x{h}", "quadros": n, "LUFS": i, "pico_dBTP": p, "preto": d.count("black_start"), "congelado": re.findall(r"freeze_start: ([\d.]+)", d), "efeitos": ne, "nivel_na_fala_dB": {k: nv(x) for k, x in pi.items()}}))
        open(sai[:-4] + "_creditos.txt", "w").write("\n".join(sorted({f"\"{cat[m[2]]['titulo']}\" por {cat[m[2]]['autor']}, licenca {cat[m[2]]['licenca']}: {cat[m[2]]['origem']}" for m in C["som"].get("musica", []) if cat[m[2]]["licenca"] != "CC0"})) + "\n")
    finally: shutil.rmtree(T)


if __name__ == "__main__": main(*sys.argv[1:])
