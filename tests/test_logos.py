"""Tests des logos d'entreprises facultatifs : slug, correspondance exacte, téléchargement simulé."""
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from wrapkit.logos import charger_index, correspondances, slug, telecharger  # noqa: E402


class Logos(unittest.TestCase):
    def test_slug_comme_simple_icons(self):
        self.assertEqual((slug("Hermès"), slug("AT&T"), slug("C++"), slug("Node.js")), ("hermes", "atandt", "cplusplus", "nodedotjs"))

    def test_correspondance_exacte_seulement(self):
        c = correspondances(["Orange", "Orange Business", "Atelier Lumen", "Renault Group", "Renault"])
        self.assertEqual(c["Orange"][0], "orange")
        self.assertNotIn("Orange Business", c)      # pas d'approximation : un mauvais logo est pire que pas de logo
        self.assertNotIn("Atelier Lumen", c)
        self.assertEqual(c["Renault Group"][0], "renault")  # suffixe générique retiré
        self.assertEqual(c["Renault"][0], "renault")

    def test_index_charge(self):
        self.assertGreater(len(charger_index()), 3000)

    def test_telechargement_simule(self):
        corr = {"Orange": ("orange", "Orange"), "Piege": ("piege", "Piege"), "Panne": ("panne", "Panne"), "Gros": ("gros", "Gros")}
        appels = []

        def get(url):
            appels.append(url)
            if url.endswith("orange.svg"):
                return b'<svg role="img"></svg>'
            if url.endswith("piege.svg"):
                return b"<html>pas un logo</html>"
            if url.endswith("gros.svg"):
                return b"<svg>" + b"x" * 30000
            raise OSError("réseau")

        with tempfile.TemporaryDirectory() as d:
            ok = telecharger(corr, Path(d), get)
            self.assertEqual(ok, {"Orange": "orange"})
            self.assertTrue((Path(d) / "orange.svg").is_file())
            self.assertFalse((Path(d) / "piege.svg").exists())
            n = len(appels)
            telecharger(corr, Path(d), get)  # déjà présent : pas de nouveau téléchargement de orange
            self.assertEqual(len(appels), n + 3)


if __name__ == "__main__":
    unittest.main()
