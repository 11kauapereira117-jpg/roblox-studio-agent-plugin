"""Parte automatica de ARKIDIA_GROWTH_RULES.md. antes(): trava ou avisa antes de gastar tempo; depois(): mede o video pronto e grava a checklist ao lado."""
import json
import os
import re
import subprocess

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def antes(rot):
    perfil = json.load(open(f"{M}/perfis/{rot['perfil']}.json"))
    P, erro, aviso = rot["planos"], [], []
    if rot.get("idioma") != perfil["idioma"]:
        erro.append(f"regra 2: o perfil e em {perfil['idioma']}")
    if not P[0].get("falas") and not rot.get("narracao_inteira"):
        erro.append("regra 7: o primeiro plano precisa falar o gancho")
    if [p["id"] for p, q in zip(P, P[1:]) if p["dir"]["camera"][0] == q["dir"]["camera"][0] and not rot.get("narracao_inteira")]:
        erro.append("enquadramento repetido em planos seguidos")
    if rot["idioma"] != "pt" and sum(bool(p.get("falas")) for p in P) > len(rot.get("traducao", [])):
        aviso.append("falta traducao em portugues para revisao")
    if not rot.get("teste"):                                              # episodio completo: o que depende do dono do canal
        for k, n in (("titulos", "regra 6: titulos para validar"), ("thumbnail", "regra 6: ideia de thumbnail"), ("playlist", "regra 12: playlist"), ("proximo", "regra 13: episodio recomendado na tela final")):
            if not rot.get(k):
                erro.append("falta " + n)
    for x in aviso:
        print("[REGRAS] aviso:", x)
    if erro:
        raise SystemExit("[REGRAS] " + "; ".join(erro))


def _quadros(rot, tempo):
    """Duracao de cada enquadramento (um plano pode ter varias cameras)."""
    r = []
    for p, x in zip(rot["planos"], tempo["planos"]):
        t = [c["t"] for c in p["dir"].get("cams", [{"t": 0}])] + [x["quadros"] / tempo["fps"]]
        r += [b - a for a, b in zip(t, t[1:])]
    return r


def depois(rot, tempo, video, segundos):
    perfil = json.load(open(f"{M}/perfis/{rot['perfil']}.json"))
    d = tempo["total"] / tempo["fps"]
    q = [x["quadros"] / tempo["fps"] for x in tempo["planos"]]
    from concurrent.futures import ThreadPoolExecutor
    partes = 3 if d > 200 else 1

    def olhar(k):                                                        # som inteiro de uma vez; imagem em pedacos ao mesmo tempo (1 s de sobra em cada emenda)
        cmd = ["-i", video, "-vn", "-af", "ebur128=peak=true"] if k < 0 else ["-ss", str(max(0, k * d / partes - 1)), "-t", str(d / partes + 2), "-i", video, "-an", "-vf", "blackdetect=d=0.2,freezedetect=n=-60dB:d=0.8"]
        s = subprocess.run(["ffmpeg", "-hide_banner", *cmd, "-f", "null", "-"], capture_output=True, text=True)
        if s.returncode:
            raise SystemExit("conferencia interrompida: " + s.stderr[-300:])
        return s.stderr
    with ThreadPoolExecutor(4) as ex:
        r = "".join(ex.map(olhar, range(-1, partes)))
    lufs, pico = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", r)[-1])
    c = {"narrativa": {"fala comeca antes de 0,5 s": next(f["t"] + f["palavras"][0][1] for x in tempo["planos"] for f in x["falas"]) < .5, "nenhum plano passa do maximo": max(_quadros(rot, tempo)) <= perfil["ritmo"]["plano_maximo_s"] + .5},
         "visual": {"sem quadro preto": "black_start" not in r, "sem imagem parada": "freeze_start" not in r, "cortes por minuto": round((len(_quadros(rot, tempo)) - 1) / d * 60)},
         "sonora": {"volume perto de -14 LUFS": abs(lufs + 14) < 1.6, "pico sem estourar": pico <= -.5, "medido": [lufs, pico]},
         "comercial": {k: rot.get(k) or "pendente" for k in ("titulos", "thumbnail", "playlist", "proximo")},
         "custo": {"duracao_s": round(d, 2), "producao_s": round(segundos, 1), "segundos por segundo de video": round(segundos / d, 1), "servicos pagos": 0}}
    json.dump(c, open(video[:-4] + "_checklist.json", "w"), ensure_ascii=False, indent=1)
    ruim = [k for g in ("narrativa", "visual", "sonora") for k, v in c[g].items() if v is False]
    print("[REGRAS]", "reprovado em: " + ", ".join(ruim) if ruim else "checklist aprovada", json.dumps(c["custo"], ensure_ascii=False))
