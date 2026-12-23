"""Igual a godot/exportar_episodio.py, com o estilo dos shorts registrado antes. Mesmos argumentos."""
import os
import runpy
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(AQUI), os.path.dirname(AQUI) + "/godot", AQUI]
os.environ.setdefault("ARKIDIA_FPS", "30")
import cena_teste  # noqa: E402
import estilo  # noqa: E402

estilo.registrar()
cena_teste.registrar()
runpy.run_path(os.path.dirname(AQUI) + "/godot/exportar_episodio.py", run_name="__main__")
