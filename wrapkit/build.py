"""wrap build : valide, calcule, rend les scènes Remotion, monte le son, écrit le rapport et le texte du post (jalon J5)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional

from wrapkit.props import construire
from wrapkit.stats import calculer
from wrapkit.valider import valider_fichier

RACINE = Path(__file__).resolve().parent.parent
COMPOSITIONS = ["Scene1V2", "Scene2V2", "Scene3V2", "Scene4Carrousel", "Scene5V2", "Scene6V2", "Scene7V2", "Scene8V2"]
LUFS_PLAGE = (-15.0, -13.0)
CRETE_MAX = -1.0


def verifier_outils() -> List[str]:
    """Liste des outils manquants (vide si tout est là)."""
    manque = [o for o in ("node", "npx", "ffmpeg", "ffprobe") if shutil.which(o) is None]
    for mod in ("numpy", "scipy"):
        try:
            __import__(mod)
        except ImportError:
            manque.append("python:" + mod)
    if not (RACINE / "remotion" / "node_modules").is_dir():
        manque.append("remotion/node_modules (lancer : cd remotion && npm install)")
    return manque


def rendre_scenes(dossier: Path, apercu: bool = False) -> None:
    dossier = dossier.resolve()  # le rendu tourne dans remotion/ : un chemin relatif irait au mauvais endroit
    dossier.mkdir(parents=True, exist_ok=True)
    npx = shutil.which("npx") or "npx"
    for comp in COMPOSITIONS:
        cmd = [npx, "remotion", "render", "src/index.ts", comp, str(dossier / (comp + ".mp4")), "--codec=h264", '--props={"musique":false}']
        if apercu:
            cmd += ["--scale=0.5"]
        r = subprocess.run(cmd, cwd=RACINE / "remotion", capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("rendu de %s échoué : %s" % (comp, (r.stderr or r.stdout)[-400:]))


def images_noires(video: Path) -> float:
    """Durée totale (s) des passages presque noirs, mesurée par ffmpeg."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", "blackdetect=d=0:pix_th=0.1", "-an", "-f", "null", "-"], capture_output=True, text=True)
    return round(sum(float(x) for x in re.findall(r"black_duration:([\d.]+)", r.stderr)), 2)


def lire_mesures(lignes: List[str]) -> dict:
    nombres = [float(re.search(r"(-?\d+\.\d+)", l).group(1)) for l in lignes if re.search(r"-?\d+\.\d+", l)]
    return {"lufs": nombres[0] if nombres else None, "crete_dbtp": nombres[1] if len(nombres) > 1 else None}


def controles(duree: float, mesures: dict, noir_s: float) -> List[tuple]:
    """(nom, ok, détail) : seuils du moteur d'origine."""
    lufs, crete = mesures["lufs"], mesures["crete_dbtp"]
    return [("Durée au plus 120 s", duree <= 120, "%.1f s" % duree),
            ("Niveau entre %.0f et %.0f LUFS" % LUFS_PLAGE, lufs is not None and LUFS_PLAGE[0] <= lufs <= LUFS_PLAGE[1], "%s LUFS" % lufs),
            ("Crête au plus %.0f dBTP" % CRETE_MAX, crete is not None and crete <= CRETE_MAX, "%s dBTP" % crete),
            ("Images noires (transition de fin de scène comprise) sous 0,5 s", noir_s < 0.5, "%.2f s" % noir_s)]


def texte_post(props: dict, duree: float, voix: bool = False) -> str:
    modele = (RACINE / "scenario" / "post.fr.txt").read_text(encoding="utf-8")
    return modele.format(total=props["total"], annee=props["annee"], signature=props["signature"]["titre"], duree=int(round(duree)), voix_ia="\nLa voix est générée par IA." if voix else "")


