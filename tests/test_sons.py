"""Test de fumée des sons : chaque scène pose ses bruitages sans erreur, le fond a la bonne durée (J4). Aucun fichier vidéo nécessaire."""
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
from sons import evenements as EV  # noqa: E402
from sons import mouvement  # noqa: E402,F401
from sons.synthese import LENT, SR, Lit, fond  # noqa: E402


class Sons(unittest.TestCase):
    def test_lenteur_lue_dans_anim_ts(self):
        self.assertEqual(sorted(LENT), [1, 2, 3, 4, 5, 6, 7, 8])
        self.assertTrue(all(v > 0 for v in LENT.values()))

    def test_chaque_scene_pose_des_bruitages(self):
        for n in range(1, 9):
            with self.subTest(scene=n):
                lit = Lit(15.0)
                avant = len(EV.EVENEMENTS)
                EV.evenements(lit, 0.0, n)
                self.assertGreater(len(lit.liste), 0)
                self.assertGreater(len(EV.EVENEMENTS), avant)

    def test_fond_a_la_duree_demandee_et_reste_dans_les_bornes(self):
        x = fond(5.0)
        self.assertGreaterEqual(len(x), 5 * SR)
        self.assertLessEqual(float(abs(x).max()), 1.0)
        self.assertEqual(float(abs(x[int(5.0 * SR):]).max()) if len(x) > 5 * SR else 0.0, 0.0)


if __name__ == "__main__":
    unittest.main()
