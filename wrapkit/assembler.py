"""Assemble les lots écrits par un agent (donnees/brut/lot-NNN.json) en candidatures.csv (jalons J6 et J8).
Un lot est une liste JSON d'objets avec les colonnes du contrat (date, entreprise, statut obligatoires ; preuve et confiance recommandées).
Deux lignes qui citent la même preuve (même message vu deux fois) ne comptent qu'une fois."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import List, Tuple

from extract.notion import COLONNES


def lire_lots(dossier: Path) -> Tuple[List[dict], List[str]]:
    """Retourne (lignes, problèmes). Un lot illisible est signalé, jamais ignoré en silence."""
    lignes, problemes = [], []
    fichiers = sorted(Path(dossier).glob("lot-*.json"))
    if not fichiers:
        problemes.append("aucun fichier lot-*.json dans %s" % dossier)
    for f in fichiers:
        try:
            lot = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            problemes.append("%s : JSON illisible (%s)" % (f.name, e))
            continue
        if not isinstance(lot, list):
            problemes.append("%s : doit contenir une liste d'objets" % f.name)
            continue
        for i, item in enumerate(lot, 1):
            if not isinstance(item, dict):
                problemes.append("%s, élément %d : doit être un objet" % (f.name, i))
            else:
                lignes.append(item)
    return lignes, problemes


def assembler(dossier: Path, sortie: Path) -> dict:
    lignes, problemes = lire_lots(dossier)
    vus, uniques, doublons = set(), [], 0
    for item in lignes:
        preuve = str(item.get("preuve", "")).strip()
        if preuve and preuve in vus:
            doublons += 1
            continue
        vus.add(preuve)
        uniques.append({c: str(item.get(c, "")).strip() for c in COLONNES})
    if uniques:
        sortie.parent.mkdir(parents=True, exist_ok=True)
        with open(sortie, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLONNES)
            w.writeheader()
            w.writerows(uniques)
    return {"lignes": len(uniques), "doublons_de_preuve": doublons, "problemes": problemes}
