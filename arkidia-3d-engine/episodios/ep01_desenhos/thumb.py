"""Cena da thumbnail: python3 thumb.py PASTA (copia de episodio so com este quadro)."""
import os
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI + "/../../producao")
from direcao import *  # noqa
D = sys.argv[1]
os.makedirs(D, exist_ok=True)
for f in ("narracao.flac", "palavras.json"):
    shutil.copy(AQUI + "/" + f, D)
P(0, "quarto", [[0, 1.25, 2.9], [0, 1.18, 0], 38],
  O("brilho", (.10, .95, -.3), esc=4.5, v=.5), O("aura", (.0, .62, -.35), esc=2.6),
  A("ele", (-.62, .12, .1), ang=22, olhos="medo", boca="feliz", abre=1.0, sob=(-26, .1, -26, .1), segura="lapis", mao_d=(52, 128, 20), mao_e=(48, 96, 60), am=0.0, passo="nao", esc=1.0),
  O("dino", (1.12, .42, .2), esc=-.40, esp=1.0, v=1.0),
  A("rab", (.36, .52, .45), ang=-15, boca="feliz", olhos="normal", mao_e=(20, 190, 50), mao_d=(20, 190, 50), am=0.0, passo="nao", esc=.80),
  O("notas", (.25, .55, .5), n=1, esc=1.25, par=dict(n=10)), O("notas", (-.9, .45, .55), n=2, esc=1.0, par=dict(n=7)), O("notas", (1.0, .5, .55), n=3, esc=1.0, par=dict(n=7)),
  O("gato", (-.08, .52, .62), esc=.9, par=dict(c="e8955a")),
  O("aberto", (.28, .22, .8), esc=2.5), cob=False, livre=True)
P(2.9, "quarto", [[0, 1.2, 3], [0, 1, 0], 38], A("ele", (0, 0, 0)))
salvar(D, [], 8.0, titulos=["x"], thumbnail="x", playlist="x", proximo="x")
