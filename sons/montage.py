"""Montage : concatène les 8 scènes, pose les bruitages et un fond d'ambiance, normalise le son (J4).
Usage : python -m sons.montage <dossier_des_scenes> <sortie.mp4> [--sans-sfx] [--sans-fond]
Le dossier contient Scene1V2.mp4 ... Scene8V2.mp4 (voir sortie/rendre-essai.sh). Aucune musique, aucune voix (la voix IA est le jalon J7)."""
import json
import os
import re
import sys

from sons import evenements as EV
from sons.mouvement import aligneur, energie
from sons.synthese import SR, Lit, duree, ecrire_wav, fond, run, voix_lit

SCENES = ["Scene1V2", "Scene2V2", "Scene3V2", "Scene4Carrousel", "Scene5V2", "Scene6V2", "Scene7V2", "Scene8V2"]


def pose_sfx(durs, total, video):
    lit = Lit(total)
    d0 = 0.0
    for n, d in enumerate(durs, 1):
        EV.evenements(lit, d0, n)
        d0 += d
    aj = aligneur(*energie(video))
    lit.x = lit.rendre(aj)
    lit.x[int(total * SR):] = 0
    print("synchronisation sur le mouvement visible :", aj.stats, "; événements :", len(EV.EVENEMENTS))
    return lit.x * 0.9


def monter(dossier, sortie, sfx=True, avec_fond=True, voix=None, sous_titres=False):
    scenes = [os.path.join(dossier, s + ".mp4") for s in SCENES]
    manquantes = [s for s in scenes if not os.path.isfile(s)]
    if manquantes:
        raise FileNotFoundError("scènes absentes : " + ", ".join(os.path.basename(s) for s in manquantes))
    durs = [duree(f) for f in scenes]
    total = sum(durs)
    tmp = os.path.join(os.path.dirname(os.path.abspath(sortie)), "_tmp")
    os.makedirs(tmp, exist_ok=True)
    liste = os.path.join(tmp, "liste.txt")
    open(liste, "w", encoding="utf-8").write("".join("file '%s'\n" % s.replace("\\", "/") for s in scenes))
    video = os.path.join(tmp, "video.mp4")
    r = run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c:v", "copy", "-an", video])
    entrees, filtres, mix = ["-i", video], [], []
    for nom, son, gain in (("s", pose_sfx(durs, total, video) if sfx else None, 1.0), ("f", fond(total) if avec_fond else None, 0.5)):
        if son is None:
            continue
        wav = os.path.join(tmp, nom + ".wav")
        ecrire_wav(son, wav)
        entrees += ["-i", wav]
        filtres.append("[%d:a]volume=%s[%s]" % (len(mix) + 1, gain, nom))
        mix.append("[%s]" % nom)
    avert = []
    if voix and mix:
        vx, avert = voix_lit(voix, durs, total)
        ecrire_wav(vx, os.path.join(tmp, "v.wav"))
        entrees += ["-i", os.path.join(tmp, "v.wav")]
        k = len(mix) + 1
        filtres.append("[%d:a]asplit=%d%s" % (k, len(mix) + 1, "".join("[v%d]" % j for j in range(len(mix) + 1))))
        for j, nom in enumerate(list(mix)):
            filtres.append("%s[v%d]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=250[d%d]" % (nom, j, j))
            mix[j] = "[d%d]" % j
        filtres.append("[v%d]volume=1.2[vo]" % len(mix))
        mix.append("[vo]")
    if not mix:
        run(["ffmpeg", "-v", "error", "-y", "-i", video, "-c", "copy", sortie])
    else:
        gain = 0.0  # dB ; ajusté jusqu'à ce que le niveau soit proche de -14 LUFS et la crête sous -1 dBTP (au plus 4 essais)
        for essai in range(4):
            f2 = filtres + ["".join(mix) + "amix=inputs=%d:normalize=0:duration=first,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=4,"
                            "loudnorm=I=-14:TP=-1.5:LRA=7,volume=%.2fdB,alimiter=limit=0.8:level=disabled[a]" % (len(mix), gain)]
            r = run(["ffmpeg", "-v", "error", "-y"] + entrees + ["-filter_complex", ";".join(f2), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                                                                   "-c:a", "aac", "-b:a", "192k", "-t", str(total), sortie])
            if r.returncode:
                raise RuntimeError("ffmpeg : " + r.stderr[:400])
            o = run(["ffmpeg", "-hide_banner", "-nostats", "-i", sortie, "-af", "loudnorm=print_format=summary", "-f", "null", "-"]).stderr
            v = {k: float(re.search(r"(-?\d+\.\d+)", l).group(1)) for l in o.splitlines() for k in ("lufs", "crete") if ("Input Integrated" if k == "lufs" else "Input True Peak") in l}
            if len(v) < 2 or (-15.0 <= v["lufs"] <= -13.0 and v["crete"] <= -1.0):
                break
            delta = min(-14.0 - v["lufs"], -1.3 - v["crete"])  # viser -14 LUFS sans dépasser -1,3 dBTP
            if abs(delta) < 0.2:
                break
            gain += delta
    if voix and mix and sous_titres:
        incruster_voix(voix, durs, sortie, os.path.join(tmp, "st"))
    mesures = [l.strip() for l in o.splitlines() if "Input Integrated" in l or "Input True Peak" in l]
    json.dump({"duree_s": round(total, 2), "durees_scenes": [round(d, 2) for d in durs], "mesures": mesures}, open(os.path.join(tmp, "mesures.json"), "w"))
    return {"duree_s": total, "mesures": mesures, "avertissements": avert}


def incruster_voix(voix, durs, sortie, tmp):
    """Brûle les sous-titres de la voix (minutage proportionnel aux lettres, voir sons/soustitres.py)."""
    from sons.soustitres import evenements, incruster
    textes, prises, debuts, d0 = [], [], [], 0.0
    for n, d in enumerate(durs, 1):
        wav, txt = os.path.join(voix, "s%d.wav" % n), os.path.join(voix, "s%d.txt" % n)
        if os.path.isfile(wav) and os.path.isfile(txt):
            with open(txt, encoding="utf-8") as f:
                textes.append(f.read().strip())
            prises.append(float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).stdout.strip()))
            debuts.append(d0 + 0.15)
        d0 += d
    w, h = [int(x) for x in re.findall(r"\d+", run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", sortie]).stdout)[:2]]
    police = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "remotion", "public", "wrap", "Unbounded-variable.ttf")
    incruster(sortie, evenements(textes, prises, debuts), w, h, police, sortie + ".st.mp4", tmp)
    os.replace(sortie + ".st.mp4", sortie)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    print(monter(argv[0], argv[1], "--sans-sfx" not in argv, "--sans-fond" not in argv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
