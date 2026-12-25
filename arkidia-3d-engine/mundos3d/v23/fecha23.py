"""fecha23.py: o fecha21.py (intocado) com os sons do gigante. Mesmos argumentos."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import som23, fecha21
if __name__ == "__main__": fecha21.main(*sys.argv[1:])
