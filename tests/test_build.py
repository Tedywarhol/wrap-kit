"""Tests des fonctions pures de wrap build (J5) : mesures, contrôles, rapport, texte du post. Le rendu complet n'est pas testé ici."""
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from wrapkit.build import controles, ecrire_rapport, lire_mesures, texte_post  # noqa: E402


class Mesures(unittest.TestCase):
    def test_lecture_des_lignes_ffmpeg(self):
        m = lire_mesures(["Input Integrated:    -13.9 LUFS", "Input True Peak:      -1.2 dBTP"])
        self.assertEqual(m, {"lufs": -13.9, "crete_dbtp": -1.2})

    def test_lignes_absentes(self):
        self.assertEqual(lire_mesures([]), {"lufs": None, "crete_dbtp": None})

    def test_controles_passent_dans_la_plage(self):
        res = controles(80.0, {"lufs": -14.0, "crete_dbtp": -1.5}, 0.15)
        self.assertTrue(all(c[1] for c in res), res)

    def test_chaque_controle_peut_echouer(self):
        self.assertFalse(controles(130.0, {"lufs": -14.0, "crete_dbtp": -1.5}, 0.0)[0][1])
        self.assertFalse(controles(80.0, {"lufs": -20.0, "crete_dbtp": -1.5}, 0.0)[1][1])
        self.assertFalse(controles(80.0, {"lufs": -14.0, "crete_dbtp": -0.2}, 0.0)[2][1])
        self.assertFalse(controles(80.0, {"lufs": -14.0, "crete_dbtp": -1.5}, 0.9)[3][1])
        self.assertFalse(controles(80.0, {"lufs": None, "crete_dbtp": None}, 0.0)[1][1])


class Textes(unittest.TestCase):
    def test_post_sans_variable_restante(self):
        t = texte_post({"total": 570, "annee": 2026, "signature": {"titre": "1 signature."}}, 80.05)
        self.assertIn("570 candidatures en 2026", t)
        self.assertIn("80 secondes", t)
        self.assertNotIn("{", t)

    def test_rapport_ecrit_et_signale_l_echec(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "rapport.md"
            ecrire_rapport(f, {"total_pondere": 570, "lignes_valides": 523}, 2, [("a", True, "1"), ("b", False, "2")], ["Scene1V2"])
            texte = f.read_text(encoding="utf-8")
        self.assertIn("au moins un échec", texte)
        self.assertIn("- [ ] b : 2", texte)
        self.assertIn("Non vérifié", texte)




class Rendu(unittest.TestCase):
    def test_les_chemins_de_sortie_sont_absolus(self):
        """Le rendu tourne dans remotion/ : un chemin relatif écrirait les vidéos au mauvais endroit (défaut trouvé à l'essai)."""
        from unittest import mock
        from wrapkit import build
        vus = []
        faux = mock.Mock(returncode=0, stderr="", stdout="")
        with mock.patch.object(build.subprocess, "run", side_effect=lambda cmd, **kw: (vus.append((cmd, kw)), faux)[1]):
            build.rendre_scenes(Path("sortie") / "x" / "scenes", apercu=True)
        self.assertEqual(len(vus), 8)
        for cmd, kw in vus:
            self.assertTrue(Path(cmd[5]).is_absolute(), cmd[5])
            self.assertIn("--scale=0.5", cmd)
            self.assertEqual(Path(kw["cwd"]).name, "remotion")


if __name__ == "__main__":
    unittest.main()
