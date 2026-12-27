"""Abre a cadeia de elenco ate a V3.4 sem tocar nela: quem importa ganha E, J, M, K, G5, bloco, tubo, hx..."""
import os, sys
A34 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../v34"); _f34 = A34 + "/gente34.py"
exec(compile(open(_f34).read().split('if __name__ == "__main__":\n    exec(')[0].replace("__file__", repr(_f34)), _f34, "exec"))
