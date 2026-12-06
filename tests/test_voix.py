"""Tests de la voix IA facultative (J7) : nombres en lettres, textes, requête Gemini simulée. Aucun appel réseau, aucune clé réelle."""
import base64
import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from wrapkit.props import construire  # noqa: E402
from wrapkit.stats import calculer  # noqa: E402
from wrapkit.valider import valider_fichier  # noqa: E402
from wrapkit.voix import annonce_cout, en_lettres, generer, synthetiser, textes  # noqa: E402

AUJ = dt.date(2026, 12, 6)


def props_de(nom):
    return construire(calculer(valider_fichier(RACINE / "exemples" / nom, aujourdhui=AUJ).lignes))


class Nombres(unittest.TestCase):
    def test_cas_du_francais(self):
        attendu = {0: "zéro", 21: "vingt-et-un", 71: "soixante-et-onze", 77: "soixante-dix-sept", 80: "quatre-vingts", 81: "quatre-vingt-un", 99: "quatre-vingt-dix-neuf",
                   100: "cent", 200: "deux cents", 201: "deux cent un", 570: "cinq cent soixante-dix", 1000: "mille", 2026: "deux mille vingt-six",
                   80000: "quatre-vingt mille", 90000: "quatre-vingt-dix mille"}
        for n, t in attendu.items():
            with self.subTest(n):
                self.assertEqual(en_lettres(n), t)

    def test_hors_plage(self):
        with self.assertRaises(ValueError):
            en_lettres(100000)


class Textes(unittest.TestCase):
    def test_huit_textes_sans_variable_ni_chiffre(self):
        for nom in ("petit.csv", "moyen.csv", "sans-signature.csv"):
            with self.subTest(nom):
                liste, style = textes(props_de(nom))
                self.assertEqual(len(liste), 8)
                for t in liste:
                    self.assertNotIn("{", t)
                    self.assertFalse(any(c.isdigit() for c in t), t)  # les nombres sont en lettres : une voix lit mal « 570 »
                self.assertTrue(style)

    def test_la_scene_finale_suit_les_donnees(self):
        self.assertIn("signature", textes(props_de("petit.csv"))[0][6])
        self.assertIn("opportunité", textes(props_de("sans-signature.csv"))[0][6])

    def test_annonce_du_cout_donne_le_volume(self):
        self.assertIn("caractères en 2 textes", annonce_cout(["abc", "de"]))


class Faux:
    def __init__(self):
        self.appels = []

    def __call__(self, url, entetes, corps):
        self.appels.append((url, entetes, corps))
        return {"steps": [{"content": [{"type": "audio", "data": base64.b64encode(b"RIFFfake").decode()}]}]}


class Gemini(unittest.TestCase):
    def test_requete_conforme_au_pipeline_eprouve(self):
        faux = Faux()
        audio = synthetiser("Bonjour", "vif", "cle-x", http=faux)
        url, entetes, corps = faux.appels[0]
        self.assertEqual(audio, b"RIFFfake")
        self.assertTrue(url.endswith("/v1beta/interactions"))
        self.assertEqual(entetes["x-goog-api-key"], "cle-x")
        self.assertEqual(corps["response_format"], {"type": "audio"})
        self.assertEqual(corps["generation_config"]["speech_config"], [{"voice": "Zephyr"}])
        self.assertEqual(corps["input"][0]["content"][0]["annotations"][0]["style"], "vif")

    def test_generer_ecrit_huit_prises_et_ne_fuit_pas_la_cle(self):
        faux = Faux()
        with tempfile.TemporaryDirectory() as d:
            fichiers = generer(props_de("petit.csv"), Path(d), {"GEMINI_API_KEY": "cle-secrete"}, http=faux)
            contenu = "".join(p.read_text(encoding="utf-8") for p in Path(d).glob("*.txt"))
        self.assertEqual(len(fichiers), 8)
        self.assertEqual(len(faux.appels), 8)
        self.assertNotIn("cle-secrete", contenu)

    def test_cle_absente_refuse(self):
        with self.assertRaises(ValueError) as c, tempfile.TemporaryDirectory() as d:
            generer(props_de("petit.csv"), Path(d), {}, http=Faux())
        self.assertIn("GEMINI_API_KEY", str(c.exception))

    def test_reponse_sans_audio_leve_une_erreur_claire(self):
        with self.assertRaises(RuntimeError):
            synthetiser("x", "y", "k", http=lambda *a: {"steps": []})

    def test_build_refuse_sans_accord_sur_le_cout(self):
        from wrapkit.build import construire_tout
        with self.assertRaises(ValueError) as c:
            construire_tout(RACINE / "exemples" / "petit.csv", Path(tempfile.gettempdir()) / "wk-voix", voix=True, cout_accepte=False)
        self.assertIn("--accepte-le-cout", str(c.exception))


if __name__ == "__main__":
    unittest.main()
