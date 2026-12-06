"""Tests de l'extracteur Notion avec un faux serveur (aucun appel réseau, aucun jeton réel)."""
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from extract.notion import extraire, lignes, pages, valeur  # noqa: E402
from wrapkit.valider import valider_fichier  # noqa: E402

CARTE = {"date": "Date", "entreprise": "Société", "statut": "État", "secteur": "Secteur"}


def page(i, statut="Refusée"):
    return {"id": "p%d" % i, "properties": {
        "Date": {"type": "date", "date": {"start": "2026-03-%02dT09:00:00.000+01:00" % (i + 1)}},
        "Société": {"type": "title", "title": [{"plain_text": "Alpha "}, {"plain_text": "Labs %d" % i}]},
        "État": {"type": "status", "status": {"name": statut}},
        "Secteur": {"type": "select", "select": None}}}


class Faux:
    """Deux pages de résultats ; garde les requêtes reçues."""
    def __init__(self):
        self.requetes = []

    def __call__(self, url, entetes, corps):
        self.requetes.append((url, entetes, corps))
        if "start_cursor" not in corps:
            return {"results": [page(1), page(2)], "has_more": True, "next_cursor": "c2"}
        return {"results": [page(3, "En attente")], "has_more": False, "next_cursor": None}


class Notion(unittest.TestCase):
    def test_pagination_suit_le_curseur(self):
        faux = Faux()
        res = pages("src1", "secret_x", http=faux)
        self.assertEqual(len(res), 3)
        self.assertEqual(faux.requetes[1][2]["start_cursor"], "c2")
        self.assertTrue(faux.requetes[0][0].endswith("/v1/data_sources/src1/query"))
        self.assertEqual(faux.requetes[0][1]["Authorization"], "Bearer secret_x")
        self.assertIn("Notion-Version", faux.requetes[0][1])

    def test_valeurs_par_type(self):
        self.assertEqual(valeur({"type": "number", "number": 3.0}), "3")
        self.assertEqual(valeur({"type": "multi_select", "multi_select": [{"name": "a"}, {"name": "b"}]}), "a, b")
        self.assertEqual(valeur({"type": "date", "date": None}), "")
        self.assertEqual(valeur(None), "")

    def test_csv_produit_est_valide(self):
        with tempfile.TemporaryDirectory() as d:
            sortie = Path(d) / "c.csv"
            n = extraire("src1", CARTE, sortie, env={"NOTION_TOKEN": "secret_x"}, http=Faux())
            rep = valider_fichier(sortie)
        self.assertEqual(n, 3)
        self.assertTrue(rep.valide, rep.erreurs)
        self.assertEqual(rep.resume()["statuts"]["refus"], 2)
        self.assertEqual(rep.resume()["statuts"]["attente"], 1)
        self.assertEqual(rep.lignes[0]["entreprise"], "Alpha Labs 1")
        self.assertTrue(rep.lignes[0]["preuve"].startswith("notion:"))

    def test_jeton_absent_refuse(self):
        with self.assertRaises(ValueError) as c:
            extraire("src1", CARTE, Path("x.csv"), env={}, http=Faux())
        self.assertIn("NOTION_TOKEN", str(c.exception))

    def test_propriete_inconnue_liste_les_proprietes(self):
        with self.assertRaises(KeyError) as c:
            lignes([page(1)], {"date": "Date", "entreprise": "Nom faux", "statut": "État"})
        self.assertIn("Société", str(c.exception))

    def test_le_jeton_n_apparait_dans_aucune_sortie(self):
        with tempfile.TemporaryDirectory() as d:
            sortie = Path(d) / "c.csv"
            extraire("src1", CARTE, sortie, env={"NOTION_TOKEN": "secret_x"}, http=Faux())
            self.assertNotIn("secret_x", sortie.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
