"""Génère les trois jeux fictifs et attendu.json (valeurs calculées ici, indépendamment du validateur).
Usage : python exemples/generer.py   (déterministe : même sortie à chaque exécution). Toutes les entreprises sont inventées."""
import csv
import datetime as dt
import json
import random
from pathlib import Path

ICI = Path(__file__).resolve().parent
SYLLABES = ["lu", "ma", "no", "vel", "tor", "ki", "sa", "bor", "den", "ra", "fi", "zo", "pa", "mi", "gal", "tem", "or", "ven", "cal", "ud"]
SUFFIXES = ["Labs", "Studio", "Conseil", "Systèmes", "Groupe", "Atelier", "Logistique", "Santé", "Énergie", "Finance"]
SECTEURS = ["Tech et numérique", "Conseil", "Banque et assurance", "Santé", "Industrie", "Commerce", "Énergie"]
CONTRATS = ["CDI", "CDD", "Alternance", "Stage", "Freelance"]
POIDS = {"sans_reponse": 0.50, "refus": 0.28, "attente": 0.12, "entretien": 0.08, "proposition": 0.015, "signee": 0.005}


def nom(rng, deja):
    while True:
        base = "".join(rng.choice(SYLLABES) for _ in range(rng.randint(2, 3))).capitalize()
        n = "%s %s" % (base, rng.choice(SUFFIXES))
        if n not in deja:
            deja.add(n)
            return n


def statut(rng, signee):
    p = dict(POIDS)
    if not signee:
        p.pop("signee")
    return rng.choices(list(p), weights=list(p.values()))[0]


def lignes(graine, n, signee, doublons=0):
    rng = random.Random(graine)
    deja, out = set(), []
    for _ in range(n):
        d = dt.date(2026, 1, 5) + dt.timedelta(days=rng.randint(0, 320))
        s = statut(rng, signee)
        rep = (d + dt.timedelta(days=rng.randint(1, 20))).isoformat() if s in ("refus", "entretien", "proposition", "signee") else ""
        out.append({"date": d.isoformat(), "entreprise": nom(rng, deja), "statut": s, "secteur": rng.choice(SECTEURS) if rng.random() > 0.15 else "",
                    "type_contrat": rng.choice(CONTRATS), "nb_candidatures": rng.choice(["", "", "", "", "2", "3"]), "date_reponse": rep})
    for i in range(doublons):
        out.append(dict(out[i]))
    if signee and not any(r["statut"] == "signee" for r in out):
        out[3]["statut"] = "signee"
    return out


def ecrire(nom_fichier, rows):
    cols = ["date", "entreprise", "statut", "secteur", "type_contrat", "nb_candidatures", "date_reponse"]
    with open(ICI / nom_fichier, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    poids = {s: 0 for s in POIDS}
    for r in rows:
        poids[r["statut"]] += int(r["nb_candidatures"] or 1)
    return {"lignes": len(rows), "total_pondere": sum(poids.values()), "statuts": poids,
            "entreprises": len({r["entreprise"] for r in rows}), "premiere_date": min(r["date"] for r in rows), "derniere_date": max(r["date"] for r in rows)}


if __name__ == "__main__":
    attendu = {"petit.csv": ecrire("petit.csv", lignes(11, 40, True)),
               "moyen.csv": ecrire("moyen.csv", lignes(22, 300, True, doublons=2)),
               "sans-signature.csv": ecrire("sans-signature.csv", lignes(33, 120, False))}
    attendu["moyen.csv"]["doublons"] = 2
    (ICI / "attendu.json").write_text(json.dumps(attendu, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: (v["lignes"], v["total_pondere"], v["statuts"]["signee"]) for k, v in attendu.items()}))
