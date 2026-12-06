"""Commande `wrap` : pour l'instant `wrap check <candidatures.csv> [--map f] [--json]`.
Codes de sortie : 0 valide, 1 erreurs de données, 2 usage ou fichier illisible."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from wrapkit.props import construire
from wrapkit.stats import calculer
from wrapkit.valider import valider_fichier

MAX_AFFICHES = 5


def _texte(rep, chemin: Path) -> str:
    r = rep.resume()
    out = ["Fichier : %s" % chemin,
           "Lignes lues : %d, valides : %d, total pondéré : %d" % (r["lignes_lues"], r["lignes_valides"], r["total_pondere"]),
           "Période : %s à %s, %d entreprises" % (r["premiere_date"] or "-", r["derniere_date"] or "-", r["entreprises"]),
           "Statuts : " + ", ".join("%s %d" % (k, v) for k, v in r["statuts"].items())]
    for titre, items in (("ERREUR", rep.erreurs), ("Avertissement", rep.avertissements)):
        groupes = {}
        for n, code, msg in items:
            groupes.setdefault(code, []).append((n, msg))
        for code, liste in groupes.items():
            for n, msg in liste[:MAX_AFFICHES]:
                out.append("%s ligne %d [%s] : %s" % (titre, n, code, msg))
            if len(liste) > MAX_AFFICHES:
                out.append("%s [%s] : et %d autres lignes" % (titre, code, len(liste) - MAX_AFFICHES))
    out.append("RÉSULTAT : " + ("valide" if rep.valide else "INVALIDE, corriger les erreurs ci-dessus"))
    return "\n".join(out)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="wrap")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="valider un candidatures.csv")
    c.add_argument("fichier", type=Path)
    c.add_argument("--map", type=Path, default=None, help="statuts.map.json personnalisé")
    c.add_argument("--json", action="store_true", help="sortie lisible par une machine")
    s = sub.add_parser("stats", help="valider puis calculer stats.json")
    s.add_argument("fichier", type=Path)
    s.add_argument("--sortie", type=Path, default=Path("sortie/stats.json"))
    s.add_argument("--map", type=Path, default=None)
    q = sub.add_parser("props", help="valider, calculer puis écrire remotion/wrap.props.json")
    q.add_argument("fichier", type=Path)
    q.add_argument("--sortie", type=Path, default=Path("remotion/wrap.props.json"))
    q.add_argument("--map", type=Path, default=None)
    q.add_argument("--sources", default="")
    b = sub.add_parser("build", help="vidéo complète : valider, calculer, rendre, monter, rapport")
    b.add_argument("fichier", type=Path)
    b.add_argument("--sortie", type=Path, default=Path("sortie"))
    b.add_argument("--apercu", action="store_true", help="rendu à demi-taille, pour essayer vite")
    b.add_argument("--sans-fond", action="store_true")
    b.add_argument("--voix", action="store_true", help="voix IA (Gemini) : clé GEMINI_API_KEY dans .env, coût annoncé avant")
    b.add_argument("--accepte-le-cout", action="store_true", help="confirme l'appel payant de la voix")
    b.add_argument("--logos", action="store_true", help="logos d'entreprises (Simple Icons, téléchargés ; marques non vérifiées)")
    b.add_argument("--sources", default="", help="logos de source affichés, par exemple gmail,notion (défaut : aucun)")
    b.add_argument("--map", type=Path, default=None)
    n = sub.add_parser("notion", help="extraire une base Notion vers un CSV (NOTION_TOKEN dans .env)")
    n.add_argument("source_id", help="identifiant de la source de données Notion")
    n.add_argument("--map", type=Path, required=True, help="correspondance colonnes -> propriétés (voir schema/notion.map.exemple.json)")
    n.add_argument("--sortie", type=Path, default=Path("donnees/candidatures.csv"))
    g = sub.add_parser("assembler", help="assembler les lots d'un agent en candidatures.csv")
    g.add_argument("dossier", type=Path, nargs="?", default=Path("donnees/brut"))
    g.add_argument("--sortie", type=Path, default=Path("donnees/candidatures.csv"))
    lg = sub.add_parser("logos", help="lister (ou télécharger) les logos d'entreprises disponibles pour un CSV")
    lg.add_argument("fichier", type=Path)
    lg.add_argument("--telecharger", action="store_true", help="télécharge les SVG trouvés dans remotion/public/wrap/logos (réseau)")
    sub.add_parser("init", help="créer donnees/ et un modèle de candidatures.csv")
    sub.add_parser("doctor", help="vérifier que les outils sont installés")
    a = p.parse_args(argv)
    if a.cmd == "notion":
        from extract.notion import extraire
        try:
            n = extraire(a.source_id, {k: v for k, v in json.loads(a.map.read_text(encoding="utf-8")).items() if not k.startswith("_")}, a.sortie)
        except (ValueError, KeyError, OSError) as e:
            print("Échec : %s" % e, file=sys.stderr)
            return 1
        print("%d lignes écrites dans %s" % (n, a.sortie))
        return 0
    if a.cmd == "assembler":
        from wrapkit.assembler import assembler
        r = assembler(a.dossier, a.sortie)
        for p in r["problemes"]:
            print("PROBLÈME : " + p, file=sys.stderr)
        print("%d lignes écrites dans %s (%d doublons de preuve ignorés)" % (r["lignes"], a.sortie, r["doublons_de_preuve"]))
        return 1 if r["problemes"] or not r["lignes"] else 0
    if a.cmd == "logos":
        from wrapkit.logos import correspondances, telecharger
        rep = valider_fichier(a.fichier)
        if not rep.valide:
            print(_texte(rep, a.fichier), file=sys.stderr)
            return 1
        noms = [n for n, _ in calculer(rep.lignes)["toutes_entreprises"]]
        corr = correspondances(noms)
        for nom, (s, titre) in corr.items():
            print("%s -> %s (Simple Icons)" % (nom, titre))
        print("%d entreprises sur %d ont un logo (correspondance exacte). Marques : droits de publication non vérifiés." % (len(corr), len(noms)))
        if a.telecharger:
            ok = telecharger(corr, Path(__file__).resolve().parent.parent / "remotion" / "public" / "wrap" / "logos")
            print("%d logos téléchargés ou déjà présents" % len(ok))
        return 0
    if a.cmd == "init":
        import shutil
        racine = Path(__file__).resolve().parent.parent
        Path("donnees/brut").mkdir(parents=True, exist_ok=True)
        cible = Path("donnees/candidatures.csv")
        if cible.exists():
            print("donnees/candidatures.csv existe déjà : non modifié")
        else:
            shutil.copy(racine / "exemples" / "petit.csv", cible)
            print("modèle copié dans donnees/candidatures.csv (données fictives : à remplacer)")
        if not Path(".env").exists() and (racine / ".env.example").exists():
            shutil.copy(racine / ".env.example", ".env")
            print(".env créé à partir de .env.example (à remplir, jamais versionné)")
        return 0
    if a.cmd == "doctor":
        from wrapkit.build import verifier_outils
        manque = verifier_outils()
        print("Tout est prêt." if not manque else "Manque : " + ", ".join(manque))
        return 1 if manque else 0
    if a.cmd == "build":
        from wrapkit.build import construire_tout, verifier_outils
        manque = verifier_outils()
        if manque:
            print("Outils manquants : " + ", ".join(manque), file=sys.stderr)
            return 2
        try:
            res = construire_tout(a.fichier, a.sortie, a.apercu, a.map, not a.sans_fond, [x for x in a.sources.split(",") if x], a.voix, a.accepte_le_cout, a.logos)
        except (ValueError, RuntimeError, FileNotFoundError) as e:
            print("Échec : %s" % e, file=sys.stderr)
            return 1
        print("Vidéo : %s" % res["video"])
        for nom, ok, detail in res["controles"]:
            print("[%s] %s : %s" % ("ok" if ok else "ÉCHEC", nom, detail))
        return 0 if all(r[1] for r in res["controles"]) else 1
    if not a.fichier.is_file():
        print("Fichier introuvable : %s" % a.fichier, file=sys.stderr)
        return 2
    rep = valider_fichier(a.fichier, a.map)
    if a.cmd == "stats":
        if not rep.valide:
            print(_texte(rep, a.fichier), file=sys.stderr)
            return 1
        st = calculer(rep.lignes)
        a.sortie.parent.mkdir(parents=True, exist_ok=True)
        a.sortie.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
        print("stats.json écrit : %s (total %d, %d entreprises)" % (a.sortie, st["total"], st["entreprises"]))
        return 0
    if a.cmd == "props":
        if not rep.valide:
            print(_texte(rep, a.fichier), file=sys.stderr)
            return 1
        try:
            st = calculer(rep.lignes)
            props = construire(st, sources=[x for x in a.sources.split(",") if x])
        except ValueError as e:
            print("Données insuffisantes : %s" % e, file=sys.stderr)
            return 1
        a.sortie.parent.mkdir(parents=True, exist_ok=True)
        a.sortie.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
        pub = a.sortie.parent / "public" / "wrap"
        pub.mkdir(parents=True, exist_ok=True)
        (pub / "entreprises.json").write_text(json.dumps(st["toutes_entreprises"], ensure_ascii=False), encoding="utf-8")
        (pub / "logos.json").write_text("{}", encoding="utf-8")  # résolution des logos : à venir, repli en texte
        print("props écrites : %s (+ entreprises.json, logos.json)" % a.sortie)
        return 0
    if a.json:
        print(json.dumps({"valide": rep.valide, "resume": rep.resume(), "erreurs": rep.erreurs, "avertissements": rep.avertissements}, ensure_ascii=False))
    else:
        print(_texte(rep, a.fichier))
    return 0 if rep.valide else 1


if __name__ == "__main__":
    sys.exit(main())
