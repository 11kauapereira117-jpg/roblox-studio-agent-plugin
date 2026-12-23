"""Narracao gravada em UM pedido so, sem transferencias repetidas.

audio.py pedido EPISODIO              junta as falas por voz e cena, grava narracao/blocos.json e escreve a mensagem para o estudio (Lovable)
audio.py receber EPISODIO PASTA...    acha os textos base64 nas pastas, confere o sha256, aplica o ritmo aprovado e corta uma fala por linha

A voz, o modelo, a velocidade e as pausas vem de perfis/narracao.json. Bloco com o mesmo texto e a mesma voz nunca e pedido de novo: os originais ficam no
repositorio. O estudio entrega FLAC em texto (base64) porque os arquivos de som dele nao tem link e chegam corrompidos pelo leitor de codigo."""
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(AQUI)
N = json.load(open(MOTOR + "/perfis/narracao.json"))
LETRAS = 420                                                     # bloco maior perde energia no fim; menor muda o tom a cada frase


def sha(b):
    return hashlib.sha256(b).hexdigest()


def falas(ep):
    """[(plano, voz, texto)] do roteiro compilado, na ordem."""
    sys.path.insert(0, AQUI)
    import direcao
    rot = json.load(open(direcao.roteiro(ep)))
    h = f"{MOTOR}/episodios/{ep}/historia.json"
    de = {k: v.get("voz", k) for k, v in (json.load(open(h)).get("vozes", {}) if os.path.isfile(h) else {}).items()}
    return [(f"{p['id']}_{n}", de.get(f["quem"], f["quem"]), f["texto"]) for p in rot["planos"] for n, f in enumerate(p.get("falas", []))]


def blocos(ep):
    """Falas seguidas da mesma voz viram um bloco. As falas curtas de um personagem ficam juntas num arquivo so."""
    r, abertos = [], {}
    for plano, quem, txt in falas(ep):
        b = abertos.get(quem)
        if b is None or sum(map(len, b["linhas"])) + len(txt) > LETRAS:
            b = abertos[quem] = dict(quem=quem, planos=[], linhas=[])
            r.append(b)
        b["planos"].append(plano)
        b["linhas"].append(txt)
    for b in r:
        v = N["vozes"][b["quem"]]
        b["arquivo"] = b["quem"] + "_" + sha(json.dumps([v["voz"], v["estilo"], b["linhas"]], ensure_ascii=False).encode())[:8]
    return r


def pedido(ep):
    d = f"{MOTOR}/episodios/{ep}/narracao"
    os.makedirs(d + "/originais", exist_ok=True)
    B = blocos(ep)
    json.dump(B, open(d + "/blocos.json", "w"), ensure_ascii=False, indent=1)
    falta = [b for b in B if not os.path.isfile(f"{d}/originais/{b['arquivo']}.flac")]
    if not falta:
        print("NADA A PEDIR: todos os blocos ja estao gravados.")
        return
    letras = sum(len(x) for b in falta for x in b["linhas"])
    vozes = "\n".join(f"- {q}: voice {N['vozes'][q]['voz']}. {N['vozes'][q]['estilo']}" for q in dict.fromkeys(b["quem"] for b in falta))
    textos = "\n".join(f"=== {b['arquivo']} ({b['quem']}) ===\n" + "\n".join(b["linhas"]) for b in falta)
    print(f"""New narration job, separate folder media/{ep}. Do NOT touch existing audio and do NOT edit the app or its pages. Do all three steps in this one turn.

STEP 1: check the workspace credit balance and the listed price of Lovable's OWN speech generation ({N['origem']['modelo']}; NOT ElevenLabs, NOT any connected key). Total text is about {letras} characters in {len(falta)} files. Use ONLY free credits. If the free balance does not cover ALL files, generate NOTHING and reply with the balance, the cost and when free credits renew. Never enable paid usage or top-ups.

STEP 2 (only if it all fits): generate the {len(falta)} files in parallel, one take each, no retries for taste, as lossless WAV media/{ep}/NAME.wav.

STEP 3 (same turn, needed for delivery): convert each WAV to 16-bit mono FLAC at its own sample rate (ffmpeg -compression_level 12) and write its base64, on ONE line with no line breaks and nothing else, to media/{ep}/b64/NAME.txt. Write media/{ep}/b64/sha256.txt with one line per FLAC: "<sha256 of the FLAC bytes>  NAME". Reply with the paths, durations and credits spent.

VOICES
{vozes}
In ALL files every line is a separate phrase: short natural pause of about 0.4 second between lines, no long pause inside a line. Do NOT speak labels or file names. Read exactly the text, no additions.

{textos}""")


def integro(b):
    """O FLAC traz o MD5 das amostras: decodifica e compara. Vale como prova quando a lista de sha256 nao veio."""
    with tempfile.TemporaryDirectory() as t:
        open(t + "/a.flac", "wb").write(b)
        x = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", t + "/a.flac", "-f", "s16le", "-"], capture_output=True)
    return b[:4] == b"fLaC" and x.returncode == 0 and hashlib.md5(x.stdout).digest() == b[26:42]


