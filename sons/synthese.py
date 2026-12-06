"""Synthèse des bruitages (numpy, scipy) : aucun son téléchargé, aucune licence à suivre. Jalon J4."""
import glob, json, os, re, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
SLOW = 1.25
BATT = 60 / 127
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(7)


def run(a):
    return subprocess.run(a, capture_output=True, text=True)


def duree(f):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", f]).stdout.strip().strip(",")
    return float(r)


def charger_lenteur():
    """Lenteur par scène, lue dans remotion/src/wrap/anim.ts pour ne jamais diverger des animations."""
    with open(os.path.join(RACINE, "remotion", "src", "wrap", "anim.ts"), encoding="utf-8") as f:
        src = f.read()
    m = re.search(r"LENT[^=]*=\s*\{([^}]*)\}", src)
    return {int(k): float(v) for k, v in re.findall(r"(\d+)\s*:\s*([\d.]+)", m.group(1))}


LENT = charger_lenteur()
CUR = [SLOW]


def t_(x):  # secondes réelles depuis des secondes de scène (lenteur de la scène en cours)
    return x * CUR[0]


def bande(x, lo, hi):
    sos = butter(2, [lo, hi], btype="band", fs=SR, output="sos")
    return sosfilt(sos, x)


def env_exp(n, k):
    return np.exp(-np.arange(n) / SR * k)


def norme(x, crete=0.5):
    m = np.max(np.abs(x)) or 1.0
    return x / m * crete


def pop(f0=520.0, d=0.14):
    n = int(SR * d); t = np.arange(n) / SR
    return norme(np.sin(2 * np.pi * (f0 * 0.6 + f0 * 0.9 * np.exp(-t * 45)) * t) * env_exp(n, 32))


def tic(f=1800.0):
    n = int(SR * 0.04); t = np.arange(n) / SR
    clic = rng.standard_normal(n) * env_exp(n, 500)
    return norme(0.5 * clic + np.sin(2 * np.pi * f * t) * env_exp(n, 140))


def thud(d=0.35, f=95.0):
    n = int(SR * d); t = np.arange(n) / SR
    corps = np.sin(2 * np.pi * (f * 0.5 + f * np.exp(-t * 18)) * t) * env_exp(n, 12)
    bruit = bande(rng.standard_normal(n), 200, 1800) * env_exp(n, 60) * 0.5
    return norme(corps + bruit)


def tampon():
    x = thud(0.4, 110)
    c = np.zeros_like(x); k = tic(900.0); c[: len(k)] = k * 0.8
    return norme(x + c)


def souffle(d, montant=True, force=0.5):
    n = int(SR * d); t = np.arange(n) / SR
    b = rng.standard_normal(n)
    bloc = 2048; sortie = np.zeros(n)
    for i in range(0, n, bloc):
        u = i / n
        centre = 250 * (14 ** (u if montant else 1 - u))
        seg = b[i:i + bloc]
        sortie[i:i + bloc] = bande(seg, max(80, centre * 0.6), min(SR / 2 - 100, centre * 1.6))[: len(seg)]
    u = np.arange(n) / n
    env = (np.sin(np.pi * np.minimum(1, u / 0.85) * 0.5) ** 2) * (1 - u ** 6) if montant else (1 - u) ** 1.5 * np.minimum(1, u * 25)
    return norme(sortie * env) * force / 0.5


def griffonnage(d):
    n = int(SR * d); t = np.arange(n) / SR
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * (9 + 3 * np.sin(2 * np.pi * 1.3 * t)) * t)
    x = bande(rng.standard_normal(n), 2200, 7000) * mod
    return norme(x * np.minimum(1, t * 20) * np.minimum(1, (d - t) * 10), 0.3)


def papier(d=0.6):
    n = int(SR * d); t = np.arange(n) / SR
    x = bande(rng.standard_normal(n), 1500, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t))
    return norme(x * np.minimum(1, t * 15) * np.minimum(1, (d - t) * 8), 0.35)


