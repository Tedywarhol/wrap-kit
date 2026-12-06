"""Calcul des statistiques du Wrap à partir des lignes validées (jalon J1). Aucune constante personnelle."""
from __future__ import annotations

import datetime as dt
from collections import Counter
from typing import Dict, Iterable, List, Tuple

from wrapkit.valider import STATUTS, norm

JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
INCONNUES = {"a identifier", "inconnue", "inconnu", "non precise", "?"}
NON_RENSEIGNE = "Non renseigné"
TOP = 10


def fusionner_doublons(lignes: Iterable[dict]) -> Tuple[List[dict], int]:
    """Une ligne identique (entreprise, date, statut) vue deux fois est une seule candidature : on garde la plus grosse."""
    lignes = list(lignes)
    vus: Dict[tuple, dict] = {}
    for r in lignes:
        cle = (norm(r["entreprise"]), r["date"], r["statut"])
        if norm(r["entreprise"]) in INCONNUES:  # des entreprises inconnues ne sont pas la même : jamais fusionnées
            cle += (len(vus),)
        if cle in vus:
            vus[cle]["nb_candidatures"] = max(vus[cle]["nb_candidatures"], r["nb_candidatures"])
        else:
            vus[cle] = dict(r)
    return list(vus.values()), len(lignes) - len(vus)


def _mois(lignes: List[dict]) -> List[dict]:
    par = Counter()
    for r in lignes:
        par[(r["date"].year, r["date"].month)] += r["nb_candidatures"]
    if not par:
        return []
    (a, m), (b, n) = min(par), max(par)
    out = []
    while (a, m) <= (b, n):
        out.append({"mois": "%04d-%02d" % (a, m), "n": par.get((a, m), 0)})
        a, m = (a + 1, 1) if m == 12 else (a, m + 1)
    return out


def _semaines(lignes: List[dict]) -> List[dict]:
    """Semaines ISO continues du premier au dernier envoi : [{semaine: '2026-W03', n}]."""
    par = Counter()
    for r in lignes:
        y, w, _ = r["date"].isocalendar()
        par[(y, w)] += r["nb_candidatures"]
    if not par:
        return []
    lundi = min(r["date"] for r in lignes)
    lundi -= dt.timedelta(days=lundi.weekday())
    fin = max(r["date"] for r in lignes)
    out = []
    while lundi <= fin:
        y, w, _ = lundi.isocalendar()
        out.append({"semaine": "%04d-W%02d" % (y, w), "n": par.get((y, w), 0)})
        lundi += dt.timedelta(days=7)
    return out


def _serie_max(lignes: List[dict]) -> int:
    jours = sorted({r["date"] for r in lignes})
    meilleure = courante = 0
    precedent = None
    for j in jours:
        courante = courante + 1 if precedent and (j - precedent).days == 1 else 1
        meilleure, precedent = max(meilleure, courante), j
    return meilleure


def _classement(poids: Counter, cle: str) -> List[dict]:
    return [{cle: k, "candidatures": v} for k, v in sorted(poids.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP]]


def calculer(lignes: List[dict]) -> dict:
    """Retourne le dictionnaire des chiffres (stats.json). Les lignes viennent de wrapkit.valider (déjà valides)."""
    lignes, fusionnees = fusionner_doublons(lignes)
    poids = Counter()
    jours, secteurs, contrats, noms, entreprises = Counter(), Counter(), Counter(), {}, Counter()
    for r in lignes:
        nb = r["nb_candidatures"]
        poids[r["statut"]] += nb
        jours[r["date"].weekday()] += nb
        secteurs[r["secteur"] or NON_RENSEIGNE] += nb
        contrats[r["type_contrat"] or NON_RENSEIGNE] += nb
        cle = norm(r["entreprise"])
        if cle not in INCONNUES:
            noms.setdefault(cle, r["entreprise"])
            entreprises[cle] += nb
    total = sum(r["nb_candidatures"] for r in lignes)
    dates = [r["date"] for r in lignes]
    return {
        "total": total, "lignes": len(lignes), "doublons_fusionnes": fusionnees,
        "entreprises": len(entreprises), "sans_entreprise": total - sum(entreprises.values()),
        "statuts": {s: poids.get(s, 0) for s in STATUTS},
        "mois": _mois(lignes),
        "semaines": _semaines(lignes),
        "jour_semaine": {JOURS[i]: jours.get(i, 0) for i in range(7)},
        "classement_secteurs": _classement(secteurs, "secteur"),
        "classement_entreprises": [{"entreprise": noms[k], "candidatures": v} for k, v in
                                   sorted(entreprises.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP]],
        "toutes_entreprises": [[noms[k], v] for k, v in sorted(entreprises.items(), key=lambda kv: (-kv[1], kv[0]))],
        "entreprises_une_seule": sum(1 for v in entreprises.values() if v == 1),
        "types_contrat": dict(contrats.most_common()),
        "premier_envoi": min(dates).isoformat() if dates else None,
        "dernier_envoi": max(dates).isoformat() if dates else None,
        "serie_max_jours": _serie_max(lignes),
        "annee": Counter(d.year for d in dates).most_common(1)[0][0] if dates else None,
    }