def textos(pastas):
    """(nome do arquivo, base64) de todo base64 de FLAC (comeca com fLaC) dentro dos arquivos das pastas, sozinho ou no meio de uma resposta."""
    for d in pastas:
        for raiz, _, nomes in os.walk(d):
            for n in sorted(nomes):
                a = os.path.join(raiz, n)
                if os.path.getsize(a) < 60e6:
                    for t in re.findall(rb"ZkxhQ[A-Za-z0-9+/]+={0,2}", open(a, "rb").read()):
                        yield n.rsplit(".", 1)[0], t


def receber(ep, pastas):
    import numpy as np
    import soundfile as sf
    from alinhar import Ouvido, limpa
    from ritmo import encurtar
    d = f"{MOTOR}/episodios/{ep}/narracao"
    B = json.load(open(d + "/blocos.json"))
    certos = {}
    for raiz in pastas:                                           # "sha256  NOME" em qualquer arquivo da entrega
        for a, _, nomes in os.walk(raiz):
            for n in nomes:
                if os.path.getsize(os.path.join(a, n)) < 2e6:
                    certos.update({h.decode(): x.decode() for h, x in re.findall(rb"\b([0-9a-f]{64})\s+\*?(?:\S*/)?(\w+?)(?:\.flac)?(?=\s|\\n|\"|$)", open(os.path.join(a, n), "rb").read())})
    nomes = {b["arquivo"] for b in B}
    for arq, t in textos(pastas):
        try:
            b = base64.b64decode(t + b"=" * (-len(t) % 4))
        except ValueError:
            continue
        n = certos.get(sha(b)) or (arq if arq in nomes and integro(b) else None)
        if n in nomes:
            open(f"{d}/originais/{n}.flac", "wb").write(b)
    # provisorio/NOME.flac deixa a producao andar quando o estudio parou no meio; "pedido" continua pedindo a voz oficial
    onde = {b["arquivo"]: next((x for x in (f"{d}/{p}/{b['arquivo']}.flac" for p in ("originais", "provisorio")) if os.path.isfile(x)), None) for b in B}
    falta = [k for k, x in onde.items() if not x]
    if falta:
        raise SystemExit("Faltam ou chegaram corrompidos: " + ", ".join(falta))
    modelos = next(p for p in (os.environ.get("ARKIDIA_OUVIDO", ""), "/tmp/arkidia/voz/ouvido") if os.path.isdir(p))
    ouvido, P, total, planos = Ouvido(modelos), N["perfis"]["tiktok_facebook"], 0, set()
    for b in B:
        v = P["velocidade"].get(b["quem"], P["velocidade"]["outros"])
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", onde[b["arquivo"]], "-af", f"rubberband=tempo={v}:pitchq=quality:formant=preserved:transients=smooth", "-ar", "48000", "-ac", "1", t + "/a.wav"], check=True)
            a, sr = sf.read(t + "/a.wav")
        a = encurtar(a, sr, P["pausa_maxima"], [])
        ws, certo = ouvido.alinhar(" ".join(b["linhas"]), a, sr)
        if certo < .6:
            raise SystemExit(f"{b['arquivo']}: so {certo:.0%} do texto foi reconhecido na gravacao. Confira se o estudio leu o texto certo.")
        i, cortes = 0, [0]
        for x in b["linhas"][:-1]:                                # corta no meio do silencio entre a ultima palavra de uma linha e a primeira da outra
            i += len([w for w in x.split() if limpa(w)])
            f0, f1 = int(ws[i - 1][2] * sr) - int(.10 * sr), int(ws[i][1] * sr) + int(.10 * sr)
            e = np.convolve(np.abs(a[max(0, f0):f1]), np.ones(int(.03 * sr)), "same")
            cortes.append(max(0, f0) + int(e.argmin()))
        cortes.append(len(a))
        for p, x, y in zip(b["planos"], cortes, cortes[1:]):
            if y - x < .25 * sr:
                raise SystemExit(f"{p}: fala curta demais depois do corte")
            sf.write(f"{d}/{p}.flac", a[x:y], sr, subtype="PCM_16")
            planos.add(p + ".flac")
            total += (y - x) / sr
        print(f"{b['arquivo']}: {len(b['linhas'])} falas, {len(a) / sr:.1f} s, {certo:.0%} conferido no audio")
    for n in os.listdir(d):                                       # corte antigo de uma fala que saiu do roteiro
        if n.endswith(".flac") and n not in planos:
            os.remove(f"{d}/{n}")
    print(f"total {total:.1f} s em {len(planos)} falas")


if __name__ == "__main__":
    pedido(sys.argv[2]) if sys.argv[1] == "pedido" else receber(sys.argv[2], sys.argv[3:])
