# État de wrap-kit

Kit pour produire un « Wrap » vidéo vertical (type Wrapped) de sa recherche d'emploi à partir d'un fichier CSV de candidatures.

## Fait
- Contrat de données (`docs/CSV.md`), validateur `wrap check`, carte de statuts, jeux d'exemple fictifs dans `exemples/`.
- Calcul des statistiques (`wrap stats`), props Remotion (`wrap props`), huit scènes pilotées par les données.
- Sons (bruitages synthétisés, banque CC0), fond d'ambiance, voix IA facultative (Gemini TTS, coût et clé à la charge de la personne), sous-titres facultatifs.
- `wrap build` (valide, calcule, rend, monte, mesure), `wrap doctor`, `wrap init`, extracteur Notion, assemblage par agent, consignes pour agents (`AGENTS.md`, `docs/agent/`).
- Logos d'entreprises en option (`--logos`).

## Limites connues
- Jeux testés : fictifs seulement dans ce dépôt. Écoute, lecture sur téléphone et lecture à froid du README : non faits.
- Au moins 3 semaines de données ; replis si peu de secteurs (types de contrat, puis mois).
- Aucun contrôle automatique des textes qui débordent : regarder les scènes.
- Remotion : gratuit pour particulier ou équipe de 3 au plus, licence entreprise au-delà.
- Droits des marques des logos non vérifiés.
