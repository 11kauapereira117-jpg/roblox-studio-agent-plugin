"""fecha30.py: o fecha24.py (intocado) com os sons da V3.0. Mesmos argumentos."""
import json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + "/../v28", os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + "/../v24", os.path.dirname(os.path.abspath(__file__)) + "/../v21"]
import som28, fecha24, fecha21
if __name__ == "__main__":
    fecha24.E.update(json.load(open(sys.argv[1])).get("estilo_legenda", {}))
    if fecha24.E: fecha21.legenda = fecha24.legenda
    fecha21.main(*sys.argv[1:])
