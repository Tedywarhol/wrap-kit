"""Transforme stats.json en wrap.props.json : les chiffres et les textes que lit Remotion (jalon J2)."""
from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Dict, List, Optional

from wrapkit.stats import JOURS, NON_RENSEIGNE
from wrapkit.voix import en_lettres

COURT = ["janv.", "févr.", "mars", "avril", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
LONG = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
NOMBRES = {3: "Trois", 4: "Quatre", 5: "Cinq"}
PROFILS_PAR_DEFAUT = Path(__file__).resolve().parent.parent / "scenario" / "profils.json"
TEXTES_PAR_DEFAUT = Path(__file__).resolve().parent.parent / "scenario" / "textes.fr.json"
COULEURS_SOURCES = {"gmail": "#EA4335", "notion": "#111111"}  # logos fournis dans remotion/public/wrap/logos
NB_SECTEURS = 5  # la scène des secteurs est dessinée pour cinq cartes


def _mois(stats: dict) -> List[dict]:
    annee = stats["annee"]
    out = []
    for m in stats["mois"]:
        a, n = m["mois"].split("-")
        if int(a) == annee:
            i = int(n) - 1
            out.append({"court": COURT[i], "long": LONG[i], "lettre": COURT[i][0].upper(), "n": m["n"]})
    return out


def _semaines(stats: dict) -> List[dict]:
    """Repli quand l'année compte moins de 3 mois : jusqu'à 12 semaines consécutives autour de la semaine la plus chargée."""
    sem = stats["semaines"]
    if len(sem) < 3:
        raise ValueError("moins de 3 semaines de données : la scène du rythme est impossible")
    pic = max(range(len(sem)), key=lambda i: sem[i]["n"])
    debut = max(0, min(pic - 6, len(sem) - 12))
    return [{"court": "S" + s["semaine"][-2:].lstrip("0"), "long": "Semaine " + s["semaine"][-2:].lstrip("0"), "lettre": s["semaine"][-2:].lstrip("0"), "n": s["n"]}
            for s in sem[debut:debut + 12]]


def _categories(stats: dict, mois: List[dict]) -> tuple:
    """Cinq catégories pour la scène 3 : secteurs renseignés, sinon types de contrat, sinon mois les plus actifs.
    Retourne (éléments, candidatures sans catégorie, genre)."""
    liste = [(x["secteur"], x["candidatures"]) for x in stats["classement_secteurs"]]
    sans = sum(n for nom, n in liste if nom == NON_RENSEIGNE)
    secteurs = [{"nom": nom, "n": n} for nom, n in liste if nom != NON_RENSEIGNE][:NB_SECTEURS]
    if len(secteurs) >= NB_SECTEURS:
        return secteurs, sans, "secteurs"
    contrats = [(k, v) for k, v in stats["types_contrat"].items() if k != NON_RENSEIGNE]
    if len(contrats) >= NB_SECTEURS:
        sans = stats["types_contrat"].get(NON_RENSEIGNE, 0)
        return [{"nom": k, "n": v} for k, v in sorted(contrats, key=lambda kv: (-kv[1], kv[0]))[:NB_SECTEURS]], sans, "contrats"
    if len(mois) >= NB_SECTEURS:
        top = sorted(mois, key=lambda m: -m["n"])[:NB_SECTEURS]
        return [{"nom": m["long"], "n": m["n"]} for m in top], 0, "mois"
    raise ValueError("ni %d secteurs, ni %d types de contrat, ni %d mois renseignés : remplir la colonne secteur (ou type_contrat)" % (NB_SECTEURS, NB_SECTEURS, NB_SECTEURS))


def _textes(modele: dict, variables: Dict[str, object], explose: bool) -> dict:
    t = {k: v.format(**variables) for k, v in modele.items() if not k.startswith("_")}
    pic, plat = t.pop("mois_titre_pic"), t.pop("mois_titre_plat")
    t["mois_titre"] = pic if explose else plat
    return t


def _signature(st: dict) -> dict:
    """Textes de la scène 7 selon ce qui est arrivé : signature, sinon opportunités, sinon rien encore."""
    opp = st["entretien"] + st["proposition"]
    if st["signee"] >= 1:
        n = st["signee"]
        return {"mode": "signee", "gros": str(n), "titre": "%d signature%s." % (n, "s" if n > 1 else ""), "sous": "Il suffisait d'une." if n == 1 else "Elles ont compté.", "tampon": "SIGNÉ", "voix": "Et tout ça, pour %s." % ("une seule signature" if n == 1 else "%s signatures" % en_lettres(n))}
    if opp >= 1:
        return {"mode": "opportunites", "gros": str(opp), "titre": "%d opportunité%s." % (opp, "s" if opp > 1 else ""), "sous": "Il suffit d'une seule.", "tampon": "À SUIVRE", "voix": "Et au bout, %s opportunité%s. Il suffit d'une seule." % (en_lettres(opp), "s" if opp > 1 else "")}
    return {"mode": "aucune", "gros": "0", "titre": "0 signature.", "sous": "Pas encore.", "tampon": "BIENTÔT", "voix": "Et la suite reste à écrire."}


def profil(stats: dict, chemin: Optional[Path] = None) -> dict:
    """Premier profil de profils.json dont toutes les conditions sont vraies."""
    st, total = stats["statuts"], stats["total"]
    opp = st["entretien"] + st["proposition"] + st["signee"]
    part = (st["sans_reponse"] + st["attente"]) / total if total else 0
    for p in json.loads(Path(chemin or PROFILS_PAR_DEFAUT).read_text(encoding="utf-8"))["profils"]:
        si = p.get("si", {})
        if (total >= si.get("min_total", 0) and total <= si.get("max_total", 10**9) and opp >= si.get("min_opportunites", 0)
                and part >= si.get("min_part_sans_reponse_attente", 0)):
            return {"nom": p["nom"], "regle": p["regle"].format(seuil=p.get("seuil", ""))}
    raise ValueError("aucun profil ne correspond : ajouter un profil sans condition à la fin de profils.json")


def construire(stats: dict, textes: Optional[Path] = None, sources: Optional[List[str]] = None) -> dict:
    """Props complètes. Lève ValueError si les données ne permettent pas les scènes (voir J3 pour les replis)."""
    inconnues = [x for x in (sources or []) if x not in COULEURS_SOURCES]
    if inconnues:
        raise ValueError("source(s) sans logo : %s (disponibles : %s)" % (", ".join(inconnues), ", ".join(COULEURS_SOURCES)))
    mois = _mois(stats)
    par_semaine = len(mois) < 3
    if par_semaine:
        mois = _semaines(stats)
    secteurs, sans, genre = _categories(stats, mois)
    valeurs = [m["n"] for m in mois]
    explose = max(valeurs) >= 2 * statistics.median(valeurs)
    pic = mois[valeurs.index(max(valeurs))]
    somme = sum(s["n"] for s in secteurs)
    st = stats["statuts"]
    variables = {"total": stats["total"], "annee": stats["annee"], "mois_pic": pic["long"], "n_secteurs": NOMBRES[NB_SECTEURS], "categorie_titre": {"secteurs": "secteurs", "contrats": "types de contrat", "mois": "mois"}[genre], "total_secteurs": somme,
                 "n_entreprises": stats["entreprises"]}
    modele = json.loads(Path(textes or TEXTES_PAR_DEFAUT).read_text(encoding="utf-8"))
    if par_semaine:
        modele = {k: v.replace("mois par mois", "semaine par semaine").replace("le mois le plus chargé", "la semaine la plus chargée") for k, v in modele.items()}
    return {
        "total": stats["total"], "annee": stats["annee"],
        "statuts": {"sansReponse": st["sans_reponse"], "refus": st["refus"], "attente": st["attente"], "opportunites": st["entretien"] + st["proposition"], "signee": st["signee"]},
        "mois": mois, "secteurs": secteurs,
        "categorie": genre,
        "noteSecteurs": "Mes candidatures par %s, %d (n = %d). %d non classées." % ({"secteurs": "secteur", "contrats": "type de contrat", "mois": "mois"}[genre], stats["annee"], stats["total"], sans),
        "jours": [{"nom": j[:3].upper(), "long": j.upper(), "n": stats["jour_semaine"][j]} for j in JOURS],
        "entreprisesN": stats["entreprises"], "avecEntreprise": stats["total"] - stats["sans_entreprise"], "sansEntreprise": stats["sans_entreprise"],
        "uneSeule": stats["entreprises_une_seule"],
        "signature": _signature(st), "profil": profil(stats),
        "sources": [{"fichier": x, "couleur": COULEURS_SOURCES[x]} for x in (sources or [])],
        "textes": _textes(modele, variables, explose),
    }
