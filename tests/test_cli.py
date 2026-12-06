"""Tests de la ligne de commande : codes de sortie des commandes qui ne lancent pas de rendu."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def wrap(*args):
    return subprocess.run([sys.executable, str(RACINE / "wrap"), *args], capture_output=True, text=True, encoding="utf-8", cwd=RACINE)


class Logos(unittest.TestCase):
    def test_wrap_logos_liste_sans_telecharger(self):
        r = wrap("logos", "exemples/petit.csv")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ont un logo", r.stdout)
        self.assertNotIn("téléchargés", r.stdout)


class Init(unittest.TestCase):
    def test_init_cree_les_dossiers_sans_ecraser(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(RACINE / "wrap"), "init"], capture_output=True, text=True, encoding="utf-8", cwd=d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((Path(d) / "donnees" / "candidatures.csv").is_file())
            (Path(d) / "donnees" / "candidatures.csv").write_text("a", encoding="utf-8")
            r2 = subprocess.run([sys.executable, str(RACINE / "wrap"), "init"], capture_output=True, text=True, encoding="utf-8", cwd=d)
            self.assertIn("non modifié", r2.stdout)
            self.assertEqual((Path(d) / "donnees" / "candidatures.csv").read_text(encoding="utf-8"), "a")


class Commandes(unittest.TestCase):
    def test_assembler_ecrit_puis_check_valide(self):
        with tempfile.TemporaryDirectory() as d:
            lot = [{"date": "2026-04-0%d" % i, "entreprise": "E%d" % i, "statut": "refus", "preuve": "m%d" % i} for i in range(1, 5)]
            (Path(d) / "lot-001.json").write_text(json.dumps(lot), encoding="utf-8")
            r = wrap("assembler", d, "--sortie", str(Path(d) / "c.csv"))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(wrap("check", str(Path(d) / "c.csv")).returncode, 0)

    def test_assembler_dossier_vide_echoue(self):
        with tempfile.TemporaryDirectory() as d:
            r = wrap("assembler", d, "--sortie", str(Path(d) / "c.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("PROBLÈME", r.stderr)

    def test_notion_sans_jeton_echoue_sans_reseau(self):
        carte = RACINE / "schema" / "notion.map.exemple.json"
        r = wrap("notion", "src1", "--map", str(carte), "--sortie", str(Path(tempfile.gettempdir()) / "n.csv"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("NOTION_TOKEN", r.stderr)

    def test_props_refuse_les_donnees_insuffisantes(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "c.csv"
            f.write_text("date,entreprise,statut\n2026-01-10,A,refus\n2026-01-11,B,refus\n", encoding="utf-8")
            r = wrap("props", str(f), "--sortie", str(Path(d) / "p.json"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("Données insuffisantes", r.stderr)


if __name__ == "__main__":
    unittest.main()
