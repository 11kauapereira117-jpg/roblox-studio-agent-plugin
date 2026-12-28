"""troca_gancho24.py: o troca_gancho22.py (intocado) com os sons e a legenda da V2.4. Mesmos argumentos."""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, AQUI + "/../v22", AQUI + "/../v21", AQUI + "/../v20", AQUI + "/../v17"]
import som24, fecha24, fecha17, troca_gancho22 as t
if __name__ == "__main__":
    fecha24.E.update(json.load(open(sys.argv[3])).get("estilo_legenda", {}))
    if fecha24.E: fecha17.legenda = fecha24.legenda
    t.main(*sys.argv[1:])
