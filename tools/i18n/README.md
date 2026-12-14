# Langues de départ de Bobo English

Le jeu est écrit en français. `index.html` contient un petit moteur (`runtime.js`) et un dictionnaire
(`window.BOBO_I18N`) : pour l'espagnol, le portugais (Brésil), l'arabe, le chinois simplifié et le thaï,
chaque texte français connu est remplacé à l'écran et Bobo parle dans la langue choisie.
L'anglais (ce que l'enfant apprend) n'est jamais traduit.

- La langue se choisit sur l'écran « Qui joue? » et dans la Zone parents (réglage pour toute l'appli).
  Au tout premier lancement, la langue de l'appareil est utilisée si elle fait partie des 6 langues.
- `keys.json` : la liste des textes français (le numéro d'une ligne = sa place dans cette liste ; ne jamais réordonner).
- `tr/*.tsv` : les traductions, `numéro<TAB>es<TAB>pt<TAB>ar<TAB>zh<TAB>th` (`-` = ne pas traduire).
  `{}` = valeur insérée dans l'ordre ; `{0}`, `{1}`… = valeur choisie (pour changer l'ordre ou ignorer un pluriel).
- `fix.tsv` et les fichiers suivants remplacent les lignes précédentes.

## Mettre à jour une traduction
1. Modifier ou ajouter la ligne dans un fichier `tr/*.tsv` (un nouveau texte : l'ajouter aussi à la fin de `keys.json`).
2. `python3 build_dict.py` (vérifie les {} et produit `dict.js`).
3. `python3 update_dict.py ../../index.html`.

## Vérifier qu'il ne reste pas de français
`python3 crawl.py <index.html absolu> es 150 sortie.json` puis `python3 leftover2.py sortie.json`.
