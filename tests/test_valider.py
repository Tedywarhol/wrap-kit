"""Tests du contrat de données (J0). Lancer : python -m unittest discover -s tests -v"""
import datetime as dt
import json
import subprocess
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from wrapkit.valider import valider_fichier, valider_texte  # noqa: E402

AUJOURDHUI = dt.date(2026, 12, 6)
ATTENDU = json.loads((RACINE / "exemples" / "attendu.json").read_text(encoding="utf-8"))
ENTETE = "date,entreprise,statut\n"


class JeuxFictifs(unittest.TestCase):
    def test_trois_jeux_valides_aux_valeurs_attendues(self):
        for nom, att in ATTENDU.items():
            with self.subTest(nom):
                rep = valider_fichier(RACINE / "exemples" / nom, aujourdhui=AUJOURDHUI)
                r = rep.resume()
                self.assertTrue(rep.valide, rep.erreurs)
                self.assertEqual(r["lignes_lues"], att["lignes"])
                self.assertEqual(r["total_pondere"], att["total_pondere"])
                self.assertEqual(r["statuts"], att["statuts"])
                self.assertEqual(r["entreprises"], att["entreprises"])
                self.assertEqual((r["premiere_date"], r["derniere_date"]), (att["premiere_date"], att["derniere_date"]))

    def test_doublons_signales_en_avertissement(self):
        rep = valider_fichier(RACINE / "exemples" / "moyen.csv", aujourdhui=AUJOURDHUI)
        self.assertEqual(sum(1 for _, c, _ in rep.avertissements if c == "doublon"), ATTENDU["moyen.csv"]["doublons"])

    def test_sans_signature_n_a_aucune_signee(self):
        rep = valider_fichier(RACINE / "exemples" / "sans-signature.csv", aujourdhui=AUJOURDHUI)
        self.assertEqual(rep.resume()["statuts"]["signee"], 0)


class FichiersCasses(unittest.TestCase):
    CAS = {"colonne-manquante.csv": "colonne_manquante", "date-illisible.csv": "date_illisible", "statut-inconnu.csv": "statut_inconnu",
           "nb-invalide.csv": "nb_invalide", "encodage-latin1.csv": "encodage", "vide.csv": "fichier_vide"}

    def test_chaque_fichier_casse_donne_son_code(self):
        for nom, code in self.CAS.items():
            with self.subTest(nom):
                rep = valider_fichier(RACINE / "tests" / "invalides" / nom, aujourdhui=AUJOURDHUI)
                self.assertFalse(rep.valide)
                self.assertIn(code, {c for _, c, _ in rep.erreurs})

    def test_reponse_avant_envoi_est_un_avertissement_pas_une_erreur(self):
        rep = valider_fichier(RACINE / "tests" / "reponse-avant.csv", aujourdhui=AUJOURDHUI)
        self.assertTrue(rep.valide)
        self.assertIn("date_reponse_avant", {c for _, c, _ in rep.avertissements})
        self.assertIsNone(rep.lignes[0]["date_reponse"])

    def test_statut_inconnu_propose_une_correction(self):
        rep = valider_texte(ENTETE + "2026-03-01,Alpha,refuss\n", aujourdhui=AUJOURDHUI)
        self.assertIn("vouliez-vous dire", rep.erreurs[0][2])


class Souplesse(unittest.TestCase):
    def test_excel_fr_point_virgule_alias_et_synonymes(self):
        rep = valider_fichier(RACINE / "tests" / "valide-excel-fr.csv", aujourdhui=AUJOURDHUI)
        self.assertTrue(rep.valide, rep.erreurs)
        self.assertEqual(rep.resume()["statuts"], {"sans_reponse": 1, "attente": 1, "refus": 1, "entretien": 0, "proposition": 0, "signee": 0})

    def test_date_future_refusee(self):
        rep = valider_texte(ENTETE + "2027-01-01,Alpha,refus\n", aujourdhui=AUJOURDHUI)
        self.assertIn("date_hors_plage", {c for _, c, _ in rep.erreurs})

    def test_date_impossible_refusee(self):
        rep = valider_texte(ENTETE + "2026-02-30,Alpha,refus\n", aujourdhui=AUJOURDHUI)
        self.assertIn("date_illisible", {c for _, c, _ in rep.erreurs})

    def test_nb_vide_vaut_un_et_lignes_vides_ignorees(self):
        rep = valider_texte(ENTETE + "2026-03-01,Alpha,refus\n\n,,\n", aujourdhui=AUJOURDHUI)
        self.assertEqual((rep.lues, rep.resume()["total_pondere"]), (1, 1))


class Commande(unittest.TestCase):
    def lancer(self, *args):
        return subprocess.run([sys.executable, str(RACINE / "wrap"), *args], capture_output=True, text=True, encoding="utf-8", cwd=RACINE)

    def test_codes_de_sortie(self):
        self.assertEqual(self.lancer("check", "exemples/petit.csv").returncode, 0)
        self.assertEqual(self.lancer("check", "tests/invalides/date-illisible.csv").returncode, 1)
        self.assertEqual(self.lancer("check", "n-existe-pas.csv").returncode, 2)

    def test_sortie_json(self):
        r = self.lancer("check", "exemples/petit.csv", "--json")
        self.assertEqual(json.loads(r.stdout)["resume"]["total_pondere"], ATTENDU["petit.csv"]["total_pondere"])


if __name__ == "__main__":
    unittest.main()