def carillon(freqs, d=0.7):
    n = int(SR * d); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * env_exp(n, 6 + i * 2) for i, f in enumerate(freqs))
    return norme(x * np.minimum(1, t * 200))


def montee(d=0.5, f1=420.0, f2=1100.0):
    n = int(SR * d); t = np.arange(n) / SR
    f = f1 + (f2 - f1) * (t / d)
    return norme(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 40) * np.minimum(1, (d - t) * 20), 0.3)


def confettis(d=1.5):
    n = int(SR * d); x = np.zeros(n)
    for _ in range(40):
        i = int(rng.random() * (n - 800)); k = tic(2500 + rng.random() * 2500)[:800]
        x[i:i + len(k)] += k * (0.3 + 0.5 * rng.random())
    return norme(x, 0.35)


class Lit:
    def __init__(self, longueur_s):
        self.n = int((longueur_s + 3) * SR)
        self.liste = []

    def poser(self, t_s, son, gain=1.0):
        self.liste.append((t_s, son, gain))

    def rendre(self, ajuste=lambda t: t):
        x = np.zeros(self.n)
        for t_s, son, gain in self.liste:
            i = int(ajuste(t_s) * SR)
            if i < 0 or i >= self.n: continue
            fin = min(self.n, i + len(son)); x[i:fin] += son[: fin - i] * gain
        return x



def fond(total):
    """Lit d'ambiance synthétisé : nappe douce (accords la, fa, do, sol, 5 s chacun) et basse pulsée discrète ; aucune licence."""
    n = int((total + 1) * SR); t = np.arange(n) / SR; x = np.zeros(n)
    accords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    for k in range(int(total / 5) + 2):
        a, b = int(k * 5 * SR), min(n, int((k * 5 + 6.5) * SR))
        if a >= n: break
        tt = np.arange(b - a) / SR; env = np.minimum(1, tt / 1.5) * np.minimum(1, (6.5 - tt) / 1.5)
        for f in accords[k % 4]: x[a:b] += env * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt + 1.0)) / 6
    pas = 60 / 100.0  # 100 battements par minute
    for k in range(int(total / pas)):
        i = int(k * pas * SR); d = int(0.25 * SR)
        if i + d < n: x[i:i + d] += 0.5 * np.sin(2 * np.pi * 55 * np.arange(d) / SR) * np.exp(-np.arange(d) / SR * 12)
    x[int(total * SR):] = 0
    return x * (0.5 / max(1e-9, np.max(np.abs(x)))) * np.minimum(1, t / 1.0) * np.minimum(1, np.maximum(0, (total - t)) / 2.0)


def ecrire_wav(x, chemin):
    y = np.clip(x, -1, 1)
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())




def lire_audio(f):
    """Fichier audio -> tableau mono float32 à 48 kHz."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def niveau_lufs(f):
    o = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "loudnorm=print_format=summary", "-f", "null", "-"]).stderr
    v = [l.split()[-2] for l in o.splitlines() if "Input Integrated" in l]
    return float(v[0]) if v else -23.0


def voix_lit(dossier, durs, total, decal=0.15, cible=-16.0):
    """Pose s1.wav ... s8.wav au début de chaque scène (+ decal) ; niveau de chaque prise ramené à la cible.
    Retourne (signal, avertissements) : un avertissement par prise plus longue que sa scène."""
    x = np.zeros(int((total + 3) * SR))
    avert, d0 = [], 0.0
    for n, dur in enumerate(durs, 1):
        f = os.path.join(dossier, "s%d.wav" % n)
        if os.path.isfile(f):
            a = lire_audio(f) * 10 ** ((cible - niveau_lufs(f)) / 20)
            i = int((d0 + decal) * SR)
            fin = min(len(x), i + len(a))
            x[i:fin] += a[: fin - i]
            if decal + len(a) / SR > dur - 0.1:
                avert.append("scène %d : la voix dure %.1f s pour une scène de %.1f s" % (n, len(a) / SR, dur))
        d0 += dur
    return x, avert
