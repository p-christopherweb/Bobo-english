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

**Prochaines étapes**
1. Chris choisit le type de compte Play Console.
2. ⬜ Suppression des données et consentement parental (P0-E).
3. ⬜ three.js et polices en local, désactivation du débogage en commercial.
4. ⬜ Projet Capacitor et plugin micro natif.
