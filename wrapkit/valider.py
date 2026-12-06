"""Validation de candidatures.csv : le contrat de données du Wrap (jalon J0). Bibliothèque standard seulement."""
from __future__ import annotations

import csv
import datetime as dt
import difflib
import io
import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

STATUTS = ("sans_reponse", "attente", "refus", "entretien", "proposition", "signee")
OBLIGATOIRES = ("date", "entreprise", "statut")
FACULTATIFS = ("secteur", "type_contrat", "nb_candidatures", "date_reponse", "preuve", "confiance")
CONFIANCES = ("haute", "moyenne", "basse")
CARTE_PAR_DEFAUT = Path(__file__).resolve().parent.parent / "schema" / "statuts.map.json"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATE_MIN = dt.date(2000, 1, 1)


def norm(texte: str) -> str:
    """Minuscules, sans accents, tirets et soulignés en espaces, espaces simples."""
    sans = "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")
    return " ".join(sans.lower().replace("_", " ").replace("-", " ").split())


@dataclass
class Rapport:
    erreurs: List[Tuple[int, str, str]] = field(default_factory=list)  # (ligne, code, message)
    avertissements: List[Tuple[int, str, str]] = field(default_factory=list)
    lignes: List[dict] = field(default_factory=list)  # lignes valides, normalisées
    lues: int = 0

    def erreur(self, n: int, code: str, msg: str) -> None:
        self.erreurs.append((n, code, msg))

    def avert(self, n: int, code: str, msg: str) -> None:
        self.avertissements.append((n, code, msg))

    @property
    def valide(self) -> bool:
        return not self.erreurs

    def resume(self) -> dict:
        poids = Counter()
        for r in self.lignes:
            poids[r["statut"]] += r["nb_candidatures"]
        dates = [r["date"] for r in self.lignes]
        return {
            "lignes_lues": self.lues, "lignes_valides": len(self.lignes),
            "total_pondere": sum(r["nb_candidatures"] for r in self.lignes),
            "statuts": {s: poids.get(s, 0) for s in STATUTS},
            "entreprises": len({norm(r["entreprise"]) for r in self.lignes}),
            "premiere_date": min(dates).isoformat() if dates else None,
            "derniere_date": max(dates).isoformat() if dates else None,
            "erreurs": len(self.erreurs), "avertissements": len(self.avertissements),
        }


