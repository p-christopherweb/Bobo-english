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

## Audit des langues (2026.12.16)
- `pre2.py index.html sortie.html` : corrections du code demandées par l'audit (boutons Rejouer/Reprendre/Chansons, prérequis des examens assemblés morceau par morceau, pluriels selon la langue avec `plr`, carte à jouer ≠ carte géographique, « voix de l’appareil », message quand la langue n'a pas de voix, tableau de correction à 390 px, jours de la semaine, dates isolées en arabe).
- `tr/rev1.tsv` : corrections du relecteur (fichier Excel) ; `=` garde la traduction précédente. `tr/z01.tsv` : clés ajoutées par l'audit, pluriels es/pt et compteurs arabes.
- Syntaxe des pluriels dans les traductions : `{0|singulier|pluriel}` (choisit selon le nombre du paramètre 0 ; 1 = singulier).
- `update_html.py index.html dict.js runtime.js [sortie]` : remplace seulement le dictionnaire et le moteur dans une page déjà traduite.
- Tests : `test_i18n.py index.html keys.json` (traductions manquantes, paramètres, fragments assemblés, compteurs 0/1/2/3/11/27, ni « Windows » ni 🇫🇷 ajoutés) ; `flows.py index.html <langue> <largeur> <dossier>` (parcours complet d'un enfant de 6 ans puis du parent, profil temporaire supprimé à la fin) ; `analyze.py dossier/*.json` (français resté à l'écran, voix utilisées).

## Retouches 2026.12.19
- Boutons retour : l'aide dans la langue de départ (Jeux, Accueil, Carte, Arrêter…) est affichée sous l'anglais (elle était cachée par le CSS).
- Anciens examens : les noms précédés d'un emoji (« 🏘️ La place du bonjour ») sont traduits à l'affichage ; les notes ne changent pas. Test : `test_oldexams.py`.
- Difficulté : une seule phrase traduite avec le nombre ; arabe avec la règle 1 / 2 / 3-10 / 11+ (syntaxe `{0|un|deux|quelques|beaucoup}`, `#` = le nombre).
- Arabe : l'anglais entre « » est isolé (LRI…PDI) pour que « I am… » ne s'inverse pas.
- Chinois : symboles « » rétablis comme dans la relecture (ids 878, 1786).
- Zone parents : « ▶ Tester » de la voix de la langue de départ teste vraiment cette voix (il faisait parler la voix anglaise). Test : `test_novoice.py` (voix du PC Windows reproduites : seulement anglais et français).

## Retouche 2026.12.19b
- Difficulté : le suffixe entre parenthèses (selon son âge / plus facile / montée grâce aux examens ou par toi) est traduit séparément ; arabe « (ترتفع بالاختبارات أو بقرار منك) ». Test : `test_difficulte.py`.

## Validation mobile 2026.12.20
- `mobile.py <url> <langue> <largeur> <dossier>` (servir le dossier en http, ex. `python3 -m http.server`) : écrans, débordements, retours, changement de joueur, rechargement, doubles/triples tapes comparées à une partie en simple tape.
- Corrigé : la 2e tape d’un double tap tombait sur l’écran suivant (ex. « Autres jeux » ouvrait un jeu tout seul) → clics ignorés 400 ms après un changement d’écran. Champs courriel / mot de passe / fichier de la Zone parents agrandis (44 px).
- 2026.12.20 (suite) : la garde ne bloque que la tape qui suit de moins de 350 ms celle qui a changé l’écran ; réponses validées une seule fois (examens ×3, « Passer », fin d’histoire, quiz du monde 3D). Test : `test_double.py` (le quiz 3D se teste sur une copie instrumentée).

## 2026.12.21 : sans micro
- Aucune reconnaissance vocale, aucun enregistrement, aucun test ni réglage du micro. « Écoute et répète » : Bobo dit le mot, l’enfant le répète à voix haute puis touche « I said it! » → « Good practice! » (pratique orale non évaluée).
- Examens : les questions au micro deviennent « 👂 Écoute et choisis la phrase » (même nombre, notées automatiquement). Anciens examens et notes inchangés.
- Zone parents : « Bonnes réponses aux exercices » / « Pratique orale non évaluée » ; ancien compteur « reconnus au micro (avant le 21 déc. 2026) » gardé s’il existe.
- Test : `test_sansmicro.py` (copie instrumentée, espionne getUserMedia / SpeechRecognition / MediaRecorder).

## 2026.12.21b
- Statistiques parentales : les jeux du village, de l’espace (planètes, verbes irréguliers, comète) comptent la partie terminée, les bonnes réponses, les erreurs et les « Je l’ai dit! » (une seule fois chacun) ; le quiz du monde 3D compte sa bonne réponse. Historique : nom de la maison / planète.
- « À réviser ensuite » : mot + phrase + traduction (ex. name — « My name is Bobo. » (Je m’appelle Bobo.)), plus de « () » vide ; la phrase de l’examen est gardée à la correction.
- Tests : `test_stats.py` (scénario du testeur), `test_stats_space.py`.
