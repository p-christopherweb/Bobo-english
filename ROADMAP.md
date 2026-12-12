# Bobo English — Feuille de route

Légende : ✅ fait · 🔧 en cours · ⬜ à faire · 💲 dépense à approuver par Chris · 👤 action de Chris (compte, signature, décision)

## P0 — Bloquant avant publication

### A. Modèle Freemium (dans l'appli)
- ✅ Édition `family` (par défaut, tout débloqué) et édition `commercial` (`?edition=commercial` ou `window.BOBO_EDITION`)
- ✅ Contenu gratuit défini : 3 premiers mondes de l'île, 2 premières maisons du village, chansons, île 3D, trésors du jour
- ✅ Écran « demande à un adulte » côté enfant, sans pression ; contrôle parental renforcé (nombres écrits en lettres)
- ✅ Page Premium (parents seulement) : prix mensuel et annuel avec le total facturé, renouvellement expliqué, bouton « Restaurer »
- ⬜ Revoir avec Chris la taille de la partie gratuite (assez généreuse pour convaincre ?)
- ⬜ Petits cadenas ⭐ sur la carte 2D et sur les portes 3D des mondes Premium

### B. Abonnements
- ⬜ 👤💲 Créer le compte Google Play Console (25 USD) — choisir le type de compte (personnel ou organisation, voir RELEASE_CHECKLIST)
- ⬜ 👤 Créer les produits `premium_monthly` et `premium_annual`
- ⬜ 👤 Compte RevenueCat (gratuit au départ), entitlement `premium`
- ⬜ Pont `window.BoboBilling` (getEntitlement / purchase / restore) avec `@revenuecat/purchases-capacitor`
- ⬜ Cache des droits hors ligne limité à 7 jours (déjà prévu dans `entRefresh`)
- ⬜ Cas à tester : expiration, annulation, remboursement, paiement en attente, changement d'appareil

### C. App Android
- ⬜ Projet Capacitor : `www/` = index.html + ressources, sans CDN
- ⬜ three.js, polices et modèles livrés dans l'app
- ⬜ Plugin micro natif (`@capacitor-community/speech-recognition` ou équivalent) avec repli « Je l'ai dit! »
- ⬜ Permission micro expliquée aux parents avant la demande
- ⬜ Désactiver `?dbg`, le profil test et le déblocage total dans la version commerciale
- ⬜ Cible API Android exigée par Play au moment de l'envoi

### D. Voix et coûts
- ✅ Édition commerciale : aucun appel ElevenLabs depuis l'appareil ; lecture de `audio/manifest.json` en premier
- ✅ `tools/build_audio.py` : simulation (≈ 16 000 caractères repérés automatiquement, environ 1,60 USD) et génération
- ⬜ 💲 Générer les voix avec un forfait ElevenLabs qui inclut la licence commerciale
- ⬜ Couvrir les phrases construites à la volée (encouragements, nombres) : liste fixe d'encouragements pré-enregistrés

### E. Vie privée et sécurité (voir SECURITY.md)
- ⬜ Politique de confidentialité FR/EN hébergée (GitHub Pages)
- ⬜ Consentement parental à la création du compte cloud
- ⬜ Enregistrements d'examens : locaux par défaut, synchro seulement si le parent l'active, effacement après 90 jours
- ⬜ Suppression du compte et des données dans l'app, plus une page web pour le demander
- ⬜ Versionner et relire les règles Firestore et Realtime Database
- ⬜ 👤 Valider avec un juriste (COPPA, Loi 25, RGPD)

### F. Licences
- ⬜ 👤 Vérifier les conditions Meshy des 8 personnages, ou les régénérer avec un forfait commercial
- ⬜ 👤 Source et droits des 6 chansons mp3 ; sinon les remplacer par des versions libres ou les enregistrer soi-même
- ⬜ Garder les fichiers de licence Kenney et Quaternius dans `LICENSES/`
- ⬜ 👤 Recherche de marque « Bobo English »

## P1 — Qualité commerciale
- ⬜ Premier lancement : Bobo se présente → prénom et âge → première activité réussie → récompense, en moins de 60 secondes
- ⬜ Tableau de bord parental : temps par jour, mots vus et maîtrisés, difficultés, recommandations, limite de temps de jeu
- ⬜ Répétition espacée (mots manqués qui reviennent à J+1, J+3, J+7)
- ⬜ Rapports de plantage sans données personnelles (Sentry auto-hébergé ou Firebase Crashlytics en mode enfant), métriques agrégées
- ⬜ Performance : détection d'un appareil faible → graphismes simples, ombres réduites, modèles compressés
- ⬜ Tests automatisés Playwright dans `tests/` et GitHub Actions
- ⬜ Découpage progressif du fichier : contenu → `content/*.json`, moteur → modules
- ⬜ Fiche Play : icône, 8 captures, vidéo de 30 secondes, textes FR/EN, mots-clés

## P2 — Après le lancement
- ⬜ iOS (StoreKit via RevenueCat)
- ⬜ Nouveaux mondes et mini-jeux à partir d'un outil d'administration
- ⬜ Bobo French / Spanish / Math sur le même moteur
- ⬜ Fonctions IA avancées, seulement avec quotas, plafonds et validation
