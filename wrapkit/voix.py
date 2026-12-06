"""Voix IA facultative (jalon J7) : un texte par scène, lu par Gemini TTS. Coût et clé à la charge de la personne.
Requête Gemini TTS : POST /v1beta/interactions (voir la documentation Gemini)"""
from __future__ import annotations

import base64
import json
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional

MODELE_PAR_DEFAUT = "gemini-3.8-flash-tts"  # nom donné par la documentation ; modifiable avec GEMINI_TTS_MODEL
VOIX_PAR_DEFAUT = "Zephyr"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODELE_TEXTES = Path(__file__).resolve().parent.parent / "scenario" / "voix.fr.json"
UNITES = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze", "treize", "quatorze", "quinze", "seize"]
DIZAINES = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}


def _moins_de_cent(n: int) -> str:
    if n < 17:
        return UNITES[n]
    if n < 20:
        return "dix-" + UNITES[n - 10]
    if n >= 80:
        reste = n - 80
        return "quatre-vingts" if reste == 0 else "quatre-vingt-" + _moins_de_cent(reste)
    d, u = (n // 10) * 10, n % 10
    if d == 70:
        return "soixante-et-onze" if u == 1 else "soixante-" + _moins_de_cent(10 + u)
    if u == 0:
        return DIZAINES[d]
    return DIZAINES[d] + ("-et-un" if u == 1 else "-" + UNITES[u])


def en_lettres(n: int) -> str:
    """Entier de 0 à 99 999 en toutes lettres (français de France)."""
    if n < 0 or n > 99999:
        raise ValueError("nombre hors plage : %d" % n)
    if n >= 1000:
        m, reste = divmod(n, 1000)
        tete = "mille" if m == 1 else _centaines(m, True).replace("quatre-vingts", "quatre-vingt") + " mille"
        return tete if reste == 0 else tete + " " + _centaines(reste, False)
    return _centaines(n, False)


def _centaines(n: int, avant_mille: bool) -> str:
    if n < 100:
        return _moins_de_cent(n)
    c, reste = divmod(n, 100)
    tete = "cent" if c == 1 else UNITES[c] + (" cents" if reste == 0 and not avant_mille else " cent")
    return tete if reste == 0 else tete + " " + _moins_de_cent(reste)


def variables(props: dict) -> Dict[str, str]:
    mois, jours = props["mois"], props["jours"]
    pic = max(mois, key=lambda m: m["n"])
    jour = max(jours, key=lambda j: j["n"])
    st = props["statuts"]
    return {"total": en_lettres(props["total"]), "annee": en_lettres(props["annee"]), "pic": pic["long"].lower(), "pic_n": en_lettres(pic["n"]),
            "categorie_phrase": {"secteurs": "les secteurs où j'ai postulé", "contrats": "les types de contrat que j'ai visés", "mois": "mes mois les plus actifs"}[props["categorie"]],
            "secteur1": props["secteurs"][0]["nom"], "secteur1_n": en_lettres(props["secteurs"][0]["n"]), "entreprises": en_lettres(props["entreprisesN"]),
            "jour": jour["long"].capitalize(), "jour_n": en_lettres(jour["n"]), "sans_reponse": en_lettres(st["sansReponse"]), "refus": en_lettres(st["refus"]),
            "attente": en_lettres(st["attente"]), "opportunites": en_lettres(st["opportunites"]),
            "profil": " ".join(props["profil"]["nom"]).replace("' ", "'").lower(), "fin": props["signature"]["voix"]}


def textes(props: dict, modele: Optional[Path] = None) -> tuple:
    """(liste des 8 textes, style). Lève KeyError si un texte cite une variable inconnue."""
    m = json.loads(Path(modele or MODELE_TEXTES).read_text(encoding="utf-8"))
    v = variables(props)
    return [t.format(**v) for t in m["scenes"]], m["style"]


def annonce_cout(liste: List[str]) -> str:
    return "%d caractères en %d textes seront envoyés à l'API Gemini (facturation selon ton offre Google ; non estimée ici)." % (sum(len(t) for t in liste), len(liste))


def http_post(url: str, entetes: Dict[str, str], corps: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(corps).encode(), headers=entetes, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:  # noqa: S310 : URL fixe generativelanguage.googleapis.com
        return json.loads(r.read().decode("utf-8"))


def _audio(rep: dict) -> str:
    if rep.get("output_audio", {}).get("data"):
        return rep["output_audio"]["data"]
    for step in reversed(rep.get("steps", [])):
        for part in step.get("content", []):
            if part.get("type") == "audio" and part.get("data"):
                return part["data"]
    raise RuntimeError("réponse Gemini sans audio : %s" % str(rep)[:200])


def synthetiser(texte: str, style: str, cle: str, voix: str = VOIX_PAR_DEFAUT, modele: str = MODELE_PAR_DEFAUT, http: Callable = http_post) -> bytes:
    corps = {"model": modele,
             "input": [{"type": "user_input", "content": [{"type": "text", "text": texte, "annotations": [{"type": "speech_metadata", "style": style}]}]}],
             "response_format": {"type": "audio"},
             "generation_config": {"speech_config": [{"voice": voix}]}}
    return base64.b64decode(_audio(http(URL, {"x-goog-api-key": cle, "Content-Type": "application/json"}, corps)))


def generer(props: dict, dossier: Path, env: Dict[str, str], http: Callable = http_post) -> List[Path]:
    cle = env.get("GEMINI_API_KEY") or env.get("GOOGLE_AI") or ""
    if not cle:
        raise ValueError("GEMINI_API_KEY absente : l'écrire dans .env (jamais dans la commande)")
    liste, style = textes(props)
    dossier.mkdir(parents=True, exist_ok=True)
    out = []
    for n, t in enumerate(liste, 1):
        f = dossier / ("s%d.wav" % n)
        f.write_bytes(synthetiser(t, style, cle, env.get("GEMINI_TTS_VOICE", VOIX_PAR_DEFAUT), env.get("GEMINI_TTS_MODEL", MODELE_PAR_DEFAUT), http))
        (dossier / ("s%d.txt" % n)).write_text(t, encoding="utf-8")
        out.append(f)
    return out
