"""V1.7: o que nao pode quebrar em silencio."""
import importlib.util, json, os, re, sys, tempfile, unittest
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d", "v17")
ler = lambda n: open(os.path.join(RAIZ, n), encoding="utf-8").read()


class V17(unittest.TestCase):
    def test_cameras_pedidas_existem(self):
        p = ler("projeto/palco17.gd")
        for n in ("REVELA", "EMPURRA", "PUXA", "RASTEIRA", "ORBITA", "SEGUE", "DE_CIMA", "BAIXO_PRA_CIMA"): self.assertIn(f'"{n}": {{', p); self.assertRegex(p, rf'\t\t"{n}":')
        for n in ("chicote", "impacto"): self.assertIn(n, p)

    def test_elenco(self):
        g = ler("gente17.py"); beto = re.search(r'"BETO": dict\((.*?)\),\n', g)[1]
        for x in ("fofa", "capuz", "cachecol", "topete", "olho=1.0", "curativo=1"): self.assertIn(x, beto)

    def test_materiais_tem_acabamento(self):
        for l in ler("projeto/materiais17.gd").split("\n"):
            if l.startswith('\t"m16_'): l = l[:l.rindex('"')]; self.assertEqual(l.count("}") - l.count("{"), 1, l[:40])   # o "{" do comeco mora no prefixo C; self.assertIn("EMISSION" if "m16_luz" in l else "ALBEDO", l)

    def test_roteiro_inedito_fora_do_repositorio(self):
        self.assertEqual([f for _, _, F in os.walk(RAIZ) for f in F if f.endswith(".json")], [])


if __name__ == "__main__": unittest.main()
