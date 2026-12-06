# Brancher un agent et ses sources

Tous les agents lisent `AGENTS.md` à la racine (vérifié dans leur documentation : OpenCode, Cline, Codex ; Claude Code lit `CLAUDE.md`, qui renvoie vers `AGENTS.md`). Codex limite par défaut ce fichier à 32 Kio : il reste court, les détails sont dans `docs/agent/`.

## Gmail
- **Claude Code** : connecter Gmail dans les connecteurs de claude.ai, rien à configurer dans le dépôt. Outils attendus : recherche de fils, lecture de message.
- **Codex** : déclarer un serveur MCP Gmail dans `~/.codex/config.toml`, section `[mcp_servers.<nom>]`, ou `codex mcp add`.
- **Cline** : `cline mcp add <nom> ...`. **OpenCode** : section `mcp` de sa configuration.
- **Non vérifié** : qu'un serveur MCP Gmail précis existe et fonctionne pour Codex, Cline et OpenCode. Essayer, et en cas d'échec passer par un export (Google Takeout) ou un CSV fait à la main.

## Notion
`NOTION_TOKEN` dans `.env` (jeton d'une intégration limitée à la page ou base de suivi). Voir `EXTRAIRE-NOTION.md`.

## Confidentialité
Avec un agent, des extraits de la boîte mail passent par le fournisseur de son modèle. Le protocole se limite aux expéditeurs, dates, objets et extraits. Le mode « CSV rempli à la main » n'envoie rien à personne : le dire à la personne avant de commencer.
