"""Guarda musicas na biblioteca do WORLDS 3D: mede, acha a entrada, comprime e registra origem e licenca.
Uso: python trilha_guardar.py PASTA_DOS_ARQUIVOS   (nome do arquivo = pagina do OpenGameArt; a lista FAIXAS diz o que entra)"""
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)) + "/trilha/"
# nome: (pagina, categorias da melhor para a pior, titulo, autor, licenca)
FAIXAS = {
 "natal_sinos": ("happy-synths-loop-with-slight-christmas-feeling", ["natal", "aventura", "comemoracao"], "Happy synths loop (with slight Christmas feeling)", "3xBlast", "CC0"),
 "natal_cidade": ("every-xmas-merry-xmas", ["natal", "comemoracao"], "Every Xmas, Merry Xmas", "congusbongus", "CC0"),
 "natal_brinquedo": ("wintery-loop", ["natal"], "Wintery loop", "Emma_MA", "CC0"),
 "natal_jingle": ("jingle-bells", ["natal"], "Jingle Bells", "ChristmasSongs", "CC0"),
 "comedia_jardim": ("trouble-in-the-garden", ["comedia", "tensao_leve", "curiosidade"], "Trouble in the garden", "Augmentality (Brandon Morris)", "CC0"),
 "comedia_acustica": ("comedy-funny-background-song", ["surpresa", "comedia"], "Comedy Funny Background Song", "Almitory", "CC0"),
 "comedia_confusao": ("trouble-orchestra", ["comedia", "surpresa"], "Trouble", "migfus20", "CC-BY 4.0"),
 "surpresa_gato": ("cat-orchestra", ["surpresa", "comedia"], "My Cat", "migfus20", "CC-BY 4.0"),
 "festa_pizza": ("catch-me-if-you-can", ["comemoracao", "aventura"], "Catch me if you can", "poinl", "CC0"),
 "festa_fazenda": ("casual-game-track", ["comemoracao", "aventura"], "Casual game track", "Alexandr Zhelanov", "CC-BY 3.0"),
 "aventura_alegre": ("happy-tune", ["aventura", "comemoracao"], "Happy tune", "syncopika", "CC-BY 3.0"),
 "curioso_italiano": ("the-italian-heist-looping", ["curiosidade", "tensao_leve"], "The Italian Heist", "Eric Matyas (soundimage.org)", "CC-BY 3.0"),
 "curioso_maroto": ("deliciously-sour", ["curiosidade", "comedia"], "Deliciously Sour", "Matthew Pablo", "CC-BY 3.0"),
 "curioso_escola": ("school-of-quirks", ["curiosidade", "comedia"], "School of Quirks", "Zander Noriega", "CC-BY 3.0"),
 "tensao_ponta_de_pe": ("sneaking-around", ["tensao_leve", "curiosidade"], "Sneaking around", "Umplix", "CC0"),
}
SR = 24000
def ler(f, s=100):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-t", str(s), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).astype(float)
def nivel(x, j=.25):
    n = int(SR * j); k = len(x) // n
    return 20 * np.log10(np.sqrt((x[:k * n].mean(1).reshape(k, n) ** 2).mean(1)) + 1e-6)
def uma(i):
    nome, (pag, cat, tit, aut, lic) = i
    x = ler(glob.glob(f"{sys.argv[1]}/{pag}.*")[0]); db = nivel(x); med = np.median(db)
    q = np.flatnonzero(db > med - 25); x = x[q[0] * SR // 4:(q[-1] + 1) * SR // 4]; db = nivel(x)      # sem silencio nas pontas
    e = int(np.argmax(np.convolve(db, np.ones(4) / 4, "valid") > med - 2.5))                             # entrada: 1o trecho ja "tocando"
    y = np.abs(x[max(0, e - 1) * SR // 4:(e + 2) * SR // 4]).max(1); ent = max(0, e - 1) / 4 + (np.argmax(y > .35 * y.max()) / SR - .01 if e else 0)
    P = np.abs(np.fft.rfft(x.mean(1))) ** 2; F = np.fft.rfftfreq(len(x), 1 / SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "5", "-ar", "44100", AQUI + nome + ".ogg"],
                   input=(x / np.abs(x).max() * .9).astype(np.float32).tobytes(), check=True)
    return nome, dict(categorias=cat, titulo=tit, autor=aut, licenca=lic, origem="https://opengameart.org/content/" + pag, conferido="2026-12-24", segundos=round(len(x) / SR, 1), entrada=round(max(0, ent), 2),
                      no_celular=round(float(P[F > 300].sum() / P.sum()), 2), oscila_db=round(float(np.percentile(db, 90) - np.percentile(db, 10)), 1))
if __name__ == "__main__":
    os.makedirs(AQUI, exist_ok=True)
    with ThreadPoolExecutor(4) as ex: c = dict(ex.map(uma, FAIXAS.items()))
    json.dump(c, open(AQUI + "catalogo.json", "w"), ensure_ascii=False, indent=1)
    for k, v in c.items(): print(f"{k:20s} {v['segundos']:6} entrada {v['entrada']:5} celular {v['no_celular']} oscila {v['oscila_db']} {v['licenca']}")
