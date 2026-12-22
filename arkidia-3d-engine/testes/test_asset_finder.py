"""python3 -m unittest discover -s testes   (sem rede e sem token)"""
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from arkidia.asset_finder import AssetFinder, biblioteca, politica  # noqa: E402
from arkidia.asset_finder.roteiro import analisar  # noqa: E402
from arkidia.asset_finder.sketchfab import Cliente, ErroSketchfab, validar_uid  # noqa: E402


def modelo(i, **k):
    m = {"uid": f"{i:032x}", "name": f"Blocky Zombie {i}", "isDownloadable": True, "faceCount": 1000 + i,
         "vertexCount": 900 + i, "animationCount": 1, "likeCount": 5, "tags": [], "description": "",
         "user": {"username": f"autor{i}", "profileUrl": "https://sketchfab.com/a"},
         "license": {"label": "CC Attribution"}, "archives": {"glb": {"size": 10 ** 6}}, "thumbnails": {"images": []}}
    m.update(k)
    return m


class Falso:
    def __init__(self, ms):
        self.ms = ms

    def pesquisar(self, q, lic, **f):
        return [dict(m) for m in self.ms] if lic == "by" else []

    def autenticar(self):
        return "Token"

    def modelo(self, uid):
        return dict(self.ms[0])

    def baixar(self, *a):
        raise AssertionError("nao deveria baixar")


NEED = analisar("um zumbi aparece")[0]


class Testes(unittest.TestCase):
    def test_roteiro(self):
        r = analisar("Um menino R15 foge de um MONSTRO na floresta com uma lanterna e um chapéu")
        self.assertEqual([n["categoria"] for n in r],
                         ["personagem", "personagem", "monstro", "cenario", "objeto", "acessorio"])
        self.assertEqual(analisar("nada aqui"), [])

    def test_licencas(self):
        for lab, ok in (("CC Attribution", 1), ("CC0 Public Domain", 1), ("CC Attribution-NonCommercial", 0),
                        ("CC Attribution-NoDerivs", 0), ("CC Attribution-ShareAlike", 0), ("Editorial", 0), ("", 0)):
            self.assertEqual(bool(politica.licenca({"license": {"label": lab}})), bool(ok), lab)
        self.assertIsNone(politica.licenca({"license": None}))

    def test_filtros_e_tres_opcoes(self):
        ruins = [modelo(20, license={"label": "CC Attribution-NonCommercial"}), modelo(21, name="FNAF Freddy zombie"),
                 modelo(22, faceCount=10 ** 6), modelo(23, isAgeRestricted=True),
                 modelo(24, faceCount=7, vertexCount=7), modelo(25, faceCount=7, vertexCount=7)]
        op, desc = AssetFinder(Falso([modelo(i) for i in range(1, 6)] + ruins)).pesquisar(NEED)
        self.assertEqual(len(op), 3)
        self.assertEqual(len({o["autor"] for o in op}), 3)
        self.assertEqual(sum(desc.values()), 6)

    def test_aviso_roblox(self):
        self.assertTrue(politica.avisos(modelo(1, name="Roblox R15 Dummy"))[0].startswith("ALTO"))
        self.assertEqual(politica.avisos(modelo(1)), [])

    def test_download_reconfere_licenca(self):
        with self.assertRaisesRegex(RuntimeError, "licenca"):
            AssetFinder(Falso([modelo(1, license={"label": "CC Attribution-NonCommercial"})])) \
                .aprovar_e_baixar("0" * 32, "zumbi", "/nada")

    def test_download_sem_tamanho_no_detalhe(self):
        falso = Falso([modelo(1, archives=None)])
        falso.baixar = lambda uid, pasta, mb: "ok.glb"
        self.assertEqual(AssetFinder(falso).aprovar_e_baixar("0" * 32, "zumbi", "/nada")[0], "ok.glb")

    def test_token_obrigatorio_e_uid(self):
        with self.assertRaisesRegex(ErroSketchfab, "SKETCHFAB_API_TOKEN"):
            Cliente(token="").baixar("0" * 32, "/nada")
        for ruim in ("", "../x", "g" * 32, "0" * 31):
            with self.assertRaises(ErroSketchfab):
                validar_uid(ruim)

    def test_zip_inseguro(self):
        with tempfile.TemporaryDirectory() as d:
            z = os.path.join(d, "a.zip")
            with zipfile.ZipFile(z, "w") as f:
                f.writestr("../fora.gltf", "{}")
            with self.assertRaisesRegex(RuntimeError, "inseguro"):
                biblioteca.extrair(z, os.path.join(d, "o"))
            self.assertFalse(os.path.exists(os.path.join(d, "fora.gltf")))

    def test_biblioteca_e_creditos(self):
        f = AssetFinder(Falso([])).ficha(modelo(1), "zumbi")
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as src:
            io.open(os.path.join(src, "modelo.blend"), "w").write("x")
            with self.assertRaises(RuntimeError):
                biblioteca.registrar(d, src, f, {"aprovado": False, "graves": ["x"]})
            for _ in range(2):
                dest = biblioteca.registrar(d, src, f, {"aprovado": True})
            self.assertTrue(os.path.exists(os.path.join(dest, "modelo.blend")))
            self.assertEqual(len(json.load(open(os.path.join(d, "indice.json")))), 1)
            c = open(os.path.join(d, "CREDITOS.md")).read()
            self.assertEqual(c.count("autor1"), 1)
            self.assertIn("CC BY 4.0", c)


if __name__ == "__main__":
    unittest.main()
