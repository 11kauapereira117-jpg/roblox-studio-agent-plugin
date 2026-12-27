"""render35.py: o render22.py (intocado) com o projeto da V3.5. Mesmos argumentos."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v22"]
import render22 as r; r.AQUI = AQUI; r.LUZ = "curves=master='0/0 0.10/0.092 0.36/0.365 0.78/0.800 1/0.985',eq=saturation=0.98"      # preto mais fundo e cor contida
if __name__ == "__main__":
    if "--cena" not in sys.argv: sys.argv += ["--cena", AQUI + "/../v30/projeto/cena30.gd"]
    r.main()
