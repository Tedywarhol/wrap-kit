# Dépanner

- `wrap doctor` liste ce qui manque : `node`, `npx`, `ffmpeg`, `ffprobe`, paquets Python `numpy` et `scipy` (`pip install numpy scipy`), `remotion/node_modules` (`cd remotion && npm install`).
- Rendu qui échoue : relancer avec `--apercu`, lire le message (les 400 derniers caractères de Remotion sont affichés). Vérifier `remotion/wrap.props.json` (écrit par `wrap build`).
- « statut inconnu » : ajouter le mot dans `schema/statuts.map.json` (copie personnelle avec `--map`) ou corriger le CSV.
- Niveau sonore hors plage : le rapport le dit ; ne pas contourner, relancer le montage.
- Jamais d'action destructive pour réparer (suppression de fichiers de la personne, envoi de messages).
