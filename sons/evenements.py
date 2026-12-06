"""Table des bruitages par scène (temps de scène issus du code des scènes) et banque Kenney CC0."""
import glob, os, subprocess
import numpy as np
from sons.synthese import *  # noqa: F401,F403
from sons.synthese import CUR, LENT, BATT, SR, norme, t_
from sons import synthese as S

NB_MOIS = 11  # remplacé au montage par le nombre de mois réel

KEN = os.path.join(S.RACINE, "sons", "kenney-interface")
_cache = {}


def kenney(nom, pas=1.0):
    """Son Kenney (CC0, Interface Sounds) décodé en mono 48 kHz ; pas > 1 = plus aigu et plus court (rééchantillonnage)."""
    if nom not in _cache:
        f = glob.glob(f"{KEN}/**/{nom}.ogg", recursive=True)[0]
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True)
        _cache[nom] = np.frombuffer(r.stdout, np.float32).copy()
    x = _cache[nom]
    if pas != 1.0:
        from scipy.signal import resample_poly
        x = resample_poly(x, 100, int(round(100 * pas)))
    return norme(x, 0.6)


def h(k, a):
    x = np.sin(k * 12.9898 + a * 78.233) * 43758.5453
    return float(x - np.floor(x))


EVENEMENTS = []