def ecrire_rapport(chemin: Path, resume: dict, avert: int, res: List[tuple], noms: List[str], voix_avert: Optional[List[str]] = None, voix: bool = False) -> None:
    ok = all(c[1] for c in res)
    lignes = ["# Rapport du Wrap", "", "Résultat des contrôles automatiques : **%s**" % ("tous passés" if ok else "au moins un échec"), "",
              "- Candidatures : %d (%d lignes valides, %d avertissements de données)" % (resume["total_pondere"], resume["lignes_valides"], avert),
              "- Scènes : " + ", ".join(noms), ""]
    lignes += ["- [%s] %s : %s" % ("x" if c[1] else " ", c[0], c[2]) for c in res]
    if voix:
        lignes += ["", "## Voix IA", "", "- voix générée par IA : la mentionner à la publication (déjà dans post.txt)"] + ["- AVERTISSEMENT " + a for a in voix_avert or []]
    lignes += ["", "## Non vérifié par la commande", "", "- écoute (bruitages, fond), lisibilité sur un vrai téléphone, goût : à faire par la personne",
               "- les textes qui débordent : regarder les scènes (aucun contrôle automatique pour l'instant)", ""]
    chemin.write_text("\n".join(lignes), encoding="utf-8")


def construire_tout(csv: Path, sortie: Path, apercu: bool = False, carte: Optional[Path] = None, avec_fond: bool = True, sources: Optional[List[str]] = None,
                   voix: bool = False, cout_accepte: bool = False, logos: bool = False) -> dict:
    from sons.montage import monter  # import tardif : numpy et scipy ne servent qu'ici

    rep = valider_fichier(csv, carte)
    if not rep.valide:
        raise ValueError("fichier invalide : lancer `python wrap check %s`" % csv)
    stats = calculer(rep.lignes)
    props = construire(stats, sources=sources)  # lève ValueError avec un message clair si les données ne permettent pas la vidéo
    (RACINE / "remotion" / "wrap.props.json").write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    pub = RACINE / "remotion" / "public" / "wrap"
    pub.mkdir(parents=True, exist_ok=True)
    (pub / "entreprises.json").write_text(json.dumps(stats["toutes_entreprises"], ensure_ascii=False), encoding="utf-8")
    trouves = {}
    if logos:  # opt-in : télécharge les logos Simple Icons trouvés par correspondance exacte (réseau)
        from wrapkit.logos import correspondances, telecharger
        trouves = telecharger(correspondances([n for n, _ in stats["toutes_entreprises"]]), pub / "logos")
    (pub / "logos.json").write_text(json.dumps(trouves, ensure_ascii=False), encoding="utf-8")
    sortie = sortie.resolve()
    sortie.mkdir(parents=True, exist_ok=True)
    dossier_voix = None
    if voix:
        from extract.notion import lire_env
        from wrapkit import voix as V
        if not cout_accepte:
            raise ValueError(V.annonce_cout(V.textes(props)[0]) + " Relancer avec --accepte-le-cout pour confirmer.")
        dossier_voix = str(V.generer(props, sortie / "voix", lire_env())[0].parent)
    rendre_scenes(sortie / "scenes", apercu)
    video = sortie / "wrap.mp4"
    m = monter(str(sortie / "scenes"), str(video), True, avec_fond, dossier_voix)
    res = controles(m["duree_s"], lire_mesures(m["mesures"]), images_noires(video))
    ecrire_rapport(sortie / "rapport.md", rep.resume(), len(rep.avertissements), res, COMPOSITIONS, m.get("avertissements", []), voix)
    if logos:
        with open(sortie / "rapport.md", "a", encoding="utf-8") as f:
            f.write("\n## Logos d'entreprises\n\n- %d entreprises sur %d ont un logo Simple Icons (correspondance exacte) ; les autres restent en texte. Marques : droits de publication non vérifiés.\n" % (len(trouves), len(stats["toutes_entreprises"])))
    (sortie / "post.txt").write_text(texte_post(props, m["duree_s"], voix), encoding="utf-8")
    return {"video": str(video), "controles": res}
