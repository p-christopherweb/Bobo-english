# Bobo English — Avancement

## Organisation du travail
- `main` = version familiale en ligne (GitHub Pages), utilisée tous les jours par les enfants. **On n'y pousse rien de commercial sans l'accord de Chris.**
- `commercial` = préparation de la version Google Play. Tout y est réversible.
- L'édition commerciale ne s'active **que** avec `?edition=commercial` dans l'adresse, ou `window.BOBO_EDITION='commercial'` dans l'app Android. `?edition=family` revient à la normale.

## 12 décembre 2026 — Audit et premier lot P0
**Fait**
- Audit complet : `PROJECT_AUDIT.md` (état, risques, préparation ≈ 35 %, calendrier), `ROADMAP.md`, `MONETIZATION.md`, `SECURITY.md`, `COST_ANALYSIS.md`, `RELEASE_CHECKLIST.md`.
- Édition commerciale ajoutée dans `index.html` (bloc « ÉDITION COMMERCIALE »), sans effet sur l'édition familiale :
  - partie gratuite : monde 1 de l'île seulement (réduit de 3 à 1 le 13 déc. à la demande de Chris) ; tout le reste demande Premium ;
  - écran « demande à un adulte » pour l'enfant, sans pression ;
  - contrôle parental renforcé (addition écrite en lettres) pour la zone parents et la page Premium ;
  - page Premium avec prix mensuel et annuel, total facturé, renouvellement et « Restaurer » ; le paiement réel attend l'app Android ;
  - droits Premium lus depuis `window.BoboBilling` (RevenueCat plus tard), cache hors ligne de 7 jours maximum ;
  - aucune clé ElevenLabs utilisée en édition commerciale ; lecture des voix pré-générées `audio/manifest.json`.
- `tools/build_audio.py` : simulation des voix à générer (environ 16 000 caractères repérés, environ 1,60 USD) et génération quand une clé est fournie.

