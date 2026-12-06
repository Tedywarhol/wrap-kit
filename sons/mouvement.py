"""Détection du mouvement visible : recale les bruitages sur l'image réelle."""
import subprocess

import numpy as np
from sons.synthese import SR, run


def energie(video, fps=60, W=108, H=192):
    """Énergie de mouvement par image (écart moyen entre images successives, miniature en gris)."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={fps},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    prev = None; e = []
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H: break
        f = np.frombuffer(b, np.uint8).astype(np.float32)
        if prev is not None: e.append(float(np.mean(np.abs(f - prev))))
        prev = f
    e = np.array(e); return (np.arange(len(e)) + 1) / fps, e


def aligneur(t, e):
    """Si aucun mouvement visible autour de l'événement, le recale sur le premier mouvement visible qui suit (jusqu'à 0,6 s), 30 ms avant."""
    stats = {"recales": 0, "gardes": 0, "sans_mouvement": 0}

    def moy(a, b):
        m = (t >= a) & (t <= b); return float(e[m].mean()) if m.any() else 0.0

    def f(te):
        if moy(te - 0.05, te + 0.25) >= 0.15:
            stats["gardes"] += 1; return te
        m = (t >= te) & (t <= te + 0.6) & (e > 0.3)
        if m.any():
            stats["recales"] += 1; return float(t[m][0]) - 0.03
        stats["sans_mouvement"] += 1; return te
    f.stats = stats
    return f


