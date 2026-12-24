"""Cena da thumbnail: python3 thumb.py PASTA (copia de episodio so com este quadro)."""
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI + "/../../producao")
from direcao_longa import *  # noqa
D = sys.argv[1]
os.makedirs(D, exist_ok=True)
for f in ("narracao.flac", "palavras.json"):
    shutil.copy(AQUI + "/" + f, D)
P(0, "quarto", [[0, 1.25, 2.9], [0, 1.30, 0], 38],
  O("brilho", (.30, .75, -.3), esc=4.2, v=.5), O("aura", (.35, .30, -.35), esc=3.0),
  O("notas", (.5, .35, -.25), n=1, esc=2.0, par=dict(n=9)), O("notas", (1.1, .15, -.22), n=2, esc=1.7, par=dict(n=8)),
  O("dino", (1.16, .52, .05), esc=-.36, esp=1.0, v=1.0),
  O("lapis_ouro", (-1.27, 1.98, .33), esc=1.2, rot=2.81),
  A("ele", (-.80, -.28, .35), ang=14, olhos="medo", boca="feliz", abre=1.0, sob=(-26, .1, -26, .1), mao_d=(26, 92, 62), mao_e=(20, 172, 66), am=0.0, passo="nao", esc=1.0),
  A("rab", (.36, .50, .42), ang=-15, boca="feliz", olhos="normal", mao_e=(60, 120, 10), mao_d=(60, 120, 10), am=0.0, passo="nao", esc=.6),
  O("gato", (-.10, .74, .60), esc=.8, par=dict(c="e8955a")),
  O("aberto", (.42, .60, .8), esc=2.0), O("nota", (-.30, .75, .9), n=4, esc=.8, rot=-.4), O("nota", (1.12, .80, .9), n=5, esc=.8, rot=.35), cob=False, livre=True)
P(2.9, "quarto", [[0, 1.2, 3], [0, 1, 0], 38], A("ele", (0, 0, 0)))
salvar(D, [], 8.0, titulos=["x"], thumbnail="x", playlist="x", proximo="x")
