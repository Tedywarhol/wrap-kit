"""Extracteur Notion facultatif : une base de suivi de candidatures -> candidatures.csv (jalon J6).
API vérifiée dans la documentation Notion (requête d'une source de données : POST /v1/data_sources/{id}/query, en-têtes Authorization et Notion-Version, pagination par next_cursor).
Le jeton vient de NOTION_TOKEN (fichier .env ou environnement), jamais d'un argument, jamais affiché."""
from __future__ import annotations

import csv
import json
import os
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional

API = "https://api.notion.com/v1/data_sources/%s/query"
VERSION_PAR_DEFAUT = "2026-03-11"
COLONNES = ["date", "entreprise", "statut", "secteur", "type_contrat", "nb_candidatures", "date_reponse", "preuve", "confiance"]


def lire_env(chemin: Path = Path(".env")) -> Dict[str, str]:
    env = dict(os.environ)
    if chemin.is_file():
        for ligne in chemin.read_text(encoding="utf-8").splitlines():
            if "=" in ligne and not ligne.lstrip().startswith("#"):
                k, v = ligne.split("=", 1)
                env.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return env


def http_post(url: str, entetes: Dict[str, str], corps: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(corps).encode(), headers=entetes, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 : URL fixe api.notion.com
        return json.loads(r.read().decode("utf-8"))


def valeur(prop: Optional[dict]) -> str:
    """Texte d'une propriété Notion selon son type ; vide si absente ou non gérée."""
    if not prop:
        return ""
    t = prop.get("type")
    v = prop.get(t)
    if t in ("title", "rich_text"):
        return "".join(x.get("plain_text", "") for x in v or [])
    if t in ("select", "status"):
        return (v or {}).get("name", "")
    if t == "multi_select":
        return ", ".join(x.get("name", "") for x in v or [])
    if t == "date":
        return ((v or {}).get("start") or "")[:10]
    if t == "number":
        return "" if v is None else str(int(v)) if float(v).is_integer() else str(v)
    if t in ("created_time", "last_edited_time"):
        return (v or "")[:10]
    if t in ("url", "email", "phone_number"):
        return v or ""
    return ""


def pages(source_id: str, jeton: str, version: str = VERSION_PAR_DEFAUT, http: Callable = http_post) -> List[dict]:
    entetes = {"Authorization": "Bearer " + jeton, "Notion-Version": version, "Content-Type": "application/json"}
    out, curseur = [], None
    while True:
        corps = {"page_size": 100}
        if curseur:
            corps["start_cursor"] = curseur
        rep = http(API % source_id, entetes, corps)
        out += rep.get("results", [])
        if not rep.get("has_more"):
            return out
        curseur = rep["next_cursor"]


def lignes(resultats: List[dict], carte: Dict[str, str]) -> List[dict]:
    """carte : colonne du CSV -> nom de la propriété Notion. Lève KeyError avec la liste des propriétés trouvées si un nom est faux."""
    out = []
    for page in resultats:
        props = page.get("properties", {})
        for col, nom in carte.items():
            if nom not in props:
                raise KeyError("propriété Notion « %s » introuvable (propriétés : %s)" % (nom, ", ".join(sorted(props))))
        row = {c: valeur(props.get(carte.get(c, ""))) for c in COLONNES}
        row["preuve"] = row["preuve"] or "notion:" + page.get("id", "")
        out.append(row)
    return out


def extraire(source_id: str, carte: Dict[str, str], sortie: Path, env: Optional[Dict[str, str]] = None, http: Callable = http_post) -> int:
    env = env if env is not None else lire_env()
    jeton = env.get("NOTION_TOKEN", "")
    if not jeton:
        raise ValueError("NOTION_TOKEN absent : l'écrire dans .env (jamais dans la commande)")
    rows = lignes(pages(source_id, jeton, env.get("NOTION_VERSION", VERSION_PAR_DEFAUT), http), carte)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(sortie, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES)
        w.writeheader()
        w.writerows(rows)
    return len(rows)
