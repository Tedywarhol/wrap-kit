# wrap-kit

Fabrique ton « Wrap » de recherche d'emploi : une vidéo verticale, un rapport de contrôle et le texte du post, à partir de tes candidatures.

![Les huit scènes d'un Wrap, générées avec un jeu de données fictif](docs/images/apercu-scenes.png)

*Les huit scènes de la vidéo, ici avec le jeu fictif `exemples/moyen.csv`. Les chiffres, les mois, les secteurs, le jour record et la scène finale s'adaptent à tes données.*

## Comment ça marche
<p><img src="docs/images/carrousel/diapo-01.png" width="19%" alt="Diapositive 1 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-02.png" width="19%" alt="Diapositive 2 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-03.png" width="19%" alt="Diapositive 3 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-04.png" width="19%" alt="Diapositive 4 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-05.png" width="19%" alt="Diapositive 5 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-06.png" width="19%" alt="Diapositive 6 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-07.png" width="19%" alt="Diapositive 7 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-08.png" width="19%" alt="Diapositive 8 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-09.png" width="19%" alt="Diapositive 9 sur 10 : comment fonctionne le kit"><img src="docs/images/carrousel/diapo-10.png" width="19%" alt="Diapositive 10 sur 10 : comment fonctionne le kit"></p>

*Les dix diapositives du carrousel, de la collecte des candidatures à la vidéo finale (chiffres d'exemple fictifs).*

1. Tes candidatures sont dans un CSV (à la main, depuis Notion, ou classées par un agent IA depuis Gmail).
2. `wrap check` valide le fichier, `wrap stats` calcule les chiffres, `wrap props` écrit `remotion/wrap.props.json`.
3. Remotion rend huit scènes pilotées par ces données ; `wrap build` les monte avec les bruitages (et la voix IA si tu la demandes), mesure le son et écrit le rapport.

## Démarrer en 5 lignes
1. `python wrap doctor` : vérifie les outils (Python 3.9+, node, ffmpeg ; `pip install numpy scipy` ; `cd remotion && npm install`).
2. Copie `exemples/petit.csv` vers `donnees/candidatures.csv` et remplis-le avec tes candidatures (format : `docs/CSV.md`), ou fais-le produire par ton agent IA (ci-dessous).
3. `python wrap check donnees/candidatures.csv` : valide le fichier, explique chaque erreur.
4. `python wrap build donnees/candidatures.csv` (ajoute `--apercu` pour un essai rapide) : écrit `sortie/wrap.mp4`, `sortie/rapport.md` et `sortie/post.txt`.
5. Regarde et écoute la vidéo : les contrôles automatiques ne remplacent ni l'écoute ni le téléphone.

## Avec un agent IA (Claude Code, Codex, OpenCode, Cline)
Ouvre ce dossier dans ton agent et dis « fais mon Wrap » : il lit `AGENTS.md`. Il peut lire Gmail (connecteur ou serveur MCP) ou ta base Notion, classer tes candidatures, produire `donnees/candidatures.csv`, puis lancer la commande. Détails : `docs/agent/`.
**Confidentialité** : avec un agent, des extraits de ta boîte mail passent par le fournisseur de son modèle. Avec un CSV rempli à la main, rien n'est envoyé à personne. `donnees/`, `.env` et `sortie/` ne sont jamais versionnés.

## Ce que la vidéo s'adapte à tes données
Titres et chiffres, mois présents, cinq premiers secteurs, jour record, nombre de points (un point peut valoir plusieurs candidatures au-delà de 600), scène finale (signature, sinon opportunités, sinon « pas encore »), profil (voir `scenario/profils.json`), textes (`scenario/textes.fr.json`).
**Limites actuelles** : il faut au moins 3 semaines de données (moins de 3 mois : la scène des mois devient une scène des semaines) ; la scène « secteurs » se rabat sur les types de contrat, puis sur les mois les plus actifs, si moins de 5 secteurs sont renseignés ; logos d'entreprises seulement avec `--logos` (Simple Icons, correspondance exacte, téléchargés ; `wrap logos fichier.csv` liste sans rien télécharger ; droits de publication des marques non vérifiés), noms en texte sinon ; voix IA facultative (non testée avec une vraie clé ; sous-titres brûlés dans la vidéo, minutage approximatif proportionnel aux lettres) ; français seulement ; la vidéo a été vérifiée sur des jeux fictifs, pas sur de nombreux cas réels.

## Voix IA (facultative)
`python wrap build donnees/candidatures.csv --voix` : une voix lit un texte par scène (`scenario/voix.fr.json`, nombres écrits en lettres). Il faut une clé `GEMINI_API_KEY` dans `.env`. La commande annonce le volume de texte envoyé puis exige `--accepte-le-cout` : la facturation dépend de ton offre Google. La voix est générée par IA : le texte du post le dit automatiquement. Appel testé avec une réponse simulée seulement.

## Fichiers utiles
`docs/CSV.md` (le format) · `schema/statuts.map.json` (tes mots pour les statuts) · `scenario/` (textes, profils, post) · `exemples/` (jeux fictifs) · `docs/ETAT.md` (où en est le projet) · `docs/agent/` (pour les agents).
Tests : `python -m unittest discover -s tests`.
Licence du code : MIT (fichier `LICENSE`). Licences des éléments inclus : polices Unbounded (OFL), sons Kenney (CC0, `sons/kenney-interface/License.txt`), bruitages créés par code. Remotion (moteur de rendu, installé par `npm install`) est gratuit pour un particulier (usage personnel ou commercial), pour une équipe de 3 personnes au plus et pour les associations ; une organisation de 4 personnes ou plus doit prendre une licence entreprise (source : remotion.dev/docs/license/faq, relue le 2026-12-06). Un service en ligne qui lance des rendus pour d'autres relève d'une autre catégorie de licence : à demander à Remotion avant de le proposer.

## Contribuer
Le code est ouvert : modifie-le, améliore-le, adapte les scènes, les textes ou les couleurs à ta façon, et ouvre une *issue* ou une *pull request*. Les idées bienvenues : thèmes et palettes au choix, autres langues, nouveaux profils, essai réel de l'extraction Gmail. Pense à ne jamais publier tes données personnelles : `donnees/`, `.env` et `sortie/` sont ignorés par Git.
