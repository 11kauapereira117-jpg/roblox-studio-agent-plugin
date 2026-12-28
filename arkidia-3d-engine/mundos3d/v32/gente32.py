"""Elenco V3.2: mesmo corpo da V3.1, mais casal e figurantes; olho oval simples vem do ator32.py. blender -b -P gente32.py -- SAIDA NOME..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../v31")
import gente31 as G31
from gente31 import *
T31.update({
 "BRUNA": dict(pele="EDBE98", cor="D9708C", calca="3E5476", sapato="F1E8D6", cabelo="B8803A", corpo=(.232, .190, .150, .126, .0, .164), perna=(.088, .074, .070, .070), braco=(.057, .052, .048), L=["jaqueta:F3E9DA", "H:rabo"], iris="3E5A3A"),
 "NAMORADO": dict(pele="C08A62", cor="4B4668", calca="8C7B5E", sapato="2E2A34", cabelo="1E1614", corpo=(.282, .240, .205, .146, .0, .176), perna=(.096, .080, .074, .070), braco=(.072, .062, .052), L=["camisa:DCD6E6", "H:curto"], iris="2A1A14"),
 "X1": dict(pele="C99A72", cor="5E8478", calca="4A4A58", sapato="E0D4BE", cabelo="8E8A8C", corpo=(.276, .250, .250, .178, .035, .200), perna=(.108, .092, .084, .070), braco=(.072, .062, .053), L=["camisa:E8DCC4", "H:curto", "bigode"], iris="4A3020"),
 "X3": dict(pele="7A4A30", cor="C98F3C", calca="4F4668", sapato="F1E8D6", cabelo="1A1210", corpo=(.238, .198, .160, .130, .0, .172), perna=(.096, .100, .120, .055), braco=(.060, .054, .050), L=["jaqueta:F1E8D6", "coque"], iris="2A1A14")})
_g = G31.gente
def gente(f, por):
    _g(f, por)
    for q in f["L"]:
        if q.startswith("H:"): R29.penteado(q[2:], f["cabelo"], por)
G31.gente = gente
if __name__ == "__main__": s = open(G31.__file__).read(); exec(compile(s[s.index("if __name__"):], "saida31", "exec"), dict(G31.__dict__, __name__="__main__"))
