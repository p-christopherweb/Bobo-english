# Studio de vidéos loufoques

Dessins animés 2D en anglais, 1080p, 10 min minimum, un sujet absurde par vidéo.
Personnages originaux (ne pas copier la chaîne « TOI »).

1. `bash setup.sh` : installe voix, polices et sons (tout vient d'apt, PyPI et npm).
2. Écrire `studio/epN.txt` (1850 à 1900 mots, 75 à 90 plans ; `time` doit donner au moins 10:03).
3. Depuis `studio/`, avec `../venv/bin/python make.py <mode> epN` :
   - `check` : syntaxe et nombre de mots
   - `time` : fabrique les voix et donne la durée
   - `sheet` : durée et planches `work/epN/sheet*.png`, à regarder avant le rendu
   - `vsheet` : planches de la version 9:16
   - `render` : 16:9, `work/epN/epN.mp4` et `epN.srt` (environ 8 min de calcul)
   - `vrender` : 9:16 avec titre et sous-titres incrustés, `work/epN/epN_9x16.mp4`

Le script commence par `#title TITRE` (affiché en haut du 9:16).

Livraison : dossier « Videos loufoques » avec « YouTube 16-9 » et « Reseaux 9-16 ».

Un plan par ligne : `décor.moment | caméra | acteurs et objets | N: texte // zef: réplique | bruitage@secondes`

- Un texte `_3` = silence de 3 s ; `-` = même décor ou mêmes acteurs ; `#music style` change la musique.
- Listes valides : `CAST` et `p_*` dans `draw.py`, `POSES`, `MOODS`, `FX` et `VO` (voix) dans `engine.py`,
  décors dans `bgs.py`, `ST` et `FXS` dans `sound.py`.
- Objets : `e:🧀` (emoji), `p:board a="TEXTE"`. Positions : x de -960 à 960, y négatif vers le haut, `>300` déplacement.
- Dessiner le meuble avant le personnage assis. `type` et `sit` assoient le personnage. Mettre `wide!` si un objet doit rester visible.
- Contrôler : durée >= 10:00, -14 LUFS, crête <= -1 dBTP, planches, puis captures du MP4 final.

## Sujets déjà faits
1. The Town Where Walking Forward Is Illegal
2. What If Cats Were Your Boss?
3. What If Gravity Took Tuesdays Off?
4. The City Where Sitting Is Illegal
5. What If You Could Buy Time?
6. The Country Where Socks Are Money
7. The Town Where Nobody Can Lie
8. What If Your Shadow Quit?
9. What If Kids Ruled the World?