def evenements(lit, d0, n):
    """Pose les bruitages de la scène n, début d0 (s réelles dans le montage). Les temps sont ceux des constantes du code des scènes (secondes de scène)."""
    CUR[0] = LENT[n]
    def P(ts, son, g=1.0):
        lit.poser(d0 + t_(ts), son, g); EVENEMENTS.append((round(d0 + t_(ts), 3), n))
    POP = lambda i=0: kenney("pluck_001" if i % 2 == 0 else "pluck_002", 0.9 + 0.08 * (i % 5))
    TICS = sorted(os.path.basename(f)[:-4] for f in glob.glob(f"{KEN}/**/tick_*.ogg", recursive=True))
    TIC = lambda i=0: kenney(TICS[i % len(TICS)], 0.9 + 0.05 * (i % 4))
    GROS = lambda: kenney("maximize_005")
    if n == 1:
        for k in range(14): P(0.04 * k ** 1.25, TIC(k), 0.45)
        P(3 * BATT, tampon(), 0.9); P(3 * BATT, POP(0), 0.7); P(4 * BATT, POP(1), 0.8)
        P(6 * BATT, souffle(1.0, True, 0.7)); P(6 * BATT, GROS(), 0.7)
    elif n == 2:
        P(0.0, souffle(1.2, True, 0.25))
        for i in range(NB_MOIS): P(0.4 + (4.457 - 0.4) * ((i + 0.5) / NB_MOIS) ** (1 / 1.7), TIC(i), 0.6)
        P(4.457, souffle(0.9, True, 0.5)); P(4.457, kenney("maximize_003"), 0.5)
        for i in range(NB_MOIS): P(4.457 + 0.9 + i * 0.1, kenney("drop_00%d" % (1 + i % 4), 1.0 + 0.04 * i), 0.5)
        P(7.636, souffle(1.0, True, 0.7)); P(7.636, GROS(), 0.7)
    elif n == 3:
        for k, ts in enumerate([0.653, 1.598, 2.543, 3.488, 5.378]): P(ts + 0.25, kenney("drop_00%d" % (1 + k % 4), 0.85 + 0.08 * k), 0.85 if k < 4 else 1.0)
        P(7.267, souffle(0.9, True, 0.5)); P(7.267, kenney("maximize_003"), 0.5)
        for k in range(5): P(8.767 + 0.3 * k, kenney("confirmation_00%d" % (1 + k % 4), 1.1 + 0.05 * k), 0.45)
        P(10.455, souffle(1.0, True, 0.7)); P(10.455, GROS(), 0.7)
    elif n == 4:
        P(0.0, souffle(4.2, True, 0.22)); P(4.2, souffle(2.0, False, 0.3)); P(6.2, thud(0.25, 130), 0.6); P(6.2, kenney("drop_003"), 0.6)
        P(7.526, souffle(0.9, True, 0.5)); P(7.526, kenney("maximize_003"), 0.5); P(11.305, souffle(1.0, True, 0.7)); P(11.305, GROS(), 0.7)
    elif n == 5:
        for i in range(7): P(0.6 + i * 0.45 + 0.4, POP(i), 0.7 if i != 1 else 1.0)
        P(4.0, souffle(0.5, False, 0.35))
        V = 22 / (1.4 + 0.8)
        pos = lambda u: V * u if u < 1.4 else V * 1.4 + V * ((u - 1.4) - (u - 1.4) ** 2 / 3.2)
        for c in range(1, 23):
            lo, hi = 0.0, 3.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if pos(mid) < c: lo = mid
                else: hi = mid
            P(4.4 + hi, TIC(c), 0.3 + 0.45 * c / 22)
        P(7.4, thud(0.4, 100), 0.9); P(7.4, kenney("drop_002"), 0.8); P(9.0, souffle(1.0, True, 0.7)); P(9.0, GROS(), 0.7)
    elif n == 6:
        import json
        pr = json.load(open(os.path.join(os.path.dirname(__file__), "..", "remotion", "wrap.props.json"), encoding="utf-8"))
        st = pr["statuts"]
        debuts = [0]
        for cle in ("sansReponse", "refus", "attente", "opportunites"):
            debuts.append(debuts[-1] + st[cle])
        for k in range(pr["total"]):
            if k % 7: continue
            i = k - debuts[max(j for j in range(5) if k >= debuts[j])]
            P(0.1 + (i // 8) * 0.055 + h(k, 3) * 0.15 + 0.7, TIC(k), 0.16)
        P(3.2, POP(0), 0.5); P(3.9, souffle(1.2, True, 0.5)); P(3.9, kenney("maximize_003"), 0.4)
        for s in range(5): P(5.8 + 0.4 * s + 0.1, POP(s), 0.6)
        P(8.1, souffle(0.9, False, 0.55))
        for s in range(4): P(8.1 + 0.5 + s * 0.15 + 0.3, kenney("drop_00%d" % (1 + s), 1.0), 0.6)
        for s in range(4): P(8.1 + 1.9 + 0.4 * s, kenney("confirmation_00%d" % (1 + s), 1.2), 0.4)
        P(11.1, souffle(1.0, True, 0.7)); P(11.1, GROS(), 0.7)
    elif n == 7:
        P(0.3 + 0.2, thud(0.5, 85), 1.0); P(0.5, confettis(1.8), 0.5); P(0.9, confettis(1.5), 0.35)
        P(3.7, souffle(0.6, False, 0.5)); P(4.2, souffle(0.8, True, 0.35)); P(5.1, kenney("open_001"), 0.8); P(5.5, papier(0.8), 0.7)
        P(6.6, souffle(0.6, False, 0.35)); P(7.3, griffonnage(1.1), 0.9); P(7.3, kenney("scratch_001"), 0.3); P(8.5 + 0.3, tampon(), 1.0); P(8.5 + 0.3, kenney("drop_004"), 0.7)
        P(9.6, souffle(1.0, True, 0.7)); P(9.6, GROS(), 0.7)
    elif n == 8:
        P(0.3, POP(0), 0.8)
        for i in range(8): P(1.1 + i * 0.14, TIC(i), 0.45)
        for i in range(4): P(2.4 + i * 0.3 + 0.15, POP(i + 1), 0.7)
        P(3.4, montee(0.9), 0.5); P(3.4, kenney("glass_003"), 0.3); P(4.8, souffle(0.6, True, 0.3)); P(5.6 + 0.15, POP(1), 0.6); P(5.9 + 0.15, POP(2), 0.6)
        P(6.6 + 0.15, kenney("confirmation_001"), 0.9); P(7.2 + 0.15, kenney("confirmation_002"), 0.9)