**Testé (Playwright, navigateur sans écran)**
- Édition familiale : aucun changement (onglets, niveaux, examens).
- Édition commerciale : le niveau 3 affiche l'écran Premium ; le contrôle parental en lettres fonctionne ; la page Premium s'affiche avec les bons prix ; `?edition=family` revient à la normale ; aucune erreur JavaScript.
- Pas encore testé : un vrai paiement (il faut l'app Android et RevenueCat).

## 13 décembre 2026 — Corrections de l'audit externe (rapport du 13 déc.)
**P0-1 Aventures avancées qui plantaient (B01) — cause confirmée et corrigée**
- Cause : dans `world3d()`, en mode simple ou sur un appareil sans WebGL, le code mettait `W3VIL=false` **avant** de lire le niveau (`const vl=W3VIL`), puis appelait `LVDEF[false].i` → `TypeError (reading 'i')`. La classe `w3mode` restait aussi posée, d'où « l'accueil avec une mise en page modifiée ».
- Correction : on lit le niveau d'abord, on retire `w3mode`, on ouvre le menu 2D du niveau (toutes les activités restent jouables) et on affiche un message clair : « Le mode simple est activé » avec un bouton « ✨ Activer la 3D et jouer », ou « Cet appareil ne peut pas afficher la 3D ».
- Si three.js ne se charge pas (pas d'internet) : message « La 3D n'a pas pu se charger ».
- Numéro de version affiché dans l'espace parents (`Version 2026.12.13 · édition …`).

**P0-2 Outils de développement isolés (B03)**
- Le profil test n'apparaît plus dans le choix des joueurs, le défi en famille ni le palmarès de la semaine (il était déjà exclu de la synchro).
- Profil test, modèle 3D .glb (Meshy/Tripo) et clé ElevenLabs rangés dans « 🔧 Réglages techniques (avancé) », une section repliée. Cachés en édition commerciale, sauf avec `?dev=1`. Le champ ElevenLabs n'apparaît jamais en commercial.
- Journal du son replié (diagnostic).
- **Export : la clé ElevenLabs n'est plus incluse** par défaut. En édition famille, une case à cocher permet de l'inclure ; en commercial, jamais. L'import conserve la clé déjà présente si le fichier n'en contient pas.

**P0-3 Audio / micro (B02, B09)**
- En changeant d'écran, le micro en cours est arrêté, et l'aide en français programmée pour l'écran précédent est annulée.
- L'accueil remet la bulle de Bobo à « What do you want to play? » : plus d'ancienne consigne affichée.
- Pas testé sur de vrais téléphones. L'erreur « synthesis-failed » venait du navigateur distant de l'audit, qui n'a pas de voix ; l'app reste jouable avec le texte. Les voix pré-générées restent la vraie solution (P0-D de la ROADMAP).

**P1 Pratique vs maîtrise (B05, B06)**
- « Parfait! / Perfect! » seulement s'il n'y a eu aucune erreur. Avec une erreur corrigée, on garde les 3 étoiles mais le titre est « Bravo! ». Même règle pour l'espace et les villages.
- « Je l'ai dit! » (sans micro) → « Good practice! », pas « Excellent ». La phrase dite sans micro n'est plus fêtée comme « Perfect ».
- Nouveau compteur `k.said` : seuls les mots **reconnus au micro** comptent. Espace parents : « X mots rencontrés · Y dits correctement au micro » (avant : « mots appris »).
- Le calcul des examens (questions au micro exclues) n'a pas été modifié.

**Cohérence (B10)**
- Espace : « L'espace — niveau 5 » au lieu de « niveau 2 ».
- Vaisseau : le tableau de bord dit « Control panel on! » au lieu de « TV on! », mission « Turn on the control panel! ».

**Tests** (`tests/`, Playwright, exécutés le 13 déc.) : aventures 2 à 6 dans les 3 configurations (WebGL, mode simple, sans WebGL) sans aucune erreur ; profil test filtré ; export sans clé ; Find it avec une erreur → « Bravo » et 3 étoiles ; « Je l'ai dit » → « Nice! Keep practicing! » ; règle des 100 % et paywall toujours OK. `/tmp/tlv` était périmé avant ces changements (il échouait déjà sur l'ancienne version).

**Décision de Chris en attente** : l'audit recommande 80 % au lieu de 100 % pour passer de niveau. Je n'ai rien changé, c'est ta règle.

## 13 décembre 2026 (b) — Corrections du 2e audit (note 6,5/10)
Version `2026.12.13b`. Chaque problème a été reproduit sur l'ancienne version avant d'être corrigé (tests Playwright avant/après).
- **N01 (P1) Défi en famille** : confirmé. La sélection par défaut prenait les 4 premiers profils, y compris le profil technique, alors que sa carte était cachée. Une seule règle maintenant, `playable(k)` (marqueur `k.test`, jamais le nom), appliquée au choix des joueurs, à la sélection par défaut, au lancement (re-filtré, utile pour d'anciennes sélections), aux résultats et récompenses, et au palmarès. Test : avant, `🧪Test, 🐻Test, 🐼Milo` ; après, `🐻Test, 🐼Milo` (un vrai enfant nommé « Test » joue toujours).
- **N05 (P2) Bulle « I am listening… » après un refus du micro** : confirmé (micro refusé simulé). La bulle, le bouton et l'aide changent ensemble : « No microphone? Say it out loud, then tap “I said it!” ».
- **N02 (P2) Solde de la maison** : confirmé (avant 59/57, après 59/59). L'affichage de la maison suit maintenant la même source (`k.coins`). Aucun gain recrédité.
- **N03 (P2) Bilan d'histoire** : confirmé (texte +2, pastille +3, 3 grandes étoiles). La pastille affiche maintenant la récompense réellement appliquée (`award` renvoie `n`), les pièces sont montrées sans être recréditées, et l'écran indique « +2 étoiles · +6 pièces » avec 2 étoiles. Bonus : un double-clic sur « The end » relançait l'histoire (le 2e clic tombait sur « Relire ») ; les boutons de fin ignorent maintenant les clics des premières 0,7 s.
- **N04 (P2) 18 vs 24** : deux objectifs voulus. Le trophée du monde vaut 9 ⭐ par thème ; la complétion d'un thème, c'est 3 ⭐ × chaque jeu. Libellés : « Trophée du monde « X » : 9 / 18 ⭐ (9 ⭐ par thème suffisent) » et « … étoiles pour compléter tous les jeux de ce thème ».
- **B08 Non-lecteurs** : nouveau bouton par enfant dans l'espace parents, « 📖 sait lire / 🔊 ne lit pas encore ». Bobo lit les boutons pour tout enfant marqué, quel que soit son âge, sans changer la difficulté.
- **Mobile (émulation 390 px)** : l'en-tête débordait (Album, Accueil et ⚙️ cachés hors écran, accessibles seulement par un glissement invisible). Il passe maintenant sur 2 lignes en portrait étroit, avec des boutons ≥ 44 px sur écran tactile. 17 écrans vérifiés : aucun débordement (les bandes d'onglets niveaux et pièces défilent volontairement).
- **Édition famille** expliquée : « édition famille — gratuite, tout est inclus, aucun achat ».
- **Export réel** testé avec une fausse clé (`SECRET123`) : absente du fichier exporté, présente seulement si la case est cochée (famille).

**Ce qui reste à vérifier, et que je ne peux pas faire ici** : le vrai cellulaire Android (tactile, clavier, rotation), la vraie 3D et sa performance, de vraies voix d'enfants au micro, le son réel. L'émulation 390 px n'est pas un test sur téléphone réel.
**Décisions de Chris toujours en attente** : 100 % → 80 % ; mode « Continuer » / reprise d'une partie interrompue (non fait).

## 13 décembre 2026 (c) — Corrections du 3e audit (note 7/10)
Version `2026.12.13c`. Chaque défaut a été reproduit sur la 2026.12.13b, puis vérifié sur la nouvelle version.

| Point | Statut | Cause trouvée → correction |
|---|---|---|
| R01 Mission micro sans micro | ✅ corrigé | Le jeu « Say the sentence » (et les phrases du village et de l'espace) envoyait `ev('say')` même pour « Je l'ai dit », alors que Listen & repeat ne le faisait pas. Les missions étaient tirées une fois par jour, avant la désactivation du micro. → Modèle explicite : `prac` = toute pratique orale ; `say` = micro réellement utilisé ; « dits correctement » = mot reconnu seulement ; `ok` = réponse évaluée juste. Sans micro, les missions micro ne sont plus tirées, et une mission déjà tirée devient « Entraîne-toi à dire 5 mots à voix haute » (même progrès, aucun gain perdu). Test : 4 « Je l'ai dit » + 1 Skip → pratique 4/5, micro 0 ; mot raté simulé → 0 ; mot reconnu simulé → 1. |
| R02 « Parfait » sans évaluation | ✅ corrigé | `finish()` ne savait pas qu'aucune réponse n'avait été évaluée. → Compteurs `gEval` / `gSelf` par partie. Seulement de la pratique : « Belle pratique! / Nice practice! » (3 ⭐ et XP d'effort gardés). Parfait = aucune erreur **et** tout évalué ; le badge « 3 parties parfaites » suit la même règle. Memory : Parfait = aucune paire ratée ; avec des essais ratés → « Bravo! » (3 ⭐ gardées, aucune pénalité). |
| Parents « bonnes réponses » | ✅ clarifié | La pratique déclarée est maintenant comptée à part : « X bonnes réponses · Y pratiques à voix haute non évaluées », avec une note : avant le 13 déc., elles étaient incluses. Aucune réécriture de l'historique. |
| R03 L'aide non-lecteur écrase la consigne | ✅ corrigé (visuel) | `readAloud` passait par `say()`, qui réécrit la bulle, et se déclenchait sur le bouton qui apparaît sous un pointeur immobile. → La lecture d'aide ne touche plus la bulle (`say.quiet`). Après un changement d'écran, il faut un vrai mouvement de souris (et 1,5 s) avant qu'un survol lise un bouton. L'appui long tactile et le focus clavier ne changent pas. Le son lui-même n'a pas été écouté. |
| R04 Avatar de l'en-tête | ✅ corrigé | `kidForm` enregistrait sans rafraîchir l'en-tête. → `hdr()` après l'enregistrement. L'autre profil n'est pas modifié. |

Régressions vérifiées (🤖) : B01 (niveaux 2-6, 3 configurations), B03/N01, N02, N03 (double-clic), N04, N05, B05, B08, export sans clé, édition commerciale (paywall), émulation 390 px. Aucune erreur JavaScript.
Matrice complète, avec les cas non testés : `TEST_MATRIX.md`.

**Procédure de retest manuel (5 min)** :
1. Parents → profil d'un enfant → Micro désactivé. À l'accueil, la mission dit « Entraîne-toi à dire 5 mots à voix haute ».
2. Say the sentence avec 4 « Je l'ai dit » + 1 Skip : mission de pratique 4/5, parents « 0 dit correctement au micro ».
3. Listen & repeat avec seulement « Je l'ai dit » : titre « Belle pratique! ».
4. Memory avec une paire ratée : « Bravo! ».
5. « Ne lit pas encore » + Oui ou non, en laissant la souris sur Non : la bulle garde « Is it a … ? ».
6. Changer l'avatar de l'enfant actif : l'en-tête change tout de suite.

**Décisions produit encore ouvertes** : règle des 100 % (configurable ? 80 % ?), bouton « Continuer » et activité recommandée au premier plan, pause/reprise des chansons, harmonisation graphique.

## 13 décembre 2026 (d) — Correctif C01 : bonus de fin perdu en quittant vite
Version `2026.12.13d`.
- **Cause confirmée dans le code** : `endScreen()` versait les pièces bonus avec `setTimeout(…700 ms)` **et** `if(my===seq)`. Toute navigation pendant ces 700 ms (Accueil, parents, changement de joueur, rechargement) changeait `seq` ou fermait la page, et le bonus n'était jamais versé. En plus, `coinFly()` créditait les pièces seulement **à la fin de l'animation** (≈ 0,7 à 1,5 s) en utilisant `kid()` à ce moment-là : un rechargement les perdait, et un changement de joueur pendant le vol les aurait données au mauvais enfant. Ça touchait aussi les histoires, chansons, Bobo says, coffres, missions et défis de la maison.
- **Correction** : le gain est enregistré tout de suite (`coinAdd` → `persist`) pour le profil propriétaire. L'animation (`coinFx`) ne fait que montrer un gain déjà enregistré. Aucun délai allongé, aucune sortie bloquée, aucune compensation rétroactive.
- **Reproduit sur la 2026.12.13c** (sortie à environ 130 ms) : Find it 27 → 33 au lieu de 42 ; Say the sentence 27 → 31 au lieu de 40. Contrôle sans sortie : 42.
- **Vérifié sur la 2026.12.13d** : 42 / 40 dans les 9 scénarios (Accueil, pratique, rechargement immédiat, parents, changement de joueur, Rejouer, dernier bouton, sans sortie, animation réduite), en mémoire et après rechargement. Étoiles 5 → 8. L'autre profil reste à 100 (aucun versement au mauvais enfant). Double-clic sur la dernière réponse : aucun double versement.
- Déjà immédiats, donc non modifiés : défi en famille (`duelEnd`), étoiles, XP, missions et badges (`award`).

## 13 décembre 2026 (e) — Passe complète
Version `2026.12.13e`. Méthode : balayage automatique d'abord (joueur aléatoire, 5 largeurs d'écran, données de contenu), puis corrections regroupées, puis tous les tests rejoués.

**Défauts trouvés et corrigés**
- **Coffre du jour perdu** (fiabilité) : les étoiles, les 10 pièces et l'autocollant étaient donnés **après** l'animation de 0,9 s, et seulement si le coffre était encore à l'écran. Le coffre était pourtant déjà marqué « ouvert aujourd'hui ». Quitter pendant l'ouverture faisait donc tout perdre. Reproduit sur la 13d (20 → 20 étoiles) ; corrigé (20 → 23-24 étoiles et +10 pièces, enregistrés avant l'animation).
- **Achat de la maison** : un double-clic ne peut plus débiter deux fois (la vente se fait seulement si l'aperçu de cet objet est encore actif). Pas de double débit observé avant, mais la protection manquait.
- **Pluriels** : 20 textes passent par `plr()` : « 1 erreur », « 1 pièce », « 1 étoile »…
- **Réécouter** : ajouté à la Course (redit le mot demandé) et au Memory (redit la consigne). Toutes les autres activités l'avaient déjà.
- **Bilan parents** réorganisé : 🕒 activité · ✅ réussites évaluées · 🗣️ pratique non évaluée · ❌ difficultés · 🔁 à réviser ensuite (les mots déjà revus avec succès ne sont plus listés).
- **Seuil de passage configurable** (Espace parents) : 80 / 90 / **100 % (réglage d'origine, inchangé par défaut)**. Les niveaux déjà ouverts restent ouverts, et la médaille 💯 demande toujours 100 %.
- **Espace parents sur tablette ou téléphone** : cases à cocher et curseurs agrandis.

**Vérifié sans défaut** : contenu (17 thèmes de mots : aucun doublon, aucune image partagée, aucune traduction vide ; 69 phrases du village : le mot-clé est toujours dans la phrase, et aucun distracteur n'est la bonne réponse) ; mission (double-clic = +15 une seule fois) ; Skip compté comme erreur, jamais comme réussite ; export / import.

**Limite de l'environnement** : la 3D « simple » (sans three.js) dessine environ 1 350 objets par image. Dans le navigateur sans carte graphique du serveur, chaque image prend plusieurs secondes. Sur un vrai téléphone, c'est la carte graphique qui fait ce travail, mais **la fluidité sur un Android d'entrée de gamme reste à mesurer**.

## 13 décembre 2026 (f) — Décisions de Chris appliquées, mise en ligne
Version `2026.12.13f` (= 2026.12.13e + les 4 décisions).
1. **Progression** : il faut **80 %** à tous les examens d'un niveau pour ouvrir le suivant (réglable dans l'espace parents : 80 / 90 / 100 %). **100 % = maîtrise**, avec la médaille « 💯 Maîtrise : 100 %! » sur chaque examen. Les onglets verrouillés affichent « ✅ x/12 » (examens réussis). Les réponses jugées fausses dans un examen vont dans les révisions (`k.miss`), une seule fois par correction. Les « Je l'ai dit! » sans micro ne sont jamais des réponses évaluées : dans les examens, ces questions étaient déjà exclues (`listen-skip`) ; dans les jeux, elles sont comptées comme pratique (13c).
2. **« Continuer, [prénom]! »** : gros bouton vert en haut de l'accueil, propre au joueur actif. Ordre de la recommandation : (a) mot à réviser → « Trouve-le! » dans son thème, avec ce mot en premier ; (b) premier jeu pas encore à 3 ⭐ dans le premier thème ouvert ; (c) les examens. Aux niveaux 2 à 6 : le menu du niveau. Les autres activités ne changent pas.
3. **Chansons** : ⏸️ Pause / ▶️ Reprendre (MP3 : lecture figée puis reprise au même endroit ; mélodie synthétisée : contexte audio suspendu ; chansons ajoutées par le parent : idem). Quitter l'écran arrête la chanson tout de suite (`songStop` dans `reset()`). Pendant une chanson, la lecture des boutons pour non-lecteurs est désactivée : la voix de Bobo ne passe pas par-dessus.
4. **Mise en ligne** : main `c8b8c3e`, cache `bobo-v66`. Vérifié sur le site publié dans le navigateur intégré du PC de Chris : la page servie et la page en cours affichent `2026.12.13f` ; avec un profil temporaire (retiré ensuite, les données d'origine remises), « Continuer » → « Réviser « chien » » → *Find the Dog!*, niveau 2 ouvert à 80 %, chanson Pause → Reprendre → arrêt à l'Accueil. La seule erreur de console était l'enregistrement du service worker, refusé par ce navigateur intégré (sw.js est pourtant servi correctement : 200, application/javascript).

## 14 décembre 2026 — Stabilisation après l'audit 13f (8/10)
Version `2026.12.14`.

| Anomalie | Type | Modification | Test exécuté | Preuve |
|---|---|---|---|---|
| **Accueil vide (13f)** si les 6 premiers jeux d'un thème ont 3 ⭐ | **Bug confirmé, introduit par moi en 13f** (trouvé pendant cette passe, pas par l'audit) | `recNext` appelait `modeOK('spell')` alors que le thème global était `null` → TypeError. Le thème est maintenant fixé pendant le calcul, et un repli garantit que l'accueil s'affiche toujours | `test_hubscan.py` : 44 profils | 13f : 4 échecs sur 44 (`Cannot read properties of null (reading 'items')`) ; 2026.12.14 : 44/44 |
| F01 Course « Parfait » malgré une erreur | Bug confirmé | La course ne comptait pas ses erreurs (`errors`) et le titre utilisait `force`. Maintenant, Parfait = 3 ⭐ **et** 0 erreur pour tous les jeux ; le badge « 3 parties parfaites » suit la même règle ; le bilan de la course affiche le nombre d'erreurs | `test_stabilisation.py race low` | 0 erreur, 129 bonnes → Parfait (compté 1) ; 1 erreur, 129 bonnes → **Bravo**, 3 ⭐ (compté 0) ; 6 bonnes → Bravo, 2 ⭐ |
| F02 Trophée accordé avec Actions 6/24 | Bug confirmé | `worldStars` = somme de min(étoiles du thème, 9) ; détail par thème dans le bilan et l'album ; l'album synchronise les trophées mérités ; les anciens trophées sont conservés | `test_stabilisation.py trophy` | Actions 0/3/6/9 → 9/12/15/18 sur 18, trophée seulement à 9/9 ; ancien trophée gardé ; trophée gagné en jouant quand Actions passe de 6 à 9 |
| F03 Consigne d'examen trompeuse | Bug confirmé (texte) | Règle réelle affichée : « Joue au moins un jeu dans chaque thème d'un monde ». Un examen verrouillé indique « Il manque : un jeu de « Actions » », avec un bouton ▶ vers ce thème | `test_stabilisation.py exam` | Animaux seul → « 🔒 Il manque… » et le bouton ouvre Actions ; +1 jeu Actions → « ✨ Prêt! » |
| Continuer reste sur « Bird » | Bug confirmé (cause trouvée dans le code) | Une bonne réponse évaluée retire 1 au compteur du mot (avant : seule la 3D le faisait). Rotation : le dernier mot recommandé passe après les autres. Sortie de la révision : compteur à 0 | `test_stabilisation.py cont` | bird:1, cow:1 → Réviser oiseau → Réviser vache → Écoute et répète (compteurs à 0) |
| Couleurs sans nom accessible | Amélioration | `role="img" aria-label` sur les pastilles | `test_stabilisation.py a11y` | white / green / orange / purple ; focus clavier sur le bouton |
| Actions ambiguës | Amélioration | play 🧸→⛹️, eat 🍽️→😋, sing 🎤→🎶 (emojis seulement, aucun service payant). Encore à illustrer : read 📖, drink 🥤, write ✍️ (objets ou main) | contrôle du contenu | — |

Régressions rejouées : bonus de fin (9 sorties), défi en famille, histoires, maison, pratique/micro (R01-R04), Memory, coffre/mission/achat, export/import, seuil 80/90, Continuer, Pause des chansons, examen → révision, aventures 2-6 (WebGL normal, mode simple, sans WebGL). Aucune erreur JS.

**Hypothèse non vérifiée** : la cohérence complète des compteurs (XP, monde, étoiles, trophée, examen) pour un enfant non lecteur demande une observation avec un vrai enfant.

**Prochaines étapes**
1. Chris choisit le type de compte Play Console.
2. ⬜ Suppression des données et consentement parental (P0-E).
3. ⬜ three.js et polices en local, désactivation du débogage en commercial.
4. ⬜ Projet Capacitor et plugin micro natif.
