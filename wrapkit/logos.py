"""Logos d'entreprises facultatifs, depuis Simple Icons (licence CC0 pour les fichiers ; les marques restent à leurs titulaires).
Correspondance EXACTE sur le titre ou un alias (aucune approximation, pour éviter un mauvais logo). Rien n'est téléchargé sans --telecharger.
Usage nominatif d'une liste de candidatures ; droits de publication des marques : non vérifiés, à la charge de la personne."""
from __future__ import annotations

import json
import re
import unicodedata
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

INDEX = Path(__file__).resolve().parent.parent / "schema" / "simple-icons.json"
URL = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/%s.svg"
SUFFIXES = {"groupe", "group", "sa", "sas", "sarl", "inc", "ltd", "france"}
TAILLE_MAX = 20000  # octets : un logo plus gros est refusé


def slug(titre: str) -> str:
    """Règle de nommage de Simple Icons : + -> plus, . -> dot, & -> and, sans accents, lettres et chiffres seulement."""
    t = titre.lower().replace("+", "plus").replace(".", "dot").replace("&", "and")
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", t)


def _cle(nom: str) -> str:
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in unicodedata.normalize("NFD", nom.lower()) if unicodedata.category(c) != "Mn"))


def charger_index(chemin: Path = INDEX) -> Dict[str, Tuple[str, str]]:
    """clé normalisée (titre ou alias) -> (slug, titre)."""
    idx: Dict[str, Tuple[str, str]] = {}
    for e in json.loads(chemin.read_text(encoding="utf-8")):
        for nom in [e[0]] + (e[1] if len(e) > 1 else []):
            idx.setdefault(_cle(nom), (slug(e[0]), e[0]))
    return idx


def correspondances(noms: List[str], idx: Optional[dict] = None) -> Dict[str, Tuple[str, str]]:
    """nom d'entreprise -> (slug, titre Simple Icons) pour les noms qui ont une correspondance exacte (avec ou sans suffixe générique)."""
    idx = idx or charger_index()
    out = {}
    for nom in noms:
        mots = nom.split()
        candidats = [nom] + ([" ".join(mots[:-1])] if len(mots) > 1 and _cle(mots[-1]) in SUFFIXES else [])
        for c in candidats:
            if _cle(c) in idx:
                out[nom] = idx[_cle(c)]
                break
    return out


def http_get(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=30) as r:  # noqa: S310 : URL fixe raw.githubusercontent.com
        return r.read(TAILLE_MAX + 1)


def telecharger(corr: Dict[str, Tuple[str, str]], dossier: Path, get: Callable[[str], bytes] = http_get) -> Dict[str, str]:
    """Télécharge les SVG manquants ; retourne nom d'entreprise -> slug pour ceux disponibles. Un échec est ignoré (repli en texte), jamais silencieux : voir le rapport."""
    dossier.mkdir(parents=True, exist_ok=True)
    ok = {}
    for nom, (s, _titre) in corr.items():
        f = dossier / (s + ".svg")
        if not f.exists():
            try:
                data = get(URL % s)
            except OSError:
                continue
            if not data.lstrip().startswith(b"<svg") or len(data) > TAILLE_MAX:
                continue
            f.write_bytes(data)
        ok[nom] = s
    return ok
