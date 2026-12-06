# Contrat de données : `candidatures.csv`

Un fichier CSV encodé en UTF-8 (« CSV UTF-8 » dans Excel), séparateur virgule ou point-virgule, une ligne = une candidature (ou un groupe, voir `nb_candidatures`). Modèle prêt à remplir : `exemples/petit.csv`.

## Colonnes
| Colonne | Obligatoire | Format | Exemple |
| --- | --- | --- | --- |
| `date` | oui | `AAAA-MM-JJ`, entre 2000-01-01 et aujourd'hui | `2026-03-14` |
| `entreprise` | oui | texte non vide | `Atelier Lumen` |
| `statut` | oui | un statut du tableau ci-dessous, ou un synonyme de `schema/statuts.map.json` | `refus` |
| `secteur` | non | texte libre, vide si inconnu | `Conseil` |
| `type_contrat` | non | texte libre | `CDI` |
| `nb_candidatures` | non | entier de 1 ou plus, vide = 1 | `3` |
| `date_reponse` | non | `AAAA-MM-JJ`, jamais avant `date` | `2026-03-20` |
| `preuve` | non | identifiant du message ou du lien qui prouve la ligne | `msg-18f3a` |
| `confiance` | non | `haute`, `moyenne` ou `basse` (utile quand un agent a classé la ligne) | `moyenne` |

Les noms de colonnes sont insensibles aux accents et aux majuscules ; quelques alias sont acceptés (`company`, `status`, `sector`, `contract`, `reply_date`…, voir la carte). Les colonnes inconnues sont ignorées avec un avertissement.

## Statuts
| Statut | Sens | Exemples de mots acceptés |
| --- | --- | --- |
| `sans_reponse` | aucune réponse | sans réponse, silence, no reply |
| `attente` | envoyée, réponse pas encore arrivée | en attente, envoyée, postulé, accusé de réception |
| `refus` | refus reçu | refus, refusée, rejeté, rejected |
| `entretien` | échange ou entretien obtenu | entretien, opportunité, call, interview |
| `proposition` | offre reçue | proposition, offre, offer |
| `signee` | contrat accepté ou signé | signée, embauché, hired |

Ajouter ses propres mots : modifier une copie de `schema/statuts.map.json` et passer `--map ma-carte.json`.

## Règles de validation (`python wrap check fichier.csv`)
Erreurs (le fichier est refusé) : colonne obligatoire absente, date illisible ou hors plage, `date_reponse` illisible, statut inconnu (avec une suggestion), `nb_candidatures` invalide, entreprise vide, confiance invalide, fichier vide ou pas en UTF-8.
Avertissements (le fichier passe) : `date_reponse` avant `date` (ignorée), colonne ignorée, moins de 10 lignes, doublon (même entreprise, même date, même statut : fusionné au calcul).
Codes de sortie : 0 valide, 1 erreurs de données, 2 fichier introuvable. Option `--json` pour une sortie lisible par une machine.

## Jeux d'exemple (entreprises inventées)
`exemples/petit.csv` (40 lignes), `moyen.csv` (300 lignes et 2 doublons), `sans-signature.csv` (120 lignes, aucune signature). Valeurs attendues dans `exemples/attendu.json`. Régénérer : `python exemples/generer.py`.
