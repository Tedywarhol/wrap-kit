# Extraire les candidatures depuis Gmail (protocole pour agent)

Lecture seule : recherche et lecture de messages. Interdit : envoyer, supprimer, archiver, étiqueter.

1. **Cadre** : demander la date de début (par exemple le 1er janvier) et l'adresse de la boîte à lire. Créer `donnees/brut/`.
2. **Requêtes larges, une famille à la fois** : accusés de réception de candidature, refus, propositions d'entretien, offres, messages de plateformes d'emploi, messages envoyés avec une candidature. Utiliser la recherche de fils du connecteur avec la date de début ; reprendre les mots courants de la langue de la personne.
3. **Minimum de données** : garder expéditeur, date, objet et extrait. Lire le message entier seulement pour un cas ambigu.
4. **Un lot = un fichier** : dès qu'une famille de requêtes est lue (ou tous les 40 messages), écrire `donnees/brut/lot-NNN.json` (liste d'objets, voir `CLASSER.md`). Ne pas garder les messages en mémoire : après l'écriture, passer au lot suivant. Une coupure se reprend au dernier lot écrit.
5. **Rattacher** chaque message à une candidature : même entreprise et même poste = même ligne ; un refus ou un entretien met à jour le statut de la ligne existante (mettre la `preuve` la plus décisive).
6. **Assembler** : `python wrap assembler` écrit `donnees/candidatures.csv` et signale les lots illisibles.
7. **Valider** : `python wrap check donnees/candidatures.csv`, puis montrer les totaux et 10 lignes (les plus incertaines d'abord).
8. Aucun contenu de message dans ta réponse finale ni dans les fichiers versionnés.
