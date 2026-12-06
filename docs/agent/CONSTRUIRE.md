# Construire la vidéo

`python wrap build donnees/candidatures.csv` : valide, calcule, écrit `remotion/wrap.props.json`, rend les 8 scènes (Remotion, 1 à 2 minutes par scène), monte les bruitages et un fond d'ambiance, mesure, écrit `sortie/wrap.mp4`, `sortie/rapport.md`, `sortie/post.txt`.
Essai rapide : `--apercu` (demi-taille). Première fois : `cd remotion && npm install` (et un navigateur est téléchargé par Remotion au premier rendu).
Si la commande dit « Données insuffisantes » : elle explique quoi renseigner (au moins 3 semaines de données ; avec moins de 3 mois, la scène des mois devient une scène des semaines ; sans 5 secteurs renseignés, la scène se rabat sur les types de contrat puis les mois : renseigner `secteur` donne un meilleur résultat). Remplir la colonne `secteur` (l'agent peut la déduire du nom de l'entreprise, à faire valider).
Lire `sortie/rapport.md` : contrôles automatiques (durée, niveau, crête, images noires). **Non contrôlé** : écoute, lisibilité des textes, téléphone ; le dire à la personne.

Voix IA : `--voix` annonce le coût (caractères envoyés à Gemini) et s'arrête ; ne relancer avec `--accepte-le-cout` qu'après l'accord explicite de la personne. La clé reste dans `.env`. Le rapport signale une prise plus longue que sa scène.
