"""Tests de l'assemblage des lots d'un agent (J6, J8)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from wrapkit.assembler import assembler  # noqa: E402
from wrapkit.valider import valider_fichier  # noqa: E402


def item(i, preuve=None):
    return {"date": "2026-04-%02d" % (i + 1), "entreprise": "Alpha %d" % i, "statut": "refus", "preuve": preuve or "msg-%d" % i, "confiance": "haute"}


class Lots(unittest.TestCase):
    def ecrire(self, d, nom, contenu):
        (Path(d) / nom).write_text(contenu if isinstance(contenu, str) else json.dumps(contenu), encoding="utf-8")

    def test_assemble_deux_lots_et_ignore_la_meme_preuve(self):
        with tempfile.TemporaryDirectory() as d:
            self.ecrire(d, "lot-001.json", [item(1), item(2)])
            self.ecrire(d, "lot-002.json", [item(2), item(3)])  # msg-2 vu deux fois
            r = assembler(Path(d), Path(d) / "c.csv")
            rep = valider_fichier(Path(d) / "c.csv")
        self.assertEqual((r["lignes"], r["doublons_de_preuve"], r["problemes"]), (3, 1, []))
        self.assertTrue(rep.valide, rep.erreurs)

    def test_lot_illisible_est_signale(self):
        with tempfile.TemporaryDirectory() as d:
            self.ecrire(d, "lot-001.json", "{pas du json")
            self.ecrire(d, "lot-002.json", {"pas": "une liste"})
            self.ecrire(d, "lot-003.json", [item(1), "texte"])
            r = assembler(Path(d), Path(d) / "c.csv")
        self.assertEqual(r["lignes"], 1)
        self.assertEqual(len(r["problemes"]), 3)

    def test_dossier_vide(self):
        with tempfile.TemporaryDirectory() as d:
            r = assembler(Path(d), Path(d) / "c.csv")
            self.assertFalse((Path(d) / "c.csv").exists())
        self.assertIn("aucun fichier", r["problemes"][0])


if __name__ == "__main__":
    unittest.main()
