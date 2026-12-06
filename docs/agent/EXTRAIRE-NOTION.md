# Extraire une base Notion

1. La personne crée une intégration Notion, partage avec elle la base de suivi (une seule page ou base : le jeton ne voit que ce qui est partagé) et met le jeton dans `.env` : `NOTION_TOKEN=...`. Ne jamais le demander dans le chat ni l'afficher.
2. Copier `schema/notion.map.exemple.json` vers `ma-carte.json` et mettre les noms exacts des propriétés de sa base (`date`, `entreprise`, `statut` obligatoires).
3. `python wrap notion <source_id> --map ma-carte.json` écrit `donnees/candidatures.csv`. L'API interrogée est celle des sources de données (`POST /v1/data_sources/{id}/query`, vérifiée dans la documentation) ; l'identifiant de la source de données se trouve dans les détails de la base. Version de l'API : variable `NOTION_VERSION` (défaut `2026-03-11`).
4. Si un nom de propriété est faux, la commande liste les propriétés trouvées. Si un statut n'est pas reconnu, `python wrap check` propose la correction ou on l'ajoute à `statuts.map.json`.
Non vérifié : l'extraction n'a été testée qu'avec un faux serveur, pas sur un vrai espace Notion.
