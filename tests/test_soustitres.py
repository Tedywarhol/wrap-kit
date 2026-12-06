"""Tests des sous-titres (J7) : découpage, minutage proportionnel, fichier ASS, incrustation réelle sur une vidéo de 2 s."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from sons.soustitres import ass, evenements, groupes, incruster  # noqa: E402


class Decoupage(unittest.TestCase):
    def test_groupes_de_un_a_quatre_mots(self):
        for t in ("Oui, j'ai compté.", "Là, c'est les secteurs où j'ai postulé. La tech arrive en tête, avec soixante-trois candidatures."):
            g = groupes(t)
            self.assertTrue(all(1 <= len(x.split()) <= 4 for x in g), g)
            self.assertEqual(" ".join(g), t)

    def test_coupe_aux_ponctuations_fortes(self):
        self.assertEqual(groupes("Un. Deux trois."), ["Un.", "Deux trois."])

    def test_minutage_proportionnel_continu_et_borne_a_la_prise(self):
        ev = evenements(["Un deux trois quatre cinq six."], [6.0], [10.0])
        self.assertAlmostEqual(ev[0][0], 10.0)
        self.assertAlmostEqual(ev[-1][1], 16.0, places=1)
        for (a, b, _), (c, d, _) in zip(ev, ev[1:]):
            self.assertAlmostEqual(b, c, places=1)
            self.assertLess(a, b)

    def test_fichier_ass(self):
        a = ass([(0.0, 1.5, "Bonjour"), (1.5, 3.0, "à tous")], 1080, 1920)
        self.assertIn("PlayResX: 1080", a)
        self.assertIn("Dialogue: 0,0:00:00.00,0:00:01.50,Defaut,,0,0,0,,Bonjour", a)


class Incrustation(unittest.TestCase):
    def test_incrustation_sur_une_vraie_video(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, "a.mp4"), os.path.join(d, "b.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=blue:s=270x480:d=2:r=30", "-f", "lavfi", "-i", "sine=d=2", "-shortest",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", src], check=True)
            incruster(src, [(0.2, 1.8, "Test de sous-titre")], 270, 480, str(RACINE / "remotion" / "public" / "wrap" / "Unbounded-variable.ttf"), out, os.path.join(d, "t"))
            self.assertTrue(os.path.getsize(out) > 1000)
            # les sous-titres doivent changer l'image : une trame au milieu n'est plus un aplat bleu
            png = os.path.join(d, "f.png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", out, "-frames:v", "1", png], check=True)
            sig = subprocess.run(["ffmpeg", "-v", "error", "-i", png, "-vf", "signalstats,metadata=print", "-f", "null", "-"], capture_output=True, text=True).stderr
            self.assertTrue(os.path.getsize(png) > 1500, "image trop simple : sous-titres absents ? " + sig[:80])


if __name__ == "__main__":
    unittest.main()
