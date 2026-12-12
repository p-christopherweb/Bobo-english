# Bobo English — Avancement

## Organisation du travail
- `main` = version familiale en ligne (GitHub Pages), utilisée tous les jours par les enfants. **On n'y pousse rien de commercial sans l'accord de Chris.**
- `commercial` = préparation de la version Google Play. Tout y est réversible.
- L'édition commerciale ne s'active **que** avec `?edition=commercial` dans l'adresse, ou `window.BOBO_EDITION='commercial'` dans l'app Android. `?edition=family` revient à la normale.

## 12 décembre 2026 — Audit et premier lot P0
**Fait**
- Audit complet : `PROJECT_AUDIT.md` (état, risques, préparation ≈ 35 %, calendrier), `ROADMAP.md`, `MONETIZATION.md`, `SECURITY.md`, `COST_ANALYSIS.md`, `RELEASE_CHECKLIST.md`.
- Édition commerciale ajoutée dans `index.html` (bloc « ÉDITION COMMERCIALE »), sans effet sur l'édition familiale :
  - partie gratuite : mondes 1-3 de l'île et maisons 1-2 du village ; tout le reste demande Premium ;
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

**Prochaines étapes**
1. Chris valide la taille de la partie gratuite et le type de compte Play Console.
2. ⬜ Suppression des données et consentement parental (P0-E).
3. ⬜ three.js et polices en local, désactivation du débogage en commercial.
4. ⬜ Projet Capacitor et plugin micro natif.
