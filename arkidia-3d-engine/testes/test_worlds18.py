"""V1.8: o que nao pode quebrar em silencio."""
import os, re, unittest
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d"); ler = lambda n: open(os.path.join(RAIZ, n), encoding="utf-8").read()


class V18(unittest.TestCase):
    def test_v17_continua_gerando_o_kit_dela(self):
        k = ler("v17/kit_geladeira.py"); self.assertIn('if __name__ == "__main__":', k); self.assertIn('    exporta("geladeira")', k)

    def test_monta_parte_da_v17_intocada(self):
        m = ler("v18/monta.sh"); self.assertIn("../v17/monta.sh", m); self.assertIn('extends "res://palco17.gd"', ler("v17/projeto/cena17.gd")); self.assertIn('extends "res://base18.gd"', ler("v18/projeto/cena18.gd"))

    def test_mao_tem_todas_as_poses_que_o_palco_pede(self):
        n = int(re.search(r"^N = (\d+)", ler("v18/gigante18.py"), re.M)[1]); self.assertIn(f"clampf(q, 0, 1) * {n - 1}.0", ler("v18/projeto/palco18.gd"))

    def test_bocas(self):
        for b in ("riso", "o", "eca"): self.assertIn(f'"g_boca_{b}"', ler("v18/gigante18.py"))

    def test_moradores_tem_cabeca(self):
        g = ler("v18/gente18.py")
        for c in re.findall(r'"3?[0-9A-F]{6}", "([a-z]+)"[,)]', re.search(r"NOVOS = \{(.*?)\n", g)[1]): self.assertIn(f'if q == "{c}":', g)

    def test_lente_troca_trechos_que_existem(self):                          # se a lente antiga mudar, a V1.8 avisa aqui e nao no render
        base = ler("v13/projeto/materiais.gd")
        for t in ("float r = raio(z);", "i<18", "float(i)/17."): self.assertIn(t, base)

    def test_materiais_fecham_as_chaves(self):
        for l in ler("v18/projeto/materiais18.gd").split("\n"):
            if l.startswith('\t"m18_') and "for (" not in l and "if (" not in l and "{ vec2" not in l: c = "".join(re.findall(r'"([^"]*)"', l)); self.assertEqual(c.count("}") - c.count("{"), 1, l[:40])

    def test_roteiro_inedito_fora_do_repositorio(self):
        self.assertEqual([f for _, _, F in os.walk(os.path.join(RAIZ, "v18")) for f in F if f.endswith((".json", ".png", ".mp4"))], [])


if __name__ == "__main__": unittest.main()