def charger_carte(chemin: Optional[Path] = None) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Retourne (alias de colonnes, mot normalisé -> statut) depuis statuts.map.json."""
    carte = json.loads(Path(chemin or CARTE_PAR_DEFAUT).read_text(encoding="utf-8"))
    mots = {s: s for s in STATUTS}
    mots.update({norm(s): s for s in STATUTS})
    for statut, synonymes in carte.get("statuts", {}).items():
        if statut not in STATUTS:
            raise ValueError("statut inconnu dans la carte : " + statut)
        for m in synonymes:
            mots[norm(m)] = statut
    return carte.get("colonnes", {}), mots


def _decoder(octets: bytes, rep: Rapport) -> Optional[str]:
    try:
        return octets.decode("utf-8-sig")
    except UnicodeDecodeError:
        rep.erreur(1, "encodage", "le fichier n'est pas en UTF-8 : l'enregistrer en « CSV UTF-8 »")
        return None


def _date(valeur: str) -> Optional[dt.date]:
    v = valeur.strip()
    if not DATE_RE.match(v):
        return None
    try:
        return dt.date.fromisoformat(v)
    except ValueError:
        return None


def _champs_date(row: dict, n: int, rep: Rapport, aujourdhui: dt.date) -> Optional[Tuple[dt.date, Optional[dt.date]]]:
    d = _date(row.get("date", ""))
    if d is None:
        rep.erreur(n, "date_illisible", "date « %s » illisible : écrire AAAA-MM-JJ" % row.get("date", ""))
        return None
    if d < DATE_MIN or d > aujourdhui:
        rep.erreur(n, "date_hors_plage", "date %s hors plage (entre 2000-01-01 et aujourd'hui)" % d)
        return None
    brut = (row.get("date_reponse") or "").strip()
    if not brut:
        return d, None
    r = _date(brut)
    if r is None:
        rep.erreur(n, "date_reponse_illisible", "date_reponse « %s » illisible : écrire AAAA-MM-JJ" % brut)
    elif r < d:
        rep.avert(n, "date_reponse_avant", "date_reponse %s est avant la date d'envoi %s : date_reponse ignorée" % (r, d))
        return d, None
    else:
        return d, r
    return None


def _statut(row: dict, n: int, rep: Rapport, mots: Dict[str, str]) -> Optional[str]:
    brut = (row.get("statut") or "").strip()
    s = mots.get(norm(brut))
    if s:
        return s
    proche = difflib.get_close_matches(norm(brut), list(mots), n=1)
    astuce = " ; vouliez-vous dire « %s » ?" % proche[0] if proche else ""
    rep.erreur(n, "statut_inconnu", "statut « %s » inconnu%s (sinon l'ajouter dans statuts.map.json)" % (brut, astuce))
    return None


def _nombre(row: dict, n: int, rep: Rapport) -> Optional[int]:
    brut = (row.get("nb_candidatures") or "").strip()
    if not brut:
        return 1
    if brut.isdigit() and int(brut) >= 1:
        return int(brut)
    rep.erreur(n, "nb_invalide", "nb_candidatures « %s » invalide : un entier de 1 ou plus" % brut)
    return None


def _ligne(row: dict, n: int, rep: Rapport, mots: Dict[str, str], aujourdhui: dt.date) -> Optional[dict]:
    avant = len(rep.erreurs)
    dates = _champs_date(row, n, rep, aujourdhui)
    statut = _statut(row, n, rep, mots)
    nb = _nombre(row, n, rep)
    entreprise = (row.get("entreprise") or "").strip()
    if not entreprise:
        rep.erreur(n, "entreprise_vide", "entreprise vide")
    conf = norm(row.get("confiance") or "")
    if conf and conf not in CONFIANCES:
        rep.erreur(n, "confiance_invalide", "confiance « %s » invalide : haute, moyenne ou basse" % conf)
    if len(rep.erreurs) > avant or dates is None:
        return None
    return {"ligne": n, "date": dates[0], "date_reponse": dates[1], "entreprise": entreprise, "statut": statut, "nb_candidatures": nb,
            "secteur": (row.get("secteur") or "").strip(), "type_contrat": (row.get("type_contrat") or "").strip(),
            "preuve": (row.get("preuve") or "").strip(), "confiance": conf}


def _entetes(champs: List[str], alias: Dict[str, str], rep: Rapport) -> Optional[List[str]]:
    noms = [alias.get(norm(c).replace(" ", "_"), norm(c).replace(" ", "_")) for c in champs]
    manquants = [c for c in OBLIGATOIRES if c not in noms]
    if manquants:
        rep.erreur(1, "colonne_manquante", "colonne(s) obligatoire(s) absente(s) : %s (trouvées : %s)" % (", ".join(manquants), ", ".join(champs)))
        return None
    for c in noms:
        if c not in OBLIGATOIRES + FACULTATIFS:
            rep.avert(1, "colonne_ignoree", "colonne « %s » ignorée" % c)
    return noms


def _doublons(rep: Rapport) -> None:
    vus: Dict[tuple, int] = {}
    for r in rep.lignes:
        cle = (norm(r["entreprise"]), r["date"], r["statut"])
        if cle in vus:
            rep.avert(r["ligne"], "doublon", "identique à la ligne %d (même entreprise, date et statut) : sera fusionnée au calcul" % vus[cle])
        else:
            vus[cle] = r["ligne"]


def valider_texte(texte: str, carte: Optional[Path] = None, aujourdhui: Optional[dt.date] = None, rep: Optional[Rapport] = None) -> Rapport:
    rep = rep or Rapport()
    alias, mots = charger_carte(carte)
    aujourdhui = aujourdhui or dt.date.today()
    premiere = texte.split("\n", 1)[0]
    delim = ";" if premiere.count(";") > premiere.count(",") else ","
    lecteur = csv.reader(io.StringIO(texte), delimiter=delim)
    entete = next(lecteur, None)
    if not entete:
        rep.erreur(1, "fichier_vide", "le fichier est vide")
        return rep
    noms = _entetes(entete, alias, rep)
    if noms is None:
        return rep
    for cells in lecteur:
        if not any(c.strip() for c in cells):
            continue
        rep.lues += 1
        ligne = _ligne(dict(zip(noms, cells)), lecteur.line_num, rep, mots, aujourdhui)
        if ligne:
            rep.lignes.append(ligne)
    if rep.lues == 0:
        rep.erreur(1, "aucune_ligne", "aucune candidature dans le fichier")
    elif rep.lues < 10:
        rep.avert(1, "peu_de_lignes", "seulement %d lignes : certaines scènes seront simplifiées" % rep.lues)
    _doublons(rep)
    return rep


def valider_fichier(chemin: Path, carte: Optional[Path] = None, aujourdhui: Optional[dt.date] = None) -> Rapport:
    rep = Rapport()
    texte = _decoder(Path(chemin).read_bytes(), rep)
    return rep if texte is None else valider_texte(texte, carte, aujourdhui, rep)
