"""Tests de la génération de wrap.props.json (J2)."""
import datetime as dt
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from wrapkit.props import _signature, construire, profil  # noqa: E402
from wrapkit.stats import calculer  # noqa: E402
from wrapkit.valider import valider_fichier, valider_texte  # noqa: E402

AUJ = dt.date(2026, 12, 6)


def props_de(nom):
    return construire(calculer(valider_fichier(RACINE / "exemples" / nom, aujourdhui=AUJ).lignes))


class Props(unittest.TestCase):
    def test_jeux_fictifs_donnent_des_props_completes(self):
        for nom in ("petit.csv", "moyen.csv", "sans-signature.csv"):
            with self.subTest(nom):
                p = props_de(nom)
                self.assertEqual(len(p["secteurs"]), 5)
                self.assertGreaterEqual(len(p["mois"]), 3)
                self.assertEqual(len(p["jours"]), 7)
                self.assertEqual(sum(p["statuts"].values()), p["total"])
                self.assertIn(str(p["annee"]), p["textes"]["mois_titre"])
                self.assertNotIn("{", "".join(p["textes"].values()))

    def test_titre_depend_des_donnees(self):
        plat = valider_texte("date,entreprise,statut,secteur\n" + "".join("2026-%02d-10,E%d,refus,S%d\n" % (m, i, i % 5) for i, m in enumerate(range(1, 11))), aujourdhui=AUJ)
        self.assertIn("mois par mois", construire(calculer(plat.lignes))["textes"]["mois_titre"])
        pic = valider_texte("date,entreprise,statut,secteur\n" + "".join("2026-%02d-10,E%d,refus,S%d\n" % (m, i, i % 5) for i, m in enumerate([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4])), aujourdhui=AUJ)
        self.assertIn("explosé", construire(calculer(pic.lignes))["textes"]["mois_titre"])

    def test_moins_de_trois_mois_bascule_sur_les_semaines(self):
        sect = "".join("2026-03-%02d,E%d,refus,S%d\n" % (j, j, j % 5) for j in range(1, 29))
        p = construire(calculer(valider_texte("date,entreprise,statut,secteur\n" + sect, aujourdhui=AUJ).lignes))
        self.assertGreaterEqual(len(p["mois"]), 3)
        self.assertLessEqual(len(p["mois"]), 12)
        self.assertTrue(p["mois"][0]["long"].startswith("Semaine"))
        self.assertIn("semaine par semaine", p["textes"]["mois_titre"] + p["textes"]["mois_sous_titre"].replace("la semaine la plus chargée", "semaine par semaine"))
        self.assertEqual(sum(m["n"] for m in p["mois"]), 28)

    def test_donnees_insuffisantes_levent_une_erreur_claire(self):
        peu = valider_texte("date,entreprise,statut,secteur\n2026-01-10,A,refus,S1\n2026-01-11,B,refus,S2\n", aujourdhui=AUJ)
        with self.assertRaises(ValueError) as c:
            construire(calculer(peu.lignes))
        self.assertIn("moins de 3 semaines", str(c.exception))
        sans_secteur = valider_texte("date,entreprise,statut\n2026-01-10,A,refus\n2026-02-10,B,refus\n2026-03-10,C,refus\n", aujourdhui=AUJ)
        with self.assertRaises(ValueError) as c:
            construire(calculer(sans_secteur.lignes))
        self.assertIn("ni 5 secteurs", str(c.exception))

    def test_opportunites_regroupent_entretien_et_proposition(self):
        p = props_de("sans-signature.csv")
        s = calculer(valider_fichier(RACINE / "exemples" / "sans-signature.csv", aujourdhui=AUJ).lignes)["statuts"]
        self.assertEqual(p["statuts"]["opportunites"], s["entretien"] + s["proposition"])


class Categories(unittest.TestCase):
    def props(self, lignes_csv):
        return construire(calculer(valider_texte(lignes_csv, aujourdhui=AUJ).lignes))

    def test_repli_sur_les_types_de_contrat(self):
        nl = chr(10)
        contrats = ["CDI", "CDD", "Stage", "Alternance", "Freelance", "CDI", "CDD", "CDI"]
        csv = "date,entreprise,statut,type_contrat" + nl + "".join("2026-%02d-10,E%d,refus,%s%s" % (1 + i % 4, i, c, nl) for i, c in enumerate(contrats))
        p = self.props(csv)
        self.assertEqual(p["categorie"], "contrats")
        self.assertEqual(p["secteurs"][0]["nom"], "CDI")
        self.assertIn("types de contrat", p["textes"]["secteurs_titre"])

    def test_repli_sur_les_mois_quand_ni_secteur_ni_contrat(self):
        nl = chr(10)
        csv = "date,entreprise,statut" + nl + "".join("2026-%02d-10,E%d,refus%s" % (1 + i % 6, i, nl) for i in range(12))
        p = self.props(csv)
        self.assertEqual(p["categorie"], "mois")
        self.assertEqual(len(p["secteurs"]), 5)
        self.assertIn("mois", p["textes"]["secteurs_titre"])

    def test_les_secteurs_restent_prioritaires(self):
        self.assertEqual(props_de("moyen.csv")["categorie"], "secteurs")


class Sources(unittest.TestCase):
    def test_sources_par_defaut_aucune_et_inconnue_refusee(self):
        st = calculer(valider_fichier(RACINE / "exemples" / "petit.csv", aujourdhui=AUJ).lignes)
        self.assertEqual(construire(st)["sources"], [])
        self.assertEqual([x["fichier"] for x in construire(st, sources=["gmail", "notion"])["sources"]], ["gmail", "notion"])
        with self.assertRaises(ValueError):
            construire(st, sources=["linkedin"])


class Signature(unittest.TestCase):
    def test_trois_cas(self):
        base = {"sans_reponse": 0, "attente": 0, "refus": 0, "entretien": 0, "proposition": 0, "signee": 0}
        self.assertEqual(_signature({**base, "signee": 1})["titre"], "1 signature.")
        self.assertEqual(_signature({**base, "signee": 2})["titre"], "2 signatures.")
        o = _signature({**base, "entretien": 3, "proposition": 1})
        self.assertEqual((o["mode"], o["gros"], o["tampon"]), ("opportunites", "4", "À SUIVRE"))
        self.assertEqual(_signature(base)["mode"], "aucune")

    def test_sans_signature_donne_les_opportunites(self):
        self.assertEqual(props_de("sans-signature.csv")["signature"]["mode"], "opportunites")
        self.assertEqual(props_de("petit.csv")["signature"]["mode"], "signee")


class Profils(unittest.TestCase):
    def stats(self, total, **st):
        base = {"sans_reponse": 0, "attente": 0, "refus": 0, "entretien": 0, "proposition": 0, "signee": 0}
        base.update(st)
        return {"total": total, "statuts": base}

    def test_ordre_et_conditions(self):
        self.assertEqual(profil(self.stats(570, sans_reponse=300))["nom"][1], "PERSÉVÉRANT")
        self.assertEqual(profil(self.stats(60, refus=20, entretien=5, sans_reponse=35))["nom"][1], "SNIPER")
        self.assertEqual(profil(self.stats(150, sans_reponse=120, attente=20, refus=10))["nom"][1], "PATIENT")
        self.assertEqual(profil(self.stats(150, sans_reponse=50, refus=60, entretien=40))["nom"][1], "ÉCLAIREUR")

    def test_la_regle_affiche_le_seuil(self):
        self.assertIn("300 candidatures ou plus", profil(self.stats(400, sans_reponse=100))["regle"])


if __name__ == "__main__":
    unittest.main()
