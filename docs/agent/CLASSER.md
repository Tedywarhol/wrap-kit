# Classer un message : grille

Chaque candidature = un objet : `date` (envoi, AAAA-MM-JJ), `entreprise`, `statut`, `preuve` (identifiant du message le plus décisif), `confiance`, et si connus `secteur`, `type_contrat`, `date_reponse`, `nb_candidatures`.

| Statut | Quand | Indices typiques |
| --- | --- | --- |
| `sans_reponse` | candidature envoyée, rien reçu depuis plus de 30 jours | seul le message envoyé existe |
| `attente` | envoyée, moins de 30 jours ou accusé de réception reçu | « votre candidature a bien été reçue » |
| `refus` | refus explicite | « nous avons le regret », « ne retenons pas », « poursuivons avec d'autres profils » |
| `entretien` | l'entreprise propose ou fixe un échange | « disponible pour un échange », invitation calendrier |
| `proposition` | offre ou promesse d'embauche écrite | « nous avons le plaisir de vous proposer » |
| `signee` | contrat accepté ou signé, confirmé par la personne | à confirmer avec elle, jamais déduit seul |

**Confiance** : `haute` (message explicite), `moyenne` (déduit d'indices), `basse` (supposé : à montrer à la personne en premier).
**Cas ambigus** : newsletter ou alerte emploi ≠ candidature ; une réponse automatique « nous reviendrons vers vous » reste `attente` ; une entreprise inconnue s'écrit `À identifier` (jamais fusionnée avec une autre).
**Règle d'or** : ne jamais passer à `signee` ou `proposition` sans une preuve et sans l'accord de la personne.

Exemple de lot : `[{"date":"2026-03-14","entreprise":"Atelier Lumen","statut":"refus","preuve":"msg-18f3a","confiance":"haute","secteur":"Conseil"}]`
