"""render33.py: o render22.py (intocado) com o projeto da V3.3. Mesmos argumentos."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v22"]
import render22 as r; r.AQUI = AQUI
if __name__ == "__main__":
    if "--cena" not in sys.argv: sys.argv += ["--cena", AQUI + "/../v30/projeto/cena30.gd"]
    r.main()
