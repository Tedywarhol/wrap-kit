"""Tests du calcul des statistiques (J1). Lancer : python -m unittest discover -s tests -v"""
import csv
import datetime as dt
import json
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from wrapkit.stats import calculer, fusionner_doublons  # noqa: E402
from wrapkit.valider import valider_fichier, valider_texte  # noqa: E402

AUJ = dt.date(2026, 12, 6)
ATTENDU = json.loads((RACINE / "exemples" / "attendu.json").read_text(encoding="utf-8"))


def stats_de(texte):
    rep = valider_texte("date,entreprise,statut,nb_candidatures,secteur\n" + texte, aujourdhui=AUJ)
    assert rep.valide, rep.erreurs
    return calculer(rep.lignes)


class Calcul(unittest.TestCase):
    def test_ponderation_par_nb_candidatures(self):
        s = stats_de("2026-03-01,A,refus,3,Tech\n2026-03-02,B,attente,,Tech\n")
        self.assertEqual((s["total"], s["lignes"], s["statuts"]["refus"], s["statuts"]["attente"]), (4, 2, 3, 1))

    def test_mois_continus_avec_zero(self):
        s = stats_de("2026-01-10,A,refus,,\n2026-04-02,B,refus,,\n")
        self.assertEqual([(m["mois"], m["n"]) for m in s["mois"]], [("2026-01", 1), ("2026-02", 0), ("2026-03", 0), ("2026-04", 1)])

    def test_jours_semaine_et_serie(self):
        s = stats_de("2026-03-02,A,refus,,\n2026-03-03,B,refus,,\n2026-03-04,C,refus,,\n2026-03-09,D,refus,,\n")  # lun, mar, mer, lun
        self.assertEqual((s["jour_semaine"]["lundi"], s["jour_semaine"]["mardi"], s["serie_max_jours"]), (2, 1, 3))

    def test_secteur_vide_compte_comme_non_renseigne(self):
        s = stats_de("2026-03-01,A,refus,,\n2026-03-02,B,refus,,Tech\n")
        self.assertEqual({x["secteur"] for x in s["classement_secteurs"]}, {"Non renseigné", "Tech"})

    def test_doublon_fusionne_mais_pas_les_entreprises_inconnues(self):
        s = stats_de("2026-03-01,Alpha,refus,,\n2026-03-01,alpha,refus,,\n")
        self.assertEqual((s["total"], s["doublons_fusionnes"]), (1, 1))
        s = stats_de("2026-03-01,À identifier,refus,,\n2026-03-01,À identifier,refus,,\n")
        self.assertEqual((s["total"], s["doublons_fusionnes"], s["sans_entreprise"], s["entreprises"]), (2, 0, 2, 0))

    def test_fusion_garde_le_plus_grand_nb(self):
        lignes, n = fusionner_doublons([{"entreprise": "A", "date": AUJ, "statut": "refus", "nb_candidatures": 1},
                                        {"entreprise": "A", "date": AUJ, "statut": "refus", "nb_candidatures": 3}])
        self.assertEqual((len(lignes), n, lignes[0]["nb_candidatures"]), (1, 1, 3))

    def test_classement_trie_par_poids_puis_nom(self):
        s = stats_de("2026-03-01,B,refus,2,\n2026-03-02,A,refus,2,\n2026-03-03,C,refus,5,\n")
        self.assertEqual([x["entreprise"] for x in s["classement_entreprises"]], ["C", "A", "B"])

    def test_aucune_ligne_ne_plante(self):
        s = calculer([])
        self.assertEqual((s["total"], s["mois"], s["premier_envoi"], s["serie_max_jours"]), (0, [], None, 0))


class JeuxFictifs(unittest.TestCase):
    def test_stats_egales_aux_valeurs_attendues(self):
        for nom in ("petit.csv", "sans-signature.csv"):
            with self.subTest(nom):
                s = calculer(valider_fichier(RACINE / "exemples" / nom, aujourdhui=AUJ).lignes)
                att = ATTENDU[nom]
                self.assertEqual((s["total"], s["statuts"], s["entreprises"]), (att["total_pondere"], att["statuts"], att["entreprises"]))
                self.assertEqual(sum(x["n"] for x in s["mois"]), s["total"])
                self.assertEqual(sum(s["jour_semaine"].values()), s["total"])

    def test_moyen_fusionne_ses_deux_doublons(self):
        s = calculer(valider_fichier(RACINE / "exemples" / "moyen.csv", aujourdhui=AUJ).lignes)
        premieres = list(csv.DictReader(open(RACINE / "exemples" / "moyen.csv", encoding="utf-8")))[:2]
        retire = sum(int(r["nb_candidatures"] or 1) for r in premieres)
        self.assertEqual((s["doublons_fusionnes"], s["total"]), (2, ATTENDU["moyen.csv"]["total_pondere"] - retire))

    def test_sans_signature_aucune_signee(self):
        s = calculer(valider_fichier(RACINE / "exemples" / "sans-signature.csv", aujourdhui=AUJ).lignes)
        self.assertEqual(s["statuts"]["signee"], 0)


if __name__ == "__main__":
    unittest.main()
