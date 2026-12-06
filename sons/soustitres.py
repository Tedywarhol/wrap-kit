"""Sous-titres de la voix IA : découpage du texte de chaque scène en groupes de 1 à 4 mots, répartis sur la durée mesurée de la prise.
Le minutage est PROPORTIONNEL au nombre de lettres (la voix n'est pas analysée mot à mot) : approximation à dire à la personne."""
import os
import shutil
import subprocess

MAX_MOTS = 4


def groupes(texte, max_mots=MAX_MOTS):
    """Coupe aux ponctuations fortes d'abord, puis tous les max_mots mots."""
    out = []
    for phrase in [p for p in texte.replace("?", "?|").replace("!", "!|").replace(".", ".|").replace(":", ":|").split("|") if p.strip()]:
        mots = phrase.split()
        n = max(1, -(-len(mots) // max_mots))  # nombre de groupes
        taille = -(-len(mots) // n)
        out += [" ".join(mots[i:i + taille]) for i in range(0, len(mots), taille)]
    return out


def evenements(textes, durees_prises, debuts):
    """[(début_s, fin_s, texte)] : chaque groupe reçoit une part de la prise proportionnelle à ses lettres."""
    ev = []
    for t, d, d0 in zip(textes, durees_prises, debuts):
        g = groupes(t)
        total = sum(len(x) for x in g) or 1
        c = d0
        for x in g:
            part = d * len(x) / total
            ev.append((round(c, 2), round(c + part, 2), x))
            c += part
    return ev


def _t(s):
    h, r = divmod(s, 3600)
    m, s = divmod(r, 60)
    return "%d:%02d:%05.2f" % (h, m, s)


def ass(ev, largeur, hauteur, police="Unbounded"):
    taille = round(hauteur * 0.026)
    ent = ("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
           "Style: Defaut,%s,%d,&H00FFFFFF,&H00121212,&H00000000,1,0,0,0,100,100,0,0,1,%d,0,2,40,40,%d,1\n\n[Events]\n"
           "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n") % (largeur, hauteur, police, taille, max(2, taille // 8), round(hauteur * 0.012))
    return ent + "".join("Dialogue: 0,%s,%s,Defaut,,0,0,0,,%s\n" % (_t(a), _t(b), t.replace("\n", " ")) for a, b, t in ev)


def incruster(video, ev, largeur, hauteur, police_ttf, sortie, dossier_tmp):
    """Brûle les sous-titres dans la vidéo (réencodage x264). ffmpeg tourne dans dossier_tmp pour éviter les chemins Windows dans le filtre."""
    os.makedirs(dossier_tmp, exist_ok=True)
    with open(os.path.join(dossier_tmp, "st.ass"), "w", encoding="utf-8") as f:
        f.write(ass(ev, largeur, hauteur))
    if os.path.isfile(police_ttf):
        shutil.copy(police_ttf, os.path.join(dossier_tmp, "Unbounded.ttf"))
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.abspath(video), "-vf", "ass=st.ass:fontsdir=.", "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                        "-c:a", "copy", os.path.abspath(sortie)], cwd=dossier_tmp, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("sous-titres : " + r.stderr[:300])
